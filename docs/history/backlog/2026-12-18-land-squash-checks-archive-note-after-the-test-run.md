---
worth: yes
reason: land_squash.sh checks that an archived plan has an execution note only after it has run the whole test command, so a missing or misnamed note costs one full test run (about 5 minutes) per attempt before the refusal
where: scripts/land_squash.sh (the attempt loop: run_tests, lean_check, archive_checks), agents/skills/execute-plan/archive-and-cleanup.md (Phase 4 note name)
added: 2026-12-18
seen: 1
level: mechanism
---

# Backlog: the landing script checks the archive execution note after the tests

## Observed versus expected

Expected: a refusal that needs no test result comes before the test run, so the operator learns about it in seconds. Observed: in one landing, two attempts each ran the full test command (261 s and 289 s) and then stopped with `archive without an execution note`. The first attempt had no note. The second had a note, but its file name used the plan name without the `-completed` suffix. The check derives `<slug>` from the archived file name (`...-completed`), so the note `...-plan-review-<plan>-exec-r1.md` did not match.

The loop order is `prepare`, `run_tests`, `lean_check`, `archive_checks`, then the merge. `archive_checks` reads only file names and the reviews homes, so it does not depend on the test result.

## Source

The execution of plan `2026-12-18-landing-stop-early-on-hanging-test` (landing refusals, 2026-12-18).

## Options

- Run `archive_checks` (and `lean_check`) before `run_tests`, so a refusal that needs no test result comes first. Keep both checks after `prepare`, because they read the squashed tree.
- Keep the order and let the Phase 4 text name the exact file name rule, with the `-completed` suffix, so the first note is right.
- Do both.

## Open

- Whether `lean_check` can also move ahead of the tests. It reads the squashed plan files, so it probably can.
- Whether `archive-and-cleanup.md` should define `<slug>` (the archived plan file name without its date prefix, in lowercase, including `-completed`) next to the note name.
