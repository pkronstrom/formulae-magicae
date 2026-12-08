# TRIZ contradictions

**Recognize.** Improving one measurable requirement predictably worsens another, or one element needs seemingly incompatible properties. Cues: "if we do X, we lose Y", "we keep going back and forth between two options", speed against quality, flexibility against cost, security against usability.

**Mechanism.** State the contradiction exactly instead of accepting the current tradeoff, then look for conditions under which the conflicting demands can be separated. Altshuller derived TRIZ's inventive principles from a large body of patents, on the idea that many solved problems share a few separation moves.

**Apply.**
1. Define the element and its useful function. For a technical contradiction, state the measure that improves and what that change worsens. For a physical contradiction, state the opposite properties the same element needs.
2. Ask whether the demands apply at different times, in different places, under different operating conditions, or to the part versus the whole. Generate two options, such as segmentation, local adaptation, or doing preparatory work in advance.
3. Screen the ideas for side effects and test the one most likely to keep both requirements. If the tradeoff is real, name it and optimize it explicitly.

**Return.** The exact contradiction, a candidate separation, and one test that measures both requirements.

**Example.** A feature flag should be easy to change during rollout but hard to change by accident. Separate the two contexts in time and scope: grant temporary, scoped access that expires after the rollout.

**Fits poorly when.** The problem is not a real contradiction, only under-resourced. Ideas are forced mechanically through the contradiction matrix, which was built from engineering patents.

**Evidence.** anecdotal — Altshuller's patent-derived principles; corporate adoption claims come from vendor material and are unconfirmed. The weakest evidence in this group.

**Diagram.**
```text
improve A ──▶ worsens B
separate by:  time │ place │ condition │ part vs whole
option ──▶ one test that measures A and B together
```

Sources: [TRIZ overview (Wikipedia)](https://en.wikipedia.org/wiki/TRIZ), [Software TRIZ (Springer chapter)](https://link.springer.com/chapter/10.1007/978-981-16-1041-7_8)
