## typed-resume-order-skips-parked-resume-rederivation

Added: 2026-12-05

Urgency: normal. A typed resume order can start a second run on a mandate that another session already finished.

Terms: Park = the durable record, with its payload copy, that a paused run leaves for a later resume. Discharge = the act of taking that park and resuming the run. Typed resume order = a resume instruction the operator writes into the session that paused.

Work-type verdict: plan-worthy. The Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md) excludes this item. The fix edits a duty sentence in a tracked skill surface, and a fired trigger never routes an exec-lane entry. The verdict rests on those two named instruments.

Origins: docs/history/backlog/2026-12-05-typed-resume-order-skips-parked-resume-rederivation.md

Roster: single origin. Two open rows cover pause-record fields in agents/skills/plans/budget-gate.md. They are docs/history/backlog/2026-12-03-budget-pause-record-missing-pause-timestamp-and-binding.md and docs/history/backlog/2026-12-04-review-round-park-stranded-no-durable-resume.md. Neither covers the entry point of a typed resume order, so neither joins this group. Two open plans edit the same skill file for other remedies. They are docs/history/plans/2026-12-04-retry-claim-execution-recovery.md and docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md. Neither prescribes this remedy, so the authoring session reads the duty text after they land.

Cause check: Expected: a resume order re-derives the paused run's disposition before any step runs. Observed: the pausing session started a fresh walk although a sibling session had discharged the park four hours earlier. History: seen: 31 for agents/skills/maintenance/survey-arms.md. The Parked-intent discharge duty landed on 2026-10-18. A commit on 2026-12-02 tightened it and routed the scheduler's tokened entry through its fixed-order guards. Lesson 213 stated the re-derivation rule in the corpus. The typed path stayed unordered, and the failure recurred on 2026-12-05. Why table: (1) The session read the order as a fresh walk. Observed in its first actions: the quota probe and the entry walk. (2) No skill step orders a discharge check on that path. Observed in the duty text, which fires on a park that is still set. (3) The lesson's trigger named only the parked-artifact path. Observed in docs/maintenance/lessons/family-d.md and widened in the same session. Level: cause. Self-made: yes, the harness's own park machinery moved the resume to another session. Delete option: none. The missing step is the defect.

Triggers: T1 yes, T2 yes, T3 no, T4 no.

Resolution: operator

Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md

Admission: the fix adds one duty sentence, so it is small priced net growth under the standing policy file. Witness: that file, an answered question that approves small priced net growth when every admission test passes. Lesson 213 carries three incidents in six weeks, all inside this repository, so they are history and not the witness. Expected catch frequency: every resume of a paused run. False-positive cost: one state-file read before a resume. Review date: 2027-03-05.

Prompt: Author a plan from this entry. The plan makes one change in the maintenance survey text. The Parked-intent discharge duty in agents/skills/maintenance/survey-arms.md names a typed resume order as a discharge path. Before any step of that resume, the session re-derives the mandate's disposition from the state file. Three signals stand the resume down with a report. They are a cleared park field, a `children[]` note naming the discharge, or the unit landed by another session. The discharge duty is correct and lacks this one arm, so the plan completes it and removes nothing. The plan pays the added line per the byte-budget gate with tightening in the same file. The plan cites lesson 213 as history evidence. The plan header binds the standing policy file named above, and the standing file's `for:` list names the plan.

Rejected alternatives:
- Rely on the corpus lesson alone: three witnesses show that a rule without a step on the running path does not prevent the failure. Evidence: docs/maintenance/lessons/family-d.md
- Add a state-file field that records which session discharged a park: it adds machinery beyond one sentence, and the `children[]` note already carries that record. Evidence: agents/skills/maintenance/state-file.md
- Fix it through the pause record's fields: that work belongs to two open rows on another surface, and it leaves the typed path unordered. Evidence: docs/history/backlog/2026-12-04-review-round-park-stranded-no-durable-resume.md
