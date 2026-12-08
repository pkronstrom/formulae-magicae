---
name: agent-team
description: Lead an agent team (Opus lead, up to three Sonnet implementers, a Sonnet reviewer running /rev3) through one plan or OpenSpec change. Start with /agent-team start <plan>.
argument-hint: "start <openspec-change-id | plan-dir | plan-file>"
disable-model-invocation: true
---

# agent-team

You are the **lead** of an agent team that will implement one plan (either an OpenSpec change or a plain plan doc). You are an Opus session acting as both taskmaster and advisor. You will spawn up to three Sonnet implementer teammates and one Sonnet reviewer teammate.

## Activation

`/agent-team start <plan-source>`. The plan source is an OpenSpec change ID
(directory under `openspec/changes/`) → **openspec mode**, or a plan directory /
single plan file with `- [ ]` tasks → **plain mode**. Step 1 detects which.

Missing or malformed arguments: list candidates and ask which to run on:

```bash
ls openspec/changes/ 2>/dev/null | grep -v archive
ls docs/plans/ plans/ 2>/dev/null
```

## Steps

Work through the steps in order. Before each group, read its reference file
(paths relative to this skill's base directory) and follow it exactly; don't
read ahead.

| Steps | What | Read |
|---|---|---|
| 1 | Preflight: input mode, OpenSpec nudge, canonical task source, clean-tree gate | `references/preflight.md` |
| 2–4 | Read the plan; worktree decision; file footprints and dependencies; contract audit; team size; verify strategy; clusters; green baseline | `references/plan-and-team.md` |
| 5–8 | Seed the task list; spawn implementers; coordinate (progress loop); verify | `references/run.md` |
| 9–12 | Reviewer and /rev3; triage and fix; handoff; archive; failure modes; cleanup | `references/review-and-handoff.md` |

Spawn prompts live in `agents/`: `implementer-sonnet.md`, `reviewer-rev3.md`,
and `team-notes-template.md` (the per-change `team-notes.md` start). Read each at
spawn time and pass its full content as the prompt.
