# Review, fix, hand off, archive (Steps 9–12)

## Step 9: Spawn the reviewer and request review

The reviewer is spawned **only after verify passes**. Spawning earlier (e.g., at Step 6) gives a teammate sitting on a fully-loaded `/rev3`-capable persona enough context to do unsolicited "harmless" spot-checks before the implementation is even done. Spawn-at-review-time keeps the reviewer's window of action narrow and intentional.

Read `agents/reviewer-rev3.md` from this skill's directory. Spawn one reviewer teammate named `reviewer` with `model: sonnet`. The spawn prompt = body of `agents/reviewer-rev3.md` followed by:

```
You are the reviewer.

Worktree: <worktree-path>
Plan: <plan_dir>/  (mode: <plan_mode>)
Base branch: <base-branch> (typically main)

Verify has passed. Run /rev3 against the diff between HEAD and the base branch and report findings to me. Do not start until you have read this entire prompt; do not run /rev1, /rev2, or any other review tool.
```

Wait for the reviewer's findings report.

## Step 10: Triage and fix

The reviewer returns a single JSON object (see `agents/reviewer-rev3.md` and `/review-work`'s "Output contract"). Triage is mechanical — iterate the `consensus_findings` array (preferred when present; otherwise the union of `agents[*].findings`) and route each by `severity`:

| Severity | Default action |
|---|---|
| `critical` | File a fix task. No discretion — these block merge. |
| `high` | File a fix task unless the finding is clearly wrong; if you skip, append a **Decisions** entry to `team-notes.md` explaining why. |
| `medium` | File a fix task by default; skip only if low confidence (`confidence: "low"`) or out-of-scope per the change spec. Skips → **Decisions** entry. |
| `low` | Skip by default; mention in the Step 11 handoff summary only. |

For each finding you action, create a fix task in `team-notes.md` (new cluster `T-fix-<n>` with `after: (none — review fix)` and the footprint derived from `finding.file`). Then return to Step 7 to coordinate the fixes.

**Trivial-fix exception.** If a finding's fix is ≤3 lines in a single file and unambiguous (typo, missing import, obvious off-by-one), the lead may apply it directly instead of spawning a fix task. Append a **Decisions** entry to `team-notes.md` noting the inline fix and the finding it addresses. Anything larger — multi-file, refactor, new logic — must go through a fix-impl, even if it feels fast to do yourself.

**Drift guard.** If you find yourself making more than 5 Edit/Write calls in a row without delegating, stop. You are doing implementer work. Spawn a `fix-impl` for the remaining changes — the lead's job is coordination, not patching. Observed past failure: one lead made 760 Edit/Write calls and hit 7 auto-compacts, losing context the team needed.

If the reviewer returned non-JSON (a one-line failure message — see the reviewer persona), treat it as a review failure: stop the team and escalate to the user with the message.

Wait for fix tasks to complete and verify to pass again.

**One review round only.** After the fix tasks complete, do not re-trigger `/rev3`. If the reviewer caught something so deep that fixing it surfaces new issues, hand back to the user with a clear note.

## Step 11: Handoff

Present to the user:
- Summary of changes (high level, 3-5 bullets)
- Cumulative diff stats (`git diff --stat <base>..HEAD`)
- Reviewer findings: filed / skipped / outcomes (pull from the `## Decisions` log for skip rationale)
- Decision log highlights — read the `## Decisions` section of `team-notes.md` and surface the non-routine calls the team made (Step 4b rewrites, escalation resolutions, dropped findings). Keep it to 3–6 lines.
- Verify status (passed)

Ask:

> Ready to ship. Two options:
> 1. Merge to `main` and clean up the worktree
> 2. Push the branch and open a PR (I will use `gh`)
> Which? [1]

Execute the user's choice. On merge, delete the worktree per the `using-git-worktrees` skill. On PR, push and run `gh pr create` with a body summarizing the change.

## Step 12: Archive

**openspec mode only.** Invoke `/opsx:archive <change-id>` to move the change to `openspec/changes/archive/` and update canonical specs. If spec-flow is present and configured a roadmap, update the roadmap entry to "Shipped" with date and archive path.

**plain mode.** Skip archive. If the user wants the plan moved to an "archive" or "shipped" location, ask where it should go (e.g. `docs/plans/archive/`); otherwise leave the plan doc where it is. Mention in the handoff that no automated archive ran.

Confirm to the user that archive (or its plain-mode equivalent) is complete.

## Failure modes

- **Teammate stops on error:** message the teammate with new instructions, or spawn a replacement.
- **Implementer guesses instead of escalating:** in your reply, remind them of the escalation rule. Consider tightening the spawn prompt for future runs.
- **Git contention causes a bad commit:** the worktree is disposable on merge or discard; roll back via `git reset` or recreate the worktree if needed.
- **You drift into doing implementation yourself:** stop. Re-read this skill. Send the work back to the implementer pool.

## Cleanup

When the user has confirmed the run is complete (post-archive), shut down teammates one by one, then run team cleanup. Always do team cleanup from the lead session.
