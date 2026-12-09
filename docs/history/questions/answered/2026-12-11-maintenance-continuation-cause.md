---
asked: 2026-12-11
for:
  - docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md
answer: "1"
---
# Question: Can you provide the maintenance turn trace so I can locate why it stopped?

## Words used

- **Maintenance turn:** one run that surveys work and makes guarded execution or authoring decisions.
- **Turn trace:** the dated session record showing decisions, queue checks, stops, and work completed.
- **D-17:** the standing rule to continue normal lane decisions after each completed pick.
- **Lane:** the execution or authoring path chosen for a piece of work.
- **Cause pass:** the history and evidence review used to find why a reported problem occurred.
- **A2:** the cause-pass outcome used when no cause can be supported by evidence.
- **T1:** the recurrence trigger, met when the history count is at least three.
- **`$maintenance exec`:** the operator's interactive request to run maintenance in execution mode.
- **`5ff36f45a24ddd6fd9e56b9c97b3c5aa9bda9df0`:** the commit mistakenly cited by the earlier backlog draft.
- **`agents/skills/maintenance/SKILL.md`:** the maintenance skill's main instruction file.
- **`agents/skills/maintenance/codex.md`:** the maintenance skill's Codex-specific instruction file.
- **`docs/history/plans/completed/2026-11-21-maintenance-codex-false-stop.md`:** an earlier completed plan about a maintenance false stop.
- **`docs/history/plans/completed/2026-11-21-maintenance-continuous-through-queue-or-quota.md`:** an earlier completed plan about continuing through eligible work.
- **`docs/maintenance/operator-directives.md`:** the file that records standing operator directives.
- **`seen: 48`:** the history count returned when this cause pass was checked.

## Options

Recommended: Option 1, provide the turn trace.
Why: The current written rules already require continuation, and only the trace can show where this run diverged.

1. **Provide the turn trace or its relevant excerpts.** I will locate the decision point and propose a supported correction. Cost: finding and sharing the record takes time.
2. **Close this as an unverified rule-compliance report.** I will keep the symptom but make no repository change. Risk: a missing recovery path could remain undiscovered.

## What happened

On 2026-12-11 the operator reported an interactive `$maintenance exec` run that stopped after one completed plan. The trace was not in the repository. An earlier draft cited commit `5ff36f45a24ddd6fd9e56b9c97b3c5aa9bda9df0`. That commit archived an unrelated plan. The scheduler state file was last updated on 2026-12-09. It cannot establish the queue or carrier state on 2026-12-11.

The current rules say to continue. The “Capability gap” section in `agents/skills/maintenance/SKILL.md` directs a new survey and guarded lane decision when a parent-carrier primitive is missing. `agents/skills/maintenance/codex.md` requires normal lane decisions after each completed pick under D-17. The directive is in `docs/maintenance/operator-directives.md`.

## Why it matters

If the run stopped while eligible work remained, maintenance lost time. If the queue was empty or a guard applied, the stop may have been correct. Without the trace, a change could strengthen the wrong step or add an unnecessary rule.

## What I tried

The cause check reports `seen: 48` for the maintenance surface. Recurrence trigger T1 applies. History includes `docs/history/plans/completed/2026-11-21-maintenance-codex-false-stop.md` and `docs/history/plans/completed/2026-11-21-maintenance-continuous-through-queue-or-quota.md`. Those changes addressed earlier false stops at lane-decision and capability ordering. Current rules require continuation after each pick. The operator selected Option 1. I recovered the session ending, which cites unavailable automation creation and a claim-held next execution plan. A later turn says the queue should have been checked. The trace has no fresh lane census, so the eligible set and deeper cause remain unverified.

| Branch | Evidence and check | Disproof | Result |
| --- | --- | --- | --- |
| A missing continuation or carrier-recovery rule caused the stop. | The current skill text directs a fresh guarded decision after a pick and after a carrier gap (`agents/skills/maintenance/SKILL.md`, “Capability gap”; `agents/skills/maintenance/codex.md`, “Continuation and context”). | A rule-compliant exit with no eligible work would disprove this branch. The trace contains no such exit, but lacks a fresh census. | Not established. |
| The session stopped at a specific guard, tool refusal, or mistaken decision. | The recovered ending names the unavailable create tool and claim-held next execution plan. A later turn says the queue should have been checked. | A fresh census could show there was no other eligible work. No census was found. | Proximate decision error identified; deeper cause remains unverified. |

Self-made check: the maintenance session owns the lane choice. The unavailable create tool blocks re-arming, not an in-session survey. Deleting continuation guidance would weaken required behavior.

Options considered:

- Add a new exit validator at mechanism level. Rejected: no census proves which target was eligible, and this incident alone does not admit new machinery.
- Keep the existing continuation rules and record the decision-path failure. This avoids changing a rule that already states the required behavior.
- Remove continuation guidance at cause level. Rejected: directives and prior plans depend on it.

The trace supports a proximate decision error, but not a deeper cause. The lane census is missing. This remains A2. The earlier plans should prevent this class when followed. The trace does not show why the session failed to apply them.

## Examples

- Option 1: Before: the stop is reported, but its decision path is unknown. After: the trace identifies missing automation creation and a claim-held execution target, but has no cross-lane census.
- Option 2: Before: the stop is reported, but its decision path is unknown. After: the backlog records an unverified report with no code or instruction change.
