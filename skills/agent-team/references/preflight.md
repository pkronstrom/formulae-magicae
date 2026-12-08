# Preflight (Step 1)

## Step 1: Preflight

**Activation contract.** Expected form is `/agent-team start <plan-source>`. If args are missing or look like a directive ("do bigger work…"), list candidate plan sources (`ls openspec/changes/`, `ls docs/plans/`, `ls plans/`) and ask the user which one. Do not guess.

**Session freshness check.** Agent-team runs are long and the implementer prompts (~7 KB each) bloat the parent session's context. If the current session is older than ~24 h or has been auto-compacted already (the conversation summary banner is a tell), strongly suggest the user open a fresh session and re-invoke. A compacted parent makes mid-flight coordination unreliable and you only get one team per session — re-spawning after a failure is expensive.

### Step 1a: Detect input mode

Resolve the plan source the user gave you:

1. If it matches an existing directory under `openspec/changes/<arg>/` → set `plan_mode = openspec`, `plan_dir = openspec/changes/<arg>`, `change_id = <arg>`.
2. Else if it is a path to a directory that exists → set `plan_mode = plain`, `plan_dir = <arg>`. Look for `tasks.md` inside; if absent, look for any `.md` file with `- [ ]` checkboxes and treat that as the task source.
3. Else if it is a path to a single `.md` file that exists → set `plan_mode = plain`, `plan_file = <arg>`, `plan_dir = $(dirname <arg>)`. The task list lives in this file.
4. Else → list candidates and ask which the user meant.

Also note `task_source` — the specific file the task checkboxes live in (`<plan_dir>/tasks.md` for openspec, or whichever file you picked for plain). `tasks.md` is canonical for openspec mode; for plain mode, prefer creating `<plan_dir>/tasks.md` if it doesn't exist yet (see Step 1c).

### Step 1b: Openspecify nudge (plain mode only)

If `plan_mode = plain`, surface the option to upgrade before spawning the team. Spec-flow / OpenSpec gives you stronger Step 4b auditing (spec vs task body), a clean archive flow, and a roadmap entry — none of which exist for a plain plan doc. Ask the user (use `AskUserQuestion`):

> This is a plain plan doc. Want to convert it to an OpenSpec change first (stronger spec-vs-task auditing, archive flow, roadmap entry)? Or proceed as-is?
>
> - **Convert via /spec-flow** (Recommended for non-trivial plans): I'll hand the plan to `/spec-flow` and we'll come back to `/agent-team` once `openspec/changes/<id>/` is seeded.
> - **Proceed as plain**: Skip the upgrade and run the team against the plan as-is. Step 4b will degrade to a plan-internal consistency audit.

Default = **Convert via /spec-flow** for plans with >10 tasks or anything that touches multiple capabilities. Default = **Proceed as plain** for small, single-area plans where the conversion overhead outweighs the benefit. Tell the user your default in one line ("Plan is small/single-area; defaulting to proceed as plain — say so if you want to convert first") so they can override.

If the user picks **Convert**, exit this skill and invoke `/spec-flow` with the plan as input; the user can re-invoke `/agent-team start <new-change-id>` once the OpenSpec change is seeded.

If the user picks **Proceed**, continue with `plan_mode = plain`.

### Step 1c: Ensure a canonical task source

Implementers need a single file with `- [ ]` checkboxes that they tick to `[x]` as work progresses.

- **openspec mode**: `tasks.md` already exists in the change dir. Done.
- **plain mode, plan_dir contains `tasks.md`**: Done.
- **plain mode, single plan file with `- [ ]` checkboxes embedded**: Done — use the plan file itself as the task source.
- **plain mode, no checkboxes anywhere**: Pause. Ask the user to either edit the plan to add `- [ ]` lines for each task, or let you propose a task list extracted from the plan body. Do not proceed without a checkbox-bearing task source — implementers will not know what to claim.

### Step 1d: Environment + git-clean gate

Verify the environment. Abort with a clear message on any failure.

```bash
# openspec mode only:
openspec --version                                    # must succeed
test -d openspec/changes/<change-id>                  # change must exist

# both modes:
echo $CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS            # must be 1
claude --version                                      # 2.1.32 or later
```

**Git-clean gate (pre-spawn).** The plan directory must be free of uncommitted edits before the team starts. Otherwise the team will conflict with stale local work or commit the user's in-progress edits to its own branch.

```bash
git status --porcelain <plan_dir>/                    # must be empty
git status --porcelain                                # warn if non-empty elsewhere
```

If the plan directory is dirty, abort with the file list and ask the user to commit, stash, or discard before retrying. If other parts of the tree are dirty, warn but allow the user to proceed (they may carry unrelated work).

**openspec mode only:** Detect spec-flow — check for `openspec/.spec-flow.yaml`. If present, follow the spec-flow contract for verify commands and archive. If absent, fall back to vanilla OpenSpec primitives.

Warn the user that agent teams are experimental: session resumption with in-process teammates is broken; one team per session.
