# Backlog: receipt-ledger follow-ups (r1 overflow residuals from the rolling-log prune receipt relocation plan)

- **Filed:** 2026-11-21, execute-plan Phase 3 r1 full-panel overflow (plan docs/history/plans/2026-11-21-rolling-log-prune-receipt-accumulation.md, record .ai-playbook/reviews/2026-11-21-rolling-log-prune-receipt-accumulation-code-review-r1.md)
Status: rejected (2026-11-22; non-blocking review or certification residual with no witnessed incident; 2026-11-22 triage sweep under the Machinery admission protocol)
- **Workflow:** backlog
- **Priority:** low
- **Class:** polish-class
- **Origin class:** review-panel overflow residuals (15 Low findings above the per-worker staged budget)
- **Skill/step:** scripts/check_prompt_log_origins.py (prune audit / repair modes), scripts/done_run.sh (rolling-log transaction), scripts/test_check_prompt_log_origins.py, scripts/test_done_run_wrapper*.py
- **Cluster:** docs/history/backlog/2026-11-19-rolling-log-prune-receipt-accumulation.md (same surface; its covering plan landed the receipt ledgers)

## Problem

The covering plan landed the per-log receipt ledgers, the audit's two-source consult, and the migration. The r1 review panel returned 15 Low findings above the staged budget, deferred here as one consolidated row rather than fixed in-run:

1. `--prune-audit`/`--repair` argparse help not updated to the two-source contract (module docstring already names combined text).
2. Five script comments cite a plan slug that does not exist ("the rolling-log-receipt-ledger plan"; real source: the 2026-11-21 plan and its origin row).
3. Pending-scan head-read failure now aborts both layers (worktree-layer pending deletions unreported where the predecessor warned and continued); narrow trigger, named warning, committed-walk classes unaffected.
4. No EXEC-pair mirror tests for the done_run.sh stage-admission and residue guards (only the PLAN pair is exercised; a typo in the EXEC-PROMPTS-receipts.md case alternative would survive the suite).
5. Collateral-receipt arm's ledger consultation pinned only at function level (no committed end-to-end walk of a commit eating an unrelated ledger receipt).
6. Committed-image (never worktree bytes) property unpinned for the ledger source in tip recognition.
7. _receipt_repair_apply absence branches (FileNotFoundError, target_absent unlink-on-rollback) unexercised for the never-created-ledger shape (index-update leg refuses untracked paths; accepted limitation).
8. Ledger-preferred loss naming for a line present in both old sources untested (only the ledger-exclusive case).
9. No durable suite regression artifact over the real post-migration log/ledger bytes (Task 3 witnesses verified by direct inspection only).
10. Sibling-ledger diff-tree read duplicates the log's raw read shape ~14 lines above; a _diff_tree_images helper would single-home it.
11. Repair mode reads/discards whole log files to test existence and re-reads images _combined_images already fetched.
12. FileNotFoundError-absence mapping exists in four shapes across the checker.
13. _sourced_line_removals re-implements the multiplicity walk _line_removals provides; its sources_old fallback is unreachable.
14. Block-span walker (test-only): a receipt region hugging the block without a blank separator never terminates the span; _inside_bullet_run carries unreachable defensive prev-line checks.
15. The Standing rules relocation bullet keys on "any receipt line still in a log body" while PLAN-PROMPTS.md carries one receipt-shaped template mention (the Prune-rule wrapped example); a writer applying the rule verbatim to that line would splice contract prose (the audit stays green), and a future rewrap of the line flags receipt-loss. The carve-out is unnamed anywhere a writer reads.

## Expected

Items 1-2 are one-line doc fixes; items 3-9 are test additions or a bounded behavior decision on item 3 (restore the warn-and-continue shape or accept and document the narrowing); items 10-14 are small single-homing simplifications; item 15 needs one carve-out sentence in the relocation bullet or the ledger header naming the template-mention exception.

## Suggested direction

One small plan (or an ad-hoc polish landing) taking the row top-to-bottom; item 3 is the only behavior decision and should be decided explicitly, not defaulted.

## r2 additions (filed 2026-11-21, record .ai-playbook/reviews/2026-11-21-rolling-log-prune-receipt-accumulation-code-review-r2.md)

16. Header-injection negative direction unpinned: no test pins that an EXISTING ledger never gains the fixed header on repair (mutation-proven: unconditional header injection passes all repair tests); a one-line byte-exact worktree assertion in the existing-file repair test closes it.
17. EXEC-side canonical header byte-identity untested (only the PLAN variant is pinned against the repo's seeded ledger).
18. check_maintenance_pins.sh receipt-probe deltas (existence loop + pin move to $XL) have no unit test; live-gate evidence only.
19. Residual "log-only" wordings in done_run.sh (:1613 usage refusal, :1667 foreign-guard message, :235 header comment) under-describe the four-path declared set; wording only.
20. Migration commit 06ecff6ba message overstates byte-identity: PLAN-PROMPTS.md carries blank-line churn plus ~13 trailing blank lines at EOF; zero audit semantics, documentation accuracy only.

## r3 additions (filed 2026-11-21, record .ai-playbook/reviews/2026-11-21-rolling-log-prune-receipt-accumulation-code-review-r3.md)

21. Unreadable/dir-shadowed committed window source (chmod/IsADirectoryError) still audits pass with only PENDING-SCAN-WARNING; probe classifies only FileNotFoundError as a loss; either disclose the warn-open residual in the probe comment or name unreadable sources (correctness F2, risk F1 — same shape).
22. Presence-probe coverage asymmetries: no direct fixture removes a committed receipt LEDGER (logs only); the repair rerun-site probe shape is unreached; land_squash change B (ledger pathspec) has no test and a mutation removing the ledgers fails no suite.
23. Need-dedup multiplicity-band under-restore: for 0 < index-copies <= worktree-copies < head-copies the worktree is left short (index != worktree after apply); loud failure, self-heals on the next repair; pre-fix code handled the band; the pinning test covers only the h=1 band.
24. Pending-scan error-path coverage loosened vs base: a non-absence head-image read failure now suppresses worktree-layer pending flags base would have partially produced (documented fail-open shape, rare trigger).
25. Dedup partial-multiplicity fixture missing (only full-presence and zero-presence pinned).
26. No log-identity guard on the --log operand: pointing it at a receipt ledger derives a phantom home, repair rolls back fail-loud (bounded, operator-confusion cost only).
27. Comment over-claim in test_repair_rerun_after_whole_log_loss_still_fails (names reconciliation as the count guard; the early-exit probe actually guards it).
