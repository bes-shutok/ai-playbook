# Plan: State the current origin-row contract in lesson #104

Backlog origin: docs/history/backlog/2026-12-05-skill-review-lesson-104-retired-served-dispositions.md
Driving force: correctness
Surface: docs/maintenance/lessons/family-unclassified.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-05-skill-review-lesson-104-retired-served-dispositions.md
Lean claim: no machinery added; one lessons-corpus entry rewrite; no skill, guideline, or gate text touched
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-skill-review-lesson-104-retired-served-dispositions-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (02794f1abd3978fcfd99a6a387c3fd27452beb1f)

## Terms

- Origins archive gate: the done-boundary check validating a landed change's backlog origin-row disposition, lesson #104's subject. Its current form is derived from disk in Task 1; the corpus witness predates later machinery retirements, so the witness's gate description is not authoritative.
- Fold-and-delete contract: the repository guidelines' backlog-item completion clause: delete the item file from `docs/history/backlog/` in the same change, no `Status:` flip, no move; a record citing the closed item cites the deleting commit or the covering plan under `docs/history/plans/completed/`.
- Posture flip (2026-11-09): the `completed/` archive restoration stopped being a served disposition; restoring a covered row under `docs/history/backlog/completed/` is a warning-only posture defect, never a served shape.

## Why

Lesson #104's Rule body still leads with the retired served dispositions: an authoring completion's covered flip plus the disposition fold onto the archived plan, and both Why witnesses demonstrate covered-row restorations under `docs/history/backlog/completed/`. The 2026-11-09 posture-flip note sits beside the old rule instead of replacing it, so one entry states two contracts with no precedence marker. A session reading #104 for a covered-origin disposition applies the retired restoration move and produces the false-completion shape the correction protocol (`agents/skills/maintenance/survey-arms.md`) exists to unwind, which is the origin row's witnessed cost.

## Gist & Examples

TLDR: lesson #104's Rule body states the guidelines' fold-and-delete contract as the served disposition, the origins gate's accepted set is re-derived from disk and stated beside it, and the `completed/` restoration witnesses are marked dated history of the retired shape (driving force: correctness).

Before: a session reads #104 for a covered-origin disposition, applies the retired restoration move (restore under `backlog/completed/` with a `Status: covered` marker), and lands a false-completion shape the correction protocol must unwind.

After: the same session reads the fold-and-delete contract first (delete in the same change, no flip, no move), applies it, and cites the deleting commit or the covering `plans/completed/` plan; the retired restoration witnesses stay as dated history marked retired.

Edge cases: an origins-gate mechanic whose current form differs from the 2026-10 witness is stated from the Task 1 disk derivation, never from the old witness text; the `rejected/` archive and closed-status alternates keep whatever served status the derivation confirms; if the derivation finds the gate retired or reshaped, the Rule says so in one clause and cites the retiring change; the entry keeps its number, its See also pointers, and the corpus's formatting gates (sentence length, no em dash).

## Outcome

A reader of lesson #104 applies the current contract and cannot reconstruct the retired move as served.

- The Rule body leads with the fold-and-delete contract as the served disposition for a landed plan's backlog origin row.
- The origins gate's current accepted set is stated beside the contract, derived from disk in Task 1, with the `completed/` restoration named as the warning-only posture defect.
- Both Why witnesses stay as dated history, explicitly marked demonstrations of the retired shape, and the standalone posture-flip parenthetical folds into the Rule.

Gate delta: none; a corpus entry rewrite, no gate, validator, refusal class, or skill text touched, so the admission witness bar is not approached.

Follow-up disposition rule: none; the change is self-contained.

## Assumptions

- The repository guidelines' backlog-item completion clause is the contract home for completed-item disposition (basis: the guidelines' Commit and Pull Request Guidelines section, read 2026-12-06).
- Lesson #104 sits in `docs/maintenance/lessons/family-unclassified.md` under the number heading `## 104.` (basis: read 2026-12-06; the origin row cites lines 391-399).
- The origins archive gate's current form is not pinned by authoring reads and is derived at execution (basis: searches over the done skill, scripts, and the landing helper found no origins-named check on 2026-12-06; the corpus witness dates to 2026-10 and machinery has retired since).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the rewritten Rule states the served disposition exactly as the guidelines clause and the Task 1 disk derivation support, and no sentence can be read as serving the `completed/` restoration.
- minimality: one entry rewritten; no other corpus entry, skill file, or guideline text changes.

**Done when:**
- Task 1 derives the origins gate's current served set from disk and records the derivation in the run notes before the rewrite lands. [class: IMPLEMENTATION_REQUIRED]
- The Rule body states the fold-and-delete contract as the served disposition: delete the item file in the same change, no `Status:` flip, no move, citing records name the deleting commit or the covering plan under `docs/history/plans/completed/`. [class: IMPLEMENTATION_REQUIRED]
- The Rule states the origins gate's current accepted set beside the contract and names the `completed/` restoration the warning-only posture defect, folding the standalone 2026-11-09 parenthetical into the Rule. [class: IMPLEMENTATION_REQUIRED]
- Both Why witnesses remain as dated history and are explicitly marked demonstrations of the retired shape. [class: IMPLEMENTATION_REQUIRED]
- Run → expect GREEN: the Validation Commands block exits 0 on the executed tree. [class: REPOSITORY_TEST]
- Commit: `lessons: state the fold-and-delete origin contract in lesson #104`

**Ship when:**
- none (repository-internal corpus repair).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `docs/maintenance/lessons/family-unclassified.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- Any other lesson entry in the corpus, including the sibling rows of the same skill-review run; each has its own row and lane.
- The repository guidelines' backlog-item completion clause; it is the contract home this plan cites, never edits.
- Any origins-gate code change; Task 1 derives and states, never modifies, the gate.

## Validation Commands

```bash
python3 scripts/check_sentence_length.py docs/maintenance/lessons/family-unclassified.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-06-skill-review-lesson-104-retired-served-dispositions.md
```

### Task 1: Rewrite lesson #104 to the current origin-row contract

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `docs/maintenance/lessons/family-unclassified.md`

Primary class anchors:
- The `## 104.` entry in `docs/maintenance/lessons/family-unclassified.md`

- [x] Derive the origins gate's current served set from disk (locate the done-boundary origins check; when no origins-named gate exists, record that finding and derive the accepted dispositions from the guideline clause and the gate's nearest surviving surface), recording the derivation in the run notes before rewriting. [class: IMPLEMENTATION_REQUIRED]
- [x] Rewrite the Rule body to lead with the fold-and-delete contract as the served disposition, per the Terms. [class: IMPLEMENTATION_REQUIRED]
- [x] State the origins gate's current accepted set beside the contract, name the `completed/` restoration the warning-only posture defect, and fold the standalone 2026-11-09 parenthetical into the Rule. [class: IMPLEMENTATION_REQUIRED]
- [x] Mark both Why witnesses as dated demonstrations of the retired shape, keeping their dates and facts. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree. [class: REPOSITORY_TEST]
- [x] Commit: `lessons: state the fold-and-delete origin contract in lesson #104`

## Disposition of question file

No question file under `docs/history/questions/` names this plan (grep verified 2026-12-06 at archive time); no `for:` list entry to remove and no entries with vanished targets. Resolution: lean. No operator answer was required (the resolution is not `Resolution: operator`). Deciding commit: the execution landing of branch `exec/skill-review-lesson-104-retired-served-dispositions-t1` (squash); recorded pre-squash tip `02794f1abd3978fcfd99a6a387c3fd27452beb1f`.
