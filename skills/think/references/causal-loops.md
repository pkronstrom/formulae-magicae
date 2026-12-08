# Causal loop mapping

**Recognize.** People claim a self-reinforcing or self-correcting dynamic but disagree about how it works. Cues: "everything affects everything", two sides each blaming the other ("A causes B" / "no, B causes A"), "the more we do X, the more Y, which then needs more X".

**Mechanism.** A signed link states how a change in one variable moves the next, relative to what it would otherwise do. A closed path with an even number of negative links reinforces; an odd number balances. Writing each link down turns a vague dynamic into causal claims that can be checked one at a time.

**Apply.**
1. Choose one measurable behavior. Use directional variable names ("queue age", "rework rate"), not events or problems.
2. Read each arrow aloud as a causal claim. Mark same-direction effects + and opposite-direction effects −. Infer neither from correlation. Mark material delays ║ and uncertain links ?.
3. Follow each proposed loop all the way around. Verify its polarity with a small imagined change, then compare the loop's predicted trajectory with observations.
4. Stop at the loops that explain the behavior. If accumulation itself matters, switch to stocks and flows ([systems-thinking.md](systems-thinking.md)). Build the map with the people involved when possible.

**Return.** A brief signed map when it helps, a plain-language explanation, and the weakest causal link to check.

**Example.** In a rural Australian town, 12 stakeholders drafted a causal loop diagram of childhood obesity, then about 50 community leaders refined it in one day. The result grouped into four domains (social influences, fast food, sport, activity) that local action could target.

**Fits poorly when.** The map becomes a hairball nobody can act on (one community study reached 250 variables and 63 loops). One person draws it alone with no stakeholders. It is read as a prediction although it has no quantities.

**Evidence.** practitioner-documented — many small descriptive group-model-building studies (Australia, British Columbia); evidence for shared understanding is stronger than for changed outcomes.

**Diagram.**
```text
 queue age ──+──▶ stale changes
     ▲                  │ +
   − │                  ▼
 completions ◀──−──║── rework
 (R) two − links: even, so reinforcing; ║ = delay
```

Sources: [Childhood obesity group model building (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4496094), [WHO STOPS follow-up (BMC Public Health 2024)](https://link.springer.com/10.1186/s12889-024-18354-8), [Children's wellbeing CLD, British Columbia](https://pubmed.ncbi.nlm.nih.gov/34808588/)
