---
worth: later
reason: the operator chose to wait for a second case before adding any check
where: agents/skills/maintenance/template-authoring.md, agents/skills/plans/handoff-and-done.md, agents/skills/maintenance/claude.md
added: 2026-12-13
seen: 49
level: mechanism
---
# An in-session authoring turn can skip its closeout duties without any check

## Observed versus expected

**Observed:** on 2026-12-13 an in-session authoring turn landed its plan with the landing helper and wrote one state note. It skipped the done skill (so learn did not run), the gist report before the first review round, and the closing `mode:` and `loop-liveness:` lines.

**Expected:** the duties of the authoring closeout run, or the turn reports each one it skipped.

## Why it keeps happening

The duties are prose spread over several modules. Plan readiness and the landing helper check none of them, so a turn under quota or context pressure drops them and still looks complete.

## Decision (2026-12-14)

Wait for a second case, then add a dated note here. Answer: `docs/history/questions/answered/2026-12-13-enforce-authoring-closeout-duties.md`.
