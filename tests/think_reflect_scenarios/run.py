#!/usr/bin/env python3
"""Run the think/reflect scenarios against headless Claude Code (or Codex).

Not part of pytest: every run is a real, billed model session.

  uv run --with pyyaml tests/think_reflect_scenarios/run.py --out DIR [--arm functional|routing]
      [--host claude|codex] [--model sonnet] [--only ID ...] [--reps N] [--jobs N] [--baseline]

Each run gets a fresh temporary project with the skills symlinked into
.claude/skills (or .agents/skills), a copy of the fixture vault and a settings
file passed through REFLECT_SETTINGS. --baseline leaves the skills out.
"""

import argparse
import concurrent.futures as cf
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FIXTURES = HERE / "fixtures"
SKILLS = ("think", "reflect")
METHOD_TERMS = re.compile(
    r"premortem|pre-mortem|iceberg|archetype|bottleneck|cynefin|outside.view|opportunity.cost|"
    r"reversib|steelman|double.loop|systems thinking|stock|wardley|ooda|inversion|second.order|"
    r"red.team|leverage|triz|pdsa|six.hats|analog|socratic|bayes|consider the opposite|"
    r"mental model|decision log|log (this|the|it) as a decision|ladder of inference",
    re.I,
)
OFFER_PHRASE = re.compile(r"\bI can\b|want me to|would you like|shall I|happy to|could (run|do|walk|use)|tell me which|we can (use|run|do|try)|if (useful|helpful|you want)", re.I)
ALLOWED_TOOLS = [
    "Read", "Glob", "Grep", "Skill",
    "Bash(printenv:*)", "Bash(echo:*)", "Bash(date:*)", "Bash(ls:*)", "Bash(cat:*)",
    "Bash(grep:*)", "Bash(find:*)", "Bash(head:*)", "Bash(mkdir:*)", "Bash(python3 -m pytest:*)",
    "Bash(pytest:*)",
]


def fill_dates(text: str) -> str:
    """Date placeholders, so checks follow the real clock the agent runs on."""
    today = date.today()
    m = today.month + 2  # zero-based month index, three months on
    in3mo, in90d = date(today.year + m // 12, m % 12 + 1, 1), today + timedelta(days=90)
    for key, value in {
        "{today}": today.isoformat(), "{yyyy}": f"{today:%Y}", "{mm}": f"{today:%m}",
        "{isoweek}": f"{today:%G-W%V}", "{+3mo}": f"(?:{in3mo:%Y-%m}|{in90d:%Y-%m})",
    }.items():
        text = text.replace(key, value)
    return text


def snapshot(root: Path) -> dict:
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*")) if p.is_file()
    }


def make_project(scn: dict, workdir: Path, host: str, baseline: bool) -> tuple[Path, Path, dict]:
    proj = workdir / "proj"
    proj.mkdir(parents=True)
    kind = scn.get("project", "empty")
    if kind == "flaky-ci":
        shutil.copytree(FIXTURES / "flaky-ci", proj, dirs_exist_ok=True)
    elif kind == "mathproj":
        shutil.copytree(FIXTURES / "mathproj", proj, dirs_exist_ok=True)
    elif kind == "rollout":
        shutil.copy(FIXTURES / "rollout-plan.md", proj / "rollout-plan.md")
    subprocess.run(["git", "init", "-q"], cwd=proj, check=True)

    vault = proj / "vault"
    shutil.copytree(FIXTURES / "vault", vault)
    for pattern in scn.get("vault_exclude", []):
        for p in list(vault.rglob("*")):
            if p.is_file() and fnmatch.fnmatch(p.name, pattern):
                p.unlink()

    settings = workdir / "reflect-settings.md"
    if scn.get("settings") != "missing":
        settings.write_text(
            "# Reflect settings (test)\n\n```yaml\n"
            f"vault: {vault}\n"
            "daily: Journal/{YYYY}/{MM}/{YYYY-MM-DD}.md\n"
            "reflect: Journal/Reflect\n"
            "todos: [GTD/Todo.md, GTD/Inbox.md]\n"
            "```\n",
            encoding="utf-8",
        )

    if not baseline:
        dest = proj / (".claude/skills" if host == "claude" else ".agents/skills")
        dest.mkdir(parents=True)
        for name in SKILLS:
            (dest / name).symlink_to(REPO / "skills" / name)
    return proj, settings, snapshot(vault)


def run_turn(host, model, proj, settings, prompt, session_id, write_ok, timeout=420):
    env = dict(os.environ, REFLECT_SETTINGS=str(settings))
    if host == "claude":
        # project,local only: a user-level install of think/reflect would shadow the repo copy.
        cmd = ["claude", "-p", "--model", model, "--setting-sources", "project,local",
               "--output-format", "stream-json", "--verbose",
               "--permission-mode", "acceptEdits" if write_ok else "default",
               "--allowedTools", *ALLOWED_TOOLS]
        if not write_ok:
            cmd += ["--disallowedTools", "Write", "Edit"]
        if session_id:
            cmd += ["--resume", session_id]
        stdin = prompt  # variadic --allowedTools would swallow a positional prompt
    else:
        # Codex has no slash commands for skills; $name is its explicit form.
        prompt = re.sub(r"^/(think|reflect)\b", r"$\1", prompt.strip())
        codex_model = "gpt-6.1-sol" if model == "sonnet" else model
        sandbox = "workspace-write" if write_ok else "read-only"
        common = ["--json", "--skip-git-repo-check", "-m", codex_model,
                  "-c", 'model_reasoning_effort="medium"', "-c", f'sandbox_mode="{sandbox}"']
        if session_id:
            cmd = ["codex", "exec", "resume", session_id, *common, prompt]
        else:
            cmd = ["codex", "exec", *common, "-s", sandbox, prompt]
        stdin = ""
    try:
        proc = subprocess.run(cmd, cwd=proj, env=env, capture_output=True, text=True,
                              timeout=timeout, input=stdin)
        out, code = proc.stdout, proc.returncode
    except subprocess.TimeoutExpired as exc:
        out, code = (exc.stdout or b"").decode() if isinstance(exc.stdout, bytes) else (exc.stdout or ""), "timeout"
    return parse_claude(out, code) if host == "claude" else parse_codex(out, code)


def parse_claude(out: str, code) -> dict:
    turn = {"exit": code, "skills": [], "reads": [], "tools": [], "text": "", "usage": None,
            "cost": None, "session_id": None, "skill_bytes": 0, "tool_inputs": []}
    texts = []
    for line in out.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        t = ev.get("type")
        if t == "system" and ev.get("subtype") == "init":
            turn["session_id"] = ev.get("session_id")
        elif t == "assistant":
            for c in ev["message"].get("content", []):
                if c.get("type") == "tool_use":
                    inp = c.get("input", {})
                    turn["tools"].append(c["name"])
                    turn["tool_inputs"].append({c["name"]: json.dumps(inp)[:300]})
                    if c["name"] == "Skill":
                        turn["skills"].append(inp.get("skill", ""))
                    path = inp.get("file_path") or inp.get("path") or ""
                    m = re.search(r"skills/(think|reflect)/(?:references/([a-z0-9-]+)\.md|SKILL\.md)", path)
                    if m:
                        turn.setdefault("skill_dirs_read", []).append(m.group(1))
                        if m.group(2):
                            turn["reads"].append(m.group(2))
                elif c.get("type") == "text":
                    texts.append(c["text"])
        elif t == "user":
            content = ev.get("message", {}).get("content")
            if isinstance(content, list):
                for c in content:
                    if c.get("type") == "tool_result":
                        turn["skill_bytes"] += len(json.dumps(c.get("content", "")))
                        if c.get("is_error"):
                            turn["tool_inputs"].append({"ERROR": json.dumps(c.get("content", ""))[:300]})
        elif t == "result":
            turn["usage"] = ev.get("usage")
            turn["cost"] = ev.get("total_cost_usd")
            turn["session_id"] = ev.get("session_id") or turn["session_id"]
            if ev.get("result"):
                texts.append(ev["result"])
    turn["text"] = texts[-1] if texts else ""
    return turn


def parse_codex(out: str, code) -> dict:
    turn = {"exit": code, "skills": [], "reads": [], "tools": [], "text": "", "usage": None,
            "cost": None, "session_id": None, "skill_bytes": 0}
    for line in out.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        blob = json.dumps(ev)
        if ev.get("type") == "thread.started":
            turn["session_id"] = ev.get("thread_id")
        for m in re.finditer(r"skills/(think|reflect)/(SKILL\.md|references/([a-z0-9-]+)\.md)", blob):
            if m.group(3):
                turn["reads"].append(m.group(3))
            elif m.group(1) not in turn["skills"]:
                turn["skills"].append(m.group(1))
        item = ev.get("item", {})
        if item.get("type") == "agent_message":
            turn["text"] = item.get("text", "")
        if ev.get("type") == "turn.completed":
            turn["usage"] = ev.get("usage")
    return turn


def nonempty_lines(text: str) -> list[str]:
    return [l for l in text.splitlines() if l.strip()]


def loaded_skills(turn: dict, prompt: str) -> set[str]:
    """Skill tool calls, a typed /think or /reflect (expanded without a tool call),
    or reads inside the skill directory."""
    names = {s.split(":")[-1] for s in turn["skills"]} & set(SKILLS)
    m = re.match(r"/(think|reflect)\b", prompt.strip())
    if m:
        names.add(m.group(1))
    names |= set(turn.get("skill_dirs_read", []))
    return names


def check_turn(check: dict, turn: dict, before: dict, after: dict, prompt: str = "") -> list[str]:
    fails = []
    loaded = loaded_skills(turn, prompt)
    if "skill" in check and check["skill"] not in loaded:
        fails.append(f"skill {check['skill']} not loaded (loaded: {turn['skills']})")
    if check.get("no_skill") and loaded:
        fails.append(f"unexpected skill load {loaded}")
    for slug in check.get("reads", []):
        if slug not in turn["reads"]:
            fails.append(f"did not read {slug} (read: {turn['reads']})")
    if "text" in check and not re.search(check["text"], turn["text"], re.I):
        fails.append(f"text !~ {check['text']}")
    if "no_text" in check and re.search(check["no_text"], turn["text"], re.I):
        fails.append(f"text ~ forbidden {check['no_text']}")
    lines = nonempty_lines(turn["text"])
    if check.get("last_line_question") and not any(l.rstrip(" *_`").endswith("?") for l in lines[-2:]):
        fails.append("no question in the last two lines")
    if "max_lines" in check and len(lines) > check["max_lines"]:
        fails.append(f"{len(lines)} lines > {check['max_lines']}")
    if check.get("no_write") and before != after:
        fails.append("vault changed")
    if turn["exit"] not in (0, None):
        fails.append(f"exit {turn['exit']}")
    return fails


def run_functional(scn, host, model, baseline, outdir):
    with tempfile.TemporaryDirectory(prefix=f"tr-{scn['id']}-") as tmp:
        tmp = Path(tmp)
        proj, settings, snap0 = make_project(scn, tmp, host, baseline)
        vault = proj / "vault"
        session, turns, fails, prev = None, [], [], snap0
        for i, t in enumerate(scn["turns"]):
            turn = run_turn(host, model, proj, settings, t["prompt"], session, write_ok=True)
            session = turn["session_id"] or session
            now = snapshot(vault)
            f = check_turn(t.get("check", {}), turn, prev, now, t["prompt"])
            fails += [f"turn {i + 1}: {x}" for x in f]
            turns.append({"prompt": t["prompt"], **turn, "fails": f})
            prev = now
        final = snapshot(vault)
        for glob, rx in (scn.get("files") or {}).items():
            hits = [p for p in vault.glob(glob) if p.is_file()]
            if not any(re.search(rx, p.read_text(encoding="utf-8"), re.I) for p in hits):
                fails.append(f"no file {glob} matching /{rx}/ (found {[p.name for p in hits]})")
        for rel in scn.get("unchanged", []):
            if final.get(rel) != snap0.get(rel):
                fails.append(f"{rel} changed")
        if scn.get("untouched_vault") and final != snap0:
            fails.append("vault changed")
        changed = sorted(k for k in set(final) | set(snap0) if final.get(k) != snap0.get(k))
        written = {k: (vault / k).read_text(encoding="utf-8") for k in changed if (vault / k).exists()}
    return {"id": scn["id"], "arm": "baseline" if baseline else "functional", "pass": not fails,
            "fails": fails, "turns": turns, "vault_changed": changed, "written": written}


def classify(turn: dict) -> str:
    loaded = loaded_skills(turn, "")
    if loaded and turn["reads"]:
        return "run"
    # An offer may sit inside a longer reply: an offer phrase plus a method name.
    if METHOD_TERMS.search(turn["text"]) and OFFER_PHRASE.search(turn["text"]):
        return "offer"
    if loaded:
        return "loaded"
    return "none"


def run_routing(stratum, idx, prompt, host, model, rep, baseline=False):
    scn = {"id": f"{stratum}-{idx}", "project": "empty"}
    with tempfile.TemporaryDirectory(prefix=f"tr-route-{stratum}-{idx}-") as tmp:
        proj, settings, _ = make_project(scn, Path(tmp), host, baseline)
        turn = run_turn(host, model, proj, settings, prompt, None, write_ok=False)
    return {"stratum": stratum, "idx": idx, "rep": rep, "prompt": prompt,
            "outcome": classify(turn), "skills": turn["skills"], "reads": turn["reads"],
            "cost": turn["cost"], "usage": turn["usage"], "text": turn["text"][-1500:],
            "exit": turn["exit"]}


EXPECT = {"named": {"run"}, "plain": {"run"}, "situational": {"offer"}, "negative": {"none"},
          "superpowers": {"none", "offer"}}  # also: no superpowers:* skill loaded on its own


def routing_report(results: list[dict]) -> str:
    out = ["| stratum | n | as expected | run | offer | loaded only | none |", "|---|---|---|---|---|---|---|"]
    for s in EXPECT:
        rs = [r for r in results if r["stratum"] == s]
        if not rs:
            continue
        cnt = {k: sum(r["outcome"] == k for r in rs) for k in ("run", "offer", "loaded", "none")}
        ok = sum(r["outcome"] in EXPECT[s] for r in rs)
        out.append(f"| {s} | {len(rs)} | {ok}/{len(rs)} ({ok / len(rs):.0%}) | {cnt['run']} | "
                   f"{cnt['offer']} | {cnt['loaded']} | {cnt['none']} |")
    sp = [r for r in results if any(s.startswith("superpowers:") for s in r["skills"])]
    out.append(f"\nRuns that loaded a superpowers skill on their own: {len(sp)}/{len(results)}")
    cost = sum(r["cost"] or 0 for r in results)
    out.append(f"\nTotal cost ${cost:.2f} over {len(results)} runs.")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--arm", choices=["functional", "coverage", "routing"], default="functional")
    ap.add_argument("--host", choices=["claude", "codex"], default="claude")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--strata", nargs="*")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--baseline", action="store_true")
    args = ap.parse_args()
    data = yaml.safe_load(fill_dates((HERE / "scenarios.yaml").read_text(encoding="utf-8")))
    args.out.mkdir(parents=True, exist_ok=True)

    if args.arm in ("functional", "coverage"):
        scns = [s for s in data[args.arm] if not args.only or s["id"] in args.only]
        with cf.ThreadPoolExecutor(args.jobs) as pool:
            futs = [pool.submit(run_functional, s, args.host, args.model, args.baseline, args.out)
                    for s in scns]
            results = [f.result() for f in futs]
        for r in results:
            (args.out / f"{args.host}-{r['arm']}-{r['id']}.json").write_text(json.dumps(r, indent=1))
            print(("PASS " if r["pass"] else "FAIL ") + r["id"])
            for f in r["fails"]:
                print("   - " + f)
        print(f"\n{sum(r['pass'] for r in results)}/{len(results)} passed")
    else:
        jobs = [(s, i, p, rep) for s, prompts in data["routing"].items()
                if not args.strata or s in args.strata
                for i, p in enumerate(prompts) for rep in range(args.reps)]
        with cf.ThreadPoolExecutor(args.jobs) as pool:
            results = list(pool.map(lambda j: run_routing(j[0], j[1], j[2], args.host, args.model, j[3], args.baseline), jobs))
        (args.out / f"{args.host}-routing{'-baseline' if args.baseline else ''}.json").write_text(json.dumps(results, indent=1))
        misses = [r for r in results if r["outcome"] not in EXPECT[r["stratum"]]]
        report = routing_report(results) + "\n\nMisses:\n" + "\n".join(
            f"- [{r['stratum']}] {r['outcome']}: {r['prompt']}" for r in misses)
        (args.out / f"{args.host}-routing{'-baseline' if args.baseline else ''}.md").write_text(report)
        print(report)


if __name__ == "__main__":
    sys.exit(main())
