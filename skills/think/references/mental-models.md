# Mental models

**Recognize.** The default frame keeps failing, or the user asks which framework to use. Cues: "I've looked at this every way I can think of", "which framework should I use?", or one lens applied over and over.

**Mechanism.** Models from different fields reveal different mechanisms, so no single frame dominates. The value lies in applying a lens to concrete details and checking where its assumptions fail, not in the list.

**Apply.**
1. Apply to the supplied subject or the active question. With no identifiable subject, ask what the user wants to explore.
2. Frame the actual decision, or the puzzle if the user wants understanding. Establish the likely answer before adding lenses.
3. Select one to three models that could change that answer, using [the models guide](models-guide.md). Honour a named field. Prefer a model native to the subject; add a cross-disciplinary lens when it reveals something different.
4. For each lens, connect the mechanism to a concrete detail, state what it leads you to expect, and where its assumptions might fail. When borrowing across fields, name the correspondence and its limit.
5. Drop a lens if removing its name leaves only generic advice.
6. Synthesise. Where lenses disagree, name the fact or value judgement that would decide between them. Separate observations from assumptions.

**Return.** A decision, a discriminating observation, or a question, matched to the user's goal.

**Example.** Should the team add a cache in front of a slow service? Bottlenecks asks whether the service limits completed requests or the queue would just move to the database. Common-mode failure asks whether the cache and the service share a dependency that defeats both. Measure where requests wait before choosing. (Illustrative.)

**Fits poorly when.** Model lists are collected as a hobby. Jargon is applied to a simple problem. One favourite model becomes the hammer for every nail.

**Evidence.** anecdotal — practitioner writing only (Munger's latticework, Commoncog, Farnam Street); Commoncog argues that lists alone do not build skill. No study tests lens-picking itself.

**Diagram.**
```text
lens            expects …        fails if …
base rates      …                …
incentives      …                …
decides between them: …
```

Sources: [Commoncog, The mental model FAQ](https://commoncog.com/the-mental-model-faq/), [Commoncog, Putting mental models to practice](https://commoncog.com/a-framework-for-putting-mental-models-to-practice-part-1/), [Farnam Street on Munger](https://fs.blog/munger-worldly-wisdom/)
