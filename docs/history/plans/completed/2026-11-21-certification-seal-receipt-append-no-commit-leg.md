# Plan: certification-seal receipt same-turn commit leg

Backlog origin: docs/history/backlog/2026-11-21-certification-seal-receipt-append-no-commit-leg.md
Driving force: code-quality
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-certification-seal-receipt-append-no-commit-leg-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (pre-squash branch tip f64163fc2, landed afc36da091, Phase 3 focused review 0 blocking)
Authoring claim: 2026-11-21-certification-seal-receipt-append-no-commit-leg.md (session sess_3f9889b1-2e35-4143-9bfb-1aa1369af70e)

## Terms

- the diagnostic paragraph: the `Post-squash certification diagnostic (warning-only)` span inside the `Landing closeout - origin coverage and duplicate-origin refusal (hard gate)` bullet of `agents/skills/plans/plan-lifecycle.md`; the single source of the receipt append duty.
- the ledger: `docs/history/certification-seal-landing-diagnostics.md`, the append-only primary receipt ledger; one diagnostic run appends exactly one serialized receipt; receipts are never rewritten, reordered, or deleted.
- the commit leg: the same-turn duty the paragraph gains: after the verified append, commit the single ledger file in the primary checkout before walking on.
- the pending-record arm: the stop-boundary duty: a carrier that cannot run the commit leg before its stop boundary records the pending commit in its run record so the next carrier drains it by receipt.
- the primary done lock: the repository done lock (`scripts/done-lock.sh`) keyed to the primary checkout.

## Why

The diagnostic duty appends the receipt to the primary ledger and states no commit leg, so the appended row strands uncommitted on the shared checkout. The origin row records four strands in three days, each charging every later session in the shared checkout a fresh ownership pass, and a strand's staged-state descendants can wall peer carriers; the 2026-11-21 00:47Z instance is the witnessed attribution (incident dossier: the origin row's Problem section).

## Gist & Examples

TLDR: the appending carrier commits the single ledger row it just appended before walking on, so receipt strands stop; code-quality.

Before (today): the 2026-11-21 00:47Z authoring carrier appended its receipt row and walked on to freeze the walk's next item; the row's blob exists in no commit anywhere and stranded until a later turn landed it verbatim (b6e34ecb8). The two 2026-11-20 precedents (8292159b0, 24849620b) show the correct same-turn standalone single-file commit exists in practice but is unpinned duty text, so each new carrier re-derives whether to commit at all.

After (this plan): the same append is followed in the same turn by one pathspec commit of `docs/history/certification-seal-landing-diagnostics.md` in the primary checkout under the primary done lock, and a carrier that hits its stop boundary before the commit records the pending commit in its run record instead of stranding silently. The ledger's append-only contract is untouched: no rewrite, reorder, or deletion of appended rows.

Edge cases: a commit that cannot complete before the carrier's stop boundary (quota wall, stand-down) records the pending receipt commit in the run record naming the ledger path, and the next carrier drains it by receipt rather than re-deriving ownership; a commit attempt that failed is recorded the same way; the append itself keeps its existing failure routing (the ledger's escalation chain owns append-write failures; this plan adds no second failure surface); no gate refuses completion on an uncommitted row (that machinery was rejected at admission: the witnessed failure is the commit never attempted, not attempted and refused).

## Outcome

Receipt appends commit in the same turn they append, so the primary ledger stops accumulating uncommitted strands.

- the appending carrier's commit leg runs immediately after the verified append, under the primary done lock.
- a carrier stopping before the commit leaves a machine-readable pending record, not a silent strand.
- the ledger's append-only contract and the existing append failure routing stay byte-identical.

Gate delta: none (no gate, validator, fence, protocol layer, or schema field is added or removed; the commit leg is duty wording on an existing record-commit class that reuses the existing primary done lock discipline; the pending-record arm is a run-record note, not a new ledger; no blocking review-layer duty is added; the origin row's machinery admission section records the rejected closeout gate with its missing-incident absence).

## Assumptions

- assume the commit vehicle is a standalone pathspec commit of the single ledger file, not a rider on another closeout commit; basis: both 2026-11-20 precedents (8292159b0, 24849620b) are standalone single-file commits made minutes after their appends, and an authoring landing has no later commit vehicle (its closeout ends at the diagnostic append; the archive move is exec-lane) (decision receipt, maintenance-selected arm 2026-11-21).
- assume the primary done lock is the commit leg's lock; basis: the origin row's suggested direction names it, and its staged-set preflight is the existing shared-checkout protection the plan reuses rather than duplicates (decision receipt, maintenance-selected arm 2026-11-21).
- assume no pin in `scripts/check_maintenance_pins.sh` pins the diagnostic paragraph's own strings; basis: grep over the pins suite 2026-11-21 found the paragraph untouched (four pins match earlier spans of the landing-closeout family: three on the Landing closeout bullet and one, `never a landing digest`, on the archive bullet; two prune_range_pin regions match the prune clauses; none match diagnostic text), so reconciliation is a post-edit suite run, not a pin edit.
- assume the plan adds no test file; basis: the change is duty wording in skill text with no executable behavior, so validation runs the existing gates over the edited file.
- assume the reviewed digest binding starts at certification, so the pending-record arm's home stays the run's existing runtime state surface (the `deviations` entry of `docs/tmp/execute-plan/<plan-slug>/runtime_state.json`), no new record class and no manifest schema field; basis: the witnessed strand's runtime state (`docs/tmp/execute-plan/authoring-freeze-sweep-refusal-decay-arm/runtime_state.json`) already carries `deviations` as a free-text list the drain-by-receipt consumer reads, and the run manifest dataclass (`scripts/done_sweep_gates_lib.py`) carries no notes field.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the commit leg names the ledger path, the single-file pathspec shape, the primary done lock, and the walk-on ordering; the pending-record arm names the run-record home and the drain-by-receipt consumer.
- byte-budget: `agents/skills/plans/plan-lifecycle.md` stays under its 25491-byte ratchet cap per `scripts/skill_text_budget.py --check`.
- no-machinery: no new gate, validator, lock, or ledger appears in the change.

**Done when:**
- the paragraph carries the commit leg and the pending-record arm; the append duty, mask cycle, matrix routing, and escalation-chain routing sentences are byte-identical; `bash scripts/check_maintenance_pins.sh` exits 0 or its only failing pin is the pre-existing `Step 1.2 pre-prompt task-scope digest record (region-scoped)` named in Validation Commands; the byte-budget check exits 0; the public hygiene scan exits 0.

**Ship when:**
- none (no external release condition; the duty is live at the next landing closeout that appends a receipt).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/plan-lifecycle.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/history/certification-seal-landing-diagnostics.md`; the append-only ledger's bytes stay untouched (no receipt is appended or rewritten by this plan).
- `scripts/check_maintenance_pins.sh`; no pin edit is in scope (reconciliation is a run, not an edit; an unrelated failing pin is pre-existing and out of this plan's authority).
- `scripts/done-lock.sh`, `scripts/done_run.sh`; the lock and commit machinery is reused, never modified.

## Validation Commands

Authoring-time evidence (rule 29 pre-round): the plan bytes passed the pre-round gate with exit 0 and `OUTCOME: pass` in the authoring worktree (one 512-byte item-cap split applied before the pass; the advisory Files:-coverage warning naming the byte-budget script stands, warning-only by the gate's own class); the pinned commands ran once over the plan bytes: the public hygiene scan exited 0 (`OUTCOME: pass`), the byte-budget gate exited 0 (`OUTCOME: pass`, plan-lifecycle.md under its 25491-byte cap at 19981 bytes), and `bash scripts/check_maintenance_pins.sh` exited 1 with the single failing pin `Step 1.2 pre-prompt task-scope digest record (region-scoped)` - recorded as pre-existing: the identical failure reproduces on the primary checkout at the main tip with this plan's bytes absent, and this run touches no pinned file (rule 22 audit: the plan declares no pinned literal spans against task text; `bash -n` accepted the Validation Commands block); the em-dash touched scan exited 0 and the fixer reported 0 substitutions. RED-today evidence: not applicable (no test tasks; the plan's target span carries the new duty and no executable behavior). Round-start state for r1: authoring worktree authoring/2026-11-21-certification-seal-receipt-append-no-commit-leg, branch authoring/2026-11-21-certification-seal-receipt-append-no-commit-leg, plan bytes at the wip checkpoint.

```bash
bash scripts/check_maintenance_pins.sh
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: pin the same-turn commit leg and the pending-record arm

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/plans/plan-lifecycle.md`

- [ ] The `Post-squash certification diagnostic (warning-only)` span gains the same-turn commit leg directly after its mask-and-re-probe sentence: after the verified append, the appending carrier commits the single ledger file (`docs/history/certification-seal-landing-diagnostics.md`) in the primary checkout as one pathspec commit under the primary done lock (acquire or reuse; no merge lock), then walks on [class: IMPLEMENTATION_REQUIRED]
- [ ] The witnessed strand is cited in at most one line naming the origin row, per the skill-text anti-growth rules; the sentence order keeps append, commit, walk-on [class: IMPLEMENTATION_REQUIRED]
- [ ] The same span gains the pending-record arm: a carrier that reaches its stop boundary (quota wall, stand-down) before the commit records the pending receipt commit in its run record (the run's runtime state `deviations` entry in `docs/tmp/execute-plan/<plan-slug>/runtime_state.json`) naming the ledger path, so the next carrier drains it by receipt instead of re-deriving ownership; a commit attempt that failed is recorded the same way [class: IMPLEMENTATION_REQUIRED]
- [ ] The paragraph's existing sentences stay byte-identical: the append duty, the mask-before-append cycle, the matrix routing, and the escalation-chain routing for append-write failures are unchanged; the four existing grep pins and the two prune_range_pin regions still match [class: IMPLEMENTATION_REQUIRED]
- [ ] The ledger's append-only contract (the ledger header's append contract paragraph) is byte-identical; the commit leg never rewrites, reorders, or deletes appended rows [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `docs: pin the certification-seal receipt same-turn commit leg` [class: IMPLEMENTATION_REQUIRED]

### Task 2: run the reconciliation gates

Context surface: the plan's Terms and this task; referenced, never restated.

Files:
- `agents/skills/plans/plan-lifecycle.md` (review-only)

- [ ] `bash scripts/check_maintenance_pins.sh` exits 0, or its only failing pin is the pre-existing `Step 1.2 pre-prompt task-scope digest record (region-scoped)` named in Validation Commands (its region-scoped target file is untouched by this plan's edit) [class: REPOSITORY_TEST]
- [ ] `scripts/skill_text_budget.py --check` exits 0 and `agents/skills/plans/plan-lifecycle.md` stays under its 25491-byte ratchet cap [class: REPOSITORY_TEST]
- [ ] the public hygiene scan exits 0 over the change [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- docs/history/backlog/2026-11-21-certification-seal-receipt-append-no-commit-leg.md (receipt-append duty-gap arm): covered by this plan's Task 1; the same-turn commit leg and the pending-record arm are pinned in `agents/skills/plans/plan-lifecycle.md` (landing afc36da091). Origin row deleted in this closeout per the completion pass.
