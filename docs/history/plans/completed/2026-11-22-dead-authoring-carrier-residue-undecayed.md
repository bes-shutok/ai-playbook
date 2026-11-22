# Plan: Dead authoring carrier residue decay

Backlog origins (scope of record):
- docs/history/backlog/2026-11-22-dead-authoring-carrier-residue-undecayed.md

Driving force: automation (the maintenance loop decays stranded authoring state itself instead of re-paying the re-derivation every walk; without this duty the loop's routine survey-dispatch cycle stalls on residue no surface owns, witnessed five-of-seven residue skips in the 2026-11-21 21:00Z walk)
Plan review record: the staging series .ai-playbook/reviews/2026-11-22-plan-review-dead-authoring-carrier-residue-undecayed-p3af4c598-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (85d2434b7)

## Terms

- Residue: the authoring quartet a dead session leaves standing: claim file, worktree, branch, and frozen PLAN-PROMPTS entry.
- Cadence period: 2 hours, the authoring claim freshness bound (the AUTHORING CLAIM duty's cadence; the `G1a` discovery arm's bound).
- Stale claim: an authoring claim file whose `updated:` is older than one cadence period.
- Walk-time residue decay: the discovering walk's disposition duty for residue: clear the mark, delete the stale claim through the takeover discipline, dispose worktree-only plan bytes, correct the dead carrier's memory-index record.
- Freeze rule: the PLAN-PROMPTS.md Standing rules bullet owning the `Frozen:` mark lifecycle; the single home this plan extends.
- Write boundary rule: the PLAN-PROMPTS.md Standing rules bullet owning primary rolling-log write locking, owned-path staging, and refusal recovery.
- Prune rule: the PLAN-PROMPTS.md Standing rules bullet owning entry removal; a `completed/` twin counts as the plan-file witness.
- Parked-state pickup: the AUTHORING CLAIM duty's read of the claim's `parked-state:` line and the extraction discipline for standing worktree state.
- Stale-foreign-claim takeover: the AUTHORING CLAIM duty's arm that deletes a foreign claim whose `updated:` is past one cadence period, re-reading the file immediately before the unlink and proceeding only while it still names the same foreign session id with a stale `updated:` line.
- Authoring checkpoint rules: the plans skill Phase 0 Step 0.4 `wip:` checkpoint duty; worktree-only plan bytes carry `wip:` commits that decay preserves or consumes, never lands unreviewed.
- Memory-index record: the session memory store's one-line carrier record (the operator's persistent memory index); corrections are targeted single-line edits, never rewrites.
- Presence pin: a grep assertion in scripts/check_maintenance_pins.sh freezing that a clause stays present in its owning file.
- Clocker-order launcher row: docs/history/backlog/2026-11-20-clocked-order-launcher-bare-zcode-launchd-path.md, the open row owning the launchd composer fix.

## Why

Dead authoring sessions strand their claim, worktree, branch, and frozen entry forever: the Freeze rule's reopen condition reads only the plans root, no duty disposes a stale claim detection, and walks skip frozen entries without re-checking the prune condition. Five of seven queue entries in the 2026-11-21 21:00Z walk were executed work or dead freezes honored as unavailability, and a high-urgency entry stood undispatchable for three days while its covering plans were already executed.

## Gist & Examples

TLDR: walks decay stranded authoring state instead of honoring it as liveness, so the maintenance loop keeps dispatching until the queue is genuinely empty.

Before: a frozen entry whose witness claim died past the cadence, or whose covering plan already landed as a plans-root file or completed twin, reads as unavailable forever; every walk skips it; the quartet strands until an operator notices.

After: the walk that discovers the residue clears the mark under the reopen arms, disposes the stale claim and worktree-only bytes through the existing parked-state and checkpoint vocabulary, corrects the dead carrier's memory record, and treats the entry as dispatchable or prunes it outright with a receipt.

Edge cases: a fresh claim or fresh worktree or branch movement inside one cadence period leaves the entry byte-identical (live peers keep today's protection); a stale claim is deleted only through the existing stale-foreign-claim takeover's re-read discipline; worktree-only plan bytes are never landed unreviewed (recorded discard or parked-state rescue); a covering plan's completed twin triggers the landed-plan arm exactly as a plans-root file does, while a multi-origin entry keeps its mark whenever a retained origin still has a live claim or worktree (the freeze-retention clause governs partial coverage).

## Outcome

Walks stop honoring dead authoring state as liveness evidence, so eligible work dispatches until the queue is truly empty or the quota wall.

- The 21:00Z-walk residue class (five of seven entries honored as unavailable) decays in the discovering walk instead of blocking dispatch for hours or days.
- The landed-plan arm closes the prune-miss class: a frozen entry whose covering plan exists as a plans-root file or completed twin is pruned outright with a receipt.
- The maintenance-loop-intake-continuity entry, frozen and undispatchable since 2026-11-19 over a deleted claim with its covering plans already executed, is disposed as the arms' first test case.
- Follow-up disposition rule: the resume-watcher companion arm (non-quota wait deaths) is deferred with its owner, the clocker-order launcher row, which owns the composer fix any watcher substrate needs; the deferral is recorded in this plan's origin-row fold and a later watcher plan cites that row. The three remaining residue entries (maintenance-codex-false-stop and the two self-heal entries) stay for the next walk's application of the landed arms; a walk that finds the arms insufficient there files the gap as a new backlog origin with a ready-to-dispatch prompt.

Gate delta: none (no new gate, validator, fence, protocol layer, or schema field; two presence pins join the existing maintenance pins suite, that suite's established family; Task 2's trim removes a restated remedy whose canonical home and the guard refusal's own printed remedy already own the guidance).

## Assumptions

- assume the staleness bound stays one cadence period (2 hours); basis: the AUTHORING CLAIM duty's cadence and the `G1a` discovery arm's bound; no new bound is invented.
- assume liveness verification reuses the existing freshness and movement checks (claim `updated:` plus worktree or branch movement inside one cadence period); basis: the Freeze rule's live definition and the `G1a` discovery arm.
- assume memory-index corrections follow the existing targeted single-line edit conventions, never a rewrite; basis: the operator's standing memory conventions.
- assume the Task 2 trim span stays unpinned; basis: a 30-pin literal survey found no overlap at authoring; execution verifies the full pins suite green as the gate and selects an equivalent unpinned span if the survey proves incomplete.
Decision points requiring a grill: companion-arm disposition: deferred with owner (clocker-order launcher row owns the watcher substrate); source: operator-ask session decision receipt, 2026-11-22; affects: Outcome follow-up rule; walk-selection pointer surface: template-authoring.md pre-authoring gates with byte-paid trim; source: this session's decision receipt (cap 42066 vs 57254 bytes binds the anti-growth rule; refusal outputs self-carry the remedy, witnessed 2026-11-22); affects: Task 2; decay-duty home: the Freeze rule as the mark lifecycle's single home; source: the dispatch entry's Orientation; affects: Task 1.

## Standing constraints

- Skill text anti-growth rules bind every edit: Task 2's growth is paid in the same change and the byte-budget gate's report is the record.
- No new machinery: the arms reuse the cadence bound, parked-state vocabulary, takeover discipline, and reopen semantics that already exist.
- Primary rolling-log writes acquire the primary done lock and run the Write boundary rule's ref-bound transaction; worktree branch commits stay isolated under the existing merge-lock guard.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the pins suite is green with the two new presence pins present, and each pin failed (RED) before its clause landed.
- consistency: the reopen arms read as one extension of the existing Freeze rule sentence, reusing its vocabulary; no second mark-lifecycle home appears.
- maintainability: template-authoring.md byte count is lower after Task 2 than before it; the byte-budget gate reports no new breach.

**Done when:**
- bash scripts/check_maintenance_pins.sh exits 1 with exactly one failing pin, the adjudicated pre-existing foreign red "Codex quota wake replaces same-reset pause safely" (owner: the quota-wake row; interim posture recorded in this plan's Validation preamble), with the two new presence pins present and passing; after that row's fix lands, the suite's failures contain no red attributable to this plan's two new pins (further pre-existing reds behind the then-first firing checkpoint are the later family-extending walk's scope, per the origin row's census bound).
- scripts/py_guard.sh python3 scripts/skill_text_budget.py --check reports no new breach for agents/skills/maintenance/template-authoring.md and its byte count net-lower after Task 2.
- bash ~/.ai-playbook/scripts/scan-public-hygiene.sh exits 0.
- the maintenance-loop-intake-continuity entry is removed with its PLAN-PROMPTS-PRUNE receipt naming the completed-twin witness.

**Ship when:**
- the next scheduled authoring walk applies the landed arms without operator direction (observed behavior; human-owned observation).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- docs/history/backlog/PLAN-PROMPTS.md (Task 1)
- docs/history/backlog/PLAN-PROMPTS.md (Task 3)
- agents/skills/maintenance/template-authoring.md (Task 2)
- scripts/check_maintenance_pins.sh (Task 1)
- scripts/check_maintenance_pins.sh (Task 2)

**Tests:**
- (none new; the presence pins added in Tasks 1 and 2 inside scripts/check_maintenance_pins.sh are the verification surface, listed above)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- scripts/py_guard.sh; its stdin no-op defect is owned by the open row docs/history/backlog/2026-11-22-py-guard-heredoc-stdin-silent-noop.md
- docs/history/backlog/2026-11-20-clocked-order-launcher-bare-zcode-launchd-path.md; the composer fix is that row's own plan
- the session memory store under the operator home; user-level, outside the repository

## Validation Commands

Validation preamble (authoring-time record, 2026-11-22, worktree placement, session sess_db3189ad): em-dash scan `added-lines --base 4a826bb26` exit 0; public hygiene scan `OUTCOME: pass`; pins suite over the authoring worktree and the primary checkout identically reports one failing pin, "Codex quota wake replaces same-reset pause safely" (scripts/check_maintenance_pins.sh line 560 greps codex.md for the literal "when unchanged, use the first representable minute at least 60 seconds ahead", absent since 706d12295's quota-wake rewording; no baseline entry, no ledger record): a pre-existing foreign red on main, not introduced by this run, whose only touched files (PLAN-PROMPTS.md, template-authoring.md, check_maintenance_pins.sh) this plan's diff does not share; witnessed, recorded here, and left to its owner. Rule 22 authoring-time audit: the Task 2 quoted trim span occurs exactly once in agents/skills/maintenance/template-authoring.md (grep -cF count 1); the Validation Commands block carries no embedded pin/text contract needing bash -n beyond the three top-level commands. Budget gate: interactive session inside a fresh operator-attested allowance window (the operator confirmed ample 5h allowance this turn); probe passes. Pre-round structural gate: re-run after the Task 1 criterion split: `OUTCOME: pass`, structural checks clean (review record not consulted), with the two Files-coverage annotation warnings fixed in the same pass (per-task single annotations). Round record: r1 (five-worker full panel, ready=yes, 0 blocking, 2 Medium non-blocking F1 F2) folded in the same run: F1 added the Task 3 stale-claim disposal leg and corrected its re-derivation premise (the dry-exit claim file stands in the primary checkout, verified from disk), F2 scoped the landed-plan arm to the freeze-retention clause's per-origin retention semantics; both folds verified landed by span grep before r2. Round record: r2 (focused delta round: blind correctness-completeness probe plus the finding-owning workers testing and contract-docs; ready=yes, 0 findings staged; all five fold receipts verified landed and correct; regression sweep clean) certified the fold digest; the round-close full gate then failed task-3's grown criterion at 558 bytes over the 512 cap, fixed by the same-coverage split above (fix-edit checkpoint), and the loop re-probes the fix delta before exit.

```bash
bash scripts/check_maintenance_pins.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: Freeze rule reopen arms and walk-time decay step

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- docs/history/backlog/PLAN-PROMPTS.md
- scripts/check_maintenance_pins.sh

Primary class anchors:
- `pin` in `scripts/check_maintenance_pins.sh`

- [x] Add the presence pin freezing the walk-time decay span in the Freeze rule; run the pins suite → expect RED (the pin fails while the clause is absent) [class: REPOSITORY_TEST]
- [x] Extend the Freeze rule's reopen sentence with the stale-claim arm: witness claim `updated:` past one cadence period with no live owning session; fresh worktree or branch movement inside the period keeps the entry untouched [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the same reopen sentence with the landed-plan arm: an origin counts covered when its covering plan file exists in the plans root or its `completed/` twin; the frozen mark clears only when the Coverage and removal rule's freeze-retention check finds no live claim or worktree over the retained origins, and the entry is pruned outright only on full removal [class: IMPLEMENTATION_REQUIRED]
- [x] Add the walk-time residue decay step to the same rule: clear the mark through a primary log write under the Write boundary rule with the pre-write ownership re-check [class: IMPLEMENTATION_REQUIRED]
- [x] Complete the decay step's disposition legs: stale claim deleted through the stale-foreign-claim takeover's re-read discipline; worktree-only plan bytes disposed per the parked-state pickup and authoring-checkpoint rules as a recorded discard or rescue, never an unreviewed land [class: IMPLEMENTATION_REQUIRED]
- [x] Complete the decay step's tails: the dead carrier's memory-index record corrected by one targeted edit; the entry then dispatchable or pruned outright per the prune rule [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a frozen entry whose witness claim refreshed minutes ago, expects the walk leaves the entry byte-identical (no decay, no mark clear) while no reopen arm already holds on coverage [class: IMPLEMENTATION_REQUIRED]
- [x] Run the pins suite → expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `plan-prompts: add walk-time residue decay to the Freeze rule (stale-claim and landed-plan reopen arms)` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Walk selection pointer with byte-paid trim

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- agents/skills/maintenance/template-authoring.md
- scripts/check_maintenance_pins.sh

Primary class anchors:
- `pin` in `scripts/check_maintenance_pins.sh`

- [x] Add the presence pin freezing the pointer sentence; run the pins suite → expect RED [class: REPOSITORY_TEST]
- [x] Insert one pointer sentence in the pre-authoring gates paragraph routing the availability walk to the Freeze rule's walk-time residue decay before re-testing a frozen entry [class: IMPLEMENTATION_REQUIRED]
- [x] Delete the redundant pre-stage-guard remedy restatement (the span beginning "After either pre-stage guard refuses a staged path in a primary rolling-log write" through the unattended-writer sentence); the canonical Write boundary rule and the guard refusal's own printed remedy own that guidance; verify the full pins suite stays green over the deleted span [class: IMPLEMENTATION_REQUIRED]
- [x] Run the pins suite → expect GREEN; run the byte-budget gate --check → expect template-authoring.md net-lower than before this task [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: route the availability walk to the Freeze rule decay duty (byte-paid pointer)` [class: IMPLEMENTATION_REQUIRED]

### Task 3: First test case: prune the intake-continuity residue entry

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- docs/history/backlog/PLAN-PROMPTS.md

- [x] Re-derive the entry's state from disk immediately before the write: frozen line standing (naming the scheduler-dark claim, whose file is absent); the stale claim file keyed to the entry's first origin standing past the cadence (docs/tmp/authoring-claims/2026-11-19-authoring-dry-exit-conversion-fall-through.md, `updated:` 2026-11-19T12:02Z, foreign session); covering plans present as completed twins with Executed: yes [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given any fresh claim or worktree movement, expects the prune aborts and the entry stays byte-identical [class: IMPLEMENTATION_REQUIRED]
- [x] Dispose the standing stale claim through the stale-foreign-claim takeover's re-read discipline: read the parked-state line first per the pickup clause, then re-read immediately before the unlink and delete only while the file still names a foreign session id with an `updated:` past one cadence period; anything else leaves the file untouched and is reported [class: IMPLEMENTATION_REQUIRED]
- [x] Under the primary done lock and the Write boundary rule's ref-bound transaction, remove the entry outright per the prune rule (both origins covered by their completed twins), clearing the dead frozen mark in the same removal, and print the one PLAN-PROMPTS-PRUNE receipt naming the completed-twin witness in the original Origins order [class: IMPLEMENTATION_REQUIRED]
- [x] Check the dead carrier's memory-index record for the entry's frozen-line session; given a record describing the carrier as scheduled or in-flight, expects one targeted correction recording the completed outcome; given no record, expects none fabricated [class: IMPLEMENTATION_REQUIRED]
- [x] Run the pins suite and the hygiene scan → expect GREEN and exit 0 [class: REPOSITORY_TEST]


## Disposition of migrated backlog items

- docs/history/backlog/2026-11-22-dead-authoring-carrier-residue-undecayed.md: covered and executed by this plan. Its Status flipped to covered at the execution flip (pre-squash tip 85d2434b7, `check_plan_origins_closed.py --mark-covered --execution-flip` OUTCOME: pass), and the row is deleted in this archive commit per the fold-and-delete duty; its operative content lives in the landed Freeze-rule arms, the walk-time residue decay step, and the convention home's pickup-clause pointer. The in-run witness census it absorbed continues under its own open row docs/history/backlog/2026-11-22-masked-stale-pins-cluster.md (dispatch pending through the frozen sibling entry).
- Deferred dispositions carried to this completion pass, executed in pre-squash commit 85d2434b7: review r5 findings F1 (census reworded run-scoped, base-durable-hash-only, surviving the squash), F2 (the row's truncated literal quote cut before the parenthesis), F3 (the 84b29bb66 removal referent named in entry and row); review record .ai-playbook/reviews/2026-11-22-dead-authoring-carrier-residue-undecayed-code-review-r5.md (the Phase 3 exit record).
- DF4 (design-review-1's deferred finding, the absent-witness clearance-record subclass): deferred with recorded disposition; the walk-time decay step's ownership re-check covers the class operationally (the pre-write re-read refuses when the witness state moved), and the design-review staging doc plus the run manifest carry the record; no operative text change owed.
- Dispatch-disposition refinement witness (appended to the origin row by main landing 8168bece4, added 2026-11-22 by the 00:35Z walk automation-7e8dcb42, session sess_4c21a1b2; carried here with the fold): that walk ran the pick-time coverage probe on the continuous-through entry before any claim create and routed it through the probe's named arm (i) - both origins cited by the active covering plan, citer recorded in the walk report, probe scratch deleted - rather than an improvised skip. This plan's landed pick-time coverage probe declaring-scratch arm (the Step 1.2 pre-prompt digest) and the row's own probe-routing history agree on that discipline.
