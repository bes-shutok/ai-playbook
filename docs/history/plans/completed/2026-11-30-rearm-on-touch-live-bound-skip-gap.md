# Plan: Retain Live-Bound Notes on Armed-Again Listings

Backlog origin: docs/history/backlog/2026-11-22-rearm-on-touch-live-bound-skip-gap.md
Driving force: efficiency + simplicity
Surface: scripts/rearm_on_touch.py, scripts/test_rearm_on_touch.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/rearm_on_touch.py:530
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-11-30-plan-review-rearm-on-touch-live-bound-skip-gap-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (1fe31d05c)

## Terms

- **Seen:** The root-cause count of recent backlog rows and plans naming a work surface, excluding the plan under review.
- **T1:** The recurrence trigger that fires when Seen reaches 3.

- **Rearm-on-touch script:** `scripts/rearm_on_touch.py`, the helper that reads scheduler state and an optional automation listing, performs bookkeeping, and emits an advisory verdict.
- **Live-bound note:** A structured `rearm_note` whose defect token and parent automation id match the repair attempt and whose timestamp is within the last cadence period, including the witnessed `reactivation-patch-unverified` token.
- **Armed-again listing:** An automation listing that contains an enabled parent recognized for this repository.
- **Cadence period:** The existing two-hour interval used by the maintenance loop.
- **Runtime sync:** The existing operator-owned process that copies a listed repository script into the user-level runtime directory.
- **Outcome vocabulary:** The script's existing `pass`, `fail`, `indeterminate`, and `tool_error` exit labels.
- **Family D:** The single-source-of-truth pattern in which consumers follow one canonical rule instead of keeping independent copies of its behavior.

## Why

Seen is 3 for the planned surfaces. The state-file rule requires every listing-derived armed-observation clear to preserve a live-bound note until it ages out (`agents/skills/maintenance/state-file.md:73`). The rearm-on-touch script rereads state under the shared lock, then `classify_with_listing` clears every non-null note when an enabled parent matches (`scripts/rearm_on_touch.py:477-489, 523-531`). This removes the witness which keeps the same repair from running early.

The code history explains the mismatch: `fe61c8471` introduced the unconditional clear on 2026-09-22, before the live-bound exception was added. `867f8ed7e` widened the canonical field rule on 2026-10-18 without updating the script. `84b29bb66` added pre-field-file insertion behavior and expanded the nearby comment but retained the unconditional condition. `cf39e8c4a` added the locked fresh reread, which prevents lost updates but still leaves the clear unconditional. The other Seen matches are a 2026-11-14 validation-probe/help-text residual and the 2026-11-25 serialization plan; neither addressed this note-clear rule.

| Link | Evidence | Mark |
|---|---|---|
| Symptom: a live refusal witness disappears after an armed-again listing. | The origin's witnessed scenario and the current `updates["rearm_note"] = None` branch at `scripts/rearm_on_touch.py:530-531`. | observed |
| Mechanism: the matching-listing branch clears every non-null note. | The locked fresh state reaches `_classify_with_listing_locked`, where `state.get("rearm_note") is not None` is the only predicate. | observed |
| Cause: the caller kept the earlier clear behavior after the canonical contract gained a live-bound exception. | `fe61c8471` predates `867f8ed7e`; later commits changed locking and insertion behavior, not the note-clear predicate. | inferred |

**Competing branches:** A stale or concurrent snapshot could have supplied the wrong note, but the script rereads state under the lock before classification (`scripts/rearm_on_touch.py:477-489`); this branch is dropped. The note might lack the data needed for a safe skip, but the field contract defines the structured first line, matching token and id, and freshness window (`agents/skills/maintenance/state-file.md:73`); this branch is dropped.

**Root-cause family:** Family D, single source of truth. The field paragraph is the canonical rule, while the script retains a second operative version of the clear decision.

**Self-made check:** The repository owns the unconditional clear. The correction changes this existing condition; it adds no gate, validator, receipt, or duty.

**Options:**
- Apply the canonical live-bound exception at the existing clear site, Level: cause. This fixes the behavior divergence, adds no machinery, changes only the selected surfaces, and can keep the non-test line delta at or below zero. This is the lean option.
- Remove all `rearm_note` clearing, Level: symptom. This prevents witness loss but leaves stale and unstructured notes indefinitely.
- Narrow the field contract to exempt this caller, Level: symptom. This preserves the bad behavior by weakening the shared rule.

**Backward check:** The selected predicate corrects the current omission that remained after the 2026-11-25 caller update. It does not fix the distinct 2026-11-14 help/probe coverage gap; that row has a different cause, so this plan does not claim to prevent it.

## Gist & Examples

TLDR: Keep live-bound refusal notes until their cadence window ends, using the existing armed-again clear for efficiency and simplicity.

**Before:** an enabled parent appears in the listing, and the script clears any non-null `rearm_note`, including a live bound.

**After:** the script retains a live-bound note and keeps clearing unstructured, nonmatching, or aged notes through the existing path.

**Edge cases:** the caller's successful-rearm path remains unchanged and outside this script task; the verdict fields and outcome labels stay the same.

## Outcome

The rearm-on-touch script applies the state-file contract when it clears a refusal note after confirming an armed parent.

- A live-bound note remains available until its cadence period expires.
- An unstructured note, a fresh bound with a mismatched token or parent id, or an aged note still clears on an armed-again listing.
- The caller's successful-rearm path remains outside the changed script; other bookkeeping fields and the outcome vocabulary remain unchanged.

Gate delta: none. The change adds no gate, validator, state field, or duty sentence; the repository's non-test harness line count does not increase.

## Assumptions

- The `rearm_note` field paragraph in `agents/skills/maintenance/state-file.md` is the source of truth; basis: it explicitly governs every listing-derived clear and names the rearm-on-touch consumer.
- The implementation changes only the repository script and its focused test suite; basis: the backlog origin and its execution prompt define those surfaces, while the deployed copy is handled separately by the existing runtime sync.
- The existing two-hour cadence and the note's structured token, id, and timestamp determine whether a bound remains live; basis: the state-file field paragraph and maintenance rearm-on-touch contract.
- Runtime sync stays outside the implementation task; basis: it writes to the user-level runtime directory and can affect other projects using the shared helper.
- The caller's successful-rearm behavior remains outside this task; the focused suite covers listing-derived bookkeeping only.
- No scope extension is proposed beyond the selected script behavior and its focused test.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the witnessed live bound is retained through its cadence period, while unstructured, nonmatching, and aged notes clear.
- Compatibility: all other bookkeeping and the verdict's four outcome labels remain unchanged.
- Simplicity: use the existing clear branch, add no machinery, and keep the non-test harness line delta at or below zero.

**Done when:** the focused suite proves retention and expiry of the witnessed bound, cleanup of unstructured and nonmatching notes, and the cause-check lean check passes.

**Ship when:** the operator runs the existing runtime sync for deployments that need the correction and verifies the deployed helper matches the committed source. `[class: OPERATIONS_FOLLOW_UP]`

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/rearm_on_touch.py` (Task 1)

**Tests:**
- `scripts/test_rearm_on_touch.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above when the causal link to this plan is clear. Weak or speculative links stay out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/state-file.md`; its existing contract remains authoritative and is not changed by this fix.
- The user-level runtime copy; its synchronization is an operator-owned ship condition, not an implementation task.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_rearm_on_touch.py -q
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-11-30-rearm-on-touch-live-bound-skip-gap.md
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

## Tasks

### Task 1: Preserve live-bound notes during armed-again bookkeeping

Context surface: this task's Terms and acceptance checks above.

Files:
- `scripts/rearm_on_touch.py`
- `scripts/test_rearm_on_touch.py`

Primary class anchors:
- `classify_with_listing` in `scripts/rearm_on_touch.py`

- [x] Given an enabled recognized parent and the fresh witnessed `reactivation-patch-unverified` bound with matching token and parent id, expect the note to remain unchanged; after the cadence period expires, expect the note to clear. `[class: REPOSITORY_TEST]`
- [x] Given an unstructured note, an aged bound, or a fresh structured bound with a mismatched defect token or parent id (with the other field matching), expect the note to clear on an armed-again listing. `[class: REPOSITORY_TEST]`
- [x] Run -> expect RED: the focused cases fail because the current armed-again branch clears every non-null note. `[class: REPOSITORY_TEST]`
- [x] Update only the existing `rearm_note` clear decision to retain live bounds and clear unstructured, nonmatching, or aged notes, following the field paragraph; preserve the script's other bookkeeping and outcome contract. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Keep the net non-test harness line delta at or below zero without adding machinery. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Run -> expect GREEN: the focused suite proves witnessed-bound retention and expiry, plus ordinary and nonmatching-note cleanup. `[class: REPOSITORY_TEST]`
- [x] Run the cause-check lean command above and confirm `OUTCOME: pass`. `[class: REPOSITORY_TEST]`
- [x] Commit: `fix: retain live rearm-bound witness on listing clear`. `[class: IMPLEMENTATION_REQUIRED]`

**Acceptance criteria:**
- The witnessed `reactivation-patch-unverified` bound is retained while live and clears after its cadence period.
- Unstructured notes, aged bounds, and fresh bounds with a mismatched token or parent id clear through the armed-again path.
- The caller's successful-rearm behavior remains outside this task; unrelated state fields remain unchanged.
- The outcome vocabulary remains unchanged and the lean line budget passes.
