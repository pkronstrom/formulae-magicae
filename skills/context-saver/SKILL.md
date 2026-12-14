---
name: context-saver
description: "Keep long, subagent-heavy sessions cheap: /context-saver check says whether now is a good point to hand off, /context-saver handoff writes a handoff at a cheap moment so the user can /clear, and /context-saver starts a fresh session from the previous one's log. Use when the [context-saver] hook says it is a cheap moment, when the user or a supervising agent asks whether to hand off, when the user asks to hand off, clear, or start fresh, or after a break in a large session."
---

# Context saver

A long session re-sends its whole context on every turn, and after a break longer
than the prompt-cache lifetime (about an hour) it re-writes all of it into the
cache. A fresh session that starts from a short handoff costs a small fraction of
either. This skill does the two halves of that move; the plugin's hooks tell you
when to do it.

Run the scripts with `python3 <skill>/scripts/context_saver.py <command>`.

## What the hooks do

- **Guard (every prompt).** After a break longer than the cache lifetime, if the
  context is large, the user's first prompt is blocked once with a warning. A
  second send goes through. You never see the blocked prompt.
- **Nudge (at most every 20 minutes once a fresh session would pay for itself within 20 turns;
  sooner, but not within 5 minutes, when the moment turns cheap).** You get a
  `[context-saver]` note with:
  - the context size;
  - which subagents you launched are still running, major or cheap;
  - uncommitted files and minutes since the last commit, in the starting repo
    and in the repos of the files you edited recently;
  - the break-even: a reset's one-time cost, its saving per turn, and the turns
    until it pays off;
  - quality signals, if any: corrections in the last 10 prompts, or two or more
    compactions;
  - a verdict: `cheap`, `soon` or `wait`. Follow its advice: on `cheap`, offer
  the handoff to the user in one line; otherwise offer it at the next checkpoint
  or when the major subagents have reported. Never interrupt a task in progress
  to offer it, and offer it at most once per verdict.
- **After `/clear`, the new session primes itself.** The hooks note which
  session each Claude process is running, so on `/clear` they know exactly which
  session was just cleared, even with several open in the same repo. They load
  its handoff if you saved one, and otherwise an extract of its log (the user's
  last messages, your last replies, subagents that never reported, files
  edited). `/clear` is a built-in command, so the expensive old context is never
  sent again. Set `CONTEXT_SAVER_AUTO=0` to get only a pointer instead.

- **Before compaction (manual, automatic or idle), the talk is saved.** The
  hook writes the conversation at the `talk` level next to the handoffs and asks
  the summary to keep the user's decisions in their own words and to end with
  the file's path. After compaction you are told the path again. For a detail
  the summary lost, give that file to a Haiku subagent with a specific question;
  do not read it yourself. A compaction counts as a reset: the hooks take the
  context size it left behind, so after an idle compaction the guard stays
  quiet and there is no need to `/clear`.

`context_saver.py status` prints what the hooks see for this session, as JSON.

## `/context-saver check`: is now a good point to hand off?

The user, or an agent that watches over this session, asks. The hooks see
numbers; you also know what they cannot: whether you are mid-task, waiting on the
user's answer, or about to commit.

1. Run `python3 <skill>/scripts/context_saver.py status`. If it cannot tell which
   session this is, pass this session's id or the start of it.
2. Weigh it with what you know:
   - `reset_pays_off_after_turns`: how many more turns you expect this work to
     take. Fewer than that and a reset does not pay; finish here.
   - The verdict and running subagents: `wait` means a major subagent's result
     would be lost.
   - Your own state: a step half done, a question to the user still open, a
     commit you were about to make.
3. Answer in at most three lines: **now**, **after X** (name the step, the commit
   or the subagent to wait for), or **not worth it** (with the payoff in turns).
   On **now**, offer `/context-saver handoff` in the same answer. Do not start the
   handoff unless asked.

## `/context-saver handoff`: in the session that is ending

1. **Sort what is in flight.** List the subagents you launched that have not
   reported.
   - **Major**: a Claude subagent that is not Haiku and is deep in a task whose
     result lives only in its context. If one is running and will finish within
     the hour, tell the user you will hand off when it reports, wait, and then
     continue from step 2 without being asked again. If it will take longer, hand
     off only if it writes its result to a file; record that file.
   - **Cheap**: Haiku wrappers and relays (for example `bureau:run`). Their
     knowledge is their brief and a worker id. Note each one in the handoff, then
     stop it.
   - **Long-lived subagents** (named teammates and other Claude subagents you
     keep sending work to) survive `/clear` and carry their own context. `status`
     lists each one's size. Any that will be needed again and hold more than
     about 100k: ask it with SendMessage to write its own short handoff to a file
     (what it knows, what is unverified, its next step), record that file, then
     stop it. The new session starts a fresh one from that file. Keep smaller
     ones running and record their names. Stop idle ones that will not be needed.
   - **External workers** (Codex or local models in bureau, background shells):
     they survive `/clear`. Record each id, its working directory and what it is
     doing.
2. **Write the handoff**, and keep it under about 60 lines. Write facts, not a
   story:
   - The goal, and where it stands.
   - Decisions made and corrections the user gave in this session, in their
     words where it matters.
   - Running workers: id, worktree or directory, task in one line, the report
     expected, and what is still unverified. Write one entry per cheap subagent
     you are stopping.
   - Uncommitted work: which checkouts, and why it is uncommitted.
   - The next steps, in order.
   - The files to read first.

   Save it with
   `python3 <skill>/scripts/context_saver.py save-handoff <<'EOF' … EOF`. If the
   project's instructions name a status file, update that file too.
3. **Stop the cheap subagents** and the large ones that wrote their handoff.
   Leave external workers running.
4. **Tell the user** in two lines: the handoff is saved, and typing `/clear` starts
   a fresh session that loads it by itself. You cannot run `/clear` yourself.

## `/context-saver`: in a fresh session

Usually nothing to run: after `/clear` the hook has already loaded a `[context-saver]`
handoff or extract. Start at step 3. Run the command by hand only when the
session was started some other way, or to load a different session.

1. If a `[context-saver]` handoff or extract was loaded when this session started, use it
   and skip to step 3.
2. Otherwise run `python3 <skill>/scripts/context_saver.py extract [session-id]`. With no
   id it takes the session this Claude process ran before this one, or else the
   newest other session in this project. It prints that session's
   handoff if one exists, its subagents that never reported, the user's last
   messages, your last replies and the files edited most recently. Do not open
   the old transcript itself. That is the cost this skill exists to avoid.
   - **For a long session**, when the handoff or extract leaves you unsure why
     things are as they are: run `extract --conversation --detail=user [session-id]`.
     It writes the session as talk only and prints the file and its size. Levels:
     `user` (the user's messages in full and the first lines of each reply; usually
     under 100k, where Haiku costs least), `talk` (whole replies without code, one
     line per tool call or subagent report) and `full` (plus the first lines of
     each tool result). Start with `user`; go up only for what it cannot answer.
     Give that file to one Haiku subagent: "Read this file. Return at most 60
     lines: the decisions made and the user's corrections and rejections, each
     with the user's exact words quoted; the open threads; the files and docs
     named as important. Mark anything you are unsure of." Use its answer; do not
     read the file yourself.
3. Check the live state the handoff points at: `git status` in the named
   checkouts, and the named external workers (for bureau, call `list` and then
   `status` for each one). A Claude subagent the old session kept running may
   still answer: reach it with SendMessage by the name the handoff records. If a
   handoff file stands in for a stopped one, start a fresh subagent from it. Do
   not restart a stopped `bureau:run` wrapper; collect its worker's result
   directly.
4. Tell the user in at most eight lines where things stand and what you will do
   next, then continue.

## `/context-saver calibrate`: measure the costs

Run `python3 <skill>/scripts/context_saver.py calibrate [--days=30] [--limit=40] [--project=DIR]`.
It reads the largest recent transcripts and measures:

- the cache lifetime in use (1 hour or 5 minutes), which sets the write price;
- the fresh-start size `F` (median first context, plus a typical extract);
- the re-learning cost `R` (median growth over a session's first 15 calls; this
  is an upper bound, because it includes real work);
- the breaks with a large context and the tokens re-written after them;
- the median number of turns between breaks;
- the correction rate by context size.

The hooks read the result from the state folder. With no calibration, or one more
than 14 days old, the guard starts a quiet background run by itself, at most once
a day. Until it finishes, defaults apply. Show the user the report, and say
plainly that the correction rate is a weak proxy. It only catches explicit
corrections ("no,", "I said", "still wrong"), so a flat rate is not evidence that
long contexts are fine.

## `/context-saver cleanup`: what this repo could shed

Run `python3 <skill>/scripts/context_saver.py cleanup [--into=BRANCH …] [--stale-days=N]`
from the repo. `--into` names the branches that count as merged (default `main`,
`master`). Use the project's integration branch too if it has one. The script
deletes nothing. It lists:

- worktrees that are merged and clean, with their size and the exact remove
  command;
- worktrees to keep, with their build output;
- merged branches without a worktree;
- build output in the main checkout, with the clean command for each;
- large untracked folders;
- docs under `docs/research|prototypes|notes|scratch` untouched for N days
  (default 14) that no other tracked file mentions.

Show the user the groups with their sizes, ask which to apply, and run only the
approved commands. Disk use reported by `du` can overstate the space you will
get back: APFS clones (`cp -c`) share blocks. Say so when the numbers matter. A
handoff is a good moment to offer this, because the work is at a checkpoint.

## Settings

The hooks read environment variables: `CONTEXT_SAVER_CACHE_MINUTES` (55),
`CONTEXT_SAVER_GUARD_TOKENS` (100000),
`CONTEXT_SAVER_MAX_PAYOFF_TURNS` (20: nudge once a reset pays for itself within this many turns), `CONTEXT_SAVER_CONTEXT_WINDOW`
(inferred: 1M once the context has passed 200k, else 200k),
`CONTEXT_SAVER_NUDGE_MINUTES` (20), the cost model `CONTEXT_SAVER_FRESH_TOKENS`,
`CONTEXT_SAVER_RELEARN_TOKENS`, `CONTEXT_SAVER_WRITE_PRICE`, `CONTEXT_SAVER_READ_PRICE`
(environment wins over calibration, calibration over defaults), `CONTEXT_SAVER_AUTOCALIBRATE`
(0 to never start a background calibration), `CONTEXT_SAVER_STATE_DIR` (`~/.cache/context-saver`), `CONTEXT_SAVER_AUTO`
(1: prime from the log after `/clear`; 0: only point at it), `CONTEXT_SAVER_COMMAND`
(the command the hooks name; inferred from the plugin install).

The hooks are Claude Code only. On other hosts the two modes still work, but
nothing reminds the agent to use them.
