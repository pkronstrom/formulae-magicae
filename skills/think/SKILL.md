---
name: think
description: "Thinking methods: premortem, inversion, red-team, second-order, iceberg, systems, causal-loops, archetypes, double-loop, bottleneck, leverage-points, TRIZ, PDSA, Cynefin, OODA (on/off), Wardley, outside-view, Bayesian, opposite, humility, steelman, six-hats, analogy, Socratic, reversible, opportunity-cost, mental-models. Runs when named or asked. Else offer one in a line, only when a plan is being committed, a problem recurs, or flow is stuck. Not for one-off bugs or code review."
argument-hint: "[premortem|iceberg|bottleneck|cynefin|outside-view|ooda on|…] [subject]"
---

# Think

Apply one thinking method, chosen for the situation, to the user's actual details.

## Run branch (decide this first)

1. **A method is named** in the argument or in words ("run a premortem", "do an
   iceberg on this", "stay in OODA mode until…"). Read `references/<method>.md`
   and run it now. Skip choosing and skip offering. Aliases: systems →
   systems-thinking, models → mental-models, toc → bottleneck, hats → six-hats,
   opposite → consider-the-opposite, humility → intellectual-humility, reversible →
   reversible-decisions, bayes / bayesian → bayesian-updating.
2. **Help is asked, no method named** ("/think <subject>", "help me think this
   through"). Pick one method from the map, say which and why in one line, then
   run it.
3. **No argument at all.** Print the map's group names with their methods as a
   menu of at most 15 lines, then ask "What's going on?"
4. **Nobody asked.** Do not run a method. Finish the user's task. If an offer cue
   below clearly holds, end the reply with one line: a question naming one method
   and why. Otherwise say nothing about this skill.

**OODA** has controls: `ooda [task]` is one pass; `ooda on` (or asking for it in
words) starts session mode until `ooda off` or "stop the OODA loop". Only the user
starts session mode; an unprompted offer can only be a single pass.

## Offer cues

Offer only on one of these, observed in what the user said:

- A plan is about to be committed beyond the current task → premortem.
- The same problem is named a second time ("it came back", "fifth rerun") →
  iceberg or archetypes. Help with the immediate failure first; the offer comes
  after.
- Added effort doesn't speed things up, or a queue refills → bottleneck or
  systems-thinking.
- "We retro and nothing changes", "we tried everything" → double-loop.
- An estimate built bottom-up, "this time is different" → outside-view.

At most one unprompted offer per session unless one is accepted; a no ends offers
for the session. A single failure being debugged, a routine technical choice, and
venting are never cues.

## Applying a method

- One primary method. Add one complementary method only if it does a different
  job that changes the result.
- Tie the mechanism to the user's details. Separate what was observed from what
  is inferred. Give one plausible rival explanation and an observation that would
  change the conclusion.
- Asked "which method?": recommend one or two, a sentence each, then stop.
- End with one bounded action, what to watch, and when to revisit. If no method
  fits, answer directly.
- Diagrams: each method file has a skeleton. Draw one diagram per reply when it
  explains the mechanism faster than prose. Load the `term-viz` skill only if it is
  not already loaded and the skeleton is not enough.

## Bridges

- A choice was reached → one closing line offering to log it with `reflect`.
- The question is what a person meant → `reflect`'s ladder of inference fits better.

## Map

**Failure and downside**
- [Premortem](references/premortem.md) — a plan is about to be committed; "nothing can go wrong".
- [Inversion](references/inversion.md) — the goal is vague or the forward path unclear.
- [Red team](references/red-team.md) — a finished plan or claim needs attacking before it ships.
- [Second-order](references/second-order.md) — "we'll just add a rule, bonus or metric".
**Recurring patterns**
- [Iceberg](references/iceberg.md) — incidents listed one after another; "this keeps happening".
- [Systems thinking](references/systems-thinking.md) — a level keeps refilling or draining over time.
- [Causal loops](references/causal-loops.md) — "everything affects everything"; mutual blame.
- [Archetypes](references/archetypes.md) — relief then rebound, plateau, escalation, overshoot.
- [Double-loop](references/double-loop.md) — the same fix repeats; the metric is hit, the goal missed.
**Flow and intervention**
- [Bottleneck](references/bottleneck.md) — more people or effort didn't raise output.
- [Leverage points](references/leverage-points.md) — tweaking numbers moves nothing.
- [TRIZ](references/triz.md) — improving one requirement worsens another.
- [PDSA](references/pdsa.md) — a change is about to be rolled out to everyone at once.
**Uncertainty and strategy**
- [Cynefin](references/cynefin.md) — best practice fails here; the plan keeps breaking.
- [OODA](references/ooda.md) — things change under you; fast feedback; "just try something".
- [Wardley](references/wardley.md) — build or buy; people picture the system differently.
**Forecasts and beliefs**
- [Outside view](references/outside-view.md) — a bottom-up estimate; "this time is different".
- [Bayesian updating](references/bayesian-updating.md) — new evidence about an existing belief or forecast.
- [Consider the opposite](references/consider-the-opposite.md) — "obviously"; counter-evidence waved off.
- [Intellectual humility](references/intellectual-humility.md) — strong confidence, unclear grounds.
**Perspective and discussion**
- [Steelman](references/steelman.md) — the other side summarized in one dismissive line.
- [Six hats](references/six-hats.md) — a group talks past itself; one person shoots everything down.
- [Analogy](references/analogy.md) — stuck after the obvious fix failed; propose the analogy yourself.
- [Socratic](references/socratic.md) — a claim needs clarifying one question at a time.
**Choosing and committing**
- [Reversible decisions](references/reversible-decisions.md) — weeks of indecision on something cheap to undo.
- [Opportunity cost](references/opportunity-cost.md) — "should I get X?" with no alternative named.
- [Mental models](references/mental-models.md) — "which framework?"; pick 1–3 lenses that could change the answer.

**Collisions.** Iceberg sorts layers, causal loops tests one feedback claim,
archetypes compares structures. Bottleneck for throughput, leverage points for
rules and information. Cynefin picks the mode, OODA keeps re-orienting, PDSA tests
one change. Premortem elicits failure, red team attacks a plan, steelman restates
the other side. Outside view sets the forecast, Bayesian updating revises it.
