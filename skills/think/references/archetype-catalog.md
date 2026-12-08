# Systems archetype recipe catalog

Use the pattern as a hypothesis. Read the nearest two rows, then check the "weaker if" column before settling on either. The first eight are covered by Kim and colleagues' Pegasus guides. The last two appear in the broader set reviewed by Carnegie Mellon's Software Engineering Institute. This is a practical collection, not a universal taxonomy. The checks and pilots below are adaptations for use in work or personal systems.

| Recipe | Recognize and trace the mechanism | Weaker if | Try or measure |
| --- | --- | --- | --- |
| **Fixes That Fail** | A fix quickly reduces a symptom. A delayed consequence of that fix worsens the same symptom, inviting more fixes. | The symptom reappears on the same schedule in similar untreated cases, or it returns before the side effect could operate. | Keep essential containment. Compare a bounded alternative and track recurrence after the expected lag. |
| **Shifting the Burden** | A workaround provides relief. Reliance on it crowds out attention, investment, or learning for an alternative that would address the cause. | Underlying capability is improving and dependence is falling despite the workaround. | Protect time to build independent capacity. Track how often the fallback is needed. |
| **Limits to Growth / Success** | Early success fuels further growth, then loading a finite resource or another constraint increasingly offsets the growth loop. | The plateau predates the proposed constraint or persists when it is credibly relaxed and demand holds steady. | Measure demand and the hypothesized constraint separately. Temporarily relax or redesign that constraint. |
| **Drifting / Eroding Goals** | Repeated misses create pressure to lower the target. Reducing the target relieves that pressure while performance against the original purpose stagnates or worsens. | Changing the metric corrected a documented mismatch with the purpose, and actual results on an independent benchmark hold or improve. | Plot the original goal, revised goal, and actual performance separately. Defend a reference measure anchored to purpose. |
| **Growth and Underinvestment** | Capacity lags growth. Poor service makes demand look weaker or lowers standards. That discourages investment and sustains the capacity problem. | Demand was weak before service deteriorated, or observed demand and service levels do not affect the investment decision. | Track unmet demand and service separately. Test targeted capacity before interpreting dampened demand as lack of interest. |
| **Success to the Successful** | An early winner gets more of a scarce enabling resource. The added resource drives later wins, reinforcing the allocation and starving alternatives. | Resources do not depend on previous wins, or the gap persists despite comparable starting resources and opportunity. | Guarantee baseline access, randomize a small tranche of opportunity, or compare results relative to exposure. |
| **Escalation** | A perceives B's position as a threat and responds. B sees A's response as a threat and counters, heightening A's pressure to respond. | Both parties respond to a common external shock without evidence that their choices depend on each other. | Map the perceived threat and response timings. Try a reciprocal cap, shared target, or other credible commitment. |
| **Tragedy of the Commons** | Each actor benefits locally from using a finite shared stock or capacity. Total use exceeds replenishment or sustainable capacity, spreading the harm. | There is no shared limiting resource, or deterioration is explained by an external supply loss rather than aggregate use. | Measure usage and replenishment. Discuss access rules or allocations with the people using the resource. |
| **Accidental Adversaries** | Potential partners still share an attractive outcome, but each party's locally sensible action unintentionally harms the other. Defensive reactions reinforce the conflict. | There is no material shared win, the harmful choices are actively strategic, or defenses do not feed back. | Map how both sides' actions land and design one joint pilot with a shared metric. |
| **Balancing Loop with Delay** | A correction is repeated before its effect is visible. Overshoot prompts corrections in the other direction, creating oscillation. | The observed lag is too short to explain the oscillation, or an external periodic driver better explains the timing. | Track adjustments already in flight, cap the step size, and schedule a check after a realistic response time. |

## Common lookalikes

- **Fixes That Fail vs. Shifting the Burden:** Does the fix create a consequence that directly brings the symptom back, or does it undermine a distinct capability that would solve the problem? Both can coexist. The intervention differs.
- **Limits to Growth vs. Growth and Underinvestment:** A capacity ceiling alone is a limit. Underinvestment additionally needs a feedback path from poor performance or suppressed demand to lower capacity investment.
- **Escalation vs. Accidental Adversaries:** Look for reciprocal competitive or defensive moves in both. With accidental adversaries, also establish the real shared win and the ways well-meant local choices unintentionally damage it.
- **Tragedy of the Commons vs. Success to the Successful:** Look for a shared stock being depleted in the former and allocation based on past results widening gaps in the latter.
- **Drifting Goals vs. a bad metric:** If the standard loosens after misses, test drifting goals. If the metric stays fixed and people hit it while the real result suffers, examine the goal or proxy with [double-loop learning](double-loop.md).
- **Balancing Loop with Delay vs. external cycles:** Check if actions precede and predict reversals on a plausible timescale, not merely if the resulting chart oscillates.

## Software examples to recognize

These are translated from or inspired by the software development and acquisition patterns in the SEI report, not additional universal archetypes.

- **Bow wave.** Deferring the hardest work creates near-term schedule relief until deferred work makes later milestones even tighter. Trace the age and complexity of deferred work, not only total issue count.
- **Firefighting.** Pulling people from prevention or the next release resolves today's emergency but may create the next one. Compare prevention time and incident arrival after the expected lag. Check whether a common demand shock could explain both.
- **Happy-path testing.** Trimming edge-case coverage appears to save time, but late defect discovery increases rework and schedule pressure. Check defect types and discovery stage before proposing a small coverage investment.

**Evidence.** practitioner-documented; each recipe is a hypothesis to test, not a validated diagnosis.

**Diagram.** none (a catalog, not one method; see `archetypes.md`).

## Sources

- [Kim and Anderson, Systems Archetype Basics](https://thesystemsthinker.com/wp-content/uploads/2016/03/Systems-Archetypes-Basics-WB002E.pdf)
- [The Systems Thinker, Pocket Guide: Systems Archetypes at a Glance](https://thesystemsthinker.com/pocket-guide-systems-archetypes-at-a-glance/)
- [Kemeny, Accidental Adversaries: When Friends Become Foes](https://thesystemsthinker.com/accidental-adversaries-when-friends-become-foes/)
- [Novak and Levine, Success in Acquisition: Using Archetypes to Beat the Odds, sections 3 and 5](https://sei.cmu.edu/library/success-in-acquisition-using-archetypes-to-beat-the-odds/)
