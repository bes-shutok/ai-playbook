# Plan: Review-panel dispatch reaches its coverage deliberately

Backlog origin: docs/history/backlog/2026-12-03-review-panel-subagent-dispatch-primitive-failure.md
Driving force: code-quality
Surface: agents/skills/review-plan/SKILL.md, docs/history/questions/ (the Task 2 question file when written)
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-review-panel-subagent-dispatch-primitive-failure.md, agents/skills/review-plan/SKILL.md:53
Lean claim: no machinery; at most one runtime-conditional dispatch sentence plus one bounded probe task; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-review-panel-dispatch-primitive-diagnosis-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1h total, largest task 0.5h
Executed: yes (91bed221a841c14cd17d4a86ebeda749f793cb75)

## Terms

- Dispatch primitive: the shell CLI invocation a review panel uses to launch a worker session when no in-session dispatch tool exists.
- Agent-suppliable invocation: a launch form whose model-selection argument or override lives in configuration agents may edit.
- Runtime-conditional sentence: one sentence in Step 2 naming the in-session lens pass as the deliberate primary path while records carry degraded coverage until an answer records a working invocation; the records are the condition's evaluation source at panel time (no probing), and the answered question file is the post-repair recovery signal.
- Degraded coverage: one reviewer running every panel lens in-session, recorded as such in the review record's Metadata.
- Dead-leg launch: a worker launch attempt that fails at session start and produces no review coverage.

## Why

The review-panel dispatch step assumes the headless primitive starts a worker session. On the witnessed runtime the primitive fails at session start with a model-selection prompt on every attempt, including a trivial-prompt retry, so every panel pays two failed launches and retries before falling back to in-session lenses recorded as degraded coverage. The step text names the fallback but not when it is the deliberate path, so the dead-leg burn is a predictable output of the normal flow.

## Gist & Examples

TLDR: The dispatch step names the in-session lens pass as its deliberate path when the primitive fails at session start, and the primitive's session-start contract is probed once, for correctness.

Before: r1 of the answer-recording placement plan review lost both worker launches to the same session-start model-selection prompt and recorded both workers failed with degraded single-reviewer coverage; every attempt, including the trivial-prompt probe, failed at the same session-start prompt (record: three attempts total, 2 launches, 0 successful).

After: Task 1 settles whether a working agent-suppliable invocation exists. When none does, Step 2 carries one runtime-conditional sentence so the in-session lens pass is the deliberate primary path on such runtimes, and the operator question names the configuration touch; when one does, Step 2 records the invocation so panels launch workers again.

## Outcome

A runtime whose dispatch primitive fails at session start reaches its review coverage without dead-leg launch burn.

- Step 2 of `agents/skills/review-plan/SKILL.md` names the deliberate path per runtime condition in at most one added sentence.
- The probe verdict (invocation found, with its exact form, or none found) is recorded in the run log.
- When the primitive stays broken, the operator question file names the exact configuration touch, lists the origin row in its `for:` list, and passes the root-cause skill's lint.
- No machinery is added: the fix is one prose sentence, one probe, and optionally one question file.

Gate delta: at most one prose-only runtime-conditional sentence added to the Step 2 launch paragraph, priced by the witnessed completed coverage failure (both r1 workers lost to the same session-start prompt); no gate, validator, fence, protocol layer, or state field is added and none is removed. The capability-detector alternative stays rejected with its evidence in the origin row's entry.

Follow-up disposition rule: no follow-up leads are anticipated. A recurrence of dead-leg burn after this fix routes through the normal investigate flow as new evidence, never as a revival of this plan.

## Assumptions

- assume the probe's control is a trivial-prompt retry; basis: the r1 witness's trivial-prompt probe also failed at the same session-start prompt (record: three attempts total, 2 launches, 0 successful).
- assume the rejected alternatives stay rejected (global drop of worker dispatch, capability-detector gate); basis: the entry's evidence-cited dispositions.
- assume one sentence suffices for the runtime-conditional arm; basis: the step already records the degraded-coverage duty (`agents/skills/review-plan/SKILL.md:53`); the sentence only names which path is deliberate and the records its condition reads.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: after Task 2, `grep -c "deliberate primary path" agents/skills/review-plan/SKILL.md` returns 1 when the runtime-conditional arm ran, and the probe verdict with per-attempt outcomes is recorded in the run log verbatim.
- simplicity: at most one sentence is added to the skill file and no machinery; `python3 scripts/skill_text_budget.py --check` exits 0.
- maintainability: the sentence reads at the step it governs (Step 2), and the question file, when written, names the exact configuration key the primitive needs.

**Done when:**
- Step 2 carries the runtime-conditional or invocation sentence, and the probe verdict is recorded.
- When the primitive stays broken: the operator question file exists, lists the origin row in its `for:` list, and passes the root-cause skill's lint.
- `bash scripts/check-no-em-dash.sh file <touched paths>`, `bash scripts/scan-public-hygiene.sh`, and `python3 scripts/skill_text_budget.py --check` all exit 0; the sentence-length discriminator holds: `python3 scripts/check_sentence_length.py agents/skills/review-plan/SKILL.md` before and after the edit reports equal per-file summary counts of sentences over 20 and over 25 words (whole-file exit 1 is the recorded exclusion: 12 sentences over 25 words are pre-existing at the authoring tip and out of this plan's scope), and the new question file, when written, exits 0 whole-file.

**Ship when:**
- none (repository-local work).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/review-plan/SKILL.md` (Task 2)

**Tests:**
- none; the plan adds no test or harness surface.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** the must-fix skill file and the Task 2 question file are documentation surfaces; the plan changes no production code beyond that skill file.

**Out of scope; reject unless plan-related:**
- `agents/skills/review-agents/` catalogs; reason: the lens catalogs are untouched by both arms.
- `agents/skills/maintenance/` modules; reason: the loop's dispatch machinery is not this defect's surface.

## Validation Commands

```bash
python3 scripts/plan_readiness.py docs/history/plans/2026-12-03-review-panel-dispatch-primitive-diagnosis.md
bash scripts/check-no-em-dash.sh file agents/skills/review-plan/SKILL.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
python3 scripts/check_sentence_length.py agents/skills/review-plan/SKILL.md  # discriminator only: whole-file exit 1 with 12 pre-existing over-25 sentences is the recorded baseline; the added text must not raise the summary counts
```

### Task 1: Probe the headless primitive's session-start contract

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- none (the probe writes its verdict to the run log only)

- [x] Attempt a trivial-prompt worker launch with the headless invocation witnessed in the origin row (`zcode --prompt`) and record the outcome verbatim [class: IMPLEMENTATION_REQUIRED]
- [x] When the CLI's own help names a model-selection argument or environment override, attempt the launch with it and record the outcome verbatim; when the help names none, record that none is documented [class: IMPLEMENTATION_REQUIRED]
- [x] Record the verdict: either a working agent-suppliable invocation exists and a trivial-prompt launch with it succeeds (quote the exact form), or no working agent-suppliable invocation exists; when the help names a candidate that still fails at session start, quote the candidate with its recorded failure [class: REPOSITORY_TEST]

### Task 2: Land the deliberate-path outcome (skill-text arm)

Context surface: the plan's Terms, this task, and `## Standing constraints` (none declared).

Files:
- `agents/skills/review-plan/SKILL.md`
- `docs/history/questions/` (the question file when the primitive stays broken)

- [x] When no working agent-suppliable invocation exists, fold one runtime-conditional sentence into the existing Step 2 launch paragraph line so the file's line count is unchanged (the lean claim's harness non-test lines <= 0 is enforced against the real diff at landing): While records carry degraded coverage until an answer records a working invocation, lenses run in-session as the deliberate primary path; the sentence lands capitalized as its own sentence at the join (the splitter's break rule needs terminator, whitespace, and a capital; a lowercase paste merges with the paragraph's final sentence into one 25-word sentence and fails the discriminator), is word-counted at 20 words (verified live: no sentence-length evidence line, so the discriminator's counts stay equal), and the step's existing text keeps the degraded-coverage recording duty [class: IMPLEMENTATION_REQUIRED]
- [x] When a working agent-suppliable invocation exists, record that invocation in the Step 2 launch paragraph instead, folded into the existing paragraph line so the file's line count is unchanged and the new sentence stays within 20 words, capitalized at the join (the discriminator's counts must stay equal; a longer recorded form splits or shortens), so panels launch workers on this runtime [class: IMPLEMENTATION_REQUIRED]
- [x] When the primitive stays broken, write the operator question file naming the exact configuration touch, add the origin row to its `for:` list, and lint it per the root-cause skill [class: IMPLEMENTATION_REQUIRED]
- [x] Keep the addition inside the file's byte cap and pay any growth the skill text anti-growth rules order in the same change: given `python3 scripts/skill_text_budget.py --check`, expects exit 0 [class: REPOSITORY_TEST]
- [x] Run the text gates over the touched surfaces: given `bash scripts/check-no-em-dash.sh file <touched paths>` and `bash scripts/scan-public-hygiene.sh`, expects exit 0 from each; the sentence-length discriminator: given `python3 scripts/check_sentence_length.py agents/skills/review-plan/SKILL.md` run before and after the edit, expects equal per-file summary counts of sentences over 20 and over 25 words (whole-file exit 1 is the recorded exclusion; fixing the 12 pre-existing over-25 sentences is a separate decision), and the new question file, when written, expects exit 0 whole-file [class: REPOSITORY_TEST]
- [x] Commit: `fix: name the review-panel dispatch path that reaches coverage on a broken primitive`

## Disposition of question file

- `Resolution: lean`.
- No operator answer yet: the operator question file `docs/history/questions/2026-12-03-review-panel-headless-model-selection.md` stands OPEN with `answer: ""` awaiting the operator's decision; the Step 2 runtime-conditional sentence keys its recovery on that answer, so the file is deliberately kept (the keep arm's default; the remove arm refuses for lack of a recorded answer).
- Question-file closeout edits in this same archive commit: the plan entry in `for:` re-pointed to this archived path; the origin-row entry removed (its target file is deleted in the same landing; the row's story lives in the question body).
- Deciding commit: the landing commit of this archive (squash landing of exec/review-panel-dispatch-primitive-diagnosis-t1).
