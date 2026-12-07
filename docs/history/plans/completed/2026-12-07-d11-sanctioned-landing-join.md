# Plan: Join the unjoined directives landings into the sanctioned landing constants

Backlog origin: docs/history/backlog/2026-12-07-doctrine-suite-base-red-d11-constant-join.md
Driving force: automation
Surface: scripts/test_quota_wall_doctrine.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-07-doctrine-suite-base-red-d11-constant-join.md
Lean claim: no machinery added; the change extends an existing pinning constant per the existing lesson 473 join duty; no new gate, validator, or test
Plan review record: the review series .ai-playbook/reviews/2026-12-07-plan-review-d11-sanctioned-landing-join-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (6a37f4cf6)

## Terms

- Sanctioned landing constants: `SANCTIONED_LANDING_SHAS` and `SANCTIONED_PREAMBLE_LANDING_SHAS` in `scripts/test_quota_wall_doctrine.py`, the full-SHA allowlists the directives-history witness arms check committed rewrites against; the completeness arm walks only main-ancestry commits (`git rev-list HEAD -- docs/maintenance/operator-directives.md`) and compares commit ids against the constant (scripts/test_quota_wall_doctrine.py:1060-1122).
- Constant join: the lesson 473 duty that a landed directives rewrite extends the matching pinning constant; the suite's own failure report names the remedy ("constant join: extend SANCTIONED_LANDING_SHAS or revert").
- The unjoined landings (r1 live failure output, 2026-12-07): `c239b00a8d6fbe6f1c2fda6c71a18aa4c8f5dd23` (D-18 rewrite), `11bdff6f1695a5f36ea4dc2617471e48fa11b582` (D-18 rewrite), and `1a7a5bfad9b2ccb16c838bb1a3fc7ef7dfe5dc6a` (D-11 and D-18 rewrites; the lane-closing landing "maintenance: close the catalog re-sync, starved-carrier, and identity-restoration lane" that carries the D-11 suspension correction on main).
- The peer-branch twin: `8d6157eb4340c2e8cfc6383448807063ec637918` carries the same suspension correction but is reachable only from `exec/ceiling-walk-rebind-leg-t1`, never from main; the completeness arm cannot walk it, so it is never joined. The origin row and the authoring entry first pinned this commit as the unjoined landing; the r1 review disproved that identification (branch --contains and rev-list checks, 2026-12-07) and the corrected ids above replace it.
- Base-red: the suite failing on a clean main checkout before any new change of its own; witnessed 2 failed / 26 passed on 2026-12-07, both failures naming the three ids above (the completeness arm lists four findings over three distinct commits; D-11 is named once, in `1a7a5bfad`).

## Why

`scripts/test_quota_wall_doctrine.py` runs 2 failed / 26 passed on a clean main checkout: both directives-history witness arms fail because three main-ancestry directives rewrites are absent from `SANCTIONED_LANDING_SHAS` (live failure output read 2026-12-07: "record D-18 rewritten in c239b00a8... without a constant join", "record D-18 rewritten in 11bdff6f1...", "record D-11 rewritten in 1a7a5bfad...", "record D-18 rewritten in 1a7a5bfad..."). The landings skipped the lesson 473 join, and the red is the suite's designed signal for exactly that miss. The repair is the join the corpus already directs: the D-21 precedent (`docs/history/plans/completed/2026-12-05-quota-wall-doctrine-suite-red-sanctioned-shas-stale.md`, Executed yes) is the same repair class on the same constants. Reverting any rewrite wording stays the priced alternative and is out of scope: the D-11 suspension inside `1a7a5bfad` is a recorded operator decision, and the join repairs the mechanical miss, not the decision.

## Gist & Examples

TLDR: the three unjoined main-ancestry landings join `SANCTIONED_LANDING_SHAS` with row-naming comments and the doctrine suite runs green again, completing the lesson 473 join the landings missed (driving force: automation).

Before: a clean checkout runs the doctrine suite red (2 failed / 26 passed); every landing gate that consults the witness arms inherits the red and must re-adjudicate it.

After: the constant carries the three full SHAs with comments naming each landing's subject and this row's origin; the suite exits green (28 passed); any further rewrite the suite's report still names joins in the same commit.

Edge cases: a second-and-later directives rewrite the suite's report names after the three entries land joins in the same commit under the same duty; the constants' entry shape (full 40-character SHA plus a comment carrying the landing's subject) stays the existing one; `docs/maintenance/operator-directives.md` itself is never edited; the D-11 suspension wording inside `1a7a5bfad` stays byte-unchanged; the peer-branch twin `8d6157eb4` is never joined (not main-ancestry; the walk cannot reach it).

## Outcome

The doctrine suite is green on main and the sanctioned landing constants carry the three unjoined directives landings.

- `SANCTIONED_LANDING_SHAS` carries the three full SHAs, each entry commented with the landing's subject and this row's origin path; no other constant entry changes.
- The suite exits green (28 passed) under the validation command.
- Any residual rewrite the suite's report names after the entries land joins in the same commit.

Gate delta: none; the change extends an existing constant under the existing lesson 473 join duty; no gate, validator, or refusal class is added, and the suite's own witness arms stay the enforcement.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- Both witness arms fail exactly on the three missing constant joins, and no other test depends on the constant (basis: the live red run at the main tip, 2 failed / 26 passed, both failure blocks naming only the three ids and the constant-join remedy line, read 2026-12-07; re-derive from disk at execution).
- The three ids are the main-ancestry directives commits absent from `SANCTIONED_LANDING_SHAS` (basis: `git rev-list main -- docs/maintenance/operator-directives.md` names them newest-first with `335f9da0d` between `1a7a5bfad` and `11bdff6f1`; `335f9da0d` and every older walked id already sits in the constant or predates the witness baseline, so the suite's report names only the three; grep counts 0 entries for each of the three in the constant block, 2026-12-07).
- The D-11 suspension correction reached main through `1a7a5bfad`, not through the entry's pinned `8d6157eb4`, which is reachable only from `exec/ceiling-walk-rebind-leg-t1` (basis: `git branch --contains` and the rev-list walk, 2026-12-07).
- Lesson 473 (`docs/maintenance/development_lessons.md`) owns the join duty (basis: the row's citation, read 2026-12-07).

Decision points requiring a grill: none remain.

## Evaluation Criteria

- The join is the only operative change: entries added to `SANCTIONED_LANDING_SHAS` exactly for the ids the suite's report names (three as of the r1 live run), no entry removed or reordered, no other file's operative bytes changed.
- The suite's failure report after a re-run names nothing new (28 passed), and the executed run's log shows the before (2 failed / 26 passed) and after (28 passed) reads.

## Review Scope

- The plan file and the constant join it prescribes in `scripts/test_quota_wall_doctrine.py`.
- Out of scope: the directives record wording (the D-11 suspension and both D-18 rewrites stay byte-unchanged), `SANCTIONED_PREAMBLE_LANDING_SHAS`, every other suite arm, and any directives-history rewrite outside the suite's own failure report.

## Validation Commands

```bash
# Run from the repository root.
# Before (expected red, names the three ids):
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q
# After (expected green, 28 passed):
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q
# Absence/presence pins for the joined entries:
! git show HEAD:scripts/test_quota_wall_doctrine.py | grep -q 'c239b00a8d6fbe6f1c2fda6c71a18aa4c8f5dd23'
! git show HEAD:scripts/test_quota_wall_doctrine.py | grep -q '11bdff6f1695a5f36ea4dc2617471e48fa11b582'
! git show HEAD:scripts/test_quota_wall_doctrine.py | grep -q '1a7a5bfad9b2ccb16c838bb1a3fc7ef7dfe5dc6a'
```

### Task 1: join the three unjoined landings into SANCTIONED_LANDING_SHAS

- [x] Add three entries to the `SANCTIONED_LANDING_SHAS` tuple in `scripts/test_quota_wall_doctrine.py`, in the block's existing entry shape: the full SHAs `c239b00a8d6fbe6f1c2fda6c71a18aa4c8f5dd23`, `11bdff6f1695a5f36ea4dc2617471e48fa11b582`, and `1a7a5bfad9b2ccb16c838bb1a3fc7ef7dfe5dc6a`, each preceded by a comment naming that landing's subject and this row's origin path; keep every existing entry, including the two D-21 entries, byte-unchanged.
- [x] Run the doctrine suite; if its report names any further unjoined rewrite, join it in the same commit under the same duty (the sweep arm), re-running until the suite exits green (28 passed).
- [x] Land the change as a repair commit naming this row, per the D-21 precedent's landing shape.

## Disposition of question file

None; this plan needs no question file (Resolution: lean; the join duty is already recorded operator will via the answered D-11 suspension decision inside its landing).
