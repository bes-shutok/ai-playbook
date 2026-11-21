Ready ad-hoc entries, most urgent first, consumed by exec-mode sessions. Prompt-emission owner: `agents/skills/investigate/SKILL.md`, Stage 4.

























Receipt vocabulary going forward (added 2026-11-04, plan docs/history/plans/2026-11-04-execution-lane-authored-plans-misread-as-landed.md Task 5; descriptive lifecycle wording only, the receipt formats pinned in the logs' rules stay unchanged): an authoring-landed receipt states `origin row covered-pending-execution (<plan>)`; an execution-completed receipt states the execution form (`origin row covered (<plan>)` with the plan-header Executed flip, or the completion fold-and-delete).









































EXEC-PROMPTS-RECEIPT-RIDER: sanctioned-landing-constant-completeness-arm + closeout-migrate-zero-delta-silence -> corrections landing in this commit (focused three-lens r1 over 8eac1bf52 (correctness/consistency/design): verdicts ready=yes/ready=no/ready=yes, the consistency lens's blocking Medium being the pick-1 receipt's miscount - the count is corrected here without rewriting the landed receipt line: 8eac1bf52 adds 2 new tests (the witness and the partition test) plus fixture-pin extensions inside the two existing fixture tests, so "3 new tests" reads as 2 new tests + 2 fixture-pin extensions; the lenses' Lows folded in this change's code (docstring narrowed: committed record DELETIONS are not attributed by the arm, the sibling working-tree deletion arm names that class; first-parent linear-history assumption stated on both helpers; "never findings" grammar; redundant _preamble_fixture_entries re-derivation dropped); the remaining Lows priced and accepted (no empty-entries partition assert beyond the covered shapes; merge-attribution naming latent only over a 0-merge history; no sunset row, consistent with the sibling baseline/anchor arms' suite precedent). Pick-2 rider: d337d957d's receipt cites covering landing e8e9c8555, which is a side-branch automation pick not reachable from main - the mainline witness carrying the identical change-set (origin-row deletion, plan archive rename, script/test/skill edits) is 843cc9709; substance re-verified on main by the pick-2 reviewer (report arm warning-only, migrate suite 448 passed + 43 subtests, arm 2 clause live at agents/skills/execute-plan/worktree-first.md, prune surgical, hygiene pass), verdict ready=yes. Code+gate rerun in this change: doctrine suite 27 passed, em-dash added-lines gate, public hygiene scan, byte-budget check exit 0)




EXEC-PROMPTS-RECEIPT-RIDER: closeout-operator-attribution-stale-phrase -> repair landing in this commit (the landing commit 985d37130's EXEC-PROMPTS.md hunk carried two undeclared hunks, repaired/disclosed here: (a) the d337d957d tombstone receipt "closeout-migrate-zero-delta-silence" was deleted by the entry-section slice (it sat between the pruned entry and the zero-delta heading) - restored byte-verbatim from 985d37130^ in this commit (the fleet's own carry investigation rows 3fbd83018/85b5e54c5 witnessed the same commit's foreign-byte carry); (b) a peer carrier's in-flight append (the learn-recurrence-route-decline-durability-and-commit-form-split entry) rode the pathspec commit's worktree bytes - disclosed here and left landed (append-only log content intact; its two origin row files remained the peer carrier's to track and land). Receipt imprecision disclosed, receipt bytes unchanged per the same-branch no-rewrite rule: the receipt's "execute-plan SKILL.md grep carried no retained-branch sentence" probe was off-target - the retained-branch sentence lives at agents/skills/execute-plan/archive-and-cleanup.md:64 and already maps next-action ownership to the orchestrator, so the done-paragraph placement stands on those merits (focused three-lens r1 over 985d37130: ready=yes 0 blocking, lows folded in this rider)


EXEC-PROMPTS-RECEIPT-RIDER: zero-delta-report-defensive-arm-tests -> panel-fold landing in this commit (focused three-lens r1 over 9a6597934 (correctness/consistency/design): the consistency lens's one blocking folded in this change - the same-commit Cluster-tidy duty owed at the origin row's deletion, both live pointers retargeted (2026-10-31-malformed-closeout-baseline-json-refusal.md Cluster line and 2026-11-02-closeout-migrate-preflight-direction-overbreadth.md Cluster line now name the covering commit 9a6597934; the living plan's sibling citation and the document-registry record stay as historical identifiers); the Lows folded in the same change: the arm-b docstring's inverted direction corrected (naive instant older, not newer, than the newest mtime), the c1 docstring hedged to the behavior-level claim the fixture can actually pin (basename poisoning cannot distinguish the None fallback from a keep-raw-path fallback); the remaining Lows priced and accepted: arm b pins the UTC-arm existence and crash/degrade drifts but not the UTC-vs-local reading itself (a discriminating boundary fixture would be host-timezone-fragile for a warning-only heuristic), the c1 basename assert backed by the family's single-newest-artifact invariant, and the direct-helper seam disclosed in the receipt though not per-docstring (family precedent keeps end-to-end coverage at 964-1235); verdicts ready=yes/ready=no/ready=yes with the blocking folded, subset 13 passed, em-dash gate clean)


## investigate-emission-missing-em-dash-scan

Added: 2026-11-21, investigate over the learn-tail capture docs/history/backlog/2026-11-21-investigate-emission-missing-em-dash-scan.md after four em-dashes landed in PLAN-PROMPTS via this session's own emission

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): one tracked skill surface (`agents/skills/investigate/SKILL.md`), a body-named single-clause addition with no open design choice; no guard-bearing path, no state-schema change, no new dependency.

Origins:
- docs/history/backlog/2026-11-21-investigate-emission-missing-em-dash-scan.md

Urgency: medium - the witnessed emission shipped four em-dashes into a frozen-entry window where repair stayed blocked for hours; the scan clause prevents the class.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): add one clause to investigate Stage 4's write-duties list - before the same-turn entry commit, run `scripts/check-no-em-dash.sh` over the staged entry bytes (file mode over the log path, or added-lines against the pre-edit base) and the public hygiene scan; fix hits before staging. No behavior change beyond the authoring turn's own checks; run the byte-budget gate, the em-dash added-lines gate, and the public-hygiene scan. Delete the origin row per the covered-row rule and prune this entry with an `EXEC-PROMPTS-PRUNE` receipt in the same landing.

Rejected alternatives:
- Rely on the later branch-diff re-render to catch emission em-dashes: rejected because the catch arrived hours late and the repair waited behind the entries' authoring freezes; evidence: docs/history/backlog/2026-11-21-investigate-emission-missing-em-dash-scan.md
- Gate the emission through learn's Step 1.8 instead: rejected because investigate's Stage 4 is the emission's own home and learn's capture steps are a different skill family; evidence: agents/skills/learn/step-1-extract.md
- A new validator script for entry bytes: rejected because the em-dash scanner and hygiene scan exist and the clause only orders them into the emission turn; evidence: scripts/check-no-em-dash.sh

## execute-plan-phase3-digest-scope-description

Added: 2026-11-20, investigate over `docs/history/backlog/2026-11-20-execute-plan-phase3-digest-scope-description.md` after Phase 3 freshness rejected the raw-diff digest.

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the item names one documentation surface and a single wording correction, with no open design choice, guard-bearing path, state-schema change, or new dependency.

Origins:
- docs/history/backlog/2026-11-20-execute-plan-phase3-digest-scope-description.md

Urgency: low - the freshness gate caught the mistaken digest before certification; the cost is avoidable rework when a branch includes backlog bookkeeping.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): update `agents/skills/execute-plan/phase-3-review.md` so code-family `source_digest` is explicitly defined by the selector-owned `reviewed_scope_bytes` contract in `scripts/corrections_record.py`, including its bookkeeping exclusions, and keep the `verify-digest` pointer consistent. Re-derive the current producer and validator surfaces, preserve the distinction between an empty diff and a non-empty bookkeeping-only diff, and add no validator, gate, ledger, or ceremony. Balance any operative text growth in the same file; run `python3 scripts/skill_text_budget.py --check`, the em-dash added-lines gate, and the public-hygiene scan. Delete the origin row per the covered-row rule and prune this entry with an `EXEC-PROMPTS-PRUNE` receipt in the same landing.

Rejected alternatives:
- Keep the raw-diff wording because the selector catches a mismatch: rejected because that creates avoidable repair work and the completed code-family digest-scope plan already makes the pathspec-filtered byte function canonical; evidence: docs/history/plans/completed/2026-10-24-code-family-cert-digest-scope.md
- Change `reviewed_scope_bytes` or restore whole-diff hashing: rejected because it would contradict the shared implementation consumed by the selector and validator (`scripts/corrections_record.py`, `scripts/review_record_selection.py`) and reopen the completed scope decision; evidence: scripts/review_record_selection.py
- Add a second validator or gate to reconcile the wording: rejected because the existing freshness check already identifies the mismatch and no additional incident justifies machinery; evidence: agents/skills/execute-plan/phase-3-review.md



Added: 2026-11-16, investigate over the interactive exec session that landed review-freshness-plan-corrections-chain-residuals (85f97a700; the corrections chain's row mint parked mid-pick)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the completion is one mechanical sequence with no open design choice - mint the operator-acked correction row for the already-landed residual-6 hunk, record the cross-session authorization entry, and re-verify the seal - all tooling existing; no skill-text or machinery change.

Dependency: the cross-session leg needs the writer-distinct-session dispatch arm that docs/history/plans/2026-11-13-corrections-writer-distinct-session-dispatch-gap.md owns (its origin row docs/history/backlog/2026-11-12-corrections-writer-distinct-session-dispatch-gap.md is covered-pending-execution); until that plan executes, the mint route stays closed and this entry waits (a session finding the covering plan still unexecuted records the wait and skips, never improvises the writer).

Origins:
- docs/history/plans/completed/2026-11-02-review-freshness-and-code-coverage-gaps.md (the archived plan whose residual-6 hunk landed uncertified-by-row)

Urgency: medium-low - the landed wording fix is already live and the seal round 32 binds the after bytes; the cost of waiting is corrections-chain provenance (the round carries no correction row for the delta), not behavior.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): re-derive from disk - confirm the covering writer-distinct-session plan has executed and its spawn arm is live; run scripts/plan_delta_classifier.py over docs/history/plans/completed/2026-11-02-review-freshness-and-code-coverage-gaps.md with --since 85f97a700's parent and --kind operator-acked (the script-verified leg refuses: the hunk sits in an inline-code excluded region), mint the receipt with the recorded operator direction of record (the 2026-11-16 live commit order), have the distinct writer session append the correction_authorizations entry per record_correction_authorization's guards, then verify the emitted row validates against the seal round 32 anchor and record the completion receipt in this entry's prune; if the classifier emits no row for an already-consumed delta, record that verification outcome as the completion and prune the entry.

Rejected alternatives:
- Leave the mint parked in the landing commit message and memory note only: rejected - neither surface is visible to the open-row surveys or the rolling-log readers, so the provenance debt never dispatches (the landing commit 85f97a700 names the park; this entry is the survey-visible home)
- Fold the completion into the covering writer-distinct-session plan's execution: rejected - that plan owns the dispatch machinery and is scope-frozen at its certified digest; the residual-6 completion is a consumer of that machinery, not part of it (docs/history/plans/2026-11-13-corrections-writer-distinct-session-dispatch-gap.md)
- Re-open a review round over the archived plan to certify the hunk by re-round: rejected - the certification-residual routing forbids a re-round for non-blocking findings and the corrections chain is the sanctioned post-landing edit route (docs/history/backlog/2026-11-02-review-freshness-plan-certification-residuals.md, deleted covered; agents/skills/plans/SKILL.md Plan Lifecycle)





EXEC-PROMPTS-RECEIPT-RIDER: runtime-scripts-home-reconcile-follow-up -> remainder landing in commit 1803fb087 (the focused r1 panel's blocking catch: the recovery row docs/history/backlog/2026-11-16-gate-liveness-ledger-home-only-rows-recovery.md sat untracked in the raced worktree and 1803fb087 landed it with its Cluster field added and the fence label corrected to jsonl; the sibling row's retargeted Cluster line now points at this row instead of duplicating the verifier-naming pointer; the stale skill-review-log keep-open line for the residue row is annotated resolved; receipt arithmetic clarified here without rewriting the landed receipt line: 81 live symlinks = 167 entries before minus 25 real files + 60 dangling + 2 residue dirs, plus the helper's repository symlink relink, and the 20 reconcile-time .bak count vs the origin row's 18-row 2026-10-18 baseline is the two 2026-11-07 sync-conversion backups plus that window's reconcile bak; the landed 405dcabe6 receipt line above is byte-unchanged per the prune-audit's same-commit rule; this rider's own first landing attempt (the amend of aa779dd59 into 1803fb087) missed the unstaged append, so this line is the append's landing)







EXEC-PROMPTS-RECEIPT-RIDER: inventory-count-reconciliation -> collateral restoration landing in this commit (the r1 panel's blocking catch: the completion's section splice deleted the two sibling durable receipts below that sat between the entry section and the next heading without their own landing commits claiming any deletion; both restored byte-verbatim from 4794aef39^, the receipt's own claims unchanged)





## boundary-plan-write-persistence-verification

Added: 2026-10-26, learn+investigate over the 2026-10-26 03:34 exec run (three silent plan-file checkbox-write losses in one execution run; lesson 241 records the per-run remedy, this entry lands it as operative skill text)

Work-type verdict: ad-hoc-able because the member carries a body-named single-surface fix with no open design choice: one persistence-verification clause appended to the light boundary's plan-edit step in `agents/skills/execute-plan/SKILL.md` (Step 1.4, Light boundary, line ~494), a tracked skill surface, no guard-bearing path, no new dependency, no state-schema change, no machinery (the eligibility test's body-named-fix clause, the Ad-hoc backlog arm bullet in `agents/skills/maintenance/decisions.md`, admits it). Group split: the roster's second member (`2026-10-10-execute-plan-plan-digest-handoff-drift.md`) is plan-worthy - its expected fix is a receipt-backed manifest-transition mechanism in `scripts/execute_plan_runtime.py`, a validator-adjacent surface - so it does not ride this entry; its reciprocal Cluster line records the grouping.

Origins:
- docs/history/backlog/2026-10-26-boundary-plan-write-persistence-verification.md
- docs/history/backlog/2026-10-10-execute-plan-plan-digest-handoff-drift.md (plan-worthy member, split out per the composition rule)

Urgency: low - the witnessed cost is one re-mark plus one re-commit per occurrence (three in one run), and lesson 241's per-boundary advice already bounds the damage; the residual cost is that the verification lives only in a lessons row a fresh implementer never reads.

Scope arms:
- Verification arm: the Step 1.4 light boundary's plan-edit step gains one clause: after the boundary commit, re-derive the plan's box state from disk and from the commit (`git show --stat HEAD` names the plan file; the unchecked-box count dropped by the number of boxes just marked), and on a mismatch re-apply the edit as its own verified commit before the boundary stands as resumable state.
- Mirror arm: where the boundary contract is restated by reference only, no text changes (the Reference contract rule); the clause lands once in the boundary's own home.

Orientation: read lesson 241 in `docs/maintenance/development_lessons.md`, then the light boundary's four legs at `agents/skills/execute-plan/SKILL.md` Step 1.4 (disk re-derivation: `grep -c '^### Step 1.4' agents/skills/execute-plan/SKILL.md` returns 1 at HEAD, and no persistence-verification wording exists there yet: `grep -c 'unchecked-box count' agents/skills/execute-plan/SKILL.md` returns 0). Introduction story: the boundary's commit leg trusts whatever the staging call picked up; the 2026-10-26 run witnessed three boundary calls where a successful in-call plan-file write produced a commit without the plan file and a clean worktree at HEAD, and the loss surfaced only at a Phase 3 review lens.

Prompt: Land the verification arm in `agents/skills/execute-plan/SKILL.md` Step 1.4 only; one clause, no narrative, no restatement of lesson 241's story; run the em-dash added-lines gate and the public hygiene scan over the changed file; pay growth by trimming one restated sentence in the same section; no admission wording is owed because no gate, validator, or ceremony is added.

Rejected alternatives:
- Move plan-file edits out of shell calls into the host write-tool path: rejected because the loss mechanism is unresolved (a plan-protection hook and a racing peer process are both unproven suspects), so rerouting the write path prices a workflow change against an unlocated cause; the verification clause catches the loss regardless of mechanism (witness: lesson 241, docs/maintenance/development_lessons.md)
- A post-commit plan-box counter validator gate on every boundary: rejected under the machinery admission protocol - no witnessed incident of a loss that survived the verification clause's detection, and the false-positive surface is every legitimate mid-run plan edit (docs/history/backlog/2026-10-26-boundary-plan-write-persistence-verification.md)
- Instrument the harness to root-cause the reverting mechanism first: rejected as premature pricing - one witnessed run, one pattern; the smallest arm that removes the witnessed cost (detect and re-apply at the boundary) outranks the architectural one; revisit if the loss re-witnesses after the clause lands (docs/maintenance/development_lessons.md lesson 241)
- Fix only the manifest projection (the plan-worthy sibling's shape): rejected for this member because the runtime manifest is not implicated in the witnessed losses - the boxes were lost from the plan bytes and the commit, not from `runtime_state.json` (docs/history/backlog/2026-10-10-execute-plan-plan-digest-handoff-drift.md, split disposition)

## investigate-cross-run-fix-recurrence

Added: 2026-10-26, operator-directed workflow-loop analysis

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/SKILL.md`): one clause in the existing Stage 2 text of `agents/skills/investigate/SKILL.md`, a single tracked skill surface with no open design choice; it adds no gate, validator, lock, ledger, or required ceremony.

Origins:
- docs/history/backlog/2026-10-26-investigate-cross-run-fix-recurrence.md

Stage 1 roster: the singleton origin above; the Stage 0 corpus survey found no open, uncovered sibling sharing this cross-run classification mechanism.

Urgency: low - the recent history contains adjacent follow-ups but does not prove a same-root recurrence; the October 26 lock-release change completed a missing recovery path after the October 25 closeout landing, while existing review-plan and execute-plan rules already handle recurrence within their respective runs.

Scope arms:
- Cross-run comparison: add one concise instruction to Stage 2 for cases where the new issue plausibly overlaps prior workflow work: compare the prior origin and landed fix with later incident or landing evidence, then record in the existing Orientation or recommendation whether the relationship is recurrence after a fix, regression from a fix, a missing complement, a separate root, or inconclusive. Cite the earlier fix and later witness for recurrence claims. Keep the comparison bounded to relevant history; add no record surface or ceremony. Pay for the added bytes by trimming equivalent wording in Stage 2.

Orientation: read the origin row; `agents/skills/investigate/SKILL.md` Stages 2-3; the covered review-plan nonconvergence origin and completed execute-plan recurrence plan; `docs/history/backlog/2026-10-19-dated-record-stamp-audit-arm.md`, `docs/history/backlog/2026-10-22-adhoc-landing-sentence-omits-land-squash-helper.md` (covered 2026-10-27 by EXEC entry `adhoc-arm-squash-helper-route`; trace via its EXEC-PROMPTS-PRUNE receipt), and `docs/history/backlog/2026-10-04-maintenance-doc-hygiene-review.md`; then inspect commits `058bbb7e0` and `3005cda9b`. The dated-stamp row owns a specific producer defect and the landing-route row (covered as above) owned a consumer defect, while the October 25/26 closeout pair is a missing recovery complement, not proof of the same bug recurring.

Prompt: Land the bounded cross-run comparison clause in `agents/skills/investigate/SKILL.md` Stage 2 only if the investigation confirms the current stage leaves the relationship decision materially implicit; otherwise record that Stage 2 is already adequate and leave the skill unchanged. Keep the instruction limited to plausibly related history and the existing Orientation or recommendation field. Add no machinery or required ceremony. Balance any skill-file growth by deleting equivalent bytes in the same change under the repository's skill text anti-growth rules. Run the public hygiene scan and the em-dash added-lines gate over touched files; do not broaden scope to the specific dated-stamp, landing-route, or maintenance-hygiene mechanisms.

Rejected alternatives:
- Add a cross-run recurrence ledger, validator, or gate: rejected under the Machinery admission protocol - no witnessed incident shows existing history cannot support the comparison, no repeated-root catch frequency is established, and the false-positive cost is durable classification noise on unrelated neighboring issues (origin: `docs/history/backlog/2026-10-26-investigate-cross-run-fix-recurrence.md`).
- Merge this item with the dated-stamp audit or landing-route omission: rejected because those rows name specific field and consumer-skill mechanisms with narrow remedies, while this item concerns how investigations relate potentially connected incidents across runs (`docs/history/backlog/2026-10-19-dated-record-stamp-audit-arm.md`; the landing-route row, covered 2026-10-27 by EXEC entry `adhoc-arm-squash-helper-route`)
- Rely only on the run-local recurrence policies: rejected because the review-plan and execute-plan policies scope their comparisons to one review or execution run and do not classify a later incident against an earlier landed fix (`agents/skills/review-plan/SKILL.md`; `agents/skills/execute-plan/SKILL.md`)

## duty-leg-primitive-precheck

Added: 2026-10-27, learn+investigate over the 2026-10-27 11:03 resume exec session (origin row below; project lesson 263)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md): the origin carries a body-named single-surface fix (one precheck clause in the Turn-start carrier re-arm duty of agents/skills/maintenance/zcode.md) with no open design choice, no guard-bearing edit path, no new dependency, and no machinery change; the eligibility test's body-named-fix clause admits it.

Origins:
- docs/history/backlog/2026-10-27-duty-leg-primitive-precheck.md

Urgency: low - the witnessed cost is three redundant listing calls and a plan stall in one fired session; no work was lost (no create was owed, so the delete leg was moot), and the loop guard's repeated-listing signature already surfaces the shape when it recurs.

Scope arms:
- Precheck clause: the Turn-start carrier re-arm duty in agents/skills/maintenance/zcode.md gains one clause after its delete-first ordering: a session whose prechecked toolset lacks the delete primitive records the proven-absent leg beside its re-arm decision (naming the duty and the missing primitive; the lingered spawner ages out and the automation-born cap never fires without a create) instead of planning the delete emission.

Orientation: read the origin row, then the Turn-start carrier re-arm duty bullet in agents/skills/maintenance/zcode.md (disk re-derivation: the duty orders the spawner delete "whatever its form" as the first primitive emission, and "lacks the delete primitive" is absent from the file at the tip by working-tree grep and git grep alike), the operator-ordered schedule surface paragraph of the same file (which already owns the "proven-absent deletion primitive" vocabulary for the cap-refused create path), project lesson #263 in docs/maintenance/development_lessons.md (the witness), and the reduced-toolset terminal rung of the Child dispatch ladder (which parks decided re-arm/dispatch actions, a different moment than delete-leg planning).

Prompt: Land the one clause per the scope arm in agents/skills/maintenance/zcode.md; prose only, no machinery, so no admission wording is owed; run the em-dash added-lines gate and the public hygiene scan; because zcode.md is a pinned module, also run bash scripts/check_maintenance_pins.sh and treat the pre-existing authoring stand-down gate span red as expected and unrelated; keep the byte change inside the duty bullet; delete the origin row per the covered-row rule with the EXEC-PROMPTS-PRUNE receipt line, removing this entry's section in the same change.

Rejected alternatives:
- Drop the spawner-delete leg for listing-only sessions outright: rejected on the remove-or-keep axis; the leg is load-bearing for create-needing sessions (the delete lifts the automation-born cap per the operator-ordered schedule surface ordering), so the correct shape is naming the proven-absent disposition where the leg is planned, not removing the leg (agents/skills/maintenance/zcode.md, the operator-ordered schedule surface paragraph)
- Extend the reduced-toolset terminal rung to own the delete-leg disposition: rejected because that rung parks decided re-arm/dispatch actions with paired payload copies, a heavier surface than a delete leg that is moot when no create is owed; the clause names the disposition at the duty the session is already reading (agents/skills/maintenance/zcode.md, the reduced-toolset terminal rung)
- Rely on project lesson #263 alone with no duty-text change: rejected because a fired session reads the duty text, not the lessons corpus, at the planning moment; the clause is the surface the loop actually loads (docs/maintenance/development_lessons.md #263, the why-line's planning-from-duty-text witness)
- A toolset-precheck gate refusing primitive-missing duty planning: rejected under the machinery admission protocol - no witnessed incident beyond redundant listings and a stalled plan, and the false-positive surface is every legitimately primitive-capable session's duty planning ("no witnessed incident" of script-catchable misfires)

Machinery admission: no gate, validator, lock, ledger, or ceremony is added; the arm is one prose clause; the gate alternative is rejected with the missing-incident absence named above.

## weekly-workflow-loop-review
Frozen: ad-hoc worktree `2026-10-26-weekly-workflow-loop-review` (2026-10-26)

Added: 2026-10-26, operator-directed decision to make workflow reflection recurring

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): one body-named, single-surface change adding a tracked task procedure under `docs/maintenance/recurring-tasks/`, with the cadence, report location, read-only boundary, and pilot decision already chosen; the existing registry supplies scheduling and task state, so no guard, state-schema, dependency, or gate change is needed.

Origins:
- docs/history/backlog/2026-10-26-weekly-workflow-loop-review.md

Stage 1 roster: singleton origin above. The prior cross-run recurrence item is already represented in `EXEC-PROMPTS.md` and concerns classification within an individual investigation, so it is not a sibling of this portfolio-level report task.

Urgency: low - the user requested the review, but one manually requested reflection does not establish a recurring same-root failure; the audit is read-only, though each run consumes the existing audit dispatch and authoring-lane slot.

Scope arms:
- Weekly portfolio reflection: add one `kind = "audit"` task file at a seven-day cadence. It uses the registry's default per-task state and `next_due`, writes one dated report under the facts-resolved `metrics_dir`, and reads only repository backlog rows, both prompt logs, relevant plans/dispositions, and commit history. On cold start, analyze the prior 30 complete days; afterward, analyze the interval since the previous report. Count work by distinct origin groups and separately count associated or unclassified commits. Categorize work as new capability, defect fix, workflow follow-up, or unknown; for plausible follow-ups, record recurrence, regression, missing complement, separate root, or inconclusive with origin and landing witnesses. End with an evidence-rated conclusion of improving, repeat-root pattern, mixed, or insufficient evidence; compare counts only when their windows and denominators match. Never infer recurrence from timing alone. After four reports, include a pilot-usefulness recommendation for the operator; do not change priorities, file backlog items, or introduce a gate.

Orientation: read the origin; `docs/maintenance/recurring-tasks/weekly-skill-review.md` and `docs/maintenance/recurring-tasks/friction-audit.md`; the generic registry consult in `agents/skills/maintenance/survey-arms.md`; the registry's configuration and state defaults in `agents/skills/maintenance/SKILL.md`; completed plan `docs/history/plans/completed/2026-10-03-recurring-task-registry.md` (especially its weekly-skill-review registration decision); completed plan `docs/history/plans/completed/2026-09-23-ai-harness-friction-audit.md`; the per-item cross-run treatment in `docs/history/backlog/2026-10-26-investigate-cross-run-fix-recurrence.md`; and the standard `metrics_dir` key and `.ai-playbook/metrics/` fallback in `agents/skills/docs-branch/SKILL.md`. The registry's default state record already supplies the due anchor.

Prompt: Add only `docs/maintenance/recurring-tasks/weekly-workflow-loop-review.md` with the header `id = "weekly-workflow-loop-review"`, `cadence_days = 7`, and `kind = "audit"`; use the registry's default state record, whose `next_due` is the due anchor, and resolve the dated local report home from `metrics_dir`. Keep the first report's window to the prior 30 complete days and later windows to the time since the previous report. Read repository artifacts only, state denominators and unclassified work explicitly, and make every recurrence or regression claim cite the earlier origin/fix and later witness; mark unresolved relations inconclusive. End each report with an evidence-rated conclusion of improving, repeat-root pattern, mixed, or insufficient evidence; compare counts only when windows and denominators match. The report is read-only and report-only: at report four, recommend whether to keep, narrow, or remove the pilot task for the operator to decide; never alter priorities or create backlog items. Do not add a skill, script, scheduler field, separate ledger, gate, or task-specific runtime machinery; the generic registry already lists, schedules, and records task state. Run the public hygiene scan and em-dash added-lines gate on the task file. Do not broaden the task to skill-text audits or the separate ad-hoc review-path issue.

Rejected alternatives:
- Create a workflow-reflection skill called by every investigate run: rejected because investigate's existing unit is one backlog group and emits one dispatch prompt, so a corpus-wide reflection would be repeated per item instead of run on its own cadence (`agents/skills/investigate/SKILL.md`)
- Fold the reflection into weekly-skill-review: rejected because that task rotates a bounded skill-text corpus and reports skill defects, while this review needs a whole-portfolio time window and task/landing relationships; combining them couples distinct report scopes to the skill rotation cursor (`docs/maintenance/recurring-tasks/weekly-skill-review.md`)
- Add a separate trend ledger, database reader, or causal dashboard: rejected under the Machinery admission protocol - no witnessed incident shows the existing backlog, prompt logs, plans, commits, and task state cannot support this report, and the false-positive cost is durable causal labels from incomplete telemetry (`docs/history/plans/completed/2026-09-23-ai-harness-friction-audit.md`)
- Keep reflection on demand only: rejected because it leaves the requested weekly cadence dependent on the operator remembering to ask, while the existing registry already provides a weekly due signal (`agents/skills/maintenance/survey-arms.md`)













## closeout-mirror-family-residuals

Added: 2026-10-27, learn+investigate over the 4 am WET exec carrier run (automation-ea20ad59; the landing session; origin rows below)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md), applied per origin row: each row is a small arm in an existing script or skill-text surface (the failed-entry printer, the step 5 digest-verification route, the replace path's write ordering, one report-level cross-check, a consolidation pass over already-landed prose), with no open design choice, no guard-bearing edit path beyond naming the check, and no new machinery (the gate-shaped hardening alternative is rejected below) - the small-single-surface shape admits all three, so the group routes as one entry by the uniform verdict.

Origins:
- docs/history/backlog/2026-10-27-closeout-mirror-residuals.md
- docs/history/backlog/2026-10-27-execute-plan-skill-mirror-growth-unbalanced.md
- docs/history/backlog/2026-10-27-closeout-replacement-failure-print-labels.md

Stage 1 roster: the three rows above, grouped by shared surface: the closeout-migration boundary-mirror family the covering plan introduced (docs/history/plans/completed/2026-10-24-closeout-migration-same-run-mirror-replace.md, landed 2026-10-27); defect classes differ (residuals/hardening, text growth, printer labels) but the arms share the same two files, so one run can carry them. Two of the residuals row's five items are recorded-only acceptances and owe no work (stated under Scope arms).

Urgency: low - all three origins carry Priority: low, every residual is fail-safe (conservative staleness, bounded residue, or cosmetic stderr), and the family landed today with its 243-check suite green, so no closeout is blocked until an arm lands.

Scope arms:
- Printer labels (origin 3): branch the failed-entry printer and the summary line in scripts/worktree_closeout_migrate.py on replacement-class failures (staging/install), keeping the existing copy-verification wording for the plain copy class; a regression in the script's suite pins each class's label.
- Digest-route extension (origin 1 item 2): extend worktree-first.md step 5's per-record digest-verification route to the `replaced` disposition (verify the replaced record against the migration manifest's verified+incoming_state digests), so the route's letter covers a record with no migrated entry.
- Interrupt-window parity (origin 1 item 1): mirror the producer's append-before-install pattern into the migrate-side receipt replacement (record the manifest entry before installing staged bytes), closing the post-install pre-record KeyboardInterrupt window that strands the `.repl-*.prior-tmp` sibling; a regression simulates the interrupt ordering.
- Identity cross-check (origin 1 item 3): a report-level line in cmd_boundary_mirror comparing --worktree against the manifest's run_worktree identity line (a mismatch is printed and included in the summary; it does not refuse - see the rejected gate alternative).
- Growth consolidation (origin 2): one consolidation pass over agents/skills/execute-plan/SKILL.md Step 1.4 (legs 1-4 dedup, boundary-worker machinery remnants) trading bytes against the recorded +1.1 KB net growth, per the repository's pay-for-growth discipline.
- Recorded-only, no work owed (origin 1 items 4-5): the refused-acquire lock-free manifest write and the premortem un-timeout'd source read stay as recorded acceptances; this entry neither opens nor closes them.

Orientation: read the three origin rows and the covering plan's Phase 3 residual section, then the surfaces: the failed-list printer and summary line plus `_replace_receipt_proven`/`_append_manifest`/`cmd_boundary_mirror` in scripts/worktree_closeout_migrate.py, worktree-first.md step 5, and execute-plan SKILL.md Step 1.4 legs 3-4. Disk re-derivation at write time (working-tree probes plus git probes at the tip): the plan archive, the script, its test suite, and both skill files all exist at the tip; the legacy summary label ("N file(s) failed copy verification") is present at scripts/worktree_closeout_migrate.py:1291 in both probes; the manifest's run_worktree identity line resolves (9 hits in the script at the tip).

Prompt: Land the arms as separate commits in one ad-hoc run grouped by surface (script arms together, skill-text arms together); run the script's test suite (unittest discover form), the em-dash added-lines gate, and the public hygiene scan; the panel is the focused code+testing panel for the script arms and the focused docs panel for the skill-text arms; no machinery admission wording is owed (all arms extend existing behavior; the gate-shaped alternative is rejected below); delete all three origin rows per the covered-row rule with the EXEC-PROMPTS-PRUNE receipt line, tidying sibling Cluster pointers and removing this entry's section in the same change; record the two recorded-only acceptances as unchanged.

Rejected alternatives:
- A refusing gate on worktree/manifest identity divergence: rejected under the machinery admission protocol - no witnessed incident ("no witnessed incident": the residuals row itself records that divergence already mirrors foreign bytes visibly at boundary time, so the check adds no protection a visible report lacks); the report-level cross-check is the smaller arm (docs/history/backlog/2026-10-27-closeout-mirror-residuals.md item 3)
- Post-hoc sweep of stranded `.repl-*.prior-tmp` siblings as the interrupt-window fix: rejected as symptom-shaped - the sibling is the prior-bytes recovery copy and a sweep would delete it; write-ordering parity with the producer's append-before-install pattern removes the window instead (docs/history/plans/completed/2026-10-24-closeout-migration-same-run-mirror-replace.md, the producer-side pattern)
- Pay the growth debt by deleting the boundary-mirror delegation from Step 1.4: rejected - the delegation is consumed operative text (the landed exit-semantics sentence and transfer-out lock-span clause ride it), so the trade comes from in-section repetition and boundary-worker remnants, exactly the candidates the origin row names (docs/history/backlog/2026-10-27-execute-plan-skill-mirror-growth-unbalanced.md)
- Reword all copy failures generically instead of branching the printer: rejected - the generic label is accurate for the plain copy class, and blurring it loses the copy-precision the existing wording was pinned for (scripts/worktree_closeout_migrate.py failed-list printer, the class the covering plan's tests assert)

Machinery admission: no gate, validator, lock, ledger, or ceremony is added; the identity cross-check is report-level, and the gate-shaped alternative is rejected above with the missing-incident absence named.



## execute-plan-phase3-panel-composition-residuals

Added: 2026-10-27, maintenance investigation of the low sibling discovered in the worker-capacity panel cluster

Work-type verdict: ad-hoc-able because the open residual is an exact three-surface wording consolidation with no design choice, implementation change, or guard-bearing path.

Origins:
- docs/history/backlog/2026-10-22-execute-plan-initial-pass-composition-drift-residuals.md

Stage 1 roster: this entry handles only the low text residual. The separate worker-capacity incident is already covered by execute-plan Phase 3's partial-panel and same-run resume clauses (`agents/skills/execute-plan/SKILL.md`).

Urgency: low - the composition source-of-truth deferral already landed and the remaining mismatch is wording that can reintroduce a five-worker default in three reader surfaces; the review finding rated it Low with no decision-authority loss (the residual origin and its cited review record).

Scope arms:
- In the worker template, defer initial panel composition to the supplied worker set and remove the restated five-worker default; in the fresh-review table, change `Initial full panel` to `Initial panel`; in the panel-selection orchestrator parenthetical, name the Phase 3 initial-pass deferral beside per-task intermediate selection.
- Keep the single source of composition authority in `agents/skills/review-agents/review-panel-selection.md`; pay any operative-text growth with equivalent deletion in the same files.
- Do not change retry, capacity, lens, or review-exit behavior; those are outside this residual.

Orientation: read the residual origin, its cited r1 review record, the completed panel-selection deferral, `agents/skills/execute-plan/subagent-prompts.md`'s Panel launch paragraph, `agents/skills/execute-plan/SKILL.md`'s Verify-fix vs fresh review table, and `agents/skills/review-agents/review-panel-selection.md`'s orchestrator list parenthetical.

Prompt: Make only the three exact wording consolidations in the origin's Expected section. Keep the panel-selection catalog as the single source of worker composition, preserve its focused-panel trigger, and balance operative-text growth with equivalent deletion in the touched skill files. Run the focused documentation review and the repository hygiene and text checks required for skill edits; do not alter worker execution, retry, or capacity policy. Delete the origin row under the ad-hoc covered-row rule, remove its `Cluster:` line from the medium worker-capacity origin, prune this entry with its `EXEC-PROMPTS-PRUNE` receipt, and commit those record changes with the prose edit.

Rejected alternatives:
- Change worker behavior or launch count to resolve the wording mismatch: rejected because the landed deferral already owns composition and the residual names only three stale statements, as witnessed in `docs/history/plans/completed/2026-10-22-execute-plan-phase3-initial-pass-panel-selection-reference.md`.
- Leave the three copies as-is: rejected because each still repeats or incompletely names the new composition source, which can restore a stale five-worker default in the worker template or fresh-review table, as witnessed in the residual origin's Expected section.
- Change worker retry or resume behavior while consolidating the prose: rejected because the existing bounded partial-panel and same-run resume clauses already cover the capacity incident, while this member is only a low prose consolidation, as witnessed in `agents/skills/execute-plan/SKILL.md`.

Machinery admission: no gate, validator, lock, ledger, or required ceremony is recommended; the wording consolidation changes no decision or execution behavior.






## missing-plan-review-series-pd5c64f3c-witness

Added: 2026-10-28, maintenance investigation over the 00:21 exec run's pick-2 teardown finding

Work-type verdict: ad-hoc-able because the origin passes the maintenance skill's Ad-hoc backlog arm eligibility test's bounded-single-session clause: it is one evidence sweep plus one disposition record with no design choice, no operative-text change, and no guard-bearing path.

Origins:
- docs/history/backlog/2026-10-28-missing-plan-review-series-pd5c64f3c-witness.md

Stage 1 roster: singleton. The nearest cluster sibling (the 2026-10-16 series-token citation-grammar row) is covered and owns a different mechanism (a parser that cannot see existing records); this origin's series does not exist anywhere on disk or in reachable history. No open sibling shares the lost-record mechanism.

Urgency: low - the discovering run already recorded the witness note in its exec receipt and the affected plan is landed and archived; the residual is a durable disposition for a dangling citation, not an active blocker.

Scope arms:
- Sweep the durable channels (session-log forensics, archived plan-review sidecars, git history over the authoring date window) for any recoverable bytes of the cited authoring review series; restore any found records to the primary reviews home under their cited names.
- When recovery is impossible, land one disposition note durably beside the plan's citation (the archived plan's header region or the row itself) recording the loss as witnessed-and-accepted, then delete the origin row per the covered-row rule and remove this entry with its `EXEC-PROMPTS-PRUNE` receipt in the same landing.
- Never fabricate record content; a reconstruction that cannot cite recovered bytes is a disposition note, not a recreated record.

Orientation: read the origin row; the archived plan `docs/history/plans/completed/2026-10-24-machinery-registry-witness-home-convention.md` (header citation); the discovering receipt `.ai-playbook/reviews/2026-10-28-plan-review-machinery-registry-witness-home-convention-exec-r1.md`; and the record-durability lesson family in `docs/maintenance/development_lessons.md` (deciding-turn teardown ordering).

Prompt: In one ad-hoc pass, attempt recovery of the review series cited by the archived machinery-registry-witness-home-convention plan: search the durable channels named in the orientation for any `pd5c64f3c` round records or sidecars. Restore found bytes to `.ai-playbook/reviews/` under their cited names; if nothing is recoverable, land a disposition note recording the witnessed loss beside the plan's citation, delete the origin row per the covered-row rule, and remove this entry with its prune receipt in the same change. Never fabricate record content. Run the em-dash and public-hygiene gates over touched files and land under the standard ad-hoc arm (worktree, focused panel, squash).

Rejected alternatives:
- Author a plan to prevent future series losses (a mirror-time gate on worktree removal): rejected for missing machinery admission - the record-durability checkpoint machinery already owns this duty and its failure was discipline, not a missing validator, and no new incident class is named; the witness is the corpus's deciding-turn ordering lesson in docs/maintenance/development_lessons.md
- Reconstruct the series from the archived plan's review-scope text without recovered bytes: rejected because fabricated record content breaks the reviews home's role as the record of record, witnessed by the discovering receipt .ai-playbook/reviews/2026-10-28-plan-review-machinery-registry-witness-home-convention-exec-r1.md; the disposition-note arm is the honest closure.
- Leave the dangling citation undocumented: rejected because the archived plan's header would keep citing a series no reader can resolve, as witnessed by the discovering run's two-command probes (filesystem glob plus `git cat-file` at the tip, both absent).

Machinery admission: no new gate, validator, lock, ledger, or ceremony is proposed; the gate alternative is rejected above with the missing-incident absence named (the existing record-durability duty covers the prevention class).

## seal-file-parse-poisoning-diagnostic

Added: 2026-10-29, learn Step 1.8 witness + investigate over the 2026-10-29 window-dispatch-hardening certification closeout (the C8 witness in the origin row; the field-line shape is project lesson 32's re-witness)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md): the item carries a body-named single-surface fix (the seal-resolution reporting path - the staging validator's degraded-grading warning plus a parse-diagnostic detail feeding it) with no open design choice, no new dependency, no guard, lock, ledger, or state-schema change; the never-guard-bearing clause holds because the repair arm is the reporting surface only - parse_seal's fail-closed whole-file None stays byte-for-byte.

Origins:
- docs/history/backlog/2026-10-21-seal-landing-survival-review-residuals.md (residual C8)

Stage 1 roster: the singleton origin above; its Cluster sibling (landing-diagnostic-selects-foreign-plan) shares the landing-diagnostic surface family but carries its own defect and fix, so it stays outside these scope arms.

Urgency: low - the witnessed cost is one misdirected repair iteration per poisoned seal file (the validator's degraded warning reads identically for an unparsable file and a missing entry, so the first repair appended a seal instead of fixing the annotation grammar); annotations to existing seal blocks are rare edits, lesson 32's re-witness already documents the field-line shape, and the residual cost is diagnostic ambiguity only.

Scope arms:
- Reporting: the staging validator's seal-resolution warning (scripts/validate_review_staging.py, the "no certification seal entry resolves for round %d" emission) distinguishes the unparsable-file case (parse_seal returned None) from the absent-or-no-entry case, naming the seal file and the first offending line when derivable; the degraded-grading behavior for a resolvable-but-unresolvable-for-this-round shape is unchanged.
- Library detail: scripts/corrections_record.py parse_seal exposes the offending line to its caller without changing the fail-closed whole-file None contract (a side channel or exception field); the None contract itself is byte-preserved.
- Tests: the corrections/staging focused suites gain the poisoning case (a prose line inside a round block) asserting the new distinct warning; the existing degraded-grading warnings stay pinned.

Orientation: read the C8 witness in the origin row, then parse_seal in scripts/corrections_record.py (the line loop whose non-field, non-blank arm returns None for the whole file; the docstring's unparsable-marker contract), then the warning emission in scripts/validate_review_staging.py, then lesson 32's re-witness in docs/maintenance/development_lessons.md. Disk re-derivation at entry write: the non-field-line refusal arm exists at the tip by working grep and git grep (scripts/corrections_record.py:656), the warning text exists at the tip (scripts/validate_review_staging.py:4629), and the C8 line is present in the origin row's working tree.

Prompt: Using the ad-hoc backlog arm, land the distinct unparsable-file reporting per the scope arms; run the corrections and staging focused suites plus the em-dash added-lines gate and the public hygiene scan; no machinery is added, so the admission line below is the rejection record; mark the C8 residual fixed in the origin row (the row's other residuals stay open) with the EXEC-PROMPTS-PRUNE receipt line, removing this entry's section in the same change.

Rejected alternatives:
- Loosen parse_seal to skip malformed lines and parse the remainder (keep-and-widen): rejected - partial trust in a corrupt seal file could grade a certification against a stale entry; the fail-closed whole-file None is the parser's deliberate contract (scripts/corrections_record.py parse_seal docstring, the unparsable-marker clause)
- A standalone seal-file lint at authoring time (new machinery): rejected under the machinery admission protocol - no witnessed incident beyond the one diagnostic misdirection, the field-line rule is already documented (lesson 32's re-witness), and the lint's false-positive surface is every hand-edited seal ("no witnessed incident" of a corruption the lint would catch that the distinct warning would not)
- Silence the degraded-grading warning when the file is unparsable: rejected - the warning is load-bearing on the expected degradation path (seals that fail to resolve degrade to the exact-match rule and pass with a warning), and hiding it removes the signal that grading narrowed (evidence basis: docs/maintenance/development_lessons.md lesson 141)

Machinery admission: no gate, validator, lock, ledger, or ceremony is added; the arms reshape one existing warning's text and expose a parse diagnostic; the gate-shaped alternative is rejected above with the missing-incident absence named.

## successor-dispatch-sha-echo-verify-reach

Added: 2026-10-29, learn + investigate over the 2026-10-29 interactive exec mandate closeout (the focused docs panel's second-producer residual; origin row below; the covering landing 35595ad5 added the duty and the consumer-side adjudication this entry extends to the second site)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md): the item carries a body-named single-surface fix (one clause at the successor-dispatch recording sentence in agents/skills/maintenance/template-execution.md), tracked skill text only, no new dependency, no state-schema or guard change, no machinery removal; the row's two named shapes (an inline echo-verify sentence vs a by-reference pointer) collapse to one under the repository guidelines' single-homing rule, so no open design choice remains.

Origins:
- docs/history/backlog/2026-10-29-dispatch-sha-second-recording-site.md

Stage 1 roster: the singleton origin above; no open sibling shares the dispatch-recording surface (the removed covering entry's other panel residual went to the review watchlist, not a row).

Urgency: low - the consumer side is already protected for any producer (the failure-cap conjunct's git-history adjudication names a phantom baseline a recording defect before failure credit is read), so the residual gap is prevention text at one rarely-exercised second site (successor-chained dispatches).

Scope arms:
- Single clause: the successor-dispatch duty's recording sentence in agents/skills/maintenance/template-execution.md ("the successor plan file's sha256 recorded at dispatch time") restates itself as a by-reference pointer to the Step 5/6 dispatch-recording conventions (the shape agents/skills/maintenance/decisions.md's chaining clause already uses, "per the Step 5 conventions"), carrying the echo-verify duty without duplicating its text.
- Gates: the maintenance pins suite beside the standard text gates (em-dash added-lines, public hygiene).

Orientation: the restated clause exists at the tip by working grep and git grep (agents/skills/maintenance/template-execution.md, one "recorded at dispatch time" hit each; introduced 867f8ed7e 2026-10-18, predating the duty); the duty exists at the tip (agents/skills/maintenance/scheduling.md, one "echo-verify" hit each, landed 35595ad5); the consumer adjudication exists at the tip (agents/skills/maintenance/failure-cap.md, one "recording defect" hit each).

Prompt: Using the ad-hoc backlog arm, land the by-reference pointer clause per the scope arms; run the pins suite and the standard text gates; delete the origin row per the covered-row rule and remove this entry's section in the same change with the EXEC-PROMPTS-PRUNE receipt line.

Rejected alternatives:
- Duplicate the full echo-verify sentence inline at the second site (keep-and-widen): rejected - duplicated producer-contract text drifts independently, and the by-reference form is the repo's established shape for a restated convention (evidence: the chaining clause's "per the Step 5 conventions" form in agents/skills/maintenance/decisions.md)
- A machine check that every recorded dispatch_plan_sha carries a same-turn echo witness (new machinery): rejected under the machinery admission protocol - no witnessed incident at this second site (the witnessed phantom baseline was the (idle)-dispatch site the landed duty already covers), the expected catch frequency is a successor dispatch that both skips the pointer and records an unverified sha, and the false-positive surface is every schema-valid historical entry ("no witnessed incident" at this site)
- Leave the clause as-is relying on the consumer-side adjudication: rejected - prevention absent at the site is the row's witnessed finding (the focused panel's unamended-second-recording-site pattern); the adjudication detects a phantom baseline only after a stand-down conjunct reads it

Machinery admission: no gate, validator, lock, ledger, or ceremony is added; the arms replace one restated sentence with a pointer; the machine-check alternative is rejected above with the missing-incident absence named.

## prune-audit-same-branch-receipt-rewrite-flag

Added: 2026-10-29, learn Step 1.9 witness + investigate over the 2026-10-29 exec-run session (the pick 1 landing's prune-audit flag; the composition practice is project lesson 301)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md): the item carries a body-named single-surface fix (one fixture reproduction plus the receipt-line class's excusal read in scripts/check_prompt_log_origins.py, ending in a recorded verdict) with no open design choice at entry time - the entry closes the design choice itself (reproduce first; a checker change only on a reproduced false positive), no new dependency, no guard, lock, ledger, or state-schema change; the never-guard-bearing clause holds because the diagnostic arm is read-only over the checker.

Origins:
- docs/history/backlog/2026-10-29-prune-audit-same-branch-receipt-rewrite-flag.md

Stage 1 roster: the singleton origin above; its Cluster sibling (2026-10-24-collateral-served-nul-origin-uncaught-valueerror) shares the checker surface but carries its own defect class (an uncaught ValueError in --collateral-served, not receipt-line flag semantics), so it stays outside these scope arms.

Urgency: low - the witnessed cost is one composition cycle per landing whose branch rewrites a receipt line mid-branch (one squash and an audit re-run); the audit behaved fail-closed (a flag costs a recomposition, never a lost receipt), the practice side is already landed (lesson 301), and the residual is the unresolved trigger question only.

Scope arms:
- Reproduction: a fixture branch adds a receipt-ledger line in one commit and rewrites its wording in a second; `scripts/check_prompt_log_origins.py --prune-audit --base` runs over it, and the flag's presence or absence is recorded against the excusal conditions in the receipt-line class (`_line_removals`, `newly_added_receipt_pairs`, `receipt_compare_slug`).
- Verdict: a reproduced flag on the same-commit re-add shape files the targeted excusal widening as its own follow-up (the fixing change carries the machinery admission fields); a clean run or a trigger traced to a different shape closes the row works-as-designed citing lesson 301's composition discipline.
- No checker edit inside this entry's own scope: the diagnostic is read-only; any widening lands separately with its own gates and panel.

Orientation: read the finding in the origin row, then the receipt-line removal class in scripts/check_prompt_log_origins.py (the pure receipt-line-deletion loop: the "retoken shape" comment, the `newly_added_receipt_pairs` excusal, and the RECEIPT-LINE-REMOVED-WITHOUT-WITNESS emission), then the promoting plan docs/history/plans/2026-10-28-pending-receipt-removal-audit-promotion.md (the correctness clause the excusal implements: deletions detected, later re-additions recognized; landed b6b0f7e21), then lesson 301 in docs/maintenance/development_lessons.md. Disk re-derivation at entry write: the flag class and the excusal exist at the tip by working grep and git grep, the promotion landing b6b0f7e21 exists and is dated 2026-10-29, and the origin row is present in the working tree and at HEAD.

Prompt: Using the ad-hoc backlog arm, run the reproduction and record the verdict per the scope arms; run the checker focused suite plus the em-dash added-lines gate and the public hygiene scan; no machinery is added, so the admission line below is the rejection record; delete the origin row per the covered-row rule (works-as-designed close) or mark it narrowed to the filed widening (reproduced-flag close) in the same change, with the EXEC-PROMPTS-PRUNE receipt line removing this entry's section.

Rejected alternatives:
- Widen the retoken excusal to same-branch introductions now, without the reproduction (keep-and-widen): rejected - the witnessed flag's precise trigger is not re-derived (the pre-squash branch commits are reflog-only), so the widening would edit a validator against an unverified shape, and an over-wide excusal masks real cross-commit receipt loss, the exact harm class the promotion formalized (evidence basis: docs/history/plans/2026-10-28-pending-receipt-removal-audit-promotion.md, the correctness clause)
- Remove the receipt-line removal class (remove): rejected - the class is the promoted arm of the witnessed same-day receipt-ledger losses that pre-registered its own promotion (docs/history/backlog/2026-10-28-pending-receipt-removal-warning-promotion.md, Status: covered; founding witnesses in the completed 2026-10-22 prune-audit row), so removal discards demonstrated protective value
- A pre-landing composition gate refusing land-worktree when branch deltas rewrite a receipt line (new machinery): rejected under the machinery admission protocol - one witnessed friction cycle, the practice already documented (lesson 301), and the false-positive surface is every legitimate mid-branch retoken ("no witnessed incident" of a loss the gate would prevent that the existing fail-closed flag does not)
- Rely on the net-diff view alone and drop the per-commit walk (remove): rejected - the per-commit walk is the promotion plan's own correctness layer (deletions detected per commit with one-for-one reconciliation), and the witnessed flag fired in its fail-closed direction, costing one recomposition rather than a lost receipt

Machinery admission: no gate, validator, lock, ledger, or ceremony is added; the arms are a read-only reproduction and a recorded verdict; the widening and gate-shaped alternatives are rejected above with the missing-incident absence named, and a reproduced-flag follow-up carries the four admission fields in its own fixing change.

## primary-rooted-orphan-done-manifest-drain

Added: 2026-10-30, learn+investigate over the window-dispatch-hardening resume-carrier session (origin row below)
Updated: 2026-11-01, learn Step 1.9 anchored re-investigation over the 2026-11-01 scheduler-turn drains (the witness-refused subclass scope arm and its rejected alternative below)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md), by the body-named single-surface-fix clause: the arm is a one-time bounded drain of runtime residue using only the existing remedy ladder (the classifier plus disposition-manifest, recover-manifest, finalize-manifest, and the boundary-side gate-removal), no open design choice (the adjudication recipe is canonical: development_lessons.md #45 root match plus the landed-work proof), no tracked-surface edit beyond the row deletion, no guard-bearing path, no new dependency, no machinery; the verdict survives the 2026-11-01 subclass witness because the witness-refused head is explicitly out of the arm's scope (scope arm below), keeping the drained set free of open design choices.

Origins:
- docs/history/backlog/2026-10-30-orphaned-done-run-manifest-pool.md

Stage 1 roster: the singleton origin above. The Stage 0 sweep found no open row sharing the orphan-manifest defect class: the nearest rows own different objects (2026-10-09-done-recursive-tmp-sweep-safety owns recursive-deletion safety; the gate-report-retention family owns report retention intervals), and the landed manifest-state classification plan owns the classifier, not the pool.

Urgency: low-medium - the witnessed cost is real but bounded: one primary done setup was blocked 2026-10-29 by the then-newest orphan and resolved through the printed remedy ladder within the same closeout; 43 orphan groups stand as of 2026-10-30 (10 primary-rooted, the class that surfaces to every future primary closeout whose marker chain reaches one).

Scope arms:
- Enumerate: re-derive the orphan set at run time with the classifier's group semantics (a run-id group is terminal when any of its files carries complete, adopted, or dispositioned); the 2026-10-30 count (43 groups, 10 primary-rooted) is orientation, not the worklist.
- Adjudicate per group: root match per development_lessons.md #45, holder liveness, worktree presence, and the landed-work probe (the run's owned paths at its start commit against the base branch history); disposition-manifest only for provably dead roots, exactly per its dead-root-only gate.
- Leave-in-place with a recorded reason for every live or unprovable group; a live holder's group is never touched.
- The persistent witness-refused head stays out of scope: `20261025T194856Z-75b095a82a7d` (dead root since 2026-10-25) refuses disposition-manifest on the deliverables witness (its owned plan path resolves through no witness arm), so the drain records it as park-for-operator (witness override adoption, missing-evidence supply, or a standing leave-in-place reason; the 2026-11-01 scheduler-turn witnesses and census are in the origin row) and spends no drain slot on it, per the tool's witness-first refusal behavior; an adoption-chain close is unavailable without a consuming adopter boundary. Census counts for this arm derive per development_lessons.md lesson 352 (the classifier's own three-field filter).
- Execution claims stay out of scope: that residue has its own stale-registration doctrine and lane.
- No machinery change of any kind: the drain uses the tools as they stand; the origin-row deletion is the only tracked-surface edit.

Orientation: read the origin row, then the classifier and remedy subcommands in scripts/done_sweep_gates_lib.py (classify_run_boundary, disposition-manifest, recover-manifest, finalize-manifest), the refusal-and-remedies site in scripts/done_run.sh setup, and development_lessons.md #45 for the live-root adjudication recipe. Disk re-derivation at entry write: the 2026-10-29 witness manifest carries its dispositioned record on disk (read back at write time) while git check-ignore confirms the whole manifest corpus is gitignored runtime state; the origin row exists in the working tree and at HEAD (3f66b26e1).

Prompt: Using the ad-hoc backlog arm, run the bounded drain per the scope arms (enumerate, adjudicate, disposition the provably dead, record the leaves), then delete the origin row per the covered-row rule with the EXEC-PROMPTS-PRUNE receipt line removing this entry's section in the same change; the public hygiene scan and the em-dash added-lines gate run over the run's changed tracked surfaces.

Rejected alternatives:
- An automated GC arm inside done setup (keep-and-widen the setup path): rejected under the machinery admission protocol - one witnessed friction block is the whole incident record, and a destructive sweep at setup time is the exact hazard class the recursive-tmp-sweep-safety row fences ("no witnessed incident" of residue harm beyond adjudication friction); the bounded human-adjudicated drain is the smaller arm (docs/history/plans/completed/2026-10-27-done-recursive-tmp-sweep-safety.md)
- Blanket-disposition every orphan past an age threshold (keep and narrow the pool by age): rejected - the dead-root-only gate exists for the witnessed live-root misadoption hazard, and age is not liveness (a hours-old group may hold a live session; development_lessons.md #45, the live-root classification)
- Widen disposition-manifest with a no-witness excusal arm for proven-dead roots (keep-and-widen the tool): rejected for this arm - the operator direction on the persistent head is owed and undecided (witness override adoption, missing-evidence supply, or a standing leave-in-place reason), and deciding a witness-override policy inside a drain run would be mid-lane gate editing, forbidden without a plan; witnessed 2026-11-01 in both scheduler turns (docs/history/backlog/2026-10-30-orphaned-done-run-manifest-pool.md)
- Drain the execution claims lane in the same run (widen scope): rejected - claims carry their own stale-registration doctrine with its own provably-dead bar and a fleet-wide blocking failure mode; mixing lanes doubles the blast radius of one misjudgment (docs/maintenance/development_lessons.md #224, the takeover liveness proof; #110, the claim ownership chain)
- Do nothing (keep): rejected - the witnessed block recurs at every primary closeout whose marker chain reaches an orphan, and the pool has grown monotonically since 2026-10-01 (the origin row's measurement)

Machinery admission: no gate, validator, lock, ledger, or ceremony is added; the drain is cleanup-shaped with existing tools, and the automation and age-threshold alternatives are rejected above with the missing-incident absence named.
## plan-readiness-deleted-files-path-vocabulary

Added: 2026-10-30, investigate pass over an origins-closure exec run (origin row below; fresh witness confirms the existence-check refusal)

Work-type verdict: exec-type; the remedy is a bounded validator-and-template edit with no open design choice: a planned-deletion marker in the plans `Files:` grammar recognized by `scripts/plan_readiness.py`'s existence check (check (c)) and coverage-warning leg, mirroring the existing `*(new)*` exemption.

Origins:
- docs/history/backlog/2026-10-30-plan-readiness-deleted-files-path-vocabulary.md

Urgency: medium - every future plan whose closure deletes a tracked file (origins closure, row removals) hits the same pre-round refusal after its task body lands and must improvise the same prose workaround; witnessed once 2026-10-30, cost one mid-run skill-gated plan repair.

Scope arms: a `*(deleted)*` marker exempting the existence check; the marker checked against the diff so a stale deletion record still fails; coverage-warning alignment; template documentation in the plans skill.

Orientation: read the existence check in scripts/plan_readiness.py (the Files-path loop and its `*(new)*` exemption), then the _plan_files_items grammar, then the witnessed run's repaired plan docs/history/plans/2026-10-25-review-plan-nonconvergence-disposition.md. The marker must stay a record of intent (the path must actually be deleted by the task's commit), never a silent escape from coverage.

Prompt: Implement the planned-deletion marker: extend the plans `Files:` grammar and `scripts/plan_readiness.py` so a `*(deleted)*` annotated path passes the existence check while a deletion annotation on a path the task's commits do not actually delete still fails; align the FILES-COVERAGE warning leg; add the marker to the plans template; focused validator selftest coverage for pass and stale-record refusal shapes; em-dash and hygiene gates; delete the origin row per the covered-row rule in the same change.

Rejected alternatives:
- Prose-only workaround as doctrine (keep-and-document): rejected - it was the witnessed remedy and it hides deletion intent from the validator's coverage checks (witness: the repaired Task 1 Files list)
- Exempt all Files paths from existence checking (remove): rejected - the check catches stale planned paths before implementation, demonstrated value across the plan corpus (witness: the existence check in scripts/plan_readiness.py)
- A separate Deletions: section (new grammar): rejected - duplicates the Files grammar's path-token machinery for one marker's worth of value; the marker rides the existing list shape (witness: the _plan_files_items grammar in scripts/plan_readiness.py)

Machinery admission: validator edit only, no new gate; the marker narrows a false-positive refusal class (one witnessed catch, the workaround as false-positive cost), sunset with the validator's own review cycle.

## review-plan-fresh-review-route-stop

Added: 2026-10-30, learn over the reauthorization-disposition execution (Task 1 disposition record landed on the run branch)

Work-type verdict: ad-hoc-able by the single-surface-fix clause: the witnessed defect is a completed execution noncompliance whose owning clauses were verified to already close the route; the residual is a recorded incident, not a machinery gap.

Origins:
- docs/history/plans/completed/2026-10-26-authoring-resume-after-operator-reauthorization.md (Task 1 disposition record)

Urgency: low - the clauses verified correct at the cited sites; a repeat would be a fresh noncompliance instance, already covered by Blocker recovery's record-and-continue duty.

Scope arms: none beyond the landed record; no skill edit, no validator, no gate.

Orientation: read the Task 1 disposition record in the completed plan, then the four owning clauses it cites (maintenance decisions.md Blocker recovery; review-reconciliation SKILL.md section 4; review-plan SKILL.md Step 5 and Step 2 launch precondition).

Prompt: no dispatch; the record itself is the artifact. If a second stop-after-authorization instance is witnessed against these same clauses, reopen with the new witness.

Rejected alternatives:
- Add a clarification clause (edit): rejected by the plan's own Task 2 gate - no proven gap, and the three surfaces already direct the authorized route (witness: docs/history/plans/completed/2026-10-26-authoring-resume-after-operator-reauthorization.md)
- File a standalone backlog row (duplicate): rejected - the disposition record in the completed plan is the durable home and the origin row is already closed covered (witness: docs/history/plans/completed/2026-10-26-authoring-resume-after-operator-reauthorization.md)

Machinery admission: nothing added.

## reauthorization-plan-annotation-precision-lows

Added: 2026-10-30, investigate over the session that executed the authoring-resume-after-operator-reauthorization plan (Phase 3 r1 review deferred the three Lows into the origin row)

Work-type verdict: ad-hoc-able by the single-surface-fix clause: the remedy edits annotation prose in one completed plan file and one backlog row, no code, skill, or validator surface.

Origins:
- docs/history/backlog/2026-10-30-reauthorization-plan-annotation-precision-lows.md

Urgency: low - no behavior surface; the cost is a history reader mis-resolving the checkbox's literal `(<completed plan path>)` + `Covered by:` shape against the attested row-convention citation, and the closure-of-record ambiguity between a subject-only branch commit and the true closure commit.

Scope arms: tighten Task 2's verify-annotations in the completed plan to cite the attested convention (living-path Status citation, no Covered-by line) explicitly beside the literal shape; name the PRUNE-receipt commit (893566f95) as the peer prune the "no other row or catalog edits" wording did not enumerate; annotate the subject-only closure-subject branch commit (daed83b02) as carrying no closure edit with the closure of record named.

Orientation: read the origin row's three deferred Lows and its durable witness (.ai-playbook/reviews/2026-10-30-authoring-resume-after-operator-reauthorization-code-review-r1.md), then the Task 2 disposition record in docs/history/plans/completed/2026-10-26-authoring-resume-after-operator-reauthorization.md; the tighten lands only "when next touching the archived plan or the row" per the row's own remedy clause, so the dispatch may record a defer disposition instead of editing if no touch is due.

Rejected alternatives:
- Add a validator enforcing the literal checkbox shape across completed plans (machinery arm): rejected - one witnessed instance, no recurring catch, and the attested convention deliberately differs from the literal shape, so enforcement would codify the wrong target; admission test fails ("no witnessed incident" beyond the single review note)
- Leave the annotations as written (remove/do-nothing): rejected - the reviewer-attested gap is exactly that a literal-shape reader cannot reach the attested basis; the tightening is the row's own suggested remedy and costs nothing (witness: docs/history/backlog/2026-10-30-reauthorization-plan-annotation-precision-lows.md)
- Retroactive commit-subject rewrite to move the closure subject onto the true closure commit (history arm): rejected - rewrites landed history for a readability nit the annotation resolves at zero risk (witness: docs/history/backlog/2026-10-30-reauthorization-plan-annotation-precision-lows.md)

Machinery admission: nothing added; the recommended arm removes ambiguity in existing prose.

## task-primary-capability-request-attach-disjunct

Added: 2026-10-31, learn/investigate over the task-primary-worktree-archive-refusal execute-plan session (operator-directed over the 03:00 WET one-shot run, landed b7b6afa41)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): a body-named single-clause wording widening in one skill file's already-landed paragraph - widen the capability request in `agents/skills/execute-plan/worktree-first.md` step 6's archival shape from "detach or rebind with a checkable postcondition" to also name unmanaged-primary-checkout attach as the second acceptable disjunct, paid from same-paragraph slack per the anti-growth rules - no code surface, no open design choice, no new dependency, no gate or state change.

Origins:
- docs/history/backlog/2026-10-31-task-primary-capability-request-attach-disjunct.md

Urgency: low - the operative text is narrower than, not contradictory to, the covering run's Task 1 disposition of record; the adjacent limit sentence ("attach refuses unmanaged checkouts") already keeps the gap inventory complete, so nothing misleads a reader today; the widening rides the next edit of the same paragraph.

Scope arms: one bounded docs-only edit to the step-6 archival-shape paragraph: insert the attach disjunct into the capability-request clause with a checkable postcondition named for it, byte-balanced within the paragraph; re-run the affected pins/test class after the edit and expect only tracked baseline red; the vendored/runtime twins land in the same change or leave a tracked landing path.

Orientation: `agents/skills/execute-plan/worktree-first.md` step 6 (the archival shape sentence of record, landed in b7b6afa41 together with the peer gate-removal wording); the origin row; docs/history/plans/completed/2026-10-27-task-primary-worktree-archive-refusal.md (the Task 1 disposition naming both disjuncts).

Rejected alternatives:
- Leave the skill text as-is and let the completed plan's disposition carry the disjunct: rejected on the remove-or-keep axis - the skill file is the operative lifecycle source the next executor reads, so a capability request narrower than the recorded evidence is the exact fidelity gap the covering plan's review targeted (witness: the origin row's problem statement; agents/skills/execute-plan/worktree-first.md step 6, verified by grep at HEAD)
- Fold the widening into the covering run's landing itself: rejected at review time to avoid a third fold-and-review cycle for a non-blocking fidelity item; the durable row plus this entry is the sanctioned deferral shape (docs/history/backlog/2026-10-31-task-primary-capability-request-attach-disjunct.md, Alternatives)
- Remove the "attach refuses unmanaged checkouts" limit sentence to resolve the tension by deletion: rejected - the sentence is a true capability statement of the app's current surface and deleting it would hollow the gap inventory the capability request depends on for context (witness: the paragraph's own attested operation list at `agents/skills/execute-plan/worktree-first.md` step 6)

Machinery admission: nothing added; the recommended arm removes no gate and adds none.

Disk re-derivation at the entry's write (2026-10-31): the origin row exists in the working tree and at HEAD (filesystem probe + `git cat-file -e`); the operative clause "detach or rebind with a checkable postcondition" and the limit sentence "attach refuses unmanaged checkouts" confirmed by grep at HEAD in `agents/skills/execute-plan/worktree-first.md`.

## lesson-139-empty-set-remedy-refresh

Added: 2026-10-31, learn/investigate over the gate-removal-empty-owned-set-remedy execute-plan run (landed 790096fcb)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): a one-sentence corpus refresh in `docs/maintenance/development_lessons.md` lesson #139 - reword the remedy clause to match the gate's landed two-input remedy line and re-anchor the certified-plan caveat to the claims path - no code surface, no open design choice, no gate or state change.

Origins:
- docs/history/backlog/2026-10-31-lesson-139-empty-set-remedy-refresh.md

Urgency: low-medium - the corpus currently contradicts the gate's own printed remedy: lesson #139 says the only remedy is a `--claims` file and forbids a header edit, while the landed gate (`_GATE_EMPTY_SET_REMEDY_LINE` in `scripts/worktree_closeout_migrate.py`, printed at the empty-owned-set refusal) offers the header citation as the first attainable input; a stuck run following the lesson over the printed line mis-prices a legal repair.

Scope arms: one bounded docs-only edit to lesson #139's Rule sentence: name both attainable inputs exactly as the gate prints them (a `Plan review record:`/`Plan review:` header citation, or a `--claims` file listing review-record paths), and keep the digest caveat scoped to digest-bound certified plans where the claims path is the safe option; re-run the maintenance pins script after the edit and expect only tracked baseline red; the origin row is deleted per the covered-row rule in the same change with the EXEC-PROMPTS-PRUNE receipt line, removing this entry's section.

Orientation: `docs/maintenance/development_lessons.md` lesson #139 (Rule sentence), `_GATE_EMPTY_SET_REMEDY_LINE` and its print site in `scripts/worktree_closeout_migrate.py` (disk re-derivation at write time), the covering plan `docs/history/plans/completed/2026-10-27-gate-removal-empty-owned-set-remedy.md`, and the origin row.

Rejected alternatives:
- Refresh the lesson inside the covering run's own landing: rejected - the row was filed by that run's intermediate review as a deferred Low, and folding a corpus edit into the landing would have widened the audited boundary commit; the row-plus-entry is the sanctioned deferral shape (docs/history/backlog/2026-10-31-lesson-139-empty-set-remedy-refresh.md, Origin line)
- Pin the lesson's remedy sentence in the maintenance pins suite so it cannot re-drift: rejected on the machinery-admission axis - no witnessed incident of a refreshed lesson re-drifting, the refresh is a one-time accuracy fix, and a pin would price permanent maintenance for no catch (no witnessed incident; evidence basis: `scripts/check_maintenance_pins.sh` freezes none of lesson #139's sentences)
- Delete lesson #139 and let the gate's printed line be the single source: rejected on the remove-or-keep axis - the lesson carries the post-pass teardown verification rule and the printed-step ownership routing, which the gate does not print; deleting it would orphan that guidance (docs/maintenance/development_lessons.md lesson #139, Rule + Why)

Machinery admission: nothing added; the recommended arm is corpus prose; the pins alternative is rejected above with the missing-incident absence named.

Standing pre-authorization: the operator's standing maintenance exec mandate covers this entry's ad-hoc run; no contested recommendation stands.

Disk re-derivation at the entry's write (2026-10-31): the origin row exists in the working tree and at HEAD (filesystem cat + `git cat-file -e`); lesson #139's "empty owned set" text confirmed at HEAD by `git grep` (2 hits); the gate's two-input remedy line confirmed at HEAD by `git grep` in `scripts/worktree_closeout_migrate.py` (1 hit).

## boundary-mirror-transfer-in-gap-lesson-329

Added: 2026-10-31, learn/investigate over the 02:00 WET one-shot execute-plan run (teardown-staging-record-mirror, landed 374f75cfa)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the witnessed defect is already remedied by the durable record - lesson #329 in `docs/maintenance/development_lessons.md` (landed 5736d2449) captures the mechanism, trigger, rule, and witness - so no machinery, code, or skill-text surface remains; the residual is the lesson itself plus this entry as the second-witness dispatch marker.

Origins:
- docs/maintenance/development_lessons.md (lesson #329, Transfer Session Logs Into the Run Worktree Before Any Boundary Mirror)

Urgency: low - the rule is captured and the run's own remedy (copying the session dir into the worktree before each boundary mirror) cleared the leg on first retry every time; the only cost is the per-boundary first-attempt exit-1 noise, which the lesson's Rule sentence tells future runs to avoid up front.

Scope arms: none beyond the landed lesson; no skill edit, no script change, no gate. The Phase 0 transfer-in instruction already names the canonical transfer (Worktree-first standard, Transfer-in implementation); the lesson operationalizes it for the session directory specifically.

Orientation: `docs/maintenance/development_lessons.md` lesson #329; `scripts/worktree_closeout_migrate.py` `boundary-mirror` (worktree-side source reads); the Worktree-first standard's Transfer-in implementation (the canonical transfer the lesson points at); the sibling cluster row `docs/history/backlog/2026-10-15-execute-plan-closeout-remedy-mirror-wording.md` (shared boundary-mirror wording surface, distinct defect).

Prompt: no dispatch; the lesson is the artifact. If a future run witnesses the same all-paths-missing first mirror attempt despite the lesson's rule, reopen with the new witness.

Rejected alternatives:
- Teach `boundary-mirror` to fall back to primary-side sources when the worktree copy is missing: rejected on the remove-or-keep axis - the helper's worktree-side read is the identity bound that keeps receipts tied to the run worktree, and a silent fallback would mask the transfer-in gap the lesson exists to close (witness: the receipt identity binding in `scripts/worktree_closeout_migrate.py`, verified by grep at HEAD)
- File a backlog row for a Phase 0 transfer-in enforcement gate: rejected on the machinery-admission axis - no witnessed incident of a run proceeding past a failed mirror with data loss (every first attempt here was repaired within the boundary and receipts landed on retry), so no admission test passes (no witnessed incident; evidence basis: the run's manifest rows in `.ai-playbook` and lesson #329's Why)
- Fold the lesson into the Worktree-first standard's Transfer-in paragraph instead of the lessons corpus: rejected - the standard already owns the canonical transfer duty and the corpus is where per-mechanics incident witnesses live; duplicating the operational detail in operative skill text would grow the skill without a new rule (witness: the Transfer-in implementation paragraph in `agents/skills/execute-plan/worktree-first.md`)

Machinery admission: nothing added; both machinery-shaped arms are rejected above with the missing-incident absence named.

Disk re-derivation at the entry's write (2026-10-31): lesson #329 exists in the working tree and at HEAD (filesystem probe + `git cat-file -e 5736d2449:docs/maintenance/development_lessons.md`); the receipt identity binding confirmed in `scripts/worktree_closeout_migrate.py` by `git grep` at HEAD; the sibling row exists in the working tree and at HEAD (filesystem probe + `git cat-file -e`).

## docs-branch-floor-review-lessons-334-335

Added: 2026-10-31, learn/investigate over the interactive $maintenance exec run (docs-branch-supported-python-runtime, landed b3dcd1f62)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): both witnessed defects are already remedied by durable records - lesson #334 (bash octal `10#` version arithmetic, landed e6c09729e) and lesson #335 (author validator-valid review pairs from a passing twin) in `docs/maintenance/development_lessons.md` capture mechanism, trigger, rule, and witness - so no machinery, code, or skill-text surface remains; the residual is this entry as the second-witness dispatch marker, and the run's two non-blocking finding classes ride their own backlog rows (`docs/history/backlog/2026-10-31-docs-branch-floor-review-residuals.md`, `docs/history/backlog/2026-10-31-docs-branch-floor-doc-polish.md`).

Origins:
- docs/maintenance/development_lessons.md (lessons #334, #335)
- scripts/docs_branch_sync.sh (below-floor preflight, landed b3dcd1f62; the octal-degrade witness surface)

Re-witnesses: lesson #35 (lock exports die at the tool-call boundary) re-witnessed by the same run's landing - an acquire in one shell invocation left the next invocation's `land-worktree` refusing on missing `MERGE_LOCK_DIR`, and the abandoned own hold needed `merge-stale-clean` before the single-invocation acquire-land-release retry passed.

Urgency: low - both lessons are captured and landed; the run's own remedies cleared every gate on retry; residual cost is validator round-trip noise for future record authors, which lesson #335's Rule sentence collapses.

Scope arms: none beyond the landed lessons; no skill edit, no script change, no gate. The review-staging skill already owns the scaffold-first recipe (its SKILL.md drafting step); lesson #335 operationalizes it for the exec-record family and the mint key name.

Orientation: `docs/maintenance/development_lessons.md` lessons #334/#335; `scripts/validate_review_staging.py` `--scaffold`/`--hard` (the fence set that produced the round-trips); `scripts/review_usage_capture.py mint` (the `minted_at_ms` key); `scripts/docs_branch_sync.sh` preflight (the octal witness surface); the two backlog rows above (the deferred Low findings' durable home).

Prompt: no dispatch; the lessons are the artifacts. If a future run witnesses a zero-padded version component reaching production output, or another multi-round ERROR loop staging a record whose family already has a passing twin, reopen with the new witness.

Rejected alternatives:
- Fix BC-2 (octal `10#`) in the run instead of backlogging: rejected on the off-plan-findings axis - it was a non-blocking Low outside the plan's must-fix scope, and folding it would have invalidated the blocking-clean r1 digest and forced an r2 witnessed in the r1 record's calibration; the record lives under `.ai-playbook/reviews/2026-10-31-docs-branch-supported-python-runtime-code-review-r1.md` beside plan docs/history/plans/completed/2026-10-28-docs-branch-supported-python-runtime.md
- Backfill the archive-egress exec record by editing the landing message with `--ack-egress`: rejected - the operator had not directed that specific archive in-turn, so the acked-egress exception did not apply; the completion-record leg was the sanctioned evidence route and passed on retry (witness: the guard's sanctioned-exits text in the landing attempt output; `scripts/reverse_squash_guard.py` check-archive)
- Widen the review panel to a full lens set for the two-task plan: rejected on the budget-proportionality axis - the declared complexity was small, and the focused two-lens panel returned blocking-clean on the first round, witnessed in the r1 record's ### Panel counts beside plan docs/history/plans/completed/2026-10-28-docs-branch-supported-python-runtime.md

Machinery admission: nothing added; all machinery-shaped arms are rejected above with the missing-incident absence named (no witnessed incident of a blocking finding missed by the focused panel, nor of a zero-padded component reaching production output).

Disk re-derivation at the entry's write (2026-10-31): both backlog rows exist in the working tree and at HEAD (filesystem cat + `git cat-file -e`); lesson #334 confirmed at HEAD by `git grep` (1 hit); lesson #335 confirmed in the working tree at `## 335.` (filesystem probe; committed in the same turn's learn commit e6c-class, verified by `git log -1` before this write); the landed commit `b3dcd1f62` verified via `git log --oneline -1` at main.

## plan-doc-evidence-pointer-discrimination

Added: 2026-10-31, learn+investigate over the session-channel-zcode-runtime-derivation-empty execution run (anchored on the run's two backlogged Phase 3 rows)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): both origins name bounded guidance/text fixes with the shapes already prescribed in the rows (a house-style pass over plan-header review-series citations; a discriminating-needle rewrite of one plan family's Validation Commands or a plans-skill guidance tightening) - no open design choice, no new machinery, no guard or schema change; the second origin's option (a) spans are already rg-verified against the landed docs.

Origins:
- docs/history/backlog/2026-10-31-plan-review-record-glob-infix.md
- docs/history/backlog/2026-10-31-plan-validation-grep-needles.md

Urgency: low - both defects are informational today: the readiness gate locates review records by slug logic rather than the header glob, and the covering run completed with the doc paths additionally pinned by a discriminating selftest (37 arms), so a reader or a rerun is misled only in the narrow shapes the rows name; the cost recurs per new plan, not per existing one.

Scope arms: one bounded docs-and-guidance session: (1) settle the plan-header review-series citation house style together for both named shapes - the run-id infix (or the plans skill resolving a dateless citation itself) and the snapshot-exclusion shape (a dateless glob matches the `.backup-20261030T*` twins beside the genuine records), and normalize the two sibling plans the glob-infix row names; the citation form the closeout series primitive actually recognizes is the tokenless `*-plan-review-<slug>-r*.md` (optional `-p<8hex>` infix), witnessed by the landing-day citation fix e160db2d6 after a literal `-p*` infix form reported a present series missing; (2) reword the covering plan family's doc-path Validation Commands to the per-file discriminating spans option (a) the grep-needles row already verified, or tighten the plans skill's Validation Commands guidance so must-fix doc paths get non-pre-existing needles by construction; the family's plan is archived, so the digest-churn concern that parked the row no longer applies.

Orientation: both origin rows whole; docs/maintenance/development_lessons.md lessons 69 (derive a downstream match pattern from on-disk names, third witness 2026-10-31) and 335 (author a validator-valid review pair from a passing twin); the closeout series primitive in scripts/worktree_closeout_migrate.py `_series_members`; the archived plan docs/history/plans/completed/2026-10-30-session-channel-zcode-runtime-derivation-empty.md.

Rejected alternatives:
- Add a validator gate that checks every plan header's review-series citation against disk at readiness time: rejected for missing machinery admission - the witnessed catches (the landing-day gate-removal refusal and the informational glob mismatch) were both caught by existing machinery at zero added-gate cost and remedied citation-only, and a readiness-time glob validator's false-positive cost (churning plan digests mid-execution, the exact concern that parked the glob-infix row) is priced in the row itself (evidence basis: docs/history/backlog/2026-10-31-plan-review-record-glob-infix.md; docs/maintenance/development_lessons.md lesson 69).
- Fix the two sibling plans' header globs inside this investigation: rejected - the skill ends at the log entry and the rows' own remedy shape (a house-style pass) covers them with the infix-and-snapshot shape settled once rather than twice (evidence basis: the sibling paths named in docs/history/backlog/2026-10-31-plan-review-record-glob-infix.md)
- Retro-edit the archived plan's Validation Commands as part of the covering run: rejected on the record at capture time - the certified plan digest churned mid-run would have invalidated the executing review chain's binding; the row was the sanctioned capture (evidence basis: docs/history/backlog/2026-10-31-plan-validation-grep-needles.md, Why-not-fixed-now paragraph)

Machinery admission: nothing added; the machinery-shaped arm is rejected above with the missing-incident absence named (no witnessed incident of a readiness failure caused by an unchecked header citation; both catches rode existing gates).

## hard-mode-clause-pointer-residual-fix-trio

Added: 2026-10-31, learn+investigate over the hard-mode-clause-pointer-residuals exec closeout session (carrier-fired resume session; run landed a5024b396)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): all three origins name bounded, body-prescribed fixes to the freshly landed clause-pointer surface in `scripts/validate_review_staging.py` and `scripts/check_maintenance_pins.sh` - re-case one dead marker and re-derive its pin probe, add leader rows with byte-real pins from enumerated emit sites, sharpen a check's failure diagnostics, harden one `python3 -` herestring invocation; no open design choice, no new dependency, no new machinery (all removal/narrowing or existing-family extension), no gate or state change.

Origins:
- docs/history/backlog/2026-10-31-witness-ledger-pointer-marker-case-dead.md
- docs/history/backlog/2026-10-31-clause-pointer-residual-under-routing-families.md
- docs/history/backlog/2026-10-31-clause-pointer-r2-residual-improvements.md

Urgency: medium - the landed state routes a handful of real ERROR lines to the bare skill pointer or a wrong-but-existing section (advisory print-layer only, pinned behavior unaffected), and every future table edit pays the unenforced-invariant cost the r2 panel named; the fixes are each one row or one assertion.

Scope arms: one bounded validator-and-pins session: (1) re-case the `witness ledger` marker to the real emission prefix and re-derive its selftest probe from the emit site (respect the `post-fix round` ordering caveat); (2) add leader rows from the residual rows' enumerated families (`required top-level field` ahead of `source_digest`, the COVERAGE date-fence / hyphenated mint-pair / freshness Metadata variants, the full-panel composition siblings, a routing-neutral `severity disagrees` row) each with a byte-real pin; (3) make the set-equality failure diagnostic symmetric (both set differences plus counts); (4) harden the import-based live-count herestring against cwd stdlib shadowing (`-P`/`-I` or spec_from_file_location); (5) align the predicate docstring/comment precision notes from the r2 rows. Run the selftest and pins suite fresh; the extractor completeness assertion must stay green both directions.

Orientation: the three origin rows whole; `SKILL_CLAUSE_POINTERS` and `_skill_clause_pointer` in `scripts/validate_review_staging.py` (landed a5024b396); the r2 review record `.ai-playbook/reviews/2026-10-31-hard-mode-clause-pointer-residuals-code-review-r2.md` (findings F1-F7 carry the per-finding evidence).

Rejected alternatives:
- Fold the residuals into the run's own landing: rejected at review time - r2 certified clean with zero blocking findings, and the certification-residual routing requires durable backlog capture rather than a third review round; the r1 fix round already took the blocking share; witness: the r2 record's Summary verdict ready=yes and the r2-residual row's creation in the same change, .ai-playbook/reviews/2026-10-31-hard-mode-clause-pointer-residuals-code-review-r2.md, landed a5024b396
- Remove the quote-position anchoring to eliminate the quoted-only under-capture class: rejected on the remove-or-keep axis - the anchoring kills the C3 misroute class with mutation-proven pins and one uniform rule; removing it reintroduces the witnessed misroute to fix an advisory-only under-fire (witness: lesson in the r1 record F1, `docs/history/backlog/2026-10-31-clause-pointer-r2-residual-improvements.md` last bullet).
- Add `source_digest` to the quoted-template exemption set instead of a leader row: rejected - the exemption matches anywhere and would widen the misroute surface the r2 risk lens measured; the leader row routes the whole missing/null family by first-match-wins without reopening that window; witness: the r2 record's F1 Comment, probe-backed, .ai-playbook/reviews/2026-10-31-hard-mode-clause-pointer-residuals-code-review-r2.md, landed a5024b396

## execute-plan-review-panel-selection-reference-repoint

Added: 2026-10-31, learn+investigate over the same closeout session (Step 1.8 skill-usage issue capture)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): a bounded three-reference re-point in one skill file - `agents/skills/execute-plan/SKILL.md` names `review-panel-selection.md` bare in three operative places while the real file lives at `agents/skills/review-agents/review-panel-selection.md`; no code surface, no open design choice, no new machinery.

Origins:
- docs/history/backlog/2026-10-31-execute-plan-missing-review-panel-selection.md

Urgency: medium - every execute-plan run's Step 1.2b and Phase 3 worker-set resolution silently falls back to deriving tiers when the reference does not resolve, so the tier-selection contract is undiscoverable at the moment of use and is re-derived (uncontrolled) run after run.

Scope arms: one docs-only edit: re-point the three references at the review-agents path in the form the skill set uses for cross-skill pointers, verify the linked sections exist (Per-task intermediate review selection; Targeted follow-ups), and confirm no other bare reference to the file remains in the executing skill set.

Orientation: the origin row whole; `agents/skills/execute-plan/SKILL.md` Step 1.2b, the Residual-acceptance exit row, and Phase 3 Step 3.1; `agents/skills/review-agents/review-panel-selection.md` (the real home, verified on disk).

Rejected alternatives:
- Copy `review-panel-selection.md` into `agents/skills/execute-plan/`: rejected - a duplicated file drifts from the review-agents home and violates the single-home rule for cross-cutting skill modules; the pointer re-point is the one-change fix; witness: the file exists and is maintained there, agents/skills/review-agents/review-panel-selection.md
- Inline the tier-selection rules into execute-plan's SKILL.md: rejected on the cost axis - the selection contract is shared across review consumers and inlining duplicates it into a second home with two update sites; witness: the file's shared-consumer structure at agents/skills/review-agents/review-panel-selection.md
- Leave the bare references and rely on executing sessions to derive tiers: rejected - the fallback is exactly the uncontrolled derivation this row witnessed twice in one run (witness: the origin row's problem statement).

## corrections-record-operand-recursion-containment

Added: 2026-10-31, investigate over the interactive exec session that landed corrections-chain-recursion-refusal-and-pins (learn second witnesses already landed 56a84206e; anchored pass on the session's filed row)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the origin row names a bounded, body-prescribed fix to one script and its test file - widening three except tuples and moving one `json.dumps` inside an existing guard in `scripts/corrections_record.py`, plus refusal-mapping tests mirroring the seven-test shape the sibling plan landed; no open design choice beyond the row's named MemoryError-arm decision, no new dependency, no gate, validator, lock, or state-schema change.

Origins:
- docs/history/backlog/2026-10-31-corrections-record-operand-recursion-unguarded.md

Urgency: low - the unguarded sites are fail-closed by construction (a crash never grants authority), the trigger needs write access to the primary checkout and an adversarially deep operand, and the residual is a traceback instead of the established named refusal family.

Scope arms: one bounded script-and-test session over `scripts/corrections_record.py` and `scripts/test_corrections_record.py`: add `RecursionError` to the two parse except tuples (`load_corrections`, `append_corrections`) AND to the append guard's tuple, move the append `dumps` inside that guard, map failures to the existing named refusal legs, and pin with tests mirroring the deep-state/serialization shape of the sibling plan; the same session decides the row's recorded MemoryError arm (widen the writer guard's class set, or record the indent-amplification as an accepted writer-contract risk) and, if touching the refusal text, renders the "not writable" trailing cause only for the OSError family per the row's false-prefix residual.

Orientation: the origin row whole; the sibling plan `docs/history/plans/completed/2026-10-29-corrections-chain-recursion-refusal-and-pins.md` (landed 7179bc995, the mirrored two-line shape and its seven tests); lesson #142 in `docs/maintenance/development_lessons.md` (the decode-error catch-tuple family); the row's Accepted residuals section.

Rejected alternatives:
- Widen only the two parse tuples and leave the append `dumps` outside the guard: rejected - the row's original suggested fix wording had exactly this hole; RecursionError is not an OSError, so a serialization-depth failure still escapes the un-widened append guard (evidence basis: docs/history/backlog/2026-10-31-corrections-record-operand-recursion-unguarded.md Origin paragraph, corrected by review finding F3)
- Route the MemoryError/giant-string class through a new size precheck validator before serialization: rejected on the machinery-admission axis - no witnessed incident of the giant-write firing (the risk panel's probe triggered allocation pressure only synthetically), so a new blocker lacks its incident, catch-frequency, and false-positive pricing; the row's fold-the-decision arm is the smallest step that removes the witnessed traceback class (evidence basis: .ai-playbook/reviews/2026-10-31-corrections-chain-recursion-refusal-and-pins-code-review-r1.md finding F5)
- Leave the sites unguarded as acceptable operational noise: rejected - the named-refusal family is the established contract at every adjacent boundary (lesson #142; the sibling plan's landed receipt legs), so the traceback is a contract outlier, not an accepted posture (evidence basis: docs/maintenance/development_lessons.md lesson #142)

Machinery admission: nothing added; the precheck-validator arm is rejected above with the missing-incident absence named.

Disk re-derivation at the entry's write (2026-10-31): the three sites confirmed by `grep -n "except (ValueError, UnicodeDecodeError)" scripts/corrections_record.py` (both parse sites) and `sed -n 1494,1498p scripts/corrections_record.py` (the `dumps` outside the `except OSError` guard); the sibling plan confirmed at `git cat-file -e main:docs/history/plans/completed/2026-10-29-corrections-chain-recursion-refusal-and-pins.md`; lesson #142 confirmed by grep in docs/maintenance/development_lessons.md.

## hygiene-scanner-accepted-residuals-durable-home

Added: 2026-11-01, investigate over the 22:58 exec carrier session that landed hygiene-scanner-frozen-arm-and-report-residuals (830119aff)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): a body-named single-document edit - restore the accepted-residual acceptance record into `scripts/scan-public-hygiene.sh`'s own comment block so the two standing residuals keep a durable home at HEAD; no code behavior change, no open design choice, no dependency, no gate or state change.

Origins:
- docs/history/backlog/2026-10-30-report-scope-degradation-and-toctou-residuals.md (deleted per the covered-row rule in 830119aff; its residuals 2 and 5 lost their durable home - recover the record text from `git show 830119aff^:<path>`)
- .ai-playbook/reviews/2026-10-31-hygiene-scanner-frozen-arm-code-review-r1.md (the landing's focused review record)

Urgency: low - both residuals are fail-visible by design and accepted, but a future editor scanning HEAD finds no record of the acceptance (the origin rows were consumed, the script carries no residual comment, the lessons corpus has zero hits), inviting accidental closure or re-litigation without the witnessed pricing.

Scope arms: one bounded single-document edit: a short accepted-residuals comment block at the report-scope functions in `scripts/scan-public-hygiene.sh` recording (a) the two TOCTOU windows (a tracked path entering or leaving the scope between the git enumeration and the rg open; the shared patterns file changing between the `-f`/`-r` gate and the read inside the process substitution) as fail-visible-by-design acceptances that closing would need an atomic snapshot the scan sizes do not justify, and (b) the message-channel half-pin (the gate-level pin asserts the ordinary stub row never becomes a warning but not that it stays out of the finding message); the split-debris acceptance stays recorded where it already lives (the done gate's report-forwarding comment in `scripts/done_sweep_gates_lib.py`). An optional same-session selftest comment line may point at the block; no behavioral pin required.

Orientation: `git show 830119aff^:docs/history/backlog/2026-10-30-report-scope-degradation-and-toctou-residuals.md` (the deleted row carrying the original acceptance wording and pricing); `scripts/scan-public-hygiene.sh` (the report-scope functions the block annotates); the split-debris acceptance comment in `scripts/done_sweep_gates_lib.py` (the recorded-residual shape to mirror).

Rejected alternatives:
- Re-create the deleted origin rows under new names: rejected on the covered-row rule axis - the rows were consumed by the landing, and re-creating them resurrects consumed state the same rule exists to prevent (evidence basis: repository guidelines, Commit & PR Guidelines covered-row rule; landing commit 830119aff)
- Fold the residuals into the lessons corpus as a lesson: rejected - they are design acceptances on one mechanism, not incident lessons; the code comment is the surface an editor of the mechanism actually reads (evidence basis: grep at write time finds zero TOCTOU or half-pin hits in docs/maintenance/development_lessons.md)
- Close the TOCTOU windows with an atomic scope snapshot instead of recording them: rejected, machinery arm - no witnessed incident of either window firing, both fail visible by design, and closing them needs an atomic snapshot the scan sizes do not justify; the deleted row records the acceptance explicitly (evidence basis: `git show 830119aff^:docs/history/backlog/2026-10-30-report-scope-degradation-and-toctou-residuals.md`, residual 2)

Machinery admission: nothing added; the atomic-snapshot arm is rejected above with the missing-incident absence named.

Disk re-derivation at the entry's write (2026-11-01): `grep -n "TOCTOU\|split-debris\|half-pin" scripts/scan-public-hygiene.sh scripts/done_sweep_gates_lib.py` returns only the split-debris acceptance comment in the gate lib (zero TOCTOU or half-pin hits); `git cat-file -e HEAD:docs/history/backlog/2026-10-30-report-scope-degradation-and-toctou-residuals.md` fails while `git show 830119aff^:...` succeeds, so the acceptance text survives only at the landing's parent; the lessons-corpus absence confirmed by the same grep over docs/maintenance/development_lessons.md.

## scheduler-state-notes-at-timestamp-shape

Added: 2026-11-01, learn Step 1.9 investigate over the automation-born author turn session ee6cde74 (parallel-carrier cycle, compaction-resumed)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): one bounded convention sentence in `agents/skills/maintenance/state-file.md`'s notes field line plus an optional same-change stamp correction on the two witnessed values; no code, no open design choice, no dependency, no gate (the machinery arm is rejected below).

Origins:
- docs/history/backlog/2026-11-01-scheduler-state-notes-at-timestamp-shape.md

Urgency: low - the structured notes `at` field is advisory (incident and residue records no script consumes mechanically: working-tree grep and tip git grep over scripts/ find no reader of the notes array), so nothing breaks today; the exposure is one wrong-shaped stamp per imprecise write, and the ISO-shaped hybrid reads as parseable to a future consumer until it fails at parse time.

Scope arms: (1) one sentence in the notes field contract: an `at` value must be either an exact parseable ISO-8601 timestamp or an explicitly human-readable dated label, never an ISO-shaped string carrying placeholder characters, and the stamp is derived from the current operation's clock at write time; (2) same-change correction of the two witnessed stamps where their true write times remain re-derivable from the state file's own surrounding records.

Orientation: `agents/skills/maintenance/state-file.md` (the notes field line and the decision-shape-drift contract's canonical-spelling clause, dac9da757); the schema reconciliation landing d7f0c47e6 (which declared the `<iso or dated label>` tolerance from live entries); the origin row.

Rejected alternatives:
- Add a schema validator refusing placeholder-shaped or future-dated `at` values at write time: rejected, machinery arm - no witnessed incident of a consumer failing (the field is advisory; the no-consumer absence is the evidence basis), catch frequency low, false-positive cost nonzero (a validator would block an urgent incident note over a stamp nit), so the admission protocol's smallest-arm rule keeps the remedy in contract wording plus writer discipline (repository guidelines, Machinery admission protocol section)
- Narrow the tolerance to exact ISO only, dropping the dated-label arm: rejected - the dated-label tolerance was the schema reconciliation landing's deliberate shape declared from observed live entries (d7f0c47e6), and retro-narrowing it would invalidate tolerated pre-existing entries for no witnessed harm beyond the hybrid this entry already excludes
- Leave the contract as-is and rely on corpus discipline alone: rejected - the tolerance line demonstrably produced the hybrid within the witnessed cycle (two wrong-shaped stamps from two peer sessions in one hour, origin row), so the ambiguity is active at the surface writers actually read, not a dormant wording nit (evidence basis: the origin row's Observed section)

Machinery admission: nothing added; the validator arm is rejected above with the missing-incident absence named.

Prompt: Apply the one-sentence contract clarification to the notes field line, run `bash scripts/check_maintenance_pins.sh` (the touched skill file sits in the pins-adjacent family) and expect only the tracked baseline red, correct the two witnessed stamps where re-derivable, and record the stamps' corrected values in the landing receipt.

Disk re-derivation at the entry's write (2026-11-01): the two witness values confirmed by reading the `notes` array of `.ai-playbook/scheduler-state.json` (gitignored runtime surface; the quoted stamps in the origin row are the durable evidence); the schema tolerance line confirmed by `grep -n 'dated label' agents/skills/maintenance/state-file.md`; the canonical-spelling clause confirmed by `grep -n 'canonical timestamp spelling' agents/skills/maintenance/state-file.md`; the no-consumer absence confirmed by working-tree grep and tip git grep over `scripts/` for notes-array readers (both empty).


## closeout-migrate-manifest-flag-kind-ambiguity

Added: 2026-11-02, learn Step 1.9 investigate over the 23:00 exec carrier session's closeout phase (landing 7364691cc)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the item passes the single-surface-fix clause - a one-line help-text clarification on `boundary-mirror`'s `--manifest` argument in `scripts/worktree_closeout_migrate.py` (and optionally its argparse help siblings) naming the expected file kind and the tuple's original-living-path rule; no open design choice, no dependency, no schema change, no new refusal gate, so no machinery-quarantine clause applies.

Origins:
- docs/history/backlog/2026-11-02-closeout-migrate-manifest-flag-kind-ambiguity.md

Urgency: low - two fail-closed refusals in one closeout, each precisely messaged and one-retry recoverable; no data loss, and the discriminator is already recorded in the origin row and the session-run records.

Scope arms: (1) extend `boundary-mirror`'s `--manifest` help string to name the expected file (the session `manifest.md`, never the migration-shape `closeout-migration.json`) and that the stable tuple's plan_path is the manifest's original living plan path, not the post-archive `completed/` path; (2) optionally the same one-line kind-note on the adjudicator path's `--manifest` help. Machinery admission: nothing added; both arms are help-text only, and the validator/rename arm is rejected below with the missing-incident absence named.

Orientation: `scripts/worktree_closeout_migrate.py` (`cmd_boundary_mirror` tuple reader and the adjudicator's migration-manifest reader probing `closeout-migration.json` first), `scripts/test_worktree_closeout_migrate.py` HelpCatalogTest exact command/flag pins (lesson 4496 witness: re-pin unions, never replaces), and the origin row.

Rejected alternatives:
- Rename one of the two `--manifest` flags (for example `--session-manifest` vs `--migration-manifest`): rejected - it churns a landed CLI contract across pinned help catalogs and every skill/recipe citation for friction that two precise fail-closed refusals already bound (HelpCatalogTest exact pins, scripts/test_worktree_closeout_migrate.py; the witnessed cost is two retries with clear messages, origin row)
- Make `boundary-mirror` accept the migration JSON and derive the session tuple from it: rejected - the migration-shape JSON deliberately lacks the session stable tuple (it binds the authoring/run branch and migrated paths instead); deriving a session identity from it would weaken the tuple check that just refused correctly (scripts/worktree_closeout_migrate.py tuple reader, the witnessed refusal)
- Parse-time validator refusing a non-manifest.md file at `boundary-mirror --manifest` by filename: rejected - no witnessed incident beyond the two immediately self-recovered refusals (machinery admission protocol, repository guidelines; the missing-incident absence is the evidence basis), and the fail-closed tuple check already refuses the wrong file with a precise message
- Documentation-only remedy (lesson or skill-text note, no script change): rejected as the primary arm because the friction recurs exactly at the CLI surface where the help string is read - witnessed 2026-11-02 when the wrong file kind was supplied despite the origin row's discriminator being available (origin row triage question); the origin row and this entry remain the documentation arm regardless

## blocker-recovery-text-residual-set

Added: 2026-11-02, learn Step 1.9 investigate over the same session's exec run (landing bb9908367; the three origins were filed in-branch by that run's review rounds)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the group is uniform wording-only edits on one already-landed surface (the Blocker recovery paragraph in `agents/skills/maintenance/decisions.md` plus the two Integration Points entries), each arm a single-sentence touch executable in one ad-hoc pass; no open design choice, no dependency, no schema change, and no new refusal gate, so no machinery-quarantine clause applies.

Origins:
- docs/history/backlog/2026-11-02-stale-baseline-arm-byte-debt.md
- docs/history/backlog/2026-11-02-blocker-recovery-byte-payment-source.md
- docs/history/backlog/2026-11-02-ip-boundary-pause-arm-compression.md

Cluster: the three origins are one sibling set (each row carries the other two as Cluster: lines; shared surface is the Blocker recovery text landed by bb9908367).

Urgency: low - all three residuals are informational-with-tracked-payment shapes; no operative behavior is wrong today (the byte debt is disclosed in the landing commit and the debt row, the compressed boundary arms attribute the rule to decisions.md by name), so the pass rides the next natural touch of the surface rather than demanding its own dispatch.

Scope arms: (1) pay the +558 cumulative body-byte debt on `agents/skills/maintenance/decisions.md` from a same-file dedup or absorbed rewrite when the surface is next touched (the debt row names the shape); (2) restore the three-arm boundary phrasing ("judged unrecoverable, a pause recorded, or the operator asked") in the two Integration Points entries, or add an explicit pauses-included clause; (3) if the rewrite is re-opened anyway, re-source Task 1's payment closer to the rewrite itself (the byte-payment-source row). Machinery admission: nothing added; all three arms are removal/narrowing or wording restoration on existing text.

Orientation: `agents/skills/maintenance/decisions.md` (Blocker recovery paragraph), `agents/skills/maintenance/SKILL.md` self-heal Integration Points entry, `agents/skills/self-heal/SKILL.md` maintenance entry, lesson 374 (`docs/maintenance/development_lessons.md`, the authoring-side budgeting gap this set witnesses), and the landing commit bb9908367.

Rejected alternatives:
- Fix the set in its own dedicated landing now: rejected - the witnessed cost is zero operative misbehavior (each row's false-positive cost field records "none; informational"), so a dedicated dispatch spends a run slot on prose polish; the next-touch rider prices the same bytes at zero marginal review (the three origin rows)
- Reopen the plan to re-balance Task 2's bytes post-landing: rejected - the plan is archived with its disposition folded; reopening archived bytes to chase a disclosed debt contradicts the review-time-pricing posture the anti-growth rules record pending the byte-budget gate (docs/history/backlog/2026-11-02-stale-baseline-arm-byte-debt.md; the repository guidelines' anti-growth rules section prices growth at review time pending the byte-budget gate)
- Widen the pins suite to enforce per-file operative-byte deltas: rejected - no witnessed incident of an UNdisclosed balance breach (machinery admission protocol, repository guidelines; the missing-incident absence is the evidence basis), and lesson 374's authoring-side budgeting remedy addresses the cause without a new gate

## merge-lock-acquire-exports-capture-discipline

Added: 2026-11-04, investigate over the 2026-11-03 23:14 auth carrier session (witness: its authoring self-landing's release refusal and orphaned reclaim)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): a body-named single-surface fix (one capture-discipline sentence beside the existing done-lock witness prescription in the maintenance overlay's Merge landing lock bullet), no open design choice, tracked skill surface outside the arm's mechanical denylist.

Origins:
- docs/history/backlog/2026-11-04-merge-lock-acquire-exports-lost-across-tool-call-shells.md

Cluster: docs/history/backlog/2026-10-30-done-lock-hold-overbroad-commit-stop.md (same done-lock script surface; different defect: that row's commit-stop scope, not the merge acquire's export capture)

Urgency: low - one witnessed instance, self-recovered in the same turn through the sanctioned orphaned arm (recorded holder verified dead at age 85s); no lane blocked, and the recovery path of record already works.

Scope arms: (1) one sentence in the maintenance overlay's Merge landing lock bullet (`agents/skills/maintenance/zcode.md`, mirrored runtime copy) directing the merge-acquire caller to retain the lock directory and a fingerprint of the token in session context at acquire time, beside the done-lock Step 0 witness prescription, and to name in the report which release leg ran (re-export or verified-dead orphaned) when a later shell releases; (2) no lock-semantics change: `merge-release-repo` stays token-fenced from the environment and the orphaned arm stays the verified-dead-gated recovery of record.

Orientation: `agents/skills/maintenance/zcode.md` Merge landing lock bullet; `agents/skills/done/SKILL.md` Step 0 (the retain-the-witness prescription this arm mirrors for the merge lock); development_lessons.md #261 and #389 (the orphaned-arm and once-per-generation recovery family the discipline complements).

Rejected alternatives:
- Relax `merge-release-repo` to session-load the token from the lock directory: rejected - the env fencing is deliberate; a session-loaded token would mask lost-generation boundaries the token fence exists to expose, and re-running the acquire verb in a later shell is already the witnessed mint-a-new-generation trap (agents/skills/maintenance/zcode.md Merge landing lock bullet; development_lessons.md #389)
- Teach `release-repo` to accept a lock-dir operand without a token: rejected - that duplicates the orphaned arm's verified-dead authority on the live path and erodes the live-generation guard without a witnessed incident needing it (scripts/done-lock.sh release-repo gate: parse)
- Add a validator or gate enforcing the capture: rejected under the machinery admission protocol - one self-recovered instance, no lane blocked, no witnessed incident a gate would prevent ("no witnessed incident" of an unrecoverable release; the orphaned arm is the recovery of record)

Machinery admission: no gate, validator, lock, ledger, or ceremony is added; the arm is one prose sentence; the gate and operand alternatives are rejected above with the missing-incident absence named.

## exec-landing-certified-record-status-unbound

Added: 2026-11-04, investigate over the automation-18a7c17d exec takeover session (landing 7d4d3f7a2; witness: the landed plan's authoritative review record left STAGED through a fully green landing)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): one decision plus at most one status-transition duty in the existing landing tail, no open design surface beyond the pinned either/or the origin row states, no new gate necessarily (the decision may be documentation-only), no schema change.

Origins:
- docs/history/backlog/2026-11-04-exec-landing-certified-record-status-unbound.md

Cluster: docs/history/backlog/2026-11-03-review-plan-cap-closure-seal-anchor-composition.md (review-record lifecycle versus landing verification; complementary spans)

Urgency: medium - every execution landing of a plan whose final review round ended staged lands the same unbound state silently; the count grows with each exec landing and the done finalize's record scans do not currently flag it.

Scope arms: (1) decide the sanctioned terminal state for execution-lane certified-final plan-review records and pin it: either a landing-tail status transition through the record-selection helper's vocabulary or an explicit STAGED-is-terminal decision recorded where the done finalize's scans read; (2) update the done finalize's record scans to enforce the pinned state; (3) no gate/validator addition without a witnessed catch per the Machinery admission protocol - a warning-only first landing is the default shape.

Orientation: scripts/land_squash.sh (the landing tail), scripts/review_record_selection.py (the status vocabulary), scripts/done_run.sh finalize (the record scans), the origin row (the witnessed landing).

Rejected alternatives:
- Require a posted/consumed status as a hard landing gate: rejected for now - no incident shows a landed run harmed by the staged-final state (the witnessed landing passed every gate and the content was certified), so a blocking gate fails the admission protocol's no-incident rule; revisit only after a true catch, per the origin row's scope arms
- Retroactively mark the witnessed landing's r22 record consumed: rejected - record bytes are immutable once staged (the supersession/mark rules own transitions), and the witnessed landing's record is not the repair surface; the row owns the forward duty

Machinery admission: the recommendation lands warning-only or decision-only by default; any promotion to a blocking check needs a true catch and a pre-registered removal row.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): decide and pin the terminal state per the origin row's What-is-owed, editing only the landing-tail and finalize-scan surfaces the scope arms name; honor the admission rule (warning-only default, no blocker without a witnessed catch).

## lock-acquire-export-capture-census

Added: 2026-11-04, investigate over the 24h session-pattern harvest (window 2026-11-03 07:13 to 2026-11-04 07:13)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the no-open-design-choice clause admits it, because the surface inventory is enumerated in the origin row and each surface classifies to an existing arm (pinning when already compliant, the cluster sibling's retain-and-fingerprint sentence when not) with the probe method fixed by corpus lesson 391; no guard-bearing path, no new dependency, no state-schema change.

Origins:
- docs/history/backlog/2026-11-04-lock-acquire-export-capture-census.md

Cluster: docs/history/backlog/2026-11-04-merge-lock-acquire-exports-lost-across-tool-call-shells.md (same mechanism, the acquire-time export-capture discipline; that row owns the merge-landing lock arm, this entry owns the family-wide census)

Urgency: medium - the family re-arms one surface at a time (three field failures in four days, each found at field-failure time), while every failure has a working recovery arm and no lane is blocked.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): run the origin row's census pass over scripts/done-lock.sh, scripts/done_run.sh, scripts/land_squash.sh, scripts/release-authoring.sh, scripts/release-rewrite.sh, and scripts/execution_claim.sh lock and export surfaces plus the prescribing paragraphs (agents/skills/done/SKILL.md Step 0 and the maintenance overlay's Merge landing lock bullet), run the lesson-391 measured probe against every named surface, and convert each surface to a pinning (characterization) arm when already compliant or the cluster sibling's retain-and-fingerprint sentence shape when not, folding the sibling's merge-lock arm into the same pass; no lock semantics change (token fencing and the verified-dead recovery arms stay as landed).

Rejected alternatives:
- Extend the one-sentence capture fix per surface as each fails: rejected, the witnessed cost is exactly this per-surface reaction loop, three field failures in four days (docs/history/backlog/2026-11-04-merge-lock-acquire-exports-lost-across-tool-call-shells.md)
- Add a landing validator that fails a landing when an acquire's exports lack a session capture: rejected machinery arm with the missing-incident absence named, no witnessed incident shows a landing a capture-checking gate would have caught (scripts/done-lock.sh)
- Move the capture into the lock scripts as auto-written state: rejected, session-scoped capture belongs to the session record and the scratch-capture shape already works when applied (docs/maintenance/development_lessons.md)

Machinery admission: the census pass is read-only probing plus text and pinning arms; the gate arm is rejected above with the missing-incident absence named.


## execute-plan-follow-up-capture-hygiene-parity

Added: 2026-11-20, investigate over the private-owning capture-scan mismatch and its Phase 4 certification-residual sibling.

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the new origin is a body-named one-sentence fix with no open design choice; the sibling is plan-uncovered formal-class work with a finite, body-prescribed correction list, confined to tracked skill and plan documentation, with no guard, schema, dependency, or machinery change.

Origins:
- docs/history/backlog/2026-11-20-execute-plan-follow-up-capture-hygiene-parity.md
- docs/history/backlog/2026-11-08-plan-execution-no-candidate-follow-up-disposition-certification-residuals.md

Stage 1 roster: docs/history/backlog/2026-11-20-execute-plan-follow-up-capture-hygiene-parity.md; docs/history/backlog/2026-11-08-plan-execution-no-candidate-follow-up-disposition-certification-residuals.md (same Phase 4 follow-up-conversion capture procedure; one origin owns destination-based scan scope and the other owns field-remap and disposition-record residuals).

Stage 2 archaeology: `9f0cfc38c` introduced the closure-time conversion duty; the completed plan `docs/history/plans/completed/2026-11-08-plan-execution-no-candidate-follow-up-disposition.md` records its purpose and the current consumer contract is in `agents/skills/receiving-review/SKILL.md`. The residual sibling's first finding also names the missing capture-hygiene verdict home, while this origin identifies the separate unconditional-scan mismatch.

Urgency: medium - each future follow-up conversion currently gets a stricter private-owning scan instruction than receiving-review, while the sibling's ten certification residuals remain unresolved; neither witness reports lost data or a blocked run.

Scope arms: (1) align the Phase 4 scan instruction with the destination-visibility rule: preserve scan-and-scrub for shared or public destinations and the private-owning exception; (2) resolve the sibling origin's ten finite field-remap, naming, example, wording, and durability residuals as specified in its Correction section; (3) preserve the capture conversion and rejected-disposition duties and add no machinery.

Orientation: `agents/skills/execute-plan/archive-and-cleanup.md` Phase 4; `agents/skills/receiving-review/SKILL.md`; `docs/history/backlog/2026-11-08-plan-execution-no-candidate-follow-up-disposition-certification-residuals.md`; completed introducing plan and commit `9f0cfc38c`.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): align the Phase 4 capture-hygiene scan sentence in `agents/skills/execute-plan/archive-and-cleanup.md` with `agents/skills/receiving-review/SKILL.md`, preserving shared/public scan-and-scrub and the private-owning exception. In the same bounded change, resolve all ten items in the sibling row's Correction section on their named plan and skill surfaces, preserving the stated no-machinery and anti-growth limits. Use both origin rows' acceptance criteria and remove both rows only after their scopes are closed.

Rejected alternatives:
- Keep scanning every destination unconditionally: rejected because it leaves the private-owning consumer mismatch in place; evidence basis: agents/skills/receiving-review/SKILL.md
- Remove scanning from every destination: rejected because shared or public destinations still require scanning and foreign-origin scrubbing; evidence basis: agents/skills/receiving-review/SKILL.md
- Add a destination-visibility validator or gate: rejected because these are documented contract residuals with no witnessed catch warranting a new blocker; evidence basis: AGENTS.md Machinery admission protocol
- Split the two origins into unrelated dispatches: rejected because both concern the same Phase 4 follow-up-conversion capture procedure and the sibling's first finding overlaps the hygiene-verdict remap; evidence basis: docs/history/backlog/2026-11-08-plan-execution-no-candidate-follow-up-disposition-certification-residuals.md

Machinery admission: no machinery is recommended; the validator arm is rejected above because there is no witnessed incident to justify a new blocker.


## docs-branch-intermediate-symlink-fixture

Added: 2026-11-07, learn Step 1.9 investigate over test-suite runtime reduction Task 1 baseline row

The baseline skipped `DocsBranchSyncTests.test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change` because its fixture tried to create `docs/escape` before creating `docs/`. The fixture's second link starts with `../../escape/../history/reviews/branch.md`, which leaves the `.ai-playbook/reviews` archive root at its first `..` step before the link could encounter an intermediate symlink. It also does not name the created `docs/escape` link. The production path check's refusal is correct for that target; the test fixture does not prove the intermediate-symlink path in its name.

Rejected alternatives:
- Delete the test or accept the skip as platform availability: rejected, because the baseline shows the local cause is a missing fixture parent and the intended containment regression remains unexercised; evidence basis: docs/history/feature-notes/2026-11-06-test-suite-runtime-reduction-baseline.md and scripts/test_docs_branch_sync.py
- Change `symlink_target_is_under`: rejected, because its current walk refuses as soon as a parent step leaves the supplied archive root; the candidate target does that before any intermediate link can be inspected, so the observed failure is in test setup, not production behavior; evidence basis: scripts/docs_branch_sync.sh
- Add a suite-wide gate against skipped tests: rejected on the machinery-admission axis; no witnessed incident shows such a gate would catch this local fixture mistake, and a blocker would charge every skip (`scripts/test_docs_branch_sync.py`; repository guidelines, Machinery admission protocol).

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the row names a body-level fix to one test file with no open design choice, dependency, guard, or state-schema change.

Origins:
- docs/history/backlog/2026-11-07-docs-branch-intermediate-symlink-fixture.md

Stage 1 roster: docs/history/backlog/2026-11-07-docs-branch-intermediate-symlink-fixture.md (single origin; the open backlog search found no other row about this fixture or test path)

Urgency: low - one baseline security-coverage test is skipped, while the focused correction is bounded to its fixture; no production failure or blocked lane was observed.

Scope arms: place the intermediate link beneath the actual allowed archive root and construct the traversal link so it encounters that link before applying a parent step; preserve the refusal, unchanged docs ref, and no-snapshot/no-prune/no-ref-update assertions; run the single focused test and confirm it no longer skips. Keep production bytes out of scope unless the corrected end-to-end fixture demonstrates a separate behavior defect.

Orientation: `scripts/test_docs_branch_sync.py`, `DocsBranchSyncTests.test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change`; `scripts/docs_branch_sync.sh`, `symlink_target_is_under` and `collect_local_files`; the baseline inventory in `docs/history/feature-notes/2026-11-06-test-suite-runtime-reduction-baseline.md`.

Prompt: in one ad-hoc run, repair only the named test fixture so a symlink inside the `.ai-playbook/reviews` allowed root is reached before parent traversal; retain the test's refusal, unchanged ref, and forbidden-trace assertions. Run `python3 -m pytest scripts/test_docs_branch_sync.py::DocsBranchSyncTests::test_intermediate_symlink_then_parent_traversal_refuses_without_ref_change -q` and establish that it executes rather than skips. Delete this entry with an `EXEC-PROMPTS-PRUNE` receipt in the same landing.

Machinery admission: no machinery is recommended; the suite-wide skip gate is rejected above because there is no witnessed incident to justify a new blocker.

Disk re-derivation at entry write: source test, production checker, baseline report, and origin row each exist in both the working tree and `HEAD`; the exact entry slug was absent from both working-tree and `HEAD` EXEC-PROMPTS searches before insertion.

## audit-home-mkdtemp-strays

Added: 2026-11-08, investigate over the operator-directed untracked-residue survey row (interactive session)

The wholesale-ignored audit home .ai-playbook/ carries eight tempfile-signature strays: seven empty mode-700 directories (tmp plus exactly 8 random characters, born 2026-11-05 15:54 through 2026-11-07 04:07) and one 76 KB regular file (born 2026-10-30 19:48). Investigation eliminated every repository-side creator: no bare mkdtemp() or mkstemp() call exists in the repository's production scripts, skill text, or the deployed runtime scripts home (all production calls carry explicit prefixes or directories; only tests create bare temp roots under explicit paths), and no script or clocked-order payload exports TMPDIR pointing at the audit home. The classified stray file is a maintenance-lane authoring-cycle gate state snapshot (JSON, content dated 2026-09-30, born 2026-10-30) written by session tooling, not a repo script; the creator lives in the runtime layer outside this repository, so the repo-side arm is the bounded sweep plus an operator-facing runtime-layer report.

Rejected alternatives:
- Fix a repository-side caller: rejected, none exists; every production tempdir call carries an explicit prefix or directory and no TMPDIR override reaches the audit home (evidence basis: docs/history/backlog/2026-11-08-audit-home-mkdtemp-strays.md Creator elimination sweep bullet)
- Leave the strays in place until the runtime-layer creator is found: rejected, the wholesale ignore makes them invisible to every baseline and survey arm, so waiting reproduces the accumulation, and the classified file is stale state while the empty dirs carry zero bytes (evidence basis: docs/history/backlog/2026-11-08-audit-home-mkdtemp-strays.md Observed versus expected section)
- Add a standing audit-home sweep arm: rejected, no gate or new standing surface without a witnessed recurrence after the sweep; the next survey re-checks the directory instead (evidence basis: docs/history/backlog/2026-11-08-audit-home-mkdtemp-strays.md Suggested correction section)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md): the remaining work is a body-named single-surface fix with no open design choice, classify-and-delete of the eight named strays with the receipt appended to the origin row; the only diff hunks are the row's own sanctioned companion paths, no tracked skill, docs, or script surface changes, no guard-bearing path, no state-schema change.

Origins:
- docs/history/backlog/2026-11-08-audit-home-mkdtemp-strays.md

Stage 1 roster: docs/history/backlog/2026-11-08-audit-home-mkdtemp-strays.md (single eligible origin; the drained row remaining-run-era-tmp-dirs-drain shared the run-era-scratch defect class, owned docs/tmp surfaces, and was deleted per the covered-row rule at its landing (prune receipt in this log)).

Urgency: low - eight inert strays, zero bytes in seven of them, no writer blocked; the cost is survey noise only.

Machinery admission: no gate, validator, lock, ledger, or required ceremony is recommended; the standing sweep-surface arm is rejected above with the missing-incident absence named (single occurrence, creator external to the repository, bounded manual sweep).

Scope arms: (1) delete the seven empty mode-700 directories and the classified stale state file, appending the census-and-classification receipt to the origin row; (2) report the runtime-layer creator suspicion (Python tempfile default naming under a TMPDIR resolving at the audit home) to the operator for a runtime-side watch; (3) no tracked-surface change and no new standing sweep surface.

Orientation: docs/history/backlog/2026-11-08-audit-home-mkdtemp-strays.md (dossier: birth times, elimination sweeps, stray-file classification); the drained docs/tmp sibling row remaining-run-era-tmp-dirs-drain (prune receipt in this log, origin row deleted at landing).

Prompt: Ad-hoc run per the Ad-hoc backlog arm (agents/skills/maintenance/decisions.md): delete the eight classified strays under the .ai-playbook/ audit home (seven empty mode-700 tmp directories, one stale authoring-cycle gate state JSON), append the census receipt to the origin row, and report the runtime-layer creator suspicion to the operator; change no tracked surface and add no standing sweep.

## 2026-11-06 exec closeout: closeout-migrate-supplemental execution landed cd385e428

Urgency: low - record entry; the work is landed and the residuals are filed.

Rejected alternatives:
- Re-open the landed execution to fold the residual rows in-landing: rejected, the residuals were filed deliberately as durable rows and the plan is archived with its execution flips and disposition fold (evidence basis: docs/history/plans/completed/2026-11-05-closeout-migrate-supplemental-inventory-and-guard-residuals.md)
- Treat the skipped done-run completion marking as work owed on this entry: rejected, the marking's refusal warnings are on record, the locks released free, and the landing evidence lives in the landing commit and the plans archive for any future re-derivation (evidence basis: cd385e428, the record entry's own residual note)

Entry: the one-shot exec carrier (automation-7da743f2, armed 2026-11-05 for 23:00 WET, fired late by the operator's restart) executed docs/history/plans/2026-11-05-closeout-migrate-supplemental-inventory-and-guard-residuals.md end to end: four TDD tasks with per-task light boundaries, anchor design review 0 blocking (3 advisory folded as guard-rails), intermediate reviews clean/backlogged-candidates, Phase 3 fresh adversarial panel (correctness + fidelity lenses) 0 blocking; squash-landed cd385e428 on main after a mid-closeout rebase over the peer's harvest landing (lessons renumbered additively 409-412 over the peer's 407-408; the renumbering is the citation-consistency witness for the corpus-append-at-tail discipline); plan archived to completed with the 8 origin rows' execution flips and disposition fold; 7 durable residual backlog rows filed 2026-11-06; migrate suite 438 passed + the peer-adjudicated baseline red; pins/hygiene exit 0; staging pairs validated (design-review canonical pair + the exec-r1 completion record backfilling the plan-egress evidence leg). Closeout residual: the done-run manifest's completion marking was skipped (finalize ran from the primary after the worktree removal had taken the owner checkout's done-session scratch; the unbound-resolution refusal warnings are on record; locks released free) - the landing evidence lives in cd385e428 and the plans archive; a future run re-derives from those, and the ordering lesson (finalize before worktree removal) is folded into lesson 405's witness family.

## 2026-11-07 exec closeout: producer-code-family-record-arm execution

Urgency: low - record entry; the work is landed and the residuals are filed.

Rejected alternatives:
- Fix the pre-existing cross-suite telemetry order-flake in this run: rejected, it reproduces at the base commit without the seam changes, so it is not plan-caused; filed as docs/history/backlog/2026-11-07-producer-telemetry-test-order-flake.md instead (evidence basis: the combined-suite failure reproduced at main@46fe276b5 during the Phase 2 probe)
- Re-certify the drifted plan bytes through a fresh plan-review round at execution start: rejected, the only delta from the r3-certified digest was the Primary-class-anchors canonical-shape fix, the readiness pre-round gate (the designed pre-step re-certification) passed green, and the drift reason is recorded in the run manifest (evidence basis: docs/history/plans/completed/2026-11-07-producer-code-family-record-arm.md Disposition)

Entry: the one-shot exec carrier (automation-74207943, armed 2026-11-06 for 03:00 WET 2026-11-07, max 1 stop after 1st) executed docs/history/plans/2026-11-07-producer-code-family-record-arm.md end to end worktree-first: Task 1 fb5e2141a (validator seam promotion + canaries + parity witness), Task 2 e99c381bc (producer rewired onto the seam, byte-identical outputs), Phase 3 full fresh-adversarial panel 0 blocking with focused fix fc8b7b291 (label-aware corpus prior paths so the seam's pre-fence arm is genuinely exercised) and one focused re-review clean; plan archived with disposition fold, Executed flip at pre-squash tip 0fa4f2cad, origin row fold-deleted; same-slug session-dir collision with the 2026-11-04 sibling handled by backup-then-mirror (lesson 417); closeout residual: an archive commit was mis-landed on main by the shell cwd reset (the primary checkout) and reverted in the same session by mixed reset before any downstream read - the second witness for lesson 43's re-enter-the-worktree discipline.

## capacity-aware-chaining-phase3-residuals

Added: 2026-11-08, user-directed investigation of the Phase 3 residual row

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the body-named single-surface fix with no open design choice clause admits it, because the only actionable change is one writer-enumeration addition in a tracked skill document. It changes neither a guard nor the state schema.

Origins:
- docs/history/backlog/2026-11-08-capacity-aware-chaining-phase3-residuals.md

Stage 1 roster: single origin; the residual row names the 5h-wall writer-enumeration omission, while the occupied-lane chaining origin is covered by its completed plan and quota-reset wake remains in its separate authoring entry.

Urgency: low - this is a documentation omission; the 5h-wall successor and park behavior are already described in the lane decision, and the residual records no runtime failure.

Recommendation: keep the existing writer inventory and add the missing 5h-wall stop-boundary writer as its complement.

Rejected alternatives:
- Remove the scheduler-turn writer inventory: rejected, the state-file scoping note treats it as the sanctioned writer contract (agents/skills/maintenance/state-file.md)
- Leave the inventory unchanged: rejected, the lane decision already routes the 5h-wall successor and reduced-toolset park through `children[]` and `pending_dispatch` (agents/skills/maintenance/decisions.md, Occupied-lane chaining)
- Widen this edit to restate the timer and full lane decision: rejected, the decision section already owns those details and only its writer membership is missing (agents/skills/maintenance/decisions.md, Occupied-lane chaining)
- Rewrite the completed plan's `pending_rearm` prose to match the landed `pending_dispatch` wording: rejected, the certified completed plan is a historical record and the residual row is its durable divergence witness (docs/history/plans/completed/2026-11-08-maintenance-capacity-aware-chaining.md)
- Add a writer-list parity validator: rejected machinery arm; no witnessed incident shows this documentation-only omission caused a runtime failure, while a blocker would charge future edits without a motivating catch (docs/history/backlog/2026-11-08-capacity-aware-chaining-phase3-residuals.md)

Machinery admission: no gate, validator, lock, ledger, or required ceremony is recommended; the parity-check machinery arm is rejected above with the missing-incident absence named.

Scope:
- In `agents/skills/maintenance/state-file.md`, add the 5h-wall arming path to the Scheduler turns write-mode enumeration: successful one-shot registration in `children[]` and the existing `pending_dispatch` park with its payload copy.
- Leave quota policy, guards, state schema, runtime behavior, and the completed plan bytes unchanged; the plan's `pending_rearm` wording remains a historical record of the certified draft.

Orientation: `agents/skills/maintenance/decisions.md` Occupied-lane chaining defines the reset-anchored successor and park route; `agents/skills/maintenance/state-file.md` owns the scheduler-turn writer list; `docs/history/plans/completed/2026-11-08-maintenance-capacity-aware-chaining.md` is the frozen plan record; the residual row is the durable home for the text divergence and omitted writer entry.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): amend only the Scheduler turns write-mode enumeration in `agents/skills/maintenance/state-file.md` to name the already-landed 5h-wall successor registration and `pending_dispatch` park; preserve the completed plan's bytes and change no runtime behavior.

## rolling-log-origin-existence-recheck
Added: 2026-11-10, investigate over the 24h session-pattern harvest row (interactive learn+investigate session)

The frozen codex-quota-reset-wake PLAN entry cites two origin paths absent from disk (the 2026-10-31 autopilot rows, both verified absent on 2026-11-10), and the ready codex-quota-wake-cross-thread-duplicate-target entry lists its single origin bullet twice. Prune and freeze receipt edits move or delete origin rows without re-verifying the citations left behind, so frozen entries lose their provenance chain and ready entries carry duplicate pointers that mislead census and archaeology reads.

Rejected alternatives:
- Leave the frozen entry as-is: rejected, a frozen entry with dangling origins misleads the next archaeology pass that reads it as its provenance record (evidence basis: docs/history/backlog/2026-11-10-rolling-log-dangling-origin-paths.md)
- Repair only the duplicate bullet and skip the Standing-rules line: rejected, the dangling-citation class recurs at every receipt edit that moves or deletes a row and the line prices one existence probe per touched entry (evidence basis: docs/history/backlog/2026-11-10-rolling-log-dangling-origin-paths.md)
- Add a validator script over both logs: rejected machinery arm, no witnessed incident shows a dangling citation caused a runtime failure and the two instances are census catches (evidence basis: docs/history/backlog/2026-11-10-rolling-log-dangling-origin-paths.md)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the body-named single-surface-fix clause admits it - bounded edits to two entries plus one Standing-rules line, no gate-bearing path, no open design choice.

Origins:
- docs/history/backlog/2026-11-10-rolling-log-dangling-origin-paths.md

Stage 1 roster: docs/history/backlog/2026-11-10-rolling-log-dangling-origin-paths.md (single eligible origin; the wrong-location-marker row owns a different defect class and the hygiene-scanner entry's deleted-row pointer carries its own sanctioned recovery recipe, neither clustered).

Urgency: low - the two instances mislead only archaeology and census reads; no dispatch behavior depends on them today.

Machinery admission: no gate, validator, lock, or ledger is recommended; the validator arm is rejected above with the missing-incident absence named; the Standing-rules line is prose, not machinery.

Scope arms: (1) re-point the frozen entry's two dangling citations at the covering plans' completed twins; (2) dedupe the duplicate origin bullet in the wake entry; (3) add the one-line origin-existence re-verification sentence to the Standing rules block.

Orientation: docs/history/backlog/2026-11-10-rolling-log-dangling-origin-paths.md (origin row); docs/history/backlog/PLAN-PROMPTS.md (the frozen entry, the wake entry, the Standing rules block); docs/history/plans/completed/ (the citation twins).

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): fix the two named citation defects in PLAN-PROMPTS.md (re-point the dangling origins to the completed twins, dedupe the wake entry's origin bullet) and add the one-line origin-existence re-verification rule to the Standing rules block; commit per the Write boundary rule.

## gate-liveness-ledger-recovered-rows-routing

Added: 2026-11-16, investigate over the interactive exec two-pick sweep's recovery leg (the deployed-home reconcile recovered two 2026-10-06 gate-liveness ledger rows verbatim into an open row instead of hand-appending them)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): one bounded change-set routed through an existing writer contract, no open design choice, no plan-scale surface; the routing work is exactly the recovery row's stated Work needed.

Origins:
- docs/history/backlog/2026-11-16-gate-liveness-ledger-home-only-rows-recovery.md

Cluster: docs/history/backlog/2026-10-29-prune-audit-same-branch-receipt-rewrite-flag.md (same session's harvest, distinct surface: that row owns the prune-audit receipt-line rewrite flag and its candidate rider excusal; this entry owns the ledger-row routing)
Cluster: docs/history/backlog/2026-10-21-sync-runtime-scripts-prefixed-manifest-lines.md (shared deployed-home maintenance surface, the reconciliation row's own cluster)

Urgency: low - the two rows' content is durably recovered in the open row's fenced record, so the cost of waiting is provenance routing only (the rows stay invisible to the live ledger's readers until routed), not data loss.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): re-derive from disk - read the two 2026-10-06 incident rows verbatim from the recovery row's fenced record, re-derive the live ledger's writer contract (`scripts/gate_liveness_ledger.py` and its save-path freshness arm; never a hand append into `scripts/gate_liveness_ledger.json`), route each row into the live ledger or its lesson-equivalent home in `docs/maintenance/development_lessons.md` through that contract, then close the recovery row covered with a receipt naming where each row landed; if the writer contract refuses a 2026-10-06 backfill date, record that refusal as the disposition and route the rows' content into the lessons corpus instead, closing the row with that receipt either way.

Rejected alternatives:
- Hand-append the two rows into scripts/gate_liveness_ledger.json at reconcile time: rejected - the ledger's save-path freshness arm owns the writer contract and a hand append is the unowned-edit class (the recovery row's own Work needed section; witness: scripts/gate_liveness_ledger.py)
- Drop the two rows as stale 2026-10-06 noise: rejected - they are incident witness rows absent from every durable surface; the row-set diff proved the repository twin lacks them (evidence basis: docs/history/backlog/2026-11-16-gate-liveness-ledger-home-only-rows-recovery.md)
- Reconcile the whole deployed home before recovering the deltas: rejected - deletion-before-recovery loses the rows irrecoverably; the recovery-before-reconcile ordering is the origin row's own disposition leg (witness: the deleted docs/history/backlog/2026-10-18-runtime-scripts-home-residue.md disposition 1, cited in the recovery row)

## digest-fresh-stale-span-mid-run-discoverability

Added: 2026-11-16, session-harvested residual (the shared-seam re-land's focused design panel deferred the moment-of-use discoverability arm as a future, separately prescribed one-clause cross-reference; the closeout folded the panel's pin-coverage mediums but left this finding with no durable owner)

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the body-named single-surface-fix clause admits it - one clause in one file (`agents/skills/execute-plan/implementation-loop.md`'s correction-routing span), a documentation pointer with no open design choice, no gate-bearing path, no machinery.

Origins:
- none (session-harvested entry with no origin row; the witness chain is this log's `EXEC-PROMPTS-PRUNE: shared-seam-fence-operative-bytes-re-land` receipt and the archived plan `docs/history/plans/completed/2026-11-02-shared-seam-prescription-fence.md`)

Stage 1 roster: single origin (session-harvested; the sibling execute-plan correction surfaces carry no open row for this shape).

Urgency: low - the trigger is rare (a sibling landing moving a quoted span mid-run while the plan digest stays certified), the Step 0.5 routing of record is in the run's context from setup, and the cost is one improvised re-derivation per occurrence (the panel's own pricing), not error.

Scope arms: (1) add one clause to `agents/skills/execute-plan/implementation-loop.md`'s correction-routing span naming the digest-fresh stale-span case (a task's quoted span missing at edit time while the plan bytes still match the certified digest) and pointing at the run-setup Step 0.5 routing (the plans skill's corrections chain plus the execution-order note filed form); (2) run the em-dash added-lines gate, the public-hygiene scan, and the skill-text byte-budget check; (3) no other surface changes; no gate, validator, or machinery (the machinery arm is rejected below).

Orientation: `agents/skills/execute-plan/run-setup.md` (Step 0.5, the routing of record); `agents/skills/execute-plan/implementation-loop.md` (the mid-task correction-routing span, the clause's home); `docs/history/plans/completed/2026-11-02-shared-seam-prescription-fence.md` (the archived prescription).

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): land the one-clause cross-reference per scope arm 1 and run the demanded gates; no origin row to close; this entry section is removed in the same change with a landing receipt.

Rejected alternatives:
- Move the routing wholesale into implementation-loop.md: rejected - Step 0.5 is the stale-routing hub other modules cite and the archived prescription anchored the span there; moving it orphans the companion pins (evidence basis: `agents/skills/execute-plan/run-setup.md` Step 0.5; the companion pins in `scripts/check_maintenance_pins.sh`)
- Add a mechanical mid-run digest/span checker refusing the stale span: rejected machinery arm - no witnessed incident beyond the 2026-10-06 correction round the advisory routing already serves, so no admission case (evidence basis: `docs/history/plans/completed/2026-11-02-shared-seam-prescription-fence.md`, Why section)
- Leave the residual owned only by the panel report: rejected - the report is a session-scoped record; without a log entry the next mid-task stale span repeats the improvised re-derivation with no owner (evidence basis: the `EXEC-PROMPTS-PRUNE: shared-seam-fence-operative-bytes-re-land` receipt in this log, landing commit 9c360ba5d)

## learn-corpus-write-time-durability-floor

Added: 2026-11-20, investigate over the 24h session-pattern harvest run (learn Step 1.8; origin row below).

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the body-named single-surface-fix clause admits it - a duty clarification folding one always-on write-time floor into Step 1.8's existing commit-rule sentences in `agents/skills/learn/step-1-extract.md`; no open design choice, no gate-bearing path, no machinery, no state schema, one tracked skill file.

Stage 1 roster: single origin; the sibling uncommitted-primary-write rows (the caps-ratchet row, the primary-tree record-files row) share the defect family but own different surfaces (caps-table regen output; untracked record files) and hold their own pending decisions, so this entry does not consolidate them.

Stage 2 archaeology: the bounded-span commit language landed 2026-11-02 (commit 6f4b53260) and the stop-path commit-or-record arm landed 2026-11-14 (commit c6c978995) after its own stranded-hunks incident; the witnessed writer of the origin row took neither arm while continuing to commit other paths, so the gap sits between write and commit leg, not at run stop.

Origins:
- docs/history/backlog/2026-11-20-learn-corpus-writes-stranded-uncommitted-primary.md

Urgency: low - the in-span commit leg lands in the ordinary case, and both witnessed strands were recovered same-day (the caps repair b7c469d30, the corpus landing 09793c48f); the cost is invisibility and recovery effort, not data loss.

Scope arms: (1) in `agents/skills/learn/step-1-extract.md` Step 1.8's commit rule, make the write-time blob record (`git hash-object -w <path>`, one whole-file blob per written path) the unconditional floor for every learn-authored project-corpus write in a shared checkout, the bounded-span commit staying the goal arm, folding the stop-path arm's existing blob-record sentence to the same vocabulary; absorb the growth into the existing sentences (the byte-budget gate covers this file); (2) run the em-dash added-lines gate, the public-hygiene scan, and the byte-budget check over the change; (3) delete the origin row per the covered-row rule and prune this entry section in the same change.

Orientation: `agents/skills/learn/step-1-extract.md` (Step 1.8 commit rule, the floor's home; Step 1.8 stop-path arm, the vocabulary source); `docs/history/backlog/2026-11-20-learn-corpus-writes-stranded-uncommitted-primary.md` (the incident and its full witness trail); `docs/history/backlog/2026-11-19-caps-ratchet-regen-uncommitted-orphan-dirt.md` (the family's first witness and the independent pending detection-arm decision).

Machinery admission: no machinery proposed; the fix is a wording-level duty floor inside an existing rule. The incident is the origin row; expected catch frequency is low (rare skipped commit legs); false-positive cost is one extra hash-object invocation per corpus write; review date 2027-02-20.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): land scope arms 1-2, then delete the origin row per the covered-row rule and prune this entry section in the same change, committing per the Write boundary rule.

Rejected alternatives:
- Record the witness only and change no text: rejected - the family holds three distinct legs in one month (the caps-table regen strand, this corpus write, the 2026-11-19 checkpoint-revert strand), each surfaced only by an operator or harvest ask, and the floor converts the next skip from invisible to attributable at one command per write (evidence basis: `docs/history/backlog/2026-11-20-learn-corpus-writes-stranded-uncommitted-primary.md`, Problem section)
- Mandate commit-or-record at every learn write boundary (widen the stop-path mandate): rejected as over-broad - the in-span commit lands in the ordinary case and remains the goal arm, so only the write-time floor needs to be unconditional (evidence basis: `agents/skills/learn/step-1-extract.md`, Step 1.8 commit rule and stop-path arm)
- Add the warning-only primary-dirt detector in this entry: rejected machinery arm - the caps-ratchet row holds that decision pending with its own admission fields and this row's witness strengthens it, but no second catch exists on the detector's own surface (evidence basis: `docs/history/backlog/2026-11-19-caps-ratchet-regen-uncommitted-orphan-dirt.md`, Detection arm paragraph)

## 2026-11-09 closeout-migrate-stale-landing-sha-comment (exec, one-shot 23:00 payload)

- Picked docs/history/plans/2026-11-07-closeout-migrate-stale-landing-sha-comment.md in urgency order (oldest covered-pending-execution row, 2026-11-01).
- Execution: citation correction commit 6c8c81cd7, archive rider 90afc592b, squash landing a9325908482a125a600b5261e4b40b788e52fc7b on main; both suites green (448 + 271 passed); repo-wide stale-sha sweep clean; exec review record 2026-11-09-plan-review-closeout-migrate-stale-landing-sha-comment-exec-r1.md carries egress digest 71f72d70c64138ef259b4babb768dc19b02a3131189a2523a3a5e05ecc14adef.
- Closeout: origin row folded+deleted in the landing; claim released (--operand-source after covered-row deletion); run worktree and branch removed.
- Learn: lesson 429 (6fe5b3654). Investigate: no dispatch; a ready ad-hoc entry remains in this log for the next capable turn (this payload's candidate scope was plans-only).

Rejected alternatives:
- Close out without a log record (the landing commits alone carry the outcomes): rejected, witnessed - the next session's survey reads this log's urgency order, and the remaining ready entry this record points at exists in no commit message (evidence basis: a9325908482a125a600b5261e4b40b788e52fc7b)

## 2026-11-13 EXEC-PROMPTS-record sweep (exec, one-shot 17:45 payload)

- Picked the log's two top ready entries in urgency order (max 2): archive-ceremony-red-recurrence-release-publish-scope-hygiene-check, then plan-readiness-fail-many-reporting.
- Pick 1: the marked-reconstruction exec-review record was already installed by peer session sess_816ff6ee (05:46); this run verified the landing sweep green (done_sweep_gates landing OUTCOME: pass, filename-series route verified), then pruned the entry with the repair receipt (stating the record's deviation from the demanded producer-minted verdict-no pair per the r1 panel), deleted the origin row, and tidied two sibling Cluster pointers plus the setaside-recipe witness citation; focused 3-worker r1 panel 5 blocking folded in-change, r2 confirm 0 blocking; landing b9ddfd79c.
- Pick 2: scripts/plan_readiness.py evaluate_readiness now seeds its accumulated problem list with the shared sidecar-gate findings (one nonzero run reports every independently evaluable violation; exit contract and finding messages byte-stable; prerequisite dependency stops keep their early returns), and the step-9 undecodable-plan pass arm gained the fail-many guard over accumulated problems (r1 blocking High fold) with its date-exempt regression cell; new pin cell ReadinessSidecarPlusProbesAggregationTest; readiness suite 205 passed + 58 subtests; em-dash/hygiene/budget exit 0; focused 3-worker r1 panel one blocking folded, focused r2 0 blocking, final confirm two blocking folded (missing Ad-hoc-panel-pass record installed at .ai-playbook/reviews/2026-11-13-plan-readiness-fail-many-reporting-adhoc-r1.md; em-dash token removed); origin row deleted, sibling Cluster pointer tidied, entry section pruned with the receipt; squash landing 0376b81355fe2975dee49cb409b3d55307a97159 after one bounded rebase (base churn to a8742e9ecc, branch digest unchanged ed4d3b5d5a378e8ba49b8d1add2903f07acf641b3d5b47c57443f72fa4db873a) and one lesson-234 squash (the prune-audit attributes the receipt-line removal to the last log-touching commit, so the removal and its receipt share one landing commit); worktree and branch removed, review record transferred to the primary reviews home.
- Deviations noted: the ad-hoc worktree was created with plain git worktree add instead of the take invocation (the gateway's plan operand is plan-mandatory and this lane is planless; the adhoc-planless-worktree-closeout-arm entry owns the class); the pick-1 repair had no commit of its own (untracked reviews home) so its landing is the log-prune commit.
- Learn: no new development_lessons entry (the lesson-234 prune-audit attribution is a re-witness of the pinned shape; the undecodable-arm fail-open window is recorded in the landing receipt and the panel record). Investigate: this entry; no new ad-hoc candidate filed (the log's remaining entries stay in urgency order for the next turn).

Rejected alternatives:
- Record the two-pick sweep only in the landing receipts: rejected, witnessed - the prune-audit attributes a receipt-line removal to the last log-touching commit only when the record entry and the landing share one log write (evidence basis: 0376b81355fe2975dee49cb409b3d55307a97159)

## 2026-11-14 EXEC-PROMPTS-record sweep (exec, one-shot 17:19 payload)

Two picks completed under the twin race: the session's twin one-shot landed the top two entries first (mint-before-launch 01c22696e, learn stop-path arm c6c978995); this session skipped the frozen entry as peer-claimed (skip-and-continue doctrine) and completed staging-validator-cwd-coverage-link-resolution (c492f40fc) and corrections-evidence-commit-mint-guidance (post-rebase landing). Tail: teardown clean, no new lessons.

Rejected alternatives:
- Skip the sweep record because the twin lane landed its own picks: rejected, witnessed - this lane's skip-and-continue dispositions and the post-rebase landing cite no other durable record (evidence basis: docs/history/backlog/2026-11-13-twin-slot-carrier-fixed-overhead-waste.md)

## 2026-11-14 EXEC-PROMPTS-record sweep (exec, one-shot 22:20 payload)

- Picked the log's top two ready entries in urgency order (max 2, nonstop): learn-commit-pathspec-on-commit, then migrate-skeleton-test-stderr-assertion.
- Pick 1: learn Step 1.8's commit rule now pins the pathspec-on-commit form (`git commit -- <owned paths>`, never a bare index commit) and makes an errored own-edit pre-check a stop-and-report halting staging until the check runs clean; focused 3-lens r1 panel ready=yes 0 blocking with one Medium folded in-change (halting wording, fold f16dd4107) and two Lows on the record watchlist (stop-path arm enumeration; placement-lane commit-form silence), r2 clean over the fold delta; one bounded rebase onto a moved base (probe stale-base refusal; lesson 457 filed for the pre-rebase receipt citation it surfaced); landing 98ea508ea with origin row deleted and the two sibling Cluster pointers retargeted; worktree and branch removed.
- Pick 2: covered-entry removal, no ad-hoc bytes - the covering landing d0ff57b11 (2026-11-06) already moved the skeleton assertion to stderr and the pre-existing b5c3ad6ca negative stdout pin stands, both scope arms satisfied, verified green at HEAD (single test plus the file suite 448 passed); the focused receipt-accuracy r1 panel returned one blocking (the receipt's initial draft misattributed the negative stdout pin to d0ff57b11) folded in-change; removal landed 708e7ca1e with the origin row deleted; worktree and branch removed.
- Learn: development_lessons.md #457 (rebase invalidates pre-composed receipt commit-id citations). Investigate: this entry; the log's remaining entries stay in urgency order for the next turn; no new ad-hoc candidate filed.
- Digest repair rider (same session, pre-teardown): the pick-1 r1 panel record was lost with its ad-hoc worktree (untracked reviews home) and was re-minted from the same producer inputs into the primary reviews home; the receipt's Ad-hoc-panel-pass digest now cites the re-minted record's actual bytes (f8f9c0537...). The r2 clean-round record of the same panel is unrecoverable (its mint id was not captured) and is uncited by any receipt.

Rejected alternatives:
- Rely on the two landing commits as the sole record: rejected, witnessed - the digest-repair rider (the re-minted r1 record and the unrecoverable r2 mint id) is recorded nowhere else (evidence basis: 93556f3ef)

## 2026-11-14 EXEC-PROMPTS-record sweep (exec, one-shot 22:20 payload)

Two picks completed in urgency order with focused 3-worker panels: pick 1 plan-validation-command-interpreter-mismatch (rule 46 interpreter-per-extension + consistency lens item 4; landing 6f617852b; r1 3 Lows + r2 3 locator Lows folded in-change; twin race absorbed via two bounded rebases) and pick 2 recurrence-arm-compression-wording-residuals (two pointer alignments in decisions.md; landing 12a26f2d5; the entry's stale byte premise surfaced as the r1 blocking High - 16 bytes of headroom, not 277 - folded with same-span decorative trims, file 99996 under the single-read ceiling; r2 confirm 0 blocking). Teardown clean; review records transferred to the primary reviews home; no new lessons or entries filed.

Rejected alternatives:
- Fold the sweep's outcomes into the landed entries' prune receipts alone: rejected, witnessed - the twin race's two bounded rebases and the stale-byte-premise blocking fold are dispositions no receipt carries (evidence basis: 12a26f2d5)

## 2026-11-15 EXEC-PROMPTS-record sweep (exec, one-shot 19:00 payload)

Two picks completed in urgency order with focused 3-worker panels (r1 + verification-only r2 each):

- Pick 1: review-plan-seal-duty-hex40-shape-clause (medium-high) - agents/skills/review-plan/SKILL.md's Round-close seal paragraph gained the HEX40 full-40-hex id shape clause with the development_lessons.md #32 witness; landing 7b84c1449; r1 zero blocking on the clause with the disposition fold (origin row deleted covered, entry pruned with receipt, lesson #32 pointer and two sibling Cluster pointers retargeted), r2 clean; record pair minted+validated (2026-11-15-review-plan-seal-duty-hex40-shape-clause-code-review-r1.md, digest 77ddd8c9cfadde1f).
- Pick 2: merge-lock-held-after-wait-age-guidance (medium) - scripts/land_squash.sh's rc-1 held-after-wait refusal gained the age parse and long-span-hold deferral branch with both prose branches pinned (suite 69 passed); landing 575919f5d; r1 zero blocking with the comment-misquote Low folded in-change, r2 one blocking (three dangling sibling citations) repaired in the same landing; record pair minted+validated (2026-11-15-merge-lock-held-after-wait-age-guidance-code-review-r1.md).
- Deviations noted: the caller-held merge lock hung the first land-worktree attempt (the mode acquires its own swap lock; caller lock released from re-derived meta.env token, no residue); one landing refusal over own unstaged working-tree dirt restored before retry.
- Teardown clean; both worktrees and branches removed; no new lessons filed.

Rejected alternatives:
- Rely on the two landing receipts as the sole record: rejected, witnessed - the caller-lock hang mechanics and the r2 dangling-citation catch are dispositions no receipt carries (evidence basis: 575919f5d)

## 2026-11-15 EXEC-PROMPTS-record sweep (exec, one-shot 22:17 payload)

- Picked the log's ready entries in urgency order: slack-draft-preserve-supplied-review-link skipped as peer-claimed (a twin 22:17 session landed the destination rule d94a15cf0 at 22:18 in the primary checkout; its entry prune belongs to that peer's teardown), then missing-review-record-reconstruction-duties completed as the session's pick.
- Pick: one sweep pass over the done finalize's missing-review-record scan (22 rows): every record reference verified absent from every checkout, worktree, and reachable history; 24 dated disposition notes appended beside citing lines across 18 completed plans (13 lost-class witness dispositions; 11 fixture/example-class scan-disposition notes for the report-only scan's false-positive matches); arm 2 zero instances (nothing present anywhere to mirror out); no records fabricated; scan output byte-unchanged (no note-awareness by design).
- Focused 3-worker r1 panel (correctness/consistency/design): 2 blocking (note inside a bash code fence; witnessed-loss wording on a never-existing worked-example record name) plus actionable Lows, all folded in-change; verification-only r2 confirm 0 blocking; record pair minted+validated (2026-11-15-missing-review-record-reconstruction-sweep-code-review-r1.md, digest dcfa43a4a5f538cf2e29d218f7a72dbc8222b38fdd54b532343cf58ee3af4798).
- Teardown: origin row 2026-10-28-missing-plan-review-series-pd5c64f3c-witness.md deleted with the two sibling Cluster pointers tidied; entry section pruned with receipt in the same change; worktree and branch removed post-landing. The session's own spawner record (automation-3c76ada9) lingered completed with no delete primitive exposed in this runtime (proven-absent, recorded here).
- Learn: no new development_lessons entry. Investigate: this entry; the log's remaining entries stay in urgency order for the next turn.

Rejected alternatives:
- Rely on the dispositions' landing commit alone as the record: rejected, witnessed - the twin-race skip, the proven-absent spawner delete, and the second disposition shape (fixture/example false positives) are dispositions no receipt carries (evidence basis: the prune receipt in this change)

## 2026-11-15 EXEC-PROMPTS-record sweep (exec, one-shot 22:17 payload, pick 2)

- Pick 2 completed in urgency order: plan-stack-companion-repo-trigger (the log's next ready entry after the pick-1 sweep and the peer-consumed slack-draft, cap-closure, standing-ask, and lead-clause entries) - one cross-repository carry-through sentence landed into agents/skills/plans/SKILL.md's Writing stack-selection span; r1 panel 0 blocking with three informational Lows dispositioned, r2 verification 0 blocking; landing carries the entry prune receipt, the covered origin row deletion, and this record.
- No new lessons; teardown clean.

Rejected alternatives:
- Fold pick 2 into the pick-1 sweep record: rejected, witnessed - the pick-1 record landed mid-mandate (0ac5ef6d6) before pick 2 existed as a disposition, and the entry prune receipt's landing must carry its own record (evidence basis: this change's landing commit)


## 2026-11-15 EXEC-PROMPTS-record sweep (exec, one-shot 22:17 payload, high-urgency pair)

Two picks completed in urgency order with focused panels (a twin 22:17 session concurrently completed four medium entries - slack-draft, missing-review-record reconstruction sweep, cap-closure-family, plan-stack companion - target-disjoint throughout; both sides rebased twice over each other's landings):

- Pick 1: landing-reconcile-phantom-recurrence (high) - scripts/land_squash.sh land mode gained the phantom-prevention tail after the landing-tail reconcile (exact-reverse staged diff on a landing-touched path restored from HEAD, split shapes staged-half-only, non-matching report-only with a summary line, :(literal) pathspecs); deletion-shape pin; phantom-stager seam with two shape variants; suite 73 passed; r1 two Mediums + six Lows folded in-change, two Lows dropped with pricing, r2 targeted verification ready=yes zero blocking; origin row deleted covered, entry pruned with receipt, this record in the same landing.
- Pick 2: lead-clause-surface-unlanded-group (high) - landed c46d1355111a11a250fd1c55a4a10c9da8ffb61c (the covering plan's certified lead-clause amendment into the Wrong Location lead Solution line; arm 2's r3-overflow residuals discharged by the origin row's own Resolution note; focused 3-lens r1 zero blocking, three Lows triaged done/done/dropped).
- Deviations noted: the twin race surfaced as two stale-base probe refusals absorbed by bounded rebases on both sides; the pick-1 em-dash gate tripped once on a peer-deleted file reappearing as added-lines against the moved base, cleared by the rebase (no content change).
- Learn: no new development_lessons entry. Investigate: this entry; the log's remaining entries stay in urgency order for the next turn.

Rejected alternatives:
- Rely on the two landing receipts as the sole record: rejected, witnessed - the twin-race double rebase, the added-lines-vs-moved-base gate trip, and the two dropped-with-pricing Lows are dispositions no receipt carries (evidence basis: this change's landing commit)


## 2026-11-16 EXEC-PROMPTS-record sweep (exec, one-shot 01:00 payload, paused-then-resumed)

Two picks completed in urgency order with focused panels; the run paused mid-mandate on a wedged host shell (echo hung past 40 minutes while the parallel midnight carriers ran) and resumed after recovery:

- Pick 1: learn-multi-witness-triage-route - the learn Step 1 recurrence route landed into agents/skills/learn/step-1-extract.md (Generalization item 3 trigger pointer plus the Step 1.8 Dedupe-before-create route sentence; Step 1.9 inherits through its dedupe-discipline reference); r1 one blocking High (duty anchored at the wrong append site) folded in-change with the item-3 pointer, r2 targeted verification ready 0 blocking; surface commit ac3b62c34, log rider a3f354ced, origin row deleted covered, entry pruned with receipt.
- Pick 2: plan-prompts-wrong-location-disposition-marker - the wrong-location disposition now closes on the c46d13551 landing digest marker; stated deviation folded from the row's example (trailing period defeats the checker's marker grammar; the named sibling path was deleted covered by c46d13551), checker re-run clean at 0 violations; surface commit 62c38aec5, log rider 5e25fb991, origin row deleted covered, entry pruned with receipt.
- Deviations noted: the wedged-shell pause authored both payload edits via file tools ungated and uncommitted, recorded the residue in durable memory, and the resumed turn finished gates, panels, and landings without redoing the edits; the rolling-log runner's pre-staged-log-delta refusal was hit once on the first prune attempt (unstaged working-tree delta is the input shape).
- Learn: lessons 464 (verify a demanded artifact form against its enforcing tool, not the row's example) and 465 (a wedged host shell leaves file tools: author, record, resume) landed 726d2df1a. Investigate: this entry.

Rejected alternatives:
- Rely on the two landing receipts as the sole record: rejected, witnessed - the wedged-shell pause, the file-tool authoring channel, the residue record, and the pre-stage refusal shape are dispositions no receipt carries (evidence basis: this change's landing commit)

## 2026-11-16 EXEC-PROMPTS-record sweep (exec, interactive payload, two picks)

Two picks completed in urgency order (both remaining medium entries at sweep start) with focused 3-worker panels; the mandate's two-pick cap is reached and the log's remaining entries stay in urgency order for the next turn:

- Pick 1: exec-review-producer-egress-digest-mint-gap - scripts/produce_exec_review_record.py gained the mint-time archive-egress digest arms (--egress-digest/--egress-path, mutually exclusive, restricted to --kind exec-completion after the r1 panel's converged Low fold) placing the archived bytes' sha256 into the minted completion receipt on both surfaces (Metadata line + sidecar extensions.archive_egress_digest), closing the lesson-287 hand-backfill family; fixture pin proves find_evidence_record satisfaction unchanged; r1 zero blocking with four Lows dispositioned (two folded in-change), verification-only r2 ready=yes 0 blocking; suites 215 passed 38 subtests, em-dash/hygiene/budget gates clean; range-mode record 2026-11-16-producer-egress-digest-mint-gap-code-review-r1 minted (validator hard-mode pass) and transferred to the primary reviews home; landing 7fe1a6f10 after one bounded rebase (base churn to peer landings, branch digest unchanged); worktree and branch removed.
- Pick 2: runtime-scripts-home-reconcile-follow-up - the deployed home ~/.ai-playbook/scripts reconciled per the scope arms: manifest sync re-run (69 current; the 2 escalations are the prefixed land_squash manifest lines, the sibling row's surface, untouched), then 25 real files (20 dated .bak shadows, the stale-diverged caps.json and gate_liveness_ledger.json shadows, the no-twin sync-mcp-credentials.sh helper vendored as a repository twin and relinked), all 60 dangling symlinks, and the .stale-backup-2026-08-16 and __pycache__ directories removed; re-derived state: 0 real files beside the symlinked majority, 0 dangling links, 81 live symlinks; recovery-before-reconcile adjudicated (two 2026-10-06 home-only ledger rows recovered verbatim into the new docs/history/backlog/2026-11-16-gate-liveness-ledger-home-only-rows-recovery.md; caps.json delta adjudicated stale; the four 2026-10-18 divergences verified healed byte-identical); origin row deleted covered, entry pruned with receipt; the closure landing 405dcabe6 was completed by the racing peer session (their remainder fold rode the same commit), and this session's focused r1 panel caught the recovery row unlanded in it - the remainder landed 1803fb087 (row committed with Cluster field, jsonl fence label, cluster pointer retarget, skill-review-log resolution) and the receipt-rider line landed 37b813284 after the r2 verification caught the amend's unstaged-append miss; r2 verification of the remainder otherwise clean, gates green; worktrees and branches removed.
- Deviations noted: the twin race on pick 2 surfaced as the peer completing the closure landing mid-panel (lesson-250 third-witness shape; this session finished only the uncovered remainder per the served-arms rule); the receipt rewrite tripped the prune-audit's same-commit rule once (rider line appended instead, byte-unchanged receipt preserved); the first rider landing missed its unstaged append (caught by r2).
- Learn: no new development_lessons entry (the raced-pick and prune-audit shapes are pinned lessons re-witnessed in the landed receipts). Investigate: this entry.

Rejected alternatives:
- Rely on the landings' commit messages as the sole record: rejected, witnessed - the twin-race remainder split, the receipt-rider landing miss, and the prune-audit same-commit trip are dispositions no single receipt carries (evidence basis: 37b813284)


## 2026-11-16 EXEC-PROMPTS-record sweep (exec, one-shot 20:29 payload, two raced skips then two picks)

Two picks completed under a heavy twin race; three earlier candidates skipped per the served-arms rules:

- Skipped: exec-pick-pre-work-gates-lack-same-target-coverage-probe (frozen under a fresh peer claim minted minutes before survey), then review-freshness-residual-6-corrections-row-completion (dependency plan Executed: no, wait recorded per its own clause).
- Pick 1 attempt raced: the corpus lesson-number repair (337->470, 461->471) was landed mid-run by peer landing 2db5fa1e3 covering every scope arm including the renumber notes; this session's duplicate change-set (which had passed its own gates and an r1 panel with one blocking fold) was discarded at teardown. The seal-ledger mask-before-append entry raced identically (peer landing 7808e906e, a superset of this session's change-set including the collateral-receipt restore this session's r1 panel had caught); discarded at teardown.
- Pick 1 completed: execute-plan-dispatch-blocked-panel-fallback-arm - the Dispatch-blocked panel fallback paragraph landed into agents/skills/execute-plan/phase-3-review.md after the dispatch_failed contract (the entry's pre-split SKILL.md citation folded to the module surface), with the launch-rules bounded-retry-exhaustion trigger, usage-wall-park vocabulary, mutation evidence scoped to guarded mechanisms the plan carries, risk-signal-floor precedence, and the Panel-completion signpost; landing 1b5ba984e; r1 three-worker zero blocking with five folds, r2 caught the first fold script dying before its write (three folds absent while the receipt claimed them), re-applied, r3 confirm zero blocking.
- Pick 2 completed: machinery-inventory-baseline-red-repair - fresh red set re-derived at 2 (from the witnessed 30): scripts/sync-mcp-credentials.sh registered as a keep row (witness re-homed to the vendoring receipt), duty:carrier-liveness-missed-fire witness re-pointed to the completed twin in executed date-plus-slug form (removals twin's dead ref consciously left to the live 2026-11-14 witness-sweep plan, split recorded), arm 3 resolved by drift, check exits 0 (161 entries, 29 removals) and real-tree suite 29 passed; landing 7185afa7a; r1 one blocking (the Cluster retarget applied to the wrong file's string, silently no-op'd, receipt claiming it) folded with the real retarget plus executed-register and witness-provenance folds, r2 one citation-form fix (living-path literal -> date-plus-slug per the sweep plan's needle), verify clean.
- Learn: no new development_lessons entry (the wrong-file silent-no-op replace class is the re-witness of the pinned write-and-verify shape; the fold-script loss was caught by the panel itself). Investigate: this entry; the log's remaining entries stay in urgency order for the next turn.
- Teardown clean on both picks (worktrees and branches removed); rearm-on-touch parent-ok at close.

Rejected alternatives:
- Fold the two raced-skip dispositions into the peer landings' receipts: rejected, witnessed - the twin-race discard of this session's own gated change-sets (two full panel passes spent) is a disposition no peer receipt carries (evidence basis: 1b5ba984e)

## 2026-11-18 EXEC-PROMPTS-record sweep (exec, interactive payload, one pick, twin race inverted)

- Pick: skill-gate-marker-key-mismatch-recipe-text (medium) - landed a229e1e2d1f9929a50112cf223f20967371ae330: README Marker WRITE RECIPE item 5 marks `--session-id "$SID"` REQUIRED on session-id runtimes (Claude, Cursor) with the SID derivation beside it and the bare-write consequence (corrected in fold to "exits 0" - the core prints nothing); execute-plan run-setup "Plan-file edits (skill-gate)" paragraph and plans Step 0.2 name the same requirement, Step 0.2 adding the worktree cwd-move before the first plan-file write with `--cwd` keying and no second primary marker; r1 focused 2-lens panel zero blocking, 4 findings folded in-change (bare-write output claim, the fixer's two out-of-scope punctuation substitutions on the dated 2026-11-09 measurement note reverted to base bytes, run-setup clause de-duplicated, adapter terminology aligned); em-dash/hygiene/budget gates clean, pins line the pre-existing recorded-red at base byte-identical; both origin rows deleted covered.
- Twin race inverted: peer session sess_b2385d80 froze an ad-hoc worktree (branch 2026-11-18-skill-gate-marker-recipe, commit 7e171bd45) carrying a functionally equivalent change-set, unlanded at this landing; per the served-arms rule this session kept its own gated, panel-passed landing and left the peer's frozen worktree and branch untouched for the peer's own resume or operator reconciliation; the peer's Frozen line is retained below.
- Deviations noted: two landing-base stale refusals absorbed by bounded rebases (peer landings a774c701a, 36ba7c5c7 mid-run); the em-dash fixer's record-section substitutions were caught by the r1 panel's scope lens, not by the gate.

Rejected alternatives:
- Fold this pick into the peer's frozen branch as the landing of record: rejected, witnessed - the frozen branch is foreign-owned and unlanded, this session's change-set passed its own gates and panel, and touching peer-session state is outside the loop's invariants (evidence basis: a229e1e2d)


Frozen: cleared 2026-11-18 - the marked twin branch was discarded at the raced-pick stand-down (entry served by a229e1e2d); row 2026-11-18-skill-gate-marker-cursor-bridge-scoping-residual.md carries the uncovered remainder


## land-worktree-lock-ownership-sentence

Added: 2026-11-20, investigate over `docs/history/backlog/2026-11-20-land-worktree-lock-ownership-undocumented.md` after a caller-held merge lock blocked the landing helper for its full bounded wait.

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the item names one skill sentence on one surface with the wording fixed by an existing source, with no open design choice, guard-bearing path, state-schema change, or new dependency.

Origins:
- docs/history/backlog/2026-11-20-land-worktree-lock-ownership-undocumented.md

Urgency: low - one 5 minute wait witnessed, no data at risk; the helper's own usage text already carries the rule (`scripts/land_squash.sh`, land-worktree paragraph), so the cost is a reader who follows the skill step only.

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): in `agents/skills/execute-plan/worktree-first.md` step 4 ("Land under the lock"), add one sentence stating that the worktree landing helper acquires and releases the merge lock itself for its swap span and the caller never holds a merge lock around the invocation (the contention is the bounded wait's holder report), mirroring the helper's usage paragraph without restating its other duties. Run `python3 scripts/skill_text_budget.py --check` and keep zero ceiling breaches; if the sentence breaches the module ceiling, delete an equal-size redundant clause in the same step instead of raising the ceiling.

Rejected alternatives:
- Make the helper refuse fast when the invoking session already holds the merge lock: rejected as new refusal machinery with no witnessed incident beyond this one 5 minute wait and no recorded catch frequency, while the helper already reports the holder (`scripts/land_squash.sh`, bounded-wait fail text)
- Repeat the rule in the helper usage text: rejected because the gap is only on the skill side: the usage paragraph already says do not hold a merge lock around the invocation (`scripts/land_squash.sh`)
- Also edit `agents/skills/plans/handoff-and-done.md`: rejected because its landing handoff paragraph delegates the landing procedure to the execute-plan standard and restating the rule there would duplicate the single home (`agents/skills/execute-plan/worktree-first.md`)


## required-suite-wrapper-setup-cost-residual
Added: 2026-11-21, operator-directed investigation of the covered-backlogs retention question over the required-test-suite residual feature notes ("create backlogs and investigate").

Work-type verdict: ad-hoc-able under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the item carries a body-named single-surface fix with no open design choice - two named helpers in one test source swap their full-runner setup subprocess for the shared seed boundary, the same proven shape the covering plan's Task 3 landed elsewhere in the same file.

Origins:
- docs/history/backlog/2026-11-21-required-suite-wrapper-setup-cost-residual.md

Group roster: docs/history/backlog/2026-11-21-required-suite-wrapper-setup-cost-residual.md (single origin; the covered origin residual docs/history/backlog/2026-11-09-required-test-suite-five-minute-residual.md is context, not an open sibling).

Urgency: low - the residual saving is about 1.3 seconds across three tests, the suite's runtime thresholds are retired, and the helper locations are pinned (`scripts/test_done_run_wrapper.py`, lines 7272 and 7327).

Prompt: Ad-hoc run per the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`): in `scripts/test_done_run_wrapper.py`, swap `binding_mutation_fixture` and `authorized_blob_fixture` from their full-runner setup subprocess to the shared seed boundary with every test body byte-identical; state the discriminating check under a body range terminating at any method-level `def` so the between-methods helper lines stay outside it; verify `DoneRunDirtCorrectionSetTest`'s pass counts unchanged and the wrapper ID-set preservation pin (150 IDs) still green; change no other file, no gate, no invariant text.

Rejected alternatives:
- Leave the swaps unreduced permanently: rejected because the Task 3 disposition itself names the landing shape and the only bar was the archived task's body-range rule, which has no live home to protect (`docs/history/feature-notes/2026-11-14-wrapper-setup-cost-reduction.md`)
- Amend the archived plan's task text instead: rejected because archived plan bodies are immutable except the sanctioned disposition sections, and the check belongs to the run that lands the swaps (`agents/skills/plans/plan-lifecycle.md`)
- Redefine the body-range rule as operative plans-skill text: rejected because the rule was a task-level discriminating check, not a skill contract, and standing prose growth for a one-time check fails the skill-text economy bar (`agents/skills/plans/plan-lifecycle.md`)
- Reduce the two helpers by parallelizing or sharding the tests: rejected because the proven reduction is the seed-boundary swap and every test identity and side effect must stay intact (`docs/history/feature-notes/2026-11-14-wrapper-setup-cost-reduction.md`)

Machinery admission: no machinery proposed. The discriminating check is a run-time diff inspection stated in the prompt and performed by the run, not a landed gate; a new gate, validator, or ledger for a 1.3-second residual has no witnessed incident and is rejected (`docs/history/backlog/2026-11-21-required-suite-wrapper-setup-cost-residual.md`).
