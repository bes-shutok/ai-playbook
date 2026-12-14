---
worth: yes
reason: an in-session ad-hoc landing reported success while the run's own worktree and merged branch stayed behind; cleanup happened only after the operator asked, so the landing step does not own its teardown
where: agents/skills/maintenance/decisions.md (Ad-hoc backlog arm), scripts/land_squash.sh
added: 2026-12-14
seen: 2
level: cause
---
# Ad-hoc landing leaves the run's worktree and branch behind

## Observed versus expected

Observed: On 2026-12-14, an in-session ad-hoc landing ran `scripts/land_squash.sh land fix/skill-selection-examples`. The script printed the landed line and `OUTCOME: pass`. The run's worktree and the merged branch remained. `git worktree list` and `git branch --list` still showed both. Removal happened only after the operator asked whether the run had cleaned up.

Expected: The landing step ends with its own worktree and branch removed and verified absent, or the arm names the separate teardown step that owns this.

## Why it keeps happening

The Ad-hoc backlog arm in `decisions.md` names the landing but no teardown step. The landing script's summary line lists no residue, so a success line reads as a complete closeout.

Checked 2026-12-16: `land_squash.sh` removes only the temporary worktree it creates itself (its `cleanup` trap, `TMP_WT`) and its header says "The branch is always kept". The removal steps (`agents/skills/execute-plan/placement-worktrees.md`, Landing and removal) bind execute-plan runs. The ad-hoc arm names no equivalent step, so ad-hoc task worktrees have no owner.

## Scope and related rows

Related: `2026-12-14-ad-hoc-landing-panel-gate-unreachable-in-session` (same arm, different step). Decide which step owns teardown in an investigate entry.

Witness: landing of `fix/skill-selection-examples` on main (commit `24e2e6d89`), with the run's worktree left under the worktrees root after the landing.

Further witness (2026-12-16): seven task worktrees under the worktrees root remained after their branches were merged into main, all clean with zero commits ahead: `exec/catalog-rule-placement-check-t1`, `exec/runtime-specific-locators-closeout`, `exec/runtime-specific-locators-in-shared-maintenance-t1`, `exec/runtime-specific-locators-tests-t2`, `exec/runtime-specific-locators-tests-t3`, `fix/skill-gate-consult-target-key`, `work/panel-gate-in-session-landing`. None was removed until the operator asked for a cleanup.
