---
worth: maybe
reason: land_squash.sh copies the test output with a pipe to tee, so a process that a timed-out suite leaves running and that still holds the pipe keeps the landing waiting past its deadline and retry cap
where: scripts/land_squash.sh (run_tests)
added: 2026-12-18
seen: 1
level: mechanism
---

# Backlog: the output copy in land_squash.sh can wait on an orphan process

## Observed versus expected

Expected: the landing script never waits longer than its deadline for the test command. Observed (review r1 of the hang-stop plan, risk worker, reproduced): `(cd "$WT" && bash -c "$TEST_CMD") | tee "$SIDE"` ends only when every holder of the pipe closes it. A test descendant that outlives the test command (for example a background `sleep 8`) kept the pipeline blocked for 8 s after the command returned. The exit code, the hang check, the retry cap and `LAND_SQUASH_DEADLINE_SECS` are all read after the pipeline returns.

## Source

Code review r1 of plan `2026-12-18-landing-stop-early-on-hanging-test` (finding F1, Medium, not blocking). The plan fixed the capture as a transparent `tee`, so a change is a design change.

## Options

- Have the runner write its summary line to a file named by an env var, and drop `tee`.
- Send the test output to the side file and replay it with a bounded `tail -f`, stopping the replay shortly after the command exits.
- Keep `tee` and accept the wait.

## Open

- Whether the wait has been seen in a real landing. Reopen when a landing hangs after a suite leaves an orphan process.
