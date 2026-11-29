---
asked: 2026-11-28
for:
  - docs/history/backlog/2026-11-26-required-suite-shard-accounting-flake.md
  - docs/history/backlog/2026-11-28-required-suite-shard-label-wraps-real-failures.md
  - docs/history/prompts/plan/2026-11-28-required-suite-shard-label-misclassification.md
  - docs/history/prompts/plan/2026-11-29-required-suite-zero-failure-flap-retry.md
  - docs/history/plans/2026-11-29-required-suite-shard-label-misclassification.md
answer: "first for \"timeout\" - we shouldn't really stop scripts which are still running just because of timeout which can easily vary depending on the laptop load. Timeout should only be a thing during script updates and testing, noy mandane use And healthiness of the script should be pulable e.g. by its logs (it should produce logs or at least health updates each 30 seconds or so. If counts are wrong and we suspect its because of paralel landings we definetely can rerun but we might consider a pause of 1m as an option before reruning. Actually we can have a typical scaling retry approach here with total max of 10m. Reorder rider: Allow the reorder (Recommended)"
---
# Question: Should the required-suite runner retry its zero-failure load flaps, or does the corpus-side discipline stay the disposition?

## Options

1. **One in-runner retry for the zero-failure flap signature (recommended).** When a shard or suite comes back `accounting_error` with zero failures and zero errors and its accounting flags intact, or `timeout` at the per-script cap with zero failures and zero errors, the runner reruns that one unit once and records the retry in the JSON report, so a load flap stops failing a landing; the cost is new runner machinery, which needs your approval as its admission witness, and one extra rerun (about 60 seconds) when the signature fires wrongly.
2. **Name the existing bounded-retry protocol as the gate's official contract.** Nothing in the runner changes; the runner's contract text and the done-gate wording name the standalone-green-then-clean-full-rerun protocol as sanctioned behavior instead of an undocumented recovery; the cost is that the flap still burns the helper's single retry every time, only now by rule.
3. **Decline; keep the corpus discipline as the disposition.** The lessons corpus already teaches the diagnosis (record counts per attempt, re-run the same inventory clean before believing a flap, invocation refusals cost no retry); nothing changes in the runner and each flap keeps costing one full suite run recovered ad hoc.

## What happened

- 2026-11-26: a code review of the run-placement execution filed the row `docs/history/backlog/2026-11-26-required-suite-shard-accounting-flake.md`: three suites across three runs failed only as shards inside the runner on identical bytes, each green standalone, each with zero real failures (two `accounting_error` classifications, one shard failure set under a long queue wait). The row measured a seen count of 2 at capture.
- 2026-11-28: a lessons-tail landing repeated the class twice in one gate run. The release-skill selftest came back `timeout` at the 60-second per-script cap (58 seconds of run time after an 86-second queue wait) with zero failures and zero errors, and the run's collected count came back 1344 against the previous attempts' 1384 with zero failures; the clean-scratch rerun on the same tree collected 1384 and passed everything, and the landing completed on that rerun. Both instances are recorded as witnesses on lessons #503 and #543.
- 2026-11-28: the measuring command counts 3 touching records in 60 days on the runner's path (excluding the row itself), so the recurrence rule replaces the fix with this question.
- 2026-11-29: the authoring walk declined a second entry on this same surface, docs/history/prompts/plan/2026-11-28-required-suite-shard-label-misclassification.md, under the recurrence rule: the runner's path now carries 5 touching records in 60 days. The declined fix reorders the shard classifier so a worker result carrying real failures or errors classifies as failed before the accounting check (scripts/run_required_test_suite.py:1665), and it leaves the zero-failure flap signature keyed on suite-level totals, so it composes with any option above. Its entry and origin row docs/history/backlog/2026-11-28-required-suite-shard-label-wraps-real-failures.md are removed in the same landing; git history restores both as design input. State in your reply whether the reorder may proceed alongside the disposition you choose.

## Why it matters

The landing helper allows one retry. Today a load flap consumes it: a green landing survives only because an agent diagnoses the flap from run logs and reruns clean, a recovery whose sanction lives in session records, not in the gate. If a second flap follows the first, a green landing stops with the branch kept, and every later run pays the diagnosis again.

## What I tried

- The cause pass traced the failure to a classification gap introduced on 2026-11-20 (commit 84b29bb66, the maintenance-loop hardening stream, which added the per-script cap and the exactness accounting together): the classifier reads a shard's counts and marks `accounting_error` when they do not reconcile, but nothing consumes that class or a zero-failure timeout as a load signal, so every loaded window turns harness noise into a gate failure. The fix level is cause: consume the zero-failure signature at the runner, or name the existing recovery as the contract.
- The delete option was checked: removing the cap and the accounting would return the landing path to uncapped full runs (about 5 minutes, deterministic in the 2026-11-22 measurement) and lose the cap's protection against a wedged suite, so keep-and-narrow beats remove.
- The admission check: option 1 adds runner machinery and option 2 adds a duty sentence; no incident from a project outside this repository witnesses either, so your answer to this question is the qualifying approval the admission protocol requires.
- Because the recurrence rule fired (3 touching records in 60 days), this walk asks you instead of landing the fix.

## Examples

- Option 1: a shard returns `timeout` with zero failures after a long queue wait; the runner reruns that shard once, reports the retry in the JSON report, and the landing proceeds if the rerun is green; a real failure still stops the landing as today.
- Option 2: the runner stays as it is; the contract text says the clean full rerun is the sanctioned recovery; an agent reruns by rule instead of by judgment, and the flap still costs the one retry and one full suite run.
- Option 3: nothing changes; this question closes as declined and the row keeps its corpus-side pointers.

## Words used

- required-suite runner: `scripts/run_required_test_suite.py`, the script whose inventory is the landing and done-gate test command.
- shard: one suite's run inside the worker fleet, split when the suite is large.
- accounting_error: the outcome the classifier prints when a shard's process finished but its counts do not reconcile (worker flag, exactness, collected-versus-executed counts).
- timeout: the outcome the classifier prints when a shard or suite passes its deadline; with zero failures it is the load-flap arm of the signature.
- zero-failure flap signature: an `accounting_error` or a cap `timeout` whose failures and errors are both zero and whose accounting flags are intact; the report shape that says the harness, not the suite, failed.
- per-script cap: the 60-second wall a suite gets inside the runner; the full run gets 270 seconds.
- bounded repair: the discipline that allows one retry of a blocked gate and keeps the branch on a stop.
- admission witness: the approval a new gate, validator, or duty sentence needs under the repository guidelines' Machinery admission protocol; an incident from another project or your answer to a question file.
- touching records: backlog reports and plans from the last 60 days whose first lines name a surface, counted by `scripts/cause_check.py seen`.
