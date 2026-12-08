# Systems-thinking methods: where they fit in practice

Scope: 7 web searches, no page fetches. Items from search results are tagged [S]. Items from my own background knowledge are tagged [mem] and are NOT verified in this session. Treat [mem] URLs as pointers to check.

Cross-cutting finding: for every method here, the evidence is practitioner-documented or conceptual. The only "studied" results are (a) people's poor grasp of stocks and flows, and (b) community group model building (descriptive, small-n). No outcome trials were found for iceberg, archetypes, leverage points or double-loop learning.

---

## 1. Iceberg model (events / patterns / structures / mental models)
**Fits well**
- Social policy, homelessness (NPC, UK charity think-tank). Walks one event (a person becomes homeless) down to patterns, structures (reduced social housing, weaker tenant rights) and beliefs (rough sleeping as a "lifestyle choice"). Changes the question from "who needs help" to "which policy and belief produce this". [S] https://www.thinknpc.org/resource-hub/the-iceberg-model/
- Facilitated team or community workshops. Alberta's Collaborative Leadership resource gives a four-step sequence: events, then patterns, then structures, then the assumptions that built the structures. It works as a group "drill down" script after an incident. [S] https://colab.alberta.ca/Mtds/Frame/Pages/Iceberg.aspx
- Personal habits (weak anchor). A primer's "more colds when I haven't rested" runs from event to pattern to belief. This is an illustration, not a documented case. [S] https://www.slideshare.net/slideshow/mental-models-short/130015020
- Software post-incident review (event = outage, pattern = third similar one, structure = on-call and release incentives, mental model = "speed over safety"). Plausible and widely taught, but I found no documented case. [mem, anecdotal]

**Fits poorly / misused:** Used as a root-cause checklist for a single one-off event. NPC itself warns that its simplicity is a weakness. A critic notes the metaphor can reinforce linear, top-to-bottom causation. Attribution to Senge or Meadows is unclear (not verified). [S] https://www.thinknpc.org/resource-hub/the-iceberg-model/

**Evidence:** anecdotal to practitioner-documented. No studies found.
**Offer cue:** The user keeps listing incidents ("then X broke again, then Y") or asks "why does this keep happening to us / what's really going on?" Also: "people just don't care / it's a culture problem".

---

## 2. Stocks and flows (Meadows)
**Fits well**
- Anything accumulating or draining where people argue about rates. Meadows' bathtub: a stock changes only through inflow minus outflow, and it lags. Her framing: understanding stocks and flows gets you far on complex behaviour. [S] https://donellameadows.org/systems-thinking-resources/
- Climate and mass balance (studied). Sterman and Booth Sweeney found that even MIT graduate students often say a stock can fall while inflow exceeds outflow ("bathtub dynamics", the CO2 task). Practitioners reading "emissions are falling, so concentration falls" are making this error. The study shows the method is needed because intuition fails. [S] https://typeset.io/pdf/bathtub-dynamics-initial-results-of-a-systems-thinking-1fgxt67jgj.pdf ; Sterman 2008, Science, "Risk communication on climate: mental models and mass balance" [mem]
- Personal and software backlogs (anecdotal). Sleep debt, savings, inbox, bug backlog, tech-debt stock: the question "is inflow bigger than outflow?" reframes "work harder" into "reduce inflow or raise drain". Little's Law for queues is the engineering cousin [mem]. No documented case found.

**Fits poorly / misused:** Drawing stocks and flows for things that are not conserved or countable (morale, "culture"). Quantities get invented. Also premature for one-off decisions with no accumulation.

**Evidence:** studied (people misread stocks/flows; Sterman & Booth Sweeney); the benefit of applying it is practitioner-documented.
**Offer cue:** "We keep clearing the backlog and it refills", "we're hiring/fixing as fast as we can and it isn't getting better", "emissions/spend/bugs are down but the total is still going up". Any argument about a rate when the real issue is a level.

---

## 3. Causal loop diagrams (CLDs)
**Fits well**
- Community health, group model building. Rural Australian childhood-obesity study: 12 stakeholders built a CLD, then about 50 community leaders refined it in a day. Output grouped into four domains (social influences, fast food, sport, activity). [S] https://pmc.ncbi.nlm.nih.gov/articles/PMC4496094
- WHO STOPS, Victoria: six communities built CLDs over two sessions each in a 5-year trial; a 2024 follow-up examined shifts in individual mental models. [S] https://link.springer.com/10.1186/s12889-024-18354-8
- Children's wellbeing, British Columbia: 31 stakeholders, two communities, 250 variables and 63 feedback loops. Shows the diagram's size problem as well as its reach. [S] https://pubmed.ncbi.nlm.nih.gov/34808588/
- Merging 13 community CLDs into one summary diagram rated useful as a communication tool. [S] (search summary; see the Springer/PMC results above; exact URL not verified)

**Fits poorly / misused:** Producing a hairball (250 variables) that nobody can act on. Diagrams made by one person alone with no stakeholders. Treating a CLD as a prediction when it has no quantities. Review noted participatory systems work rarely reports resulting collective action, so outcome evidence is thin. [S]

**Evidence:** practitioner-documented, many small descriptive studies. No pooled effects. Evidence on shared understanding is stronger than evidence on changed outcomes.
**Offer cue:** "It's complicated, everything affects everything", or two stakeholders each blame the other ("A causes B" / "no, B causes A"). Also: "the more we do X, the more Y, which then needs more X".

---

## 4. Systems archetypes
Primary source: Daniel Kim's Systems Thinker booklets. https://thesystemsthinker.com/wp-content/uploads/2016/03/Systems-Archetypes-I-TRSA01_pk.pdf (II and III at the same path, TRSA02E / TRSA03_pk). Pocket guide: https://thesystemsthinker.com/wp-content/uploads/2016/01/PG02E-A-Pocket-Guide-to-Using-the-Archetypes.pdf

| Archetype | Where it fits, with anchor | Evidence |
|---|---|---|
| Fixes that fail | Adding servers to mask a memory leak (illustrative); tech-debt initiatives stalling because actors have conflicting goals (Rimell essay). Meadows' canonical: antibiotics/pesticides breeding resistance [mem]. https://medium.com/@Smrimell/escape-the-trap-avoiding-traps-in-software-development-with-systems-thinking-cbc20af7c719 [S] | anecdotal |
| Shifting the burden | Ops hand-fixing instead of automating; feature flags hiding bugs (illustrative, from a skill file, not a case). Systems Thinker intro: quick symptomatic fix undermines the fundamental one. https://thesystemsthinker.com/introducing-the-systems-archetypes-shifting-the-burden/ [S]. Personal: caffeine for sleep debt, [mem] | practitioner |
| Limits to growth | People Express Airlines: growth outran service capacity; classic simulation case (Sterman, Business Dynamics; HBS case) [mem, not verified]. Startups hitting hiring/onboarding limits | practitioner |
| Tragedy of the commons | Shared CI runners, shared staging, shared on-call attention. Evidence that commons can be governed: Ostrom, Governing the Commons (1990) [mem, not verified this session]. Fisheries and community resources | studied (Ostrom, field studies) |
| Escalation | Microservice teams duplicating features in response to each other; alert thresholds chasing each other (illustrative, [S] via thinkinsights). Kim: "Escalation: the underlying structure of war" in booklet II. Price wars, arms races | practitioner |
| Success to the successful | Kim booklet: IS team modelling technology transfer, where the old email system's success starved the new one; legacy monolith vs new architecture [S]. Personal: the one project that gets all the time | practitioner |
| Eroding (drifting) goals | Kim's "Lengthening delivery times" example [S]. NASA before Challenger: launch criteria loosened after each "no-harm" flight (Vaughan, normalization of deviance) [mem, not verified]. Personal: lowering the gym/diet target after each miss | practitioner |

Software/acquisition: SEI report applies archetypes to acquisition programs as anticipatable failure patterns. https://www.sei.cmu.edu/documents/835/2010_005_001_15242.pdf [S] (a report, not a trial).

**Fits poorly / misused:** Pattern-matching a story onto an archetype with no loop evidence (confirmation bias). Forcing one archetype when several overlap. Using them as labels to win an argument. Little validation that archetype diagnosis improves decisions.

**Evidence:** practitioner-documented (Senge, Kim); case value, not studies. Only the commons has strong empirical work.
**Offer cues:**
- Fixes that fail / shifting the burden: "we fixed it and it came back", "the workaround is now permanent", "we depend on one person/script to rescue it".
- Limits to growth: "it worked great, now it's plateauing/slowing despite more effort".
- Commons: "everyone uses it, nobody maintains it".
- Escalation: "they did X so we had to do more X".
- Success to the successful: "the winner keeps getting all the resources/people".
- Eroding goals: "we lowered the target / that's good enough now" repeated.

---

## 5. Double-loop learning (Argyris)
**Fits well**
- Repeated failure of "obvious" fixes in capable teams. Argyris (HBR 1991, "Teaching Smart People How to Learn"): high-performing professionals rarely fail, so they get defensive and learn poorly from failure. Drawn from about 15 years of fieldwork with consultants; the worked case is a consulting/OD firm. No outcome measures reported. [S] https://psnet.ahrq.gov/issue/teaching-smart-people-learn ; text: https://libs.uga.edu/reserves/docs/main-archive/2022/main-fall2022/han-eadu8410e/w6_argyris-teaching-smart-people-how-to-learn.pdf
- Patient safety. AHRQ PSNet lists the article for healthcare safety culture: incidents are single-loop fixed (new checklist) while the governing assumptions go unchallenged. [S, listing only]
- Software retros and postmortems: asking "which assumption about our process made this seem fine?" rather than "which step failed?" Blameless-postmortem practice is the nearest relative [mem, anecdotal].
- Personal: when a habit plan keeps failing and "try harder" is the only variant, question the goal or the identity behind it [anecdotal].

**Fits poorly / misused:** Time-pressed, low-stakes problems where a single-loop fix is enough. Also used as a rebuke ("you need to examine your assumptions") on someone who has not asked. Argyris warns the defensive reasoning it targets blocks the very conversation needed.

**Evidence:** conceptual plus case/fieldwork (Argyris & Schon). No independent outcome studies found. [S]
**Offer cue:** "We keep doing a retro and nothing changes", "we tried everything and the same thing happens", or the user defends an approach with "but that's how it has to work".

---

## 6. Meadows' leverage points
Source: Meadows, "Leverage Points: Places to Intervene in a System" (1999). https://donellameadows.org/systems-thinking-resources/ [S]
**Fits well**
- Information flows. Meadows' own examples: Dutch houses with the electric meter in the hall used about a third less electricity; the US Toxic Release Inventory cut emissions by making them public [mem, from the essay; not verified here].
- Farming transition planning. Groningen centre applies the ladder: parameters (subsidies, taxes, standards) are the weakest levers and deeper ones matter more. [S] https://www.rug.nl/cf/research/research-centres/centre-for-sustainable-agriculture-transition/aangrijpingspunten-voor-de-landbouwtransitie?lang=en
- Comparing three rural landscape case studies with a leverage-points lens (Fischer et al., 2022, proof of concept). [S] https://link.springer.com/article/10.1007/s11625-021-00956-5
- Abson et al. (2017) compress the 12 points into four realms (parameters, feedbacks, design, intent), a more usable form [S].
- Software or org: teams tweak parameters (sprint length, headcount, thresholds); the ladder prompts moving to feedback delay, rules or goals [mem, anecdotal].

**Fits poorly / misused:** Treated as a ranked recipe ("go to the paradigm level"), or as linear leverage. A Forum for the Future paper argues the lever metaphor implies linear change and proposes deeper "potential" instead. Meadows herself said there are no silver bullets and that she distrusted her own list. [S] https://link.springer.com/doi/10.1007/s11625-021-00956-5

**Evidence:** practitioner-documented and conceptual; a few case-comparison papers. Not tested.
**Offer cue:** "We keep tweaking the numbers/budget/process and nothing moves", "what's the one thing that would change this?", or the user lists parameter-level fixes only.

---

## Surprises and caveats
- Hard evidence is scarcest exactly where the methods are most popular (archetypes, iceberg).
- The best-studied piece is a failure of human intuition (stocks and flows), which is the strongest reason to offer it.
- Community CLD work shows strong process evidence but weak evidence that action followed.
- Many software "archetype case studies" are blog or tool-config illustrations, not documented cases.
- Not verified: Ostrom, People Express, NASA/Vaughan, Dutch meter and TRI examples, Sterman 2008 Science. Fetch before citing.
