# Plan: Align Landing Lessons with the Current Script

Backlog origin: docs/history/backlog/2026-11-23-landing-mechanics-corpus-drift.md
Driving force: efficiency + code-quality
Surface: docs/maintenance/development_lessons.md
Fix level: mechanism
Triggers: T1 yes, T2 no, T3 yes, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-23-lessons-corpus-drift-remediation.md
Plan review record: .ai-playbook/reviews/2026-11-30-plan-review-landing-mechanics-corpus-drift-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (0f6bf5067)

## Terms

- **Landing claim:** the subject line that identifies what a landing commit landed.
- **Script tip:** the current checked-in version of `scripts/land_squash.sh`.
- **Historical witness:** dated incident context that explains a former behavior but does not direct current action.

## Why

The lessons corpus and `scripts/land_squash.sh` now give conflicting landing instructions: nine lesson rows name removed commands, flags, and guards, while the current helper accepts one `land` command. The 2026-11-23 operator decision authorizes amending those rows while deferring a corpus-wide drift policy and successor landing-claim redesign.

## Gist & Examples

TLDR: Align nine stale landing lessons with the current helper, saving time and keeping the guidance correct for efficiency.

**Before (today):** An agent preparing a landing follows a lesson that prescribes `land-worktree`, `--expected-tip`, or `--message`, or sends it to a removed grammar check. The helper accepts only `land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]`, so the reader can hit an unknown-argument refusal or spend time looking for a gate that no longer exists.

**After (this plan):** For the same landing, the nine rows describe current helper behavior and keep removed mechanics only as dated historical witnesses. They retain valid guidance, such as routing work through the helper, and point to #574 for the current tip-subject, committed-bytes, and failed-attempt consolidation practice.

**Edge cases:** Preserve the useful rule cores and numbering in rows that mix current and removed mechanics. Keep #500's incident as history while removing its obsolete current directive. Leave #574 as the single current home for the newly witnessed behavior so the plan does not duplicate it.

## Outcome

A reader following any of the nine updated rows gets landing instructions that match the current helper.

- The current `land` command and its supported flags replace obsolete operative instructions.
- Useful lesson cores and incident witnesses remain available under their existing numbers.
- Lesson #574 remains the current reference for tip-subject composition, committed bytes, and recovery after a stopped landing.

Gate delta: none; this plan adds or removes no gate, refusal class, check, validator, receipt, pin, schema field, or duty. The existing blocking `review-plan` certification remains the plan quality gate, as required by `agents/skills/plans/plan-quality-gate.md`; no new review layer is added.

Follow-up disposition: The corpus-wide drift policy and successor landing-claim redesign remain deferred under the answered operator decision; this plan records that disposition and creates no separate backlog row or prompt.

## Assumptions

- `scripts/land_squash.sh` remains the current source for landing mechanics; its usage and accepted flags were checked at the current repository tip.
- Lesson #574 already records the current tip-subject, committed-bytes, and failed-attempt consolidation behavior; the nine older rows should point to it rather than repeat it.
- The answered 2026-11-23 decision remains authoritative: amend the nine rows now and defer redesign.
- This plan edits the project lessons corpus only. The adjacent lock-ownership backlog item is context and remains separate.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: every live instruction in the nine rows matches the current helper command and behavior; removed mechanics appear only as clearly dated history.
- Coverage: all nine named rows are handled, their numbering and useful witnesses are retained, and #574 remains the current mechanics reference.
- Scope: the task changes no helper behavior and adds no policy, gate, validator, or script.

**Done when:**
- Rows #14, #34, #50, #54, #61, #99, #264, #378, and #500 have no obsolete current directive.
- Each row's useful rule core and historical witness remains readable, and current subject/committed-bytes/consolidation mechanics point to #574 without duplicating its rule.
- `git diff --check`, the touched-file em-dash scan, and the public-hygiene scan pass.

**Ship when:**
- The plan task is complete, the backlog origin is closed through the plans lifecycle, and the reviewed change lands on `main` through `scripts/land_squash.sh`. No external release condition applies.

## Documentation Impact Assessment

The `docs/` scan found an existing canonical home for these lessons at `docs/maintenance/development_lessons.md`. Update the nine specified rows there. No new reference page, workflow document, or README entry is needed because the helper's command surface and the repository's documentation structure do not change.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `docs/maintenance/development_lessons.md` (Task 1)

**Tests:**
- none (the plan changes prose only; direct row review and repository hygiene checks verify the result)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/land_squash.sh`; the helper's deliberate simplification is not changed by the row amendments.
- A corpus-wide drift policy, drift-detection machinery, restored flags or guards, and successor landing-claim redesign; the answered operator decision defers these.
- `docs/history/backlog/2026-11-20-land-worktree-lock-ownership-undocumented.md`; it is adjacent context, not a member of this nine-row group.

## Validation Commands

Run from the repository root.

```bash
set -euo pipefail
git diff --check
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
for n in 14 34 50 54 61 99 264 378 500; do
  rg -q "^## ${n}\." docs/maintenance/development_lessons.md || { echo "missing lesson #${n}"; exit 1; }
done
```

### Task 1: Amend the nine lesson rows to match the current helper

Context surface: the plan's Terms, this task, and the plan's Assumptions; referenced, never restated.

Files:
- `docs/maintenance/development_lessons.md`

- [x] Given a reader follows any named row while preparing a landing, expect its live direction to use mechanics present in the current helper; any removed command, flag, or gate remains only as clearly dated history. [class: IMPLEMENTATION_REQUIRED]
- [x] Amend rows #14, #34, #50, #54, #61, #99, #264, #378, and #500 against the current usage and parser in `scripts/land_squash.sh`. Preserve useful guidance and incident witnesses, reframe removed mechanics as history, and point to #574 for current tip-subject, committed-bytes, and stopped-landing consolidation behavior. [class: IMPLEMENTATION_REQUIRED]
- [x] Given the nine rows are read after the edit, expect all original lesson numbers and useful rule cores to remain, with no second copy of #574's current mechanics. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands above and inspect each changed row against the current helper and #574; confirm every remaining obsolete term is historical, not an instruction. [class: REPOSITORY_TEST]
- [x] Commit: `docs: align landing lessons with current helper` [class: IMPLEMENTATION_REQUIRED]
