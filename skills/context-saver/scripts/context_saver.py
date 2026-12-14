#!/usr/bin/env python3
"""Save context in long Claude Code sessions: hand off, clear, prime a fresh one.

Usage:
  context_saver.py guard                 UserPromptSubmit hook (reads the hook JSON on stdin)
  context_saver.py session-start         SessionStart hook for source "clear" or "compact"
  context_saver.py pre-compact           PreCompact hook: saves the talk, steers the summary
  context_saver.py save-handoff          store the handoff text from stdin for this project
  context_saver.py extract [SESSION]     essentials of a previous session, from its transcript
  context_saver.py extract --conversation [--detail=user|talk|full] [SESSION]
                                         its talk only, to a file for a cheap reader
  context_saver.py status [SESSION]      what the guard sees for a session (default: this one), as JSON
  context_saver.py cleanup [--into=BRANCH ...] [--stale-days=N]
                                 suggest cleanups for this repo; deletes nothing
  context_saver.py calibrate [--days=30] [--limit=40] [--project=DIR] [--quiet]
                                 measure costs from old sessions; the hooks use the result

The guard does two things, both from the transcript alone:
  - After a break longer than the prompt-cache lifetime, the next turn re-writes
    the whole context into the cache. If that context is large, the first prompt
    after the break is blocked once with a warning; sending again goes through.
  - Once the context passes a share of the window, it tells the agent, at most
    every CONTEXT_SAVER_NUDGE_MINUTES, whether now is a cheap moment to hand off: which
    Claude subagents are still running (major or cheap), and whether the work
    is at a checkpoint (uncommitted changes, time since the last commit).

Settings (environment):
  CONTEXT_SAVER_CACHE_MINUTES   cache lifetime to assume            default 55
  CONTEXT_SAVER_GUARD_TOKENS    smallest context worth guarding     default 100000
  CONTEXT_SAVER_MAX_PAYOFF_TURNS  nudge once a reset pays off within this many turns  default 20
  CONTEXT_SAVER_CONTEXT_WINDOW  window size in tokens               default: inferred
  CONTEXT_SAVER_NUDGE_MINUTES   least time between nudges           default 20
  CONTEXT_SAVER_STATE_DIR       where the guard keeps its state     default ~/.cache/context-saver
"""

import datetime as dt
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()
PROJECTS = Path(os.environ.get("CLAUDE_PROJECTS_DIR", HOME / ".claude/projects"))
STATE_DIR = Path(
    os.environ.get("CONTEXT_SAVER_STATE_DIR")
    or os.environ.get("CLAUDE_PLUGIN_DATA")
    or HOME / ".cache/context-saver"
)

CAL_PATH = STATE_DIR / "calibration.json"
CAL_MAX_DAYS = 14


def _load_calibration():
    try:
        return json.loads(CAL_PATH.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


CAL = _load_calibration()


def _setting(name, default):
    """A number from the environment, else the calibration, else the default.
    A malformed value never breaks a hook: it falls back to the default."""
    for raw in (os.environ.get(f"CONTEXT_SAVER_{name}"), CAL.get(name.lower())):
        if raw is None:
            continue
        try:
            return float(raw)
        except (TypeError, ValueError):
            continue
    return float(default)


CACHE_MINUTES = _setting("CACHE_MINUTES", 55)
GUARD_TOKENS = _setting("GUARD_TOKENS", 100_000)
NUDGE_MINUTES = _setting("NUDGE_MINUTES", 20)
FRESH_TOKENS = _setting("FRESH_TOKENS", 40_000)    # F: a primed session's first context
RELEARN_TOKENS = _setting("RELEARN_TOKENS", 50_000)  # R: what a fresh start re-reads
WRITE_PRICE = _setting("WRITE_PRICE", 2.0)   # cache write vs plain input (1h cache; 5 min: 1.25)
# Cache reads vs plain input, per model (platform.claude.com/docs/en/about-claude/pricing,
# checked 2026-12-13); every other model reads at 0.1x. CONTEXT_SAVER_READ_PRICE overrides.
READ_PRICES = {"fable-5-1": 0.025, "fable-5-2": 0.025, "mythos-5-1": 0.025, "mythos-5-2": 0.025,
               "opus-5-5": 0.05, "sonnet-5-5": 0.05}


def read_price(model):
    if os.environ.get("CONTEXT_SAVER_READ_PRICE"):
        return _setting("READ_PRICE", 0.1)
    return next((v for k, v in READ_PRICES.items() if k in (model or "")), 0.1)


MAX_PAYOFF_TURNS = _setting("MAX_PAYOFF_TURNS", 20)  # nudge once a reset pays off this soon
FIRST_SCAN_BYTES = 40_000_000  # first look at a huge transcript reads only its tail
MAJOR_MINUTES = 10  # a non-cheap subagent running longer than this is "major"
CHEAP_FLIP_MINUTES = 5  # least time between nudges even when the moment turns cheap
CORRECTION = re.compile(
    r"(?i)^(no[,. ]|nope|wrong|that's not|not what i|i said|again[,.!?]|still (not|doesn|isn|broken|wrong))"
    r"|\b(you (forgot|missed|ignored)|doesn'?t work|didn'?t work|still (wrong|broken|the same))\b")


def skill_command():
    """How the user invokes this skill: /<plugin>:context-saver when installed as a plugin."""
    if os.environ.get("CONTEXT_SAVER_COMMAND"):
        return os.environ["CONTEXT_SAVER_COMMAND"]
    root = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parents[1])
    parts = root.parts
    # plugin cache layout: .../plugins/cache/<marketplace>/<plugin>/<version>
    if "cache" in parts and len(parts) >= 2 and re.match(r"^\d+\.\d+", parts[-1]):
        return f"/{parts[-2]}:context-saver"
    return "/context-saver"


CMD = skill_command()

TOOL_USE_ID = re.compile(r"<tool-use-id>(toolu_[A-Za-z0-9]+)</tool-use-id>")
TASK_STATUS = re.compile(r"<status>(completed|failed|killed|stopped|cancelled)</status>")
AGENT_ID = re.compile(r"agentId:\s*([A-Za-z0-9]+)")
SHELL_ID = re.compile(r"running in background with ID:\s*([A-Za-z0-9]+)")
TEAMMATE = re.compile(r'<teammate-message teammate_id="([^"]+)"')


def now():
    return dt.datetime.now(dt.timezone.utc)


def parse_ts(value):
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None


def project_dir_for(cwd):
    return PROJECTS / re.sub(r"[^A-Za-z0-9]", "-", str(cwd))


def transcripts(project_dir):
    return sorted(project_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)


# --- reading a transcript ---------------------------------------------------

def blank_state():
    return {
        "offset": 0,
        "last_ts": None,       # time of the last main-thread model call
        "ctx": 0,              # its context size in tokens
        "max_ctx": 0,
        "agents": {},          # tool_use_id -> launch details, while running
        "agent_ids": {},       # agentId -> tool_use_id, to match TaskStop
        "warned_ts": None,
        "nudged_at": None,
        "verdict": None,
        "edited": [],          # recent Edit/Write paths, newest last
        "compactions": 0,
        "last_compaction": None,  # trigger, tokens before and after, time
        "model": "",           # main-thread model, for its cache-read price
        "cwd": None,           # the session's working directory, last seen
        "corrections": [],     # last 10 user prompts: 1 if it read as a correction
    }


def _text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(
            b.get("text", "") if isinstance(b, dict) else "" for b in content
        )
    return ""


def _close_agent(state, tool_use_id):
    state["agents"].pop(tool_use_id, None)


def scan(path, state):
    """Read the transcript from state['offset'] to the end, updating state."""
    size = path.stat().st_size
    if state["offset"] > size:  # file was replaced; start over
        state.update(blank_state())
    if state["offset"] == 0 and size > FIRST_SCAN_BYTES:
        state["offset"] = size - FIRST_SCAN_BYTES
    with path.open("rb") as fh:
        fh.seek(state["offset"])
        if state["offset"]:
            fh.readline()  # skip a partial line
        for raw in fh:
            if not raw.endswith(b"\n"):
                break  # a line still being written; read it next time
            state["offset"] = fh.tell()
            _scan_line(raw, state)


def _scan_line(raw, state):
    interesting = (
        b'"assistant"' in raw
        or b'"role":"user","content":"' in raw
        or b"compact_boundary" in raw
        or b"<tool-use-id>" in raw
        or b"idle_notification" in raw
        or any(tid.encode() in raw for tid in state["agents"])
    )
    if not interesting:
        return
    try:
        rec = json.loads(raw)
    except json.JSONDecodeError:
        return
    if rec.get("isSidechain"):
        return
    if rec.get("cwd"):
        state["cwd"] = rec["cwd"]
    if rec.get("type") == "system" and rec.get("subtype") == "compact_boundary":
        state["compactions"] += 1
        meta = rec.get("compactMetadata") or {}
        state["last_compaction"] = {"trigger": meta.get("trigger"), "before": meta.get("preTokens"),
                                    "after": meta.get("postTokens"), "at": rec.get("timestamp")}
        if meta.get("postTokens"):
            # the old context is gone; until the next call, the summary is the context.
            # An idle compaction already did what /clear would, so the guard stays quiet.
            state["ctx"] = meta["postTokens"]
            state["last_ts"] = rec.get("timestamp") or state["last_ts"]
        return
    if rec.get("type") in ("attachment", "queue-operation"):
        # notifications that arrive mid-turn are queued, not sent as user messages
        att = rec.get("attachment") or {}
        queued = att.get("prompt") if isinstance(att.get("prompt"), str) else rec.get("content")
        if isinstance(queued, str):
            _close_finished(state, queued)
        return
    msg = rec.get("message") or {}
    content = msg.get("content")
    prompt = _genuine_user_text(rec)
    if prompt:
        state["corrections"] = (state["corrections"] + [int(bool(CORRECTION.search(prompt)))])[-10:]
    if rec.get("type") == "assistant":
        usage = msg.get("usage") or {}
        ctx = sum(
            usage.get(k) or 0
            for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
        )
        if msg.get("model", "").startswith("claude-"):
            state["model"] = msg["model"]
        if ctx:
            state["ctx"] = ctx
            state["max_ctx"] = max(state["max_ctx"], ctx)
            state["last_ts"] = rec.get("timestamp") or state["last_ts"]
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            inp = block.get("input") or {}
            if block.get("name") == "Agent":
                state["agents"][block.get("id")] = {
                    "description": inp.get("description", ""),
                    "type": inp.get("subagent_type") or "general-purpose",
                    "model": inp.get("model") or "",
                    "name": inp.get("name") or "",
                    "started": rec.get("timestamp"),
                }
            elif block.get("name") == "Bash" and inp.get("run_in_background"):
                state["agents"][block.get("id")] = {
                    "description": inp.get("description") or inp.get("command", "")[:60],
                    "type": "background shell", "model": "", "name": "",
                    "started": rec.get("timestamp"),
                }
            elif block.get("name") in ("Edit", "Write", "NotebookEdit") and inp.get("file_path"):
                state["edited"] = ([p for p in state["edited"] if p != inp["file_path"]]
                                   + [inp["file_path"]])[-30:]
            elif block.get("name") == "TaskStop":
                tid = state["agent_ids"].get(inp.get("task_id") or inp.get("id") or "")
                if tid:
                    _close_agent(state, tid)
    elif rec.get("type") == "user":
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") == "tool_result":
                tid = block.get("tool_use_id")
                if tid in state["agents"] and state["agents"][tid]["type"] == "background shell":
                    match = SHELL_ID.search(_text(block.get("content")))
                    if match:  # so a TaskStop by this id closes it
                        state["agent_ids"][match.group(1)] = tid
                    elif block.get("is_error"):  # it never started
                        _close_agent(state, tid)
                elif tid in state["agents"]:
                    result = _text(block.get("content"))
                    match = AGENT_ID.search(result)
                    launched = "launched" in result or "in the background" in result
                    if match and launched:  # a background launch notice; still running
                        state["agent_ids"][match.group(1)] = tid
                    else:  # a foreground agent returned its result
                        _close_agent(state, tid)
        _close_finished(state, _text(content))


def _close_finished(state, text):
    """Close the agents a task notification or teammate idle notice reports done."""
    if "<task-notification" in text and TASK_STATUS.search(text):
        for tid in TOOL_USE_ID.findall(text):
            _close_agent(state, tid)
    if "idle_notification" in text:  # a named teammate finished its turn
        for name in TEAMMATE.findall(text):
            for tid, agent in list(state["agents"].items()):
                if agent["name"] == name:
                    _close_agent(state, tid)


def window_size(state):
    if os.environ.get("CONTEXT_SAVER_CONTEXT_WINDOW"):
        return int(os.environ["CONTEXT_SAVER_CONTEXT_WINDOW"])
    return 1_000_000 if state["max_ctx"] > 200_000 else 200_000


# --- judging the moment -----------------------------------------------------

def is_cheap_agent(agent):
    return (agent["model"] == "haiku" or agent["type"].startswith("bureau:")
            or agent["type"] == "background shell")


def running_agents(state):
    major, cheap = [], []
    for agent in state["agents"].values():
        started = parse_ts(agent.get("started"))
        minutes = (now() - started).total_seconds() / 60 if started else 0
        label = agent["name"] or agent["description"] or agent["type"]
        entry = f"{label} ({agent['model'] or agent['type']}, {minutes:.0f} min)"
        if is_cheap_agent(agent) or minutes < MAJOR_MINUTES:
            cheap.append(entry)
        else:
            major.append(entry)
    return major, cheap


def _repo_phase(repo):
    """(uncommitted file count, minutes since last commit), None outside git,
    "unknown" when git did not answer in time."""
    try:
        status = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"],
                                capture_output=True, text=True, timeout=3)
        if status.returncode:
            return None
        last = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%ct"],
                              capture_output=True, text=True, timeout=3)
        dirty = len([l for l in status.stdout.splitlines() if l.strip() and not l.startswith("??")])
        since = (now().timestamp() - int(last.stdout.strip() or 0)) / 60
        return dirty, since
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return "unknown"


def work_repos(state, cwd):
    """The starting folder plus the repos of the files edited recently."""
    roots = []
    for folder in [cwd] + [str(Path(p).parent) for p in reversed(state.get("edited", []))]:
        if not Path(folder).is_dir():
            continue
        try:
            top = subprocess.run(["git", "-C", folder, "rev-parse", "--show-toplevel"],
                                 capture_output=True, text=True, timeout=2).stdout.strip()
        except (subprocess.TimeoutExpired, OSError):
            continue
        if top and top not in roots:
            roots.append(top)
        if len(roots) >= 4:
            break
    return roots


def work_phase(state, cwd):
    """Per repo the session works in: {repo: (dirty, minutes) | "unknown"}."""
    return {repo: _repo_phase(repo) for repo in work_repos(state, cwd)}


def at_checkpoint(phases):
    if not phases:
        return True
    if any(p == "unknown" for p in phases.values()):
        return False
    known = [p for p in phases.values() if p]
    return all(dirty == 0 for dirty, _ in known) or any(
        dirty and since < 10 for dirty, since in known)


def break_even(state):
    """Turns until a reset pays for itself while the cache is warm, or None."""
    saving = (state["ctx"] - FRESH_TOKENS) * read_price(state.get("model"))
    if saving <= 0:
        return None, 0, 0
    cost = (FRESH_TOKENS + RELEARN_TOKENS) * WRITE_PRICE
    turns = cost / saving
    if sum(state.get("corrections", [])) >= 3 or state.get("compactions", 0) >= 2:
        turns /= 2  # quality signals: a judgement, not a measurement
    return turns, cost, saving


def assess(state, cwd):
    major, cheap = running_agents(state)
    phases = work_phase(state, cwd)
    if major:
        verdict = "wait"
    elif at_checkpoint(phases):
        verdict = "cheap"
    else:
        verdict = "soon"
    return verdict, major, cheap, phases


def fmt_minutes(minutes):
    if minutes < 90:
        return f"{minutes:.0f} min"
    return f"{minutes / 60:.0f} h" if minutes < 48 * 60 else f"{minutes / 1440:.0f} days"


def nudge_text(state, cwd):
    """The nudge, one fact per line, or None when a reset would not pay off soon."""
    verdict, major, cheap, phase = assess(state, cwd)
    turns, cost, saving = break_even(state)
    if turns is None or turns > MAX_PAYOFF_TURNS:
        return verdict, None
    pct = 100 * state["ctx"] / window_size(state)
    basis = "calibrated" if CAL else "default estimates"
    lines = [
        f"[context-saver] Context {state['ctx'] // 1000}k ({pct:.0f}% of the window). "
        f"A fresh session would pay for itself after ~{turns:.0f} turns.",
        f"  cost: a one-off cache write worth ~{cost / 1000:.0f}k input tokens; "
        f"saving: ~{saving / 1000:.0f}k per turn after that ({basis})",
    ]
    if major:
        lines.append("  still running, result lost on /clear: " + "; ".join(major))
    if cheap:
        lines.append("  still running, cheap (note and stop in the handoff): " + "; ".join(cheap))
    for repo, p in phase.items():
        if p == "unknown":
            lines.append(f"  work: {Path(repo).name}, git did not answer")
        elif p:
            lines.append(f"  work: {Path(repo).name}, {p[0]} uncommitted files, "
                         f"last commit {fmt_minutes(p[1])} ago")
    signals = []
    if sum(state.get("corrections", [])) >= 3:
        signals.append(f"{sum(state['corrections'])} of the last 10 prompts read as corrections")
    if state.get("compactions", 0) >= 2:
        signals.append(f"{state['compactions']} compactions so far")
    if signals:
        lines.append("  quality: " + "; ".join(signals))
    advice = {
        "cheap": f"→ Cheap moment: offer in one line to run `{CMD} handoff`, then /clear. "
                 "Do not interrupt a task in progress for it.",
        "soon": f"→ Not a checkpoint yet: at the next commit or finished step, offer in one line "
                f"to run `{CMD} handoff`, then /clear.",
        "wait": f"→ Major subagents are running: once they report, offer in one line to run "
                f"`{CMD} handoff`, then /clear.",
    }[verdict]
    lines.append(advice)
    return verdict, "\n".join(lines)


# --- state ------------------------------------------------------------------

def load_state(session_id):
    path = STATE_DIR / f"{session_id}.json"
    try:
        data = json.loads(path.read_text())
        state = blank_state()
        state.update(data)
        return state
    except (OSError, json.JSONDecodeError):
        return blank_state()


def save_state(session_id, state):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=STATE_DIR, prefix=f".{session_id}.", suffix=".tmp")
    with os.fdopen(fd, "w") as fh:
        fh.write(json.dumps(state))
    os.replace(tmp, STATE_DIR / f"{session_id}.json")


# --- which session a Claude process is running --------------------------------

SESSIONS_REGISTRY = Path(os.environ.get("CLAUDE_SESSIONS_DIR", HOME / ".claude/sessions"))


def claude_pid():
    """The Claude Code process this hook runs under: the nearest ancestor that
    has an entry in ~/.claude/sessions, else the hook's grandparent."""
    pid, chain = os.getppid(), []
    for _ in range(6):
        chain.append(pid)
        if (SESSIONS_REGISTRY / f"{pid}.json").is_file():
            return pid
        try:
            out = subprocess.run(["ps", "-o", "ppid=", "-p", str(pid)],
                                 capture_output=True, text=True, timeout=2).stdout.strip()
            pid = int(out)
        except (ValueError, OSError, subprocess.TimeoutExpired):
            break
        if pid <= 1:
            break
    return chain[1] if len(chain) > 1 else chain[0]


def _pid_file():
    return STATE_DIR / "pids" / str(claude_pid())


def _pid_record():
    try:
        return json.loads(_pid_file().read_text())
    except (OSError, json.JSONDecodeError):
        return {}


def remember_session(session_id, transcript):
    """Record the session this Claude process runs; keep the one before it."""
    record = _pid_record()
    if record.get("session") and record["session"] != session_id:
        record["previous"] = record["transcript"]
    record.update(session=session_id, transcript=str(transcript))
    _pid_file().parent.mkdir(parents=True, exist_ok=True)
    _pid_file().write_text(json.dumps(record))


def session_before_clear(own_session):
    """The session this process ran before own_session, if known."""
    record = _pid_record()
    if record.get("session") and record["session"] != own_session:
        candidate = record.get("transcript")
    else:
        candidate = record.get("previous")
    path = Path(candidate or "")
    return path if candidate and path.is_file() else None


def own_transcript():
    record = _pid_record()
    path = Path(record.get("transcript") or "")
    return path if record.get("transcript") and path.is_file() else None


# --- hook commands ----------------------------------------------------------

def read_hook_input():
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def cmd_guard():
    data = read_hook_input()
    path = Path(data.get("transcript_path") or "")
    session = data.get("session_id") or path.stem
    if not path.is_file() or not session:
        return 0
    remember_session(session, path)
    state = load_state(session)
    scan(path, state)
    last = parse_ts(state["last_ts"])
    out = None
    if last and state["ctx"] >= GUARD_TOKENS:
        idle = (now() - last).total_seconds() / 60
        if idle > CACHE_MINUTES and state["warned_ts"] != state["last_ts"]:
            state["warned_ts"] = state["last_ts"]
            out = {
                "decision": "block",
                "reason": (
                    f"[context-saver] {idle:.0f} min since the last turn, so the prompt cache has expired. "
                    f"Continuing here re-writes about {state['ctx'] // 1000}k tokens into the cache, "
                    f"and every later turn re-reads them. A fresh session primed from this one "
                    f"starts at about {FRESH_TOKENS // 1000}k: roughly "
                    f"{state['ctx'] // FRESH_TOKENS}x less per turn. "
                    "Type /clear and the new session primes itself from this log. "
                    "Send your message again to continue here anyway."
                ),
            }
    if out is None and state["ctx"] >= GUARD_TOKENS:
        nudged = parse_ts(state["nudged_at"])
        due = nudged is None or (now() - nudged).total_seconds() / 60 >= NUDGE_MINUTES
        verdict, text = nudge_text(state, data.get("cwd") or os.getcwd())
        minutes = (now() - nudged).total_seconds() / 60 if nudged else None
        turned_cheap = verdict == "cheap" and state["verdict"] != "cheap"
        if text and (due or (turned_cheap and minutes >= CHEAP_FLIP_MINUTES)):
            state["nudged_at"] = now().isoformat()
            out = {"hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit", "additionalContext": text}}
        state["verdict"] = verdict
    save_state(session, state)
    if out:
        print(json.dumps(out))
    if os.environ.get("CONTEXT_SAVER_AUTOCALIBRATE", "1") != "0":
        maybe_autocalibrate()
    return 0


def handoff_dir(project_dir):
    return project_dir / "context-saver"


def export_path(transcript, detail="talk"):
    return handoff_dir(transcript.parent) / f"conversation-{transcript.stem}-{detail}.md"


def cmd_pre_compact():
    """Save the talk before compaction throws detail away. Claude Code uses this
    hook's stdout as instructions for the summary, so print exactly those."""
    data = read_hook_input()
    path = Path(data.get("transcript_path") or "")
    if not path.is_file():
        return 0
    text = build_conversation(path, "talk")
    target = export_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    print(
        "Keep the user's decisions, corrections and rejections in their own words, and name "
        "the subagents and workers still running. End the summary with this line, unchanged: "
        f"[context-saver] The conversation before this compaction is saved at {target} "
        f"(~{len(text) // 3500}k tokens). For a detail this summary lacks, give that file to a "
        "Haiku subagent with a specific question; do not read it yourself."
    )
    return 0


def cmd_session_start():
    data = read_hook_input()
    own = Path(data.get("transcript_path") or "")
    own_session = data.get("session_id") or own.stem
    if data.get("source") == "compact":
        saved = export_path(own) if own.name else None
        if saved and saved.is_file():
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "SessionStart", "additionalContext": (
                    f"[context-saver] The conversation before the compaction is saved at {saved}. "
                    "For a detail the summary lacks, give that file to a Haiku subagent with a "
                    "specific question; do not read it yourself.")}}))
        return 0
    project_dir = own.parent if own.name else project_dir_for(data.get("cwd") or os.getcwd())
    previous = session_before_clear(own_session)
    ambiguous = []
    if previous is None:  # no record for this process: guess only if there is one candidate
        cutoff = now().timestamp() - 24 * 3600
        others = [p for p in transcripts(project_dir) if p != own and p.stat().st_mtime > cutoff]
        if len(others) == 1:
            previous = others[0]
        else:
            ambiguous = others[:3]
    if own.name:
        remember_session(own_session, own)
    if previous is None:
        if not ambiguous:
            return 0
        context = (
            "[context-saver] Could not tell which session was just cleared. Recent sessions here: "
            + ", ".join(p.stem[:8] for p in ambiguous)
            + f". If the user is continuing one, run {CMD} with its id."
        )
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "SessionStart", "additionalContext": context}}))
        return 0
    handoff = handoff_dir(previous.parent) / f"handoff-{previous.stem}.md"
    if handoff.is_file():
        text = handoff.read_text(encoding="utf-8")
        handoff.rename(handoff.with_suffix(".used"))
        context = (
            "[context-saver] Handoff from the session just cleared follows. Continue from it: check "
            "the workers and files it names before starting new work. If the user's first "
            "message starts something unrelated, set this aside.\n\n" + text
        )
    else:
        state = blank_state()
        scan(previous, state)
        if state["ctx"] < 50_000:
            return 0
        if os.environ.get("CONTEXT_SAVER_AUTO", "1") == "0":
            context = (
                f"[context-saver] The session just cleared ({previous.stem[:8]}) had about "
                f"{state['ctx'] // 1000}k tokens and left no handoff. If the user is continuing "
                f"that work, suggest {CMD} to start from its log."
            )
        else:
            context = (
                f"[context-saver] Primed automatically from the session just cleared "
                f"({previous.stem[:8]}, {state['ctx'] // 1000}k tokens, no handoff). Before new "
                "work, check the live state it points at (git status, named workers). If the "
                "user's first message starts something unrelated, set this aside.\n\n"
                + build_extract(previous, state)[:16_000]
            )
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "SessionStart", "additionalContext": context}}))
    return 0


# --- skill commands ---------------------------------------------------------

def current_transcript(cwd):
    own = own_transcript()
    if own:
        return own
    found = transcripts(project_dir_for(cwd))
    recent = [p for p in found if now().timestamp() - p.stat().st_mtime < 120]
    return recent[0] if len(recent) == 1 else None


def cmd_save_handoff():
    text = sys.stdin.read().strip()
    if not text:
        print("no handoff text on stdin", file=sys.stderr)
        return 1
    current = current_transcript(os.getcwd())
    if not current:
        print(f"no transcripts for {os.getcwd()} under {PROJECTS}", file=sys.stderr)
        return 1
    folder = handoff_dir(current.parent)
    folder.mkdir(exist_ok=True)
    target = folder / f"handoff-{current.stem}.md"
    stamp = now().astimezone().strftime("%Y-%m-%d %H:%M")
    target.write_text(f"<!-- session {current.stem}, {stamp} -->\n{text}\n", encoding="utf-8")
    print(target)
    return 0


def _genuine_user_text(rec):
    if rec.get("type") != "user" or rec.get("isSidechain") or rec.get("isMeta"):
        return ""
    if rec.get("isCompactSummary"):
        return ""
    text = _text((rec.get("message") or {}).get("content")).strip()
    noise = ("<task-notification", "<local-command", "<command-", "[Request interrupted",
             "<system-reminder>", "<teammate-message", "<agent-message", "Another Claude session")
    return "" if not text or text.startswith(noise) else text


CODE_FENCE = re.compile(r"```.*?```", re.S)


SUMMARY = re.compile(r'<summary>(.*?)</summary>|summary="([^"]*)"', re.S)


def _tool_line(block):
    inp = block.get("input") or {}
    what = (inp.get("description") or inp.get("file_path") or inp.get("pattern")
            or inp.get("command") or inp.get("query") or inp.get("url") or "")
    return f"  · {block.get('name')}: {str(what).splitlines()[0][:100] if what else ''}"


def _report_line(text):
    """One line for a subagent's report or a task notice, never the report itself."""
    if not text.startswith(("<task-notification", "<agent-message", "<teammate-message",
                            "Another Claude session")):
        return None
    match = SUMMARY.search(text)
    gist = (match.group(1) or match.group(2)).strip() if match else ""
    return f"  · report back: {gist[:150]}" if gist else "  · a subagent reported back"


DETAILS = ("user", "talk", "full")


def build_conversation(path, detail="talk"):
    """The session as talk, at one of three levels:
    user  the user's messages in full and the first lines of each reply;
    talk  plus whole replies (no code blocks, long ones cut to start and end) and
          one line per tool call or subagent report;
    full  plus the first lines of each tool result."""
    out = []
    with path.open("rb") as fh:
        for raw in fh:
            if b'"user"' not in raw and b'"assistant"' not in raw and b"queued_command" not in raw:
                continue
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if rec.get("isSidechain"):
                continue
            when = (rec.get("timestamp") or "")[:16].replace("T", " ")
            att = rec.get("attachment") or {}
            raw_text = (att.get("prompt") if att.get("type") == "queued_command"
                        else _text((rec.get("message") or {}).get("content")) if rec.get("type") == "user"
                        else None)
            if detail == "full" and rec.get("type") == "user":
                for block in (rec.get("message") or {}).get("content") or []:
                    if isinstance(block, dict) and block.get("type") == "tool_result":
                        result = _text(block.get("content")).strip().replace("\n", " ")
                        out.append(f"    → {result[:200]}")
            if isinstance(raw_text, str):
                report = _report_line(raw_text.strip())
                if report:
                    if detail != "user":
                        out.append(report)
                    continue
                text = _genuine_user_text({"type": "user", "message": {"content": raw_text},
                                           "isMeta": rec.get("isMeta"),
                                           "isCompactSummary": rec.get("isCompactSummary")})
                if text:
                    out.append(f"\n### USER [{when}]\n{text}\n")
                continue
            if rec.get("type") != "assistant":
                continue
            for block in (rec.get("message") or {}).get("content") or []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "tool_use":
                    if detail != "user":
                        out.append(_tool_line(block))
                elif block.get("type") == "text" and block.get("text", "").strip():
                    reply = CODE_FENCE.sub("[code]", block["text"].strip())
                    if detail == "user":
                        out.append(f"AGENT: {reply.split(chr(10) + chr(10))[0][:300]}")
                        continue
                    reply = re.sub(r"\n{3,}", "\n\n", reply)
                    if len(reply) > 3000:
                        reply = reply[:1800] + "\n[…]\n" + reply[-1000:]
                    out.append(f"AGENT: {reply}\n")
    return "\n".join(out)


def cmd_extract(arg, conversation=False, detail="talk"):
    cwd = Path(os.getcwd())
    project_dir = project_dir_for(cwd)
    if arg:
        candidate = Path(arg)
        if candidate.is_file():
            path = candidate
        else:
            matches = [p for p in PROJECTS.glob(f"*/{arg}*.jsonl")]
            if len(matches) != 1:
                print(f"session {arg!r}: {len(matches)} matches", file=sys.stderr)
                return 1
            path = matches[0]
    else:
        own = own_transcript()
        path = session_before_clear(own.stem if own else "")
        if path is None:
            found = [p for p in transcripts(project_dir) if p != own]
            if len(found) != 1:
                listed = ", ".join(f"{p.stem[:8]} ({p.stat().st_size // 1_000_000} MB)" for p in found[:5])
                print(f"cannot tell which previous session to load; pass an id: {listed or 'none here'}",
                      file=sys.stderr)
                return 1
            path = found[0]

    if conversation:
        text = build_conversation(path, detail)
        target = export_path(path, detail)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        print(f"{target}\n~{len(text) // 3500}k tokens")
        return 0
    print(build_extract(path))
    return 0


def build_extract(path, state=None):
    if state is None:
        state = blank_state()
        scan(path, state)
    users, replies, edits, cwd = [], [], [], None
    size = path.stat().st_size
    with path.open("rb") as fh:
        fh.seek(max(0, size - FIRST_SCAN_BYTES))
        if fh.tell():
            fh.readline()
        for raw in fh:
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            cwd = rec.get("cwd") or cwd
            text = _genuine_user_text(rec)
            if text:
                users.append((rec.get("timestamp", "")[:16], text))
            if rec.get("type") == "assistant" and not rec.get("isSidechain"):
                for block in (rec.get("message") or {}).get("content") or []:
                    if not isinstance(block, dict):
                        continue
                    if block.get("type") == "text" and block.get("text", "").strip():
                        replies.append(block["text"].strip())
                    if block.get("type") == "tool_use" and block.get("name") in ("Edit", "Write"):
                        fp = (block.get("input") or {}).get("file_path")
                        if fp:
                            edits.append(fp)

    out = [f"# Previous session {path.stem}",
           f"transcript: {path}",
           f"last turn: {state['last_ts']}, context {state['ctx'] // 1000}k tokens", ""]
    handoff = handoff_dir(path.parent) / f"handoff-{path.stem}.md"
    for candidate in (handoff, handoff.with_suffix(".used")):
        if candidate.is_file():
            out += ["## Its handoff", candidate.read_text(encoding="utf-8").strip(), ""]
            break
    major, cheap = running_agents(state)
    if major or cheap:
        out.append("## Subagents launched and not reported (may have been stopped by /clear)")
        out += [f"- {a}" for a in major + cheap]
        logs = [path.parent / path.stem / "subagents" / f"agent-{aid}.jsonl"
                for aid, tid in state.get("agent_ids", {}).items() if tid in state["agents"]]
        logs = [log for log in logs if log.is_file()]
        if logs:
            out.append("Their logs hold the work done so far; read the tail before redoing it:")
            out += [f"- {log}" for log in logs]
        out.append("")
    phases = work_phase(state, cwd) if cwd else {}
    if phases:
        out.append("## Work state now")
        for repo, p in phases.items():
            try:
                branch = git(repo, "branch", "--show-current", timeout=3).strip() or "detached"
            except (subprocess.TimeoutExpired, OSError):
                branch = "unknown"
            if p and p != "unknown":
                out.append(f"- {repo}: branch {branch}, {p[0]} uncommitted files, "
                           f"last commit {fmt_minutes(p[1])} ago")
            else:
                out.append(f"- {repo}: branch {branch}")
        out.append("")
    out.append("## The user's last messages")
    out += [f"- [{ts}] {t[:400]}" for ts, t in users[-12:]] + [""]
    out.append("## The agent's last replies (the final one in full: it usually holds the open question)")
    out += [r[:600] + ("…" if len(r) > 600 else "") + "\n" for r in replies[-4:-1]]
    if replies:
        last = replies[-1]
        out.append(last if len(last) <= 4000 else last[:1200] + "\n…\n" + last[-2800:])
        out.append("")
    if edits:
        recent = list(dict.fromkeys(reversed(edits)))[:20]
        out += ["## Files edited most recently"] + [f"- {p}" for p in recent]
    return "\n".join(out)


def subagent_contexts(path, hours=6):
    """Subagents of a session active in the last hours: name, model, context, idle
    minutes. Read from the end of each one's own log."""
    out = []
    folder = path.parent / path.stem / "subagents"
    for log in sorted(folder.glob("agent-*.jsonl"), key=lambda p: -p.stat().st_mtime):
        if now().timestamp() - log.stat().st_mtime > hours * 3600:
            break
        with log.open("rb") as fh:
            fh.seek(max(0, log.stat().st_size - 2_000_000))
            last = None
            for raw in fh:
                if b'"usage"' in raw:
                    try:
                        rec = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    usage = (rec.get("message") or {}).get("usage")
                    if usage:
                        last = rec
        if not last:
            continue
        usage = last["message"]["usage"]
        ctx = sum(usage.get(k) or 0 for k in
                  ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        idle = (now() - parse_ts(last.get("timestamp"))).total_seconds() / 60
        out.append({"name": log.stem[len("agent-"):], "model": last["message"].get("model", ""),
                    "context": ctx, "idle_minutes": round(idle)})
    return out


def cmd_status(arg=None):
    if arg:
        matches = [Path(arg)] if Path(arg).is_file() else list(PROJECTS.glob(f"*/{arg}*.jsonl"))
        current = matches[0] if len(matches) == 1 else None
    else:
        current = current_transcript(os.getcwd())
    if not current:
        print("cannot tell which session this is; pass its id (or a prefix)", file=sys.stderr)
        return 1
    state = blank_state()
    scan(current, state)
    verdict, major, cheap, phase = assess(state, state["cwd"] or os.getcwd())
    turns, _, _ = break_even(state)
    print(json.dumps({
        "session": current.stem, "context": state["ctx"], "window": window_size(state),
        "model": state["model"], "last_turn": state["last_ts"],
        "last_compaction": state["last_compaction"],
        "reset_pays_off_after_turns": round(turns, 1) if turns is not None else None,
        "verdict": verdict,
        "major_agents": major, "cheap_agents": cheap, "work_phase": phase,
        "subagent_contexts": subagent_contexts(current),
    }, indent=2))
    return 0


# --- cleanup report ---------------------------------------------------------

BUILD_DIRS = ("target", "node_modules", ".godot", "dist", "build", ".next", ".venv",
              "__pycache__", ".pytest_cache", ".gradle", "DerivedData")
CLEAN_HINT = {"target": "cargo clean", "node_modules": "rm -rf node_modules",
              ".godot": "rm -rf .godot  # Godot re-imports on next open"}


def git(cwd, *args, timeout=20):
    result = subprocess.run(["git", "-C", str(cwd), *args],
                            capture_output=True, text=True, timeout=timeout)
    return result.stdout if result.returncode == 0 else ""


def du_mb(path):
    try:
        out = subprocess.run(["du", "-sk", str(path)], capture_output=True,
                             text=True, timeout=120).stdout.split()
        return int(out[0]) // 1024 if out else 0
    except (subprocess.TimeoutExpired, ValueError, OSError):
        return 0


def fmt_mb(mb):
    return f"{mb / 1024:.1f} GB" if mb >= 1024 else f"{mb} MB"


def find_build_dirs(root, depth=3):
    found = []
    def walk(path, level):
        try:
            entries = list(os.scandir(path))
        except OSError:
            return
        for entry in entries:
            if not entry.is_dir(follow_symlinks=False) or entry.name == ".git":
                continue
            if entry.name in BUILD_DIRS:
                found.append(Path(entry.path))
            elif level < depth and not entry.name.startswith(".claude"):
                walk(entry.path, level + 1)
    walk(root, 0)
    return found


def cmd_cleanup(args):
    """Suggest cleanups for the repo in the current directory. Deletes nothing."""
    into = [a.split("=", 1)[1] for a in args if a.startswith("--into=")]
    stale_days = next((int(a.split("=", 1)[1]) for a in args if a.startswith("--stale-days=")), 14)
    top = git(os.getcwd(), "rev-parse", "--show-toplevel").strip()
    if not top:
        print("not inside a git repository", file=sys.stderr)
        return 1
    root = Path(top)
    branches = set(git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads").split())
    targets = [b for b in into or ["main", "master"] if b in branches]
    if not targets:
        print(f"none of {into or ['main', 'master']} is a local branch; pass --into=BRANCH",
              file=sys.stderr)
        return 1

    def merged(ref):
        return next((t for t in targets if t != ref and subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor", ref, t],
            capture_output=True).returncode == 0), None)

    out = [f"# Cleanup suggestions for {root}", f"merged means: contained in {', '.join(targets)}",
           "Nothing has been deleted. Each command is a suggestion for the user to approve.", ""]

    # worktrees
    rows, keep, checked_out = [], [], set()
    for block in git(root, "worktree", "list", "--porcelain").split("\n\n"):
        fields = dict(line.split(" ", 1) for line in block.splitlines() if " " in line)
        path, branch = fields.get("worktree"), fields.get("branch", "").replace("refs/heads/", "")
        if not path or Path(path) == root:
            continue
        checked_out.add(branch)
        lines = [l for l in git(path, "status", "--porcelain").splitlines() if l.strip()]
        dirty = len(lines)
        untracked_only = dirty and all(l.startswith("??") for l in lines)
        into_branch = merged(branch) if branch else None
        size = du_mb(path)
        if into_branch and not dirty and branch not in targets:
            rows.append((size, f"- {fmt_mb(size):>8}  {path}  (branch {branch}, merged into {into_branch})\n"
                               f"            git worktree remove {shlex.quote(path)} && git branch -d {shlex.quote(branch)}"))
        else:
            why = ("untracked files only" if untracked_only else "uncommitted changes") if dirty \
                else ("not merged" if not into_branch else "is a target branch")
            builds = sum(du_mb(d) for d in find_build_dirs(Path(path)))
            keep.append((builds, f"- {path}  ({why}; build output {fmt_mb(builds)})"))
    if rows:
        rows.sort(reverse=True)
        out += [f"## Worktrees merged and clean ({fmt_mb(sum(r[0] for r in rows))})"] + [r[1] for r in rows] + [""]
    if keep:
        keep.sort(reverse=True)
        out += ["## Worktrees to keep (build output can still be cleaned inside them)"] + [k[1] for k in keep] + [""]

    # branches merged and not checked out
    stale = [b for b in sorted(branches) if b not in checked_out and b not in targets
             and b != git(root, "branch", "--show-current").strip() and merged(b)]
    if stale:
        out += [f"## Merged branches without a worktree ({len(stale)})",
                "            git branch -d " + " ".join(shlex.quote(b) for b in stale), ""]

    # build output in the main checkout
    builds = sorted(((du_mb(d), d) for d in find_build_dirs(root)), reverse=True)
    builds = [(mb, d) for mb, d in builds if mb >= 50]
    if builds:
        out.append("## Build output in the main checkout")
        for mb, d in builds:
            hint = CLEAN_HINT.get(d.name, f"rm -rf {d.name}")
            out.append(f"- {fmt_mb(mb):>8}  {d}\n            (cd {shlex.quote(str(d.parent))} && {hint})")
        out.append("")

    # large untracked folders
    untracked = [l[3:].rstrip("/") for l in git(root, "status", "--porcelain").splitlines()
                 if l.startswith("?? ") and l.endswith("/")]
    big = sorted(((du_mb(root / u), u) for u in untracked), reverse=True)
    big = [(mb, u) for mb, u in big if mb >= 50 and not u.startswith(".claude")]
    if big:
        out += ["## Large untracked folders (check before deleting; maybe ignore them instead)"]
        out += [f"- {fmt_mb(mb):>8}  {u}" for mb, u in big] + [""]

    # stale docs nobody points at
    cutoff = now().timestamp() - stale_days * 86400
    tracked = git(root, "ls-files").splitlines()
    docs = [p for p in tracked if re.match(r"docs/(research|prototypes|notes|scratch)/", p)]
    texts = None
    lonely = []
    for doc in docs:
        last = git(root, "log", "-1", "--format=%ct", "--", doc).strip()
        if not last or int(last) > cutoff:
            continue
        if texts is None:
            texts = []
            for p in tracked:
                if p.endswith((".md", ".txt", ".gd", ".rs", ".ts", ".py", ".html")):
                    try:
                        texts.append((p, (root / p).read_text(encoding="utf-8", errors="ignore")))
                    except OSError:
                        pass
        stem = Path(doc).name if not doc.startswith("docs/prototypes/") else doc.split("/")[2]
        if not any(stem in text for p, text in texts if p != doc):
            lonely.append(doc)
    if lonely:
        out += [f"## Docs untouched for {stale_days}+ days that no other file mentions ({len(lonely)})",
                "Candidates to archive or delete; read the titles before deciding."]
        out += [f"- {d}" for d in lonely[:40]]
        if len(lonely) > 40:
            out.append(f"- … and {len(lonely) - 40} more")
        out.append("")
    try:
        free = os.statvfs(root)
        out.append(f"Disk free: {fmt_mb(free.f_bavail * free.f_frsize // 2**20)}")
    except OSError:
        pass
    print("\n".join(out))
    return 0


# --- calibration ------------------------------------------------------------

def _median(values):
    values = sorted(values)
    if not values:
        return None
    mid = len(values) // 2
    return values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2


def _session_calls(path):
    """Main-thread model calls and user prompts of one transcript, in order."""
    calls, prompts, seen = [], [], set()
    with path.open("rb") as fh:
        for raw in fh:
            if b'"assistant"' not in raw and b'"role":"user","content":"' not in raw:
                continue
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if rec.get("isSidechain"):
                continue
            text = _genuine_user_text(rec)
            if text:
                prompts.append((len(calls), text))
                continue
            if rec.get("type") != "assistant":
                continue
            msg = rec.get("message") or {}
            usage = msg.get("usage") or {}
            if not usage or (msg.get("id") and msg["id"] in seen):
                continue
            if msg.get("id"):
                seen.add(msg["id"])
            created = usage.get("cache_creation") or {}
            calls.append({
                "model": msg.get("model") or "",
                "ts": parse_ts(rec.get("timestamp")),
                "ctx": sum(usage.get(k) or 0 for k in
                           ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")),
                "write": usage.get("cache_creation_input_tokens") or 0,
                "w1h": created.get("ephemeral_1h_input_tokens") or 0,
                "w5m": created.get("ephemeral_5m_input_tokens") or 0,
            })
    return calls, prompts


def cmd_calibrate(args):
    """Measure F, R, cache lifetime, breaks and correction rates from old sessions."""
    quiet = "--quiet" in args
    days = next((int(a.split("=", 1)[1]) for a in args if a.startswith("--days=")), 30)
    limit = next((int(a.split("=", 1)[1]) for a in args if a.startswith("--limit=")), 40)
    project = next((a.split("=", 1)[1] for a in args if a.startswith("--project=")), None)
    base = project_dir_for(Path(project).resolve()) if project else PROJECTS
    cutoff = now().timestamp() - days * 86400
    files = [p for p in base.rglob("*.jsonl")
             if "subagents" not in p.parts and p.stat().st_mtime > cutoff]
    files = sorted(files, key=lambda p: p.stat().st_size, reverse=True)[:limit]

    first, growth, w1h, w5m, horizons, models = [], [], 0, 0, [], {}
    breaks = rewritten = used = 0
    buckets = {"<100k": [0, 0], "100-300k": [0, 0], ">300k": [0, 0]}
    for path in files:
        calls, prompts = _session_calls(path)
        if len(calls) < 5:
            continue
        used += 1
        first.append(calls[0]["ctx"])
        if len(calls) >= 15:
            growth.append(calls[14]["ctx"] - calls[0]["ctx"])
        for c in calls:
            if c["model"].startswith("claude-"):
                models[c["model"]] = models.get(c["model"], 0) + 1
        w1h += sum(c["w1h"] for c in calls)
        w5m += sum(c["w5m"] for c in calls)
        since_break = 0
        for prev, cur in zip(calls, calls[1:]):
            since_break += 1
            gap = (cur["ts"] - prev["ts"]).total_seconds() if prev["ts"] and cur["ts"] else 0
            if gap > 3600 and prev["ctx"] >= GUARD_TOKENS:
                breaks += 1
                rewritten += cur["write"]
                horizons.append(since_break)
                since_break = 0
        for index, text in prompts:
            if index >= len(calls):
                continue
            ctx = calls[index]["ctx"]
            key = "<100k" if ctx < 100_000 else "100-300k" if ctx < 300_000 else ">300k"
            buckets[key][0] += 1
            buckets[key][1] += int(bool(CORRECTION.search(text)))

    if not used:
        print("no sessions with enough turns to calibrate from", file=sys.stderr)
        return 1
    one_hour = w1h >= w5m
    model = max(models, key=models.get) if models else ""
    result = {
        "measured_at": now().isoformat(),
        "sessions": used,
        "fresh_tokens": int(_median(first) + 3_000),  # + a typical extract
        "relearn_tokens": int(_median(growth) or RELEARN_TOKENS),
        "write_price": 2.0 if one_hour else 1.25,
        "model": model,
        "cache_minutes": 55 if one_hour else 4,
        "breaks_on_large_context": breaks,
        "tokens_rewritten_after_breaks": rewritten,
        "turns_between_breaks_median": _median(horizons),
        "correction_rate": {k: (round(v[1] / v[0], 3) if v[0] else None, v[0])
                            for k, v in buckets.items()},
    }
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    CAL_PATH.write_text(json.dumps(result, indent=2))
    (STATE_DIR / "calibrating").unlink(missing_ok=True)
    if quiet:
        return 0
    f_, r_, w_ = result["fresh_tokens"], result["relearn_tokens"], result["write_price"]
    rp = read_price(model)
    def payoff(ctx):
        return (f_ + r_) * w_ / ((ctx - f_) * rp)

    rates = ", ".join(f"{k}: {f'{v[0]:.1%}' if v[0] is not None else '-'} of {v[1]} prompts"
                      for k, v in result["correction_rate"].items())
    print("\n".join([
        f"Calibrated from {used} sessions (the largest {limit} of the last {days} days).",
        f"Saved to {CAL_PATH}.", "",
        "What a reset costs",
        f"  A primed fresh session starts at ~{f_ // 1000}k tokens and re-reads up to "
        f"~{r_ // 1000}k more while it gets going.",
        f"  Your cache lives {'1 hour' if one_hour else '5 minutes'}: writing it costs {w_}x "
        f"plain input, reading it {rp}x ({model or 'unknown model'}, the one you use most).", "",
        "When a reset pays off (cache still warm)",
        f"  at 200k context: after ~{payoff(200_000):.0f} turns; at 400k: ~{payoff(400_000):.0f}; "
        f"at 700k: ~{payoff(700_000):.0f}.",
        f"  The hook stays quiet while it would take more than {MAX_PAYOFF_TURNS:.0f} turns.", "",
        "What breaks cost you",
        f"  {breaks} times a large session sat idle past the cache and was resumed, "
        f"re-writing {rewritten / 1e6:.1f}M tokens.",
        f"  Median {result['turns_between_breaks_median'] or 0:.0f} turns between such breaks.", "",
        "Accuracy at long contexts (weak signal: prompts that read as corrections)",
        f"  {rates}",
    ]))
    return 0


def maybe_autocalibrate():
    """Start a background calibration once if none exists or it is stale."""
    measured = parse_ts(CAL.get("measured_at")) if CAL else None
    if measured and (now() - measured).days < CAL_MAX_DAYS:
        return
    marker = STATE_DIR / "calibrating"
    try:
        if marker.exists() and now().timestamp() - marker.stat().st_mtime < 86400:
            return
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        marker.touch()
        subprocess.Popen(["nice", "-n", "15", sys.executable, str(Path(__file__).resolve()),
                          "calibrate", "--quiet"], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        pass


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd == "guard":
            return cmd_guard()
        if cmd == "session-start":
            return cmd_session_start()
        if cmd == "pre-compact":
            return cmd_pre_compact()
    except Exception as exc:  # a hook must never break the user's prompt
        print(f"context-saver {cmd}: {exc}", file=sys.stderr)
        return 0
    if cmd == "save-handoff":
        return cmd_save_handoff()
    if cmd == "extract":
        detail = next((a.split("=", 1)[1] for a in rest if a.startswith("--detail=")), "talk")
        if detail not in DETAILS:
            print(f"--detail must be one of {', '.join(DETAILS)}", file=sys.stderr)
            return 2
        args = [a for a in rest if not a.startswith("--")]
        return cmd_extract(args[0] if args else "", conversation="--conversation" in rest,
                           detail=detail)
    if cmd == "status":
        return cmd_status(rest[0] if rest else None)
    if cmd == "cleanup":
        return cmd_cleanup(rest)
    if cmd == "calibrate":
        return cmd_calibrate(rest)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
