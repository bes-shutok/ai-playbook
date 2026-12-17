# Plan: Launch the review workers first, and keep the in-session path only where launching fails

Backlog origin: docs/history/backlog/2026-12-15-review-plan-subagent-template-forbids-its-own-workers.md
Driving force: reliability
Surface: agents/skills/review-plan/SKILL.md, agents/skills/plans/plan-quality-gate.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-15-review-panel-in-session-path-never-expires.md
Cause evidence: agents/skills/review-plan/SKILL.md:53 335f9da0d
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-17-plan-review-review-plan-in-session-path-runtime-scope-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes

## Terms

- Review worker: one sub-agent that reads a plan through one set of checks and reports findings.
- Panel: the five review workers that `agents/skills/review-agents/review-panel-selection.md` names.
- In-session path: one reviewer runs all five sets of checks alone, inside its own session.
- Degraded coverage: the label a review record carries when the in-session path was used instead of five workers.
- Session-start failure: a worker launch that fails before the worker reads its task, on both the first try and the one retry.
- Step 2 sentence: the last sentence of the Step 2 paragraph, on line 53 of `agents/skills/review-plan/SKILL.md`. It starts "While records carry degraded coverage".
- Template sentences: the two sentences in `agents/skills/plans/plan-quality-gate.md` that bar nested review agents: line 42 ("Workers load several lenses and launch no nested review agents.") and the end of line 47 inside the sub-agent prompt template.
- Answered launch record: an answered question file under `docs/history/questions/answered/` that records a runtime's launch failing at session start. The file `2026-12-03-review-panel-headless-model-selection.md` is the one such file today.
- Probe: a command run on the real tree before the plan states a fact, with its output cited in Gist & Examples.
- Dry patch: the planned edit applied to the real files, measured, and then undone with `git checkout --`.
- Budget gate: `scripts/skill_text_budget.py --check`. A ceiling breach blocks; a ratchet row is advisory.

## Why

Step 2 of the plan review skill tells a reviewer to run the five-worker panel. Its last sentence then says that, while records carry degraded coverage until an answer records a working invocation, the in-session path is the deliberate primary path. The sentence was written on 2026-12-03 for one runtime whose launch failed at session start. Its condition reads old review records, and each degraded record keeps the condition true, so the sentence now binds every runtime. A count of `.ai-playbook/reviews/` shows 32 degraded plan review records (31 when the question was asked) and 14 of them are from 2026-12-12 to 2026-12-15. One of the 14 is a Claude Code review, where launching works. The prompt template in the plan quality gate adds doubt: it tells the review sub-agent to run the panel and also not to launch nested review agents. The operator answered on 2026-12-16 (option 1): launch the workers wherever launching works, and keep the in-session path only where launching fails.

## Gist & Examples

TLDR: reword the Step 2 sentence so a review launches the workers first and falls back to the in-session path only on a session-start failure, and reword the two template sentences so they bar the workers, not the review sub-agent, from launching nested agents; no new line, field, or checker; driving force: reliability.

**Before:** Step 2 ends with "While records carry degraded coverage until an answer records a working invocation, lenses run in-session as the deliberate primary path." (`agents/skills/review-plan/SKILL.md:53`). On a runtime where launching works, a reviewer reads that sentence, sees a degraded record, runs all five sets of checks alone, and writes one more degraded record. The template at `agents/skills/plans/plan-quality-gate.md:47` tells the review sub-agent "do not launch nested review agents", which also bars the launch of the panel it is told to run.

**After:** the Step 2 sentence says a review launches the workers first. It runs the whole panel in-session and records degraded coverage only when the first launch wave and its retry both fail at session start, or when an answered launch record names the runtime as failing at session start. A single worker that fails or times out keeps the existing rule just before it in Step 2 (retry once, then replace its lens or record degraded coverage). Review records never decide the path. The template sentences say the workers launch no nested review agents, so the review sub-agent may launch the panel.

How a runtime is known to fail at session start (the choice the entry left to this plan): by the launch itself, or by an answered launch record. Evidence for the answered launch record: `docs/history/questions/answered/2026-12-03-review-panel-headless-model-selection.md` records, with five bounded probes on 2026-12-04, that the headless launch on that runtime exits 1 at session start with a model-selection error, and it states the operative consequence (lenses stay in-session until the app ships a headless model flag). A runtime named there pays no failed launches per panel. Any other runtime pays one launch wave, and at most one retry, only the first time its launch fails, because a launch that fails at session start returns in seconds and the reviewer then records the failure in the review record. The runtime layout table (`projects/.ai-playbook/agent-runtime-layout.md`, rows 53 to 61) is not the source: it lists execute-plan adapter eligibility, not review launch capability, and carries no launch column.

New Step 2 sentence (exact, replaces the last sentence on line 53 in place):

- Anchor: `While records carry degraded coverage until an answer records a working invocation, lenses run in-session as the deliberate primary path.`
- New text: `Launch the workers first on every runtime. Run the whole panel in-session, and record degraded coverage, only when the first launch wave and its retry both fail at session start, or when an answered question under `docs/history/questions/answered/` records that the runtime's launch fails at session start. Old review records never decide the path.`

Template edits (exact, each in place on its own line):

- Line 47: replace `and do not launch nested review agents.` with `and tell each worker to launch no nested review agents.`
- Line 42: replace `launch no nested review agents.` with `launch no nested review agents of their own.`

Examples (probes of 2026-12-17 on the unedited tree, run in the worktree):

- Probe 1, the sentences: line 53 of `agents/skills/review-plan/SKILL.md` is one physical line whose last sentence is the anchor above; `agents/skills/plans/plan-quality-gate.md` lines 42 and 47 read as quoted in Terms. The Seen command over both files with the origin row excluded prints `seen: 28`, so T1 is yes. The count measures path mentions on files many plans edit, not this defect. The defect count is the 14 degraded records above.
- Probe 2, copies and pins: `git grep "deliberate primary path"` finds the sentence on line 53 and in history files only (`docs/history/**`: the 2026-12-03 plan and answer, the backlog row, the 2026-12-15 question). A search of `scripts` finds no test or script that reads the Step 2 sentence or the template sentences. The edit changes no history file.
- Probe 3, headroom: `scripts/skill_text_budget_caps.json` caps are 18997 bytes (`review-plan/SKILL.md`) and 23847 (`plan-quality-gate.md`); the files are 12094 and 16739 bytes. The edit adds 211 bytes to the first and 29 to the second, far below both ceilings. The budget gate reports 0 ceiling breaches and 7 advisory ratchet rows (all under `maintenance/`) before the edit.
- Probe 4, the edit shape: each anchor occurs once; replacing in place on the same physical line gives `git diff --numstat` of `1 1` per edited line (net 0).

Rejected shapes, each with its evidence:

- Keep the rule as it is (option 2 of the question). Rejected by the operator's answer: the label could never clear, because each new degraded record keeps the condition true. Evidence: `docs/history/questions/answered/2026-12-15-review-panel-in-session-path-never-expires.md`.
- Launch the workers only when the request asks for a full panel (option 3 of the question). Rejected by the operator's answer: a full panel would become opt-in. Evidence: the same file.
- Remove the in-session sentence. Rejected: the runtime in the 2026-12-03 answer would pay two failed launches and retries on every panel. Evidence: `docs/history/questions/answered/2026-12-03-review-panel-headless-model-selection.md`.
- Add a runtime field to the review record and read it at panel time. Rejected: a new record field and a new reader, and the reworded sentence already removes the dependence on records. Evidence: `agents/skills/review-staging/SKILL.md` defines the record layout and has no runtime field.
- A validator that refuses a plan whose last review record says degraded. Rejected: new machinery, and it would block plans on a runtime where launching fails and the degraded label is correct. Evidence: `scripts/plan_readiness.py` reads records for coverage only.

## Outcome

Aim: a plan review launches the five workers wherever launching works, and the in-session path is the fallback for a failed launch only.

- The Step 2 sentence names launch first, names the two ways a runtime counts as failing, and says old records never decide.
- The template sentences bar the workers, not the review sub-agent, from launching nested review agents.
- The edit is inside the existing lines: no new line, section, field, or script.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing condition. It rewords three sentences that already exist. The new Step 2 sentence names an answered question file as one source of the failing-launch fact; that source already exists and already carries the same fact in the old sentence ("until an answer records a working invocation").

## Assumptions

- assume the fix is at cause level; backward check: the 14 degraded records of 2026-12-12 to 2026-12-15 followed the old sentence's condition (a degraded record exists). With the new sentence the condition is the launch outcome, so the Claude Code review among them would have launched the workers. The old condition read records, and the new one reads the launch and the answered file.
- assume the answered launch record is an existing source and not new machinery (T2 no); basis: the old sentence already read an answer ("until an answer records a working invocation"), and the new text reads the same kind of file for the opposite fact. No new file, field, step, or checker is added, and net lines are 0 (probe 4). The strongest counter-reading is that the clause is a duty sentence, which the machinery admission rule counts as machinery, and its only witness is in this repository. The answer is the operator's decision of 2026-12-16, which is the answered question file the rule accepts, and it chose this direction. The delete option (drop the sentence) is rejected above. The reviewers challenge T2.
- assume the runtime in the 2026-12-03 answer still fails at session start; basis: that file records five bounded probes on 2026-12-04 and no later answer records a working launch (`ls docs/history/questions/answered | grep -i review-panel` lists only `2026-12-03-review-panel-headless-model-selection.md` and `2026-12-15-review-panel-in-session-path-never-expires.md`). If the runtime's launch later works, the fix is a new answer, not an edit of the skill. A reviewer on that runtime pays one wave of launches on the first panel after the answer changes, and the failure is then the evidence.
- assume a launch failing at session start is recognized by the worker never reading its task (an error before any task output), which Step 2's existing bounded wait and one retry already detect; basis: the 2026-12-03 answer records exit code 1 with the same error on every probe. The plan adds no detector.
- assume the new sentence leaves the per-worker rule alone; basis: the sentence just before it in Step 2 already says to retry a failed or timed-out worker once and then replace its lens or record degraded coverage. The new sentence covers only the whole-panel fallback (the first wave and its retry both fail at session start), so a worker that times out twice follows the old rule and the two sentences do not conflict.
- assume the launch ceiling and the parent spot-check are unchanged by this plan; basis: `agents/skills/review-agents/review-panel-selection.md:25-31` counts workers and their descendants and sets six actual launches per review pass, and it counts the five workers, not the review sub-agent that launches them; the existing retry-once rule already sits inside that ceiling and this plan does not change it. `agents/skills/plans/plan-quality-gate.md:70` has the parent run an inline spot-check when the sub-agent has not finished in 15 minutes and use the delegated result when it arrives; Step 2's 15-minute wait bounds each wave, and the spot-check is the existing guard against a longer total. The plan changes neither timeout.
- assume no test pins the three sentences; basis: probe 2.

- assume appending this plan's path to the answered question's `for:` list is plan authoring and not a task; basis: `scripts/plan_readiness.py --pre-round` refuses a `Resolution: operator` plan until the answered file lists the plan, and earlier answered files carry plan paths in `for:` (for example `2026-12-15-carrier-cleanup-landing-decision.md`). The edit adds one list line and leaves the operator's `answer:` value unchanged.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- clarity: a reviewer on a runtime where launching works knows to launch the workers, and a reviewer on a failing runtime knows how to tell and what to record.
- simplicity: net non-test harness lines at zero or below; no new line, script, field, or test.
- safety: the skill-text budget gate gives 0 ceiling breaches, and the plan readiness tests still pass.

**Done when:**
- The Step 2 anchor was replaced once and the new sentence occurs once on line 53 of `agents/skills/review-plan/SKILL.md`, and the phrase "deliberate primary path" no longer occurs in that file.
- The two template sentences read as in Gist & Examples.
- `git diff --numstat` against the merge base shows equal added and removed counts for each of the two files.
- The budget gate reports 0 ceiling breaches.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- none

**Tests:**
- none

**Docs:**
- `agents/skills/review-plan/SKILL.md` (Task 1, the last sentence of Step 2 only)
- `agents/skills/plans/plan-quality-gate.md` (Task 1, lines 42 and 47 only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- History files that quote the old sentence.
- `scripts/plan_readiness.py` and the review record layout.
- Other sentences of the two skill files.

## Validation Commands

```bash
grep -c "deliberate primary path" agents/skills/review-plan/SKILL.md || true
sed -n 53p agents/skills/review-plan/SKILL.md | grep -c "Launch the workers first on every runtime"
grep -c "launch no nested review agents of their own" agents/skills/plans/plan-quality-gate.md
git diff --numstat "$(git merge-base HEAD main)" -- agents/skills/review-plan/SKILL.md agents/skills/plans/plan-quality-gate.md
python3 scripts/skill_text_budget.py --check --suite
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/review-plan/SKILL.md agents/skills/plans/plan-quality-gate.md
```

Expected: the first prints 0; the second prints 1; the third prints 1; the fourth prints two rows with equal added and removed counts; the fifth prints 0 ceiling breaches; the sixth exits 0.

### Task 1: Reword the Step 2 sentence and the two template sentences

Context surface: the plan's Terms, this task, and Gist & Examples; referenced, never restated.

Files:
- `agents/skills/review-plan/SKILL.md`
- `agents/skills/plans/plan-quality-gate.md`

- [x] Re-run the dry patch of probe 4 on the unedited files: given the three anchors, expects each occurs once, `git diff --numstat` shows `1 1` for each edited line, and the budget gate shows 0 ceiling breaches. Restore the files with `git checkout --`. Any other result stops the task and corrects the plan. [class: REPOSITORY_TEST]
- [x] Replace the three anchors with the new text from Gist & Examples, each in place on its own physical line, with the Edit tool (no new line, no helper). Given the edits, expects the first three Validation Commands to print 0, 1, 1 and the numstat to show equal added and removed counts per file. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands: given the edits, expects the results stated there. A positive net line count or a budget breach stops the task and goes to the operator. [class: REPOSITORY_TEST]
- [x] Run the public hygiene scan and review the full diff of both files for anything beyond the three edits: given the edits, expects `bash scripts/scan-public-hygiene.sh` exits 0 and the diff holds only the three lines. [class: REPOSITORY_TEST]
- [x] Commit: `review-plan: launch the workers first and keep the in-session path for failed launches` [class: IMPLEMENTATION_REQUIRED]

## Disposition

Executed 2026-12-18. The Step 2 sentence and the two template sentences were reworded in place. Result: the old phrase is gone, the new sentence occurs once on line 53, numstat shows 1/1 and 2/2 (net 0), the budget gate shows 0 ceiling breaches, and the em-dash and hygiene scans exit 0. The answered question already listed this plan in its `for:` list, so no edit to it was needed.

## Disposition of question file

The operator answer `docs/history/questions/answered/2026-12-15-review-panel-in-session-path-never-expires.md` (option 1) is implemented by this plan; the file stays in `answered/`.
