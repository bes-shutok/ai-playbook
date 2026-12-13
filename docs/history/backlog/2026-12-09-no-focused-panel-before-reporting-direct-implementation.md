---
worth: yes
reason: after a direct (non execute-plan) implementation of a multi-file change the agent reported the work done without running the focused review panel, and the user had to ask for it ("we should always do that"); the only written rule covers review fixes (receiving-review Focused panel pass) and execute-plan Phase 3, not a plain implementation request
where: docs/AGENTS.md hard rules and agents/skills/receiving-review/SKILL.md (Focused panel pass) or a new always-on line
added: 2026-12-09
seen: 3
level: cause
---
# No rule asks for a focused review panel before a direct implementation is reported done

## Observed versus expected

Observed: the agent completed and reported a multi-module change without a panel review. The user asked for the review. The panel found defects the original checks missed.

Expected: any non-trivial implementation outside execute-plan gets a focused panel over its final diff before the agent says it is done, without the user asking.

## Why it keeps happening

The panel duty lives only in review-fix flows and execute-plan Phase 3. A plain "implement X" request enters neither, so no rule fires. Possible cause: the trigger is tied to a workflow name, not to the change size.

## Second witness (2026-12-13)

A plan was implemented directly in a maintenance session and reported done; the user asked whether execute-plan and reviews had run. A focused panel ran only afterward and found a Medium. Same entry route, so the trigger is still tied to a workflow name and not to change size.

## Third witness (2026-12-14, exec session)

Three plans were implemented or closed out in one exec turn without the review gate the plan's own closeout requires. The first plan's test-first change was reported done after an inline self-review. Two archive closeouts recorded an inline self-review in place of the execute-plan Phase 3 review loop, and each closeout note says so. No focused panel ran for any of the three. The gate that would have caught this is the same one this item already names. The trigger is still tied to a workflow name, not to the closeout gate that the plan itself requires.
