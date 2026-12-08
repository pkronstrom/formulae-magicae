# Plan, worktree and team shape (Steps 2–4)

## Step 2: Read the plan

**openspec mode** — read in this order:
- `<plan_dir>/proposal.md`
- `<plan_dir>/design.md`
- `<plan_dir>/specs/<capability>/spec.md` (each capability)
- `<plan_dir>/tasks.md`

**plain mode** — read in this order:
- `<plan_dir>/README.md` if present (often the overview/intent)
- `<plan_dir>/design.md` or `<plan_dir>/architecture.md` if present
- Any other `.md` files in `<plan_dir>` that look like context/notes
- The `task_source` file (the one with `- [ ]` checkboxes — may be `tasks.md` or the single plan file)

Summarize the plan to the user in 3-5 sentences: scope, areas affected, approximate task count.

## Step 3: Worktree decision

Pick a `plan_slug` for branch/worktree naming:
- openspec mode → `plan_slug = <change-id>`.
- plain mode → derive from `plan_dir` basename or `plan_file` stem (e.g. `docs/plans/dark-mode.md` → `dark-mode`).

Ask the user:

> This plan has N tasks across M files. Default is to work in a new worktree (`agent-team/<plan_slug>` branch). For trivial plans you can stay in the current directory. Worktree or current dir? [worktree]

Default = worktree. If worktree, invoke the `superpowers:using-git-worktrees` skill to create it. All teammates will work in this worktree.

**Git-clean gate (post-worktree).** Re-run the clean check inside the new worktree before seeding the task list:

```bash
cd <worktree-path>
git status --porcelain <plan_dir>/                    # must be empty
git status --porcelain                                # must be empty
```

If anything is dirty (worktree creation can drag along untracked junk in some setups), abort and ask the user to investigate. Implementers must start from a clean tree so their `git status` discipline (see implementer prompt) actually works.

## Step 4: File-footprint annotation and dependency derivation

For each task in the `task_source`, determine the set of files it will touch. Use a combination of: explicit file mentions in the task description, capability spec deltas (openspec mode only), and your judgment from reading the design/plan body.

Maintain an in-memory annotated task list. For any pair of tasks whose footprints overlap on the same file, mark the later task as `depends_on` the earlier one — this serializes file edits and prevents two implementers from racing on one file.

If you cannot derive a clean partition (e.g., a single task touches the majority of files), pause and tell the user: this plan is not parallelizable as-is. Suggest either running implementation single-threaded or refactoring the task list into smaller atomic tasks first.

### Step 4b: Implementation-contract audit

Before seeding the team task list, audit each task body for internal consistency. Implementers will treat task text as ground truth; if it contradicts the spec/design, they will commit the wrong thing.

**openspec mode — "spec wins" audit.** Cross-check each task against the capability specs:

- **Touched files.** Do the files implied by the task body match the file footprint you derived? If the task says "edit `foo.py`" but the spec delta only describes behavior in `bar.py`, one of them is wrong.
- **API signatures.** If the task says "keep the function signature the same" but the spec requires a new input, that is a direct conflict — the spec wins.
- **Callers.** If the spec changes a function signature, list every caller. Either the task covers them or you need a follow-up task. Do not ship a half-migrated API.
- **Tests.** If the spec adds behavior, the task body must call for tests. If silent, add the test scope yourself.

When task text and spec disagree, **rewrite the task body to match the spec** before seeding. Note the rewrite in your handoff summary so the user knows `tasks.md` was authoritative-but-wrong.

**plain mode — "plan-internal consistency" audit.** There is no separate spec to cross-check against, so the audit is weaker. Check each task against the plan's overview / design sections (if present):

- **Plan-body consistency.** Does the task body reference files or behaviors that the plan's overview/design contradicts?
- **Missing tasks.** Does the plan describe a behavior that no task implements?
- **Untouched callers.** If a task changes a function used elsewhere, are the callers covered or is there an explicit out-of-scope note?
- **Tests.** If the plan implies behavior change, is testing called for somewhere in the task list?

When you find a gap in plain mode, either rewrite the task to match the plan body, add a missing task, or ask the user. Flag this to the user — plain mode catches less than openspec mode, and the user should know what audit fidelity they're getting.

If you find conflicts you cannot resolve (the spec/plan itself is ambiguous), pause and ask the user — do not seed a task that you know is contradictory.

### Step 4c: Team-size derivation

Don't always spawn 3 implementers. Size the team to the actual parallelism in the dep graph.

Walk the annotated task list as a topological schedule. At each step, count how many tasks are **ready** (all `depends_on` complete). Take the maximum across the whole schedule — call this the **parallel frontier**.

Team size = `min(parallel_frontier, 3, total_tasks)`.

- **Frontier = 1 AND total_tasks ≤ 5** → recommend the user run `/opsx:apply` single-threaded in this session instead of spawning a team. There is no parallelism to harvest and the coordination overhead (worktree, team-notes.md, claim board, progress loop, reviewer spawn) costs more than the work itself. Phrase it as: "This change is small + serial; team coordination would slow it down. Run /opsx:apply here instead? [Y/n]" — user can override.
- Frontier = 1, total_tasks > 5 → spawn 1 implementer. Skip team-coordination overhead but keep the lead as advisor + verifier; the diff size still benefits from a structured review at the end.
- Frontier = 2 → spawn 2.
- Frontier ≥ 3 → spawn 3. Hard cap; beyond 3 the peer-coordination noise outweighs parallelism gains.
- Total tasks ≤ 3 → spawn `total_tasks` regardless of frontier; a third teammate that does nothing is wasted cost.

Tell the user the derived size in one line ("Spawning N implementers; parallel frontier is K") so they can override if they have a reason.

### Step 4d: Verify-strategy decision

Three implementers share one worktree. Concurrent build/test runs fight over `target/`, `__pycache__`, `.pytest_cache`, `node_modules` state, test DB ports, and (for Cargo) the package lock — so task-local verify needs coordination.

**The lead decides the strategy once, here, based on project inspection:**

- Inspect for `Cargo.toml`, `build.gradle*`, `BUILD.bazel`, `pnpm-workspace.yaml`, large TS monorepo markers → **build-heavy** stack. Pick a verify command (e.g. `cargo build --quiet`, `pnpm -r build`).
- Inspect for `pyproject.toml` + pytest, plain `package.json` + jest, small projects with sub-10-second test runs → **test-light** stack. Pick the test command (`pytest -q`, `pnpm test`).
- If verify duration is unknown, do a quick sanity timing on a clean tree before spawning teammates.

Pick **one** of:

- **`mutex`** — implementers run a verify command before marking each task complete, wrapped in `flock` against `.team-buildlock` in the worktree root. Serialized, safe, gives early failure detection. Use this for build-heavy stacks where catching breakage at task-3 saves bisecting later.
- **`lead-only`** — implementers never run task-local verify. Lead runs full verify in Step 8. Use this for test-light stacks where verify is cheap, or when the build system is hostile to any kind of concurrency (rare).

Combine multiple verify commands under a **single** flock when the stack is mixed (e.g. Rust + TS). One lock acquisition per task is cheaper than two:

```bash
flock -x .team-buildlock bash -c "cargo check --workspace --quiet && npm --prefix client-web run typecheck"
```

Record the decision: `verify_strategy = mutex | lead-only`, `verify_cmd = <command>`. Both go into the implementer spawn prompts in Step 6.

**Exclude the buildlock from git.** Inside a worktree, `.git` is a **file** that points to `.git/worktrees/<plan_slug>/`, so the per-worktree exclude lives there — **not** at `.git/info/exclude`. Append from the main repo dir:

```bash
echo .team-buildlock >> .git/worktrees/<plan_slug>/info/exclude
```

Do not touch `.gitignore` — it is checked in.

### Step 4e: Cluster bundling (for >15 atomic tasks)

If the `task_source` has more than ~15 atomic sub-tasks, do not seed one team entry per sub-task — coordination noise drowns out the work. Group them into **clusters of 2–4 related sub-tasks** that share a file footprint or are tightly serialized within themselves. The dep graph and claim board live at the cluster level; individual sub-task checkboxes in the `task_source` are still ticked off as the implementer goes.

A cluster is "ready" when every cluster it depends on is `completed:`. One implementer claims one cluster at a time.

For ≤15 atomic tasks, skip clustering — the 1:1 mapping is fine.

### Step 4f: Baseline install + green-tree check

Before spawning teammates, prime the worktree once so implementers do not race on first-time package installs and so you catch a broken starting tree immediately:

```bash
# From the worktree root:
# Whatever the project's install commands are — examples:
npm --prefix client-web install
# uv sync   # or  pnpm install  / cargo fetch / etc.

# Then run the verify command you picked in Step 4d, once, single-threaded:
<verify_cmd>
```

If the green-tree check fails, **stop**. Something is wrong with the starting state; spawning the team will only multiply the failure. Investigate and fix (or abort the run) before continuing.
