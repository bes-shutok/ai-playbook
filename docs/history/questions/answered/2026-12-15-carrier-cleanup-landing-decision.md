---
asked: 2026-12-15
for:
  - docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md
answer: "2"
---

# Question: Should the carrier cleanup rule land now, wait for the live check, or be dropped?

## Words used

- **Carrier**: a scheduled task that wakes the maintenance loop again at a set time.
- **Cleanup rule**: the rule in the Carrier section of `agents/skills/maintenance/claude.md` that retires a spent carrier and sweeps leftover folders.
- **Spent carrier**: a carrier that has already run, so it will not wake again.
- **Leftover folder**: a task folder on disk that stays after its carrier is gone.
- **Task id**: the name a carrier is created under. The name stays blocked until its folder is removed.
- **Last-run field**: the connector's record of when a carrier last ran. The rule's delete decisions depend on it.
- **Wake-time field**: the connector's record of when a carrier is set to wake.
- **Live check**: a real create, wake, and delete run on the connector. The user owns it.
- **Keep set**: the carriers the sweep must not delete.
- **Re-list**: a second listing of carriers, taken after a delete, to confirm the change.
- **Growth**: the number of lines and bytes the rule adds to `claude.md`.
- **Approved growth**: the size the operator approved in the earlier net-growth question, about 8 lines.
- `agents/skills/maintenance/claude.md`: the Claude overlay that holds the cleanup rule.
- `review-hold/maintenance-carrier-payload-left-on-delete`: the unlanded branch that holds the cleanup rule.
- `dae06af76`: the head commit that the final review round checked.

## Options

Recommended: Option B, hold the rule until the live check confirms the last-run field.
Why: The rule's delete decisions depend on that field, and no live check has run. Landing first would run unverified deletes in production.

1. **Land now.** Land the rule, archive the plan, and keep the backlog row open for the live check. Cost: the rule runs its deletes before the field is verified. The growth is 10 lines against 8 approved. Risk: if the field means something else, a live carrier could be deleted with no warning.
2. **Hold until the live check.** Keep the rule on the held branch. Land it after the user's live check confirms the field. Cost: blocked task ids stay blocked until then, and the branch stays open. Risk: low, because nothing runs unverified.
3. **Drop the rule.** Remove the rule. Retired carriers keep their folders, and their task ids stay blocked. Cost: no cleanup at all. Risk: none to the loop.

## What happened

- Review round 4 found no blocking findings on head `dae06af76`. The final review is complete.
- The rule adds 10 lines and 4,043 bytes to `agents/skills/maintenance/claude.md`. The operator approval priced about 8 lines. The growth now exceeds that approval.
- The rule's deletes depend on the connector's last-run and wake-time fields. Their meaning is unverified. The user owns the live check, and it has not run.
- Non-blocking residuals remain. The sweep's leftover-folder branch does not apply the keep set or the id check. A truncated re-list is not refused.

## Why it matters

The rule can delete the wake that keeps the maintenance loop running. A wrong delete stops the loop with no warning. Holding the rule keeps the loop safe, but it leaves task ids blocked for longer. Dropping it leaves them blocked for good.

## What I tried

- Cause pass: the deletes trace back to one field the connector returns. The rule depends on that field's meaning, and no live check has confirmed it.
- Landing now keeps the cleanup working sooner, but it accepts the unverified field.
- Holding costs time only. It does not add operator steps.

## Examples

- **Option 1, before:** a carrier's last-run field means something else. **After:** the rule deletes a live carrier, and the loop stops.
- **Option 2, before:** the live check confirms the field. **After:** the rule lands, and the sweep clears leftover folders.
- **Option 3, before:** a retired carrier leaves its folder. **After:** the task id stays blocked, and nothing clears it.
