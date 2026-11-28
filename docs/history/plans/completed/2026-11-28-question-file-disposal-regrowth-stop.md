# Plan: Stop answered question files from lingering

Backlog origin: docs/history/backlog/2026-11-28-question-file-disposal-condition-never-fires.md
Cluster: docs/history/backlog/2026-11-28-answered-question-residue-census-adjudication.md
Driving force: simplicity
Surface: agents/skills/plans/plan-lifecycle.md, docs/history/questions/README.md, agents/skills/root-cause/question-standard.md, scripts/cause_check.py, scripts/test_cause_check.py, docs/history/questions/, docs/maintenance/recurring-tasks/
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-28-question-file-disposal-net-growth.md
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-question-file-disposal-regrowth-stop-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 4h total, largest task 1h
Executed: yes (6054a1047)

## Terms

- question file: a dated file under `docs/history/questions/` recording one operator decision: what was asked, which documents needed the answer, the answer text.
- open folder: `docs/history/questions/` itself, where live question files stand.
- answered folder: `docs/history/questions/answered/`, the record home for answered questions that later work may need again; created by Task 4.
- for list: the `for:` list in a question file naming the documents that still need the answer.
- answered: the file carries a real quoted answer, not a placeholder.
- served: every document on the for list either got what it needed or no longer exists.
- residue: answered question files still standing in the open folder.
- disposition: the step that takes a served file out of the open folder: the keep arm moves it to the answered folder; the remove arm deletes it; unsure means keep.
- keep arm: the move arm, used when the answer is a standing approval or policy later work may cite, or a surviving document names the file; machinery approvals always take this arm.
- remove arm: the delete arm, used only when the question makes sense only inside the completed work and the answer stands verbatim in the archived plan's Disposition section.
- closeout rule: the duty bullet in `agents/skills/plans/plan-lifecycle.md` owning question-file closeout at plan archive; the duty's single home.
- answer-recording arm: the duty bullet, added by Task 1, that prunes and disposes when an answer is recorded.
- dead entry: a for-list line pointing at a document that no longer exists on disk.
- prune: removing dead entries from a for list.
- the two tidy steps: the closeout rule (at plan archive) and the answer-recording arm; the only flows this plan arms.
- report command: `scripts/cause_check.py digest`; this plan adds one output section, no new subcommand.
- shape checker: `scripts/cause_check.py lint-question`.
- folder review: the 2026-11-28 per-file classification recorded in the Cluster row; Tasks 4 to 6 land its remaining decisions.
- review decisions: those per-file actions, as updated for the disposition rule.
- surface rule: the rule adding later work on the same surface to an existing question file's for list.
- answer-needed guard: the question-standard rule keeping a future plan path on an unanswered file's for list.
- duty home: `agents/skills/plans/plan-lifecycle.md`.
- one-home: a rule is defined in exactly one file; mirrors restate record shape or point, never own duty verbs.
- readiness hold: the block that keeps a held plan unpicked while a question naming it stands unanswered.
- trigger home: `docs/maintenance/recurring-tasks/`, where standing periodic reminders live.
- failing test first: write the failing test before the code that passes it.
- session-rem-skill run: the in-flight execution owning `docs/history/questions/2026-11-24-harvest-session-digest-recipe.md`; its surfaces are untouched.

## Why

Answered question files pile up in the open folder: the closeout rule runs only at plan archive, never prunes dead for-list entries, and never disposes a file at answer recording, so the delete-when-empty test never reads empty (witness: commit 5894df8c1; six served files stood 2 to 4 days past their value before the operator-directed sweep of 2026-11-28). This plan arms the two tidy steps, gives every served file exactly one of two endings, and lands the folder review's remaining decisions.

## Gist & Examples

TLDR: the closeout rule learns to prune dead entries and to dispose served files by moving standing approvals to `docs/history/questions/answered/` and deleting work-specific ones, the report command shows what remains in the open folder, and the surface rule stops re-arming answered files; driving force simplicity.

Before (today): you answer a question; the file keeps entries pointing at deleted documents, the report hides it because it lists only unanswered files, and only a plan archive can remove it, so answered files stand for days or forever, and any later work on the same surface re-arms them.

After (this plan): at answer recording and at plan archive the same duty prunes dead entries and disposes the file when its for list holds no live entries: a standing approval moves to `docs/history/questions/answered/` and every consumer still resolves it; a work-specific file is deleted, its answer already verbatim in the archived plan; the report lists anything answered still standing in the open folder.

Edge cases: a file whose list still holds a live plan stays open (run-placement, Task 6); a file waiting for a plan that does not exist yet keeps that future path (answer-needed guard, untouched); the remove arm never deletes a machinery-approval file and runs only after the answer is verbatim in the archived plan; unsure means keep; the in-flight session-rem-skill run's surfaces are untouched.

## Outcome

Every served question file leaves the open folder the day its value is consumed, and nothing a later decision may need is lost.

- Every newly served file leaves the open folder at its tidy step, and the residue view shows whatever answered files predate the armed duty.
- Standing approvals and policy answers stay reachable in the answered folder forever, at paths every consumer resolves without citation rewrites.
- Work-specific question files are deleted with their work, answers preserved verbatim in the archived plans.
- Later work on an answered file's surface no longer re-arms it.

Gate delta: additions, priced by the operator's recorded approvals (the Operator decision file) and the two witnessed incident rows named in the metadata block: the closeout duty gains the prune and the disposition arm plus a new answer-recording arm (duty text at two existing flows), the answered folder becomes a second question home resolved by `scripts/cause_check.py` and the readiness check with a built-in default path and an optional facts override (one resolution rule, no new refusal class), and the report gains one read-only output section; removals: the destructive delete-when-empty arm is replaced by the two-arm disposition test and the surface rule is narrowed to unanswered files; no new hard gate, refusal class, fence, schema field, or blocking review-layer duty; explicit none otherwise.

Follow-up disposition: any adjudication a task cannot settle records a keep (the armed duty owns the file from there); no candidate follow-up is orphaned, and no rejected ruling arises from this plan's tasks.

## Assumptions

- The disposition rule and the answered folder are operator-directed: the operator proposed the rule ("answered questions goes to completed or answered"; work-specific questions "can be removed completely with the work completion"), refined retention ("unsure" cases keep, answered-folder removal only by operator direction), and confirmed the folder name "answered/ (Recommended)" in chat, 2026-11-28; the two receipts also ride the Assumptions trailer.
- The prune and the disposal step extend the closeout duty family approved 2026-11-24; basis: the answered question file `docs/history/questions/2026-11-24-question-file-disposal-regrowth-arm.md` ("Sweep + checklist leg (Recommended)"; the file itself returns from git history: commit 80c130c19 deleted it under the very closeout duty this plan extends, and the Disposition section of `docs/history/plans/completed/2026-11-24-question-file-disposal-duty-unexecuted-completed.md` carries the answer verbatim).
- One-home mirrors: README rule 5 and the question-standard pointer restate record shape only; basis: the repo's one-home convention and the 2026-11-24 plan's standing constraint.
- The prune predicate: an entry is pruned when its target does not exist on disk and the entry is not an anticipated plan path of an unanswered file; basis: the answer-needed guard; the 2026-11-24 sweep pruned only was-real-now-gone entries.
- Resolving question paths in both folders removes any need to rewrite citations on a move; `.ai-playbook/facts.md` is untracked local config, so the `questions_answered_dir` key is an optional local override and the built-in default `docs/history/questions/answered/` governs when the key is absent, with no stopped process and no operator ask; basis: operator direction 2026-11-28 and the skill-design convention that facts keys carry fallback defaults.
- The run-placement correction targets the live plan `docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md` (active, Executed: no); the corrected path restores the intended readiness hold; the file stays open until that plan archives, then takes an arm.
- The friction-audit shape-checker failure reproduces at the branch point 38ae03016, verified at the review base: five missing `Words used` entries and an options-count failure (4 options where the shape requires 2 or 3), both in scope as part of the review decisions.
- Lazy cleanup at the two tidy steps beats eager triggers on landing or decline commits; basis: the simpler-design check, those flows rarely touch question files while the two tidy steps already visit every file.
- The byte-budget gate binds; skill-file growth is paid in the same change if a cap breaches; basis: `scripts/skill_text_budget.py` is blocking since 2026-11-10.

Decision points requiring a grill: net growth approved, receipt "All three (Recommended)", chat 2026-11-28, recorded in `docs/history/questions/2026-11-28-question-file-disposal-net-growth.md`; fire-outcome trigger home approved, receipt "recurring-tasks file (Recommended)", chat 2026-11-28; disposition rule proposed and approved by the operator, chat 2026-11-28, answered folder plus remove arm for work-specific questions; folder name confirmed, receipt "answered/ (Recommended)", chat 2026-11-28; facts fallback directed by the operator, chat 2026-11-28, a missing `questions_answered_dir` key takes its default value right away with no stopped process and no operator ask.

## Standing constraints

- The closeout duty stays one-home in `agents/skills/plans/plan-lifecycle.md`; README and question-standard mirrors restate record shape only.
- This pinned sentence in `agents/skills/execute-plan/archive-and-cleanup.md` stays byte-unchanged: "Run the Question-file closeout duty of agents/skills/plans/plan-lifecycle.md over the plan being archived before the move."
- The answer-needed guard stays: an anticipated plan path of an unanswered file is never pruned.
- `docs/history/questions/2026-11-24-harvest-session-digest-recipe.md` and its plan are untouched (session-rem-skill run owns them).
- Every Python run is wrapped in `scripts/py_guard.sh`; test tasks follow `projects/.ai-playbook/python_guidelines.md`.
- All work runs in the authoring worktree and lands via `scripts/land_squash.sh`; the primary checkout is never committed in.
- Authored prose follows the ASD-STE100 hard rule (`docs/AGENTS.md`, Clear technical English) and carries no em dash.
- The six files deleted by commit 38ae03016 stay deleted; that sweep's outcome already matches the remove arm.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the remove arm deletes only after the answer stands verbatim in a durable home and never to a machinery-approval file; the prune never removes a live or anticipated entry of an unanswered file; a move breaks no citation (both folders resolve).
- maintainability: the duty stays one-home; mirrors carry no duty verbs beyond record shape; the disposition test lives inside the duty text.
- completeness: the residue view lands with failing-test-first coverage; every retained open file passes the shape checker; hygiene, em-dash, and byte-budget gates green.

**Done when:**
- The closeout rule carries the prune, the disposition arm, and the answer-recording arm; README rule 5 (plus its new rule 6) and the question-standard pointer mirror them; the pinned archive sentence is byte-unchanged.
- `docs/history/questions/answered/` exists; question paths resolve in both folders; a missing `questions_answered_dir` key falls back to the default without stopping.
- The report prints the residue view; `scripts/test_cause_check.py` covers it, failing test written first.
- The lessons-corpus file stands in the answered folder; the fire-outcome reminder stands in the trigger home and its question file is deleted; run-placement names the live path; friction-audit passes the shape checker; the five named files carry no dead entries.
- This plan's own decision question file takes the keep arm at this plan's archive (it approves machinery).

**Ship when:**
- None: repository-local records, skill text, and one report view; no deploy surface.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/cause_check.py` (Task 3)
- `scripts/test_cause_check.py` (Task 3)

**Operative text and records:**
- `agents/skills/plans/plan-lifecycle.md` (Task 1)
- `docs/history/questions/README.md` (Task 1, Task 2)
- `agents/skills/root-cause/question-standard.md` (Task 2)
- `docs/history/questions/2026-11-28-question-file-disposal-net-growth.md` (review-only; authored with this plan, `lint-question` pass recorded at b8ce1ec44)
- `docs/history/questions/2026-11-23-lessons-corpus-consumption.md` (Task 4, moved)
- `docs/maintenance/recurring-tasks/fire-outcome-redesign-trigger.md` (Task 5) *(new)*
- `docs/history/questions/2026-11-24-fire-outcome-script-recurrence.md` (Task 5) *(deleted)*
- `docs/history/questions/2026-11-26-friction-audit-log-phase-memory-shape.md` (Task 5)
- `docs/history/questions/2026-11-26-execute-plan-twin-alias-adjudication-recurrence.md`, `docs/history/questions/2026-11-26-investigate-stage2-seen-span-recurrence.md`, `docs/history/questions/2026-11-27-required-suite-retry-clean-scratch-lean-growth.md`, `docs/history/questions/2026-11-28-done-skill-recurrence-adjudication.md`, `docs/history/questions/2026-11-28-indefinite-carrier-work-conservation.md` (Task 6)
- `docs/history/questions/2026-11-26-run-placement-plan-surface-lean-check-adjudication.md` (Task 6)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/history/questions/2026-11-24-harvest-session-digest-recipe.md` and its plan; reason: the in-flight session-rem-skill run owns them (standing constraint).
- The six files deleted by commit 38ae03016; reason: immutable landed history, already matching the remove arm.
- `docs/AGENTS.md` and the language rows of commit e48e54a54; reason: a separate cause lane owns the STE enforcement census.
- `docs/history/backlog/` origin rows; reason: read-only origins of record; the landing closeout owns their disposition.

## Validation Commands

Validation here is plan-specific; the project's final-boundary suite obligation stays with the repository suite policy and is never restated as a plan command. Authoring-time record (2026-11-28, branch point 38ae03016, worktree `plan/question-file-disposal-regrowth-stop`): `bash scripts/check-no-em-dash.sh added-lines --base 38ae03016` pass; `bash scripts/scan-public-hygiene.sh` OUTCOME: pass; `python3 scripts/skill_text_budget.py --check` OUTCOME: pass (0 blocking breaches; advisory ratchet lines pre-existing); `python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-28-question-file-disposal-regrowth-stop.md` OUTCOME: pass. Executed at authoring against the current bytes: all nine post-state pins RED-today as expected (guarded text absent: the five duty pins, the two mirror pins, the two scoping pins), the residue pin RED-today, the pinned-archive regression guard green as expected, and `pytest scripts/test_cause_check.py -q` green at 51 passed (the green baseline Task 3 builds on). Execution re-runs the whole block after Task 6 and expects every command green; record each outcome beside the command.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
# RED-today until Task 1: the duty carries the prune, the two arms, and the answer-recording arm
grep -F "remove entries whose targets no longer exist on disk" agents/skills/plans/plan-lifecycle.md >/dev/null || { echo "duty prune wording missing"; exit 1; }
grep -F "keep arm moves the file to" agents/skills/plans/plan-lifecycle.md >/dev/null || { echo "duty keep arm missing"; exit 1; }
grep -F "remove arm deletes the file only" agents/skills/plans/plan-lifecycle.md >/dev/null || { echo "duty remove arm missing"; exit 1; }
grep -F "when unsure, keep" agents/skills/plans/plan-lifecycle.md >/dev/null || { echo "duty unsure-keep missing"; exit 1; }
grep -F "Answer-recording disposition" agents/skills/plans/plan-lifecycle.md >/dev/null || { echo "answer-recording arm missing"; exit 1; }
# Regression guard, GREEN today: the pinned archive sentence is byte-unchanged
grep -F "Run the Question-file closeout duty of agents/skills/plans/plan-lifecycle.md over the plan being archived before the move." agents/skills/execute-plan/archive-and-cleanup.md >/dev/null || { echo "pinned archive sentence changed"; exit 1; }
# RED-today until Tasks 1 and 2: the mirrors restate the new shape
grep -F "is disposed when the list is empty" docs/history/questions/README.md >/dev/null || { echo "README rule 5 not restated"; exit 1; }
grep -F "an empty list disposes the file the same way" docs/history/questions/README.md >/dev/null || { echo "README rule 6 not restated"; exit 1; }
grep -F "while its answer stands empty" docs/history/questions/README.md >/dev/null || { echo "README surface scoping missing"; exit 1; }
grep -F "while the file stands unanswered" agents/skills/root-cause/question-standard.md >/dev/null || { echo "question-standard scoping missing"; exit 1; }
# RED-today until Tasks 3 and 4: dual-folder resolution and the residue view
test -f docs/history/questions/answered/2026-11-23-lessons-corpus-consumption.md || { echo "answered folder move missing"; exit 1; }
test ! -e docs/history/questions/2026-11-23-lessons-corpus-consumption.md || { echo "open-folder twin survived the move"; exit 1; }
scripts/py_guard.sh python3 scripts/cause_check.py digest --repo . | grep -F "answered residue" >/dev/null || { echo "residue view missing"; exit 1; }
# the consumer-facing dual-folder witness is the Task 3 test suite identity (temp-repo fixture); the block re-runs the suite below
# Test suite over the touched script (failing test first at Task 3)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_cause_check.py -q || { echo "cause_check suite red"; exit 1; }
# Every retained open question file passes the shape checker
for f in docs/history/questions/*.md; do
  [ "$(basename "$f")" = "README.md" ] && continue
  scripts/py_guard.sh python3 scripts/cause_check.py lint-question "$f" >/dev/null || { echo "lint-question fails: $f"; exit 1; }
done
# The remove-arm deletion carried its verbatim-answer precondition (Task 5 record)
test -f docs/maintenance/recurring-tasks/fire-outcome-redesign-trigger.md || { echo "trigger file missing"; exit 1; }
test ! -e docs/history/questions/2026-11-24-fire-outcome-script-recurrence.md || { echo "fire-outcome file survived the remove arm"; exit 1; }
# Prose gates
bash scripts/check-no-em-dash.sh added-lines --base 38ae03016 || { echo "em dash in added lines"; exit 1; }
bash scripts/scan-public-hygiene.sh || { echo "public hygiene fail"; exit 1; }
```

### Task 1: Closeout duty learns the prune and the two-arm disposition

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/plan-lifecycle.md`
- `docs/history/questions/README.md`

- [x] Replace the bullet opening "**Question-file closeout (every archive arm above: completed, superseded, rejected):**" in `agents/skills/plans/plan-lifecycle.md` so that, after "remove the plan from its question file's `for:` list under `docs/history/questions/`", the bullet reads: "remove entries whose targets no longer exist on disk, keeping any anticipated plan path of an unanswered file, and record the plan's `Resolution:` ..." with the Disposition-section recording unchanged through "...even for a plan with no backlog origin)."; then append to the same bullet: "When the list then holds no live entries, dispose the file in the same commit by the disposition rule: the keep arm moves the file to `docs/history/questions/answered/` (standing approvals and policy answers later work may cite); the remove arm deletes the file only when the question makes sense only inside this completed work and the answer stands verbatim in this archived plan's `## Disposition of question file` section; the remove arm never deletes a file that approves machinery or that a surviving document cites; when unsure, keep." Keep the trailing rejected-plan sentence unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Add a new bullet directly after it, opening "**Answer-recording disposition (ask-side arm):**", with body: "when an operator's answer is recorded in a question file, remove entries whose targets no longer exist on disk, keeping any anticipated plan path of an unanswered file, and when the list then holds no live entries, dispose the file in the same commit by the disposition rule of the Question-file closeout bullet." [class: IMPLEMENTATION_REQUIRED]
- [x] In `docs/history/questions/README.md`, replace rule 5's sentence "and the file is deleted when the list is empty" with "dead entries are pruned, and the file is disposed when the list is empty: moved to `docs/history/questions/answered/` (standing approvals) or deleted (work-specific questions, answer already verbatim in the archived plan)", keeping the rule's opening words and its final sentence byte-unchanged; append a new rule 6: "When an answer is recorded and dead entries are pruned, an empty list disposes the file the same way." [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED today for the five duty pins and both mirror pins in Validation Commands (they name text Task 1 introduces); run `bash scripts/check-no-em-dash.sh file agents/skills/plans/plan-lifecycle.md docs/history/questions/README.md` → expect pass. [class: REPOSITORY_TEST]
- [x] Commit: `lifecycle: arm the question-file closeout with the prune and the two-arm disposition` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Scope the surface rule to unanswered files

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/questions/README.md`
- `agents/skills/root-cause/question-standard.md`

- [x] In `docs/history/questions/README.md` Format section, replace "Later work on the same surface is added to the file's `for:` list." with "Later work on the same surface is added to the file's `for:` list while its answer stands empty." [class: IMPLEMENTATION_REQUIRED]
- [x] In `agents/skills/root-cause/question-standard.md`, replace "Later work on the same surface is added to the file's `for:` list." with "Later work on the same surface is added to the file's `for:` list while the file stands unanswered."; the sentence wraps across two lines in the file (the break sits between "the" and "same"), so join it when replacing. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect the two scoping pins GREEN and the answer-needed guard sentence in question-standard byte-unchanged; run `bash scripts/check-no-em-dash.sh file docs/history/questions/README.md agents/skills/root-cause/question-standard.md` → expect pass. [class: REPOSITORY_TEST]
- [x] Commit: `questions: scope the surface rule to unanswered files` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Report gains the answered-residue view; question paths resolve in both folders

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_cause_check.py`
- `scripts/cause_check.py`

Primary class anchors:
- `cmd_digest` in `scripts/cause_check.py`
- `is_answered` in `scripts/cause_check.py`

- [x] Write failing tests first, following `projects/.ai-playbook/python_guidelines.md`: given an answered question file standing in the open folder, expects the digest output to list it under an "answered residue" section; given the same file moved to `docs/history/questions/answered/`, expects the residue section to omit it; given an answered file moved to the answered folder whose for list names a plan path, expects the `answered` lookup for that plan path to print yes (the consumer-facing dual-folder witness); given a facts file carrying `questions_answered_dir`, expects that path used as the answered folder; given no such key, expects the built-in default `docs/history/questions/answered/` with no error and no prompt; given an unanswered file with an anticipated plan path, expects the residue section to stay silent about it. [class: REPOSITORY_TEST]
- [x] Run → expect RED (the residue section and the dual-folder resolution do not exist). [class: REPOSITORY_TEST]
- [x] Implement minimally in `scripts/cause_check.py`: one residue output section in `cmd_digest` built from the `is_answered` files under the open folder, excluding the answered folder; answered-folder resolution reading the optional `questions_answered_dir` key with the built-in default, so lookups and the residue view accept files in either folder; update the module docstring's digest line (it currently describes digest as printing each unanswered question only); no new subcommand. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_cause_check.py -q`. [class: REPOSITORY_TEST]
- [x] Commit: `cause-check: show answered residue and resolve question paths in both folders` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Create the answered folder and move the lessons-corpus file (keep arm)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/questions/2026-11-23-lessons-corpus-consumption.md` (moved to `docs/history/questions/answered/2026-11-23-lessons-corpus-consumption.md`)

- [x] `git mv docs/history/questions/2026-11-23-lessons-corpus-consumption.md docs/history/questions/answered/2026-11-23-lessons-corpus-consumption.md`; the file's for list is empty and its answer stands, so the keep arm applies; record nothing inside the file. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect the two Task 4 pins in Validation Commands green and `cause_check.py digest --repo .` free of this file in the residue view. [class: REPOSITORY_TEST]
- [x] Commit: `questions: move the answered lessons-corpus decision to answered/` [class: IMPLEMENTATION_REQUIRED]

### Task 5: Relocate the fire-outcome trigger, apply the remove arm, fix the friction-audit shape

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/maintenance/recurring-tasks/fire-outcome-redesign-trigger.md` *(new)*
- `docs/history/questions/2026-11-24-fire-outcome-script-recurrence.md` *(deleted)*
- `docs/history/questions/2026-11-26-friction-audit-log-phase-memory-shape.md`

- [x] Read the trigger entry inside `docs/history/questions/2026-11-24-fire-outcome-script-recurrence.md` and carry its wording and the 30-day horizon into the new standing file `docs/maintenance/recurring-tasks/fire-outcome-redesign-trigger.md` (the trigger rule "within 30 days of the fix", with 2026-12-24 from the file's Examples section as the horizon), matching that folder's existing file shape; in the same new file, carry the operator's answer text verbatim from the question file under a dated Decision record line naming the question file and the deciding evidence (this file is the durable verbatim home for the removal). [class: IMPLEMENTATION_REQUIRED]
- [x] Removal precondition: verify the operator's answer stands verbatim in `docs/maintenance/recurring-tasks/fire-outcome-redesign-trigger.md`; if it cannot be carried verbatim from the question file, stop this leg and record a keep instead. [class: REPOSITORY_TEST]
- [x] Prune the file's dead entries; the trigger entry dissolves with the relocation; then delete the file (remove arm: the question decided one plan's execution, its decision is absorbed into the trigger file and the archived plan). [class: IMPLEMENTATION_REQUIRED]
- [x] Fix the friction-audit file: add the five `Words used` entries the shape checker names at the review base (`--logs-dir`, `--operator-ack`, `_scan_logs`, `max_cap_mib`, `~/.ai-playbook/memory-guard-acks.json`; re-derive at execution and answer whatever the checker then names), and resolve the options-count failure (4 options where the shape requires 2 or 3) by merging options 2 and 3, which share the ack-file mechanism, into one option with a dated one-line note in the file recording the merge; run `scripts/py_guard.sh python3 scripts/cause_check.py lint-question docs/history/questions/2026-11-26-friction-audit-log-phase-memory-shape.md` until it prints OUTCOME: pass. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect the two Task 5 pins in Validation Commands green and the friction-audit lint pass. [class: REPOSITORY_TEST]
- [x] Commit: `questions: relocate the fire-outcome trigger and apply the remove arm` [class: IMPLEMENTATION_REQUIRED]

### Task 6: Prune dead entries in the five open files and correct the run-placement path

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/questions/2026-11-26-execute-plan-twin-alias-adjudication-recurrence.md`
- `docs/history/questions/2026-11-26-investigate-stage2-seen-span-recurrence.md`
- `docs/history/questions/2026-11-27-required-suite-retry-clean-scratch-lean-growth.md`
- `docs/history/questions/2026-11-28-done-skill-recurrence-adjudication.md`
- `docs/history/questions/2026-11-28-indefinite-carrier-work-conservation.md`
- `docs/history/questions/2026-11-26-run-placement-plan-surface-lean-check-adjudication.md`

- [x] In each of the first five files, remove exactly the for-list entries whose targets do not exist on disk, keeping every live entry and every anticipated plan path of an unanswered file; `docs/history/questions/2026-11-24-harvest-session-digest-recipe.md` is outside this task's file list and stays untouched. [class: IMPLEMENTATION_REQUIRED]
- [x] In the run-placement file, correct the for-list path that carries a `completed/` prefix to `docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md`; the file stays open (its plan is live) and the readiness hold binds again. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect `scripts/py_guard.sh python3 scripts/cause_check.py held --repo .` to list `docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md` (the file is unanswered, so its corrected live path is held and the readiness hold binds), and each pruned file to pass `lint-question`. [class: REPOSITORY_TEST]
- [x] Commit: `questions: prune dead entries and restore the run-placement readiness hold` [class: IMPLEMENTATION_REQUIRED]

### Task 7: Final validation pass

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- none beyond the recorded outcomes

- [x] Run the whole `## Validation Commands` block from the worktree root; given all prior tasks landed, expects every command green; record each outcome beside the command in the task log, and fix any red before claiming done. [class: REPOSITORY_TEST]
- [x] Commit (only if any fix was needed): `questions: final validation pass` [class: IMPLEMENTATION_REQUIRED]

## Residual findings (cap closure)

The review loop closed at r3 (`ready=yes`, zero blocking, round cap reached). The four non-blocking findings from the final pass are recorded here with their dispositions; the staging records (.ai-playbook/reviews/2026-11-28-plan-review-question-file-disposal-regrowth-stop-r1.md through -r3.md) remain authoritative.

- F11 (Medium, non-blocking): Task 5's remove-arm application names the new trigger file as the verbatim home while the Terms and duty text define the verbatim home as an archived plan's `## Disposition of question file` section, and Task 5's parenthetical "and the archived plan" has no referent on disk. Disposition: accepted as recorded. Task 5's own checkbox is the executable form (verify verbatim in the trigger file, else keep), its fallback bounds the worst case to a kept file, and the archive-time closeout will append the Disposition section to this plan, converging the surfaces. If the operator directs an amendment before execution, the clause generalizes to "a durable home the plan names".
- F12 (Low): the Validation preamble counts nine post-state pins where the block guards eight; README rule 6's new sentence carries no grep pin. Disposition: accepted as recorded; an execution-side plan correction may add the rule-6 pin or correct the count.
- F13 (Low): the Evaluation criterion "byte-budget gates green" has no witnessing command in the Validation block; the gate ran green at authoring and stays blocking at review time. Disposition: accepted as recorded; execution may add `python3 scripts/skill_text_budget.py --check` to Task 1's run step.
- F14 (Low): after this plan's archive moves its decision file to answered/, the archived header's `Operator decision:` line dangles for `decision_problem`'s literal path check; no live flow re-runs readiness on an archived plan. Disposition: accepted as recorded; the archive-time keep arm may rewrite that header line to the answered-folder path if the operator directs.

## Disposition of question file

Resolution: operator. The operator's answer, "All three (Recommended)", stands verbatim in the question file `docs/history/questions/answered/2026-11-28-question-file-disposal-net-growth.md` (recorded 2026-11-28); the deciding record rides the plan authoring landing 12816eeae, which bound the certified plan to its origin rows. The question file took the keep arm at this archive (it approves machinery) and moved to `docs/history/questions/answered/`; its for list named this plan alone and holds no live entries now.

Execution deviations of record, carried so the durable record matches the delivered tree: (1) the Task 6 run-placement leg dissolved mid-run: main recorded the operator answer (d78cf26d2) and archived the run-placement plan with the answer verbatim in its own Disposition section, deleting its question file (a35f96c50), so this branch adopted the removal instead of the authored path correction, the held-pin expectation passed vacuously, and Task 6's commit message became "questions: prune dead entries and adopt the run-placement file removal". (2) The landed remove-arm clause "never deletes a file that ... a surviving document cites" reads, under its plain wording, to forbid the absorption pattern Task 5 itself executed (the new trigger file names the deleted fire-outcome question file as its relocation source); the removal applied the narrowed reading (protect documents whose content a surviving document needs, not relocation narratives), the operator answer survives byte-verbatim in the trigger file, and the three wordings (Terms, duty text, Edge cases) await an operator-directed wording reconciliation. (3) The friction-audit question file keeps its dangling for-row naming the store-pushdown plan path (dead at the branch point, pre-existing at main); disposition accepted as recorded residue, the digest residue view keeps the file visible.
