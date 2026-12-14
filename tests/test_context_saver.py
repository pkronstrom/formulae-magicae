"""context-saver: the cache guard, the nudge, auto-prime after /clear, extract and cleanup."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

SAVER = Path(__file__).resolve().parents[1] / "skills/context-saver/scripts/context_saver.py"


def ts(minutes_ago: float) -> str:
    when = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
    return when.isoformat().replace("+00:00", "Z")


def assistant(minutes_ago, ctx, content=None):
    return {
        "type": "assistant", "timestamp": ts(minutes_ago),
        "message": {"role": "assistant", "content": content or [{"type": "text", "text": "ok"}],
                    "usage": {"input_tokens": 10, "cache_read_input_tokens": ctx - 10,
                              "cache_creation_input_tokens": 0}},
    }


def user(minutes_ago, text):
    return {"type": "user", "timestamp": ts(minutes_ago),
            "message": {"role": "user", "content": text}}


@pytest.fixture
def env(tmp_path):
    projects = tmp_path / "projects"
    cwd = tmp_path / "repo"
    cwd.mkdir()
    env = dict(os.environ)
    env.update(
        CLAUDE_PROJECTS_DIR=str(projects),
        CLAUDE_SESSIONS_DIR=str(tmp_path / "sessions"),
        CONTEXT_SAVER_STATE_DIR=str(tmp_path / "state"),
        CONTEXT_SAVER_COMMAND="/context-saver:context-saver",
        CONTEXT_SAVER_CONTEXT_WINDOW="1000000",
        CONTEXT_SAVER_AUTOCALIBRATE="0",
    )
    project_dir = projects / ("-" + str(cwd).strip("/").replace("/", "-").replace(".", "-").replace("_", "-"))
    project_dir.mkdir(parents=True)
    return {"env": env, "cwd": cwd, "dir": project_dir}


def write_transcript(env, session, records):
    path = env["dir"] / f"{session}.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in records))
    return path


def run(env, *args, stdin=None):
    return subprocess.run([sys.executable, str(SAVER), *args], input=stdin, text=True,
                          capture_output=True, cwd=env["cwd"], env=env["env"])


def hook(env, command, session, path):
    payload = json.dumps({"session_id": session, "transcript_path": str(path), "cwd": str(env["cwd"])})
    result = run(env, command, stdin=payload)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout) if result.stdout.strip() else None


def test_guard_blocks_once_after_cache_expiry_then_lets_through(env):
    path = write_transcript(env, "s1", [user(90, "hi"), assistant(80, 400_000)])
    first = hook(env, "guard", "s1", path)
    assert first["decision"] == "block"
    assert "400k" in first["reason"] and "/clear" in first["reason"]
    second = hook(env, "guard", "s1", path)
    assert second is None or "decision" not in second


def test_guard_ignores_small_or_warm_sessions(env):
    small = write_transcript(env, "s2", [assistant(120, 20_000)])
    assert hook(env, "guard", "s2", small) is None
    warm = write_transcript(env, "s3", [assistant(5, 400_000)])
    out = hook(env, "guard", "s3", warm)
    assert out is None or "decision" not in out  # a warm cache may get a nudge, never a block


def test_guard_stays_quiet_after_an_idle_compaction(env):
    boundary = {"type": "system", "subtype": "compact_boundary", "timestamp": ts(70),
                "compactMetadata": {"trigger": "auto", "preTokens": 400_000, "postTokens": 28_000}}
    path = write_transcript(env, "s4", [user(130, "hi"), assistant(125, 400_000), boundary])
    assert hook(env, "guard", "s4", path) is None
    status = json.loads(run(env, "status", str(path)).stdout)
    assert status["context"] == 28_000
    assert status["last_compaction"]["before"] == 400_000


def test_nudge_names_running_major_subagent_and_command(env):
    launch = assistant(30, 700_000, [{"type": "tool_use", "id": "toolu_A1", "name": "Agent",
                                      "input": {"description": "deep port", "model": "opus"}}])
    launched = {"type": "user", "timestamp": ts(30), "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "toolu_A1",
         "content": "Async agent launched successfully. agentId: abc123"}]}}
    path = write_transcript(env, "s4", [launch, launched, assistant(1, 700_000)])
    out = hook(env, "guard", "s4", path)
    text = out["hookSpecificOutput"]["additionalContext"]
    assert "deep port" in text and "Major" in text and "/context-saver:context-saver handoff" in text


def test_no_nudge_while_a_reset_would_not_pay_off(env):
    # 120k: a reset would take ~22 turns to pay off, past the default 20
    path = write_transcript(env, "s9", [assistant(1, 120_000)])
    assert hook(env, "guard", "s9", path) is None


def test_cheaper_cache_reads_make_a_reset_pay_off_later(env):
    # 200k: at the standard 0.1x read a reset pays off in ~11 turns; at Opus 5.5's 0.05x, ~22
    standard = write_transcript(env, "std", [assistant(1, 200_000)])
    assert hook(env, "guard", "std", standard) is not None
    opus = assistant(1, 200_000)
    opus["message"]["model"] = "claude-opus-5-5"
    cheap_reads = write_transcript(env, "opus", [opus])
    assert hook(env, "guard", "opus", cheap_reads) is None


def test_extract_keeps_final_reply_whole_and_points_at_subagent_logs(env):
    launch = assistant(30, 300_000, [{"type": "tool_use", "id": "toolu_C3", "name": "Agent",
                                      "input": {"description": "deep port", "model": "opus"}}])
    launched = {"type": "user", "timestamp": ts(30), "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "toolu_C3",
         "content": "Async agent launched successfully. agentId: ghi789"}]}}
    final = "x" * 2000 + " Should I commit and install it?"
    old = write_transcript(env, "old", [launch, launched,
                                        assistant(1, 300_000, [{"type": "text", "text": final}])])
    log = env["dir"] / "old" / "subagents" / "agent-ghi789.jsonl"
    log.parent.mkdir(parents=True)
    log.write_text("{}\n")
    out = run(env, "extract", str(old))
    assert out.returncode == 0, out.stderr
    assert "Should I commit and install it?" in out.stdout and str(log) in out.stdout


def test_background_shell_counts_as_running_until_its_notice(env):
    launch = assistant(5, 700_000, [{"type": "tool_use", "id": "toolu_D4", "name": "Bash",
                                     "input": {"command": "tour", "description": "daylight tour",
                                               "run_in_background": True}}])
    started = {"type": "user", "timestamp": ts(5), "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "toolu_D4",
         "content": "Command running in background with ID: b123"}]}}
    path = write_transcript(env, "s8", [launch, started, assistant(1, 700_000)])
    text = hook(env, "guard", "s8", path)["hookSpecificOutput"]["additionalContext"]
    assert "daylight tour" in text and "background shell" in text
    stop = assistant(1, 700_000, [{"type": "tool_use", "id": "toolu_E5", "name": "TaskStop",
                                   "input": {"task_id": "b123"}}])
    stopped = write_transcript(env, "s10", [launch, started, stop, assistant(1, 700_000)])
    out = hook(env, "guard", "s10", stopped)
    assert out is None or "daylight tour" not in out["hookSpecificOutput"]["additionalContext"]


def test_finished_subagent_is_not_running(env):
    launch = assistant(30, 700_000, [{"type": "tool_use", "id": "toolu_B2", "name": "Agent",
                                      "input": {"description": "deep port", "model": "opus"}}])
    launched = {"type": "user", "timestamp": ts(30), "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "toolu_B2", "content": "agentId: def456"}]}}
    done = user(2, "<task-notification><tool-use-id>toolu_B2</tool-use-id>"
                   "<status>completed</status></task-notification>")
    path = write_transcript(env, "s5", [launch, launched, done, assistant(1, 700_000)])
    text = hook(env, "guard", "s5", path)["hookSpecificOutput"]["additionalContext"]
    assert "deep port" not in text


def test_clear_primes_from_the_session_this_process_ran(env):
    old = write_transcript(env, "old", [user(30, "make the hunters chase"), assistant(29, 300_000)])
    write_transcript(env, "other", [user(1, "unrelated parallel work"), assistant(1, 300_000)])
    hook(env, "guard", "old", old)  # the old session's last prompt records it
    new = write_transcript(env, "new", [])
    out = hook(env, "session-start", "new", new)
    text = out["hookSpecificOutput"]["additionalContext"]
    assert "make the hunters chase" in text and "unrelated parallel work" not in text


def test_clear_loads_saved_handoff_once(env):
    old = write_transcript(env, "old", [assistant(2, 300_000)])
    hook(env, "guard", "old", old)
    saved = run(env, "save-handoff", stdin="Goal: ship the valley.")
    assert saved.returncode == 0, saved.stderr
    new = write_transcript(env, "new", [])
    text = hook(env, "session-start", "new", new)["hookSpecificOutput"]["additionalContext"]
    assert "Goal: ship the valley." in text
    assert not (env["dir"] / "context-saver" / "handoff-old.md").exists()


def test_extract_skips_noise(env):
    old = write_transcript(env, "old", [
        user(10, "real request"),
        user(9, "<task-notification>XYZZY-relay</task-notification>"),
        assistant(8, 100_000, [{"type": "text", "text": "the reply"}]),
    ])
    out = run(env, "extract", str(old))
    assert out.returncode == 0, out.stderr
    assert "real request" in out.stdout and "XYZZY-relay" not in out.stdout and "the reply" in out.stdout


def test_cleanup_lists_merged_worktree_and_deletes_nothing(env, tmp_path):
    repo = env["cwd"]
    git = lambda *a, cwd=repo: subprocess.run(["git", "-C", str(cwd), *a], check=True,
                                              capture_output=True, text=True)
    git("init", "-q", "-b", "main")
    git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "root")
    wt = tmp_path / "wt"
    git("worktree", "add", "-q", "-b", "done", str(wt))
    out = run(env, "cleanup")
    assert out.returncode == 0, out.stderr
    assert "git worktree remove" in out.stdout and str(wt) in out.stdout
    assert wt.exists()


def test_foreground_result_mentioning_an_agent_id_closes_the_agent(env):
    launch = assistant(30, 700_000, [{"type": "tool_use", "id": "toolu_C3", "name": "Agent",
                                      "input": {"description": "relay", "model": "opus"}}])
    result = {"type": "user", "timestamp": ts(29), "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "toolu_C3", "content": "Done. worker agentId: zz9"}]}}
    path = write_transcript(env, "s6", [launch, result, assistant(1, 700_000)])
    text = hook(env, "guard", "s6", path)["hookSpecificOutput"]["additionalContext"]
    assert "relay" not in text


def test_clear_without_a_process_record_does_not_guess_between_sessions(env):
    write_transcript(env, "a", [user(5, "work in a"), assistant(5, 300_000)])
    write_transcript(env, "b", [user(4, "work in b"), assistant(4, 300_000)])
    new = write_transcript(env, "new", [])
    text = hook(env, "session-start", "new", new)["hookSpecificOutput"]["additionalContext"]
    assert "Could not tell" in text and "work in" not in text


def test_cleanup_keeps_worktree_with_untracked_files(env, tmp_path):
    repo = env["cwd"]
    git = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)
    git("init", "-q", "-b", "main")
    git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "root")
    wt = tmp_path / "wt"
    git("worktree", "add", "-q", "-b", "wip", str(wt))
    (wt / "new-work.txt").write_text("not committed")
    out = run(env, "cleanup")
    assert "git worktree remove" not in out.stdout and "untracked files only" in out.stdout


def test_calibrate_measures_breaks_and_saves(env):
    records = [user(300, "start")] + [assistant(300 - i, 150_000 + i * 1000) for i in range(20)]
    records.append(assistant(100, 200_000))  # a two-hour break with a large context
    write_transcript(env, "long", records)
    out = run(env, "calibrate", "--days=1")
    assert out.returncode == 0, out.stderr
    assert "1 times a large session" in out.stdout
    saved = json.loads((Path(env["env"]["CONTEXT_SAVER_STATE_DIR"]) / "calibration.json").read_text())
    assert saved["sessions"] == 1 and saved["fresh_tokens"] > 150_000


def test_completion_queued_mid_turn_closes_the_agent(env):
    launch = assistant(30, 700_000, [{"type": "tool_use", "id": "toolu_D4", "name": "Agent",
                                      "input": {"description": "deep review", "model": "opus"}}])
    launched = {"type": "user", "timestamp": ts(30), "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "toolu_D4",
         "content": "Async agent launched successfully. agentId: q1"}]}}
    queued = {"type": "attachment", "timestamp": ts(3), "attachment": {"type": "queued_command",
              "prompt": "<task-notification><tool-use-id>toolu_D4</tool-use-id>"
                        "<status>completed</status></task-notification>"}}
    path = write_transcript(env, "s7", [launch, launched, queued, assistant(1, 700_000)])
    text = hook(env, "guard", "s7", path)["hookSpecificOutput"]["additionalContext"]
    assert "deep review" not in text


def test_conversation_keeps_talk_and_tool_names_not_reports(env):
    old = write_transcript(env, "old", [
        user(10, "make the lake round"),
        assistant(9, 100_000, [{"type": "text", "text": "Rounding it.\\n```\\nbig code\\n```"},
                               {"type": "tool_use", "id": "toolu_F6", "name": "Edit",
                                "input": {"file_path": "/repo/lake.gd"}}]),
        user(8, '<agent-message from="x" summary="Lake done">LONG-REPORT-BODY</agent-message>'),
    ])
    out = run(env, "extract", "--conversation", str(old))
    assert out.returncode == 0, out.stderr
    text = Path(out.stdout.splitlines()[0]).read_text()
    assert "make the lake round" in text and "Edit: /repo/lake.gd" in text
    assert "Lake done" in text and "LONG-REPORT-BODY" not in text and "big code" not in text
    brief = run(env, "extract", "--conversation", "--detail=user", str(old))
    text = Path(brief.stdout.splitlines()[0]).read_text()
    assert "make the lake round" in text and "Edit:" not in text and "Lake done" not in text


def test_pre_compact_saves_talk_and_steers_summary_then_compact_start_points_at_it(env):
    path = write_transcript(env, "s11", [user(5, "keep the shoreline round"), assistant(4, 300_000)])
    payload = json.dumps({"session_id": "s11", "transcript_path": str(path), "cwd": str(env["cwd"]),
                          "trigger": "auto", "custom_instructions": None})
    out = run(env, "pre-compact", stdin=payload)
    assert out.returncode == 0, out.stderr
    saved = env["dir"] / "context-saver" / "conversation-s11-talk.md"
    assert "keep the shoreline round" in saved.read_text()
    assert str(saved) in out.stdout and "own words" in out.stdout
    start = run(env, "session-start", stdin=json.dumps(
        {"session_id": "s11", "transcript_path": str(path), "cwd": str(env["cwd"]), "source": "compact"}))
    assert str(saved) in json.loads(start.stdout)["hookSpecificOutput"]["additionalContext"]
