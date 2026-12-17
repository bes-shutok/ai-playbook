## learn-row-event-claims-check

Added: 2026-12-18

Terms:

- Event claim: a statement in a backlog row or entry that a tool call was refused, failed, or passed.
- Hygiene before write: the paragraph in learn Step 1.8 and Step 1.9 that lists the checks run on a drafted row before it is written.

Work-type verdict: plan-worthy. A fired root-cause trigger never routes to the exec lane (investigate Stage 4). The fix also edits two steps of one skill file, so the placement of the new duty is a design choice. The entry routes to `docs/history/prompts/plan/`.

Origins:

- `docs/history/backlog/2026-12-18-learn-row-claims-not-checked-against-session-log.md`

Roster note: a single origin. The Stage 0 sweep found no open row on the same defect class. The nearest rows (`docs/history/backlog/2026-12-16-learn-standalone-corpus-write-handoff-gap.md` and `docs/history/backlog/2026-11-26-learn-tail-strand-no-post-stop-harvest.md`) concern commit and harvest timing, not claim content.

Cause check:

1. Seen: `seen: 13` (`cause_check.py seen --repo . agents/skills/learn/step-1-extract.md`, copied from the origin row at capture). T1 is yes by count. Most matches cite the file for other reasons, so the count does not show repeats of this failure.
2. Why chain: symptom, event claims in a row and an entry went beyond what the run observed. Mechanism, the Recurrence text was written from memory of a whole call sequence. Why it persists: the Step 1.8 and Step 1.9 hygiene checks cover form and repository facts. None covers the match between a stated event and a tool result.
3. Level: cause. The missing duty sits in the instruction that owns the write.
4. Self-made: no. The harness did not build the failing text. The author did.
5. Delete option: delete the hygiene-before-write paragraph of Step 1.9. Rejected below, because it is the only place the scans are required for off-tree rows.

Resolution: lean. Cause evidence: `agents/skills/learn/step-1-extract.md` lines 183 and 203. Both name checks of form and none of event claims. Lean claim: no machinery; harness non-test lines <= 0. The fix adds one sentence and removes the same amount by replacing the repeated scan list in Step 1.9 with a pointer to Step 1.8.

Backward check: the 2026-12-18 recurrence text would have been caught, because the `git diff`, `git commit` and `git worktree remove` claims have no tool result that shows a refusal.

Prompt:

Plan a change to `agents/skills/learn/step-1-extract.md`. Add one sentence to the Step 1.8 paragraph that applies the sensitive-data scan before the write. The sentence says: for each event claim in the drafted row, find the tool result in the run that shows it. Label any claim without one as inferred. An event claim is a call refused, failed, or passed. In the Step 1.9 "Hygiene before write" paragraph, replace the repeated list of scans with a pointer to Step 1.8. The harness line count then does not grow. Do not add a gate, validator, ledger, or checker script. Do not change the `investigate` re-derivation duty, which covers repository facts. Done when both steps carry the duty, the net non-test line change on harness surfaces is zero or less, and `cause_check.py lean-check` passes. Prose changes need no test suite.

Rejected alternatives:
- Add a checker script that scans rows for refusal verbs: no witnessed incident of a second miss; a script cannot read the session log (docs/history/backlog/2026-12-18-learn-row-claims-not-checked-against-session-log.md)
- Extend the investigate two-command re-derivation to session events: that duty covers repository state at entry write; the failing text was a row written by learn (agents/skills/investigate/SKILL.md)
- Rely on the review panel to catch it: workers read the diff and repository, never the session log (agents/skills/doing-code-review/SKILL.md)
- Delete the hygiene-before-write paragraph of Step 1.9: it is the only place the scans are required for off-tree rows (agents/skills/learn/step-1-extract.md)
