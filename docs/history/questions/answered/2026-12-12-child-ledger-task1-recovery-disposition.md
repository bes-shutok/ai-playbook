---
asked: 2026-12-12
for: []
answer: "1"
---

# Question: May I restart the first task from the reviewed plan despite the missing launch snapshot?

## Words used

- **Task 1:** the first implementation task in the child-ledger lifecycle plan.
- **Launch snapshot:** the exact plan bytes provided to the first Task 1 worker.
- **Reviewed plan:** the current plan, fully reviewed and readiness-checked.
- **Partial edit:** the uncommitted verifier test change in `scripts/test_scheduler_state_verify.py`.
- **Recovery rule:** `agents/skills/execute-plan/runtime-contract.md` requires an exact launch source before recovery writes; the only recorded base source has a different digest.
- **`396ff6fc5ffe96f86a60ab4ce489f77c1e162b28041cd51308e746f36586f4c6`:** the saved launch digest.
- **`8ddf3b4f1c5336938df300e0d8684dc3e050f529b0026fbb10f5d9d937274482`:** the current reviewed plan digest.
- **`a0570c228f40a8f1f53140e61ca01cedba781718ac03e7ec264acd9ec576244e`:** the digest of the recorded base plan.
- **`aaefd4e102980f157318c554eeca2ee1f4e70c26`:** the recorded base commit.

## Options

Recommended: Option 1 — allow one same-agent restart from the reviewed plan.
Why: current review and readiness passed. I can preserve the partial edit before resetting its task path.

1. Allow one restart despite the missing snapshot. I will preserve the partial edit, restore its test path, and execute the first task from the reviewed plan. Cost: the old edit cannot be matched to the original task text; its backup remains available.
2. Keep the recovery rule and hold the first task. I will record the missing snapshot as a potential blocker on the original plan. Cost: dependent work waits for a permitted recovery source.

## What happened

The run manifest records launch digest `396ff6fc5ffe96f86a60ab4ce489f77c1e162b28041cd51308e746f36586f4c6`. Its permitted source is commit `aaefd4e102980f157318c554eeca2ee1f4e70c26`. That source has digest `a0570c228f40a8f1f53140e61ca01cedba781718ac03e7ec264acd9ec576244e`. No launch snapshot is recorded. The original worker is absent. Its only surviving task change is the partial verifier test edit. The current reviewed plan digest is `8ddf3b4f1c5336938df300e0d8684dc3e050f529b0026fbb10f5d9d937274482`.

## Why it matters

The recovery rule prevents resets against unverified task instructions. Option 1 waives it for this restart only. Review and readiness reduce risk, but cannot prove the missing bytes.

## What I tried

I checked the manifest, recorded base, recovery log, live worker roster, and review records. The launch snapshot is absent. The plan already requires same-agent recovery and keeps unresolved refusal on the original work item. It dispatches no removal-only helper.

## Examples

- **Option 1:** save the partial edit, reset its test path, and run Task 1 from the reviewed plan in this session.
- **Option 2:** keep the branch unchanged, record the blocker on the original plan, and wait for a permitted recovery source.
