---
worth: yes
reason: the turn-start discharge of a parked re-arm depends on a create emission the session can silently fail to produce, so the loop stays dark across a quota reset with no successor armed and a full allowance window idles
where: agents/skills/maintenance/zcode.md
added: 2026-11-25
seen: 73
level: cause
---

# Backlog: automation-born re-arm discharge create never emits (listing loop), leaving the loop dark across the reset

## Observed versus expected

**Observed:** the 06:41 WET 2026-11-25 one-shot exec fire (own spawner lingered completed, create primitive present, update/delete absent) classified darkness state-first, read the paired payload copy, and then degraded: its automation-primitive emissions produced five `CronList` calls and zero mutations instead of the decided create. The rearm-loop listing guard fired, the bound was recorded in `rearm_note` (token `rearm-loop-listing-guard`), and the discharge was abandoned. Consequence chain: the parked re-arm survived (correct), but the reset-anchored successor for the 08:00:45Z reset was suppressed by the same emission failure, the `pending_dispatch` park could not take the decided execution dispatch either (slot occupied), and the post-reset window idled from 08:00 to at least 08:06Z with full allowance and eligible work. The design inputs (state fields, payload copy, recipe) were all correct and on disk; the failure was purely at the emission boundary - the session never got from "decided" to "primitive call emitted".

**Expected:** a decided re-arm (or reset-anchored successor) reaches a primitive emission or a durable park in the same touch, deterministically: the emission step is the first automation call after the state-first decision (no intervening listing unless a duty mandates it as decision input), and when the emission cannot be produced, the bound recorded names the emission defect so the next capable session (a fresh chat, which is always create-capable) re-derives from the payload copy and emits without re-deciding. The indefinite-operation direction (answered question file `docs/history/questions/2026-11-24-loop-parent-indefinite-backbone.md`: "until no tasks or 5h limit, in latter case just schedule right after 5h") requires this leg to be reliable; today a single emission defect darkens the whole post-reset window.

## Evidence

Witnessed 2026-11-25 06:41-06:45Z by the automation-90c1465b fire (turn note `__turn_note_2026-11-25T06_5x` in `.ai-playbook/scheduler-state.json`; memory record `exec-0641-automation-90c1465b-20261125`): five listings, zero mutations, bound token recorded, payload copy `docs/tmp/future-plan-prompts-2026-11-24-rearm.md` untouched on disk, no carrier armed before or after the 08:00:45Z reset. Class adjacency (distinct failure modes, same continuity goal): `docs/history/backlog/2026-11-24-carrier-fire-failure-silent-gap.md` (fire-time failures), `docs/history/backlog/2026-11-22-rearm-on-touch-live-bound-skip-gap.md` (bound witness erasure by the script's clear).

2026-11-25 ~19:15Z adjacency (idle-leg availability flap, friction-audit delta): OffPeakCreate refused again on exhausted idle-time task quota while discharging the retained friction-audit park (third state in one day: 13:02Z refusal, 16:17Z recovery, 19:15Z refusal); the in-session fallback leg engaged per the consult's ordered walk. Delta-wide OffPeakCreate error rate 6/17 (35.3%) in `.ai-playbook/friction-audit/counts.json`.

2026-11-26 07:31Z adjacency continuation: the flap persists into the next audit delta - OffPeakCreate 4/4 errors overnight (3x idle-time quota exhausted, 1x model not in the allowed list) in `.ai-playbook/friction-audit/digest.md`; two of those refusals fell inside this recovery's own consult walk, and the friction-audit log phase completed the same hour via per-day staging chunks (row docs/history/backlog/2026-11-26-friction-audit-log-phase-whole-delta-rss.md).

## Environment context

Runtime: ZCode automation-born session (one-shot spawner lingered completed; create present, update/delete proven-absent). Surfaces: the turn-start carrier re-arm duty and the lingered-spawner reactivation re-arm in `agents/skills/maintenance/zcode.md`; the rearm-loop listing guard it defers to.
