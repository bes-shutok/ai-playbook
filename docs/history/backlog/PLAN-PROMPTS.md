Tracked rolling log of ready-to-dispatch plan-creation prompts, most urgent first.

The Standing rules block below is the shared prompt-log write, freeze, prune, and recovery contract's canonical home, outside every entry range; no entry-range prune can remove it.
Standing rules:

- Order: entries sit most-urgent-first; a new entry inserts at the urgency position it merits, judged when it is written.
- Prune rule: an entry is removed when its plan file exists in the plans root. Every prune first reads the target entry through its actual next heading (never assumed adjacency) and inventories every receipt line in that range before any deletion; every pre-existing receipt line stays byte-for-byte and in its original order regardless of slug; and removal is evaluated per origin under the `Coverage and removal rule` below, so a landing or monitor prune removes only covered origin bullets and their explicitly paired scope arms. A landing prunes only its own dispatch entry (the entry whose prompt authored the plan that landing lands), and every removal carries its plan-file witness (the plans-root file or its `completed/` twin), printed as one `PLAN-PROMPTS-PRUNE: codex-app-server-terminal-status-semantics -> docs/history/plans/2026-11-20-codex-app-server-terminal-status-semantics.md (own frozen entry pruned at the authoring landing; origin row covered-pending-execution by the covering plan)
- Coverage and removal rule: removal is evaluated per origin, and one operation removes every independently eligible origin bullet together with its explicitly paired scope arms. Coverage per origin: an own entry is covered by its unique binding, exactly one heading whose `Frozen:` witness names the plan's authoring claim, whose `Origins:` includes the plan's source backlog origin, and whose slug equals the canonical feature slug (the plan filename minus its leading date prefix); a collateral entry is covered only where the closeout's read-only origin discovery reports an origin removed inside the landing range; an ordinary monitor origin is covered only when a plan in the plans root or its `completed/` twin carries a `Backlog origin:` line exactly equal to that origin path, entry-slug discovery covering only the origin that plan itself names and never any other `Origins:` bullet; an ad-hoc origin (either log) is covered only when its entry was frozen before its recorded ad-hoc landing commit; a pre-provision source-history origin is covered only when the origin's own probe reruns green against current source, each explicit expectation the origin states matches, and a reachable implementing commit witnesses those exact expectations (the class the `Prune rule` names; ambiguous or incomplete evidence leaves the origin dispatchable and closes nothing). A partial removal (origins remain) deletes only covered origin bullets and their paired scope arms, keeps the unresolved origins dispatchable, and adds no receipt; the `Frozen:` mark stays while any retained origin has a live claim or worktree (a fresh check over the retained origins, never the landing plan's own authoring claim) and clears only after landing when that check finds none. Full removal (the heading empties) writes exactly one receipt using the last removed origin's class and witness in the original `Origins:` order: the covering landing plan for own and collateral PLAN removals, the exact-origin plan for ordinary monitor removals, the recorded landing commit for ad-hoc removals, the implementing commit for pre-provision source-history removals. Ambiguous origin-to-scope pairing or missing, duplicate, or shared binding evidence (duplicate own-entry headings included) leaves that target byte-identical with the reason reported; other independent targets stay eligible, and the log stays unchanged when no target qualifies.
- Freeze rule: when authoring for an entry has started (a live authoring claim file keyed to the entry slug or one of its origins under the tmp authoring-claims directory, live meaning its `updated:` fresher than one cadence period per the `G1a` discovery arm's bound (a stale claim taking the takeover path instead of freezing), or a live authoring worktree or branch for its plan), the entry is marked frozen before any further log processing: a `Frozen:` line naming the witness and date goes directly under the entry's heading. A frozen entry accepts no origin additions, no prompt rewrites, no repositioning, and is never a dispatch candidate; the mark is removed when the authoring aborts without a plan file in the plans root (the entry reopens), and the entry is pruned outright per the prune rule when its plan file lands; a landing that removes only some of the entry's origins keeps or clears the mark per the `Coverage and removal rule`'s freeze-retention clause. The matching ad-hoc case (added 2026-10-06, the two-mode loop policy plan): a freeze recorded for an ad-hoc run claim clears when the run's landing is stood down with a recorded reason or the run aborts without a landing commit (the entry reopens for dispatch). Frozen-line provenance (single-homed in this rule): a claim owner's self-freeze names its own session id; duty (b)'s mark arm (agents/skills/maintenance/decisions.md) stays a sanctioned writer recording the observed claim's session id, or `unowned` when the claim file stands but names no parseable session line, and when the trigger is worktree/branch-witnessed with no claim file standing the mark records `unowned` with the live worktree or branch as its witness slot; duty (b)'s mark-clears clause stays the sanctioned remover with no session-id recording duty, existing self-clear legs unchanged; the ad-hoc freeze writers (the ad-hoc arm's pre-landing freeze edits, duty (b)'s EXEC mark leg, duty (i)'s pre-landing PLAN-PROMPTS freeze) keep their existing witness shapes, this clause's session-id legs scoping to authoring-claim freezes; takeover succession (a mark naming the deposed predecessor a takeover consumed) is legitimate until the entry's prune, no succession record added, and the investigable class is a mark whose recorded session id matches neither the marked claim's own session id nor `unowned`, the test reading the live claim file only while it stands and being vacuous once the claim file's closeout deletes it; at clearance the monitor's parked-state pickup read runs per the convention home's pickup clause in the AUTHORING CLAIM paragraph (agents/skills/maintenance/template-authoring.md, by reference).
- Not a backlog item: never cite this file as a plan's Backlog origin.
- Writes are targeted section edits (an entry's own section), never a whole-file rewrite from a stale read.
- Before every write, re-read the file and compare it against the read the edit was prepared from; any difference is drift: retry once from the fresh read, then attempt a pure append of the entry at the end of the file (conflict-free under the targeted-edit rule); only when that append also fails the drift check, abort and report the full intended entry text in the turn output as the fallback record; the next write attempt re-emits from that record instead of re-running the investigation.
- Every log write is committed in the same turn that performs it.
- Write boundary rule: a log write that commits in the primary checkout (the monitor's prune, freeze, or investigate write, a Phase 0 freeze commit, a primary-placement checkpoint touching a log) acquires or reuses the primary done lock (the repository's `scripts/done-lock.sh` done lock), before any staging or index write and before the final log read, holding it through the commit and failure recovery; the caller selects the intended symbolic ref and starting OID after lock acquisition, verifies the selected pair against primary `HEAD` under the done lock before the final log read or edit, and on a mismatch recovers before changing the log; the write then passes the selected pair to the runner's ref-bound captured-tree transaction (`scripts/done_run.sh`) and never takes the repo-wide merge lock (the merge-lock acquisition refusal for primary log writes is retired 2026-10-28, plan `docs/history/plans/2026-10-25-primary-log-branch-drift-at-commit.md`). The runner refuses before staging when either rolling-log path or its sibling receipt ledger already has a staged delta (the caller-side pre-staged-owned-path refusal is retired; the runner owns the four-path check, the two rolling prompt logs and their sibling receipt ledgers), stages and commits only the declared owned paths through that transaction, and on every refusal before the captured-ref compare-and-swap succeeds the runner's cleanup unstages and verifies only this writer's declared owned delta before release (recovery that cannot be verified blocks later primary writes and reports through the existing recovery path); after the compare-and-swap succeeds, a later ledger-append or post-commit-hook error reports that the landed commit stands and never rolls it back. The writer declares each declared owned log path's expected post-edit blob id (`--log-expected`, computed over the authored bytes before the commit, never by hashing the file at commit time); a mismatch advisory names both blob ids as a divergence signal with reconciliation running from them, the carried foreign bytes' disposition staying operator-gated under this rule's foreign-bytes posture. Done-lock acquisition failure does no work. A session working from a worktree keys the primary done lock from primary-checkout context (the Phase 0 freeze included); worktree branch commits stay isolated under the existing merge-lock guard, and no new lock is added. When the runner's pre-stage guard (either the four-path staged-delta check or the staged-set enumeration) refuses the transaction naming a foreign staged path (staged in the shared primary index by a session other than this writer, whether or not the writer declared that path), the remedy is operator-gated and blob-preserving: never stage, discard, or commit that path autonomously; the remedy runs only on the operator's explicit direction for that foreign path, and without that direction the writer stands down or parks exactly as before. Under that direction: (a) record the foreign path's staged blob sha; (b) restore only that named path from the index (`git restore --staged -- <path>`, worktree bytes untouched); (c) rerun the refused transaction; (d) re-add the path; (e) verify the re-staged blob sha is byte-identical to the recorded sha. Unstaged-live-delta set-aside arm: Under done lock, snapshot declared logs before final read/edit. Automatically isolate unstaged-only declared deltas; staged bytes refused by either guard keep the operator gate. Create UUID and one zero-old-OID ref to record.json/blobs. Journal ref/start HEAD/subject; per path saved blob IDs (only recovery source), candidate/output IDs, class, before/after HEAD/index/worktree IDs+modes. CAS phases: captured, index-set-aside, candidate-installed, runner-staged, runner-resume-prepared, runner-resume-ready, committed, peer-reapplied, disposition-verified. Regular files 100644/100755 only; others park untouched; no symlink/gitlink following. Before mutation, recorded/current HEAD/index/worktree IDs+modes must match; else retain ref/park. Declared: save staged blob; set index to HEAD; merge captured worktree/HEAD/post-edit (base/ours/theirs); install candidate worktree-only. Undeclared: index=HEAD; install saved blob worktree-only; verify index before (a)-(e). Check ride-along after set-aside. Reapply worktree-only: undeclared after (e), declared after CAS; merge HEAD/base, committed writer/ours, saved worktree/theirs. Hash candidate/merge/reapply outputs separately; verify output IDs/modes, never inputs; rederive clean merge. Declared paths skip (d)/(e), never re-add staged blobs; report IDs. Early pre-stage refusal before cleanup: re-read journal/state; never retry/succeed; keep peer bytes out of index; park with ref/state. Post-stage refusal: verify candidate IDs/modes. Before restore, CAS runner-resume-prepared with candidate/HEAD index IDs+modes and worktree ID/mode; recheck ref/HEAD under lock; restore matching entries to HEAD, keep worktree. From prepared, candidate-index + candidate-worktree means repeat restore; HEAD-index + candidate-worktree means CAS `runner-resume-ready`; else park. From ready, rerun with declared `--stage` paths, recorded subject, `--expected-ref` and `--expected-oid`; do not reread/edit. Retry refusal with candidate staged returns to prepared; cleanup never resets index. Post-CAS: reapply only if landed commit is sole start-HEAD child and expected-ref target, with matching subject and declared tree IDs/modes; else retain/park. Before next primary read/edit, resume unverified refs under lock. A re-apply mismatch leaves bytes unstaged and parks for the operator with every recorded blob id. Automatic terminal: output ID/mode and unchanged index. Operator terminal: fresh current-session operation/path direction and confirmed final HEAD/index/worktree IDs+modes. Retain ref until terminal; recheck under lock and remove only it. Ride-along precondition: Under lock, compare HEAD/index/worktree IDs+modes before each mutation; mismatch preserves bytes/ref and parks. Acknowledgment arm admission text (pre-registered only; ships no code; promotes only on a second true catch; review date 2026-12-02): one witnessed incident, linked to the origin's durable home `docs/history/plans/completed/2026-11-02-rolling-log-write-foreign-staged-remedy.md` (the fold-deleted row's disposition, its three-refusal transcript, recovery witness landing 0ec10c5bd); catch frequency unknown; operator-gated false-positive cost: an acknowledgment can admit a foreign path whose worktree bytes then drift mid-window, bounded by the ride-along precondition's sha verification, which stops before any peer byte is committed.
- Entries carry repo-relative paths only and no personal or machine-specific data.
- An entry is a prompt for a later authoring turn; the write turn never executes or dispatches its payload.
- Receipt vocabulary going forward (added 2026-11-04, plan docs/history/plans/2026-11-04-execution-lane-authored-plans-misread-as-landed.md Task 5; descriptive lifecycle wording only, the receipt line formats above stay as pinned): an authoring-landed receipt states `origin row covered-pending-execution (<plan>)`; an execution-completed receipt states the execution form (`origin row covered (<plan>)` with the plan-header Executed flip, or the completion fold-and-delete).











## dead-authoring-carrier-residue-undecayed
Added: 2026-11-22, investigate pass over the 24h session-pattern harvest row (three live residues at window close; one high entry frozen since 2026-11-19 with its covering plans already executed)

Work-type verdict: plan-worthy under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the repair spans the log's Freeze rule, the authoring-claim template, and the maintenance walk text (multi-surface), and the dead-claim decay step's placement is an open design choice; no clause admits it ad hoc.

Origins:
- docs/history/backlog/2026-11-22-dead-authoring-carrier-residue-undecayed.md

Group roster: single origin. Cluster context: the completed loop-continuity plans (docs/history/plans/completed/2026-11-19-maintenance-dry-exit-conversion-fall-through.md; docs/history/plans/completed/2026-11-19-scheduler-dark-converter-prune-dependency.md) own the intake surface this residue blocks; the resume-carrier and clocked-order-launcher rows carry reciprocal cluster lines.

Urgency: high - a live stranded authoring quartet (claim, worktree, branch, frozen entry) blocks the machinery-registry dispatch, and the intake-continuity entry has been frozen and undispatchable since 2026-11-19 even though its covering plans executed; every walk pays the re-derivation.

Scope arms: (1) extend the Freeze rule's reopen condition with the stale-claim arm (claim past cadence plus no live owning session) and the landed-plan arm the prune rule already implies; (2) add the walk-time decay step (clear the mark, disposition worktree-only plan bytes per the authoring-checkpoint rules, correct the dead carrier's memory record); (3) companion arm: resume-watcher coverage for non-quota wait deaths (the clocked-order launcher fix is the substrate). No new machinery.

Rejected alternatives:
- Cron-driven automatic deletion of stale claims/worktrees: rejected; destructive automation without a witnessed need for autonomy, while the walk-time duty disposes with judgment and an audit trail (evidence basis: the origin row's Rejected alternatives section)
- Lowering the claim cadence bound alone: rejected; the three-day intake-continuity freeze shows detection without a disposition duty changes nothing (evidence basis: the origin row's Evidence section; docs/history/backlog/2026-11-22-dead-authoring-carrier-residue-undecayed.md)
- A blocking gate refusing landings while any frozen entry exceeds an age bound: rejected; the admission protocol has no harmful-decay incident, only non-decay (evidence basis: the repository guidelines' Machinery admission protocol section; docs/history/backlog/2026-11-22-dead-authoring-carrier-residue-undecayed.md)

Machinery admission: no new gate, validator, or state field; the arms reuse the existing cadence bound, parked-state vocabulary, and reopen semantics (evidence basis: the Freeze rule in `docs/history/backlog/PLAN-PROMPTS.md`; `agents/skills/maintenance/template-authoring.md`).

Orientation: the decay step's writer is the walk that discovers the residue, not a background process; the freeze rule stays the single home of the mark lifecycle; the intake-continuity entry's own disposition (prune per the prune rule now that its completed twins exist) is the landed arm's first test case, handled by the authoring turn that lands it, never by this emission.

Prompt: Author a plan for docs/history/backlog/2026-11-22-dead-authoring-carrier-residue-undecayed.md. Extend the Freeze rule's reopen condition with the stale-claim and landed-plan arms, add the walk-time decay step to the maintenance walk (claim decay, worktree-only plan-byte disposition, memory-record correction), price the resume-watcher companion arm against the clocked-order launcher row, and keep the frozen-entry skip semantics intact for entries whose claims are live. Verify the pins suite and the byte-budget gate; no new machinery.

## maintenance-continuous-through-queue-or-quota
Added: 2026-11-21, investigation of the operator's request to continue maintenance until the eligible queue is empty or the primary five-hour quota window closes

Work-type verdict: plan-worthy under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the fixes span the Step 0 maintenance router, the Codex quota-wake scheduler, and their existing scenario tests, so the one-body-named single-surface clause does not admit them.

Origins:
- docs/history/backlog/2026-11-21-maintenance-codex-step0-rearm-false-stop.md
- docs/history/backlog/2026-11-21-codex-quota-wake-after-reset-margin.md

Group roster: docs/history/backlog/2026-11-21-maintenance-codex-step0-rearm-false-stop.md; docs/history/backlog/2026-11-21-codex-quota-wake-after-reset-margin.md. Both are continuation defects in the Codex maintenance lane: one blocks before survey on an absent parent-carrier primitive, and one delays the same-thread wake after the primary reset.

Urgency: high because the operator explicitly directed maintenance to keep working while eligible tasks remain, stopping at empty queue or the primary five-hour wall, and to resume right after that reset. The Step 0 stop occurred before any lane decision, and the existing Codex wake adds a fixed ten-minute delay (`docs/history/backlog/2026-11-21-maintenance-codex-step0-rearm-false-stop.md`; `docs/history/backlog/2026-11-21-codex-quota-wake-after-reset-margin.md`).

Orientation: a completed maintenance false-stop plan already lets an in-session lane proceed without child automation primitives at D2 (`docs/history/plans/completed/2026-11-21-maintenance-codex-false-stop.md`), but it does not remove the earlier Step 0 turn-start carrier duty. Existing Codex wake logic already rechecks quota and scheduler state and replaces a wake if the provider remains paused (`agents/skills/maintenance/codex.md`; `scripts/execute_plan_resume_watcher.py`). The narrow additions are a Step 0 runtime-capability/self-heal route and zero extra reset margin for the Codex wake; preserve the existing wake checks, replacement, and all other caller margins.

Scope arms: (1) define how Step 0 proceeds when the active runtime lacks parent automation listing or mutation primitives, so a missing parent-carrier operation does not prevent the independent survey and lane decision; invoke the existing self-heal consultation for that non-user-only obstacle before any stop. (2) Change only the Codex primary quota-wake schedule margin to the first supported unique minute at or after the verified reset, including replacement wakes; preserve fresh quota/state checks, target locking, exact-token same-thread delivery, and the short retry when the provider still reports a pause. (3) Cover both behaviors in the existing maintenance continuation and Codex quota-wake test suites. (4) Add no new gate, state field, scheduler, retry machinery, or automation primitive. (5) Keep skill growth within the repository byte budget and preserve ZCode carrier re-arm duties when its primitives are present.

Prompt: Author and execute one plan for both origins. Trace the actual Step 0, Codex wake scheduler, and existing test paths. Make the smallest runtime-specific Step 0 clarification that permits independent work to reach the existing lane decision and self-heal path; set the Codex primary-reset margin to zero without changing shared defaults. Update the existing tests to pin absent-parent-primitives continuation and immediate-after-reset initial and replacement wakes while keeping provider-still-paused replacement behavior. Preserve the D-18 empty-queue and quota-wall exit duties and existing carrier evidence rules. Follow the plans and execute-plan workflows, the skill text anti-growth rule, and all applicable repository gates.

Rejected alternatives:
- Stop the full turn when parent automation listing is absent: rejected because the listing result does not establish that the independent survey/lane work is blocked; the existing D2 in-session route has no child-automation dependency (`agents/skills/maintenance/SKILL.md`, Step 0 and Step 5; completed Codex false-stop plan).; witnessed
- Claim or re-arm a parent carrier from an unverified identifier: rejected because re-arm requires current listing evidence and D-18 requires evidenced carrier liveness (`agents/skills/maintenance/SKILL.md`, Step 0; `docs/maintenance/operator-directives.md`, D-18).; witnessed
- Keep the ten-minute reset margin: rejected because it conflicts with the operator's explicit right-after-reset direction and existing fire-time quota checks already handle a reset that has not taken effect (`agents/skills/maintenance/codex.md`; `scripts/execute_plan_resume_watcher.py`).; witnessed
- Set the global launchd helper margin to zero: rejected because other carrier callers have separate timing contracts; scope the margin change to the Codex quota-wake scheduler (`scripts/execute_plan_resume_watcher.py`).; witnessed
- Add a new gate, validator, or scheduler: rejected because these are wording and timing gaps with existing runtime paths and regression suites; no witnessed incident supports a new blocking mechanism (AGENTS.md, Machinery admission protocol).; witnessed

Machinery admission: no new gate, validator, lock, ledger, scheduler, or required ceremony is proposed; the machinery arms are explicitly rejected above because the existing lane-decision, self-heal, and Codex quota-wake paths supply the needed behavior.
## maintenance-codex-false-stop
Frozen: 2026-11-21, authoring claim docs/tmp/authoring-claims/maintenance-codex-false-stop.md (session 01a1fd29-335e-7671-aacd-ae20a0864c8e); no edits to this entry while the authoring runs; reopens if the authoring aborts without a plan file in the plans root.
Added: 2026-11-21, operator-directed investigation of a Codex maintenance turn that stopped before choosing a lane

Work-type verdict: plan-worthy under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the two origins affect the shared lane-decision ordering and its evidence for occupancy, and their fix needs coordinated maintenance-skill and scenario-suite changes rather than one body-named single-surface edit.

Origins:
- docs/history/backlog/2026-11-21-maintenance-child-primitive-false-stop.md
- docs/history/backlog/2026-11-21-maintenance-unverified-thread-occupancy.md

Group roster: docs/history/backlog/2026-11-21-maintenance-child-primitive-false-stop.md; docs/history/backlog/2026-11-21-maintenance-unverified-thread-occupancy.md. Both origins explain false maintenance stand-downs before a valid lane decision; the first is premature application of a child-only tool prerequisite, and the second is unsupported occupancy inference.

Urgency: high by the operator's request to keep maintenance running until no eligible work remains or the primary five-hour quota wall is reached; the source turn reported 9% primary quota use and found eligible work (`docs/history/backlog/2026-11-21-maintenance-child-primitive-false-stop.md`).

Orientation: D2 already provides an in-session authoring mode when quota is usable and the session can carry the loop (`agents/skills/maintenance/zcode-scheduling-primitives.md`); Codex already has a same-thread reset wake for a genuine primary quota pause (`agents/skills/maintenance/codex.md`); D-17's scenario suite already pins the main stop and continue outcomes (`scripts/test_maintenance_d17_continuation_scenarios.py`). The remaining issue is applying the lane decision and its evidence in the prescribed order, not adding a new quota carrier.

Scope arms: (1) make the maintenance decision order explicit at the existing router/decision home so a child-only re-arm-first duty is evaluated only after child dispatch is selected, while the in-session D2 branch needs no automation list or create primitive. (2) State the existing occupancy evidence boundary at the decision home: an active thread alone does not establish a maintenance claim, same-target overlap, or audit/re-triage exclusivity. (3) Extend the existing D-17 scenario suite with cases for absent automation primitives on the in-session path and unrelated thread presence, keeping proven same-target holds and genuine quota stops intact. (4) Preserve the existing five-hour reset wake, empty-queue terminal, child re-arm safety, and all ordinary lane guards. (5) Add no new gate, validator, lock, ledger, or required ceremony; keep skill-text growth within its byte budget.

Prompt: Author one plan for both origins. Trace the D2 and child-dispatch ordering in the current maintenance modules, the Codex adapter, and the D-17 scenario suite. Make the smallest wording change that prevents a child-only primitive check from preceding the in-session lane decision; make occupancy depend on the existing claim/target/exclusivity evidence. Add both scenarios to the existing continuation suite without creating another blocking surface. Keep the Codex quota-reset wake and existing stop classes intact. Follow the repository's skill-text anti-growth rules, run the required maintenance pins and readiness gates, then execute the certified plan with the execute-plan skill. Do not change the automation/reset-wake machinery or loosen the proven same-target protection.

Rejected alternatives:
- Rely on the current prose without a sequencing clarification: rejected because the prior Codex turn stopped on a child-only primitive before applying the existing D2 in-session route, despite abundant quota (`docs/history/backlog/2026-11-21-maintenance-child-primitive-false-stop.md`)
- Remove the child blueprint's re-arm-first duty: rejected because that duty protects an actual child dispatch and is not needed by the in-session path (`agents/skills/maintenance/template-authoring.md`)
- Treat every active Codex thread as a lane occupant: rejected because the occupancy rule distinguishes runtime capacity from global same-target and audit exclusivity, and the user confirmed no parallel session owned this work (`agents/skills/maintenance/decisions.md`)
- Add an LLM-output validator or a new blocking gate: rejected because the existing D-17 scenario suite already covers the continuation contract, and a second blocking surface would not verify the agent's in-turn reasoning (`scripts/test_maintenance_d17_continuation_scenarios.py`)
- Rebuild or retime the quota-reset wake: rejected because the source turn was at 9% primary use and the existing Codex adapter already schedules a same-thread continuation at a genuine reset (`agents/skills/maintenance/codex.md`)

Machinery admission: no new machinery is recommended. Extend the existing scenario suite and maintenance text; add no new gate, validator, hook, lock, ledger, or required ceremony.

## self-heal-explicit-user-override-and-directed-recovery
Frozen: 2026-11-19, authoring claim docs/tmp/authoring-claims/2026-11-19-self-heal-explicit-user-override.md (session 01a1de3a-5a3d-7b51-a0e7-6259c1198bfb); no edits to this entry while the authoring runs; reopens if the authoring aborts without a plan file in the plans root.

Work-type verdict: plan-worthy under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the grouped items change a cross-skill authorization and recovery boundary and retain open design choices about explicit user override and the outcome of a refused gate; they are not a body-named single-surface fix with no open design choice.

Rejected alternatives:
- Keep the local instruction wording as an absolute stop and require another user restatement: rejected because self-heal has no precedence step and the preceding user direction was already explicit (`agents/skills/self-heal/SKILL.md`)
- Allow the cleanup to count as landed whenever the user directs it: rejected because the completed closeout plan requires content proof and this incident's accounting gate remained failed (`docs/history/plans/completed/self-heal-closeout-workaround-must-preserve-landed-tree-completed.md`)
- Add a new gate, validator, or override ledger to encode the decision: rejected because the witnessed gap is instruction interpretation and outcome reporting, not missing enforcement machinery (AGENTS.md).
- Move the rule to a shared user-instruction precedence policy and leave self-heal unchanged: rejected as the sole repair because self-heal's recovery handoff is the point where the conflicting local instructions were treated as terminal (`agents/skills/self-heal/SKILL.md`)

Origins:
- docs/history/backlog/2026-11-19-self-heal-explicit-user-override.md
- docs/history/backlog/2026-11-19-self-heal-directed-recovery-disposition.md

Stage 1 roster: docs/history/backlog/2026-11-19-self-heal-explicit-user-override.md; docs/history/backlog/2026-11-19-self-heal-directed-recovery-disposition.md (shared self-heal Recovery handoff; the former owns precedence, the latter owns the cleanup outcome after a gate refusal).

Urgency: high - the user had to repeat the direction to seek a workaround before self-heal resumed, and the unresolved wording governs whether a local cleanup request ends with useful recovery or an avoidable stop.

Machinery admission: no machinery proposed. The remedy is a bounded instruction and reporting decision; a new gate, validator, or ledger is rejected because no enforcement mechanism failed in the witness (AGENTS.md).

Scope arms: (1) Trace how self-heal, done's branch-accounting refusal, and the user-provided repository instructions interacted in the witnessed recovery. (2) Define how an explicit current user direction is distinguished from lower-level local workflow wording, and identify the authority and protected-invariant limits that remain. (3) Decide whether the resource outcome may be a separate user-directed cleanup when a verified full-history archive and exact-ref removal are possible, while preserving the failed gate result; compare retaining the resource until the landing gate passes. (4) Add concrete wording for the recovery result and test examples that prevent any statement from implying landing or certification without gate proof. (5) Keep changes confined to the self-heal guidance and any necessary cross-reference; do not change the gate or validator.

Orientation: `agents/skills/self-heal/SKILL.md`, Recovery and Resource cleanup disposition; `agents/skills/done/SKILL.md`, Operator branch closeout; `docs/history/plans/completed/self-heal-closeout-workaround-must-preserve-landed-tree-completed.md`; `docs/history/backlog/2026-11-02-agent-resource-cleanup-disposition.md`; `docs/history/backlog/2026-11-04-self-heal-closeout-workaround-must-preserve-landed-tree.md`.

Prompt: Author one reviewed plan for the two backlog origins above. Re-derive the current user/local instruction precedence and the closeout gate's protected content-proof contract; compare editing self-heal, adding only a cross-skill precedence pointer, and retaining current behavior. Decide whether explicit user direction can authorize a separate cleanup outcome after the landing gate refuses. If yes, specify its required preservation and exact-ref evidence, the report wording that keeps the gate refusal visible, and the conditions that still require retention. If no, make the remaining blocker and user-decision boundary actionable without another generic instruction to search. Keep the change minimal and tool-agnostic; do not alter or bypass the gate, validator, or landing helper, and do not call cleanup landed or certified without the normal passing proof.

## self-heal-recovery-direction-and-stop-evidence
Frozen: 2026-11-20, authoring claim docs/tmp/authoring-claims/2026-11-20-self-heal-explicit-workaround-not-carried-through.md (session 01a1f5e1-59fb-7190-9c03-581988d6f0f6); no edits to this entry while the authoring run is active; reopens if authoring aborts without a plan file in the plans root.
Added: 2026-11-20, investigation of the reported recovery recurrence and clustered open Recovery residuals

Work-type verdict: plan-worthy under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the group is not a body-named single-surface fix with no open design choice; the existing Recovery text already directs workaround search, application, user-direction precedence, and stop reporting, while the reported recurrence leaves an evidence-based choice between a minimal operational clarification and no further text change.

Rejected alternatives:
- Remove or weaken the current-stage, authority, safety, and gate checks to force continuation: rejected because the current skill and the completed explicit-user-override plan preserve those protections as binding (`agents/skills/self-heal/SKILL.md`; `docs/history/plans/completed/2026-11-19-self-heal-explicit-user-override-and-directed-recovery.md`)
- Treat the existing Step 3–5 language as proof that a workaround search happened and make no further decision: rejected because the operator reports needing to repeat the workaround direction, while the original run log is unavailable and the existing text alone does not establish execution (`agents/skills/self-heal/SKILL.md`)
- Add a validator, log, lock, or required ceremony to enforce the search: rejected because no witnessed incident establishes that machinery is needed; a plan should first test whether a small wording correction is useful (AGENTS.md, Machinery admission protocol)
- Move all recovery behavior to a caller or shared precedence policy: rejected as the sole route because self-heal owns the recovery handoff and already carries the action, authority, and terminal-report rules (`agents/skills/self-heal/SKILL.md`, Integration Points)
- Leave the older prompt-log recall and later-stage disposition residuals outside any Recovery change: rejected because the two open rows name adjacent omissions in the same Recovery section and should be dispositioned with their shared-surface group (`docs/history/backlog/2026-11-16-self-heal-fallback-searches-project-prompt-log.md`; `docs/history/backlog/2026-11-16-self-heal-later-gate-without-disposition.md`)

Origins:
- docs/history/backlog/2026-11-20-self-heal-explicit-workaround-not-carried-through.md
- docs/history/backlog/2026-11-20-self-heal-premature-stop-without-workaround-evidence.md
- docs/history/backlog/2026-11-16-self-heal-fallback-searches-project-prompt-log.md
- docs/history/backlog/2026-11-16-self-heal-later-gate-without-disposition.md

Group roster: docs/history/backlog/2026-11-20-self-heal-explicit-workaround-not-carried-through.md; docs/history/backlog/2026-11-20-self-heal-premature-stop-without-workaround-evidence.md; docs/history/backlog/2026-11-16-self-heal-fallback-searches-project-prompt-log.md; docs/history/backlog/2026-11-16-self-heal-later-gate-without-disposition.md (same self-heal Recovery surface; the two newer rows own the reported workaround recurrence and terminal evidence, while the older rows own prompt-log recall and missing later-stage disposition).

Urgency: high - the operator reports that recovery did not proceed until they repeated the request as “find a workaround”; the prior completed plan had already added bounded user-direction precedence, so the recurrence needs a cause and remedy decision (`docs/history/plans/completed/2026-11-19-self-heal-explicit-user-override-and-directed-recovery.md`).

Machinery admission: no gate, validator, lock, ledger, or required ceremony is recommended; the incident is a reported failure to carry out existing recovery instructions, and no witness establishes a machinery failure or justifies a new blocker (AGENTS.md, Machinery admission protocol).

Scope arms: (1) Reconstruct the recoverable interaction evidence and compare the user's initial request, the self-heal invocation, and the later workaround restatement against the current Recovery text and the completed 2026-11-19 change; label what cannot be established because the first-pass task log is unavailable. (2) Decide whether the smallest useful change makes an explicit recovery direction operational at the next-action boundary and clarifies that “skip instructions” cannot bypass higher-priority rules, valid gates, or action-specific safety. (3) Decide whether Step 5's existing “checks performed” clause needs a more concrete report of relevant sources, attempted workaround, and refusal evidence, or already suffices and should remain unchanged. (4) Resolve the two existing Recovery residuals: search the project prompt log in the fallback recall and retain later-stage requirements in the recovery result when no caller disposition exists. (5) Keep the current-stage, user-decision, external-owner, safety, authorization, retry, and landing boundaries; add no machinery or caller policy unless evidence supports a necessary scoped cross-reference.

Orientation: `agents/skills/self-heal/SKILL.md`, Recovery steps 1–5 and Integration Points; `docs/history/plans/completed/2026-11-19-self-heal-explicit-user-override-and-directed-recovery.md` and its executed change in `a1d50cda7`; `.ai-playbook/reviews/2026-11-16-self-heal-current-stage-and-recall-code-review-r1.md`, F1 and F2; the four origin rows listed above. The operator-reported recurrence is current-session evidence; the first-pass task log under the removed execution worktree is unavailable, so do not claim a proven internal decision cause.

Prompt: Author a reviewed plan for this four-origin Recovery group. Trace the current clauses and their introduction, including the completed user-override plan, and distinguish a missing rule from a failure to execute an existing rule. Decide the smallest useful treatment for explicit workaround directions, the bounded meaning of “skip instructions,” and the Step 5 refusal evidence; resolve the project-prompt-log recall and no-disposition fallback residuals in the same Recovery pass. Preserve current gates, authority, safety, retry, and landing boundaries. If the evidence does not support a useful wording change for the reported recurrence, record that decision and resolve only the two evidenced residuals without adding a new gate, validator, lock, ledger, or required ceremony.

Rejected alternatives:
- Claim that no workaround existed or that an authority gate caused the stop: rejected because the original probe log is unavailable and the user reports that the workaround direction changed the outcome; those claims require evidence not present here (operator report recorded in `docs/history/backlog/2026-11-20-self-heal-explicit-workaround-not-carried-through.md`)
- Repeat the prior user-precedence clause without identifying a distinct operational clarification: rejected because that clause already landed and the recurrence happened after it (`docs/history/plans/completed/2026-11-19-self-heal-explicit-user-override-and-directed-recovery.md`)
- Remove recovery gates so any broad user request can force progress: rejected because the skill's own protections and the prior plan explicitly retain higher-priority requirements and action-specific safety (`agents/skills/self-heal/SKILL.md`)
- Add a test-only gate to demonstrate phrase recognition: rejected because the observed issue is runtime instruction execution and no machinery admission evidence supports a blocking test or validator (docs/history/backlog/2026-11-20-self-heal-explicit-workaround-not-carried-through.md; AGENTS.md, Machinery admission protocol)



## maintenance-loop-intake-continuity
Frozen: 2026-11-19, authoring claim docs/tmp/authoring-claims/2026-11-19-scheduler-dark-converter-prune-dependency.md (session sess_f1bfba81-c78f-4645-b6cc-c1260a7e7488); no edits to this entry while the authoring runs; reopens if the authoring aborts without a plan file in the plans root.
Added: 2026-11-19, interactive operator arc over the 02:00 WET authoring stand-down (automation-d89c6416, session sess_f1bfba81) and the 2026-11-18 scheduler-dark cadence; operator ask: keep maintenance working indefinitely until no tasks or the 5h wall

Work-type verdict: plan-worthy under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the grouped origins change the author-mode starvation predicate, the D-18 loop-scoped pin, and the exit-arming surface across the maintenance modules and the directives home, with open design choices about which surface hosts the monitor-substitute arm and the exact converter predicate wording; neither clause admits a body-named single-surface fix.

Origins:
- docs/history/backlog/2026-11-19-authoring-dry-exit-conversion-fall-through.md
- docs/history/backlog/2026-11-19-scheduler-dark-converter-prune-dependency.md

Group roster: docs/history/backlog/2026-11-19-authoring-dry-exit-conversion-fall-through.md; docs/history/backlog/2026-11-19-scheduler-dark-converter-prune-dependency.md. Both rows share the loop-intake continuity mechanism: the consumer-side dry-exit fall-through and the producer-side scheduler-dark dependency leave the same lanes dark while allowance and convertible work remain.

Urgency: high by operator direction and current-turn evidence; four night carriers (01:00-04:00 WET 2026-11-19) recorded zero authoring picks while 479 open rows and 32 unexecuted plans stood unconverted, and the 2026-11-18 scheduler fire was missed with no outside detection (`docs/history/backlog/2026-11-19-scheduler-dark-converter-prune-dependency.md`).

Scope arms: (1) extend the author-mode starvation predicate and D-18's loop-scoped pin so `loop-exit:queue-empty` requires the converter's predicate empty at the recorder's reach: open backlog rows lacking an entry, a covering plan, or a recorded skip disposition keep the loop alive. (2) require every no-pick exit's closing report to carry the D-18 `loop-liveness:` line (exit token or standing-carrier exemption). (3) with allowance remaining and no standing converter carrier, the dry exit arms; or, where its mandate and the corpus unit bound allow, performs; one investigate corpus unit so the entry queue refills, mirroring the exec mode's landed segment fall-through. (4) add the scheduler-liveness read (the state file's `parent_automation_id` against the listing cadence) to the exit surface so a missed scheduler fire routes through D-18's blocked-retry arm instead of queue-empty, or bind one prune/convert monitor-substitute unit to payload closeouts; price both shapes and land one. (5) keep D-17's stop classes (quota pause, empty-queue, operator stop), the corpus pass's per-turn unit bound, and the investigate hard gates byte-intact. (6) the pins suite and the byte-budget gate stay green; no new gate, validator, primitive, or schema field.

Orientation: D-18 already orders every exit to arm its successor or record its exemption and defines the loop-liveness line (`docs/maintenance/operator-directives.md`, D-18); the Starvation switch already lifts mode exclusions for starved turns (`agents/skills/maintenance/SKILL.md`, Loop modes); the exec mode's segment fall-through is the landed consumer-side mirror (`agents/skills/maintenance/decisions.md`, Exec-mode selection rule); the exec-carrier side of the same dispatch-failure root is the authored-unexecuted plan pair `docs/history/plans/2026-11-18-fire-outcome-dispatch-failure-skip-blind-spot.md`; the corpus pass contract and its unit bound live in the investigate skill (`agents/skills/investigate/SKILL.md`); the wall-side staged-residue class is owned by `docs/history/backlog/2026-11-19-authoring-freeze-checkout-state-refusal-no-decay-arm.md` and stays out of this plan's scope.

Prompt: Author one plan for the grouped origins. Extend the starvation predicate and the D-18 loop-scoped pin with the converter arm; make the loop-liveness line mandatory at every no-pick exit; add the scheduler-liveness read or the monitor-substitute unit (whichever prices better against the existing blocked-retry composition) to the exit surface; preserve D-17's stop classes, the unit bound, and the investigate hard gates byte-intact; keep the fire-outcome plan pair's scope and the wall-side row out of scope; verify the pins suite and the byte-budget gate. Review the cross-module wording change with the focused docs panel. Do not add machinery.

Rejected alternatives:
- Re-propose the rejected 2026-09-27 noop-turn rule as written: rejected because its automation lattice was pruned and it lacked a witnessed failure; this group is the D-18-era composition with witnessed failures that preserves the stop classes (`docs/history/backlog/rejected/2026-09-27-maintenance-noop-turn-must-schedule-next-execution.md`)
- Convert rows to plans directly inside the dry authoring session: rejected because investigate's hard gate ends the skill at the log entry and its emitted prompt is work for a later turn, never the writing turn (`agents/skills/investigate/SKILL.md`, Hard gates)
- Bind the converter duty to the REM recurring carrier: rejected because REM missed the same 2026-11-18 fire; the arm must live on exits that actually run, not on another darkable recurring carrier (docs/history/backlog/2026-11-19-scheduler-dark-converter-prune-dependency.md)
- Add a new liveness watchdog script primitive: rejected because the carrier-liveness verdict already exists in `scripts/execute_plan_runtime.py` and D-18 already owns the exit tokens; the gap is a duty pointer, not a missing instrument (`docs/maintenance/operator-directives.md`, D-18; `scripts/execute_plan_runtime.py`)
- Remove D-17's empty-queue stop to keep sessions spinning: rejected because the stop is the operator-pause preserve; the fix narrows when it may fire, never removes it (`docs/maintenance/operator-directives.md`, D-17)

Machinery admission: no new gate, validator, hook, lock, ledger, or required ceremony is recommended; the plan composes existing arms (the starvation switch, D-18's tokens, the corpus unit bound) and the witnessed incidents justify duty text, not blocking machinery (`docs/history/backlog/2026-11-19-authoring-dry-exit-conversion-fall-through.md`; `docs/history/backlog/2026-11-19-scheduler-dark-converter-prune-dependency.md`).


## per-cycle-harvest-duty-skip-compliance
Added: 2026-11-22, investigate pass over the 24h harvest row (6 of 9 in-window carrier runs skipped the learn tail; no closing report carried the harvest-state line)

Work-type verdict: plan-worthy under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the repair edits the maintenance SKILL duty paragraph and the D-18 line wording across two homes, and the keep-versus-amend choice is an open design choice the witnesses must price.

Origins:
- docs/history/backlog/2026-11-22-per-cycle-harvest-duty-skip-compliance.md

Group roster: single origin. Cluster context: the completed loop-continuity plans (docs/history/plans/completed/2026-11-19-maintenance-dry-exit-conversion-fall-through.md and the scheduler-dark twin) own the loop-closing-duties surface this duty lives beside.

Urgency: high - the harvest pipeline is how session lessons reach the corpus, the window's skipped tails cost peer sessions repeat derivation, and the compliance question (lessons actually used) rides on this duty being real.

Scope arms: (keep) the D-18 closing-report harvest-state line becomes the pinned compliance surface and a report without it is the reportable defect; or (amend) a recorded session-memory harvest counts as compliant for one-shot carriers and the duty text says so. Text-only, both arms.

Rejected alternatives:
- Refuse the done finalize without a learn receipt: rejected; no harmful-skip incident in the window, so the gate would mostly punish honest-empty harvests (evidence basis: the repository guidelines' Machinery admission protocol section; docs/history/backlog/2026-11-22-per-cycle-harvest-duty-skip-compliance.md)
- Remove the per-cycle harvest duty: rejected; the skipped tails' knowledge reached the corpus late or via peer rediscovery (evidence basis: the origin row's Mechanism; docs/history/backlog/2026-11-22-per-cycle-harvest-duty-skip-compliance.md)
- Bind the harvest to the recurring parent carrier: rejected; the parent went dark mid-window and one-shot carriers are the loop of record (evidence basis: the maintenance-loop-intake-continuity entry's rejected-alternative reasoning; docs/history/backlog/PLAN-PROMPTS.md)

Machinery admission: no gate, ledger, or validator in either arm; both are duty and wording placements (evidence basis: the origin row's Suggested correction).

Orientation: the window's compliance tally in the origin row is the pricing input; the closing-report line already exists in D-18's vocabulary, so the keep arm is a pointer placement, not new text.

Prompt: Author a plan for docs/history/backlog/2026-11-22-per-cycle-harvest-duty-skip-compliance.md. Price the keep arm (harvest-state line as the pinned compliance surface) against the amend arm (a recorded memory-record harvest counts as compliant for one-shot carriers) using the window's compliance tally, land the chosen arm in the maintenance SKILL duty paragraph and the D-18 line wording, and keep both surfaces' existing stop classes byte-intact. No new machinery.

## py-guard-heredoc-stdin-silent-noop
Added: 2026-11-22, investigate pass over the 24h harvest row (five silent no-ops in one window; the wrapper docstring advertises heredoc support)

Work-type verdict: plan-worthy under the Ad-hoc eligibility test (`agents/skills/maintenance/decisions.md`): `scripts/py_guard.sh` is a guard-bearing path the test excludes from ad-hoc edits.

Origins:
- docs/history/backlog/2026-11-22-py-guard-heredoc-stdin-silent-noop.md

Group roster: single origin. Cluster context: the memory-guard row (covered; durable home `docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md`) owns the guard's admission; this row owns its stdin contract.

Urgency: high - silent rc-0 no-ops are the worst guard failure shape, and the recurrence continued after the behavior was captured to a memory record mid-window.

Scope arms: (1) forward the caller's stdin to the wrapped interpreter, preserving the documented heredoc contract with the guard's full measurement; or (2) refuse the stdin-script form loudly with the script-file recipe in the refusal. Either way the docstring stops over-promising and a test pins the chosen shape.

Rejected alternatives:
- Documentation-only warning: rejected; the memory record landed mid-window and hits continued the same day (evidence basis: the origin row's Observed section; docs/history/backlog/2026-11-22-py-guard-heredoc-stdin-silent-noop.md)
- Drop the guard for stdin scripts: rejected; the wrapper is the memory-guard incident's control (evidence basis: docs/history/backlog/2026-11-21-agent-runaway-python-memory-guard.md)
- Require script files always: rejected; heredocs are the documented dominant shape and breaking the contract moves the failure rather than fixing it (evidence basis: the wrapper docstring, scripts/py_guard.sh line 9)

Machinery admission (refusal arm only): incident - this row's five witnesses; catch - every stdin-script invocation (currently silent corruption, so any catch is true); false-positive cost - none expected (fires only on redirected stdin at a `-` script target); review 2027-05-22. The forwarding arm is a behavior fix needing no admission.

Orientation: the fix is small and test-local; keep the guard's RSS bound and incident recording byte-intact in both arms.

Prompt: Author a small plan for docs/history/backlog/2026-11-22-py-guard-heredoc-stdin-silent-noop.md. Choose and land the stdin-forwarding or loud-refusal arm in scripts/py_guard.sh with the docstring corrected and a test pinning the chosen shape under the guard itself; if the refusal arm lands, carry its admission fields. Keep the RSS bound and incident recording intact.

## session-identity-claims-not-re-derived
Added: 2026-11-22, investigate pass over the 24h harvest row (a certified row carries the wrong writer identity; store evidence contradicts its Attribution)

Work-type verdict: plan-worthy under the Ad-hoc eligibility test (`agents/skills/maintenance/decisions.md`): arm 1 runs the registry's completed-history correction path (process-heavy, not ad-hoc) and arm 2 edits two duty sentences across AGENTS.md and the investigate skill.

Origins:
- docs/history/backlog/2026-11-22-session-identity-claims-not-re-derived.md

Group roster: single origin. Cluster context: the completed certification-seal plan twin (docs/history/plans/completed/2026-11-21-certification-seal-receipt-append-no-commit-leg.md) is the record whose identity is wrong.

Urgency: medium - the false timeline is load-bearing for the strand's durable record and will be cited forward, but the defect-class conclusion and fix already landed correctly.

Scope arms: (1) a registry-audit correction note on the completed twin naming the store evidence for the true writer, timeline, and freeze ownership; (2) one sentence extending the record re-derivation duty to identity claims, with the session-store probe as the named instrument, in AGENTS.md and the investigate skill's Stage 4.

Rejected alternatives:
- Byte-rewrite the committed row in place: rejected; completed-history edits go through the registry audit rules (evidence basis: docs/maintenance/document-registry.md)
- Re-run the certification on corrected identity: rejected; the findings and fix are identity-independent (evidence basis: the completed plan's review record; docs/history/plans/completed/2026-11-21-certification-seal-receipt-append-no-commit-leg.md)
- Forward duty only, no correction: rejected; uncorrected durable falsehoods compound as future citations (evidence basis: the origin row's Observed section; docs/history/backlog/2026-11-22-session-identity-claims-not-re-derived.md)

Machinery admission (arm 2, a duty addition, not a gate): incident - this row; catch - identity-bearing filings, several per week at fleet volume; false-positive cost - one store query per filing; review 2027-05-22.

Orientation: the correction note is append-style; the certified analysis's bytes stay untouched; the store probe names the session and automation record lookup, not a new tool.

Prompt: Author a plan for docs/history/backlog/2026-11-22-session-identity-claims-not-re-derived.md. Land the registry-audit correction note on the completed certification-seal twin (true writer, timeline, freeze ownership, store evidence) and the identity-claim sentence in the re-derivation duty (AGENTS.md plus the investigate skill's Stage 4); keep the certified analysis byte-identical and its verdict intact.

## pinned-past-time-cron-silent-year-roll
Added: 2026-11-22, investigate pass over the 24h harvest row (year-roll live witness 2026-11-21T16:14Z; no ask-time-match verification in the landed clause)

Work-type verdict: plan-worthy under the Ad-hoc eligibility test (`agents/skills/maintenance/decisions.md`): two surfaces (the AGENTS.md Scheduling asks section plus the zcode runtime overlay mirror), the same shape the completed resume-at plan used.

Origins:
- docs/history/backlog/2026-11-22-pinned-past-time-cron-silent-year-roll.md

Group roster: single origin. Cluster context: the completed resume-at plan (docs/history/plans/completed/2026-11-21-resume-at-arming-escapes-schedule-at-contract.md) owns the same section's verb-coverage clause; this row adds the match-verification arm it deliberately left out.

Urgency: medium - silent year-forward fires strand carriers for a year, the witnessed turn also skipped the report duty, and the class has stored plus live witnesses.

Scope arms: (1) the Scheduling asks section gains the match-verification-and-repair sentence (the reported fire time must equal the asked clock time; on mismatch patch the carrier or report the ask unscheduled); (2) the zcode overlay gains the shape rule (same-day relative asks prefer the day-unpinned cron with recurring=false).

Rejected alternatives:
- Rely on the landed report duty alone: rejected; a year-forward fire time is validly future so no future-check catches it, and the witnessed turn wrote no report at all (evidence basis: the origin row's Observed section)
- Ban pinned day/month crons outright: rejected; absolute-date asks legitimately need pinned fields (evidence basis: the overlay's absolute-clock one-shot recipe; agents/skills/maintenance/zcode.md)
- A validator script diffing asked time against armed cron: rejected; no second incident class needs machinery (evidence basis: the repository guidelines' Machinery admission protocol section; docs/history/backlog/2026-11-22-pinned-past-time-cron-silent-year-roll.md)

Machinery admission: none; two text surfaces, no gate (evidence basis: the origin row's Suggested correction).

Orientation: the repair-on-mismatch arm reuses the existing cron patch mechanics; the shape rule is guidance, not a refusal.

Prompt: Author a plan for docs/history/backlog/2026-11-22-pinned-past-time-cron-silent-year-roll.md. Add the fire-time match-verification-and-repair sentence to the Scheduling asks section and the same-day shape rule to the zcode overlay's scheduling recipe; keep the future-fire-time clause's verb coverage byte-intact; no machinery.

## done-setup-transfer-reviews-classification-tax
Added: 2026-11-22, investigate pass over the 24h harvest row (three ~10.5k-file hand classifications in one day)

Work-type verdict: plan-worthy under the Ad-hoc eligibility test (`agents/skills/maintenance/decisions.md`): the fix spans the transfer-in procedure and the done setup's baseline attribution (two surfaces, one guard-bearing script) and must land as a pair.

Origins:
- docs/history/backlog/2026-11-22-done-setup-transfer-reviews-classification-tax.md

Group roster: single origin.

Urgency: medium - minutes of mechanical classification and refusal risk per run across every run that transfers the corpus; three identical remediations in one window.

Scope arms: transfer-in emits a manifest (paths plus blob ids) of the copied corpus as a first-class run artifact; the done setup's unclaimed-baseline attribution consumes the manifest and marks the covered set owned baseline; everything not manifest-backed keeps per-hunk fail-closed classification.

Rejected alternatives:
- Exclude the reviews corpus from transfer-in: rejected; readiness consumes the sidecar series and fails stale-digest on a partial transfer (evidence basis: the origin row's Rejected alternatives section; docs/history/backlog/2026-11-22-done-setup-transfer-reviews-classification-tax.md)
- Prefix-based auto-classification without a manifest: rejected; weaker evidence than the manifest that silently widens the gate (evidence basis: the origin row's Mechanism; docs/history/backlog/2026-11-22-done-setup-transfer-reviews-classification-tax.md)
- Weaken or remove the unclaimed-baseline gate: rejected; its witnessed incidents stand (evidence basis: the origin row's Rejected alternatives section)

Machinery admission: no new gate; the existing gate's evidence basis improves from hand classification to a recorded manifest (evidence basis: the origin row's Expected section).

Orientation: both changes land together or neither does; a manifest no one reads is paperkeeping.

Prompt: Author a plan for docs/history/backlog/2026-11-22-done-setup-transfer-reviews-classification-tax.md. Land the transfer-in manifest and the setup's manifest-backed baseline attribution as one change with tests; keep the gate's fail-closed behavior for non-manifest paths; no gate removal.

## conditional-entry-walk-handling-unpinned
Added: 2026-11-22, investigate pass over the 24h harvest row (five walks, one conditional entry, four resolutions)

Work-type verdict: plan-worthy under the Ad-hoc eligibility test (`agents/skills/maintenance/decisions.md`): the canonical-resolution choice is an open design choice the divergence itself demonstrates, and the clause lands in the maintenance walk contract.

Origins:
- docs/history/backlog/2026-11-22-conditional-entry-walk-handling-unpinned.md

Group roster: single origin.

Urgency: low - bounded nightly friction (one lost discharge redone, divergent twin outcomes), but the fix is one clause.

Scope arms: one clause in the walk's selection step: a conditional entry whose recorded trigger is absent at HEAD counts as resolved (never blocks selection, never authors); discharge of the trigger check is legitimate only when HEAD lacks the evidence, a byte-identical re-confirm is refused, and the discharge records under the existing receipt vocabulary.

Rejected alternatives:
- Leave resolution to per-walk judgment: rejected; four resolutions in one night is the defect (evidence basis: the origin row's Observed section; docs/history/backlog/2026-11-22-conditional-entry-walk-handling-unpinned.md)
- Forbid discharges entirely: rejected; the witnessed discharge carried fresh evidence and the byte-identical skip shows the discrimination works when pinned (evidence basis: aa8d3c463 plus the later walk's refusal)
- Add an entry-state field: rejected; schema surface without need (evidence basis: the log preamble's freeze vocabulary; docs/history/backlog/PLAN-PROMPTS.md)

Machinery admission: none; one clause in existing walk text (evidence basis: the origin row's Suggested correction).

Orientation: the pin prices both witnessed behaviors (discharge and skip) instead of picking a winner the walks must fight.

Prompt: Author a small plan for docs/history/backlog/2026-11-22-conditional-entry-walk-handling-unpinned.md. Land the resolved-skip and byte-identical-discharge-refusal clause in the maintenance walk's selection step beside the first-available-entry text; keep the log preamble's freeze and prune rules byte-intact.

## finalize-stale-ledger-tip-no-sanctioned-arm
Added: 2026-11-22, investigate pass over the 24h harvest row (two divergent ad-hoc responses to one defect class in one day)

Work-type verdict: plan-worthy under the Ad-hoc eligibility test (`agents/skills/maintenance/decisions.md`): the two candidate arm shapes (re-bind recording versus proceed-on-independent-gates) are an open design choice, and the closeout docs are a multi-home surface.

Origins:
- docs/history/backlog/2026-11-22-finalize-stale-ledger-tip-no-sanctioned-arm.md

Group roster: single origin.

Urgency: low - fleet concurrency makes the trigger routine (five rebased landings in one morning band), but each occurrence in the window recovered in-run.

Scope arms: the done closeout docs name one sanctioned arm for a rebase that moved the base between seal capture and finalize: re-bind the ledger tip to the landed bytes with recorded before and after digests, or proceed on the independent teardown gates with the named-deviation recording as the fallback.

Rejected alternatives:
- Leave it to per-session judgment: rejected; that is the witnessed state and it produced two audit shapes for one defect class (evidence basis: the origin row's Observed section)
- Automatic ledger rewrite tooling: rejected; machinery for what the witnessed hand repair shows is a one-line recorded append (evidence basis: the repository guidelines' Machinery admission protocol section)
- Make the case an operator-gated park: rejected; parking a finished closeout costs a full resume cycle to save one recorded decision (evidence basis: the origin row's Rejected alternatives section; docs/history/backlog/2026-11-22-finalize-stale-ledger-tip-no-sanctioned-arm.md)

Machinery admission: none; duty text beside the existing lock-release and stale-ledger remedies (evidence basis: the origin row's Suggested correction).

Orientation: the witnessed deviations are the two candidate arm shapes; the plan picks one and records why.

Prompt: Author a small plan for docs/history/backlog/2026-11-22-finalize-stale-ledger-tip-no-sanctioned-arm.md. Pick and land the sanctioned arm (re-bind recording or proceed-on-gates fallback) in the done closeout's finalize docs beside the existing remedies; cite the two witnessed deviations as the arm shapes; no tooling.

## machinery-registry-canonical-form-regrowth
Frozen: 2026-11-21, authoring claim docs/tmp/authoring-claims/2026-11-21-machinery-registry-canonical-form-regrowth.md (session sess_04a9258f-1995-4ef9-96a9-c6106e94d2b5); no edits to this entry while the authoring runs; reopens if the authoring aborts without a plan file in the plans root.
Added: 2026-11-21, investigate pass over the learn Step 1.9 row (the 2026-11-20 authoring run's registry round-trip failure)

Work-type verdict: plan-worthy under the Ad-hoc backlog arm eligibility test (`agents/skills/maintenance/decisions.md`): the recommended repair's second arm extends `machinery_inventory.py --check`, a guard-bearing surface the eligibility test excludes from ad-hoc edits, and the gate-versus-convention choice is an open design choice, so neither clause admits the item ad hoc.

Origins:
- docs/history/backlog/2026-11-21-machinery-registry-canonical-form-regrowth.md

Group roster: single origin. Cluster context: the completed normalize plan docs/history/plans/completed/2026-10-31-machinery-registry-canonical-serializer-round-trip.md (its rejection of a `--check` round-trip leg, recorded for "no second witnessed bite", is this entry's promotion input) and the open sibling docs/history/backlog/2026-10-31-machinery-check-removals-row-presence.md (same gate surface; one registry session can carry both rows' gate arms).

Issue: the registry stopped round-tripping under its writer a second time. Tree-level probes: the file is canonical at the 2026-10-31 fix state (b0e819cca/843cc9709, probe OK), diverges again at ab972b389 (2026-11-20 executed-plan batch landing, first DIVERGES state after the fix), and persists to HEAD with rows from `duty:producer-exec-record-grammar-warning` onward carrying unsorted keys; 84b29bb66 modified the registry further without restoring round-trip. The completed 10-31 plan explicitly rejected a `--check` round-trip leg under the machinery admission protocol's second-bite criterion; this regrowth is that second witnessed bite, so the rejection's own promotion criterion is now satisfied.

Two-command re-derivation (2026-11-21): `git show <ref>:scripts/machinery_registry.json` piped to the canonical-dump comparison at refs b0e819cca (OK), 84b29bb66^ (DIVERGES), HEAD (DIVERGES); `python3 scripts/machinery_inventory.py --check` reports 4 failures, all unregistered-script/hook regrowth findings, none naming key order, and `check_failures` (scripts/machinery_inventory.py:256) validates row shape, witnesses, and registered-script presence without reading key order.

Urgency: medium - every registry session inherits the textual-insert workaround with its schema-drift risk and cannot assert round-trip (witnessed: the 2026-11-20 authoring run recorded the deviation as a plan assumption); the drift is invisible to the gate and compounds silently until a writer-mediated rewrite smears unrelated bytes into a semantic diff.

Machinery admission: the recommendation adds one warning-only arm to the existing `--check` gate: concrete incident this origin row (the second witnessed bite, tree-probe verified; the first is the completed plan's origin row docs/history/backlog/2026-10-30-machinery-registry-canonical-serializer-non-round-trip.md, durable home the completed plan); expected catch every non-writer-mediated registry edit (the textual-insertion practice the completed plan recorded); false-positive cost none (deterministic byte comparison of the writer's own dump); review date 2027-05-21. The leg lands warning-only; a blocking promotion rides the protocol's true-catch criterion with its own pre-registered removal row.

Scope arms: (1) re-normalize `scripts/machinery_registry.json` through its own writer (`load_registry(repo)` then `save_registry(repo, registry)`), as a normalize-only change in its own commit (the completed 10-31 plan's Task 1 shape re-run). (2) Add a warning-only round-trip leg to `machinery_inventory.py --check` comparing the file bytes against the writer's canonical dump and naming the drifted row range in the warning.

Rejected alternatives:
- Insert-convention note only, no gate: rejected; the practice re-decayed once already between the 10-31 normalize and the 11-20 regrowth (evidence basis: tree probes b0e819cca OK, ab972b389 DIVERGES; the origin row's Problem section)
- Revert the serializer to insertion order (drop `sort_keys`): rejected; it inverts the canonical form the completed plan's Terms define and rewrites every row's bytes (evidence basis: docs/history/plans/completed/2026-10-31-machinery-registry-canonical-serializer-round-trip.md, Terms and Design Invariants)
- Blocking round-trip leg on landing: rejected for now; the protocol lands new machinery warning-only, and no warning-phase catch exists yet to price a blocker (evidence basis: the repository guidelines' Machinery admission protocol section in AGENTS.md; the completed plan's rejection record, docs/history/plans/completed/2026-10-31-machinery-registry-canonical-serializer-round-trip.md)
- Do nothing: rejected; the witnessed cost recurs per registry session and the drift compounds silently (evidence basis: the origin row's Witness section; the 2026-11-20 authoring run's recorded plan assumption)

Orientation: the writer is `save_registry()` in `scripts/machinery_inventory.py` (`json.dumps(registry, indent=2, sort_keys=True)` plus trailing newline); the completed plan owns the canonical-form definition and the normalize-only discipline; lesson #322 in `docs/maintenance/development_lessons.md` owns the hand-edit round-trip rule (second witness 2026-11-20).

Prompt: Author a plan for docs/history/backlog/2026-11-21-machinery-registry-canonical-form-regrowth.md. Re-run the landed normalize-only shape through the registry's own writer, then price the warning-only round-trip leg against the completed plan's rejection record (whose second-bite criterion this row satisfies) and the repository's admission protocol; keep the normalize and the gate arm in separate commits and leave the blocking decision to the warning phase's first true catch.

## execute-plan-sequential-trace-harness
Added: 2026-10-12, investigate pass over the remaining sequential-behavior witness

Updated: 2026-10-13, prompt's no-driver arm discharged at f0fa4199a: no executable orchestration driver or other current consumer owns launch/result/checkpoint transitions (the adapter-backed runtime retired by e0d7d6961 was the last owner, and scripts/ carries no driver or harness); the entry stays queued as conditional and re-activates only when such a driver exists, the origin row recording the trigger
Updated: 2026-11-22, no-driver arm re-confirmed by a fresh dispatch at main 669a0c72c: scripts/ still carries no driver, harness, or orchestration surface owning task launch/result/checkpoint transitions (execute_plan_runtime.py self-declares it no longer owns the launch lifecycle; the workflow remains prompt-mediated through agents/skills/execute-plan/SKILL.md); the entry stays queued as conditional on the same recorded trigger

Work-type verdict: plan-worthy; an executable orchestration harness would add a new behavior surface and must first establish a current consumer and owner.

Origins:
- docs/history/backlog/2026-10-11-execute-plan-sequential-workflow-trace.md

Urgency: low - the completed plan preserves the sequential contract and the current skill states the stop-on-unknown-liveness rule; the open gap is behavioral evidence for a prompt-mediated workflow with no executable driver.

Scope arms: treat static skill phrases as behavioral proof; introduce an orchestration driver or test harness now; retain the current contract and wait for a driver or real consumer to make an executable trace meaningful; remove the unknown-liveness stop rule.

Orientation: preserve the current contract and the backlog's trigger that an executable harness must exist. Determine whether the completed plan's sequential execution record is an adequate witness for the path it exercised, and keep unknown-liveness behavior described as normative rather than tested behavior. Do not build a harness ahead of an executable driver or consumer.

Prompt: Investigate the remaining sequential execute-plan trace gap against the completed adapter-removal plan and current `agents/skills/execute-plan/SKILL.md`. Confirm whether an executable orchestration driver or another current consumer now owns launch/result/checkpoint transitions. If none exists, do not author a plan to build a generic driver or harness ahead of a consumer; keep the backlog conditional and record the trigger that would make the trace executable. If a driver exists, scope a plan to assert `launch(task1) < result(task1) < checkpoint(task1) < launch(task2)` and the no-edit/no-relaunch outcome when liveness is unknown, while retaining contract text as policy evidence only.

Rejected alternatives:
- Treat policy-phrase assertions as behavioral proof: rejected because the backlog identifies that they cannot observe launch/result/checkpoint order (`docs/history/backlog/2026-10-11-execute-plan-sequential-workflow-trace.md`)
- Build a generic workflow driver before a consumer exists: rejected because it would create a new execution surface ahead of a witnessed consumer (`docs/history/backlog/2026-10-11-execute-plan-sequential-workflow-trace.md`).
- Remove the stop-on-unknown-liveness contract to simplify testing: rejected because it prevents duplicate edits while a worker may still be active (`agents/skills/execute-plan/SKILL.md`)


## wrong-location-lead-clause-race-resolution

Added: 2026-11-03, learn Step 1.9 investigate over the interactive auth session sess_2e80006b (wrong-location-lead-clause-contradiction, landed e42a0ac786, archived 0fa782f20)

Work-type verdict: record-keeping correction, not plan-worthy: the design work is complete and landed; the residual surfaces are already owned by tracked rows, and no skill text or script behavior needs authoring.

Origins:
- docs/history/backlog/2026-11-02-wrong-location-lead-clause-r3-residuals.md (resolution note added in the completion pass)
- docs/history/backlog/2026-11-02-lead-clause-amendment-unlanded-skilled.md (the sibling row owning the live SKILL.md lead-line amendment)

Urgency: medium on the sibling row (a live self-contradicting lead Solution line in `agents/skills/how-to-write-skills/SKILL.md` lines 424-425 after its covering plan landed), low on the r3-residuals row (archive-trail context only).

Scope arms:
1. Execute the sibling row (recommended): amend both fragments of the Wrong Location lead Solution line per the covering plan's Terms (the resolve-paths directive plus the hardcode prohibition), scoped so neither reading contradicts the documented project-local path sub-section; single-file edit, existing review surface.
2. Widen to a how-to-write-skills section rewrite: rejected; the sub-section the referenced plan landed already carries the convention, only the lead line contradicts it.

Orientation: the covering plan's Task 1 text (docs/history/plans/completed/2026-11-02-wrong-location-lead-clause-contradiction.md, bullet naming both lead-line fragments and the same-edit timing) and the executed referenced plan's landed sub-section (commit ef52887c4).

Machinery admission: correction-shaped; adds no gate, ledger, or validator.

Rejected alternatives:
- Re-open the archived covering plan to execute its Task 1: rejected; its task amends the referenced plan's Task 1 text, which is archived and executed; the SKILL.md bytes are the only live surface and the sibling row's lead-line amendment is landed by the lead-clause-surface-unlanded-group ad-hoc landing (c46d13551)













