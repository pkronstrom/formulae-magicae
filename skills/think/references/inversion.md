# Inversion

**Recognize.** A goal is vague or the success path is unclear, but obvious failure modes exist. Cues: "I don't know how to make this great", "I keep trying X and it isn't working", or a goal that fails through many small repeated errors.

**Mechanism.** Ways to fail are often easier to name than ways to succeed. Reversing the desired result, or working backward from a failure state, surfaces preventable paths and boundary conditions that forward planning skips. Munger, citing the mathematician Jacobi, argues many hard problems are best solved backward.

**Apply.**
1. Define the goal, then define failure in observable terms.
2. Ask what actions or conditions would make that failure likely. Trace how each one causes it; drop any that do not.
3. Invert the useful paths into guardrails: things to stop doing, or limits to hold.
4. Check that avoiding failure is not being mistaken for creating success. Name one positive step the avoid list does not supply.

Inversion frames a goal. For a concrete plan about to be committed, use a premortem instead ([premortem.md](premortem.md)).

**Return.** A short avoid list and one positive step the inversion does not supply.

**Example.** Illustrative: the goal is a weekly team meeting people find useful. Inverted: how to guarantee a useless one? No agenda, the loudest person decides, nothing recorded, overruns. Guardrails: agenda a day ahead, decisions written down in the last five minutes, hard stop. The positive step the list does not give: decide what the meeting is for.

**Fits poorly when.** It replaces a positive plan. Avoiding every failure mode produces paralysis or a purely defensive plan. It is confused with a premortem and run on a plan that needs failure stories, not a reframed goal.

**Evidence.** practitioner-documented — Munger's talks and Farnam Street and Commoncog write-ups; no controlled study found. Munger's often-quoted "where I'm going to die" line has no verified primary source.

**Diagram.**
```text
goal ──invert──▶ "what would guarantee failure?"
                   ├─ cause A ──▶ guardrail A
                   ├─ cause B ──▶ guardrail B
                   └─ + one positive step, added by hand
```

Sources: [Farnam Street, Inversion](https://fs.blog/mental-models/inversion/), [Commoncog, Using inversion](https://commoncog.com/using-inversion/), [The Week, The power of avoiding stupidity](https://theweek.com/articles/455053/inversion-power-avoiding-stupidity)
