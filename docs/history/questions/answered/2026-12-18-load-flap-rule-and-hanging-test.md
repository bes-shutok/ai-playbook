---
asked: 2026-12-18
for: []
answer: "1 is ok, but can we also make the same thread analyze the test and see if it can be fixed instead of just stopping?"
---

# Question: When the same suite times out on every landing retry, should the landing script stop early?

## Words used

- Landing script: `scripts/land_squash.sh`. It runs the test gate, then merges the branch to main.
- Runner: `scripts/run_required_test_suite.py`. It runs every test suite and writes a JSON report.
- Load flap: a failed run that the runner blames on a busy machine. The runner then exits with code 76.
- Retry: the landing script waits up to 60, 120 and 240 seconds in turn, then runs the gate again. It does this at most 3 times.
- Suite outcome: the result the runner records for one test file: `passed`, `timeout`, `accounting_error` or `cancelled`.
- Timeout: a suite that ran longer than its time limit and was killed.
- `_is_load_flap`: the function in the runner that decides if a failed run is a load flap.
- Plan: `docs/history/plans/completed/2026-12-18-load-aware-required-suite-gate.md`. It set the rule for a load flap.
- Run status `failed`: the runner's overall result when a run did not pass.
- Hanging test: a test that never ends, so its suite times out on every run, whatever the machine load.

## Options

Recommended: Option 1.
Why: only a comparison across retries can tell a hanging test from a busy machine, and options 2 and 3 cannot.

1. The landing script compares the timed-out suites of each retry and stops at once when the same suite times out twice in a row.
   - Cost: the runner must print the names of timed-out suites on its last line, and the landing script and two tests change.
   - Risk: a suite that is really slow under a long period of load also stops early. The operator then runs the landing again by hand.
2. The runner uses a stricter rule: a load flap needs at least one timeout, and an accounting error counts only together with a timeout.
   - Cost: a small code change and one test.
   - Risk: it does not fix the problem, because a hanging test is a timeout, so the run is still a load flap.
3. Keep the rule as it is. Only the stop message changes, to say that a repeated timeout can mean a hanging test.
   - Cost: no logic change.
   - Risk: a hanging test still wastes the full retry time before the landing stops.

## What happened

On 2026-12-18 a code review of the load-aware gate found this gap. The rule is in `_is_load_flap`, in the runner:

```
allowed = {"passed", "timeout", "accounting_error"}
return all(suite.get("outcome") in allowed for suite in report.get("suites", []))
```

A run with no failures and no errors, where every suite passed or timed out, exits 76. The landing script retries on 76 and reads no other signal. The plan names these outcomes in its Done-when text.

## Why it matters

A test that hangs on every run costs the full retry time: 3 more gate runs plus waits of up to 60, 120 and 240 seconds. That is roughly 10 to 25 minutes, bounded by the landing deadline. The landing then stops with the words `load flap after 3 retries`. That message blames the machine. So the operator looks at load, not at the hanging test. The cost is time and a wrong message. It is never a wrong landing, because a retry that fails stops the landing.

## What I tried

- Cause pass: the plan chose the exit code as the only signal between the runner and the landing script. This keeps the two programs simple. It also means the landing script cannot see which suite timed out.
- Option 2 fails the lean test: a hanging test is a timeout, so the stricter rule still returns 76 for it. It only removes shapes that have no timeout.
- Option 3 only changes the message. The wasted retries stay.
- Option 1 is the only option that uses the missing fact: the same suite timed out in every run.
- Not yet done: no code change is made. The review record keeps this finding as deferred, because it changes the plan's contract.

## Examples

Before, for all options: a test hangs, so its suite times out in each run. The landing script prints a retry line three times. Then it stops with the words `load flap after 3 retries`.

- Option 1, after: the first run times out on the suite named test_x. After the wait, the retry times out on the same suite. The landing script stops with `same suite timed out twice: test_x (likely a hanging test)`.
- Option 2, after: no change for this case. It differs only for a run whose suites all pass but whose status is `failed`, which now stops at once.
- Option 3, after: the same three retries run. The last line reads `load flap after 3 retries (a repeated timeout can mean a hanging test)`.
