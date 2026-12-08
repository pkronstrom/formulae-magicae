# Red team

**Recognize.** A developed plan, argument or claim needs to survive a purposeful challenge, and its owner is invested while nobody close to it will push back. Cues: "poke holes in this", "I'm pitching this tomorrow", "everyone I've told loves the idea". This is for plans and claims, not security review of code.

**Mechanism.** An assigned challenger escapes the owner's investment. The aim is falsification: find the conditions under which a key claim breaks, then test or repair it, rather than inventing objections.

**Apply.**
1. Ask who will act on bad findings. If no one will, say so; the exercise is then mostly for the user's own judgment.
2. Restate the plan or claim fairly, in a form its owner would accept.
3. List the critical assumptions, edge cases and evidence thresholds. Pick the two most consequential to success.
4. Attack those two with counterexamples, conflicting evidence or conditions where they fail.
5. State what survives. Propose a repair, a robustness check, or a test that could falsify the claim.

**Return.** The most consequential weakness, why it matters, and a repair or falsification test.

**Example.** Zenko's book, as its reviewers summarize it, describes Federal Aviation Administration red-team findings on airport security that were ignored before 9/11. The case shows both the value of an outside challenge and its main failure: nobody with authority used the result.

**Fits poorly when.** No sponsor is willing to hear bad news or act on it. It becomes generic devil's advocacy with a predetermined "no". The decision is small. The target is code or infrastructure security, which needs a technical review.

**Evidence.** practitioner-documented — Zenko, *Red Team* (2015), surveying military, intelligence and business practice; no controlled studies.

**Diagram.**
```text
claim ─┬─ assumption 1 ── counterexample ✗ ──▶ repair
       ├─ assumption 2 ── survives ✓
       └─ test that would falsify the claim
```

Sources: [Zenko, Red Team (CFR)](https://www.cfr.org/book/red-team), [ASIS review: six best practices](https://www.asisonline.org/security-management-magazine/articles/2020/12/book-review-red-team-how-to-succeed-by-thinking-like-the-enemy/), [RAF Air Power Review (FAA example)](https://www.raf.mod.uk/what-we-do/centre-for-air-and-space-power-studies/aspr/apr-vol19-iss3-review4-pdf/)
