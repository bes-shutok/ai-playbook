---
asked: 2026-12-14
for:
  - docs/history/backlog/2026-12-14-maintenance-carrier-payload-left-on-delete.md
  - docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md
answer: "Approve, author plan (Recommended)"
---

# Question: Should the maintenance text grow by a few lines so a deleted carrier also loses its payload folder?

## Words used

- **Carrier**: the scheduled task that wakes a maintenance run again.
- **Payload**: the prompt file that the create call writes in the scheduled-tasks folder for a carrier.
- **Retirement record**: the state-file note that a session writes before it deletes its own carrier.
- **Net growth**: more text added to the maintenance files than removed.
- **Lean claim**: the plan promise that the harness grows by zero lines or fewer.
- `agents/skills/maintenance/claude.md`: the Claude runtime overlay that owns the Carrier section.
- `agents/skills/maintenance/state-file.md`: the module that owns the scheduler state file rules.
- `SKILL.md`: the payload file inside the task folder.
- `Resolution: operator`: the plan header line that says an answered question decides the plan.
- **Leftover folder**: a task folder that stays on disk after its task is deleted.

## Options

Recommended: Option 1, approve the small growth and author the plan.
Why: The leftover folder is a real defect. Six review rounds of the held patch show no way to close it with fewer lines.

1. **Approve the small growth.** The plan adds one ordered cleanup rule to the Carrier section. It adds one note prefix, with its writer rule, to the state-file module. The plan uses `Resolution: operator` and names this file. Cost: about 8 lines in the overlay (measured on the held patch) plus a few in the state-file module (estimate).
2. **Offset by deleting text.** The plan must delete as many harness lines as it adds. Cost: the plan carries unrelated deletions, and no witnessed candidate exists yet.
3. **Hold the item.** No plan is written. The leftover folders stay, and a later turn can read one as work. Cost: the defect stays open.

## What happened

- On 2026-12-14 a maintenance run deleted its one-shot carrier. The delete call removed the task. The task folder, with its `SKILL.md`, stayed on disk under the scheduled-tasks home.
- Two leftover folders were seen: a probe folder from 2026-11-20 and a worker-decisions folder from an execution child.
- An ad-hoc patch on branch `review-hold/maintenance-carrier-payload-left-on-delete` added 8 lines to `agents/skills/maintenance/claude.md`. Six review rounds did not land it. The panel found no ownership gate, no record shape, and a delete that ran before the local checks.
- The prompt entry `docs/history/prompts/plan/2026-12-14-maintenance-carrier-payload-left-on-delete.md` routed the item to the plan lane.

## Why it matters

A leftover payload is a prompt file with no owner. A later turn that lists the folder could read it as work. A cleanup rule without an ownership gate could delete a live carrier instead.

## What I tried

The cause is that no step owns the payload after the delete. The overlay has no rule for it. The lean test needs zero net lines on the harness. A dry patch of the smallest safe rule added 8 lines in the overlay alone. The state-file note prefix comes on top. Option 2 needs a witnessed deletion elsewhere, and none exists. Option 3 leaves the cause in place. So no lean option fixes the cause, and the first ask condition holds.

## Examples

- Option 1: before, a deleted carrier leaves its folder. After, a run that passes the ownership gate removes the folder and records it. A run that fails the gate deletes nothing and reports.
- Option 2: before, as above. After, the same rule lands together with deletions that this plan has to find first.
- Option 3: before and after are the same; the folder stays.
