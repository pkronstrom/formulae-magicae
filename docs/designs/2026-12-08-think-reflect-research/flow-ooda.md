# Thinking methods: where they fit (OODA in depth)

Search budget: 12/12 used. Fetched pages are marked [fetched]; search-snippet-only items are [snippet]; items from my background knowledge are "not verified".
Overall finding: for almost every method the *documented* evidence is practitioner or consultancy writing, not controlled studies. Only PDSA (healthcare QI literature) and Cynefin (HBR plus healthcare papers) have peer-reviewed footing, and I did not read those papers in full.

---
## OODA (extra depth)

### What the primary sources actually say
- MCDP 6 (USMC, ch. 2) [fetched]: "multiple OODA loops spin simultaneously, although not necessarily at the same speed" as each commander cycles "at their own level and locale". "The aim is not merely rapid action, but also meaningful action", and tempo includes "the willingness to bide time when the situation calls for patience." It says the model applies to "individuals in hand-to-hand combat or large military formations", and gives no worked example. https://irp.fas.org/doddir/usmc/mcdp6/ch2.htm
- Boyd's real model is not a plain loop. Orientation is the centre. Boyd splits it into genetic heritage, cultural tradition, previous experience, new information and analysis/synthesis, and only analysis/synthesis is under your control (Commoncog summary [fetched]). Osinga's *Science, Strategy and War* argues the simple "faster loop wins" reading is incomplete [snippet]. Commoncog's critique of pop-OODA: "Observe more! Orient better! Decide quickly!" is "RUN HARDER" advice. It also rates Boyd's ideas as plausible argument, not proven practice. https://commoncog.com/much-ado-about-the-ooda-loop/ ; Routledge listing: https://www.routledge.com/Science-Strategy-and-War-The-Strategic-Theory-of-John-Boyd-1st-Edition/Osinga/p/book/9780203088869
- Critique that one tempo across a hierarchy is unrealistic, because levels have different natural rhythms and speeding up higher levels runs into information overload [snippet]: https://thestrategybridge.org/the-bridge/2014/3/30/the-myth-of-mission-command

### Fits well outside air combat (2-3 anchored situations)
1. Security incident response / detection engineering. Red Canary (now Zscaler) CIRT walked a real malware infection through O-O-D-A, then looped again to tune the detector, and still assesses each detection on speed and accuracy [snippet]. Changed: detections were refined by repeated loops rather than a one-off fix. Practitioner-documented, vendor blog. https://redcanary.com/blog/ooda-loop-improving-detection ; SecurityWeek, "humans remain central": https://www.securityweek.com/sometimes-forgotten-foundation-ooda-loop-human/amp/
2. Resuscitation and airway emergencies. Josh Farkas/Scott Weingart-style EMCrit talk on OODA and System 1 for resuscitation [snippet only, a discussion thread]: https://emcrit.org/?p=14229 . The AAADA emergency-decision cycle (Asken, a police psychologist, derived from OODA) is used for failed-airway prep [snippet]: https://mobile.fpnotebook.com/ER/Manage/EmrgncyDcsnCycl.htm . A healthcare editorial links OODA to austere medicine but cites no outcome study [fetched]: https://journals.cambridgemedia.com.au/jhtam/volume-5-number-2/ooda-loop-high-stress-healthcare-environments-observe-orient-decide-act . Evidence: anecdotal/conceptual. I found no peer-reviewed outcome data.
3. Business strategy: Commoncog's examples are Amazon two-pizza teams and Koch's decentralised subsidiaries, offered as analogies to Boyd's organisational ideas, not proof [fetched].
- Not found in the budget (not verified): negotiation, sports (beyond blog posts and a football/concussion book review), debugging/ops, firefighter incident command, personal projects. The fit for debugging, ops and personal fast-feedback projects is my inference: short observe-act cycles, cheap actions, and a model of the system that needs revising. Treat as hypothesis. Fit criterion that holds across all the examples: a live adversary or changing situation, a cheap or reversible action, and feedback faster than your plan decays.

### Nested / multi-level loops
- Doctrine: MCDP 6 says loops run at several levels simultaneously and at different speeds [fetched]. Boyd's own "Organic Design for Command and Control" (not fetched, not verified): the slow loop is shared orientation and intent ("implicit guidance and control") that lets fast subordinate loops run without waiting for orders. Commoncog and other commentators stress shared mental models and trust (snippet).
- Concrete mapping, my synthesis, not a documented source:
  - Strategic loop (weeks to months): is the goal still right? Re-orient on intent, constraints, what we learned.
  - Milestone loop (days): did the last milestone land? Re-plan the next two.
  - Action loop (minutes to hours): run the command or test, read the result, adjust.
  - Rule: the faster loop never changes the goal alone. It escalates to the slower loop when observations contradict the orientation (repeated surprises, a failed assumption). The slower loop sets intent and limits for the faster one.
- Related documented nesting: PDSA ramps (small tests nested in larger rollouts) and the Army's Before-Action/After-Action review cycle (see below) both put a fast loop inside a slower learning loop.

### OODA applied to AI agents: Schneier and Raghavan [fetched]
IEEE Security & Privacy, Sept/Oct 2025. https://www.schneier.com/essays/archives/2025/10/agentic-ais-ooda-loop-problem.html (PDF: https://www.schneier.com/wp-content/uploads/2025/10/Agentic-AIs-OODA-Loop-Problem.pdf)
- Thesis: classic OODA assumes trusted inputs. Agents pull untrusted content (web, RAG, tools) into every stage. "The adversary isn't inside the loop by accident; it's there by architecture." "A sticker fools computer vision, a string fools an LLM."
- Risks by stage. Observe: prompt injection, spoofed inputs. Orient: poisoned training data, context manipulation. Decide: reward hacking, misalignment. Act: tool confusion, action hijacking. Poison persists in chat history and caches.
- Trilemma: fast, smart, secure, pick two. Faster loops leave less time to verify.
- Defences are diagnostic, not prescriptive: semantic integrity, architectural separation of data and control paths, limit trust in sources, treat persistent memory as a liability.
- Implications for an agent running OODA *with a user* (my inference):
  - Observe: label provenance of every input. Say which observations came from the user, the repo, or the web.
  - Orient: show the orientation (the assumptions and model of the situation) to the user, because that is the stage the user can correct and the attacker can poison. Making orientation visible is the main lever.
  - Decide: the user owns decisions that are irreversible or cross a trust boundary. The agent proposes.
  - Act: prefer small, reversible actions. Keep the agent's loop speed matched to what the user can verify, not to what the agent can do.
  - Escalate from the fast loop to the user (the slow loop) on surprise or on untrusted instructions found in data.

### Fits poorly / misused
- Stable, plannable work with slow feedback (a build with fixed specs, a long regulatory process, a multi-year renovation): there is no adversary or fast change, and loops add churn. MCDP 6 itself warns speed is not the goal [fetched]. Common misuse: "go faster", or reading OODA as a speed mantra or a four-box checklist while skipping orientation (Commoncog, Osinga). Also misused when observation cannot be trusted (Schneier) or is itself the bottleneck, as the healthcare editorial notes [fetched].
- Evidence strength: practitioner-documented and doctrinal. Little tested outside the military. Peer-reviewed support for OODA-training benefits was not found.
- Offer cue: "Things keep changing under me", "I don't know what's going on yet, I just have to try something", "the situation moved before I finished planning", or an agent that has run the same fix three times without re-reading the situation.

---
## Theory of Constraints
- Anchors:
  1. Microsoft IT "XIT" sustaining engineering, David Anderson and Dumitriu, "From Worst to Best in 9 Months: Implementing a Drum-Buffer-Rope Solution in Microsoft's IT Department" (2005). Baseline lead time about 5.5 months (155 days). Kanban University's summary claims lead time fell to 12 days, throughput up 230% and on-time delivery 98%. The big gains came from controlling WIP and changing policies, not from automation. The case-study figures are promotional and I did not read the original paper. https://kanban.university/resources/casestudies/xit/ ; https://kanban.university/wp-content/uploads/2024/02/XIT_Executive-Summary_FINAL.pdf
  2. Software team with a tiny test team limiting 15 developers: the bottleneck sets the pace, so adding developers does nothing [snippet, illustrative, not a case]. https://medium.com/slido-dev-blog/what-is-the-theory-of-constraints-and-why-i-should-bother-2727381217d8
  3. Personal workflow (Goldratt's *The Goal*, 1984; *The Phoenix Project* applies it to IT ops): not verified here. Fit is plausible wherever one person's review, approval, or attention gates the flow.
- Poor fit / misuse: optimising a non-bottleneck, or treating TOC's five steps as waterfall in fast-changing DevOps (critique in TechTarget [snippet]: https://www.techtarget.com/news/Do-DevOps-and-the-Theory-of-Constraints-still-relate/861325/). Also poor when the work has no steady flow (one-off projects).
- Evidence: practitioner-documented (Anderson case, partly vendor); academic TOC literature exists but I did not review it.
- Offer cue: "We're adding people and it isn't getting faster", "everything piles up at X / waiting on review", "I'm always busy but nothing ships".

## TRIZ contradictions
- Anchors: evidence was thin in the search. Altshuller derived 40 inventive principles and a 39-parameter contradiction matrix from about 40,000 patents (matrix 1971) [snippet]. https://en.wikipedia.org/wiki/TRIZ . Corporate adoption (Samsung, Intel, Boeing, P&G, GE; Ford, Rolls-Royce) is stated in a vendor whitepaper and Wikipedia without specifics: unconfirmed. A software variant (Bukhman, 24 parameters and 40 software principles) is tied to Invention Machine/Goldfire: https://link.springer.com/chapter/10.1007/978-981-16-1041-7_8 . An LLM-augmented TRIZ paper with an in-pipe robot case: https://arxiv.org/pdf/2408.05897
- Fits: a design or process trade-off stated as "improve A makes B worse" (speed vs. quality, flexibility vs. cost, security vs. usability). Generalisation to work/personal life is my inference.
- Poor fit: problems that are not real contradictions (just under-resourced), or when forced through the matrix mechanically. Original matrix is mechanical-engineering based (my understanding).
- Evidence: anecdotal/vendor. Weakest of the set.
- Offer cue: "If we do X, we lose Y", "we keep going back and forth between two options".

## PDSA / small tests of change
- Anchors (IHI, fetched) https://www.ihi.org/how-improve-model-improvement-testing-changes :
  1. Diabetes planned visits: one doctor asked one patient on a Tuesday, a prediction was written first, the next cycle covered five patients.
  2. ED extremity x-ray length of stay: quick-look on one shift, then two days, then two weeks, then standard. A PDSA ramp.
  3. CABG extubation: separate PDSA series on pain dosing, sedative dose and respiratory therapist support.
- Guidance: "What change can we test by next Tuesday?"; sample the next 10; paper data is fine; state a prediction first and compare in Study.
- Misuse (IHI): testing too big too early; seeking consensus during testing; skipping data or reflection; avoiding failed tests; one cycle and stop. Also "rarely failing may mean you aren't testing boldly enough".
- Evidence: studied in healthcare QI literature (IHI Breakthrough Series, systematic reviews on PDSA fidelity: not fetched, not verified). Quantified IHI outcomes not retrieved. Other sources: https://www.ahrq.gov/cahps/improvement-guide/improvement-models/plan-do-study-act.html
- Offer cue: "I want to roll this out to everyone", "we'll just try it for a quarter", or a debate about whether a change will work that a one-day test could settle.

## Cynefin (Snowden)
- Anchors: Snowden and Boone, "A Leader's Framework for Decision Making", HBR Nov 2007 (PDF not machine-readable; examples not extracted). https://www.isbe.net/Documents_Ed_Stat/Leaders_Framework_Decision_Making.pdf ; PubMed entry https://pubmed.ncbi.nlm.nih.gov/18159787/ . Domains: clear (sense-categorise-respond), complicated (sense-analyse-respond), complex (probe-sense-respond via safe-to-fail experiments), chaotic (act-sense-respond), plus confusion [snippet]. Healthcare variant "act-probe-sense-respond" for time-critical emergencies [snippet]: https://pmc.ncbi.nlm.nih.gov/articles/PMC8956206 . Culture-change example classified as complex [snippet].
- Fits: choosing the method *before* analysis, e.g. when a team argues about whether to plan or experiment; org/culture change (complex, so experiment).
- Poor fit / misuse: turning it into a 2x2 sorting exercise, or using it for problems already clearly known. Snowden stresses the cliff between clear and chaotic (complacency) and that leaders impose order on complex problems: from memory, not verified.
- Evidence: practitioner-documented plus conceptual papers. Not experimentally tested (my understanding).
- Offer cue: "Why don't best practices work here?", "we keep planning and the plan keeps breaking", "no one agrees what kind of problem this is".

## Wardley mapping
- Anchors:
  1. HS2/DfT, James Findlay (GOV.UK Government Technology blog, 2014) [fetched]: plotted technology components by user value against evolution. Stakeholder talk shifted to value and user needs, a strategy emerged on delivery method, open standards and procurement, and the team could justify technology choices instead of following trends. He says it was too early to judge full benefits. https://governmenttechnology.blog.gov.uk/2014/04/16/guest-post-mapping-the-way-to-a-strategy
  2. DVLA enterprise technology vision (Methods consultancy, promotional) [snippet]: https://methods.co.uk/wp-content/uploads/2020/06/DVLA-High-level-technology-vision-and-capability-mapping.pdf
  3. DWP roadmap discovery (Methods, promotional) [snippet]: https://methods.co.uk/wp-content/uploads/2024/09/DWP-Creating-a-strategic-roadmap-for-a-digital-first-DWP.pdf
  Other users named: NHSBSA, NHS Digital, GDS (TPXimpact page). Wardley's own account of Fotango and GDS: not verified.
- Fits: build-vs-buy/outsource decisions, aligning stakeholders on a shared picture of a value chain.
- Poor fit: small tactical choices, solo personal decisions with no value chain, or when users won't invest the effort (my inference). Maps can become the deliverable instead of the decision.
- Evidence: practitioner-documented, no controlled studies found.
- Offer cue: "Should we build or buy this?", "everyone has a different picture of how this fits together", "we're copying what competitors do".

## After-action review
- Anchors:
  1. US Army National Training Center: observer-controllers run AARs during two-week rotations. CBS/HBS piece describes Captain Steckleson's squadron improving mid-rotation [fetched]: https://www.cbsnews.com/news/learning-in-the-thick-of-it
  2. Darling, Parry and Moore, "Learning in the Thick of It" (HBR 2005): civilian adaptation, the Before-Action Review and "After Review Cycle", mini-AARs at each milestone, with the Army's opposing-force unit as the model [fetched summary above]. Also Inc. profile [snippet]: https://www.inc.com/leigh-buchanan/how-the-army-learns-from-its-mistakes-and-you-can-too.html . Origin: post-Vietnam Army, TC 25-20 *A Leader's Guide to After-Action Reviews*. AAR starts from intended vs actual result [snippet].
  3. Garvin, *Learning in Action* (HBS Press, 2003) covers Army, Xerox, others [snippet, not read].
- Fits: end of every project milestone or incident; daily AARs during intense periods.
- Poor fit / misuse (HBR piece [fetched]): a one-time meeting or postmortem report; identifying lessons without changing behaviour; blame; writing for corporate audiences instead of the team; rolling out everywhere at once.
- Evidence: practitioner-documented, case-based. Measured outcomes were not given in the sources I read.
- Offer cue: "That didn't go as planned", "we keep making the same mistake", "what did we learn?", end of a sprint or trip.

---
## Cross-cutting
- Pairing: Cynefin picks the mode (complex means probe, which is a PDSA or OODA loop); TOC finds where to loop; AAR is the slow loop that updates orientation. This pairing is my synthesis.
- Biggest gaps: negotiation, sports, debugging, and personal-project evidence for OODA; Samsung/Ford TRIZ details; the original Anderson paper; HBR Cynefin article body.
