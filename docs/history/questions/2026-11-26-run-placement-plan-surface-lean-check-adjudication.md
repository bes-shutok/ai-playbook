---
asked: 2026-11-26
for:
  - docs/history/plans/completed/2026-11-24-run-placement-must-honor-project-policy.md
answer: ""
---
# Question: May the eleven review-certified extension files land as this lean plan's surfaces, or must the branch re-scope to the declared twenty?

## Options

1. **Approve the eleven files as plan surfaces (recommended).** The parked branch lands as-is. The eleven files are exactly the ones the execution review loop certified in scope under the plan's own **Plan-related extension** arm across four review rounds; approving aligns the mechanical surface set with the certified diff, and the corpus keeps the review-found conditioning fixes (the continuity-probe primary arm, the hold-root test at the five claim arms, the registered-placement family, the unblock landing clause, and the placement-wording residuals).
2. **Re-scope the branch to the declared surfaces only.** The eleven files' edits are reverted from the branch before landing. The corpus keeps the blanket-placement residuals the review rounds found and fixed there: the unconditional continuity-probe duty, the unconditioned ad-hoc-worktree mandates in decisions.md, the verbless worktree-only closeout orders, the worktree-only unblock landing step, and the primary-resolution hold-test gap the policy home itself declares.
3. **Keep the branch parked unlanded.** Neither approve nor re-scope; the branch and its need-operator report stand, and a future lane re-derives the disposition from this file.

## What happened

- 2026-11-26: the execution run for `docs/history/plans/completed/2026-11-24-run-placement-must-honor-project-policy.md` finished all five plan tasks and four review rounds (r1-r3 plus the final pass at the cap; address commits 3c25ffb28, 6d102dcb3, 3b0655d52, 0f86114be), archived the plan, and attempted the landing twice through `scripts/land_squash.sh`.
- Landing attempt 1 stopped at the tests gate: one real stale witness pin in `scripts/test_execute_plan_referral_contract.py` (fixed by pin maintenance, commit a9b594c2d, tracking a corpus line the certified final-pass fix reworded) plus one parallel-sharding accounting artifact. Landing attempt 2 passed the tests gate (1389/1389, 62 suites) and stopped at the lean check.
- The lean check refused with `needs-operator: lean-check docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md agents/skills/execute-plan-stack/SKILL.md outside the plan surfaces;agents/skills/execute-plan/archive-and-cleanup.md outside the plan surfaces;agents/skills/execute-plan/implementation-loop.md outside the plan surfaces;agents/skills/execute-plan/launch-rules-and-gates.md outside the plan surfaces;agents/skills/execute-plan/read-only-verification-lane.md outside the plan surfaces;agents/skills/execute-plan/subagent-prompts.md outside the plan surfaces;agents/skills/maintenance/SKILL.md outside the plan surfaces;agents/skills/maintenance/decisions.md outside the plan surfaces;agents/skills/maintenance/scheduling.md outside the plan surfaces;agents/skills/plans/plan-lifecycle.md outside the plan surfaces;agents/skills/self-heal/SKILL.md outside the plan surfaces`. The branch `exec/run-placement-must-honor-project-policy-t1` is kept at tip a9b594c2d, tests green, unlanded.

## Why it matters

The whole executed plan (twelve content commits plus three closeout commits, line-neutral on every harness surface) sits behind one operator word: the review loop's certification and the mechanical lean gate disagree about the same eleven files, and no in-run actor may resolve that disagreement (plan bytes are archive-frozen, gates may not be edited mid-lane, and reverting certified fixes would reintroduce the reviewed defects). Until you answer, the plan's improvements to the skill library stay unlanded on a parked branch.

## What I tried

- The cause pass traced the refusal to a mechanical-versus-prose gap: the accepted surface set in `scripts/cause_check.py` (`plan_surfaces`, lines 442-453) is the `Surface:` header paths plus the backticked paths of the tasks' `Files:` lines. The plan's **Plan-related extension** arm in its Review Scope section ("implementation and review may change files not listed above ... causally related to this plan ... including a further operative restatement of the blanket placement rule ... or a further wrong-path pointer of the same citation family") is prose the checker cannot parse, and it is the exact arm under which all four review rounds admitted the eleven files.
- The alternatives were checked and closed: adding the files to the plan header or task `Files:` lines is a plan body edit after archive (forbidden); editing or bypassing the lean gate mid-lane is forbidden by the bounded-repair rule; a bypass flag does not exist in scripts/cause_check.py; reverting the eleven files' certified edits (option 2 above) reopens the defects the review rounds exist to close.
- The lean claim itself holds at the exit head: the whole diff is line-neutral on harness surfaces (adds equal deletions per file), so only the surface-membership question is open.

## Examples

- Option 1: the operator answers "approved" (naming this file); the plan header gains `Resolution: operator` beside this file's name, the lean check skips per the resolution, and the parked branch lands unchanged on its next landing attempt.
- Option 2: the eleven files' hunks revert; the branch lands within the declared twenty surfaces; the review-found residuals (for example the continuity probe ordering a worktree-only check at every task boundary of a primary-placement project) stay in the corpus as fresh findings for a later plan.
- Option 3: nothing moves; the next maintenance lane reads this file's `for:` entry and re-adjudicates.

## Words used

- `Surface:`: the plan header line listing a plan's declared surfaces; this plan names twenty paths there.
- `Files:`: the per-task path list in a plan's task bodies; the checker folds its backticked paths into the accepted surface set.
- `Resolution: operator`: the plan header value set after you answer this question; the landing then skips the lean check, which is why option 1 lands unchanged after your answer.
- `Resolution: lean`: the plan header value this plan carries; a landing under it runs the lean check over the real diff.
- `plan_surfaces`: the checker function at scripts/cause_check.py lines 442-453 that computes the accepted surface set; it parses only the two mechanical inputs above, never prose.
- `scripts/cause_check.py`: the repository script owning the lean check and this question linter.
- `scripts/land_squash.sh`: the landing helper whose lean check stage stopped the landing with the needs-operator refusal quoted above.
- `scripts/test_execute_plan_referral_contract.py`: the contract suite whose stale witness pin was fixed by commit a9b594c2d during landing attempt 1's bounded repair.
- `docs/history/plans/completed/2026-11-24-run-placement-must-honor-project-policy.md`: the archived executed plan the parked branch carries; your answer flips its header to the operator resolution beside this file's name.
- `exec/run-placement-must-honor-project-policy-t1`: the parked branch at tip a9b594c2d, kept per the stopped-landing rule.
- `for:`: this file's front-matter list naming the records the answer governs.
- parked branch: the execution branch named in the entry above, kept unlanded with the needs-operator report.
- review-certified extension files: the eleven changed paths the execution review loop admitted under the plan's Plan-related extension arm, recorded in the review records under .ai-playbook/reviews/ named 2026-11-26-run-placement-must-honor-project-policy-code-review-r1.md through -r3.md plus the exit note -plan-review-...-exec-r1.md.
- lean check: the landing gate stage in scripts/land_squash.sh that stops a lean-resolution landing whose real diff exceeds the plan surfaces or breaks the net-non-test-lines claim.
