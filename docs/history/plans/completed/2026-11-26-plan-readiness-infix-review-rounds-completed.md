# Plan: Restore plan review round discovery for run-id-infix records

Backlog origin: docs/history/backlog/2026-11-23-plan-readiness-gate-infix-record-blind.md
Driving force: reliability
Surface: scripts/plan_readiness.py, scripts/test_plan_readiness.py, agents/hooks/plan-readiness/README.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/YYYY-MM-DD-plan-review-plan-readiness-infix-review-rounds-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (1c20a141bf40f26793ce1ca2ffefc1bf93fb57c9 branch tip at flip; the riders commit carrying this flip is the pre-squash tip; verify: git rev-parse --verify 1c20a141b)

## Terms

- **Canonical review name:** A plan review artifact whose filename contains `-plan-review-<slug>-r<N>.md`.
- **Run-id-infix review name:** A legacy plan review artifact whose filename contains `-plan-review-<slug>-p<8 lowercase hexadecimal characters>-r<N>.md`.
- **Review round:** The numeric `N` suffix that determines which review record is authoritative for a plan.

## Why

The readiness gate must select the highest numbered review round for the plan. It currently discovers only canonical names, although retained historical rounds also use the run-id-infix form. For the backlog witness, the gate selected r1 and ignored the authoritative r3; the real r2/r3 files and the later canonical r4 are present in `.ai-playbook/reviews/`.

Root-cause family: Family G (Data-loss observability): an unmatched review record disappears from selection without surfacing, allowing stale authority to survive. The existing `Why` section owns this cause pass because it explains why the failure recurs.

| Link | Evidence and status |
|---|---|
| Expected behavior | The backlog records the authority rule: highest `rN` for the source plan is authoritative. Observed in `docs/history/backlog/2026-11-23-plan-readiness-gate-infix-record-blind.md`. |
| Earliest divergence | `latest_review_round` searches `*-plan-review-<slug>-r*.md`, so it never considers the legacy `-p<8-hex>-rN` names; `ROUND_RE` only sees suffixes after discovery. Observed in `scripts/plan_readiness.py:44,63-71`. |
| Why the class was lost | Commit `e7abdec40` replaced the prior bounded optional-token selector with the canonical-only glob while retained review artifacts and the highest-round rule remained. The preceding selector encoded the optional `-p<8-hex>` form. Observed in `e7abdec40` and its parent. |
| Discard behavior | The witnessed r2/r3 records remain on disk, while the gate fell back to r1 and required a new r4. Observed in the origin row and `.ai-playbook/reviews/2026-11-21-plan-review-guard-header-int-claim-overbroad-pab355b0f-r3.md`; matching live r2/r3 files are present. |

Competing branch: canonical-only discovery is now intentional and old run-id-infix records are non-authoritative. Disproof would be a changed authority rule or explicit retirement of those records; checked against the origin row and live review series, both retain the highest-round authority and r2/r3 records, so drop this branch.

Competing branch: a broad wildcard is required because the legacy form is unconstrained and may capture a foreign plan. Disproof would be an exact bounded legacy form in the prior selector; the parent of `e7abdec40` used the optional `-p` plus eight lowercase hexadecimal characters and a round-number full match, so restore that bounded form rather than arbitrary infix matching.

Self-made: yes, the harness narrowed its selector in `e7abdec40`; the fix restores a bounded accepted filename form and adds no machinery.

Options:

- Restore exact discovery for canonical and `-p<8-hex>` names, preserving numeric round ordering and tie behavior. Level: cause; no new machinery; replace existing selector logic and keep the net non-test line count on harness surfaces at zero or below. This is the lean option.
- Remove review-round discovery. Level: symptom; it would let plans pass without a review record, breaking the readiness gate, so reject.
- Rename retained historical records. Level: mechanism; it alters review artifacts outside the source selector and leaves future readers exposed to the same loss if records recur, so reject.

Backward check: the selected fix would have made the witnessed r3 visible over r1 and prevented the forced r4 recertification. It preserves the canonical form and rejects arbitrary infixes, backups, and slug-prefix collisions.

## Gist & Examples

TLDR: include the bounded legacy run-id token when selecting a plan's highest review round.

Before: a live r3 named `...-<slug>-pab355b0f-r3.md` is skipped and the gate selects an older canonical r1.

After: canonical and exact run-id-infix names participate in the same numeric round selection; the highest valid round remains authoritative.

## Outcome

`latest_review_round` recognizes both supported name forms, with the exact slug and round suffix, and preserves existing numeric ordering and tie-breaking.

- A later run-id-infix record outranks an earlier canonical record.
- Canonical-only series keep their current result.
- Arbitrary infixes, malformed tokens, backups, and neighboring slug prefixes do not become candidates.

Gate delta: no gates, checks, fences, protocol layers, schema fields, or dispatch conditions are added or removed; no blocking review duties are added.

## Assumptions

- The historical `-p<8-hex>` token is the only supported infix form; basis: the prior bounded selector and the live artifact names.
- Retained review records continue to participate in the existing highest-round rule; basis: the backlog witness and current review authority convention.
- `scripts/test_plan_readiness.py` remains the regression home for round selection; basis: it is the existing readiness suite.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: both accepted filename forms are ranked by numeric round, with the exact slug and terminal round suffix.
- Regression coverage: fixtures distinguish accepted run-id tokens from arbitrary infixes, malformed tokens, backups, and slug-prefix collisions, and pin the same-round filename tie-break.
- Minimality: no new selector machinery and no increase in harness non-test lines.

**Done when:**

- The readiness suite covers the accepted and rejected filename variants and passes.
- `scripts/plan_readiness.py` selects the highest valid round across canonical and run-id-infix records.
- The implementation has no net increase in non-test lines on harness surfaces.

**Ship when:** none; this plan changes only repository files.

## Review Scope

**Explicit must-fix:**

**Production code:**
- `scripts/plan_readiness.py` (`latest_review_round`)

**Tests:**
- `scripts/test_plan_readiness.py`

**Out of scope; reject unless plan-related:**
- Review record contents and the historical review corpus; selection changes in the readiness consumer only.
- Plan citation prose; no cited plan is being rewritten.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m unittest discover -s scripts -p test_plan_readiness.py -q
```

### Task 1: Restore bounded legacy round selection

Context surface: the plan's Terms and this task.

Files:
- `scripts/plan_readiness.py`
- `scripts/test_plan_readiness.py`

Primary class anchors:
- `latest_review_round` in `scripts/plan_readiness.py`

- [x] Directly exercise `latest_review_round`: a canonical r1 and run-id-infix r3 for the exact slug select r3. [class: REPOSITORY_TEST]
- [x] Directly exercise `latest_review_round`: a canonical-only series retains its current selection; malformed tokens, arbitrary infixes, backups, and neighboring slug prefixes are excluded. Keep these selector fixtures at the function boundary; do not drive the CLI. [class: REPOSITORY_TEST]
- [x] For a same-date canonical and run-id-infix filename at the same round, assert the existing lexicographically greatest filename tie-break. [class: REPOSITORY_TEST]
- [x] Update the existing selector to accept only canonical names and the bounded `-p<8-hex>` legacy form, preserving numeric round ordering and filename tie-breaking. [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the net non-test line count on harness surfaces at zero or below; add no machinery. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the focused readiness suite. [class: REPOSITORY_TEST]
- [x] Commit: `fix: include run-id-infix plan review rounds`
