---
worth: yes
reason: a landing that carried a panel receipt left main's required suite red, so every later landing through the helper failed until a one-line repair landed
where: agents/skills/maintenance/SKILL.md
added: 2026-11-26
seen: 35
level: mechanism
---
# Backlog: a panel-reviewed landing left main's required suite red until a one-line repair

- **Skill/step:** landing through `scripts/land_squash.sh` with `mise run test:required` (repository guidelines, "Machinery admission protocol", the ad-hoc arm's panel receipt); the `self-heal` bullet of `agents/skills/maintenance/SKILL.md` as read by `scripts/test_maintenance_d17_continuation_scenarios.py`

## Observed versus expected

Observed (2026-11-26, playbook repo): commit 7bcb28eec (16:35 UTC, "docs: link cleanup reports to lesson 424", carrying an `Ad-hoc-panel-pass` receipt line) reworded the `self-heal` bullet of the maintenance skill's Integration Points section. The test file reads that bullet at import time by its opening words and pins two duty phrases, so from that commit the file failed to load (StopIteration at collection) and `mise run test:required` was red on main. One later landing attempt through `scripts/land_squash.sh` failed at its test step on the same day at about 17:00 UTC with 1,376 tests collected instead of 1,389, and the collection error was reproduced on plain main at 7bcb28eec. The operator chose a repair: it restored the pinned opening words and the two phrases in that one line and kept the new cleanup pointer, and the 13 tests loaded and passed again in its worktree. The repair landed the same day at 21:13 UTC as commit 22cbb2625, where the required suite passed with 1,389 of 1,389 tests; main had been red for about four and a half hours.

Expected: a landing that passes the required suite leaves main green for the next landing.

## Why it keeps happening

Why chain: a landing failed at the test step with a smaller collected count (symptom); a pin that is read at import time turns a wording change in a skill file into a collection error for a whole test file, so one reworded line removes 13 tests from the inventory and fails every later landing (mechanism); the cause is not established from the evidence, because how 7bcb28eec passed its own landing is not recorded (its message names no test command), and this row does not guess it (cause).

Seen: 1 for this outcome. The `seen: 35` figure above is the 60-day surface count for the two paths (many rows and plans cite the maintenance skill file), not a count of this outcome.

## Suggested direction

None proposed: this row records the proven outcome only. A cause pass owns the next step (which test command ran at that landing, and whether the failure was seen and landed past); no machinery is proposed here.
