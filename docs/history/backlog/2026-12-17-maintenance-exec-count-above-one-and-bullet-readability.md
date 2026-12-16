# Exec counts above one and the continuation bullet's readability

Surface: agents/skills/maintenance/decisions.md (Interactive continuation bullet, line 26)
Driving force: reliability
Added: 2026-12-17

## Open question (answered 2026-12-17)

Answer: option 2, land the typed number of plans, then stop. Recorded in `docs/history/questions/answered/2026-12-17-exec-count-above-one.md` and applied in `agents/skills/maintenance/decisions.md` by commit `da863ad88`.

## Remaining follow-ups

The bullet says unit wording names "one plan or one count". It does not say what an ask such as "exec 3 plans" or "exec the next 3 plans" does. A session that reads it as unit wording stops after one plan. A session that reads it as queue wording continues. Decide the intended behavior, then state it in the bullet.


- Provenance: the bullet cites only the 2026-09-28 plan. Add a dated clause for the queue and unit wording text, and reference AGENTS.md Arming composition instead of restating it.
- Mode token home: the rule that an exec turn records the matched queue wording beside `mode:exec` has no home in agents/skills/maintenance/SKILL.md Mode binding. Add one clause there, or drop the duty.
- Readability: the bullet is one long line with a nested parenthetical. Split the binding rule from the continuation behavior if the one-line budget allows.
- Pinning: no test pins the bullet's decision rules. Prose-only coverage is accepted unless a cheap per-phrase check is wanted.
