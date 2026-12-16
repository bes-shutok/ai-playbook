# Plan: Name the operator wording that keeps an interactive exec session on the queue

Backlog origin: docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md
Design input: docs/history/prompts/plan/2026-12-14-maintenance-stops-after-one-plan.md
Driving force: reliability
Surface: agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md agents/skills/maintenance/decisions.md:26 agents/skills/maintenance/SKILL.md:28 c4cac4594
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-15-plan-review-maintenance-stops-after-one-plan-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1h total, largest task 0.5h
Executed: yes (1c4e3acf5)

## Terms

- Interactive exec turn: a maintenance session that an operator starts by typing an exec ask. It is not a session that an automation starts.
- One-plan default: the rule in the Interactive continuation bullet that an interactive exec turn lands one plan, stops, and names the next plan in its closing report.
- Live continuation directive: operator wording that keeps an interactive exec turn on the queue. The bullet names it but never says which words count. This plan names them.
- Queue wording: words in the exec ask that name the whole queue, an order over it, or its end, and not one plan. The examples are "in order of urgency", "all plans", "the queue", "keep going", and "until the queue is empty".
- Unit wording: words in the exec ask that name one plan or one count. The examples are a plan path, "this plan", "the next plan", and "exec 1 plan".
- Mode token: the `mode:<author|exec|dual|survey>` token that each turn records in `decision_reason` (`agents/skills/maintenance/SKILL.md:28`).
- Dry patch: the planned text edit applied to a scratch copy, so the line and byte change is measured before the plan is certified.
- Net growth: non-test lines added to harness surfaces (paths under `agents/` or `scripts/`, and `AGENTS.md`) minus lines removed. A self-test file is not a harness surface.

## Why

An interactive exec session landed one plan, wrote its closing report, and stopped while eligible plans remained. This happened on 2026-12-11 and again on 2026-12-14 (the origin row's two exec witnesses). Quota, a guard, and an empty queue were not the cause of the 2026-12-14 stop. The 2026-12-11 stop has a different proximate error on the origin row (missing automation creation and a peer-held plan), and this plan does not change it. The bullet already says that a live continuation directive keeps the session going. But it defines the directive only as "an operator instruction to keep executing plans sequentially". The design input records the ask as "exec in order of urgency". The session did not read that as a directive, so the one-plan default applied. The rule was not missing. The words that bind it were never named, so each session guesses.

## Gist & Examples

TLDR: name, inside the Interactive continuation bullet, the operator wording that binds a live continuation directive, so an exec ask that names the queue keeps the session on it. Driving force: reliability.

**Before:** the bullet binds a directive to "an operator instruction in the current session to keep executing plans sequentially". A session reads "exec in order of urgency" as a plain exec ask and stops after one plan.

**After:** the bullet binds the directive to the exec ask itself (the `mode:exec` binding) when its own words are queue wording. Unit wording, and an exec ask with no such words, keep the one-plan default. The turn names the matched words beside its mode token, so the choice shows in the record.

Examples (Task 2 applies each ask below to the rewritten bullet and records the result):

- "exec in order of urgency" binds the directive. This is the ask the design input records.
- "exec all plans" and "exec, keep going until the queue is empty" bind it.
- "exec 1 plan" and "exec docs/history/plans/<plan>.md" keep the one-plan default.
- A bare "exec" keeps the one-plan default. An unclear ask is not read as a directive.
- Mixed wording such as "exec the next plan in order of urgency" keeps the one-plan default: unit wording wins over queue wording.
- A directive stays live until the operator withdraws it or the queue is empty, as the bullet says today. The withdrawal clause of the bullet is unchanged.

Rejected shapes, each with its evidence:

- Remove the one-plan default, so an interactive exec always continues. It changes every exec ask that has no queue wording, not only the witnessed ones (`agents/skills/maintenance/decisions.md:26`).
- Add a closing-report gate that refuses to end while eligible plans remain. No witnessed incident shows a stop that such a gate could catch apart from the directive-recognition case, and the session named the next plan in its own report (`docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md`).
- Add a script that classifies operator wording. It adds a surface with no consumer, because the mode binding is prose in the maintenance skill and no script reads it (`agents/skills/maintenance/SKILL.md:28`).
- Add a scheduler-state field for the directive. The mode token is deliberately never persisted (`agents/skills/maintenance/SKILL.md:28`).
- Fix the recurring scheduler payload ("survey the work surface") in this plan. That is a separate cause on the same row: the payload wording binds survey-only mode. It stays on the origin row.

## Outcome

Aim: an interactive exec ask that names the queue keeps the session on the queue, with no session guessing which words count.

- The Interactive continuation bullet names the queue wording and the unit wording, and ties both to the mode token.
- The bullet is rewritten in place. It stays one line, and `decisions.md` stays under its byte cap.
- No script, gate, state field, or new token is added.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing task condition, and removes none. It rewrites the words of one existing bullet.

## Assumptions

- assume the failing ask was "exec in order of urgency"; basis: the investigate entry's cause check records it (`docs/history/prompts/plan/2026-12-14-maintenance-stops-after-one-plan.md`). The session transcript is not in the repository, so this is the entry's statement, not a re-read.
- assume a bare exec ask keeps the one-plan default; basis: the bullet's existing default, and the Arming composition rule scopes the no-cap default to schedule asks (`AGENTS.md`). If the operator wants a bare exec to continue, the change is one clause in the bullet.
- assume no test pins the bullet's text; basis: a search of `scripts/` tests for the bullet's phrases on 2026-12-15 found none. Task 2 still runs the size-budget, duplication, and maintenance-text suites.
- assume the rewrite fits the lean claim; basis: the dry patch on a scratch copy on 2026-12-15 changed one line (1 added, 1 removed), grew `decisions.md` from 79547 to 79946 bytes, and the cap is 92132 (`scripts/skill_text_budget_caps.json`). The unit-wins clause adds about 80 bytes that the dry patch lacks, still far below the cap. Task 1 repeats the measure on the real edit.
- assume the execute-plan continuation duty needs no edit; basis: it references the maintenance rule and does not restate its conditions (`agents/skills/execute-plan/archive-and-cleanup.md:42`).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the bullet names queue wording and unit wording, and every example above resolves as stated.
- simplicity: one existing bullet is rewritten in place; no script, gate, field, or token is added; net harness lines are zero or less.
- consistency: the bullet's words match the Mode binding paragraph and the Arming composition rule, and the execute-plan duty still only references the bullet.

**Done when:**
- A grep shows line 26 names the mode token and the example phrases of both wording families.
- Every example in the Gist is recorded with the result of applying the rewritten bullet to each.
- The size-budget, duplication, and maintenance-text suites pass.
- The origin row records the rewrite and keeps the two separate-cause recurrences marked as not fixed by this plan.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1, one bullet)

**Tests:**
- none: the change adds or edits no test.

**Docs:**
- `docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md` (Task 2, one witness paragraph)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/SKILL.md`, `agents/skills/execute-plan/archive-and-cleanup.md`, `AGENTS.md`, and the saved scheduler payload; a payload rewrite, a new token, and a state field are rejected alternatives.
- The recurring-payload survey wording and the failed-lookup recovery stop; they are separate causes on the origin row.

## Validation Commands

```bash
sed -n '26p' agents/skills/maintenance/decisions.md | grep -c -F -e 'mode:exec' -e 'in order of urgency' -e 'until the queue is empty' -e 'exec 1 plan' -e 'the next plan'
git diff --numstat "$(git merge-base HEAD main)" -- agents/skills/maintenance/decisions.md
mise run test:required -- --suite scripts/test_skill_text_budget.py --suite scripts/test_skill_text_duplication.py --suite scripts/test_quota_wall_doctrine.py --suite scripts/test_maintenance_d17_continuation_scenarios.py --suite scripts/test_authoring_continuation_ownership.py --workers 4
bash scripts/scan-public-hygiene.sh
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/maintenance/decisions.md
```

Expected: the first command prints 1 (the line matches); each of its five phrases is also checked one by one with `grep -F` in Task 2; the second shows one added and one removed line; the third passes; the fourth exits 0; the fifth exits 0.

### Task 1: Rewrite the Interactive continuation bullet in place

Context surface: the plan's Terms, this task, and the Gist & Examples; referenced, never restated.

Files:
- `agents/skills/maintenance/decisions.md`

- [x] Before the edit, apply the planned wording to a scratch copy of the file and record its line and byte change; given the copy, expects 1 line added, 1 removed, and a size under the cap of 92132 bytes. [class: IMPLEMENTATION_REQUIRED]
- [x] Rewrite the parenthetical that defines the live continuation directive (the bullet at line 26) so it names the queue wording and the unit wording, ties both to the `mode:exec` binding, says an exec ask with no queue wording keeps the one-plan default, says unit wording wins when an ask holds both, and says the turn names the matched words beside its mode token; given a grep for the mode token and both wording families in that line, expects each present, and expects the rest of the bullet unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `skills: name the operator wording that binds a live continuation directive` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Prove the wording and record the result

Context surface: the plan's Terms, this task, and Validation Commands; referenced, never restated.

Files:
- `agents/skills/maintenance/decisions.md`
- `docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md`

- [x] Check with `sed -n '26p' agents/skills/maintenance/decisions.md | grep -F -e '<phrase>'` that line 26 holds each of the five phrases named in the Validation Commands, one grep per phrase, and that it also states that unit wording wins over queue wording; given the greps, expects each to match. [class: REPOSITORY_TEST]
- [x] Apply the rewritten bullet to each ask in the Gist examples and record, per ask, "directive" or "one-plan default" with the words that decided it; given the records, expects each to match the stated result, and a mismatch edits the bullet in Task 1's one line. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands; expects the results stated there. [class: REPOSITORY_TEST]
- [x] Append one witness paragraph to the origin row (`docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md`) that names the rewrite and its commit, and states that the recurring-payload survey wording and the failed-lookup recovery stop are separate causes this plan did not change; given the row, expects the paragraph present and no other text changed. [class: IMPLEMENTATION_REQUIRED]
