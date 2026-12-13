---
asked: 2026-12-14
for: []
answer: "1"
---
# Question: Should this lock fix land with 64 added lines, or should I revise it?

## Words used

- **Land:** add a branch's change to the main branch.
- **Harness:** scripts, tests, and instructions that support changes in this repository.
- **Non-test line:** a changed line the check counts as harness code rather than as a test.
- **Operator resolution:** a plan record that says the operator chose the outcome after a check failed.
- **Merge lock:** a shared lock that lets only one process update a branch at a time.
- **scripts/cause_check.py:** the script that checks a plan's cause claim against its change.
- **docs/history/plans/completed/2026-12-14-merge-lock-root-not-directory-classified-ambiguous.md:** the completed plan for this lock fix.

## Options

Recommended: Option 1, approve the current change.
Why: This small fix closes the lock bug and adds a focused regression test.

1. **Approve the current change.** I will record your decision in the plan and retry landing. Cost: accept the measured 64-line increase.
2. **Require a revision.** I will reduce the counted growth, then rerun the checks. Cost: more work and a possible reduction in regression coverage.
3. **Decline the change.** I will leave the branch unlanded. Cost: the invalid lock root remains unsupported.

## What happened

The landing helper ran both focused shell checks successfully. It then refused the branch because the plan says the change must add no non-test harness lines. The cause check measured a net increase of 64 such lines. The plan's regression test is a shell script, and the current check counted its added lines in that measure.

## Why it matters

The change cannot land while its recorded lean claim disagrees with the measured result. Your choice determines whether the plan records approval for this growth or returns for revision.

## What I tried

The cause check compared this branch with main. It reported “net non-test harness lines +64”; the limit is zero. Both focused tests passed. I did not edit or bypass the check. The fix addresses the reported cause. A smaller measured change needs a narrower plan or fewer counted lines.

## Examples

- **Option 1:** Before, the plan says the change adds no non-test harness lines. After, it records your approval of the measured increase and the branch can land.
- **Option 2:** Before, the measured increase is 64 lines. After, I revise the change until the check passes, then try landing again.
- **Option 3:** Before, the branch contains the fix. After, it stays unlanded and the invalid-root behavior remains.
