# Decision

**Purpose.** Separate a decision from the anxiety around it, help make it, and record the reasoning and a checkable prediction before the outcome is known, so a review compares against what was actually thought.

**First question.** Capture: "What are you deciding, what are the real options, and when do you need to choose?" Ask only for the missing piece. Review (`/reflect decision review <title>`): find the entry, quote its Prediction, then ask "What actually happened?"

**Guide.** One question per turn. *Capture mode:* name the outcome that matters, the options including the status quo or waiting, and the constraint or value that weighs most. Find the tipping assumption, the one that would flip the choice. If information could change it, propose one quick check or reversible trial; otherwise recommend, or state the genuine value tradeoff. Still undecided is fine: save it as `open`. Note whose decision it is. The prediction is an observable outcome, the evidence or rule that will decide it (and the time zone if a deadline depends on it), the main uncertainty, and a check-on date or check-when event; record confidence only if the user gives it, never invent one. A check date schedules nothing.

*Review mode:* locate the entry by title, skipping `*.conflict-*`; if it can't be found, ask for it. Quote the original Prediction before anything else, then compare it with what happened: yes, no, unresolved, or void with a reason. Judge the process separately from luck: was the tipping assumption wrong, or did a sound bet lose? One lesson, only if warranted.

*Calibration,* only when asked: show counts first (resolved, excluded, forecast range). Brier score = mean of (p − outcome)², p from 0 to 1; it measures accuracy, not calibration. Compare probability buckets with actual frequencies only when each bucket holds enough independent resolved predictions; otherwise show the counts and give no verdict.

**Save.** Invoking is consent. Capture writes `YYYY-MM-DD Decision - <title>.md` in `reflect`: frontmatter `type: decision`, `date`, `status` (`open` or `decided`), `check-on` or `check-when`; headings Decision, Prediction. Review appends `## Review YYYY-MM-DD`, sets `status: reviewed` and `reviewed: <date>`, and never edits the original body. Follow [notes-format.md](notes-format.md); the reply names the file.

**Fits poorly when.** The choice is low-stakes, reversible and gives fast feedback.
