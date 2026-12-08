# Double-loop learning

**Recognize.** A response is repeatedly optimized while the problem persists, or a policy hits its own metric but hurts the outcome the metric serves. Cues: "we retro and nothing changes", "we tried everything", "but that's how it has to work".

**Mechanism.** Single-loop learning changes an action to meet a governing target. Double-loop learning opens the target, rule, value tradeoff or assumption itself to testing. A "deeper cause" is not enough: name a concrete rule and how a different rule would change the choice.

**Apply.**
1. Anchor on one observable result and the action meant to produce or prevent it. Ask what a better action under the same rule would be (the single-loop fix).
2. State the rule in testable form: "When X, we choose Y because we prioritize or expect Z." Contrast it with what recent choices actually protected. Treat gaps as clues, not proof of hidden motives. In personal reflection, use the user's own words and invite correction.
3. Explain why the rule made sense and what it still protects. Separate a bad rule from poor execution, changed constraints or a one-off. Offer a competing rule that keeps the legitimate concern.
4. Turn the revised rule into one different decision. Propose a limited test with an outcome measure, a guardrail for what the old rule protected, and a review trigger. Keep the old rule if the evidence supports it.

**Return.** Observed result → current action and rule → single-loop improvement → candidate revised rule → what would change your mind. Use a compact reflection or conversation instead when that fits better than a report.

**Example.** Review queues keep growing. Reminding approvers is single-loop under "every change needs the same sign-off." Try "review intensity matches change risk" for one class of low-risk change, tracking wait time and escaped defects, with a rollback rule.

**Fits poorly when.** A time-pressed, low-stakes problem where a single-loop fix is enough. Used as a rebuke on someone who did not ask, it triggers the defensiveness it targets.

**Evidence.** practitioner-documented — Argyris and Schön's concepts and fieldwork (Argyris, HBR 1991: about 15 years with consultants); no independent outcome studies found.

**Diagram.**
```text
governing rule ──▶ action ──▶ result
      ▲              ▲          │
      │              └─ single ─┤
      └─────── double loop ─────┘
```

Sources: [Argyris, Double Loop Learning in Organizations (HBR 1977)](https://hbr.org/1977/09/double-loop-learning-in-organizations), [Argyris, Teaching Smart People How to Learn (HBR 1991)](https://psnet.ahrq.gov/issue/teaching-smart-people-learn)
