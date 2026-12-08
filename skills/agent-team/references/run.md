# Seed, spawn, coordinate, verify (Steps 5–8)

## Step 5: Seed the team task list

The team task list is a **file** placed next to the plan: `<plan_dir>/team-notes.md`. (For a single plan file, place `team-notes.md` next to it in the same directory.) Do not try to encode 20+ tasks via `TaskCreate`; the harness's task list is for tracking **your** skill-step progress, not the team's per-task progress.

Use the template at `agents/team-notes-template.md` (in this skill's bundle) as a starting point. The seeded file must contain:

- Worktree path, branch, base commit, verify strategy + command
- A "How to use this file" block for implementers (claim discipline, escalation pointer)
- The dep graph (textual or ASCII is fine)
- One section per cluster (or per task, if not clustering), with: `after:` list, `claim:` line (initially `(open)`), file footprint, the full task body or sub-task IDs to consult in the `task_source`
- A **Status** block at the top that the lead will refresh during Step 7 (initially `(pending — team not yet spawned)`)

Commit the seeded `team-notes.md` to the worktree branch before spawning. Implementers will read this file as their source of truth for who-claims-what.

The `task_source` file's checkboxes remain canonical for sub-task completion; `team-notes.md` is the live claim + coordination board.

## Step 6: Spawn implementers (deterministic first-wave assignment)

Read the persona spawn-prompt file from this skill's directory:
- Read `agents/implementer-sonnet.md` — use its entire content as the spawn prompt body for each implementer.

Use the team size `N` derived in Step 4c. Spawn `N` implementer teammates named `impl-1` … `impl-N` (1 ≤ N ≤ 3) with `model: sonnet`.

**Pick the first wave.** From the seeded team task list, select `N` tasks with no unmet `depends_on`. Order by your judgment (longest / most-blocking first). Call them `T_1` … `T_N`.

Spawn prompt for `impl-N` = body of `agents/implementer-sonnet.md` followed by:

```
You are impl-N. The plan lives at `<plan_dir>/` (mode: <plan_mode>).
Task source: <task_source>
Team task list: <plan_dir>/team-notes.md
Worktree: <worktree-path>

Your first assignment is task <T_N.id>: <T_N.summary>.
The lead has already reserved this task for you in the team task list — do not claim a different one for your first task.

After this task is complete, switch to self-claim mode: pick the next ready task from the team task list yourself.

Verify strategy: <verify_strategy>           # "mutex" or "lead-only"
Verify command: <verify_cmd or "(none)">     # only set when strategy is "mutex"
```

Deterministic first-wave assignment eliminates the lost-claim race that occurs when teammates wake simultaneously and try to claim the same first task. Self-claim takes over once the team is past the cold start.

The reviewer is **not** spawned here — see Step 9.

## Step 7: Coordinate

### Step 7a: Offer a progress-snapshot loop

Right after spawn, ask the user:

> Print a team progress snapshot every 5 minutes? [Y/n]

Default = Y. If the user accepts, start a `loop`:

- Interval: `5m`
- Action: re-read `team-notes.md` + the `task_source`, then print a single compact snapshot to the user. Suggested format:

  ```
  📊 Team — <plan_slug>  (T+<mm:ss> since spawn)
  Tasks:    14/20 sub-tasks done (70%)  |  Clusters: 6/10 complete
  impl-1:   T-7 (started 07:53Z, 4 commits)
  impl-2:   T-12 (started 07:55Z, 1 commit)
  impl-3:   idle — waiting on T-9 (impl-1)
  Escalations pending: 0
  Last commit: a4f9c21 "feat(<plan_slug>): add protocol types" (impl-1, 2m ago)
  ```

- Generation strategy: run a small Bash one-liner like `grep -c '^- \[x\]' <task_source>` for counts, parse the `claim:` lines under each cluster in `team-notes.md` for owner status, and `git log --oneline -1 --since="6 minutes ago"` for recent activity.

- Quiet ticks: if nothing has changed since the previous snapshot (same commit count, same active claims), print a single line `📊 No changes since <hh:mm>Z`. Do not skip — silence is worse than "no changes" because the user cannot tell whether the loop is alive.

- Refresh the **Status** block at the top of `team-notes.md` with the same summary so anyone (user or implementer) reading the file sees a recent snapshot too.

If the user declines, skip the loop; they can still peek at `team-notes.md` themselves.

### Step 7b: Ongoing coordination

While teammates work:
- Monitor `team-notes.md` claim lines and inter-teammate messages.
- Reply to escalations from implementers in the format they send (`ESC <id>: …`). **Single decisive sentence**, optional one-line rationale. Do not say "consider both options" — that re-escalates to the implementer.
- If you suspect a systemic issue mid-implementation (e.g., multiple implementers escalating about the same ambiguity), you may wake the reviewer early to spot-check.
- If an implementer is idle waiting on a `depends_on`, that is expected; do nothing.
- Do not start implementing tasks yourself. Wait for teammates.

**Drift-detection checklist** — run these against `team-notes.md` + `git log` on every progress-loop tick. Each is a signal, not an automatic action; use judgment:

| Signal | What it likely means | Suggested action |
|---|---|---|
| A cluster has been `started:` for >20 min with zero commits | Implementer is stuck but not escalating | `SendMessage` that teammate: "any blockers?" |
| `task_source` `[x]` count has not increased over two consecutive ticks | Whole team stalled | Check escalations; check verify failures; ping the team |
| Files modified outside any cluster's listed footprint (look at `git diff --stat`) | Silent scope creep | Pause the offending teammate; surface to the user |
| Same task escalated twice (two `ESC <same-id>` lines) | Systemic ambiguity in the spec or task body | Consider waking the reviewer early to spot-check, or pause for a Step 4b re-audit |
| Same file appears in two implementers' active claims | Footprint partition was wrong | Pause one of them; reconcile the dep graph |

**Decision-log discipline.** When you make a non-routine judgment call — Step 4b rewrites, escalation resolutions, dropped reviewer findings, mid-flight strategy changes — append an entry to the `## Decisions` section of `team-notes.md` (template covers the format). Routine routing and standard answers do **not** belong there. The log flows into the Step 11 handoff so the user sees why the team did what it did.

**CWD / path discipline.** The lead session frequently runs Bash from the *parent* repo, not the worktree. To avoid the "I `cd`'d once, three commands later it surprised me" trap:

- Prefer `git -C <worktree-path> <cmd>` over `cd <worktree-path> && git <cmd>`.
- For npm/pnpm: use `--prefix <worktree-path>/<subdir>`.
- If you do need to be in the worktree for a multi-command sequence, set `cwd:` explicitly on each Bash call. Never rely on `cd` to persist.

## Step 8: Verify

When all tasks are marked complete, run the verify commands:
- **openspec mode**: if `openspec/.spec-flow.yaml` exists, run the commands listed under `verify:`. Otherwise fall back to project defaults below.
- **plain mode** (and openspec fallback): run a sensible default for the project (for example `pytest`, `pnpm test`, `cargo test`) — discover from `package.json`, `pyproject.toml`, or `Makefile`. If the plan body specified verify commands, use those instead.

If verify fails, file fix tasks (one per failure), assign back to the team task list, return to step 7. Maximum two verify-fix loops; if it still fails, escalate to the user.
