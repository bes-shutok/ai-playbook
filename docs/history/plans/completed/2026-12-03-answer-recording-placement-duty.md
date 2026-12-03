# Plan: Answer recording lands with its disposal

Backlog origin: docs/history/backlog/2026-12-03-answer-disposal-landed-without-recording.md
Driving force: efficiency
Surface: agents/skills/answer/SKILL.md, docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/answer/SKILL.md:31, 372136ca4, f8ec761bf
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-answer-recording-placement-duty-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (14014bcd5b7945cc3ccc1fe63cb899d8cf6e75f7)

## Terms

- Answer flow: the operator-question flow this repository runs through `agents/skills/root-cause/` (intake) and `agents/skills/answer/` (present, record, adjudicate, dispose).
- Recording: the answer flow's write of the operator's reply into a question file's `answer:` field.
- Disposal: the landing that moves a served question file to `docs/history/questions/answered/` and deletes its consumed origins.
- Split state: a disposal landed from a worktree branch while its recording stayed an uncommitted primary-checkout edit.
- Served file: a question file whose `for:` list is fully satisfied (the answer skill's Stage 4 test).
- Task branch: the run's own branch under the Project worktree policy (`agents/skills/execute-plan/worktree-first.md`).
- Primary checkout: the repository root checkout.
- Answered residue: an answered-marked question file standing in the open questions folder, as reported by `scripts/cause_check.py digest`.
- Revert-set classifier: `scripts/revert_set_classifier.py`, which reads a checkout's uncommitted edits and classifies each path as reversal damage or foreign, read-only, before any restore decision.

## Why

A disposal can land while the recording it serves is still an uncommitted edit in the primary checkout. The landed file then keeps an empty `answer:` field while the operator's words exist only as working-tree bytes (witnessed 2026-12-03: commit 372136ca4 landed the disposal, the reply never landed). Stage 2 of the answer skill names no placement duty, so the split state is a predictable output of the normal flow.

## Gist & Examples

TLDR: Stage 2 of the answer flow names where the recording lands, and the witnessed stranded answer is repaired, for efficiency.

Before: commit 372136ca4 moved `docs/history/questions/2026-12-03-panel-reviewed-landing-red-suite.md` to `answered/` while its landed blob still read `answer: ""` (witnessed with `git show`). The operator's reply `answer: "ok"` sat as an uncommitted primary-checkout edit and never landed. `scripts/cause_check.py digest` reports answered residue only for answered files standing in the open folder, so it could not surface the empty answer.

After: the recording is written on the run's own task branch and lands before or with the disposal that serves it. The landed blob carries the operator's words, and the primary checkout reads clean for the path after the merge.

## Outcome

The answer flow can no longer land a disposal whose recording it left uncommitted.

- The witnessed file `docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md` carries `answer: "ok"` at HEAD, and the primary checkout reads clean for that path after the landing.
- Stage 2 of `agents/skills/answer/SKILL.md` states the placement duty in one sentence, so the split state cannot re-form by default.
- No machinery is added: the fix is one data repair and one prose duty sentence.

Gate delta: one prose-only duty sentence added to Stage 2, priced by the witnessed completed integrity failure (372136ca4 landed the disposal with an empty answer while the recording stayed uncommitted); no gate, validator, fence, protocol layer, or state field is added and none is removed.

Follow-up disposition rule: no follow-up leads are anticipated. The rejected validator alternative stays rejected with its evidence in the origin row; a recurrence of the split state after this fix routes through the normal investigate flow as new evidence, never as a revival of this plan.

## Assumptions

- assume Task 1 carries the primary checkout's current working-tree bytes of the answered file; basis: the revert-set classifier read the edit as foreign, and the origin row witnesses the reply verbatim as `answer: "ok"` (2026-12-03).
- assume the Task 2 sentence sits in Stage 2 beside the existing recording paragraph; basis: Stage 2 owns the recording step (`agents/skills/answer/SKILL.md:27`-`:33`).
- assume `agents/skills/plans/plan-lifecycle.md` needs no edit; basis: the investigate run's T4 answer (both arms inside the origin's scope) and the rejected validator alternative keep the fix at Stage 2.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: after Task 1, `git show HEAD:docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md` carries `answer: "ok"`, and `git status --porcelain` in the primary checkout is empty for that path. The digest command stays in Validation Commands as the general no-standing-residue sanity gate only; it cannot report on a file already under `answered/`.
- simplicity: Task 2 adds one sentence and no machinery; `python3 scripts/skill_text_budget.py --check` exits 0.
- maintainability: the placement duty reads at the step it governs (Stage 2), and its wording stays correct under both placements the Project worktree policy allows.

**Done when:**
- The landed blob of the answered file carries `answer: "ok"`, and the primary checkout is clean for that path.
- Stage 2 carries the one-sentence placement duty: record on the run's own task branch, land the recording before or with the disposal that serves it, never leave it as uncommitted primary-checkout bytes.
- `bash scripts/check-no-em-dash.sh file <touched paths>`, `bash scripts/scan-public-hygiene.sh`, `python3 scripts/skill_text_budget.py --check`, and `python3 scripts/check_sentence_length.py docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md` all exit 0.

**Ship when:**
- none (repository-local work).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/answer/SKILL.md` (Task 2)
- `docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md` (Task 1)

**Tests:**
- none; the plan adds no test or harness surface.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** both explicit must-fix paths are documentation surfaces; the plan changes no production code.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/plan-lifecycle.md`; reason: the disposal mechanics owner stays unchanged by design (investigate T4: both arms inside the origin's scope).
- `agents/skills/root-cause/question-standard.md`; reason: the intake side of the question flow is untouched by this plan.

## Validation Commands

```bash
python3 scripts/plan_readiness.py docs/history/plans/2026-12-03-answer-recording-placement-duty.md
bash scripts/check-no-em-dash.sh file docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md agents/skills/answer/SKILL.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
python3 scripts/check_sentence_length.py docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md
python3 scripts/cause_check.py digest --repo .
```

### Task 1: Land the witnessed recording (instance repair)

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md`

- [x] Carry the primary checkout's working-tree bytes of the answered file onto the run's task branch and commit them verbatim there [class: IMPLEMENTATION_REQUIRED]
- [x] After the carry commit, restore the answered file in the primary checkout to HEAD with `git restore docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md` run in the primary checkout. The working-tree bytes are already rescued verbatim by the carry commit; without this restore the landing's ff-only merge refuses the dirty path and `land_squash.sh` stops with "primary checkout has uncommitted changes" [class: IMPLEMENTATION_REQUIRED]
- [x] Land the task branch with `bash scripts/land_squash.sh land <task-branch> --test-cmd <the run's required test command> --base main` [class: IMPLEMENTATION_REQUIRED]
- [x] Verify the landed blob discriminates the fix: given `git show HEAD:docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md | grep -F 'answer: "ok"'` after the landing, expects exit 0 [class: REPOSITORY_TEST]
- [x] Verify the primary checkout reads clean: given `git status --porcelain -- docs/history/questions/answered/2026-12-03-panel-reviewed-landing-red-suite.md` in the primary checkout after the landing, expects empty output [class: REPOSITORY_TEST]

### Task 2: Add the placement sentence to Stage 2 (skill-text arm)

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `agents/skills/answer/SKILL.md`

- [x] Add one placement sentence to Stage 2 of `agents/skills/answer/SKILL.md` that says three things: record on the run's own task branch; land the recording before or with the disposal that serves it; never leave it as uncommitted bytes in the primary checkout [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the addition inside the file's byte cap and pay any growth the skill text anti-growth rules order in the same change: given `python3 scripts/skill_text_budget.py --check`, expects exit 0 [class: REPOSITORY_TEST]
- [x] Run the text gates over Task 2's touched surface: given `bash scripts/check-no-em-dash.sh file agents/skills/answer/SKILL.md` and `bash scripts/scan-public-hygiene.sh`, expects exit 0 from each. The sentence-length gate runs over the answered question file per Done when and is not run over the skill file here, whose pre-existing prose already holds sentences over the gate's 25-word cap [class: REPOSITORY_TEST]
- [x] Commit: `fix: anchor answer recording to the run's own landing path`
- [x] Land the task branch with `bash scripts/land_squash.sh land <task-branch> --test-cmd <the run's required test command> --base main`, the same command Task 1 runs, so the sentence this task adds lands on `main` and the task visibly satisfies the duty it writes [class: IMPLEMENTATION_REQUIRED]
