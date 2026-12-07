---
asked: 2026-12-07
for:
  - docs/history/backlog/2026-12-06-lean-check-no-operator-ack-surface.md
  - docs/history/plans/2026-12-07-lean-check-operator-approval-input.md
answer: "1"
---
# Question: Should the landing check accept explicit operator approval for small net growth?

## Words used

- **`scripts/cause_check.py`**: the script that checks causes and whether a plan adds harness lines.
- **`lean-check`**: the part of that script that refuses positive net growth in non-test harness lines.
- **A1**: the rule for asking when no cause fix avoids new machinery or harness growth.
- **T1**: the recurrence rule that starts a cause pass at three or more matches.
- **T2**: the trigger for machinery built by the harness that needs more machinery to fix.
- **T3**: the trigger for a fix below the deepest cause named in the why chain.
- **T4**: the trigger for a cause fix that must cross the item's stated scope.
- **Harness**: the scripts and agent instructions that run this project's work.
- **Machinery**: a gate, check, validator, receipt, seal, pin, ledger, or required duty sentence.
- **`docs/history/backlog/2026-12-06-lean-check-no-operator-ack-surface.md`**: the backlog record for this issue.
- **`docs/history/plans/completed/2026-11-22-root-cause-gate-completed.md`**: the plan that introduced the growth check.

## Options

Recommended: Option 1, add a clear approval input.
Why: It keeps the growth check and gives an approved exception a direct, auditable path.

1. **Add an operator-controlled approval input.** The check accepts small growth only with a separate approval. Cost: this input needs ongoing care.
2. **Keep byte payment as the only route.** Positive net growth still needs an equal deletion. Cost: approved changes can stay parked until then.
3. **Remove the positive-growth refusal.** The check stops blocking net growth. Risk: future cause plans can grow harness instructions without a balancing deletion.

## What happened

On 2026-12-06, an operator approved a small net-growth change for a parked landing. The check counted added minus removed lines and had no input for that approval. The origin record describes the event in `docs/history/backlog/2026-12-06-lean-check-no-operator-ack-surface.md`.

## Why it matters

The check cannot distinguish an approved exception from an unapproved one. Removing the refusal would also remove the protection against unreviewed harness growth.

## What I tried

The root-cause gate added the growth check. Its plan says the meta freeze limits future machinery growth (`docs/history/plans/completed/2026-11-22-root-cause-gate-completed.md`). The check has no approval input. A quota or interruption does not explain the refusal: the line count alone controls it. The cause is the missing approval path.

Seen is 7 for `scripts/cause_check.py`, so T1 fires. T2 also fires: the harness built the check, and an approval input would add machinery. T3 and T4 do not fire. Removing the refusal breaks growth protection. Byte payment leaves the approved exception blocked. An approval input fixes the cause but adds machinery and grows the harness. No lean option passes, so A1 requires this decision.

## Examples

- Option 1 before: the check refuses an approved change with positive net lines. After: it accepts the change only with the separate approval input.
- Option 2 before: the change remains parked. After: it can proceed when an equal number of non-test harness lines is removed.
- Option 3 before: the check refuses positive net growth. After: it allows positive net growth without an approval.
