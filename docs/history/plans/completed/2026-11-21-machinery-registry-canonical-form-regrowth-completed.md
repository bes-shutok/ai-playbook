# Plan: Re-normalize the machinery registry and add the warning-only round-trip leg
Surface: scripts/machinery_registry.json
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40
Lean claim: no machinery; harness non-test lines <= 0

Backlog origins (scope of record):
- docs/history/backlog/2026-11-21-machinery-registry-canonical-form-regrowth.md
Driving force: reliability
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-machinery-registry-canonical-form-regrowth-r*.md
Execution budget: 1.5h total, largest task 1h
Executed: no
Authoring claim: 2026-11-21-machinery-registry-canonical-form-regrowth.md (session sess_04a9258f-1995-4ef9-96a9-c6106e94d2b5)

## Terms

- **Canonical form**: the exact byte shape `save_registry()` writes: `json.dumps(registry, indent=2, sort_keys=True)` plus a trailing newline.
- **Round-trip**: a canonical dump of the parsed file equals the file bytes byte-for-byte.
- **Drifted row**: a registry object whose keys sit in insertion order rather than sorted order, so canonicalizing the current bytes rewrites that row.
- **Byte-drifted row**: a registry object whose keys are sorted but whose bytes sit off the writer's nesting (the two dedented `duty:post-fire-verification-census` rows at HEAD), so canonicalizing rewrites its indentation without touching key order.
- **Normalize-only change**: a change whose diff reorders object keys and restores the writer's nesting on byte-drifted rows only; no row, field, value, or file outside the registry's byte shape is touched.
- **Warning-only leg**: a `--check` output arm that prints a warning when the registry bytes diverge from the canonical form and never changes `--check`'s exit status.
- **Writer**: `save_registry()` in `scripts/machinery_inventory.py`, the single serializer whose output defines the canonical form.

## Why

`scripts/machinery_registry.json` stopped round-tripping under its own writer for the second time: at HEAD (re-derived 2026-11-21, re-measured 2026-11-22) the file's 168616 bytes sit 56 bytes under both of the writer's own dumps, sorted-key and insertion-order, at 168672 bytes each, so the drift is mixed: the `duty:producer-exec-record-grammar-warning` entries row carries unsorted keys (the first divergence against the canonical dump sits inside it) and the two `duty:post-fire-verification-census` rows, the last entries row and the last removals row, sit dedented 4 spaces from the writer's nesting with their keys already sorted. The drift is invisible to `machinery_inventory.py --check`, which validates row shape, witnesses, and registered-script presence but never key order, so every registry session silently inherits the textual-insertion workaround with its schema-drift risk until a writer-mediated rewrite smears unrelated bytes into a semantic diff. The completed 2026-10-31 plan rejected a `--check` round-trip leg for "no second witnessed bite"; the 2026-11-20 regrowth (lesson #322's second witness) is that bite, so the rejection's own promotion criterion is now satisfied and the leg lands warning-only per the machinery admission protocol.

## Gist & Examples

TLDR: Re-normalize `scripts/machinery_registry.json` to its canonical serializer form and teach `--check` to warn when the registry bytes stop matching that form, restoring reliable round-trip detection, for reliability.

Before (today): a canonical dump of the file bytes differs from the file (first divergence inside the `duty:producer-exec-record-grammar-warning` row, whose keys are unsorted; the two `duty:post-fire-verification-census` rows are additionally dedented from the writer's nesting), and `--check` exits 0 over the drift because it never reads key order.

After (this plan): the file round-trips byte-identically; a registry edit that decays the bytes from the canonical form, in key order or in nesting, makes `--check` print a warning naming the first row at or after the byte divergence, or naming no row when the divergence sits after every row's span, while the exit status stays driven by content failures only.

Edge cases: a registry file absent from the tree keeps today's behavior (empty-registry default, no warning); a content failure and byte drift together print both the FAIL lines and the warning, with exit 1 from the failures only; a writer-mediated edit stays canonical and prints no warning.

## Outcome

The registry round-trips again, and the next decay from the canonical form, in key order or in nesting, is loud instead of silent.

- The normalize commit's diff contains only key reordering inside the `duty:producer-exec-record-grammar-warning` entries row plus the writer's canonical re-indentation of the two dedented `duty:post-fire-verification-census` rows: no row added or removed, no value changed, no other byte difference.
- `--check` prints a stderr warning naming the first row at or after the byte divergence, or naming no row when the divergence sits after every row's span, when the file bytes diverge from the canonical form, and stays silent when they match.
- `--check`'s exit status remains driven by content failures only; the warning never changes it.

Gate delta: adds no gate, refusal class, fence, protocol layer, or schema field; adds one warning-only checked-set growth to the existing `--check` arm (a stderr warning, exit status unchanged), priced by this plan's pre-registered machinery admission fields (incident: the second witnessed bite, recorded in the origin row's Witness section; expected catch: every non-writer-mediated registry edit; false-positive cost: none, a deterministic byte comparison of the writer's own dump; review 2027-05-21) and by the completed plan's rejection record whose second-bite criterion this row satisfies; no machinery removed.

Follow-up disposition: the warning leg's blocking promotion is a protocol-gated decision that rides the warning phase's first true catch with its own pre-registered removal row; it is out of scope here and needs no backlog row now; no other follow-ups are anticipated.

## Assumptions

- The normalize re-writes the file through the registry's own writer (`load_registry(repo)` then `save_registry(repo, registry)`) rather than an equivalent inline dump, because the single writer guarantees canonical-form fidelity by construction. Basis: `save_registry` at `scripts/machinery_inventory.py:169` defines the canonical form.
- The warning leg lives in the `--check` path reading the bytes of the registry it already loads, not a separate script or gate, because `--check` is the surface the admission prices and a second surface would duplicate it. Basis: the origin row's Direction (its shape-gate alternative) and this plan's Gate delta pricing.
- Warning output goes to stderr so `--check`'s stdout contract (FAIL/ok lines) stays parseable. Basis: the script's existing output discipline and the warning-not-failure semantics.
- The normalize and the warning leg land as two separate commits, per lesson #322 (never re-serialize inside a semantic edit) and the entry prompt. Basis: origin row Direction.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: after Task 1 the canonical dump equals the file bytes; after Task 2 the warning fires exactly when the bytes diverge from the canonical form.
- Diff hygiene: the normalize commit's diff shows only key reordering in the key-drifted row and canonical re-indentation of the byte-drifted rows; no semantic diff of any kind.
- Signal preservation: `--check`'s exit status is unchanged by the warning leg; content failures still exit 1, clean still exits 0.

**Done when:**
- The round-trip Validation Command passes at the normalize tip.
- The new tests pin: warning present and naming the first row at or after the divergence on key-order-drifted bytes; the same warning arm firing on bytes-only-drifted (sorted-key, wrong-indentation) bytes and on a divergence after every row's span (no row named); no warning on canonical bytes; exit status unaffected by the leg.
- The focused `scripts/test_machinery_inventory.py` suite passes; the pins suite and the byte-budget gate stay green.

**Ship when:**
- None; repository-maintenance correction with no external release dependency.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/machinery_registry.json` (Task 1)
- `scripts/machinery_inventory.py` (Task 2)

**Tests:**
- `scripts/test_machinery_inventory.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `check_failures()` row-shape validation in `scripts/machinery_inventory.py`; reason: the validator is correct; only the byte-shape warning is added.
- `docs/history/backlog/2026-10-31-machinery-check-removals-row-presence.md` removals-row-presence gate arm; reason: cluster-context sibling row with its own scope; this plan lands only its own row's arms.
- Blocking promotion of the round-trip leg; reason: the admission protocol lands it warning-only; the blocking decision rides the warning phase's first true catch with its own pre-registered removal row.

## Validation Commands

Validation preamble (rule 29 authoring record, 2026-11-21 over the plan bytes at authoring tip e4cfa4c35): round-trip one-liner fails today with `registry does not round-trip under the canonical serializer form` (the rule 19 RED-today evidence: the defect the plan targets is present at the authoring base); `--check` exits 1 with 4 content failures, all pre-existing unregistered-script/hook regrowth findings naming `agents/hooks/` directories and scripts, none naming key order (consistent with the origin row's two-command re-derivation; these are baseline-known reds, not plan-caused); the focused suite runs 1 failed, 50 passed, the one failure `RealTreeCheck::test_real_tree_checks_green` being the same pre-existing regrowth red consumed by the known-red baseline (pre-existing, not plan-caused); rule 22 authoring-time audit: `bash -n` over the Validation Commands block passes and the pinned spans (the round-trip one-liner, `--check`, the focused suite command) occur exactly once each; the pre-round structural gate passes (`OUTCOME: pass`, four advisory Files:-coverage warnings over command quotes and sibling-declared paths in the verification-only task, adjudicated acceptable). After Task 1 the round-trip one-liner must pass; after Task 2 the warning leg must leave the exit semantics unchanged.

Run from the repository root:

```bash
python3 -c "import json; raw=open('scripts/machinery_registry.json','rb').read(); canon=(json.dumps(json.loads(raw), indent=2, sort_keys=True)+chr(10)).encode(); assert raw==canon, 'registry does not round-trip under the canonical serializer form'; print('round-trip: ok')"
python3 scripts/machinery_inventory.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_machinery_inventory.py -q
```

### Task 1: Re-normalize the registry through its own writer

Context surface: the plan's Terms, Why, and the origin row's Problem and Direction sections.

Files:
- `scripts/machinery_registry.json`

Primary class anchors:
- `save_registry` in `scripts/machinery_inventory.py`
- `load_registry` in `scripts/machinery_inventory.py`

Evidence:
- Re-derived 2026-11-21 at HEAD, re-measured 2026-11-22: canonical dump 168672 bytes vs file 168616 bytes, a 56-byte gap that exists against the writer's insertion-order dump too, so the drift is mixed: one key-order-drifted row (`duty:producer-exec-record-grammar-warning`, first divergence inside it) and two sorted-key rows (`duty:post-fire-verification-census`, entries and removals) dedented 4 spaces from the writer's nesting.
- `save_registry()` writes `json.dumps(registry, indent=2, sort_keys=True)` plus a trailing newline (`scripts/machinery_inventory.py:169`).
- Lesson #322: land a normalize-only change first; never re-serialize inside a semantic edit.

- [ ] Re-write `scripts/machinery_registry.json` through the registry's own writer (`load_registry(repo)` then `save_registry(repo, registry)` via `python3 -c`), re-deriving from disk immediately before the write; confirm `git diff --stat` names only `scripts/machinery_registry.json`. [class: IMPLEMENTATION_REQUIRED]
- [ ] Inspect `git diff scripts/machinery_registry.json` and confirm every hunk is either key reordering inside the `duty:producer-exec-record-grammar-warning` entries row or the writer's canonical re-indentation of the two dedented `duty:post-fire-verification-census` rows (entries and removals): no row added or removed, no value changed, no other byte difference. [class: REPOSITORY_TEST]
- [ ] Run the round-trip Validation Command and confirm it prints `round-trip: ok`. [class: REPOSITORY_TEST]
- [ ] Commit in its own commit, isolated from Task 2's: `fix: normalize machinery registry key order to canonical form` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Add the warning-only round-trip leg to --check

Context surface: the plan's Terms, Outcome, and Gate delta (the Gate delta is the admission fields' pricing home).

Files:
- `scripts/machinery_inventory.py`
- `scripts/test_machinery_inventory.py`

Primary class anchors:
- `cmd_check` in `scripts/machinery_inventory.py`
- `save_registry` in `scripts/machinery_inventory.py`

Evidence:
- `cmd_check` (`scripts/machinery_inventory.py:344`) loads the registry and prints FAIL lines for content failures; it never compares bytes against the canonical dump.
- The admission fields are pre-registered in this plan's Gate delta: incident (the second witnessed bite, recorded in the origin row's Witness section), catch frequency (every non-writer-mediated registry edit), false-positive cost (none, a deterministic byte comparison), review 2027-05-21; the leg lands warning-only and a blocking promotion rides the warning phase's first true catch with its own pre-registered removal row.

- [ ] Run → expect RED: with the leg absent, a drifted-bytes fixture registry produces no warning from `--check`; the warning-present and row-naming tests fail, while the no-warning-on-canonical-bytes and exit-status-unaffected tests pass before and after the leg and pin the regression side. [class: REPOSITORY_TEST]
- [ ] Write minimal implementation: factor the canonical form into one shared helper (for example `canonical_bytes(registry)`) consumed by both `save_registry` and the new leg, so the serializer expression keeps a single code owner. [class: IMPLEMENTATION_REQUIRED]
- [ ] In the `--check` path compare the file bytes against that helper's output and, on divergence, print one stderr warning naming the first row at or after the byte divergence, or naming no row when the divergence sits after every row's span (a stripped trailing newline, for example). [class: IMPLEMENTATION_REQUIRED]
- [ ] The warning states the registry bytes diverge from the canonical serializer form and makes no unsorted-keys claim, so it stays true for indentation-only drift; never touch the exit status; an absent registry file keeps today's empty-registry default with no warning. [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the new tests pass and the existing `scripts/test_machinery_inventory.py` suite passes unchanged. [class: REPOSITORY_TEST]
- [ ] Commit in a separate commit from Task 1's normalize: `feat: warn on machinery registry canonical-form drift in --check` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Acceptance battery at the change tip

Context surface: the plan's Outcome, Evaluation Criteria Done-when, and Validation Commands.

Files:
- none (verification-only task)

Primary class anchors:
- `cmd_check` in `scripts/machinery_inventory.py`

Evidence:
- The plan's Outcome bullets and the two tasks' separate-commit requirements are the acceptance surface.

- [ ] Run the round-trip Validation Command: prints `round-trip: ok` at the change tip. [class: REPOSITORY_TEST]
- [ ] Run `python3 scripts/machinery_inventory.py --check`: exit status reflects content failures only and no canonical-form warning prints (the bytes are canonical after Task 1). [class: REPOSITORY_TEST]
- [ ] Run the focused suite command for `scripts/test_machinery_inventory.py` under the test venv and confirm it passes. [class: REPOSITORY_TEST]
- [ ] Verify the two commits are separate: `git log --oneline -3` shows the normalize commit and the warning-leg commit as distinct commits. [class: REPOSITORY_TEST]

## Documentation Impact Assessment

No doc update needed: the canonical form is defined in code (`save_registry`), the warning leg's contract is the `--check` output itself, lesson #322 already records the round-trip rule and its second witness, and the machinery admission record lives in the origin row. No README or guideline text changes.

## Disposition of migrated backlog items

- Former backlog item: docs/history/backlog/2026-11-21-machinery-registry-canonical-form-regrowth.md (deleted in this disposition commit; per-item files close by deletion)
- Resolution: superseded in substance by the landed lean cause fix under plan docs/history/plans/completed/2026-11-22-simple-concurrency-model-completed.md (landed 2026-11-22, archived 2026-11-23 with `Executed: yes`). That landing deleted `scripts/machinery_inventory.py` and `scripts/machinery_registry.json`, this plan's Writer (Task 2's primary class anchor) and Surface (Task 1's only file), so no task is executable: Task 1's normalize has no registry to re-write through a writer that no longer exists, and Task 2's warning leg has no `--check` path to extend. Executing the tasks would resurrect deleted machinery, which the meta freeze forbids. The plan is archived as resolved-by-superseding-landing under that superseding plan; no tasks were executed and the checkboxes stay unticked. (Noted 2026-11-23.)
