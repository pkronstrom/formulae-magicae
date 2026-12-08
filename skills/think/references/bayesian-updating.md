# Bayesian updating

**Recognize.** New evidence bears on an existing forecast or on competing explanations. Cues: "I was sure X, but now this came in", "90% certain" or "no way" about an uncertain outcome, or confidence that swings between certainty and panic with each new data point.

**Mechanism.** An observation is diagnostic when it is more likely under one hypothesis than another. The size of the update depends on that likelihood ratio, not on how vivid the observation is. Frequent small updates beat rare large swings.

**Apply.**
1. State the claim and its rival, and your starting degree of belief with its basis (ideally a base rate).
2. Ask how likely the new evidence would be under each.
3. Update in that direction. Check whether the evidence depends on, or was already counted in, earlier evidence.
4. If defensible numbers exist, multiply prior odds by the likelihood ratio. Otherwise give a qualitative update; do not invent numbers.

**Return.** Prior, new evidence, direction and strength of the update, and what would move it next.

**Example.** A team believes a flaky test is caused by a race in new code. The failure then appears on a branch without that code. That observation is much more likely under "shared environment problem" than under "race in new code", so confidence shifts strongly toward the environment, even though the race story felt more vivid. (Illustrative.)

**Fits poorly when.** The question is one-off and ill-defined, so a precise figure like "62%" is false precision. The likelihoods would be made up. The real problem is missing evidence rather than weighing the evidence at hand.

**Evidence.** studied — in a four-year forecasting tournament, update frequency was the strongest behavioural predictor of accuracy (Atanasov et al. 2020), and under an hour of probability training improved Brier scores 6–11% over control (Chang et al. 2016).

**Diagram.**
```text
prior ──▶ evidence E ──▶ posterior
 p(H)      P(E|H) ÷ P(E|rival)    p(H|E)
           > 1 toward H, < 1 away
```

Sources: [Atanasov et al. 2020, Small steps to accuracy](https://ideas.repec.org/a/eee/jobhdp/v160y2020icp19-35.html), [Chang et al. 2016, Developing expert political judgment](https://cambridge.org/core/services/aop-cambridge-core/content/view/123EB18425391D05FA6581FDBB3F309F/S1930297500004599a.pdf/developing-expert-political-judgment-the-impact-of-training-and-practice-on-judgmental-accuracy-in-geopolitical-forecasting-tournaments.pdf), [Incremental updaters are better forecasters](https://statmodeling.stat.columbia.edu/2021/01/31/small-steps-to-accuracy-incremental-updaters-are-better-forecasters/)
