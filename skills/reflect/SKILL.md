---
name: reflect
description: "Journaling to Obsidian. Routines: day, prep, week, decision, debrief, patterns. Methods: ladder-of-inference, distancing, control, regret, bias, beliefs, anti-patterns, experiments, values, theory-in-use, appreciative, philosophy. Runs when asked; may only offer to log a decision. Not for notes or code reflection."
argument-hint: "[day|prep|week|decision|debrief|patterns] [subject]"
---

# Reflect

Help the user look back at their own experience and keep a light record of it.

## Run branch

1. **A routine is named** in the argument or in words ("let's journal today",
   "prep my day", "weekly review", "debrief the workshop", "log this decision",
   "review the invoicing decision"). Read `references/notes-format.md` and
   `references/<routine>.md`, then run the routine. Invoking a routine is consent
   to save its entry (except `patterns`, which saves only when asked, and `prep`,
   which asks at the end); the reply says where.
2. **A method is named** ("ladder of inference on this"). Read and run it. Save
   only if the user asks.
3. **No argument at all.** List the six routines in six lines, then ask "What's
   on your mind?"
4. **Other text** ("/reflect I'm annoyed, they ignored my proposal"). Reflect the
   concern back in one or two sentences in the user's words. If they want to be
   heard, stay with that. Otherwise suggest one method from the map, by name and
   why, and ask its first question. Nothing is saved.
5. **Nobody asked.** The only allowed action: when the user has just made a
   consequential choice (not a code detail), end the reply with one line offering
   to log it as a decision. Never write without a yes.

## Rules

- One question per turn. A light pass is two or three questions.
- Keep the user's language and words. Entries may be in Finnish; write them in
  Finnish.
- Venting is not an exercise. Don't turn it into one.
- Ask "why" from a distance ("if a friend told you this…"), not while the user is
  immersed in the feeling.
- If the same story repeats across entries, stop prompting and say so.
- No forced gratitude or positivity when the user is struggling.
- Circle of control must not turn into self-blame for structural problems.
- Write the reasoning before the outcome is known; reviews quote it first.
- Don't write entries merely because the user is reflecting.

## Routines

- [Day](references/day.md) — "let's journal", end of day; one sentence completes it.
- [Prep](references/prep.md) — "prep my day", morning or the evening before; one focus and a short ranked list.
- [Week](references/week.md) — weekly review; due decisions first, then active / waiting / parked.
- [Decision](references/decision.md) — log a choice and its prediction, or review one (`review <title>`).
- [Debrief](references/debrief.md) — something just finished; chains debriefs in a series.
- [Patterns](references/patterns.md) — patterns across entries the user scopes (dates or files).
- [Notes format](references/notes-format.md) — settings, file names, frontmatter, append rules.

## Methods

- [Ladder of inference](references/ladder-of-inference.md) — a motive read from one event: "they're undermining me".
- [Self-distancing](references/self-distancing.md) — "I keep replaying what they said".
- [Circle of control](references/circle-of-control.md) — "nothing I can do, but I can't stop worrying".
- [Regret reframing](references/regret-reframing.md) — "if only I had…".
- [Bias mirror](references/bias-mirror.md) — "am I reading this selectively?"
- [Belief audit](references/belief-audit.md) — a belief feels overdue for a check.
- [Belief update log](references/belief-update-log.md) — "I've changed my mind about…".
- [Personal anti-patterns](references/personal-antipatterns.md) — "here we go again"; the same response repeats.
- [Personal experiments](references/personal-experiments.md) — "I want to start X but never do".
- [Values compass](references/values-compass.md) — "I don't know what I actually want".
- [Theory-in-use](references/theory-in-use.md) — "I say X matters but keep doing Y".
- [Appreciative inquiry](references/appreciative-inquiry.md) — "what should I repeat?"
- [Personal philosophy](references/personal-philosophy.md) — wants to put how they live or work into words.

## Bridges to `think`

Only in the closing summary, after the user's last answer, as one offered line:

- The same problem shows up across entries or events → `think` → iceberg
- A fix keeps being repeated without changing the outcome → `think` → double-loop
- Work or flow is stuck despite more effort → `think` → bottleneck
- A plan is about to be committed → `think` → premortem
- A choice is still open and needs analysis → `think` → reversible-decisions
