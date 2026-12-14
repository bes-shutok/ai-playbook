---
worth: yes
reason: the done skill's canonical landing call takes a free-form test command, and the repository's required-suite runner refuses to start without its test virtual environment, so a closeout lands only after two failed attempts
where: agents/skills/done/SKILL.md
added: 2026-12-14
seen: 61
level: cause
---
# The landing test command has no source that carries the test environment

## Observed versus expected

Observed (2026-12-14, a plan-authoring closeout in a Claude-runtime session): the done skill's Step 3 says to pass the repository's required tests to `land_squash.sh land --test-cmd`. The session passed `python3 scripts/run_required_test_suite.py --workers 4`. The helper stopped before the lock with "tests failed", and the runner's own message said to run it with the configured test virtual environment active. A second attempt through `scripts/py_guard.sh` failed the same way. The third attempt, with `AI_PLAYBOOK_TEST_VENV` set to the test environment's bin directory, passed and landed. No skill text names the variable or the environment path; the only mentions are in the runner and its tests.

Expected: the closeout runs the landing test command once. The test command, with its environment, comes from one source that done reads (a facts key or a repo script), not from the session's memory.

## Why it keeps happening

The done skill says "give the test command the repository's own required tests" and leaves the command to the session. The repository's runner needs an environment variable the session cannot see from the skill text. Each closeout therefore rediscovers it from a failure. A failed landing stops before the merge lock, so the cost is turns and a three-minute suite run per attempt, not damage.

## Remedies (for investigate)

- Add a facts key for the landing test command (or its environment), and have done Step 3 read it.
- Or give the runner a documented wrapper that sets its own environment from the facts document, so `--test-cmd` is one stable string.
- Keep the helper's refusal as it is; it caught the gap.

## Witness

One witness, 2026-12-14, a plan-authoring closeout. The same session also resolved the suite policy: the facts document says `focused-never-full`, which the execute-plan skill reads, while done Step 3 says default to the full inventory. The session ran the full inventory. That reading is a second open question for the same step.
