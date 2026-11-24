# Reviews staging home sweep record

Plan: docs/history/plans/2026-11-23-reviews-staging-home-unbounded-accumulation.md. The plan pins this record's file name at its 2026-11-23 authoring date; the sweep itself ran on 2026-11-24, which is the actual sweep date of record. This record was amended in-run during the Phase 3 review round: the review caught an exclusion miss, and the Deviation and recovery attempts section below discloses it.

## Bound

7 days of no activity: a staging record whose modification time was older than 7 days at sweep time was stale. The sweep ran against the primary checkout's `.ai-playbook/reviews/` only; no other checkout's copy was touched, and nothing tracked by git was written by the deletions.

## Counts and byte totals

Method: `find -type f` counts and `stat` byte sums (plain file bytes, not `du` block totals; the plan's Why section quoted a `du`-shaped 228 MB across 24,658 files observed 2026-11-23, a different measurement and an earlier snapshot).

- Pre-sweep: 24,667 files, 189,123,856 bytes.
- Residue trees deleted wholesale regardless of age: `reviews/` (11,715 files) and `quarantined-peer-2026-11-04/` (8 files), 11,723 files total.
- Age-bound deletions: 11,756 files older than the bound, outside the residue trees. Of these, 11,745 were outside the excluded standing-plan series and 11 belonged to the excluded machinery-cli-operand-self-description series as run-id infix variants; the 11 were deleted contrary to the exclusion constraint and are disclosed in the Deviation and recovery attempts section.
- Excluded old files kept by the applied glob: 2, both machinery-cli series members (the 2026-11-13 bare r1 record and its `.stats.json` sidecar). The plan-conformant excluded-old set was 13; 11 of its members are gone, and that loss is irreversible from the sweep side.
- Post-sweep: 1,188 files, 6,878,118 bytes. This was the sweep's final on-disk state, including the loss; the home is live, and later runs' records change the count.
- Reconciliation of the applied deletion: 24,667 = 11,723 + 11,756 + 1,188, exact; no other writes or deletions touched the home during the sweep window. A plan-conformant sweep would instead have produced 1,199 files (24,667 = 11,723 + 11,745 + 1,199); the difference is exactly the 11 infix-variant files.
- Empty directories left behind by the file deletions were pruned bottom-up; the home root remains in place.

## Excluded standing-plan series

Every top-level plan under `docs/history/plans/` cites its review-record series through a `Plan review record:` header line. Four series (py-guard-heredoc-stdin-silent-noop, reviews-staging-home-unbounded-accumulation, done-setup-transfer-reviews-classification-tax, exec-pick-survey-under-vetting) are dated inside the bound, so age alone kept them; their globs were also applied as exclusions and none of their files were deleted.

The fifth, machinery-cli-operand-self-description, cites its series with a `YYYY-MM-DD` date placeholder. The sweep read that citation as the date-wildcarded series and applied the exclusion glob `.ai-playbook/reviews/*-plan-review-machinery-cli-operand-self-description-r*`, which matches bare dated rounds only. That kept the 2026-11-13 r1 record and its sidecar but did not match the series' run-id infix variants, although the plan's Standing constraint names them explicitly ("the series glob matches every file its expansion reaches, including optional run-id infix variants, and an excluded round's same-round `.stats.json` sidecar is excluded with it"). The age-bound pass therefore deleted 11 members of this cited series, all dated 2026-11-14 and carrying the pd14a5b90 run-id infix: rounds r2 through r6 (`2026-11-14-plan-review-machinery-cli-operand-self-description-pd14a5b90-r2.md` through `-r6.md`), their same-round r2 through r6 `.stats.json` sidecars, and `2026-11-14-plan-review-machinery-cli-operand-self-description-pd14a5b90-reconciliation-r4.md`. The run's deletion evidence records all 11; the old-outside-residue total (11,758) minus the age-bound deletions (11,756) shows the applied glob kept exactly the 2 bare-round files. That tmp evidence is removed at run closeout; the enumeration in this section is the durable path list.

## Deviation and recovery attempts

The Phase 3 review caught the gap from the run's own deletion evidence, which lists all 11 infix-variant files among the deleted paths (evidence file `deletion-list.txt` under the run's execute-plan tmp directory, lines 791, 1425, 2154, 2358, 3606, 5580, 6870, 10156, 10788, 10873, 11741). Both checkouts and every sibling checkout on the machine were checked: no other copy of these 11 files exists, because the gitignored staging home was their only durable home. The loss is irreversible from this run's side.

Two recovery surfaces were attempted and both were refused by the host, not declined by the run: the pre-sweep APFS local snapshot `com.apple.TimeMachine.2026-11-24-013728.local` exists per `tmutil listlocalsnapshots /`, but mounting a local snapshot requires root and this unattended session holds no sudo; the Time Machine destination's already-mounted backups under `/Volumes/.timemachine/` refuse reads outside the backup stack (Operation not permitted, re-tested with the sandbox disabled). The operator can restore the 11 paths from either surface with privileges this run lacks; the run's deletion evidence carries the exact path list.

Consequence: the standing machinery-cli plan's cited series now resolves to its 2026-11-13 r1 pair, while the pd14a5b90 run's lexically highest round (r6) and its reconciliation-r4 residual record no longer exist. The plan's Task 1 checkbox 3 tick carries a bracketed deviation note instead of standing as an unqualified conformance claim.

## Safety witness

`2026-11-13-step-boundary-lesson-recall-residual-code-review-r1.md` carries a stale-looking name dated outside the bound but a modification time inside it. It was present before the sweep and present after. No record inside the bound outside the residue trees was deleted: the deletion predicate was strictly modification time older than 7 days, reconciled against the captured pre-state.

## Validation outcomes observed

- `find .ai-playbook/reviews -type f -mtime +7` outside the excluded standing-plan series: 0 (raw old files remaining under the home: 2, exactly the bare-round excluded pair; the 11 infix-variant excluded members are absent post-sweep per the deviation section above).
- Residue paths `reviews/` and `quarantined-peer-2026-11-04/`: absent after the sweep.
- `git diff --stat main -- agents/skills/execute-plan/worktree-first.md`: empty; the transfer-in recipe is byte-unchanged.
- Primary checkout `git status`: clean after the sweep; Task 1 wrote nothing tracked.
- Prose gates over this record at its amended bytes: em-dash gate exit 0; public hygiene scan pass (re-run at the fold).

## Follow-up disposition

If the staging home again grows past its pre-sweep size (24,667 files / 189,123,856 bytes by the same measurement), or a closeout bulk-declare again witnesses an output wall, re-file through backlog capture citing this record as the prior disposition. The recurring-duty arm declined in docs/history/questions/2026-11-23-reviews-staging-home-sweep.md stays rejected unless that re-filing witnesses recurrence. If the operator restores the 11 infix-variant files from a privileged recovery surface, this record's Deviation and recovery attempts section is the account of the loss and the deletion evidence carried the exact deleted set, with this section's enumeration as the durable path list after that tmp evidence is removed at run closeout.
