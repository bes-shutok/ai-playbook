---
worth: no
reason: declined 2026-11-23 under the meta freeze: adds a match-verification duty sentence to the AGENTS.md Scheduling asks section and a shape rule to the zcode overlay; the witnesses are this repository's own scheduling sessions, with no consumer-project incident
where: agents/skills/maintenance/zcode.md
added: 2026-11-22
---
# Backlog: a pinned day/month cron for an already-past same-day ask silently arms a year-forward fire, and the arming turn wrote no schedule report

- **Skill/step:** AGENTS.md Scheduling asks (verb contract) section; `agents/skills/maintenance/zcode.md` scheduling recipe (runtime overlay mirror)

## Observed versus expected

Observed: at 2026-11-21T16:14Z a session asked to schedule a carrier at "02:30 WET" with no date token, after that morning's 02:30 slot had passed. Its first create attempt died on a schema nit; the second create with pinned cron `30 2 21 11 *` completed silently with nextRunAt 2027-11-21T02:30Z - the year-roll bug live - and the turn then produced no assistant record at all: no automation id, no fire-time report (itself a violation of the scheduling contract's report duty). Only the operator's one-word date correction at 16:16 triggered the patch to the correct next-day slot, verified fixed; no 2027 carrier remains. Sibling sessions arming same-evening asks that same afternoon verified nextRunAt from the create output and reported it - the verification is practiced by some sessions but is not contractual, and the hazard is specifically the pinned day/month form for an already-past time (day-unpinned crons with recurring=false resolved correctly all window). Expected: a scheduling turn that arms a carrier for a named local time verifies the create's returned fire time matches the asked clock time before reporting, repairs a mismatch by patching the cron (or reports the ask unscheduled when unattended), and the runtime overlay names the safe shape for relative-day asks.

## Mechanism

The create API accepts a pinned cron whose slot is past and rolls it a year forward without error; the contract's report duty (reinforced by the landed future-fire-time clause in the completed resume-at plan) surfaces the value only if the turn both reports it and someone reads it - the witnessed turn did neither. A future-but-wrong fire time defeats any "is it future" check; only the match against the asked time catches it.

## Expected

One sentence in the Scheduling asks section: the deciding turn verifies the reported fire time equals the asked clock time (same date) and on mismatch patches the carrier to the intended slot or reports the ask unscheduled; plus the overlay's shape rule (for same-day relative asks prefer the day-unpinned cron with recurring=false, which rolls forward correctly). Both surfaces are text; no machinery.

## Suggested correction

Extend the Scheduling asks section's first bullet with the match-verification-and-repair sentence; mirror it in `agents/skills/maintenance/zcode.md`'s scheduling recipe next to the existing nextRunAt verification notes.

## Evidence

- The witnessed create's year-forward nextRunAt and the missing report, with the operator's one-word repair, from the window's session mining (2026-11-21T16:14-16:16Z).
- Sibling verification practice: three same-afternoon arming sessions each verified nextRunAt from the create output before reporting.
- Stored class witnesses: the runtime memory corpus carries the 2026-10-24 UTC-anchor note ("passed-slot ask silently rolls a YEAR forward") and a 2026-10-29 second live witness.
- The landed future-fire-time clause (completed plan `docs/history/plans/completed/2026-11-21-resume-at-arming-escapes-schedule-at-contract.md`, landing e985f7fa4) adds verb coverage and the report duty but no match verification.

## Rejected alternatives

- Rely on the landed report duty alone: rejected - a 2027 fire time is a valid future value, so no future-fire check catches it, and the witnessed turn skipped the report entirely (evidence basis: this row's Observed section; the completed plan's landed clause).
- Ban pinned day/month crons outright: rejected - absolute-date asks legitimately need pinned fields; the shape rule steers relative-day asks instead of banning a form (evidence basis: the runtime overlay's existing absolute-clock one-shot recipe).
- A validator script diffing asked time against armed cron: rejected under the machinery admission protocol - a two-surface text clause with a practiced mitigation already in the fleet carries this; no second incident class needs machinery (evidence basis: the repository guidelines' Machinery admission protocol section).
