# Premortem

**Recognize.** A specific plan is about to be committed beyond the current task, and doubts may be going unsaid. Cues: "we're aligned, ready to launch", "I'm sure this will work".

**Mechanism.** Prospective hindsight: stating that the failure has already happened prompts concrete causes that an open "what could go wrong?" misses. Naming risks becomes the assignment, so doubters can speak without seeming disloyal.

**Apply.**
1. Anchor on the plan, the user's definition of failure, and a plausible future milestone. If a plan is supplied, begin directly.
2. State it: the milestone has passed and the plan failed. Collect causes independently before any mitigation: in a group, each person writes theirs alone first; with one user, invite their first cause before offering yours (on a request for a full run, proceed and fold theirs in).
3. Work backward to at most three distinct, plausible causal stories grounded in this plan's details. Look beyond technical failure to adoption, incentives and dependencies. Flag assumptions. For an informal decision one story may do.
4. For each story, name the earliest observable warning and a feasible preventive change.
5. Pick the one change or cheap test worth doing before commitment. Write a short revised plan fragment that includes it.

Keep imagined outcomes hypothetical; this is not a forecast.

**Return.** Up to three failure stories, each with its earliest warning; the leading risk; one cheap test or change; a revised plan fragment.

**Example.** Klein describes teams at kickoff told to assume the project has failed and write down why. People who had stayed quiet in planning named risks, because naming them was now the task, not dissent.

**Fits poorly when.** The decision is already made and cannot change, or no one in the room can change the plan, so the exercise is a ritual. It produces a long risk list with no owners or follow-up. It is read as a forecast of how likely failure is.

**Evidence.** practitioner-documented — Klein (HBR 2007). The underlying prospective-hindsight effect is studied (Mitchell, Russo and Pennington 1989: about 30% more correct reasons); no premortem trial was verified.

**Diagram.**
```text
            FAILED at <milestone>
     ┌───────────────┼───────────────┐
  story 1         story 2         story 3
  warn: <signal>  warn: <signal>  warn: <signal>
  fix: <change>   fix: <change>   fix: <change>
```

Sources: [Klein, Performing a Project Premortem (HBR 2007)](https://hbr.org/2007/09/performing-a-project-premortem), [article PDF](https://comprobo24.github.io/assignments/performing_a_project_premortem.pdf)
