# Plan: Repair the scheduler turn's false empty-queue stop

Design input: docs/history/prompts/plan/2026-12-02-scheduler-turn-false-empty-queue-stop-misses-prompts-and-backlog.md
Backlog origin: docs/history/backlog/2026-12-02-scheduler-turn-false-empty-queue-stop-misses-prompts-and-backlog.md
Driving force: automation + code-quality
Surface: agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/SKILL.md, agents/skills/investigate/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/survey-arms.md:7, agents/skills/maintenance/decisions.md:42, agents/skills/maintenance/SKILL.md:32
Lean claim: no new machinery; harness non-test line delta <= 0 and net byte delta <= 0 per touched operative file
Plan review record: .ai-playbook/reviews/2026-12-02-plan-review-scheduler-turn-false-empty-queue-stop-misses-prompts-and-backlog-r4.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (385c4fc13)

## Terms

- **Dual-mode scheduler turn:** a recurring maintenance turn running in `mode: dual` that evaluates both the execution lane (`D1`) and the authoring lane (`D2`) across Steps 0 through 7 of `agents/skills/maintenance/SKILL.md`.
- **EMPTY-QUEUE STOP (`loop-exit:queue-empty`):** the sanctioned dry-exit stop token (and eligible self-pause trigger in `agents/skills/maintenance/zcode-recurring-recipe.md`) recorded only when zero dispatch-eligible work items remain across the mode's workable surfaces through switched-lane reach after Step 1/Step 3 skip filters (preserving `decisions.md` D2's and operator directive D-18's switched-`author` rule for mode-gated residual execution inputs).
- **Unclaimed eligible entry:** a prompt-lane entry under `docs/history/prompts/plan/` or `docs/history/prompts/exec/` that is unoccupied (no live `plan/<slug>` or `fix/<item-slug>` branch or worktree for its slug, its `Origins:` rows, or its plan, and no active ad-hoc run holding it), not held by Step 1's Held filter, and backed by live uncovered origins (no covering plan in `plans_dir` for a plan entry; live open `Origins:` rows for an exec entry). Same-turn dispatch deferral ("not added in the same scheduler turn") stays solely on `decisions.md:42` `(c) dispatch`, so a newly emitted entry still counts as live queued work.
- **Four-surface fresh-HEAD enumeration:** reading all four repository work sources fresh from `HEAD` in Step 1 (`agents/skills/maintenance/survey-arms.md`, Corpus freshness rule): open top-level plans (`docs/history/plans/`), prompt entries (`docs/history/prompts/plan/` and `docs/history/prompts/exec/`), and open top-level backlog rows (`docs/history/backlog/`).
- **Corpus freshness rule:** the Step 1 rule (`agents/skills/maintenance/survey-arms.md:6`) requiring every tracked corpus status read and directory listing to reconcile against `HEAD`, never inheriting stale state or prior-turn narration.
- **Held filter:** the Step 1 filter (`agents/skills/maintenance/survey-arms.md:13`) that removes any plan or backlog row named in an unanswered question file's `for:` list (or certified `needs-operator:`) from all candidate sets.
- **Queue-depth token:** the record-only Step 1 telemetry token `queue-depth=log:<n>,uncovered:<n>,plans:<n>` (`agents/skills/maintenance/survey-arms.md:19`), read by no lane decision.
- **Starvation switch:** the `Loop modes` paragraph (`agents/skills/maintenance/SKILL.md:32`) that defines single-mode starvation bypasses and owns the `queue-empty` precondition.
- **Uncovered backlog item:** a top-level `docs/history/backlog/*.md` row neither covered by a live plan (via `plan:` front matter pointing to an existing plan or a top-level plan filename reference) nor cited in any live prompt entry's `Origins:` list, evaluated through `investigate` Stage 0/1 eligibility (`worth: yes|later`, not `stale`, `held`, `profile-deferred`, or `machinery-quarantine`).

## Why

The dual-mode scheduler turn declared `EMPTY-QUEUE STOP` (`loop-exit:queue-empty`) on 2026-12-02T06:16:38Z with 83 minutes of primary quota remaining while 1 unclaimed plan prompt (`2026-12-02-plan-review-boundary-evidence.md`, committed at `38275e8e1`), live-origin unclaimed exec prompts (including `2026-11-29-scheduler-state-write-lock-bare-call-guard.md`), and 21 uncited `worth: yes|later` backlog rows existed at `HEAD`. Three interacting structural and wording defects enabled this false stop:

1. **Split survey ownership and single-read truncation:** Step 1 (`agents/skills/maintenance/survey-arms.md:7,9`) enumerates `docs/history/backlog/` and `docs/history/plans/`, while explicitly pushing `docs/history/prompts/` out of Step 1 to Step 3 (`agents/skills/maintenance/decisions.md:42`, `(a) list both directories`). Because `decisions.md` is 75,237 bytes (25,079 tokens across lines 1-39, exceeding the 25,000-token single-read cap), a default read truncates line 42, leaving the turn without the prompt-directory listing instruction even though Step 1's `Queue-depth token` (line 19) assumes Step 1 already read both prompt directories.
2. **Ambiguous `"ready entry"` gate:** `decisions.md:42` `(e) investigate duty` (along with sibling references at `decisions.md:19,23,25,27,35` and bidirectional Integration Points at `SKILL.md:116` and `investigate/SKILL.md:79`) gates on `"ready entry"` without defining `"unclaimed eligible entry"` (unoccupied, not held, live uncovered origins). An occupied entry (`session-rem-isolate`), a held entry, or a closed-origin exec entry can therefore be misread as suppressing investigation.
3. **Authoring-scoped `queue-empty` clause:** `SKILL.md:32` embeds `; queue-empty requires none.` at the tail of an `"At an authoring dry exit,"` sentence inside `Starvation switch`, leaving `dual`-mode turns without an explicit all-modes fresh-`HEAD` precondition referencing existing Step 1/Step 3/`investigate` eligibility filters and forbidding inherited prior-turn narration (`"nothing re-opened"`).

## Gist & Examples

TLDR: move prompt-directory `HEAD` listing into Step 1, single-home `"unclaimed eligible entry"` in `decisions.md`, and make `SKILL.md:32`'s `queue-empty` precondition explicitly all-modes and filter-aligned, improving automation reliability and code quality with no new machinery.

**Before:** Step 1 (`survey-arms.md:7`) deferred `docs/history/prompts/` out to `decisions.md:42` (past the 25k-token single-read cap), `(e) investigate duty` gated on `"ready entry"`, and `SKILL.md:32` subordinated `queue-empty` under `"At an authoring dry exit,"`. On 2026-12-02T06:16:38Z a dual-mode turn carried forward `"nothing re-opened"`, saw only occupied `session-rem-isolate`, and stopped with `loop-exit:queue-empty` while unclaimed prompts and 21 uncited backlog rows sat at `HEAD`.

**After:** Step 1 (`survey-arms.md:7`) lists `docs/history/backlog/`, `docs/history/prompts/plan/`, and `docs/history/prompts/exec/` fresh from `HEAD` beside `docs/history/plans/` (line 9) in one pass; `decisions.md` consumes Step 1's listing, single-homes `"unclaimed eligible entry"` in `Prompt entry duties`, aligns sibling references (`:19,23,25,27,35,42`), and gates `(e) investigate duty` on it; `SKILL.md:32` states an explicit all-modes (`dual`, `author`, `exec`) `queue-empty` precondition over each mode's workable surfaces through switched-lane reach (preserving D-18's switched-`author` residual-exec rule) by reference to Step 1 fresh-`HEAD` listings and Step 1/Step 3/`investigate` skip filters; and `survey-arms.md:19`, `SKILL.md:116`, and `investigate/SKILL.md:79` use the same terminology.

**Edge cases:** occupied/claim-held entries (`plan/<slug>`, `fix/<item-slug>`, or an active ad-hoc run), `held` entries, and closed/covered-origin exec entries never suppress `(e) investigate duty`; a same-turn `investigate` output stays deferred from same-turn `(c) dispatch` only, so it still counts as live queued work and never triggers a false `queue-empty` / self-pause; legitimately skipped items (`held`, `profile-deferred`, `externally-gated`, `dependency-blocked`, `agent-type-affinity`, `Executed: yes`, `stale`, `machinery-quarantine`, or filename-referenced covered backlog rows) do not block genuine `queue-empty` / self-pause termination; an `author`-mode turn ignores `prompts/exec/` for starvation switching and preserves D-18's switched-`author` residual-exec recording; an all-claims-held state defers as occupied rather than declaring `queue-empty`.

## Outcome

- `agents/skills/maintenance/survey-arms.md:7` enumerates both `docs/history/backlog/` and `docs/history/prompts/{plan,exec}/` fresh from `HEAD` per the Corpus freshness rule (keeping the no-`Backlog origin` rule and citing `Prompt entry duties (decisions.md)` by name), so Step 1 reads all four work surfaces in one pass well before `decisions.md` is read.
- `agents/skills/maintenance/survey-arms.md:19` (`Queue-depth token`) stays strictly record-only (`no decision reads it`) and updates its prompt-entry count to `"unclaimed eligible entry files (per Prompt entry duties in decisions.md)"` without adding any decision precondition pointer.
- `agents/skills/maintenance/decisions.md:42` (`Prompt entry duties`) consumes Step 1's prompt-directory listing in `(a)`, single-homes the concise definition of `"unclaimed eligible entry"` (without folding same-turn deferral out of `(c)`), aligns `(c)` and sibling clauses (`decisions.md:19,23,25,27,35`) to `"unclaimed eligible"`, and replaces `"when neither directory has a ready entry"` in `(e) investigate duty` with `"when neither directory has an unclaimed eligible entry"`, clarifying that occupied/claim-held, held-filtered, or closed/covered-origin entries do not suppress backlog investigation or authoring dispatch.
- `agents/skills/maintenance/SKILL.md:32` (`Starvation switch`) aligns `"prompt-entry readiness"` to `"unclaimed eligible plan prompt entries"` (preserving `author`-mode starvation into `D1 plans-only` when `prompts/exec/` is non-empty) and states a standalone all-modes (`dual`, `author`, `exec`) `queue-empty` precondition over each mode's workable surfaces through switched-lane reach by reference to Step 1 fresh-`HEAD` listings (`survey-arms.md`) and existing Step 1/Step 3/`investigate` skip filters, explicitly forbidding inherited prior-turn narration, preserving `decisions.md` D2's and D-18's switched-`author` residual-exec rule, and preserving all-claims-held as occupied deferral.
- Bidirectional Integration Points at `agents/skills/maintenance/SKILL.md:116` and `agents/skills/investigate/SKILL.md:79` replace `"when neither [directory] has a ready entry"` with `"when neither [directory] has an unclaimed eligible entry"`.
- No new gate, script, validator, or scheduler-state field is added; every touched operative file keeps net line delta <= 0 and net byte delta <= 0 via explicitly named redundant-prose trims in the touched sections (`survey-arms.md:7,19`, `decisions.md:42`, `SKILL.md:30,32,116`, `investigate/SKILL.md:79`).

Gate delta: no machinery added and no existing gate changed or added; prompt-directory listing moves from truncated Step 3 into Step 1, and existing wording across four skill files is replaced with equal-or-greater deletion of redundant and historical prose in every touched file.

## Assumptions

- Moving prompt-directory enumeration from `decisions.md:42` into Step 1 (`survey-arms.md:7`, line 7 of Step 1) removes the exposure to `decisions.md`'s 25,000-token single-read truncation without requiring a multi-section split of `decisions.md` in this lean plan; trimming `decisions.md` overall below its 71,680 B advisory byte-budget target in `scripts/skill_text_budget.py` remains separate work.
- All eligibility exclusions (`held`, `profile-deferred`, `externally-gated`, `dependency-blocked`, `agent-type-affinity`, `Executed: yes`, `stale`, `machinery-quarantine`, and filename-reference Plan coverage) stay single-homed in their existing sections (`survey-arms.md`, `decisions.md`, `investigate/SKILL.md`) and are cited by reference from `SKILL.md:32`, never restated inline.
- `agents/skills/maintenance/template-authoring.md:24` (the authoring child's dry-exit self-serve paragraph) already runs full-corpus investigate on child dry exits and is never invoked when a dual-mode scheduler turn stands down at Step 3, so it stays untouched.

Decision points requiring a grill: none remain.

## Standing constraints

- No new script, gate, validator, state-file field, or automation class.
- Keep net non-test line delta <= 0 and net byte delta <= 0 in every touched file (`survey-arms.md`, `decisions.md`, `SKILL.md`, `investigate/SKILL.md`) using the named deletion spans in Tasks 1 and 2, verified by an explicit post-edit line/byte-delta check against `git merge-base main HEAD`.
- Keep `survey-arms.md:19` strictly record-only (`no decision reads it`) and cite cross-module targets by bullet/section name rather than physical line numbers inside operative skill prose.
- Preserve every existing test pin on `agents/skills/maintenance/` and pass `scripts/skill_text_budget.py --check`, `scripts/check-no-em-dash.sh file` on all four touched files, and `scripts/scan-public-hygiene.sh`.
- Keep empty-queue self-pause termination semantics in `agents/skills/maintenance/zcode-recurring-recipe.md` and D-18's switched-`author` residual-exec recording in `decisions.md:35` intact.

## Evaluation Criteria

**Quality dimensions:**
- Root-cause structural repair: Step 1 (`survey-arms.md:7`) owns fresh-`HEAD` enumeration of `docs/history/prompts/{plan,exec}/` beside `docs/history/backlog/` and `docs/history/plans/` (line 9), removing duplicate listing from `decisions.md:42` `(a)`.
- Correctness and filter parity: replaying (1) the witnessed 2026-12-02T06:16:38Z state dispatches unclaimed work rather than recording `queue-empty`; (2) a filter-parity state containing only `held`, `profile-deferred`, `externally-gated`, `stale`, and filename-covered items satisfies `queue-empty` / self-pause; (3) an all-claims-held state defers as occupied; (4) a same-turn `investigate` output from the final uncovered backlog item counts as live queued work rather than `queue-empty`; and (5) an `author`-mode turn with empty `prompts/plan/` and uncovered `backlog/` still switches to `D1 plans-only` (and honors D-18's residual-exec recording) even while `prompts/exec/` is non-empty.
- Single-homing and vocabulary consistency: `"unclaimed eligible entry"` has one definition in `decisions.md:42` cited by name from `survey-arms.md:19` and aligned across `decisions.md:19,23,25,27,35,42`, `SKILL.md:32,116`, and `investigate/SKILL.md:79`; the all-modes `queue-empty` precondition has one canonical home in `SKILL.md:32`.
- Budget and hygiene discipline: each of the four touched files has net line delta <= 0 and net byte delta <= 0 against `git merge-base main HEAD`, zero em-dashes, clean public hygiene, and passing maintenance pin tests.

**Done when:**
- `agents/skills/maintenance/survey-arms.md:7` lists both `docs/history/backlog/` and `docs/history/prompts/{plan,exec}/` fresh from `HEAD`, and `survey-arms.md:19` remains strictly record-only while citing `Prompt entry duties (decisions.md)` for `"unclaimed eligible entry files"`.
- `agents/skills/maintenance/decisions.md:42` consumes Step 1's listing in `(a)`, defines `"unclaimed eligible entry"` once (keeping same-turn deferral solely on `(c)`), aligns `(c)` and sibling clauses (`:19,23,25,27,35`), and updates `(e) investigate duty` to `"when neither directory has an unclaimed eligible entry"`.
- `agents/skills/maintenance/SKILL.md:32` replaces `"prompt-entry readiness"` with `"unclaimed eligible plan prompt entries"` and states the standalone all-modes (`dual`, `author`, `exec`) `queue-empty` precondition over each mode's workable surfaces through switched-lane reach by reference to Step 1 fresh-`HEAD` listings and Step 1/Step 3/`investigate` skip filters, forbidding inherited prior-turn narration and preserving D-18's switched-`author` residual-exec rule and all-claims-held deferral.
- `agents/skills/maintenance/SKILL.md:116` and `agents/skills/investigate/SKILL.md:79` both read `"unclaimed eligible entry"`.
- Every Validation Command passes, including explicit per-file `line_delta <= 0` and `byte_delta <= 0` assertions against `git merge-base main HEAD` and the five documented replays above.

**Ship when:**
- None for class (routine repository completion).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid).

**Documentation and operative instructions:**
- `agents/skills/maintenance/survey-arms.md` (Task 1)
- `agents/skills/maintenance/decisions.md` (Task 1)
- `agents/skills/maintenance/SKILL.md` (Task 2)
- `agents/skills/investigate/SKILL.md` (Task 2)

**Plan-related extension:** a supporting file is in scope only when required for vocabulary consistency.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-authoring.md` (child dry-exit self-serve already runs full-corpus investigate; not executed on a dual-mode Step 3 stand-down)
- `agents/skills/maintenance/zcode-recurring-recipe.md` (empty-queue self-pause termination contract stays intact)
- Splitting `agents/skills/maintenance/decisions.md` below its 71,680 B advisory byte-budget target in `scripts/skill_text_budget.py` (separate refactor)
- Any new validator script, gate, or `.ai-playbook/scheduler-state.json` schema field

## Validation Commands

Validation scope: `agents/skills/maintenance/survey-arms.md`, `agents/skills/maintenance/decisions.md`, `agents/skills/maintenance/SKILL.md`, `agents/skills/investigate/SKILL.md`.

```bash
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/survey-arms.md agents/skills/maintenance/decisions.md agents/skills/maintenance/SKILL.md agents/skills/investigate/SKILL.md
bash scripts/scan-public-hygiene.sh --files agents/skills/maintenance/survey-arms.md agents/skills/maintenance/decisions.md agents/skills/maintenance/SKILL.md agents/skills/investigate/SKILL.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -c "
import pathlib, subprocess, sys
base_ref = subprocess.check_output(['git', 'merge-base', 'main', 'HEAD'], text=True).strip()
files = [
    'agents/skills/maintenance/survey-arms.md',
    'agents/skills/maintenance/decisions.md',
    'agents/skills/maintenance/SKILL.md',
    'agents/skills/investigate/SKILL.md',
]
bad = []
for f in files:
    base = subprocess.check_output(['git', 'show', f'{base_ref}:{f}'])
    curr = pathlib.Path(f).read_bytes()
    dl = len(curr.splitlines()) - len(base.splitlines())
    db = len(curr) - len(base)
    print(f'{f}: lines {dl:+d}, bytes {db:+d} (vs {base_ref[:9]})')
    if dl > 0 or db > 0:
        bad.append(f)
sys.exit(1 if bad else 0)
"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py scripts/test_execute_plan_referral_contract.py scripts/test_rearm_on_touch.py scripts/test_scheduler_state_verify.py -q
```

### Task 1: Move prompt-directory HEAD listing into Step 1 and single-home unclaimed eligible entry

Context surface: the Terms, Why, Standing constraints, `agents/skills/maintenance/survey-arms.md:7,19`, and `agents/skills/maintenance/decisions.md:19,23,25,27,35,42`.

Files:
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/decisions.md`

- [x] In `agents/skills/maintenance/survey-arms.md:7`, update the bullet to enumerate both `docs/history/backlog/` (`backlog_dir`) and `docs/history/prompts/plan/` + `docs/history/prompts/exec/` fresh from `HEAD` per the Corpus freshness rule, keeping the rule that prompt entries are never triaged as backlog items or cited as `Backlog origin` and pointing by bullet name to Step 3 (`Prompt entry duties` in `decisions.md`) for pruning and dispatch. In `agents/skills/maintenance/survey-arms.md:19`, keep the bullet strictly record-only (`no decision reads it`) and replace `ready entry files summed across both prompt directories (an entry whose plan file (or whose plan directory's PLAN.md charter, the directory shape) exists in the plans root never counts, the Prompt entry duties bullet owning the prune)` with `unclaimed eligible entry files (per Prompt entry duties in decisions.md) summed across both prompt directories` (paying the line 7 addition with net <= 0 lines and net <= 0 bytes in `survey-arms.md`). [class: IMPLEMENTATION_REQUIRED]
- [x] In `agents/skills/maintenance/decisions.md:42`, (1) add the single-homed definition of `unclaimed eligible entry` right after the `occupied` sentence (unoccupied, not held by Step 1's Held filter, and backed by live uncovered origins: no covering plan in `plans_dir` for a plan entry, live open `Origins:` for an exec entry), keeping `(not added in the same scheduler turn, ...)` solely on `(c) dispatch`; (2) update `(a)` from `list both directories` to consuming Step 1's fresh-`HEAD` prompt-directory listing (`survey-arms.md`); (3) align `(c)` (`ready unoccupied` -> `unclaimed eligible`) and the six sibling prompt-entry references at `decisions.md:19,23,25,27,35` (`ready [unoccupied] [plan|exec] [prompt] entr(y|ies)` -> `unclaimed eligible ...`); (4) update `(e) investigate duty` from `"when neither directory has a ready entry"` to `"when neither directory has an unclaimed eligible entry"`, clarifying that occupied, held, or closed/covered-origin entries never suppress backlog investigation or authoring dispatch. Pay the byte growth by deleting the three historical plan-attribution parentheticals in line 42 (`(added 2026-09-27, ... Task 1)`, `(added 2026-09-28, ... plan)`, `(added 2026-10-06, ... Task 3)`) and the duplicate `listed with ls ... / no entry is a backlog item ... Backlog origin` parenthetical now owned by `survey-arms.md:7`, ensuring net line delta <= 0 and net byte delta <= 0 in `decisions.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: list prompts in Step 1 and gate investigate on unclaimed eligible entries` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Make SKILL.md queue-empty all-modes and filter-aligned, and align bidirectional Integration Points

Context surface: the Terms, Why, Standing constraints, Task 1, `agents/skills/maintenance/SKILL.md:30,32,116`, and `agents/skills/investigate/SKILL.md:79`.

Files:
- `agents/skills/maintenance/SKILL.md`
- `agents/skills/investigate/SKILL.md`

- [x] In `agents/skills/maintenance/SKILL.md:32` (`Starvation switch`), replace `prompt-entry readiness` with `unclaimed eligible plan prompt entries`, remove `; queue-empty requires none.` from the `"At an authoring dry exit,"` sentence, and add a standalone all-modes sentence: in any mode (`dual`, `author`, `exec`), `queue-empty` requires fresh Step 1 `HEAD` listings (`survey-arms.md`) confirming zero dispatch-eligible items across the mode's workable surfaces through switched-lane reach (open plans, unclaimed eligible prompt entries, and `investigate`-eligible uncovered backlog items after Step 1/Step 3 skip filters, preserving `decisions.md` D2's and D-18's switched-`author` rule for mode-gated residual execution inputs), never prior-turn narration, while an all-claims-held state defers as occupied. In `agents/skills/maintenance/SKILL.md:116` (`Integration Points` -> `investigate skill`), replace `when neither has a ready entry` with `when neither has an unclaimed eligible entry`. Pay the byte growth in `SKILL.md` by trimming the named redundant/historical spans: (a) tighten the two closing sentences in `SKILL.md:32` (preserving D-18 dark-scheduler routing and the `template-authoring.md` `DRY-EXIT SELF-SERVE DUTY` pointer); (b) delete the dead historical Task-2 notes in `SKILL.md:30` (`; this paragraph is the Step 3 enforcement's source of record from Task 2 onward` and `; Task 2's carry-forward edit lands the enumeration change`); (c) tighten filler wording in `SKILL.md:116`, ensuring net line delta <= 0 and net byte delta <= 0 in `SKILL.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] In `agents/skills/investigate/SKILL.md:79` (`With maintenance skill`), replace `per maintenance Step 3 Urgency ordering when neither directory has a ready entry` with `by maintenance Step 3 urgency when neither directory has an unclaimed eligible entry`, and tighten the closing sentence (`Both skills document these forms reciprocally; all calls keep the existing Stage 0 write discipline.` -> `Documented reciprocally; calls keep Stage 0 write discipline.`), ensuring net line delta <= 0 and net byte delta <= 0 in `investigate/SKILL.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the full Validation Commands block (em-dash file check, public hygiene scan, `skill_text_budget.py --check`, per-file line/byte delta <= 0 verification against `git merge-base main HEAD`, and the 4 maintenance pin test suites) and document five replays: (1) the witnessed 2026-12-02T06:16:38Z state (dispatches unclaimed work instead of `queue-empty`); (2) a filter-parity state containing only `held`, `profile-deferred`, `externally-gated`, `stale`, and filename-covered items (satisfies `queue-empty` / self-pause); (3) an all-claims-held state (defers as occupied rather than `queue-empty`); (4) a post-investigate same-turn emission from the last uncovered backlog item (counts as live queued work rather than `queue-empty`); (5) an `author`-mode turn with empty `prompts/plan/` and uncovered `backlog/` while `prompts/exec/` is non-empty (switches to `D1 plans-only` and preserves D-18's residual-exec recording). [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: align all-modes queue-empty precondition and Integration Points` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-02-scheduler-turn-false-empty-queue-stop-misses-prompts-and-backlog.md`: completed by this plan's execution (2026-12-02); origin row deleted in the archive commit.

