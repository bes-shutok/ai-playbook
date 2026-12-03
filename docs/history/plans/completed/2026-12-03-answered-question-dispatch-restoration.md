# Plan: Same-stream dispatch restoration on authorizing answers

Backlog origin: docs/history/backlog/2026-11-24-answered-question-dispatch-restoration.md
Driving force: efficiency
Surface: agents/skills/answer/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-11-24-answered-question-dispatch-restoration.md agents/skills/answer/SKILL.md:35 5f3e3804b e7ed334f5
Lean claim: no machinery; one prose duty sentence in Stage 3; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-03-plan-review-answered-question-dispatch-restoration-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (3e4a442310c2f0600ce535dd3799026c516f4d2f)

## Terms

- Authorizing answer: an operator answer that authorizes a fix the question file names.
- Dispatch artifacts: the backlog row and the prompt entry a decline commit deleted for the item.
- Same-stream restoration: restoring or re-emitting the dispatch artifacts in the same landing that records the answer.
- Fourth witness: the 2026-11-25 harvest-digest arc (decline 5f3e3804b, answer e7ed334f5) recorded in the origin row, an answer stranding work after the restoration convention existed.

## Why

An operator answer that authorizes a fix does not restore the dispatch artifacts a decline commit deleted, so the authorization strands: no survey or authoring input reads the answered question file, and authoring walks dry-exit on the empty queue while the authorized fix waits. The row's fourth witness recurred after the restoration convention existed, and the manual restoration happened only in a later interactive session.

## Gist & Examples

TLDR: the answer flow's adjudication routing gains the same-stream restoration duty, so an authorizing answer re-creates missing dispatch artifacts, for efficiency.

Before: the decline commit 5f3e3804b deleted the harvest-digest row and entry; the operator's answer landed in e7ed334f5; nothing restored the artifacts in that stream, and the fix waited hours until an interactive session restored them by hand.

After: when an answer authorizes a fix whose dispatch artifacts are missing, the turn that records the answer restores or re-emits the row and entry in the same landing, so the authorization is dispatchable immediately.

## Outcome

An authorizing answer can no longer strand its fix outside every dispatch input set.

- Stage 3 of `agents/skills/answer/SKILL.md` carries the same-stream restoration duty in one sentence.
- The row's rejected survey-side systemic arm stays rejected; this duty acts in the answer stream the row's own Expected names.
- No machinery is added: the fix is one prose duty sentence.

Gate delta: one prose-only duty sentence added to Stage 3; it adds no refusal path, gate, validator, fence, protocol layer, or state field, and removes none; priced by the fourth witness recorded in the origin row (decline 5f3e3804b deleted the artifacts, answer e7ed334f5 recorded the authorization, no restoration in the same stream); operator-approval leg: the maintenance-selected arm's standing pre-authorization (agents/skills/maintenance/template-authoring.md, MAINTENANCE AUTHORIZATION CONTEXT) supplies the net-growth approval for this prose duty.

Follow-up disposition rule: no follow-up leads are anticipated. A recurrence of the stranding shape after this duty lands routes through the normal investigate flow as new evidence; the survey-side systemic arm re-opens only under the row's own re-open condition with an out-of-repository witnessed incident.

## Assumptions

- assume the duty sits in Stage 3 beside the routing paragraph rather than in Stage 2; basis: Stage 3 owns where an authorizing answer's work decision routes, and the Stage 2 region is owned by the open plan docs/history/plans/2026-12-03-answer-recording-placement-duty.md, whose Task 2 edits Stage 2.
- assume this arm does not re-open the row's rejected systemic arm; basis: the rejected arm teaches the survey or authoring walk to read answered question files at selection time, while this duty acts in the answer stream, the exact locus the row's Expected paragraph names ("the same stream that records the answer").
- assume the skill file's sentence-length baseline stays at exactly 2 over 25 words; basis: measured at the branch point (38 sentences, 2 over 25, the witnessed lines 12 and 37), and the open answer-recording plan's Stage 2 addition is a short sentence gated by its own byte cap and em-dash scan, not by sentence length; if that plan lands first and its addition crosses 25 words, re-measure the baseline before this plan's round and re-pin the count with recorded rationale.
- assume the restoration duty orders restore-or-re-emit only when the artifacts are missing; basis: artifacts already present need no action, and the row's Expected accepts the restored row or the re-emitted entry as the same-stream form.

Decision points requiring a grill: restoration-duty-form: resolved in-session 2026-12-03 under the maintenance-selected arm's standing pre-authorization, the duty orders restore-or-re-emit when the artifacts are missing, receipt in Assumptions bullet 4

## Standing constraints

- The edit touches only Stage 3; the Stage 2 region belongs to the open plan docs/history/plans/2026-12-03-answer-recording-placement-duty.md and stays byte-unchanged by this plan.
- The row's rejected alternatives stay rejected: no survey-side answered-question reader, no removal of decline-time deletion, no new validator.

## Evaluation Criteria

**Quality dimensions:**
- correctness: after Task 1, Stage 3 carries the restoration duty and the Stage 2 region is byte-unchanged.
- simplicity: one sentence, no machinery; `python3 scripts/skill_text_budget.py --check` exits 0.
- maintainability: the duty reads beside the routing paragraph it extends, in the stage that owns post-answer work routing.

**Done when:**
- Stage 3 carries the one-sentence restoration duty (the verbatim text in Task 1).
- `git diff` over the skill file shows one line modified inside Stage 3 and no other line changed (net 0 lines; the sentence rides the existing routing paragraph per the lean claim).
- `bash scripts/check-no-em-dash.sh file agents/skills/answer/SKILL.md`, `bash scripts/scan-public-hygiene.sh`, and `python3 scripts/skill_text_budget.py --check` all exit 0.
- Baseline preservation (re-pinned per Assumptions bullet 3): `python3 scripts/check_sentence_length.py agents/skills/answer/SKILL.md` still reports exactly 3 sentences over 25 words (the added sentence is under the cap; the three pre-existing over-length sentences remain the only ones; the sibling plan's landed Stage 2 addition is the third).

**Ship when:**
- none (repository-local work).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/answer/SKILL.md` (Task 1)

**Tests:**
- none; the plan adds no test or harness surface.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** the must-fix path is a documentation surface; the plan changes no production code.

**Out of scope; reject unless plan-related:**
- the Stage 2 region of `agents/skills/answer/SKILL.md`; reason: owned by the open plan docs/history/plans/2026-12-03-answer-recording-placement-duty.md (standing constraint).
- `agents/skills/plans/plan-lifecycle.md` and `agents/skills/root-cause/question-standard.md`; reason: the rider owner and the intake side stay unchanged by design, mirroring the sibling plan's scope boundary.
- the survey and authoring selection surfaces (`agents/skills/maintenance/SKILL.md`); reason: the row rejects that systemic arm and this plan does not re-open it.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-03-answered-question-dispatch-restoration.md
python3 scripts/plan_readiness.py docs/history/plans/2026-12-03-answered-question-dispatch-restoration.md
bash scripts/check-no-em-dash.sh file agents/skills/answer/SKILL.md docs/history/plans/2026-12-03-answered-question-dispatch-restoration.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
python3 scripts/check_sentence_length.py agents/skills/answer/SKILL.md | grep -F '3 over 25 words'
```

### Validation preamble

Outcomes recorded at authoring time, branch point bc087ea08 (merge-base with main), worktree plan/answered-question-dispatch-restoration:

- `bash scripts/check-no-em-dash.sh file agents/skills/answer/SKILL.md`: measured at the sweep; expectation exit 0 (no pre-existing em-dash witnessed on this file).
- `bash scripts/scan-public-hygiene.sh`: run at the pre-review sweep; expectation exit 0.
- `python3 scripts/skill_text_budget.py --check`: exit 0 at the branch point with 0 blocking breaches; re-run post-edit with the expectation of exit 0.
- `python3 scripts/check_sentence_length.py agents/skills/answer/SKILL.md | grep -F '3 over 25 words'`: baseline re-pinned from 2 to 3 over 25 per Assumptions bullet 3 (the sibling plan docs/history/plans/2026-12-03-answer-recording-placement-duty.md landed first as 4000edc35 and its Stage 2 addition measures 35 words, crossing the cap; measured at this run's round on the new merge-base 4000edc35); the pinned grep form verifies the re-pinned baseline is preserved post-edit (the added sentence is 24 words), so the pinned command exits 0 and rule 29's blocking clause is not tripped.
- `python3 scripts/plan_readiness.py --pre-round <plan>`: run before round 1 launches; outcome recorded beside this preamble at the sweep.
- `python3 scripts/plan_readiness.py docs/history/plans/2026-12-03-answered-question-dispatch-restoration.md`: expected exit 1 at authoring time (the review series does not exist yet); its pass condition arrives with the first review record under .ai-playbook/reviews/, so the certification run happens after that record is written.

### Task 1: Add the same-stream restoration duty to Stage 3

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/answer/SKILL.md`

- [x] Append the restoration duty to Stage 3 by appending the verbatim sentence to the routing paragraph at line 37, before the "Precedent:" line (the own-2-line-paragraph shape would be net +2 harness lines and trip the lean-check landing gate; this beside-the-paragraph placement matches Assumptions bullet 1 and Evaluation Criteria maintainability), with this verbatim sentence [class: IMPLEMENTATION_REQUIRED]:

```text
When the operator's answer authorizes a fix whose dispatch artifacts are missing, restore or re-emit them in the same landing that records the answer.
```

- [x] Span probes after the edit: given the Stage 3 edit applied, expects the phrase "restore or re-emit them in the same landing" to appear exactly once in the file, and expects `git diff` over the skill file to show one line modified inside Stage 3 with no other line changed (net 0 lines for the lean claim) [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `bash scripts/check-no-em-dash.sh file agents/skills/answer/SKILL.md`, `bash scripts/scan-public-hygiene.sh`, and `python3 scripts/skill_text_budget.py --check` exit 0, and `python3 scripts/check_sentence_length.py agents/skills/answer/SKILL.md | grep -F '3 over 25 words'` exits 0 (re-pinned baseline preserved; the added sentence is 24 words) [class: REPOSITORY_TEST]
- [x] Commit: `fix: anchor answer-authorized restorations to the recording landing` [class: IMPLEMENTATION_REQUIRED]
- [x] Land the task branch with `bash scripts/land_squash.sh land <task-branch> --test-cmd <the run's required test command> --base main` [class: IMPLEMENTATION_REQUIRED]
