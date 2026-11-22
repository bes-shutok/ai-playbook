---
worth: no
reason: declined 2026-11-23 (stale): done_sweep_gates_lib.py gone; strand adoption plan completed 2026-11-01-docs-tmp-retention-redesign
where: scripts/done_sweep_gates_lib.py
added: 2026-11-02
---
# Backlog: Resume the stranded docs-tmp-retention-redesign execution strand

Origin: operator same-runtime strand-adoption directive 2026-11-02
Investigate skip (2026-11-08): execution-strand adoption row, operator-directive scoped (same-runtime adoption of the docs/tmp-retention-redesign promotion strand per docs/history/plans/completed/2026-11-01-docs-tmp-retention-redesign.md); not a pre-authoring target, no rolling-log entry emitted; the regrowth witness below rides this row.

The worktree `2026-11-01-docs-tmp-retention-redesign` holds Task-1 work in progress, uncommitted (+471 lines in `scripts/done_sweep_gates_lib.py` + tests) from a dead run (manifest 20261102T011925Z-f0010bbae93a, `complete:false`, session sess_8ab9d128, zcode runtime, claim stale). Same-runtime strand per the 2026-11-02 operator directive: adopt the worktree, verify the partial Task-1 arms against the plan's Terms, commit the verified work, and continue execution (three-row promotion plan, 2h budget). Do not re-derive from scratch and do not delete the worktree before the uncommitted work is adjudicated.

Regrowth witness 2026-11-05 (24h cross-session harvest pass): `docs/tmp/` at 747M (`docs/tmp/done-session` 431M, `docs/tmp/execute-plan` 279M), up from the 598M post-drain state of 2026-10-30, about 150M in five days, concentrated in exactly the active-run session trees the current drain arms' surface lists do not name (the remaining-run-era row lists probes, receipts, merge-res, authoring, staging, reviews). The promotion strand's scope should carry explicit retention arms for the two active-run trees, or the one-off drain outcome repeats between promotions.

Regrowth witness 2026-11-13 (operator ask "why are some files cached in docs/tmp"): `docs/tmp/` at 2.7G across 135,489 files, 128,991 of them older than 7 days (oldest stale file dated 2026-07-31), up from the 2.5G 2026-11-08 witness above - about 200M in five days, still concentrated in the same two active-run trees (`docs/tmp/execute-plan` 2.1G, `docs/tmp/done-session` 516M) this row names. The operator ask originated from seeing session scratch files in the directory (including cross-project probe scratch such as foreign budget-probe JSONs), confirming the retention story is not visible at the point of confusion; the promotion strand's scope may want a short pointer in `docs/AGENTS.md`'s tmp_dir paragraph to the drain owner.

Regrowth witness 2026-11-08 (operator-directed untracked-residue survey): `docs/tmp/` at 2.5G, with `docs/tmp/execute-plan` at 2.0G (single largest session tree `done-finalize-resume-marking-honesty` at 1.5G, a terminal landed run's tree; oldest session manifests Sep 28 / Oct 1) and `docs/tmp/done-session` at 481M (oldest run-manifests Sep 25), i.e. about 1.75G added in the three days since the 747M 2026-11-05 witness above, still concentrated in the same active-run trees this row names. The landed retention arms remain report-only pending this strand's promotion; the top-level loose run files (`plan-requirements-*.md/.json`, `plan-delta-rN-fold.*`, `plan-budget-resume-*`) fall under the never-synced arm's declared scope, also still report-only.
