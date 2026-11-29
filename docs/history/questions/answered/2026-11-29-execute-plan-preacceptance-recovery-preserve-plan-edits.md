---
asked: 2026-11-29
for:
  - docs/history/backlog/2026-11-18-execute-plan-preacceptance-recovery-preserve-plan-edits.md
  - docs/history/plans/2026-11-29-execute-plan-preacceptance-recovery-preserve-plan-edits.md
  - docs/history/prompts/plan/2026-11-29-execute-plan-preacceptance-recovery-preserve-plan-edits.md
answer: "ok, then how will I know about the plan in question? will it be another question like here that should unblock the process? If so - yes"
---

# Question: Which recovery behavior should protect plan edits made outside accepted task checkboxes?

## Options

1. **Stop before restoring (recommended):** Stop before restoring saved plan bytes when unexplained edits remain, and leave the worktree unchanged for your review; this preserves the edits without a second artifact, but recovery waits for your decision.
2. **Keep a durable copy:** Save unexplained current edits in a durable recovery file before restoring the verified launch version; this preserves both versions, but adds storage and cleanup work.

## What happened

On 2026-11-18, a review found that plan edits outside the accepted checkbox projection could be overwritten after the original worker ended. Today, `agents/skills/execute-plan/runtime-contract.md` requires a source whose full-byte digest matches the saved launch digest and verified worker termination before recovery writes. `agents/skills/execute-plan/agent-logs.md` records the exact restored plan digest, but neither file defines custody for the unexplained current edits. The evidence is also recorded in `docs/history/backlog/2026-11-18-execute-plan-preacceptance-recovery-preserve-plan-edits.md`.

## Why it matters

The launch digest proves which saved version is trusted. It does not preserve separate edits made in the current worktree. Recovery can therefore remove edits before anyone reviews or saves them.

## What I tried

- Cause check: `Seen: 6` for `agents/skills/execute-plan/runtime-contract.md`; trigger `T1` fires. `T2` also fires if either proposed remedy is adopted because the execute-plan harness defines the recovery flow and either remedy adds a recovery duty or artifact.
- Competing branch 1: the launch digest or task-scope check is wrong. The current contract requires full-byte digest equality and an independent task-scope check, so the evidence does not point to either comparison. Dropped.
- Competing branch 2: the recovery flow has no custody step for unexplained edits. The current recovery log records the restored digest but no saved copy or disposition for those edits. Supported. Root cause: the flow treats the trusted launch version as sufficient recovery authority without accounting for other current edits.
- Self-made: the harness defines the recovery flow and the restoration decision. Any fix that protects the unexplained edits adds a duty or artifact to that flow.
- Delete option: removing launch-plan restoration avoids overwriting current edits, but also removes the trusted source used to recover accepted plan scope. It does not preserve the recovery behavior this item needs.
- A lean fix is unavailable. Stopping before restoration adds a new recovery stop duty. Saving the bytes adds a durable artifact and its cleanup duty. Both are machinery under the repository admission rule. The evidence is an internal review, not an incident from another project, and no answered question approves this growth. This is ask condition `A1`; no plan was written.

## Examples

- **Stop before restoring:** the current plan includes an operator edit outside accepted task checkboxes. Recovery leaves the file as it is and waits for the operator to choose what to keep.
- **Keep a durable copy:** the current plan includes the same operator edit. Recovery saves those current bytes to the durable recovery file, restores the verified launch version, and retains the saved copy for later review.

## Words used

- `T1`: the recurrence trigger; a surface appears in at least three backlog rows or plans within the measured period.
- `T2`: the trigger for a harness-built failure whose fix adds machinery.
- `A1`: the root-cause ask condition for a problem with no lean fix.
- `Seen`: the measured count of matching backlog rows and plans on a surface.
- `accepted checkbox projection`: the plan state reconstructed from the worker's accepted checkbox changes.
- `pre-acceptance recovery`: recovery before a worker result has a terminal acceptance receipt.
- `launch digest`: the saved checksum of the plan bytes at worker start.
- `recovery worker`: a separate worker that verifies existing changes after the original worker ends.
- `durable recovery file`: a saved copy that remains available for later review.
- `machinery`: a new gate, check, validator, receipt, seal, pin, ledger, or duty sentence.
- `runtime-contract.md`: the execute-plan skill file that defines runtime recovery rules.
- `agent-logs.md`: the execute-plan skill file that defines worker-log contents.
- `docs/history/backlog/2026-11-18-execute-plan-preacceptance-recovery-preserve-plan-edits.md`: the backlog row that records this recovery problem.
- `docs/history/plans/2026-11-29-execute-plan-preacceptance-recovery-preserve-plan-edits.md`: the anticipated plan path; no plan exists yet.
