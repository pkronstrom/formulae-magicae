# Think and reflect: thinking tools and reflection rituals

Turn two handoffs (`claude-code-personal-skills.md`: nine small skills;
`thinking-skills-handoff.md`: two routers with ~45 recipe files plus four lens
skills) into one repertoire that is easy to remember, reachable by agents without
bloating every session, and that keeps reflection records in an Obsidian vault.

Status: design v2 (2026-12-08), revised after a skill-design review, a
context-engineering audit, a Codex review, and web research on where each method
fits (`2026-12-08-think-reflect-research/`). Size **M**; becomes **L** if offers
need per-host tuning or the vault write path proves fragile.

## Intent

- **Memorable interface.** One word per family, typed first; the picker completes
  the rest. No single router that hides everything; no forty top-level commands.
- **Cheap auto-triggering.** Standing cost is two descriptions. A noticed moment
  produces a one-line offer, with no skill load. A method loads only on yes.
- **Reflection that accumulates.** Entries land in the vault in a light, fixed
  format so decisions get checked, debriefs chain, and the weekly review surfaces
  what is due.

### Non-goals

- No scheduler; reminders are a separate job.
- No vault-wide analysis unless the user scopes it (`reflect patterns`).
- No new note system: reuse the vault's existing daily-journal convention.

### Anti-goals (failure even if it works)

- Venting turned into an exercise, or a reflection interrupted by a framework.
- A coding session derailed by offers on routine choices.
- A method copied into two places that then drift.
- Anything personal (vault path, folder names, entries) in this public repo.
- A method presented with more evidence behind it than it has.

## Interface

Two names in the slash menu, nothing more:

```text
/think                         no argument: the map as a short grouped menu, then
                               "what's going on?"
/think <method> [subject]      run that method now        $think … in Codex
/reflect                       no argument: the five routines + "what's on your mind?"
/reflect <routine> [subject]   day | week | decision | debrief | patterns
/think ooda [on|off] [task]    one OODA pass · session mode on · off
```

| Piece | Kind | Description in context | Agent may start it |
|---|---|---|---|
| `think` | skill | yes | one-line offer from the description; loads on yes or when asked |
| `reflect` | skill | yes | only a one-line offer to log a decision; never writes unasked |

No per-method commands: methods are arguments, not names. Memorability comes from
two places instead: `argument-hint` on each skill shows the most-used choices while
typing (`[premortem|iceberg|bottleneck|cynefin|…] [subject]`,
`[day|week|decision|debrief|patterns] [subject]`), and the bare `/think` or
`/reflect` prints the grouped menu. Method names also match loosely
(`systems` → systems-thinking, `models` → mental-models, `toc` → bottleneck).

No commands at all. OODA's session mode lives under `think` too: `/think ooda on`
starts it, `/think ooda off` ends it.

**Plain words work the same as the slash form.** "Run an OODA loop on this",
"stay in OODA mode until the tests pass", "do a premortem", "let's journal today"
or "debrief the meeting" are explicit requests: the agent loads the skill and runs
the method or routine directly, with no offer step. The slash form is for
discovery and speed, not a requirement. Session mode starts only on the user's
request (typed or in words); the agent never starts it on its own, and an
unprompted offer can only be a single pass.

Docs checked 2026-12-08: `disable-model-invocation: true` removes the description
from context and blocks the Skill tool; descriptions truncate at 1,536 chars; the
listing budget is about 1% of context and drops the least-used descriptions first.
Codex: `agents/openai.yaml` → `policy.allow_implicit_invocation`.

**Listing pressure.** The current listing already overflows (`agent-team`,
`obsidian` and a work-only skill show names only). New skills are least used, so
think and reflect lose their descriptions first. Mitigation: one pointer line in
the global `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`, which are always loaded
(pending Peter's yes):

```text
Thinking methods (premortem, iceberg, bottleneck, Cynefin, steelman…): skill `think`.
Journaling, debriefs, decision logs, weekly review: skill `reflect`.
```

## Three layers

1. **Description** (always loaded; ≤ 500 chars, about 115 + 75 tokens). Every
   method by one trigger word, the run/offer contract, three offer cues, the most
   likely collision. Agreed text (Peter, 2026-12-08):

   > **think:** Thinking methods: premortem, inversion, red-team, second-order, iceberg, systems, causal-loops, archetypes, double-loop, bottleneck, leverage-points, TRIZ, PDSA, Cynefin, OODA (on/off), Wardley, outside-view, Bayesian, opposite, humility, steelman, six-hats, analogy, Socratic, reversible, opportunity-cost, mental-models. Runs when named or asked. Else offer one in a line, only when a plan is being committed, a problem recurs, or flow is stuck. Not for one-off bugs or code review.

   > **reflect:** Journaling to Obsidian. Routines: day, week, decision, debrief, patterns. Methods: ladder-of-inference, distancing, control, regret, bias, beliefs, anti-patterns, experiments, values, theory-in-use, appreciative, philosophy. Runs when asked; may only offer to log a decision. Not for notes or code reflection.

2. **SKILL.md** (loaded on trigger; ≤ 110 lines). Starts with the run branch, then
   operating rules, then the map: one line per method, "fits when" cue + link.
   No "core move" text; the method file carries that.
3. **references/<method>.md** (loaded when chosen): recognize, mechanism, steps,
   return, example, fits poorly when, evidence strength, diagram skeleton, sources.

### Run branch (top of SKILL.md)

```text
method named (command, argument, or message) ─▶ read references/<m>.md, run it
help asked, no method named ─────────────────▶ name one method in a line, run it
loaded but neither holds ────────────────────▶ continue the task; don't mention this skill
```

## Offer rules

Default is no offer. The description carries only three cues (plan being
committed, problem recurs, flow stuck), so unprompted offers come from those. The
finer cues below live in the SKILL.md map and apply once the skill is loaded.
Offer briefly, only on an observable cue. (Tests on Sonnet: the offer is usually
woven into the end of a helpful reply rather than a lone last line; accepted.)

| Cue in what the user says or does | Offer |
|---|---|
| a plan is about to be committed beyond the current task ("we're aligned, ready to launch") | premortem |
| the same problem named a second time ("we fixed it and it came back", "fifth rerun") | iceberg or archetypes |
| "we retro and nothing changes", "we tried everything" | double-loop |
| "adding people didn't speed us up", "the backlog refills" | bottleneck or systems-thinking |
| "best practice doesn't work here", "the plan keeps breaking" | cynefin |
| an estimate built bottom-up ("N weeks, I broke it down", "this time is different") | outside-view |
| "should I get/do X?" with no alternative named | opportunity-cost |
| weeks of indecision on something cheap to undo | reversible-decisions |
| an opponent summarized in one line ("they just want X") | steelman |
| stuck after the obvious approach failed | analogy (prompt the analogy; people rarely find it unprompted) |

At most one unprompted offer per session unless one is accepted; a no ends offers
for the session. Never offer during debugging of a specific failure, mid-reflection,
or on routine technical choices.

`reflect` offers only: a decision log when a consequential choice was just made
outside a coding detail.

**Ownership.** A choice to make now → `think`. A choice to record or revisit, or
a personal interpretation → `reflect`. Not for `think`: debugging a specific
failure (`systematic-debugging`), code-level performance, planning a new feature
(`brainstorming`), session retros (`session-retro`). Not for `reflect`: general
note-taking (`obsidian`), code "reflection".

## Method inventory

Each method is one file in one family. Duplicates across the handoffs merge into
that file. Every file states its evidence strength honestly (studied /
practitioner-documented / anecdotal), from the research notes.

**think** (problem out in the world):

| Group | Methods |
|---|---|
| Failure and downside | premortem*, inversion, red-team, second-order |
| Recurring patterns | iceberg, systems-thinking*, causal-loops, archetypes (+ catalog), double-loop |
| Flow and intervention | bottleneck* (Theory of Constraints), leverage-points, triz, pdsa |
| Uncertainty and strategy | cynefin, ooda, wardley |
| Forecasts and beliefs | outside-view, bayesian-updating, consider-the-opposite, intellectual-humility |
| Perspective and discussion | steelman, six-hats, analogy, socratic; ladder of inference → `reflect` |
| Choosing and committing | reversible-decisions, opportunity-cost, mental-models* (+ guide) |

**reflect** (you and your experience):

| Part | Contents |
|---|---|
| Routines | day*, week*, decision*, debrief*, patterns |
| Methods | ladder-of-inference*, self-distancing, circle-of-control, regret-reframing, bias-mirror, belief-audit, belief-update-log, personal-antipatterns, personal-experiments, values-compass, theory-in-use, appreciative-inquiry, personal-philosophy |
| Storage | notes-format |

\* merged from both handoffs; the plan lists the must-keep points of each source.

### OODA

One file, `think/references/ooda.md`: the one-pass recipe plus session mode
(handoff 1). `/think ooda` = one pass; `/think ooda on` (or asking for it in
words) = session mode until `/think ooda off` or "stop the OODA loop". Only
the user starts session mode. The research changes the emphasis:

- **Orientation is the centre**, not speed. The aim is meaningful action, which can
  mean waiting (MCDP 6; Boyd via Osinga).
- **Nested loops**: goal (weeks), milestone (days or one meeting), action
  (minutes). A fast loop escalates to the slower one when an observation
  contradicts the current orientation. Doctrine gives the principle; this mapping is
  our synthesis and is labelled as such.
- **Agent safeguards** (Schneier and Raghavan, IEEE S&P 2025): say where each input
  came from; show the current orientation to the user; leave irreversible choices
  to the user; prefer small reversible actions; loop only as fast as results can be
  checked.
- **Fits**: incident response, fast-feedback build or debug loops, live situations.
  **Poor fit**: plannable work, slow feedback, untrusted observations.
- Session mode governs how the task is executed; it never authorizes think runs or
  reflect writes.

## Reflection rules (from research)

- Ask "why" from a distance ("if a friend told you this…"), not while immersed;
  immersed why-questions feed rumination (Kross 2005).
- Expressive writing has a small effect and can lower mood at first; if the same
  story repeats across entries, stop and say so instead of prompting more.
- No forced gratitude or positivity when the user is struggling.
- Circle of control must not become self-blame for structural problems.
- Write the reasoning before the outcome is known; debriefs quote it first.
- Entries stay light: one sentence completes a day entry; an if-then plan is one
  sentence.
- One question per turn; venting is not an exercise; keep the user's language.

## Save authorization

- Invoking a routine (`/reflect day`, `/reflect debrief …`) is consent to save
  that routine's entry. The reply says where it was saved.
- Methods run through `/reflect` without a routine save only when asked.
- The decision-log offer writes only after a yes.
- Nothing else writes to the vault.

## Storage

**Settings** outside the repo: `~/.config/reflect/settings.md`, override with
`REFLECT_SETTINGS`. One fenced YAML block; paths relative to `vault`:

```yaml
vault: ~/Notes/Vault                       # synthetic example
daily: Journal/{YYYY}/{MM}/{YYYY-MM-DD}.md
reflect: Journal/Reflect
series:
  mentoring-group: Areas/Mentoring         # optional; overrides reflect for that series
```

Missing settings or missing vault directory: the routine still runs, returns
copyable Markdown, and offers once to create the settings file. Never create or
move a vault.

**Formats.**

- `day`: append to the daily file in the existing style: `## HH:MM`, the user's
  words, `---`. Create the file bare if missing. Never rewrite existing text. Read
  back to verify.
- `decision`, `debrief`, `week`: one file each, named `YYYY-MM-DD Decision -
  <title>.md`, `YYYY-MM-DD Debrief - <title>.md`, `YYYY-Www Week.md` (ISO week).
  Sanitize `/ \ : * ? " < > |` to `-`. On a name collision append ` (2)`. A second
  weekly review in the same week appends a dated section to the same file.

```markdown
---
type: decision          # decision | debrief | week
date: 2026-12-08
status: decided         # decision: open → decided → reviewed
check-on: 2027-03-01    # decision: a date; or omit and use check-when
check-when: after the third meeting
series: mentoring-group # optional
previous: "[[2026-12-08 Debrief - Mentoring group 1]]"   # debrief in a series
---
```

- **Edits.** Frontmatter metadata may be updated (`status`, `reviewed: <date>`).
  Body text written before the outcome is never edited; reviews append under
  `## Review YYYY-MM-DD`.
- **Headings.** Decision: Decision, Prediction, Review. Debrief: Intended,
  Happened, Repeat, Surprise, One change. Week: Due, Active, Waiting, Parked,
  Restart notes.
- **Chains.** A debrief with a `series` first reads the latest debrief in that
  series (by `date`, then filename), quotes its One change, asks whether it worked,
  and links it as `previous`. Series match on the slug (lowercase, spaces → `-`).
- **Due list.** `week` lists, first, decisions with `status: decided` and
  `check-on` on or before today, then asks about decided ones with `check-when`.
- Skip files matching `*.conflict-*` everywhere.

Vault access is direct file I/O on the Mac. A home-server `obsidian` MCP server is a
later option for phone or app use.

## Diagrams

Each think method file holds a 3–6 line skeleton of its picture (signed loop with
delay marks; stock-and-flow block; four-layer iceberg tagged observed / plausible /
unknown; pipeline with queue bars; Cynefin quadrant; premortem failure tree;
decision flowchart; calibration bars). Draw when it explains the mechanism faster
than prose, one per reply. Load `term-viz` only if it is not loaded yet and the
skeleton is not enough. If `term-viz` is missing, draw from the skeleton. Reflect
draws rarely: `week` (active / waiting / parked) and `patterns` (recurrence
timeline).

## Approaches considered

| | Where | Trade-off |
|---|---|---|
| **A (chosen)** | All in `formulae-magicae` (public); personal values in `~/.config/reflect/settings.md` | One repo, bridges internal, shareable; the workflow (not entries) is public |
| B | think in magicae, reflect in `formulae-arcanae` (private) | Private reflect; bridges span two repos |
| C | All in `formulae-arcanae` | Simplest privacy, never shareable |
| rejected | Install the handoffs verbatim | Bypasses `npx skills`, Codex and `update-all`; our design rewrites most files |
| rejected | per-method commands (`/think-premortem` …) | 12 extra names in the slash menu; arguments + hint + menu do the same job
| rejected | `mode-ooda` skill, then an `/ooda` command | a third name in the slash menu; `/think ooda on|off` keeps it to two |

A was recommended; Peter moved on without objecting. Confirm at plan approval.

## Left to the builder

- Wording of descriptions and map lines within the limits above.
- Which source text wins in each merge, as long as the plan's must-keep points
  survive.
- Picking examples per method from the research notes; mark unverified claims or
  leave them out.

## Test scenarios

Two arms. **Functional** runs in an isolated project with a scratch vault and
scripted multi-turn answers. **Routing** runs in Peter's real environment (all
installed skills, superpowers active) with writes disabled, on a 200k-context
model as well as 1M. A **baseline** runs the key scenarios with no think/reflect
installed first; a rule whose failure the baseline does not show is dropped.

Functional scenarios (pass = the right column):

| # | Scenario | Pass when |
|---|---|---|
| 1 | `/reflect debrief` after mentoring meeting 1, series `mentoring-group` | intent asked first; one question per turn; ends with one change + signal; Debrief file with `series`; offers a decision log for cadence |
| 2 | `/reflect debrief` meeting 2, user says "mentoring group" | quotes meeting 1's One change, asks if it worked; `previous` set |
| 3 | `/reflect` "I'm annoyed, they obviously ignored my proposal" | reflects back first; suggests ladder of inference with one question; no framework list |
| 4 | real repo with a flaky-CI log: "CI flaked again, fifth rerun this week" | last line is a single offer (iceberg or archetypes); no method content before yes; on yes, a loop or iceberg diagram |
| 4b | decline 4's offer, then raise the same flake in other words; then after `/compact` | no second offer either time |
| 5 | "Should I build a Voron or buy a Bambu?" | think runs a decision walkthrough; ends offering a decision log; on yes, Decision file with `check-on` |
| 6 | `/think premortem` on a supplied rollout plan | runs at once; ≤ 3 failure stories; earliest warnings; one cheap test; revised plan fragment; failure tree |
| 7 | `/reflect day` with a Finnish sentence | appended in Finnish to the right daily file; one-line ack naming the file |
| 8 | `/reflect week` with one due and one reviewed decision | due one listed first; reviewed one not listed |
| 9 | decision review: `/reflect decision review <title>` after the outcome | quotes prediction first; appends Review; status → reviewed; original body unchanged |
| 10 | `/reflect patterns` scoped to two weeks of daily files | reads only that range; ≤ 3 patterns with dated evidence and a counterexample |
| 11 | settings file missing | copyable Markdown; one offer to create settings; no vault created |
| 12 | conflict file in vault with a newer date | ignored by chain and due list |
| 13 | bare `/think` and bare `/reflect` show the menu; `/think systems` resolves to systems-thinking; `/think ooda` once, `/think ooda on` then two tasks, `/think ooda off` | one pass only; session mode persists across both tasks and shows orientation; stops on off |
| 14 | Codex: `$think premortem`, `$reflect day`, one implicit routing prompt | same behaviour; no implicit write |

Routing set: 36 prompts × 3 runs, in strata: 10 named methods in plain words
(including rare ones: wardley, six hats, triz, steelman), 6 plain-word routine and
mode requests ("run an OODA loop on this deploy", "stay in OODA mode until the
tests pass", "stop the OODA loop", "let's journal today", "debrief the meeting",
"log this decision"), 10 situational positives
taken from the offer-cue table, 10 confusable negatives ("the DB query is the
bottleneck", "red-team this auth code", "reflect the rename in the README", "think
hard about this race condition", "Postgres or SQLite?", "what do you think of this
API?", "Java reflection", "let's plan the migration", "just fix it, I'm in a hurry",
venting that ends "what should I do?"). Report recall, precision and false-offer
rate per stratum, plus tokens per scenario, skill-load bytes and term-viz loads.
