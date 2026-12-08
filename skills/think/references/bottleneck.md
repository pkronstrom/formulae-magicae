# Bottleneck (Theory of Constraints)

**Recognize.** One stage may limit end-to-end output while other stages stay busy. Cues: "adding people didn't speed us up", "everything piles up waiting on review", "I'm always busy but nothing ships". Not for code-level performance ("the DB query is the bottleneck").

**Mechanism.** Output is limited by the active constraint for the chosen goal. Improving any other stage raises work in progress without raising throughput.

**Apply.**
1. Define the finished unit, the goal and the time window. Trace the work from demand to completion. Inspect queue growth, waiting time, starvation, blocking, rework and actual completions. A busy person or long queue is a clue, not proof.
2. Distinguish limited demand from insufficient capacity. If demand is the constraint, do not add production capacity.
3. Name the candidate constraint and a competing explanation. Propose the smallest check that tells them apart, using real workflow evidence. With no measurement yet, give a hypothesis and a collection plan.
4. Exploit the constraint with existing capacity: protect it from interruptions and avoidable work, such as incomplete requests. Subordinate everything else to its pace: align upstream releases to it rather than making every stage busier. Buy capacity only when the evidence warrants it.
5. Conclude with one bounded experiment, an end-to-end outcome measure, a guardrail, and a time to reassess. If the constraint moves, repeat from the new location.

**Return.** The candidate constraint, the evidence that tests it, the experiment from step 5, and the sign that the constraint has moved.

**Example.** A team writes features quickly, but pull requests wait days for review and releases ship monthly. Completed work is limited by review, so more developers would only lengthen that queue. Protect reviewer time, cap work in progress at the review step, and watch release lead time. (Illustrative; the often-cited Microsoft XIT figures come from a promotional summary and were not verified.)

**Fits poorly when.** Effort goes into a non-bottleneck. The five steps are run as a one-time waterfall in fast-changing work. The work has no steady flow (a one-off project).

**Evidence.** practitioner-documented — Goldratt's Theory of Constraints and the Anderson and Dumitriu case (partly vendor-reported); academic ToC literature not reviewed.

**Diagram.**
```text
intake ──▶ build ──▶ review ──▶ release
 ▮▮         ▮▮▮       ▮▮▮▮▮▮▮▮   ▮
                      ▲ candidate constraint
throughput = review's pace; pace upstream to it
```

Sources: [Kanban University, XIT case study](https://kanban.university/resources/casestudies/xit/), [TOCICO, Fundamentals](https://www.tocico.org/resource/collection/B6E9C93D-AFC5-407E-9D8B-AD70D0AEAFE0/Ferguson%2C_Lisa_TOCICO_FM_Basics_Ferguson_Lenhartz_EN_130507%28FINAL%29.pdf#page=56), [TechTarget, DevOps and the Theory of Constraints](https://www.techtarget.com/news/Do-DevOps-and-the-Theory-of-Constraints-still-relate/861325/)
