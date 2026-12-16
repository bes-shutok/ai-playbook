## 135. A Warning-Posture Gate's True Catch Must Be Ledgered or It Never Promotes

**Principle:** Family G (data-loss observability: a warning gate's firing is a record that real harm was detected; left in sweep stdout it is silently discarded from the only evidence stream that can promote the gate).

**Trigger:** a landing sweep prints `<gate> ... failed` under a warning-posture gate; or a consumer-side breakage (a skill missing from an agent runtime, a dropped artifact) turns out to have been named by a warning gate at an earlier landing.

**Rule:** treat a warning-posture gate's non-zero child as a catch, never as noise. (1) Fix the named file in the same run when it is yours. (2) Record the firing at finalize as `--guard-firing <gate>:catch:<evidence>:<note>` so the guard-liveness ledger carries it. (3) File the promotion row naming the harm the posture let through. A gate demoted for "no ledger catches" can re-earn blocking posture only through that ledger; a warning nobody reads is the same as no gate.

**Why:** witnessed 2026-10-20 (playbook repo): a 2026-10-19 wording edit grew the frontmatter description of `agents/skills/execute-plan/SKILL.md` from 988 to 1159 characters. The ZCode skill loader drops any skill whose description exceeds 1024 characters, so the skill vanished from that runtime until a user asked why. The sweep's description-length checker exits 1 naming the file (reproduced on the old bytes), but the gate rides in warning posture, so every landing in between went through with the firing unledgered. The gate had been built for this exact class after the same file crossed the cap on 2026-09-27, and the authoring rule already existed (`how-to-write-skills`, frontmatter requirements); the gap was the discarded catch.

**See also:** `coding_guidelines.md` #24 (drop-side observability), AGENTS.md Machinery admission protocol (promotion after a true catch), `docs/maintenance/demoted-sweep-arms.md`, archived plan `docs/history/plans/completed/2026-10-24-description-length-gate-catch-promotion.md` (the origin row, covered and deleted by that plan).

## 142. A Fail-Closed State Reader Catches Decode Errors With I/O Errors

**Principle:** Family G (guard fail-closed: a verifier's contract is that every bad-input mode resolves to a named refusal, never an exception, so the catch tuple must cover the read's full raise surface, not the failure shapes its happy path suggests).

**Trigger:** wrapping a text-mode read of operator-editable or untrusted state (a state file, a witness record, a copied authorization) in a fail-closed refusal path, and writing the except tuple from the I/O failure shape alone.

**Rule:** derive the tuple from the call's full raise surface: reading bytes that are invalid in the expected encoding raises `UnicodeDecodeError`, a `ValueError` subclass that no `except OSError` catches, so a decode failure escapes the guard and crashes the verifier instead of producing the refusal the caller's gate matches on. Guard such reads with `except (OSError, ValueError)`, and pin the mode with a test that feeds undecodable bytes and asserts the named unreadable-state refusal comes back (no exception). A fail-closed verifier that crashes on malformed input is open, not closed.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 1 review): the corrections-record authorization loader (`scripts/corrections_record.py`) guarded its state read with `except OSError` only; undecodable state bytes crashed the verifier with `UnicodeDecodeError` instead of the unreadable-witness refusal. The fix widened the guard to `(OSError, ValueError)` and added an undecodable-bytes refusal test.

Re-witnessed 2026-10-20 (playbook repo, corrections-chain Task 3 review): the same module's writer drift-guard re-read still caught only `OSError` after the pre-read had been widened, so a decode failure at the re-read would have escaped the retry guard; the re-read now routes through the pre-read's exact `(OSError, ValueError)` leg, probe-witnessed by feeding undecodable bytes at the re-read and observing the named refusal. The read-site form of the rule: every read of the same protected file converts the same error set to the same named refusal; widen per file, not per incident.

**See also:** user-level UL#335 (the seam-parity facet: a test seam's broader except tuple enumerates the natural path's gap).

## 148. A Stated Shape Contract Binds the Scan Down to the Type Level

**Principle:** Family G (guard fail-closed: a scan's stated contract, malformed state resolves to a named refusal and never to a silent non-match, binds its shape enumeration; a skipped deviation is the silent twin of #142's escaping exception).

**Trigger:** writing or reviewing a validator that iterates an array or map whose members are expected to be objects, where the loop body's member access implies the type check and the enumeration stops at field-level shapes.

**Rule:** the shape enumeration includes the type-level deviation: a non-object member hits the named malformed refusal, never the filter. When a helper's docstring states the contract ("a shape-malformed entry is malformed state, never a silent non-match"), read the scan against the sentence clause by clause; a contract the code does not enforce is a live contradiction, and the fix enforces the scan rather than weakening the sentence.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 3 review): the row-digest shape gate skipped non-dict array members while its helper's stated intent covered every shape-malformed entry; the scan now refuses with the malformed-family leg ("an array member is not a JSON object") and the docstring names both refusal shapes.

**See also:** #142 (the exception-surface twin in the same family), #146 (the refusal wording the named leg reuses).

## 152. A Depth Fault Escapes a Decode-Widened Catch Tuple

**Principle:** Family G (guard fail-closed: the raise-surface derivation behind the catch tuple continues past the decode leg; a parser's raise set over unbounded input outruns any named enumeration).

**Trigger:** wrapping a JSON parse of operator-editable or machine-written input in a tuple widened for decode errors, and leaving a same-guard dump or re-serialization outside the guard.

**Rule:** input nested past the interpreter recursion limit raises `RecursionError` from the parser, and `json.dumps` raises it the same way; neither is an `OSError` or a `ValueError`, so a decode-widened tuple still leaks a bare traceback where the named refusal belongs. Add `RecursionError` to the tuple, bring the dump inside a guard, and pin the leg with a deeply nested fixture.

**Why:** witnessed 2026-10-21 (playbook repo, corrections-chain operator-ack r1 review): all three state-read sites of `scripts/corrections_record.py` correctly carried the `(OSError, ValueError)` widening and still escaped. A risk-lens probe of scheduler-state JSON nested to extreme depth raised uncaught `RecursionError` at each, with the writer's re-serialization outside any try. Fail-closed in direction (a crash grants no authority; the input is unreachable from sanctioned writers); the fix, tuple widening plus a dumps guard, is tracked in `docs/history/backlog/2026-10-21-corrections-chain-recursion-refusal-and-pins.md`.

**See also:** #142 (the raise-surface derivation this extends), #148 (the type-level twin in the same family), #146 (the refusal wording the leaked traceback replaces).

## 308. Mirror the Run's Staged Review Records to the Primary Home Before Worktree Removal
**Principle:** Family G (durability before destruction: anything the closeout gates or later audits consume must exist in the primary home before the only other copy is deleted). **Shape trigger:** a worktree-complete teardown whose run produced gitignored staging artifacts (review records, sidecars, certification seal entries) under the run worktree's private home.

**Rule:** before `git worktree remove`, enumerate the run's new staging records (the Phase 3 record pair, exec/egress receipts, seal entries) and mirror each into the primary reviews home - by boundary-mirror `--mirror-path` or an explicit copy - verifying the primary copies read back. If the worktree is already gone, the records are recoverable only by re-deriving their exact inputs (findings JSON, run ids, and the reviewed bytes, which survive as git blobs even after the branch is deleted): re-produce, rename to the selector-emitted canonical names, and record the recovery in the manifest row. Recovery is possible only while the reviewed bytes still resolve as objects; after garbage collection it is not.

**Why:** witnessed 2026-10-30 (playbook repo): the Phase 3 clean round record and the plans-egress record were produced in the run worktree's gitignored reviews home; the worktree removal deleted both, and the primary home held neither. Recovery re-derived the reviewed plan bytes from the pre-squash branch commit (still present as a dangling object), re-produced both records byte-identically with the original run id, and re-pinned the certification seal's round-3 block onto the primary cert file.

**See also:** #8 (seal baselining and the hand-mirrored seal before teardown; this lesson extends the same duty to plan-family record pairs), #394 (post-squash review-series identity resolution).

## 338. A Helper That Takes Its Own Merge Lock Must Never Run Inside an Outer Merge-Lock Hold

**Principle:** Family G (a lock acquired around a helper whose body acquires the same lock deadlocks; the outer holder is a shell that cannot release on the helper's timeout, and killing it strands the hold).

**Trigger:** wrapping `scripts/worktree_closeout_migrate.py migrate` (or any helper documented as holding the repository's `worktree-closeout-migrate` merge lock across its transaction) inside a caller's own `done-lock.sh merge-acquire` for "extra safety".

**Rule:** check the helper's own lock contract before adding an outer hold: when the helper acquires the same lock family internally, the caller holds no lock and lets the helper manage its own; when an outer hold is genuinely required, use the wait-acquire form with a bounded wait in the same process that will release. If a deadlock is killed, the stranded outer hold is released by re-exporting the killed acquire's printed `MERGE_LOCK_DIR`/`MERGE_LOCK_TOKEN` and running the token-fenced release before any other lock user (including the retried helper) runs.

**Why:** witnessed 2026-10-31 (playbook repo, completion-pass closeout): the migrate invocation was wrapped in a fresh `merge-acquire`, the helper blocked forever acquiring its own internal hold of the same lock, the 120-second shell timeout moved the command to background, and the kill stranded the outer hold; recovery was the manual token-fenced release, then the bare helper run completed in under a second. The bare run also made the outer hold's purpose moot - the helper's internal lock already covers its whole transaction.


## 446. An Advisory Arm Keyed to an Enumerated Trigger Set No-Ops Silently Without a Census Duty and a Trace

**Principle:** Family G (silent non-execution must surface: no trace is indistinguishable from nothing to do).

**Trigger:** a many-arm step where an arm's applicability depends on enumerating records rather than a state the step always holds, its only outputs writes skipped when the enumeration returns empty.

**Rule:** an arm whose trigger requires enumerating records carries the enumeration as a census duty in the same text: name the source surface, process every eligible member, write the per-member outcome where consumers read. A warning-only arm also leaves one trace per execution: zero traces across a window whose primary surface holds eligible members means the arm never ran, not that there was nothing to do. Re-derive the eligible set from the primary surface, never from the absence of the arm's own outputs.

**Why:** witnessed 2026-11-13/14 (playbook repo): the post-fire verification arm (landed 2026-11-06, warning-only, review 2026-12-05) has zero keyed correction entries in the persistent memory index and zero outcome notes in the scheduler state's notes array, while the window carried ten failed-outcome ledger rows, eight false failures over landed commits in clustered delayed sweeps. A survey turn the same morning wrote notes for other arms: this one was skipped at its enumeration, and its 2026-12-05 review faces an unexercised arm with no catch record. Re-witnessed 2026-11-15 (promotion-consumer variant): the docs/tmp drain arms (landed report-only 2026-11-01) print would-drain rows on every done closeout while the promotion knob key stays absent from the facts file and no duty adjudicates the reports; a same-day operator-directed prune bypassed the arms entirely (docs/history/backlog/2026-11-15-docs-tmp-drain-arms-promotion-loop-unowned.md).

**See also:** #444 (fired carrier is not a produced run: here the produced run reads failed), #312 (same landed-rule-not-applied shape).

## 457. A Rebase Invalidates Commit-Id Citations Composed Into Receipt Text Before the Rebase

**Principle:** Family G (precision: every digest, path, or identifier entering a durable record is re-derived from disk at the moment the record is finalized, not at the moment it was drafted).

**Trigger:** an ad-hoc landing whose receipt or record text cites a commit id from its own branch (a fold commit, a fix commit), and the branch is rebased onto a moved base before the landing (the probe's stale-base refusal is the usual discoverer).

**Rule:** after any rebase of a landing branch, re-derive every commit id the branch's composed receipt or record text cites (`git log --oneline` over the rebased branch) and patch the citations to the rebased ids before the landing commit; a pre-rebase id survives the rebase as a dangling reference that resolves to nothing (or to a foreign commit) at the landed tip.

**Why:** witnessed 2026-11-14 (playbook repo, ad-hoc landing of the learn-commit-pathspec-on-commit record): the EXEC-PROMPTS prune receipt composed pre-rebase cited the fold commit 68674fb94; the stale-base probe refused the first landing, the rebase rewrote that commit as f16dd4107, and the receipt at the landing tip would have carried the dead pre-rebase id; caught by re-deriving the cited ids against the rebased branch before landing. Second witness, 2026-11-19 (rebased plan closeout): review found the archived plan’s `Executed:` commit outside branch history; refreshing it to the rebased pre-squash tip restored the citation. The same re-derivation applies to completion markers.

**See also:** #249 (pre-landing phantom bytes), the precision rule in the repository guidelines (re-derive every digest, path, flag, or identifier from disk before any precision-critical step).

## 546. Closeout Cleanup Enumerates Protected Survivors Before Any Deletion

**Principle:** Family G (data-loss observability: after a ref deletion the only recovery anchor is inside the deletion output itself, so the protection must run before the delete, not after).

**Trigger:** any closeout cleanup batch that removes worktrees or branches after a stopped landing, a quota pause, or an operator-gated stop.

**Rule:** enumerate the protected survivors before deleting anything: a branch a stop rule keeps (a stopped landing keeps its branch as the lane claim and the only carrier of the certified bytes), claims held by live or paused peers, and anything a standing rule names unremovable. Delete by enumerated name only, never by pattern or reflexive batch. If a kept branch is deleted in error, restore it in the same turn from the sha the `git branch -D` output prints (`git branch <name> <sha>`), then verify the load-bearing bytes (`git show <branch>:<path>` greps for the newest revision markers) before any other step; an unreferenced sha is one `git gc` away from orphaned work.

**Why:** witnessed 2026-11-27 (playbook repo, an authoring run's closeout after a stopped landing): the keep rule held the claim branch as the only carrier of certified plan bytes, but the closeout batch deleted it alongside the worktree removal; the same-turn restore from the printed sha recovered every byte because the failed landing had left the branch at its squashed, rebased state.

**See also:** #73 (post-squash follow-up deltas from the default tip, the consumed-branch `-D` mechanics), the bounded-repair rule's keep-the-branch arm. No instruction-file citation: corpus-side discoverability only.

## 558. A Fix That Claims Input Shapes Runs Those Shapes Through the Fixed Code Before It Counts as Folded

**Principle:** Family G (verification debt: green suites prove the suite's cases, never the shapes a fix's own comment claims to handle).

**Trigger:** applying a review fold whose fix names specific input shapes (an annotation format, a record layout, a live-state value) that no suite case exercises.

**Rule:** before the fold counts as resolved, drive each claimed shape through the fixed code on a scratch copy and assert the expected outcome; a shape the round's evidence names but the suite does not cover needs its own probe run by the applier, not a diff read. Record the probe's outcomes in the pass record beside the fold.

**Why:** witnessed 2026-11-28 (playbook repo, execution run): the re-review fold normalized a claim-branch stem and its comment claimed to handle the resume-annotated target shape, but the basename was taken before the annotation cut; the suite stayed green because no case exercised that shape, and the next review round caught the live-state shape silently missing the strand set. The scratch probe over the named shapes became the fold's completion evidence.

**See also:** #423 (verify a folded finding's load-bearing premise against the source; this is its fix-applier twin), #140 (derive pins from the prescribing checkbox's own phrase).


## 662. A Failure Classifier Must Surface the Worker's Own Error Field

**Principle:** Family G (data-loss observability: a mapping that drops a field makes the real cause invisible).

**Trigger:** a parent process maps a child's result into one outcome label and reports only some fields.

**Rule:** When a child result carries an error field, the parent's outcome record must carry that field too, or name it as dropped. A generic label such as `collection_error` with an empty message is not a diagnosis.

**Why:** witnessed 2026-12-16. The runner's worker sets `cleanup_error` and marks the collection result not ok, but `scripts/run_required_test_suite.py:2057-2059` reports only the `error` field and stderr. Each saturated failure read `collection_error` with an empty message, and the cause stayed hidden across the saturated runs. Witnessed again 2026-12-17 in a second saturated campaign: the empty `collection_error` hid the same `cleanup_error` until the collect worker's marker was read directly.
