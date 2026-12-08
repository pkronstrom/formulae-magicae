# Wardley mapping

**Recognize.** A strategic build, buy, outsource or invest decision depends on user needs, dependencies and how mature each part of the market is. Cues: "should we build or buy this?", "everyone has a different picture of how this fits together", "we're copying what competitors do".

**Mechanism.** A value chain anchored to a user need is mapped against the evolution of each capability, from novel to commodity. The axes are visibility to the user and market evolution, not architecture layers or technical debt. Placing parts on a shared map moves the talk from preferences to evidence about need and maturity.

**Apply.**
1. Name the user and the need. List only the capabilities and dependencies that matter to the decision. Place parts higher the more visible they are to the user.
2. Position each component by market evidence: genesis, custom, product, commodity or utility. Mark your confidence and likely movement. Treat regional, regulatory or integration differences as context, not a reason to move everything left.
3. Decide which components warrant experiments, custom development, procurement or standardization. Check switching costs, maturity evidence and build capability before recommending a move.

**Return.** A small map or table and one strategic implication whose assumption can be tested.

**Example.** At the UK's HS2 rail programme, the technology team plotted components by user value against evolution (Findlay, 2014). Stakeholder talk shifted to value and user needs, a strategy on delivery method, open standards and procurement followed, and the team could justify technology choices instead of following trends. Findlay said it was too early to judge the full benefit.

**Fits poorly when.** The choice is small and tactical, or personal with no value chain. People will not invest the effort to place components on evidence. The map becomes the deliverable instead of the decision.

**Evidence.** practitioner-documented — public-sector blog posts and consultancy case studies (some promotional); no controlled studies found.

**Diagram.**
```text
visible   │ [user need]
          │          ● workflow
          │                              ● payments
invisible └──────────────────────────────────────▶
           genesis   custom   product   commodity
```

Sources: [Findlay, Mapping the way to a strategy (GOV.UK)](https://governmenttechnology.blog.gov.uk/2014/04/16/guest-post-mapping-the-way-to-a-strategy), [Learn Wardley Mapping](https://archive.learnwardleymapping.com/)
