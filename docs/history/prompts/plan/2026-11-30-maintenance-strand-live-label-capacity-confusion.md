## maintenance-strand-live-label-capacity-confusion

Added: 2026-11-30

Work-type verdict: plan-worthy. The result token is produced by the runtime script, pinned by its existing tests, and described by the maintenance survey consumer. That is more than one surface, so it does not qualify for the Ad-hoc backlog arm's single-surface mechanical fix (`agents/skills/maintenance/decisions.md`).

Origins: `docs/history/backlog/2026-11-30-maintenance-strand-live-label-capacity-confusion.md`

Roster and scope: one-origin group. Stage 0 found no matching open sibling, plan, or prompt entry. The earlier fleet-admission repair is closed by `docs/history/plans/completed/2026-11-29-maintenance-live-capacity-and-reservations.md`. Scope is `scripts/execute_plan_runtime.py`, `scripts/test_strand_liveness.py`, and `agents/skills/maintenance/survey-arms.md`.

Cause check: Seen 21 on `scripts/execute_plan_runtime.py`; Why chain: an unattributed claim row is labeled `live`, so a reader can mistake claim status for a runtime-bound fleet worker without checking session evidence; Level: cause; Self-made: yes, the repository's producer emits the overloaded label and its maintenance reader used it as capacity evidence; Delete option: removing claim-level candidates would hide untracked wall-stalled work that the strand detector is meant to surface. T1 yes, T2 no, T3 no, T4 no. Resolution: lean. Cause evidence: `fb78ffedd`, `4fd952bc1`, and the same-runtime capacity rule at `7884d7c`. Lean claim: rename one existing verdict token, update existing pins and consumer wording, add no machinery, and keep net added non-test harness lines at or below zero.

Cause pass: Expected: G1a counts only corroborated live workers of the deciding runtime; unattributed strand rows remain report-only. Observed: the prior maintenance decision treated five rows with `verdict=live` and `reason=claim-stall-unattributed` as evidence that the three-worker cap was full. The same-runtime rule and report-only fence already existed on the prior base. The producer emits `live` on the no-attribution branch, and those rows have no session id. Branch A, that the capacity rule was missing or stale, is disproved by G1a on the current and prior base. Branch B, that these rows identify active Codex workers, is disproved by the producer branch and null session ids; the operator clarified that the claims are retained/frozen or ZCode work. Root cause: one status label describes different evidence predicates, letting a claim-level summary stand in for runtime/session proof. Family H (verify the real thing, not the abstraction). A narrow label rename would have prevented this confusion; it does not replace the completed fleet-capacity repair, and it preserves the separate wall-attributed strand recovery.

Continuity disposition: preserve fleet capacity and claim protections; remove the false blocker by clarifying the producer's unattributed-claim verdict.

Prompt: Author a cause-level plan. Trace every consumer and test pin of the claim-level verdict. Rename only the `claim-stall-unattributed` row's `live` verdict to `unattributed` or another precise report-only value selected by the plan. Keep true fresh-activity and grace-window `live` statuses unchanged. Preserve the report-only fence, target protections, and stranded-work recovery. Keep G1a and current-runtime capacity logic unchanged. Add no field, validator, gate, ledger, or state-schema machinery. Verify output callers, retain the existing test contract, and keep net added non-test harness lines at or below zero. Cite this entry as design input, not as a plan's backlog origin.

Rejected alternatives:
- Remove claim-level candidate enumeration: rejected because it would hide the untracked strand recovery this consult was added to expose (`docs/history/plans/completed/2026-11-29-strand-detector-untracked-claim-strands.md`)
- Count every `live` verdict as a fleet worker: rejected because G1a requires corroboration from the deciding runtime (`agents/skills/maintenance/guards.md`)
- Add a capacity-membership field or validator: rejected because the existing guard owns the evidence rule and no cross-project witness supports new machinery (`agents/skills/maintenance/guards.md`)
- Add only a survey prose reminder while leaving the producer label ambiguous: rejected because the survey already says unattributed rows are report-only, while the producer still calls them `live` (`agents/skills/maintenance/survey-arms.md`)
