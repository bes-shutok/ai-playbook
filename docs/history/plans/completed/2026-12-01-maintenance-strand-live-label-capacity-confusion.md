# Plan: Rename the unattributed claim-row verdict to unattributed

Design input: docs/history/prompts/plan/2026-11-30-maintenance-strand-live-label-capacity-confusion.md (the dispatch entry this plan authors; cited as design input per its prompt, not as a backlog origin)
Backlog origin: docs/history/backlog/2026-11-30-maintenance-strand-live-label-capacity-confusion.md
Driving force: code-quality + maintainability
Surface: scripts/execute_plan_runtime.py, scripts/test_strand_liveness.py, agents/skills/maintenance/survey-arms.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-11-30-maintenance-strand-live-label-capacity-confusion.md
Lean claim: no machinery; one verdict-token rename at the claim-stall-unattributed row plus its pins and one consumer-clause clarification; net added non-test harness lines at or below zero
Plan review record: the review series .ai-playbook/reviews/2026-12-01-plan-review-maintenance-strand-live-label-capacity-confusion-r*.md (the highest rN is authoritative)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (f04e4abf0 pre-squash branch tip)

## Terms

- Claim-level row: a `_strand_claim_row(...)` record the strand-liveness consult emits for a claim-level candidate (a claim branch or worktree standing without a tracked children[] entry).
- Unattributed stall: a claim-level stall the wall-or-pause attribution predicate could not attribute to a wall or a pause (`claim-stall-unattributed`).

## Why

The consult's claim-level rows carry a status token, and the unattributed stall's token reads `live` (scripts/execute_plan_runtime.py:1405). A survey reader or capacity auditor reading the token mistakes a claim-status row for a runtime-bound fleet worker; the G1a capacity rule requires corroboration from the deciding runtime, so the mislabel creates a false blocker candidate in fleet-capacity reasoning (the origin row's witnessed confusion).

## Gist & Examples

TLDR: the unattributed claim-stall row's status token reads `unattributed` instead of `live`, so claim status can no longer be mistaken for a live fleet worker.

**Before:** the consult's report shows `status: live` on a row the same report marks unattributed and report-only; a capacity reader counts it as a live worker.

**After:** the same row reads `status: unattributed`, report-only as before; the fresh-activity and grace-window rows keep their true `live` status; the recovery and protections are unchanged.

**Edge cases:** the fresh-activity row (claim-activity-after-stall) and the grace-window row (claim-stall-inside-grace-window) keep `live` verbatim; the tracked-entry verdicts (`live`, `stranded`, `unknown`) keep their tokens; a `stranded` claim row still dispatches the landed recovery unchanged.

## Outcome

The strand-liveness report distinguishes claim-level status from runtime-bound worker status by the token itself.

- The `claim-stall-unattributed` row's status reads `unattributed`; the producer emits no `live` token on unattributed claim rows.
- The true `live` rows keep their status; the report-only fence, target protections, the stranded-work recovery, G1a, and current-runtime capacity logic are unchanged.
- No field, validator, gate, ledger, or state-schema machinery is added.

Gate delta: no gate, validator, fence, protocol layer, schema field, or pause condition is added or removed; one existing report token is renamed at its only ambiguous site. Witness for the change posture: the origin row's witnessed capacity confusion plus the entry's Seen 21 count on the surface; expected catch frequency: every unattributed claim row in a consult report (recurring whenever the consult enumerates claim-level candidates); false-positive cost: none (the token is report-only); sunset and review: 2027-02-28.

## Assumptions

- assume the only consumers of the claim-level status token are the consult's own report readers (the survey's consultative rows) and the test pins; basis: the entry's consumer trace (Seen 21 with the survey consumer named), this plan's own grep of scripts/ and agents/skills/ at authoring time finding no other consumer, and the d17 prose-pin suite (scripts/test_maintenance_d17_continuation_scenarios.py) consuming the consult paragraph's wording without asserting the claim-level token
- assume `unattributed` is a precise report-only value matching the row's reason (`claim-stall-unattributed`); basis: the dispatch prompt names `unattributed` as the preferred value and the row's own reason token carries the same word.

Decision points requiring a grill: none remain; the value choice was the dispatch prompt's named preference and the scope was its one-token bound.

## Standing constraints

- Keep the report-only fence, target protections, the stranded-work recovery, G1a, and current-runtime capacity logic byte-unchanged.
- Keep the fresh-activity and grace-window `live` statuses verbatim.
- No em dash in any added line; net added non-test harness lines at or below zero.

## Evaluation Criteria

**Quality dimensions:**
- Accuracy: no unattributed claim row reads `live`; the true live rows still read `live`.
- Compatibility: the report shape (keys besides status) is unchanged; the recovery and protections behave identically.

**Done when:**
- The renamed token appears at the claim-stall-unattributed site, the true-live sites are unchanged, the migrated pins pass, and the suite is green.

**Ship when:**
- None beyond the landing.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/execute_plan_runtime.py` (Task 1)

**Tests:**
- `scripts/test_strand_liveness.py` (Task 1)

**Plan-related extension:** the survey consumer clause in `agents/skills/maintenance/survey-arms.md` may gain a one-line status-token clarification when the review shows a reader could still mistake the renamed row; otherwise the consult paragraph is frozen.

**Out of scope; reject unless plan-related:**
- The tracked-entry verdict tokens (`live`, `stranded`, `unknown` on children[]-entry verdicts); reason: those ARE runtime-bound reads and their tokens are accurate.
- Any capacity-membership field, validator, or claim-counting guard; reason: the dispatch entry's rejected alternatives price them.

## Validation Commands

```bash
REPO="$(git rev-parse --show-toplevel)"
( cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_strand_liveness.py -q )
( cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_maintenance_d17_continuation_scenarios.py -q )
( cd "$REPO" && grep -n 'claim-stall-unattributed' scripts/execute_plan_runtime.py )
( cd "$REPO" && CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file scripts/execute_plan_runtime.py )
```

### Task 1: Rename the unattributed claim-row verdict

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/execute_plan_runtime.py`
- `scripts/test_strand_liveness.py`
- `agents/skills/maintenance/survey-arms.md`

- [x] RED: trace every consumer and test pin of the claim-level verdict tokens and confirm the `claim-stall-unattributed` row's status reads `live` today while its true-live siblings (claim-activity-after-stall, claim-stall-inside-grace-window) also read `live`; the pins distinguishing them are the migrated set. [class: REPOSITORY_TEST]
- [x] Rename the `claim-stall-unattributed` row's status token from `live` to `unattributed` at its single emission site; keep the fresh-activity and grace-window rows' `live` status and the tracked-entry verdicts unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Migrate the test pins that assert the unattributed row's status to `unattributed` and keep the true-live pins verbatim; the suite passes. [class: IMPLEMENTATION_REQUIRED]
- [x] Add the one-line status-token clarification to the survey consumer clause (the consult paragraph's unattributed-stall sentence names the `unattributed` status beside its report-only fence) only if the current wording can still be misread after the rename (the paragraph names the unattributed stall but not the claim-level verdict token, and the post-rename `live`/`unknown` enumeration will not cover `unattributed`, so the clarification arm is the expected branch); the no-edit-owed arm records that reading instead. [class: IMPLEMENTATION_REQUIRED]
- [x] GREEN: run the Validation Commands and the strand-liveness suite; expect the pins green, the renamed token present, the true-live sites unchanged, and net added non-test harness lines at or below zero. [class: REPOSITORY_TEST]
- [x] Commit: `fix: rename the unattributed claim-row verdict` [class: IMPLEMENTATION_REQUIRED]
