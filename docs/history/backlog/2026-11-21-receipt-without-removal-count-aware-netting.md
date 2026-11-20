# Backlog: receipt-without-removal arm needs count-aware combined-delta netting

- **Filed:** 2026-11-21, plan-review r3 staged residual F1 of docs/history/plans/2026-11-21-rolling-log-prune-receipt-accumulation.md (durable-capture route; the staging record is mirrored to the primary reviews home)
- **Status:** open
- **Workflow:** backlog
- **Priority:** medium
- **Class:** fix-class
- **Origin class:** plan-review staged residual of the covering plan's own execution scope (fold before/at execution)
- **Skill/step:** the receipt-without-removal arm of `scripts/check_prompt_log_origins.py`'s prune-audit (the arm the covering plan's Task 2 extends to both sources)
- **Cluster:** docs/history/backlog/2026-11-19-rolling-log-prune-receipt-accumulation.md (the covering plan's origin row)

## Problem

The covering plan's Task 2 pins the receipt-without-removal arm's both-source scoping (r2-F3) but not its count-aware combined-delta netting: a per-source implementation warns on every relocation and repair write, because each relocation removes the receipt line from the log and appends it to the ledger in one combined delta; counted per source, the log-side removal looks like a receipt whose removal witness is missing.

## Expected

The arm nets the combined delta across both sources before warning: a receipt present in either source's post-image with its removal landing in the same change resolves; only a receipt whose witness survives in neither source warns.

## Evidence

- r3 staging record F1 (plan-review round 3, `.ai-playbook/reviews/2026-11-21-plan-review-rolling-log-prune-receipt-accumulation-p73cdb037-r3.md`): warning-only, no exit-code change; the covering plan's Task 2 executor folds this at execution.

## Dedup probe

No other open row owns the receipt-without-removal netting shape; the covering plan owns the arm's extension itself.
