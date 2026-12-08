# Cynefin

**Recognize.** People are applying procedures, expert analysis or experiments without agreeing how predictable the situation is. Cues: "best practice doesn't work here", "we keep planning and the plan keeps breaking", "no one agrees what kind of problem this is", a team arguing whether to plan or experiment.

**Mechanism.** Choose the response from the nature of cause and effect, not from how hard the task feels, and choose it before the analysis starts. Different parts of one problem can warrant different responses.

**Apply.**
1. Clear: the relationship is obvious and stable. Sense, categorize, respond with a validated practice. Complicated: analysis or expertise can resolve it. Sense, analyze, respond.
2. Complex: outcomes emerge from interactions and prediction is weak. Probe with safe-to-fail experiments, sense, respond. Chaotic: the situation is unstable and urgent. Act first to contain harm, then sense and adjust.
3. If the domain is unclear (confusion), split the situation into parts and name the evidence that would tell the domains apart. Reclassify as conditions change.

A complex classification usually hands off to a small-test loop ([pdsa.md](pdsa.md)).

**Return.** A tentative domain, the evidence for it, the fitting response, and a reason to switch domains.

**Example.** Diagnosing a reproducible dependency failure is likely complicated: analysis will find it. Working out how teams will change behavior under a new ownership model is a better candidate for a small probe.

**Fits poorly when.** It becomes a 2×2 sorting exercise that replaces judgment. The problem is already clearly understood.

**Evidence.** practitioner-documented — Snowden and Boone (HBR 2007) plus conceptual and healthcare papers; not experimentally tested.

**Diagram.**
```text
┌ COMPLEX ─────────────────┬ COMPLICATED ─────────────┐
│ probe→sense→respond      │ sense→analyze→respond    │
├──────────── confusion: split into parts ────────────┤
│ act→sense→respond        │ sense→categorize→respond │
└ CHAOTIC ─────────────────┴ CLEAR ───────────────────┘
```

Sources: [Snowden and Boone, A Leader's Framework for Decision Making (HBR 2007)](https://www.isbe.net/Documents_Ed_Stat/Leaders_Framework_Decision_Making.pdf), [Snowden 2011, Good fences make good neighbors](https://thecynefin.co/wp-content/uploads/2025/07/snowden-2011-good-fences-make-good-neighbors-m-1-2.pdf#page=9), [PubMed entry](https://pubmed.ncbi.nlm.nih.gov/18159787/)
