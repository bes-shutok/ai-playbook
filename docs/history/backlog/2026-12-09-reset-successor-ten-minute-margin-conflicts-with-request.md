---
worth: yes
reason: generic quota instructions route through a ZCode-named scheduling file and impose a ten-minute delay even though the operator requests a near-immediate reset successor; runtime adapters have different carrier capabilities
where: agents/skills/maintenance/zcode-scheduling-primitives.md (Reset-anchored successor); agents/skills/maintenance/quota-policy.md (mid-run wall arm); agents/skills/maintenance/claude.md; agents/skills/maintenance/codex.md; agents/skills/maintenance/zcode.md; agents/skills/maintenance/decisions.md; agents/skills/maintenance/template-authoring.md; agents/skills/maintenance/SKILL.md; agents/skills/maintenance/scheduling.md; agents/skills/maintenance/zcode-dispatch-ladder.md; agents/skills/maintenance/zcode-quota-effort.md; agents/skills/maintenance/zcode-recurring-recipe.md
added: 2026-12-09
seen: 23
level: cause
---
# Reset successor timing still adds ten minutes

## Observed versus expected

The reset-successor rule schedules at the probe's timestamp plus ten minutes. The operator requests the continuation right after the five-hour limit, with one second for safety. The shared instruction points to a ZCode-named scheduling file, while runtime adapters have different carrier capabilities. The current Codex adapter has no verified timed-create operation, so this toolset cannot arm a timed successor.

Expected: keep shared quota decisions in the shared policy and name each runtime's carrier rules by runtime. Where timed creation is verified, resume one second after the verified reset time. Never schedule before reset. If a runtime lacks a verified timed-create operation, follow its documented fallback without claiming a timed wake.

## Why it keeps happening

The shared rule keeps its ten-minute margin and points to a ZCode-named file for scheduling details. It does not separate shared reset timing from runtime-specific carrier behavior.

## Options

- Use a one-second margin after the verified reset time when the runtime can verify scheduler precision and re-probe quota. This leaves a brief delay for safety.
- Keep the ten-minute margin. This preserves the established safety buffer but leaves ten minutes of unused time after each five-hour window.
- Keep shared timing policy separate from each runtime's carrier rule. This makes capabilities explicit but requires updating every current runtime overlay and reference.

Not fixed now: the existing margin is an adopted safety rule. The operator's answer approves a one-second margin and calls for runtime-specific rules. The policy change still needs an approved, reviewed plan.

Sources: `agents/skills/maintenance/zcode-scheduling-primitives.md`; `agents/skills/maintenance/quota-policy.md`; `docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md`.

Why it keeps happening: the generic margin remains the default even when the operator's requested post-reset timing is tighter.

capture hygiene: scan not applicable (private owning repository)
