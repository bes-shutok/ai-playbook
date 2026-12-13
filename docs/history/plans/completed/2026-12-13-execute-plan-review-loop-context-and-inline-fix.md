# Plan: Give the Task Review Its Governing Doc and the Address Step Its Inline Arm

Backlog origins (scope of record):
- `docs/history/backlog/2026-12-13-intermediate-review-lacks-governing-doc-and-origin-row.md`
- `docs/history/backlog/2026-12-13-address-step-has-no-inline-arm-for-small-prose-fixes.md`
Driving force: code-quality
Surface: agents/skills/execute-plan/implementation-loop.md, agents/skills/execute-plan/subagent-prompts.md, agents/skills/execute-plan/phase-3-review.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Plan review record: `.ai-playbook/reviews/2026-12-13-plan-review-execute-plan-review-loop-context-and-inline-fix-r*.md`
Execution budget: 1h total, largest task 0.5h
Executed: yes (848d45c76)

## Terms

- Intermediate review: the review of one task before its boundary commit (Step 1.2b of the execute-plan skill).
- Changed context: the small set of inputs the intermediate review may read: the task's files, its diff, its section and fresh validation output.
- Governing doc: a file that defines a rule or header field that the task's diff edits; the review reads only the defining section of it.
- Origin rows: the backlog rows that the task closes or names, taken from the plan header's `Backlog origins` block or singular `Backlog origin:` line.
- Recurred: a finding whose root cause matches a finding that the previous round's Step 3.2 grouped as the same root cause.
- Address worker: the sub-agent that Step 3.3 launches to fix blocking findings.
- Carve-out cap: the 30 changed lines that Step 1.2b already allows for in-diff fixes in one task.
- Machinery: a gate, check, validator, receipt, seal, pin, ledger, or duty sentence (the `root-cause` skill's definition).

## Why

The task review judged one sentence without seeing the doc that defines it, so the fix changed three times, and Step 3.3 has no lawful path for a small fix, so a parent fixed inline and recorded a deviation.

## Gist & Examples

TLDR: Pass the origin row and the governing doc to the task review, and give Step 3.3 one bounded inline arm, code-quality because both gaps made one run redo and bend its own review steps.

Before: a task edited a plan-header field. The task review saw only the diff, advised a change that the format doc forbids, and Phase 3 reversed it. After: the review prompt carries the format doc and the origin row, so its first advice already agrees with them. Before: a three-line prose fix after a blocking finding had no rule, so it was applied inline and logged as a deviation. After: Step 3.3 lets the parent fix text the diff added, within the carve-out cap, and names the re-review that fix needs.

## Outcome

The two review steps of the execute-plan skill state what they read and what a parent may fix.

- A task that closes a backlog row or edits text another doc defines is reviewed with that row and that doc.
- A small in-diff fix after a blocking finding is a rule, with a stated bound and a stated re-review, not a deviation.
- No gate, script or check is added.

Gate delta: two small duty clause groups (about two sentences at Step 1.2b and about three at Step 3.3) and one template bullet; all are machinery under the `root-cause` definition. No refusal class, hard gate, fence, protocol layer, schema field, dispatch, re-review step or tally slot is added; removes nothing. Net text growth is checked by the skill text budget check.

Admission fields (AGENTS.md Machinery admission protocol): witness is the standing answer named in `Operator decision`, which authorizes small priced net growth after the admission tests; the two origin rows are the incident evidence from one run. Expected catch frequency: about one run in ten edits a rule that another doc defines, and about one in ten needs a small post-finding prose fix. False-positive cost: the review reads one extra doc section, and a parent-applied fix gets the fresh review that Step 3.4 already requires. Review date: 2027-01-31.

Follow-up disposition: none expected. A viable lead found while executing is filed as a backlog row with a ready prompt; a rejected lead is recorded in the archived plan's disposition with its evidence.

## Assumptions

- Both rows come from one execute-plan run and edit the review-loop text of the same skill; basis: the two origin rows and `agents/skills/execute-plan/implementation-loop.md` Step 1.2b.
- The narrow-drop plan that the investigate entry named is already archived (`docs/history/plans/completed/2026-12-12-narrow-drop-for-rule-backed-and-operator-facing-findings.md`), so Task 2 has no ordering constraint; basis: that file exists on the base branch and `agents/skills/execute-plan/phase-3-review.md` Step 3.3 is unchanged by it.
- Step 1.2b already has an in-diff carve-out for non-blocking findings with a 30-line cap, so Task 2 reuses that cap instead of inventing a second number; basis: `agents/skills/execute-plan/implementation-loop.md` line 112.
- Step 3.3 runs only when Step 3.2 leaves an unresolved blocking finding, so the inline arm has no entry point after a clear round. Step 3.5 sends every non-final Step 3.3 to a fresh Step 3.1 round, and at the cap it runs Step 3.3 and then one final pass; so an inline fix is always followed by a fresh review and no new re-review step is needed. After the final pass Step 3.5 writes remaining blocking findings into the exit report and does not run Step 3.3, so the arm does not apply there; basis: `agents/skills/execute-plan/phase-3-review.md` Step 3.3, Step 3.4 table and Step 3.5.
- An inline fix counts as the address pass for the Step 3.4 table and is never treated as a comment-only fix, so a fresh review always follows. `agent-logs.md` requires `review-r<R>-receiving-review.log.md` whenever Step 3.3 ran, and Step 3.4 launch validation stops the boundary when it is missing, so the parent writes that same log itself for an inline fix, as a terminal Pass block with `Status: success` that follows the Pass format and append rule; basis: `agents/skills/execute-plan/agent-logs.md` line 168 (`read the single parent-owned address log`) and its Pass format, and Step 3.4 launch validation. The Step 3.4 `<ADDRESS_LOG_PATH>` bullet gains `or the parent applied an inline fix`. The next round's fresh review is the check on the fix; no extra `Prior fix` listing is added. No `agent-logs.md` edit is needed.
- The cap in Step 1.2b is per task and covers non-blocking findings. The new arm is a separate arm for blocking findings that borrows only the number, summed per Phase 3 round across the branch diff; basis: `agents/skills/execute-plan/implementation-loop.md` line 112.
- Fix level differs by origin: Task 1 is cause, Task 2 is mechanism (the origin row says symptom; the rule gets the missing lawful arm). Both are machinery, so the plan resolves by the standing operator answer and not by a lean claim.
- `agents/skills/review-reconciliation/SKILL.md` does not define an inline-fix rule for Step 3.3, so there is no overlap to adjudicate; basis: a grep of that skill for the words inline and parent found no such rule.
- T1 fires (Seen is 17 across the two surfaces that the command scans, with the origin rows excluded) and T2 fires, because each task adds a duty sentence; basis: the `cause_check.py seen` command in Validation Commands and the Machinery definition in `agents/skills/root-cause/SKILL.md`. The separation between the finding author and the fixer stays, because the arm lets the parent apply only the change the finding itself proposes and a fresh review follows.
- No execute-plan pins test covers these two sentences or the worker template shape; basis: a grep of `scripts/` for the Step 3.3 and Changed-context wording found none, so validation is the budget check and per-file needles.
Decision points requiring a grill: none remain.

## Standing constraints

- Add no gate, script, check, ledger, field, dispatch or tally slot. The only template change is one bullet in the worker template's changed-context list; each other change is a short clause group at one site.
- Keep every skill file under its blocking byte cap (`scripts/skill_text_budget.py --check`); when a clause would exceed a cap, delete equivalent bytes in the same file.
- Reuse the carve-out cap of Step 1.2b by name; do not state a second number.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: each clause matches the rule it extends (Step 1.2b context rule, Step 1.2b carve-out, Step 3.3, Step 3.4 table).
- Simplicity: two short clause groups and one template bullet, no new surface.
- Maintainability: the clause names the same inputs that Phase 3 gives its design worker.

**Done when:**
- Step 1.2b names the origin rows and the governing doc section, and Step 3.3 names the inline arm.
- The skill text budget check, the em-dash scan and the public-hygiene scan pass.

**Ship when:**
- none.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/implementation-loop.md` (Task 1)
- `agents/skills/execute-plan/subagent-prompts.md` (Task 1)
- `agents/skills/execute-plan/phase-3-review.md` (Task 2)

**Tests:** none; this plan changes documentation only.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/` validators for either rule; a check for a rule the run bent for a three-line edit adds machinery with no second witness.
- Dropping the intermediate review for documentation-only tasks; the cited run's review found three real defects.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_harness_policy_contract.py scripts/test_skill_text_duplication.py scripts/test_execute_plan_referral_contract.py
scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
awk '/^### Step 1.2b/{f=1;next} /^### Step 1.3/{f=0} f' agents/skills/execute-plan/implementation-loop.md | grep -q 'governing doc'
awk '/^### Step 1.2b/{f=1;next} /^### Step 1.3/{f=0} f' agents/skills/execute-plan/implementation-loop.md | grep -qi 'origin rows'
grep -qi 'origin rows' agents/skills/execute-plan/subagent-prompts.md
awk '/^### Step 3.3/{f=1;next} /^### Step 3.4/{f=0} f' agents/skills/execute-plan/phase-3-review.md | grep -q 'may fix inline'
awk '/^### Step 3.3/{f=1;next} /^### Step 3.4/{f=0} f' agents/skills/execute-plan/phase-3-review.md | grep -q 'carve-out cap'
awk '/^### Step 3.3/{f=1;next} /^### Step 3.4/{f=0} f' agents/skills/execute-plan/phase-3-review.md | grep -q 'Status: success'
grep -q 'applied an inline fix' agents/skills/execute-plan/phase-3-review.md
# guard, GREEN before and after: no second number
! grep -qE '(30|thirty)[ -](changed[ -])?lines?' agents/skills/execute-plan/phase-3-review.md
scripts/py_guard.sh python3 scripts/cause_check.py seen --repo . --until 2026-12-13 --exclude docs/history/backlog/2026-12-13-intermediate-review-lacks-governing-doc-and-origin-row.md --exclude docs/history/backlog/2026-12-13-address-step-has-no-inline-arm-for-small-prose-fixes.md --exclude docs/history/plans/2026-12-13-execute-plan-review-loop-context-and-inline-fix.md agents/skills/execute-plan/implementation-loop.md agents/skills/execute-plan/phase-3-review.md
```

Byte headroom before the edits: `implementation-loop.md` 28902 of 37384, `phase-3-review.md` 16984 of 24405, `subagent-prompts.md` 33703 of 39742; if the budget check breaches, delete equivalent bytes in the same file.

### Task 1: Give the task review its governing doc section and origin rows

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/execute-plan/implementation-loop.md`
- `agents/skills/execute-plan/subagent-prompts.md`

- [x] In the "Changed context only" paragraph of Step 1.2b, add a short clause group: the changed context also holds the origin rows the task closes or names and, when the task's diff edits a rule or header field that another doc defines, that governing doc's defining section only; the parent passes those paths in the worker prompt, and a task with neither adds nothing. In the worker template of `subagent-prompts.md`, add one bullet to the "Changed context" list that names the origin rows and the governing doc section, or `none`, so the worker's rule to review only the changed context covers them. Witness: given a task that edits a plan-header field defined in `agents/skills/plans/plan-format.md` and closes a backlog row, the prompt lists that row and the defining section; given a task with neither, the bullet reads `none` and the review reads nothing more [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation commands and check that the template gains one bullet and nothing else [class: REPOSITORY_TEST]
- [x] Commit: `docs: give the task review its governing doc section and origin rows`

### Task 2: Give Step 3.3 one bounded inline arm

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/execute-plan/phase-3-review.md`

- [x] In Step 3.3, add one arm of about three sentences, worded as an exception to the sentence that says to launch one address-review worker: the parent may fix inline a blocking finding that it has verified as `receiving-review` requires, when the finding proposes a concrete change, the parent applies only that change to text the run's base-to-head diff added, the finding has not recurred, and the changed lines stay within the carve-out cap of Step 1.2b summed across the round; this is a separate arm from the non-blocking carve-out and borrows only its number. The inline fix counts as the address pass for Step 3.4 and is never treated as comment-only: the parent writes the round's `review-r<R>-receiving-review.log.md` itself as a terminal Pass block with `Status: success` that records the changed-line count, keeps `receiving-review` handling for every finding it does not fix, runs the plan's Validation Commands for the touched paths, and the next Step 3.1 is the fresh review (or the final pass at the cap); any other fix keeps the address worker. Add `or the parent applied an inline fix` to the Step 3.4 `<ADDRESS_LOG_PATH>` bullet. Witness: given a verified blocking finding whose proposed three-line change edits text the diff added, the parent applies it, writes the log, and the next round is a fresh review; given a finding that fails verification, proposes no concrete change, recurred, edits text the diff did not add, or needs lines above the cap, the address worker runs [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation commands and check that the arm adds no number and no `agent-logs.md` edit [class: REPOSITORY_TEST]
- [x] Commit: `docs: give the address step one bounded inline arm`

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-13-intermediate-review-lacks-governing-doc-and-origin-row.md`: fixed by Task 1 (Step 1.2b changed context now holds the origin rows and the governing doc's defining section; the worker template carries the `<ORIGIN_ROWS_AND_GOVERNING_DOC_SECTION>` placeholder, passed as file path plus section heading).
- `docs/history/backlog/2026-12-13-address-step-has-no-inline-arm-for-small-prose-fixes.md`: fixed by Task 2 (Step 3.3 gains one bounded inline arm under the Step 1.2b carve-out cap, counted per Phase 3 round, with a parent-written address log and a mandatory fresh review).
- Review round 1 had no blocking finding. It folded four prose edits (a failed inline validation reverts and hands the set to the address worker, the review record status update, "recurred" pointing to Step 3.2 Recurrence, and one wording form for the placeholder). Four non-blocking findings were dropped as not important now.

## Disposition of question file

- Question file: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing policy answer; it stays in `answered/` because other plans and rows remain in its `for:` list). This plan and its two origin rows were removed from its `for:` list at archive.
- Resolution: operator.
- Operator answer: the standing defaults in that file settle recommended options for small priced net growth; no new question was asked for this plan.
- Deciding commit: none; the file is cited, not decided, by this plan.
