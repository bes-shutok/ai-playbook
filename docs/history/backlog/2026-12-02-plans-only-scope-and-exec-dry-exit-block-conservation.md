---
worth: yes
reason: arming-time composition leaves legacy Plans-only clauses in the residual hard-boundary arm and template-execution forbids switched-lane authoring/investigate at dry exit, directly contradicting decisions.md:27 fall-through and SKILL.md:32 starvation switch
where: agents/skills/maintenance/zcode-dispatch-ladder.md
added: 2026-12-02
seen: 18
level: cause
---
# Backlog: legacy Plans-only scope clauses and exec dry-exit prohibition block indefinite conservation

## Problem

Two operative maintenance surfaces directly contradict the landed Exec-mode fall-through (`agents/skills/maintenance/decisions.md:27`) and Starvation switch (`agents/skills/maintenance/SKILL.md:32`), causing scheduled execution sessions to exit 0/1 with almost their entire five-hour quota window unused whenever top-level `docs/history/plans/` is empty:

1. `agents/skills/maintenance/zcode-dispatch-ladder.md:11` (the arming-time composition duty, added by `docs/history/plans/completed/2026-11-29-carrier-payload-cap-wording-normalization.md` at `449154450`) lists `"1 plan"`, `"stop when it has landed"`, and `"if no plan is dispatchable, stop"` in its report-only vocabulary, but omits the legacy scope-stop phrases `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"`. Because the same paragraph states that any unmatched stated clause keeps its hard reading, every arming session stamps `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"` as hard scope constraints in the armed payload, even though the motivating plan's own `## Why` example specifically targeted `"Plans only: if no plan is dispatchable, stop with a report"` so the carrier would continue through switched-lane reach.
2. `agents/skills/maintenance/template-execution.md:154-156` scopes `WORK-CONSERVATION CONTINUATION DUTY` to D1's plans segment and states under `SCOPED DRY-EXIT REPORT DUTY` that `"this duty is report-only: it adds no investigate conversion and no in-session authoring to the execution lane"`. That prohibition contradicts both `agents/skills/maintenance/decisions.md:27` (plans-scoped exec asks fall through on `exec-plans-segment-exhausted` to exec prompts and ad-hoc items, then compose with the starvation switch) and `agents/skills/maintenance/SKILL.md:32` (an exec-mode starvation switch uses D2 and lifts its exclusion for that turn, including full-corpus investigate conversion when authoring inputs are empty).

## Evidence

- Observed 2026-12-02 02:40 WET (`automation-4f714870-fd37-4e65-bd62-9464c616128e` and twin `automation-c2f108c3-18e1-4e17-ba02-6408cb560d28`): primary quota probe read `1.0%` used (`298` minutes remaining, `pause_decision: continue`), top-level `docs/history/plans/` held 0 open plans, while `docs/history/prompts/plan/` held 1 unclaimed entry (`2026-12-02-plan-review-boundary-evidence.md`), `docs/history/prompts/exec/` held 6 ready entries with live origins, and `docs/history/backlog/` held 21 uncited `worth: yes|later` rows. Both carriers stood down 0/1 with a scoped dry-exit report because their armed payloads preserved `"Plans only"` as a hard boundary and `template-execution.md:156` forbade switched-lane authoring/investigate.
- Observed 2026-12-02 03:00 WET (`automation-f9c9b344-85e2-4179-9c45-56660389e968`, reshaped to bare `$maintenance exec`): also took a scoped dry exit 0/1 on 0 open plans without falling through to exec prompts, ad-hoc items, or D2 authoring.
- Landed rules contradicted: `agents/skills/maintenance/decisions.md:27` (`exec-plans-segment-exhausted` fall-through + starvation switch composition, updated in `5a5e9bac3`), `agents/skills/maintenance/SKILL.md:32` (`Starvation switch`), and operator approvals `docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md` and `docs/history/questions/answered/2026-11-29-carrier-payload-cap-wording.md`.

## Suggested fix

Align both surfaces with `decisions.md:27` and `SKILL.md:32` with zero or fewer net non-test harness lines:
- In `agents/skills/maintenance/zcode-dispatch-ladder.md:11`, classify `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"` in the plans-first preference class (`exec-plans-segment-first` fall-through per `decisions.md:27`) rather than the hard-boundary residual arm, keeping only explicit ceiling/ordinal caps (`"at most N"`, `"stop after the first"`) hard.
- In `agents/skills/maintenance/template-execution.md:154-156`, replace the plans-segment-only wording and the `"adds no investigate conversion and no in-session authoring"` prohibition with direct deference to `decisions.md:27` (intra-lane fall-through to exec prompts and ad-hoc items, then `SKILL.md:32` starvation switch to D2 authoring and `template-authoring.md` dry-exit investigate conversion).

## Why not fixed now

Filed during an interactive root-cause analysis and investigation pass; edits to maintenance skill surfaces require a dedicated plan and review panel.

## Why it keeps happening

Symptom: scheduled exec carriers exit 0/1 with ~298 minutes of fresh 5h quota remaining while prompts and backlog items wait on disk. Mechanism: `zcode-dispatch-ladder.md:11` leaves legacy scope-stop phrases in its hard-boundary residual arm and `template-execution.md:156` forbids switched-lane authoring/investigate at dry exit. Cause: the 2026-11-29 normalization plan (`449154450`) and 2026-12-01 urgency-selection update (`5a5e9bac3`) updated `decisions.md` without aligning the closed token vocabulary in `zcode-dispatch-ladder.md` or deleting the older report-only prohibition in `template-execution.md`.
