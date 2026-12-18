## 7. Re-Derive a Plan's Edit Inventory From Live Bytes at Execution Start

**Principle:** Family H (verify the real thing, not the abstraction: a plan's edit inventory
is a claim about the base commit it was authored against, not a spec to reproduce).

**Trigger:** executing a plan task whose edit inventory was enumerated against a recorded
authoring baseline, while the base branch has moved between plan authoring and execution.

**Required behavior:** Before the first planned replacement, recount the live inventory
(byte-exact search for the target pattern) and diff the target file against the recorded
authoring baseline. Apply only the occurrences still present; record the already-satisfied
ones as inventory drift in the task log. Never re-apply an edit whose post-state already
matches: a duplicate application either no-ops silently or corrupts the byte-exact span the
plan prescribed. Treat an occurrence count in the plan as of authoring time; the executable
spec is the live file.

**Why this matters:** An em-dash removal task inventoried six occurrences against its
authoring baseline; by execution, the base branch had already applied four of them. The
recount found exactly the two surviving occurrences, and the task landed with only those two
edits plus a drift note. Blind execution of the six-item list would have failed the task's
own byte-exact assertions on the four stale entries.

**See also:** Lesson 6 (the stale-base sibling for landing machinery).

## 10. Prove the Landing Base and the Completion Marks, Not the Diff Shape

**Principle:** Family H (verify the real thing, not the abstraction: a tree-identical gate
compares trees, never ancestries, and an archive rename moves bytes, never proof of work).

**Trigger:** landing a squash built from a run branch while the base branch may have moved
(peer sessions active), and archiving a plan whose executing session skipped the completion
ceremony.

**Required behavior:** Before any CAS ref move, assert the source tree's merge-base with the
base branch equals the base branch's current tip; a tree-identical check against the moved
ref passes vacuously on a stale base and the landing silently reverts every peer commit
(witnessed 2026-09-30: squash 2bcc562d reverted four peer landings, repaired by CAS delta
re-land 455ed9ec). An archived plan must carry its completion marks (checkboxes and a
review record binding the final bytes); an archive landing with unchecked task boxes and no
staged review record presents unverified work as done (witnessed twice 2026-09-30, landings
21178a3f and 66b91d23; backfilled a38ff7de after re-running each plan's Validation
Commands). Prevention items: docs/history/backlog/2026-09-30-execution-ceremony-prevention-witnesses.md.

**See also:** Lesson 6 (integrate the current default tip before building the squash);
Lesson 7 (re-derive inventories from live bytes at execution start).

## 11. Resolve a Disposition From Every Shape Its Machinery Writes

**Principle:** Family H (verify the real thing, not the abstraction: a disposition is a
state the lifecycle machinery writes in several shapes, and a probe keyed to one shape
classifies every other shape as open).

**Trigger:** sweeping a queue or registry for stale or undispositioned items when the
lifecycle's fold can be either an in-place status flip or a directory move into an
archive subdirectory.

**Required behavior:** Before classifying an item open, resolve every disposition shape
the machinery writes: the top-level file carrying a done or covered status line, the move
into an archive directory (completed/, rejected/), and a covering plan or log record.
Probe archive destinations by basename, not only the top-level path, and when a sweep
cuts entries, verify each cut against every shape first and print one receipt per cut.

**Why this matters:** a log-prune sweep's first pass classified every folded origin open
because it checked only top-level existence and status lines; origins moved into
completed/ by their executing sessions read as missing-and-open and the sweep cut nothing.
The corrected criterion (archive-directory membership counts as dispositioned) cut eight
genuinely landed entries; the naive criterion would have reported the whole registry
stale.

**See also:** Lesson 7 (re-derive the live inventory from disk at execution start);
Lesson 10 (prove the landing base and the completion marks).

## 19. Thread a Boundary's Entry-Time Resolved Override Into Every Helper It Calls

**Principle:** Family H (verify the real thing: an override's reach is the call chain
it actually travels, not the boundary signature that accepts it).

**Trigger:** a transition resolves a per-call dependency override at entry (a test
seam, an injection point), then delegates through helper layers before the dependency
is consulted.

**Rule:** pass the resolved value down as a parameter through every layer; a helper
that re-reads the instance default compiles green, passes the default-path tests, and
silently ignores the override one link deep. Prove the reach with a two-sided witness:
make the constructor's dependency refuse every call, make the per-call override
accept, and assert the acceptance governs end to end.

**Why:** witnessed 2026-10-09: the startup reconciliation's digest route resolved a
per-call commit lookup at entry, but a link verifier two layers down still consulted
the constructor's lookup, so a refusing default blocked only one link of the chain;
the gap took a tri-lens review to surface.

## 20. Rewind Every Queued Side Effect in a Between-Runs Fixture, Not Only the Records

**Principle:** Family H (a fixture simulating "another run happened" models the real
persisting surface, or the next boundary adopts the leftover).

**Trigger:** a test drives two runtime generations in one process (done flow, then a
reconciliation or claim against the seeded after-state) and the second boundary
refuses, adopts, or observes bytes that moved.

**Rule:** enumerate every durable side effect the inter-run boundaries write (a
prepared handoff intent awaiting the next claim, a persisted stamp, a generation bump)
and unwind all of them in the fixture's between-runs step; rebuilding the manifest
records alone leaves the queue state live, so a plain claim adopts the stale intent.
Take byte snapshots from the already-held driver/adapter instead of constructing a
second one, whose construction persists its own stamp.

**Why:** witnessed 2026-10-09: three of four green-iteration failures in one task
were fixture realism gaps of this class (an adopted handoff intent, a stamp persisted
by a second driver construction, a scope token attached at launch not claim), each
indistinguishable from a production defect until the fixture was rewound.

## 21. A Mandated Durable Record Owes a Mandated Landing Path

**Principle:** Family H (a workflow that orders an artifact into existence also owns the
artifact's commit; a landing that stages only pre-declared paths strands the run's own
output).

**Trigger:** a gated workflow requires filing durable records (backlog rows, review
records, receipts) mid-run, and the run later closes through a bounded transition that
authorizes only pre-declared archive paths, or through a recovery landing composed after
the deadlock.

**Rule:** every artifact a workflow's contract mandates must have a mandated commit
route: either the run commits it before its terminal boundary, or the bounded
transition's authorized path set includes the run's own filings, or the run records a
tracked landing path. A recovery landing must reconcile the run's recorded filings
against `git status --short` so an untracked owned filing fails closeout instead of
becoming orphan dirt discovered only by a later provenance investigation.

**Why:** witnessed 2026-10-10: a plan run whose archive commit was gate-refused landed
through a targeted recovery that staged only plan files; the six backlog rows the run
had filed during execution and review stayed untracked with no owner until a
provenance investigation attributed them. Filed as backlog row
`docs/history/backlog/2026-10-10-execute-plan-run-filed-backlog-rows-stranded.md`.

## 24. A Standing Automation's Prompt Is Its Identity; Do Not Share the Parent's Recognition Span

**Principle:** Family H (the workflow that orders a record into existence owns
that record's identity distinctness from every recognition span the machinery
matches).

**Trigger:** arming or restoring a recurring cadence automation in a repository
whose loop recognizes its own records by prompt-span shape (an opening line plus
a repository-root containment).

**Rule:** word a standing cadence's payload so it neither begins with the loop
template's opening line nor lacks its lane's classification marker: a
scheduler-shaped prompt beside the armed parent is exactly the extra ENABLED
span match a duplicate-parent tripwire flags (and its human-clear deletes), and
a fired marker-less record inside the listing's freshness window classifies as a
both-lane occupant. A distinct opening line plus the lane's child marker keeps
the record invisible to the parent tripwire and an occupant of only its own lane.

**Why:** witnessed 2026-10-10: a 05:49 authoring cadence disappeared four times
in as many days while armed with a scheduler-shaped payload; the fifth
restoration used a non-span-matching, marker-carrying wording, with the tripwire
hypothesis recorded as the first lead if the record disappears again.

**See also:** Lesson 23 (route the protocol home before its dependents).

## 25. A Test Harness Main Block Belongs at File End; Classes After It Never Run

**Principle:** Family H (the workflow that appends test classes to a shared
runtime file owns the file's execution-order integrity, not only its syntax).

**Trigger:** appending a new test class to an existing test module that may
already carry an `if __name__ == "__main__": unittest.main()` block somewhere
mid-file.

**Rule:** before adding a test class to a shared test module, locate the main
block; it must sit after the last class definition, and an append must re-check
that invariant afterwards (an append lands textually after the block,
re-orphaning every class defined before the append). A "NO TESTS RAN" or a
suspiciously small collected-test count under direct execution is the symptom;
a green suite that silently excludes the new class is the danger.

**Why:** witnessed 2026-10-10: a plan task's new test class was verified green,
then discovered dead under direct execution because a mid-file main block
predated it; the fix (moving the block to file end) was itself re-broken by the
next append and had to be moved again.

Companion discipline: verify a new test actually collects (the runner's own
test listing), not only that the file executes.

## 33. Index-Only Deletions Silently Re-Sync From the Working Tree

`git update-index --remove <path>` is a no-op when the path still exists in
the working tree: instead of removing the entry, the command re-syncs it from
the file on disk. An index-composition flow (temp index, `write-tree`,
`commit-tree`) that "removes" paths this way commits those paths untouched,
and the landing silently loses every deletion it announces.

Rule: in any index-composition flow, remove tracked paths with
`git update-index --force-remove <path>` (or delete the working-tree file
first), and verify the composed tree before committing it: the temp-index
diff against the base tip must show exactly the announced deletions. A
landing whose announced deletions are absent from the composed tree is a
defect, not a success.

**Principle:** Family H (the workflow that composes a tree into existence
owns verifying the composed bytes, not the intent it issued).

**Why:** witnessed 2026-10-11 (playbook repo): a merge-locked plan landing
built with temp-index plumbing carried only the added plan file; its three
announced backlog-row deletions never staged because `--remove` re-synced
the entries from the working tree, and the gap surfaced only in the
post-landing commit census; a second lock-hold repaired the landing with
`--force-remove` (100 deletions).


## 41. A Runtime's Own Lifecycle Is Investigable Only From That Runtime

A plan whose subject is another agent runtime's internal behavior (its
teardown, its session lifecycle, its resource handling) cannot be root-caused
from a foreign harness: the foreign session sees only the subject's on-disk
residue, so it can hypothesize about the mechanism but never observe it. The
symptom-level fix a foreign session authors (a sweep that cleans the residue)
treats the wound, not the cause, and the root-cause question survives every
landing of the symptom fix.

Rule: at queue intake, classify the entry's main idea before claiming it.
When that idea is another runtime's own lifecycle, do not author the plan in
this harness; hand off instead: restate the main idea as the root cause on the
queue entry and lift the freeze, write an evidence dossier holding everything
the foreign investigation established, and demote the foreign-authored
symptom fix to a backstop arm that revives only after the root cause lands.

**Principle:** Family H (verify the real thing, not the abstraction: the
producing runtime's own lifecycle is observable only from that runtime;
on-disk residue is an abstraction of the failure, never the mechanism).

**Why:** witnessed 2026-10-13 (playbook repo): a worktree-residue sweep plan
reached round 2 in this harness before the operator redirected it; the
residue's producing teardown was observable only from a session of the runtime
that leaves it, that runtime's binary carried no greppable marker string, and
the receiving runtime's author session had its worktree open within minutes of
the handoff.

## 44. A Machine Receipt Lives Where Its Auditor Parses

A removal that a mechanical audit validates needs its receipt in the grammar
and surface the auditor's parser actually reads. The prompt-log prune audit
reads its receipt ledger from content lines inside the rolling log itself
(`PLAN-PROMPTS-PRUNE: <slug> -> <witness>`), while its commit-message scan is
a different, stricter surface with its own anchored shape. A receipt written
only into the landing commit's message is invisible to the ledger scan: the
audit flags the entry REMOVED-WITHOUT-WITNESS and the removal reads as
uncovered even though the witness exists one surface away.

Rule: before satisfying any receipt, ledger, or provenance requirement, derive
the required location and line grammar from the auditor's parser (read the
checker first), write the receipt there in the same change as the removal, and
re-run the audit before landing; a receipt in an adjacent surface the checker
does not parse (a commit message, session notes, a sibling log) reads as
absent.

**Principle:** Family H (the consumer of a record is its parser; provenance
is written to be read by the check that enforces it).

**Why:** the dated witness narratives (2026-10-14 through 2026-11-04, four witnesses) moved to docs/history/lessons-narratives.md Lesson #44 (receipt-surface refusal witnesses). Kept arm statements: "Siblings: #11, #21." "The receipt-writing duty stays this lesson's rule; the routing gap that let the flags accumulate is lesson 349." "The miss recurs when the receipt is drafted from recipe memory instead of the checker read the rule requires; the checker read is the step that keeps being skipped." "The audit reads committed ranges: run it after the rider commit, with --base at the pre-rider commit; an audit over an uncommitted prune proves nothing."

## 45. A Boundary's Live Root Is Its Checkout Match, Not Its Holder Process

**Principle:** Family H (verify the real thing, not the abstraction: "live root"
classifies where the record's repo_root resolves, not whether the process that
wrote the record still exists).

**Trigger:** adjudicating an interrupted closeout boundary whose recorded
holder pid is dead, choosing among the recovery subcommands the refusal names.

**Rule:** select the interrupted-run remedy from the record's root state, never
from holder liveness: a manifest whose recorded repo_root matches the current
repository is a live root even when its holder pid is gone, and the remedies
are recover-manifest (verify the landed work against git, then close),
write-manifest --adopt, or finalize-manifest; disposition-manifest is only for
a record whose root no longer resolves. Before recovering, prove the run's work
landed: its landing commit reachable from the base branch carrying the owned
paths is the witness.

**Why:** witnessed 2026-10-14: a peer session's run manifest sat unfinalized
with a dead holder pid while its work was already landed by its own landing
commit on main; disposition-manifest refused because the recorded repo_root
matched the repository (a live root), and recover-manifest verified the landed
commit and closed the boundary in one step.

**Why (second witness, with the note-backed composition rule):** witnessed
2026-11-04: a dead-root manifest (its recorded repo_root was a removed worktree)
was closed with disposition-manifest, and the deliverables witness first refused
on the run's gitignored review sidecars, which resolve through no HEAD-based arm
because the reviews home is never tracked. The note-backed arm saves an
owned_paths entry only when the note CONTAINS the recorded path verbatim (a
substring test, not a keyword match), and the witness reports only the first
missing entry, so a prose note that describes the fate without naming each path
refuses again one path at a time; the pass named all five sidecar paths verbatim
beside their on-disk home attestation. When composing the note, enumerate the
manifest's owned_paths against the witness arms first, then name every unlanded
one in the note in a single attempt.

**See also:** Lesson 11 (resolve a disposition from every shape its machinery
writes); Lesson 44 (a machine receipt lives where its auditor parses).

## 46. A Guard's Evidence Home Resolves Under the Root the Guard Is Invoked With

**Principle:** Family H (verify the real thing, not the abstraction: an
evidence-lookup gate reads the homes its own invocation root resolves, not the
primary checkout's homes).

**Trigger:** satisfying a named-evidence refusal (an exec-review record for an
archived plan) during a landing that runs from an ad-hoc worktree.

**Rule:** when a gate resolves evidence paths under its `--repo`-style root, an
evidence record written only into the primary checkout's home does not satisfy
the gate invoked from a run worktree: copy the record (and its sidecar) into
the worktree's own home before retrying, and keep the primary-home copy for
the durable corpus. Diagnose the mismatch by reading the guard's lookup
function, not by re-adding the record to the same home that already failed.

**Why:** witnessed 2026-10-13/14 (playbook repo): the plans-egress refusal
"missing evidence leg: exec-review record" persisted after the record was
written into the primary reviews home, because `find_evidence_record` reads
the reviews home under the root the guard was invoked with (the run
worktree); copying both files into the worktree's `.ai-playbook/reviews/`
cleared the refusal on the first retry.

**Extension (2026-10-24 witness, takeover landing):** the digest the egress gate
wants is the completed/ twin's bytes as they stand in the landing commit, so a
`## Disposition of migrated backlog items` fold appended at archive time changes
it: compute the exec receipt's `Egress plan bytes sha256` after the archive
commit, and take the expected value from the refusal line, which prints the
digest it computed.

**Extension (2026-11-12 witness, land-worktree execution landing):** the invocation
root flips with the landing mode: `land-worktree` runs from the primary checkout, so
the guard resolves the primary reviews home and a pointer record written only into
the run worktree's gitignored reviews home is invisible - the landing refuses on an
unused `--ack-egress` instead of a missing-evidence leg. Migrate the record to the
primary home before `land-worktree`, then omit the ack (satisfied evidence makes a
supplied ack an unused-ack refusal).

**See also:** Lesson 44 (a machine receipt lives where its auditor parses);
Lesson 45 (a boundary's live root is its checkout match).

## 53. Discover Integration Capabilities Before Declaring an Operation Missing

**Principle:** Family H (verify the real thing, not the abstraction: an initial
tool list is only one view of a connected integration's supported operations).

**Shape trigger:** A connected integration appears to lack a required action
because no standalone operation is visible in its initial inventory.

**General form:** Before declaring an operation unavailable, inspect the
integration's supported capability-discovery surface and identify any mediated
flow it exposes. Probe that supported path end to end with its returned inputs
and identifiers. Do not substitute an unapproved credentialed request or
conclude that the capability is absent from one incomplete list.

**Why this matters:** A publishing workflow was about to stop because its
initial action list showed no attachment upload. Capability discovery exposed
an integration-managed upload path, which returned the identifiers needed to
embed and verify the image.

**Additional witness:** A maintenance session relied on a scheduler-state timestamp for its handoff because its tool inventory lacked an automation listing. The task index later confirmed that the recurring job was enabled and gave its next fire. That read established coverage without establishing the ability to create a retry.

**See also:** User-level lesson UL#315 (probe interface surfaces before
declaring a capability inaccessible); `agents/skills/confluence-page-sync/SKILL.md`.

## 58. Reproduce the Live Failure Shape Before Re-Keying a Spec

**Principle:** Family H (verify the real thing, not the abstraction: a
revised threat model is only as good as the reproduced mechanism it is
keyed to).

**Trigger:** review refuses a plan's topology (its Why, fixtures, or
validation criteria keyed to a failure shape), and the fold must
re-key the spec onto a corrected one.

**Rule:** do not re-key from the finding's wording alone. Reproduce the
live failure end-to-end with probes, name the exact stage or gate that
actually fires, and re-anchor the Why, the fixtures, and the evaluation
criteria onto that observed mechanism. A fixture that dies at a
different gate than the spec cites refutes the topology, not the
reviewer; shipping it fences the wrong component.

**Why:** witnessed 2026-10-16 (playbook repo): a closeout-guard plan's
refusal fixture failed two stages before its cited guard, and its Why
assumed a retired closeout shape; live probes showed the only reachable
swallow path resolved a foreign staged set at a later stage, and the v3
re-key moved the fixture and the cited line onto that observed path
before certification passed. Recurred 2026-10-17: a review fold prescribed
a permutation fixture that was never run against the live gate; the
classifier's diff alignment turned the prescribed two-line shape into a
mixed-restoration hunk no correct implementation could fail, and the re-key
held only after the replacement fixture was measured against the live
classifier.

**See also:** #36 (measure the full gate's private dimensions before
round one).


## 62. Re-Derive a Script's Flag Grammar at Invocation, Not from Memory

**Rule:** before a precision-critical helper invocation, read the script's
usage text and take every flag and positional from it; a remembered grammar
(`--head <rev>`) the script never had is refused loudly (`unrecognized
arguments`), and a commit-ish passed in a path position is refused as a
missing file (`prompt log not found`). Capture the script's own exit code
directly; `$?` after a pipeline is the last command's.

**Principle:** Family H (verify the real thing, not the abstraction: the
usage text is the contract; memory of a sibling tool's grammar is not).

**Trigger:** invoking a repo maintenance script (for example
`check_prompt_log_origins.py --prune-audit`) whose siblings share flag
vocabulary.

**Why:** witnessed 2026-10-16 (playbook repo): a prune-audit run passed the
landing commit as `--head` and then as the positional, refused both times,
and the first retry read `$?` after a `tail` pipe and took the wrong exit
code; the `--base <merge-base> <log-path>` form from the usage text passed
on the first correct invocation.

**Why (second witness):** witnessed 2026-10-27 (playbook repo): reading a lock gateway's argument shape by invoking an acquire subcommand directly acquired the merge lock as a side effect (`done-lock.sh merge-wait-acquire` with no arguments takes the lock and prints its exports immediately, because the acquire forms' stdout is export-only and their usage is not what they print); the usage text lives in the metadata-exempt no-argument invocation, and the accidental acquire was released at once with its exported token. Never probe a mutating subcommand to read its grammar.

**See also:** #15 (re-derive a memorized procedure's owning file at
execution time); #60 (a dispatch text's coverage claim is not evidence
about the disk).

## 85. Release Claims Match the Direction of Change

**Principle:** Family H (verify the real effect, not an inferred label: a summary follows the source changes' direction, not the repository's reputation).

**Trigger:** writing a release summary from grouped commits, especially when controls or workflows are removed or simplified.

**Rule:** Check the overall claim and every bullet against the source diff. Describe additions, removals, and simplifications accurately; call a release "hardening" only when changes add or strengthen controls. Do not infer direction from the project's purpose or safety vocabulary.

**Why:** During a release, the initial summary called broad workflow changes "hardening" even though the published commits removed guardrails and blockers. The operator corrected the label; the source diff supported a neutral description of clearer workflows and less repeated work.

**See also:** #25 (verify the real effect, not the abstraction: the grouped source diff is evidence for a release claim).

## 89. Re-Run the Origin's Own Probe Before Authoring Its Fix

**Principle:** Family H (verify the real thing, not the record of it: an evidence section records when its witness was taken, not whether the defect still holds).

**Trigger:** authoring a plan, or scoping any fix, from a backlog row or log entry whose Evidence section describes a reproduced blocker.

**Rule:** Before drafting, re-run the origin's own probe against the current tip: the scan, command, or check that produced the witnessed failure. A green or empty result is a scope-changing discovery: the disposition becomes close-as-covered, naming the commit that landed the fix, not a plan. The entry's keep-open condition (a chosen contract and a discriminating witness landed) may already be satisfied, and the cheaper catch matters: a full authoring cycle plus review panel spent on a stale premise is the wasted cost.

**Why:** witnessed 2026-10-18 (playbook repo): a release-privacy cleanup was authored from an entry whose blocker evidence was three hours old; the covering redaction had landed in between, and the affected set re-derived empty only at the r1 five-worker review: four workers independently measured the scan green on the current tip. The round folded into a closure landing instead of a plan.

**See also:** #58 (reproduce the live failure shape before re-keying a spec), #85 (claims follow the source changes' direction).

## 93. Resolve a Landing Conflict by Union of Intents

A merge or rebase inside a landing critical section resolves each conflict
block by union of the two sides' intents, never by taking one side of the
hunk: a side-pick silently drops the other side's intent. A branch-side pick
reverts a peer's landed lines; a base-side pick resurrects hunks the branch
removed, so the landing carries a removal it claims but did not perform.

Rule: keep each side's stated intent (a branch removal stays removed, a base
addition stays added; overlapping edits merge line-by-line keeping foreign
lines). Then re-verify every destructive intent on the post-merge tree: the
duty's scope is any merge or rebase whose result feeds the landing's gates,
whether composed before lock acquisition or inside the critical section, and
its timing is always before the landing gates next run - re-grep each pruned
heading or removed span absent, and re-run the landing's receipt audits
against the post-merge bytes (the audit's receipt-without-removal warning
class is the mechanical backstop on that re-run).

**Principle:** Family H (verify the real tree after a conflict resolution,
not the resolution's intended shape; the merged bytes are the record).

**Why:** witnessed 2026-10-18 (playbook repo): a stale-base re-land merged
main under the held merge lock, the conflict juxtaposed the branch's pruned
dispatch entry against main's new entry in the same region, the resolution
took main's side, and the pruned entry returned with its Frozen line; the
landing carried only the +1 prune receipt and the removal completed as a
post-landing repair commit. A post-merge re-grep of the pruned heading would
have caught it inside the lock for one command.

Mirror witness 2026-10-09 (playbook repo): a branch-side pick inside a kept
shared file reverted a peer's landed line, caught only by a manual
post-rebase diff; the landing-text fix routes through
docs/history/plans/completed/2026-10-18-landing-conflict-intent-union.md.

Extension witness 2026-10-31 (playbook repo, an execution run's pre-landing
rebase): a conflict resolved by a line-range deletion (`del lines[18:24]`)
that spanned the markers AND the merged content line between them silently
dropped the run's entire merged paragraph (the file shrank ~1% below the
base size); the post-rebase clause-presence grep plus a byte-size readback
against the base caught it before staging, and the paragraph was re-spliced
from the base's bytes. A marker-only scan cannot catch this class - the
markers are gone; the re-verify must assert the merged side's own clause is
present (grep a distinctive phrase from the content line) and the resolved
file's size sits within the expected union delta, per the diff-stat
readback arm of the conflict-extraction lesson.

**See also:** #6 (the merge-and-re-land flow whose "resolve conflicts
faithfully" clause this lesson pins down); #44 (the receipt surface the
repair had to satisfy).

## 94. Script a Structural Move From and Against Current Bytes

**Principle:** Family H (verify the real thing: a scripted restructure's document model is an abstraction; both its regions and its result must be derived from and checked against the current bytes).

**Trigger:** a review fold or correction that restructures a structured document (moving a section, reordering checklist items, folding one block into another) via a scripted splice whose source and destination regions were worked out from an earlier read or from a summary of the file.

**Rule:** derive the move's source and destination from a fresh read of the current bytes immediately before scripting, and pin every region with an exact-match assertion. After the mutation, assert the membership invariants an anchor check cannot see: per-section item counts match the pre-mutation inventory, each per-section anchor (a task's `Files:` list, a section heading) occurs exactly as many times as intended, and the origin region holds what the move intends it to hold. Anchor uniqueness and output-size signature (#51) pass on well-formed misplacement; only membership checks catch content that landed in the wrong section.

**Why:** witnessed 2026-10-18 (playbook repo): during one plan's certification folds, three scripted restructures ran with valid anchors and plausible sizes while wrong. A reorder dropped 10 checklist items; a splice nested one task's body inside a sibling task (duplicate `Files:` block); a relocation authored against a misread premise left a drifted task copy inside the plan's review-scope section. The plan's own structural gates caught the first two; the next review round caught the third. Each recovery was a full-file rewrite from a fresh read plus a re-run script carrying exact-match assertions.

**See also:** #51 (anchor uniqueness and size signature), #88 (re-derive prepared spans after a branch switch), #64 (never probe pin mutations with sed).

## 95. Report Workflow State as Gates Passed, Not Artifact Existence

**Principle:** Family H (verify the real thing: what a staged workflow reports is the state of its stage contract, of which the artifact is only one input).

**Trigger:** a status report or completion claim for a multi-stage skill run (authoring, review, execution) where the artifact exists but later stages (validation, review, certification) have not run, or an operator question asking whether a workflow was followed or finished.

**Rule:** when reporting a staged workflow's status, name each stage of the owning skill's contract and mark it executed or pending; never let "the artifact is written" stand in for "the workflow is done". Treat an operator's "is it finished / did you follow the skill" as an audit prompt: re-derive the stage state from the gates actually run (readiness output, certification records, commits), answer stage by stage, and if a mandatory stage was skipped, say so before anything else.

**Why:** witnessed 2026-10-18 (playbook repo): a plan was reported ready for handoff after drafting while the plans skill's review-and-certification phases had not run. The operator had to ask twice ("did you follow the plans skill and did the review?") before the skipped review surfaced, and the plan only then reached its certified state through five review rounds.

**See also:** #77 (a claim file is not evidence of a live session), #78 (prove landedness from witnesses, not metrics), #16 (a stop order suspends the named stage, not finished stages' bookkeeping: the stop-scope sibling of this reporting rule).

## 113. Wire the Guard to the Channel Where the Verdict Rides

**Principle:** Family H (verify the real thing, not the abstraction: the verdict itself, not a command's success).

**Trigger:** composing an `&&` / `if` guard over a probe command, when the probe is known to speak through output rather than exit status.

**Rule:** an exit-status guard only gates when the verdict rides the exit channel; some verdict-bearing tools exit 0 unconditionally and report only on stdout, so a guard over them fires identically on clean and dirty input. Before trusting such a guard, check which channel carries the verdict: `grep -q`-style checkers carry it in the exit status; listers and dedupers (`uniq -d` among them) carry it in stdout. When the verdict is stdout, test the output explicitly (`[ -n "$(cmd)" ]` or a verdict-carrying consumer) and let that test be the guard.

**Why:** witnessed 2026-10-19 (playbook repo): a duplicate-check over a registry's item list used `uniq -d && echo "DUP FOUND"`, which exited 0 on every run; the alarm was reported as a false positive and the corrected duplicate count came from counting the stdout, which was zero. See also #38 (the composition-masking sibling: the verdict exists in the exit channel and is lost in a pipeline tail; here it never enters that channel).

## 114. A Failed Lookup Is First Evidence About the Lookup String

**Principle:** Family H (verify the real thing, not the abstraction: the identifier's source bytes, not the recollection of them).

**Trigger:** any existence or lookup probe over a path or identifier transcribed by hand from an earlier tool output, before reporting the target as missing.

**Rule:** a failed lookup over a hand-copied identifier fails in two distinct worlds: the target is absent, or the transcription dropped or altered a component. Re-copy the identifier verbatim from the listing that produced it (or re-run that listing and match) before concluding the target is missing; when the identifier is quoted from conversation memory instead of a fresh read, the re-derive-from-disk rule applies first. Consume a negative lookup result only after the probe's input is verified against its source.

**Why:** witnessed 2026-10-19 (playbook repo): an ad-hoc worktree was briefly concluded missing because its absolute path was retyped with the repo-root components dropped between the listing and the probe; the verbatim re-copy against the same worktree listing restored the target on the first try and every follow-up check passed against the real path. See also #42 (a contradictory probe result indicts what the probe read; this extends the indictment to what the probe was handed).

## 115. Registrations Above Their Helper's Definition Never Run

**Principle:** Family H (verify the real thing, not the abstraction: the registration executed, not the file edited).

**Trigger:** adding check registrations (pin-style or check-style calls) to a script whose registration helper is defined partway down the file.

**Rule:** place a registration only after the line where its helper is defined; a call above it runs nothing while the shell still prints a tolerated "command not found" naming the helper, so the check is inert and the suite looks green. Before inserting, locate the definition (`grep -n` the helper name); when a new check "passes" without ever exercising anything, suspect this first. See also #25 (the same silent-dead-shape in test modules: classes appended after the main guard never collect).

**Why:** witnessed 2026-10-19 (playbook repo): two pins registered above the pins suite's `pin()` definition executed nothing; the suite printed `pin: command not found` on every run and still passed, and the intended RED state did not fire until the registrations were relocated into the pins region.

## 116. A Strict Read Wired Beside a Lenient Accessor Keeps the Lenient Channel Live

**Principle:** Family H (verify the real thing, not the abstraction: the value the handler consumes, not the strict call it makes).

**Trigger:** introducing a strict (fail-closed) reader to replace a fail-open accessor in a module with existing consumers.

**Rule:** after wiring a strict reader, grep the module for remaining call sites of the old accessor; every consumer must iterate the strict call's return value, because a strict call whose result is discarded leaves the fail-open path as the operative channel and the failure mode the reader was added to prevent survives the migration untouched.

**Why:** witnessed 2026-10-19 (playbook repo, execution review r1): a ledger handler called the new lock-held strict read but iterated the old fail-open order list, so malformed entries still flowed into the handler; the fix iterated the strict read's return. The blocking finding came from review, not from the change's own tests.

## 117. A Dispatch Layer That Normalizes Names Silences Full-Name Matchers

**Principle:** Family H (verify the real thing, not the abstraction: the name as dispatched, not the name as declared).

**Trigger:** adding a handler branch to a dispatcher that rewrites operation names before routing (stripping a prefix, lowercasing, aliasing).

**Rule:** a matcher keyed on the un-normalized name never fires under such a dispatcher, and the symptom is a silently unmatched operation, not an error. Match the normalized form, or both spellings when callers legitimately use either, and exercise the branch through the dispatcher's own entry path (CLI or payload), not by calling the handler directly.

**Why:** witnessed 2026-10-19 (playbook repo): the plan-execution runtime strips a `clocked-order-` prefix from operation names before dispatch, so a new handler branch keyed on the full operation name would never fire; the branch matched both spellings and the CLI-path test exercised the stripped form the dispatcher actually delivers.

## 118. A Short-Circuit Matcher in a Pipefeed Kills the Producer Under pipefail

**Principle:** Family H (verify the real thing, not the abstraction: the pipeline's verdict, not a member's early exit).

**Trigger:** writing `producer | grep -q pattern` (or any `-q` matcher that exits on first hit) inside a script running `set -o pipefail`, before treating pipeline failure as a miss.

**Rule:** a first-hit matcher closes the read end as soon as it matches, so a long producer can die on SIGPIPE (exit 141); with `pipefail` the pipeline then reports failure on a successful match, and a membership check reads a hit as a miss (a guard then refuses something that satisfies it). Feed a matched consumer from a captured value instead: capture the producer's full output into a variable or file, then run the matcher on the capture with an `if`/`case`, so no live pipe connects a SIGPIPE-able producer to an early-exiting consumer.

**Why:** witnessed 2026-10-19 (playbook repo): a release-recovery precondition piped `git rev-list --first-parent` into `grep -q` to prove the base commit was first-parent-reachable; grep matched early, rev-list died with 141, `pipefail` surfaced it as a miss, and the recovery was spuriously refused with a "not first-parent" message. The capture-then-case rewrite never reproduced it. See also #38 (the sibling where the verdict exists in the exit channel but is lost in the pipeline tail; here the verdict enters the channel and the producer's death fakes a miss) and #113 (a verdict that never enters the exit channel at all).

## 119. A Range Enumeration Cannot Be Trusted to Exclude Its Own Anchor

**Principle:** Family H (verify the real thing, not the abstraction: the enumerated set, not the range expression's promised semantics).

**Trigger:** enumerating commits with a range (`base..tip`, first-parent tiling, chained exclusions) and then slicing, counting, or rewriting the result on the assumption the lower anchor is absent.

**Rule:** after enumerating a range for a positional operation, filter the anchor commit explicitly and derive every count and index from the filtered set; the range operator's exclusion of the lower bound is a convention of some invocation shapes, not an invariant of the output, and an unfiltered anchor shifts every position, count, and rewrite seed built on the list. A cheap assertion (anchor not a member of the filtered set) converts the silent shift into a loud refusal.

**Why:** witnessed 2026-10-19 (playbook repo): the release-recovery rewrite enumerated the recoverable tail with a first-parent walk and the lower base commit appeared among the members in one invocation shape; seeding the rewrite's predecessor pointer from the selected base then had to be paired with an explicit filter of the base and a `range_count` derived from the filtered array, and the tests pinned the count against a fixture where the merge and notes commits sat at different first-parent depths. See also #105 (measure by probing members, never by derivation).

## 120. Count the Escape Layers When a Script Generates Shell Text

**Principle:** Family H (verify the real thing, not the abstraction: the bytes the generated file carries, not the source line that produced them).

**Trigger:** a generator script emits shell code containing runtime-expansion literals (`$0`, `"$@"`, `$(...)`) that must evaluate only when the generated file runs.

**Rule:** decide, per token, whether the generator should expand it now (single `\`) or emit it inert for the consumer (double the backslash: the generator source writes `\\$0` so the file carries `\$0`); a miscount produces either a literal backslash plus an expansion in the generated file or an empty expansion at generation time. After generating, read the emitted bytes (or run the generated file's syntax check) before executing it, and fix the generator, never the generated artifact by hand.

**Why:** witnessed 2026-10-19 (playbook repo): a release push-script generator emitted its self-delete trap twice with a doubled backslash, so the persisted script carried a literal `\` before an expanding `$0`; both the ordinary trap line and the recovery cleanup trap were corrected in the generator with the single-escape form and verified by reading the emitted bytes, not by trusting the source line. See also #108 (a digest from a fallback output: the same verify-the-emitted-bytes discipline).

## 121. A Directory-Contract Helper Fails a File Operand Silently

**Principle:** Family H (verify the real thing, not the abstraction: the operand the helper actually accepts, not the one the caller holds).

**Trigger:** passing a file path to a helper whose contract is a directory (`git -C <path>`, a chdir-based probe, a root resolver) and treating the failure result as "not derivable" rather than "wrong operand shape".

**Rule:** a directory-contract helper fails a file operand (`git -C <file> rev-parse` exits 128 with "not a directory"), so a caller holding a file path passes `path.parent` and the wrapped failure surfaces as an ordinary None/empty result - the caller then silently degrades to its no-value fallback while the real cause is the operand shape. Before wiring a resolver into a new caller, check the operand contract at the helper, and make a None result distinguishable (or assert the input kind) when the fallback changes behavior downstream.

**Why:** witnessed 2026-10-19 (playbook repo, execution run): the plan-identity derivation passed the plan file to a `repository_root` helper that shells `git -C <path> rev-parse --show-toplevel`; every derivation returned None, the identity diagnostics never fired, and seven new tests failed before the parent-directory fix. See also #42 (a contradictory probe result indicts what the probe read; here the probe was handed a file where it required a directory) and #114 (a failed lookup is first evidence about the lookup string).

## 124. Stamp a Record From the Operation's Own Clock, Never a Carried One

**Principle:** Family H (verify the real thing, not the abstraction: the timestamp that names this write, not one inherited from context).

**Trigger:** writing any dated field (Filed, Updated, section stamps, heartbeat lines) in a session that spans resumes, superseded turns, or quoted context.

**Rule:** a record's timestamp is derived from the current operation's clock at write time. A date quoted from an earlier turn's output, a carried variable, or a superseded turn's context lands as a wrong stamp that reads as the record's truth until a corrective pass finds it. When the only visible clock is a superseded turn's output, re-read the current time before writing the stamp; when auditing a landed stamp, cross-check it against the date of the commit that carried it, which is ground truth.

**Why:** witnessed 2026-10-19 (playbook repo): a resumed session landed its resume-state section with the correct content but a section stamp two days stale, inherited from a superseded same-session turn's clock; the repair was a follow-up citation-only corrective commit whose message names the mechanism (e418023c2). Re-witnessed 2026-10-19 (same repo, hours after this lesson landed): a backlog row's Filed header and its commit message carried the operator-direction date quoted from an earlier conversation turn's context instead of the write-time date; the misstamp was removed with the row itself when the row was deleted as superseded (517c4e4d7). Re-witnessed 2026-10-19 (same repo, execution lane): an implement worker stamped both of its pins re-aim provenance comments with the plan slug's filename date instead of the write-time date; the Step 1.2b intermediate review caught it and the fix folded before the task 1 boundary commit of the skill-monolith-module-extraction execution run (2026-10-19).

**See also:** #533, #545 (witness copies).

## 126. Verify a Folded Artifact by Running the Committed Bytes, Not a Transcription

**Principle:** Family H (verify the real thing, not the abstraction: the bytes as committed, not a hand-typed equivalent of them).

**Trigger:** any fold or edit whose new machinery (a command block, loop, gate, or witness) claims a mechanical property, before citing the fold-time verification as evidence.

**Rule:** two failure shapes hide behind a passing fold-time check. First, the edit itself can silently no-op: a string substitution that matches nothing succeeds as a no-op, so assert the replacement changed the bytes. Second, the verification can run a hand-typed equivalent instead of the artifact's committed bytes, and the transcription drifts exactly where the fix was. Extract the artifact from the committed (or staged) file and run those exact bytes. Companion signature: a locator-class witness whose dry run classifies everything as the benign arm is reporting the tool's brokenness, not the tree's cleanliness; near-total benign classification means investigate the tool before believing the tree.

**Why:** witnessed 2026-10-19 (playbook repo): a review-record fold's quote-strip fix no-op'd through a substitution-escaping mismatch while the fold-time dry run executed a hand-typed loop that passed; the next round's panel isolated the defect in minutes, and the recorded "zero misses" was the vacuity signature rather than coverage. See also #114 (indict the transcription first; this extends the indictment to the verification's input bytes) and the fold-commit-staged-record precondition (the record-staging half of the same fold discipline).

## 127. Probe the Live Boundary Before Riding a Recorded Reset

**Principle:** Family H (verify the real thing: the boundary's live state, not the same runtime's recorded claim about it).

**Trigger:** any pause posture that schedules resumption at a recorded timestamp (a quota reset, a lock expiry, a rate-limit window) when the blocked operation is cheaply probeable.

**Rule:** the recorded reset time is a claim by the runtime that refused the operation, not a measurement of the boundary. Before letting a timed resume carrier fire at the recorded time, run one cheap probe of the refused operation itself: a clean probe lifts the pause immediately (the pause's own carrier is deleted by its owner as the duplicate-in-waiting it has become, and the pause record gains a resolution line), a refused probe leaves the carrier standing unchanged. The discharge duty binds the pausing session itself, not just a later touching session: a session that resumes its own run manually after an early wall lift without discharging the resume carrier it armed fires that carrier into the now-live run, and the armed payload's session races the origin session over the same claim, worktree, and landing (witnessed 2026-10-31: a quota-paused exec run armed a 110-minute resume carrier, the origin session probed the wall open and resumed in-session, and the carrier fired mid-run; the collision resolved only because the origin session re-observed instead of racing and let the carrier-born session complete the landing; the run's own staged state was briefly double-written).

**Why:** witnessed twice in this repo's runtime (2026-10-17 and 2026-10-19): two usage-wall pauses idled their lanes toward the recorded reset, and a one-call probe ran clean about two hours early both times; the nominal-reset posture cost the idle hours and armed a second carrier over the live lane. Routed as the probe-first arm (the usage-wall-probe-before-timed-resume entry) with this lesson as the witness. Third witness 2026-10-20: a scheduler turn paused at 92 percent with the reset recorded for 16:39 and armed a 16:45 resume carrier; a probe at 13:44 read 1 percent with the live reset re-keyed to 18:37, so the recorded reset was replaced, not merely lifted early, and the carrier idled the lane about three hours. Fourth witness 2026-10-20: an execution run's probes read 63 and then 88 percent used against a reset recorded for 18:37 that evening with 165 minutes claimed remaining, and twenty-eight minutes after the second reading the window had already rolled over to 10 percent used with the reset re-keyed to 21:01, so a freshly reported reset was false within the half hour. Fifth witness 2026-11-01: an automation-born turn resumed from a context compaction held a planned resume carrier keyed to a 97-percent reading with the reset recorded for 18:47Z; a boundary probe 98 minutes later read 57 percent with the window already rolled (the reset re-keyed to 21:52Z), and the same fresh reads showed a parallel carrier had completed the turn's mandate, so the park-and-carrier plan died before writing anything (lesson 360 carries the full witness).

## 131. A Claim Is a Heartbeat Its Owner Keeps; a Refresh Lapse Surrenders the Lane

**Principle:** Family H (verify the real thing, not the abstraction: the lane guard is the claim's current `updated:` line, not the session's belief that it still holds the lane).

**Trigger:** any run longer than one refresh cadence (phase boundaries hours apart, a quota wall, an operator pause) that holds an execution or authoring claim.

**Rule:** refresh the claim's `updated:` line at every phase boundary and immediately after any pause resumes, and treat its absence on return as a fact to re-derive, not a glitch to patch: before recreating it, check for a peer claim, a peer worktree, and the plan's state on the base branch (a sweeper may have read the stale claim as dead and a peer may have taken the lane); recreate only when no peer holds it, and record the gap. When a peer does hold it, touch none of its claim, branch, or worktree; hand unlanded findings over through a durable backlog row its review loop folds. The consumer rule (#77) corroborates liveness before sweeping; the owner's heartbeat is what makes that corroboration cheap, and a lapsed heartbeat is an invitation to be swept.

**Why:** witnessed 2026-10-20 (playbook repo): an interactive execution run took its claim at the start of a multi-hour session and never refreshed it across three task boundaries, a review loop, and a quota-wall pause; a peer's stale-sweep deleted the file mid-run. No peer took the plan (verified by claim, worktree, and base-branch probes before the claim was recreated for the landing window), but the lane ran unguarded for hours while a scheduled exec automation fired. Re-witnessed 2026-10-20 from the surrendered side: a scheduled exec run paused on a usage wall without refreshing; a live peer took the lane (claim rewritten, branch rebased, plan archived), and the run backed off, filing its blocking finding as a backlog row the peer folded.

**See also:** #77 (a claim file is not evidence of a live session: the consumer side of the same contract), #129 (re-derive repository state at each acting turn).

## 136. A Shape Check Outlives the Convention It Encoded; Count the Compliant Population

**Principle:** Family H (verify the real thing: a validator pins a shape, and the shape is a proxy for a meaning that conventions can move away from without the check noticing).

**Trigger:** changing a corpus convention (what a served item looks like, when a token is written), or reading a validator's clean result as evidence that the meaning it was built for still holds.

**Rule:** when a convention changes, grep the validators that classify the old shape and re-baseline each default the change inverted; a fail-open default written for "unknown" becomes a permanent miss once the convention makes that case the common one. When a check can only test a shape (a prefix, a date, a presence), count the compliant population before trusting it: a confirmation token present on nearly every row is a drift signal, not health.

**Why:** witnessed twice 2026-10-20 (playbook repo). The prompt-log stale check (2026-10-01) classifies an absent origin that resolves nowhere as LIVE, a fail-open default for unknown moves; the covered-row rule (by 2026-10-13) made deletion the normal served shape, so a served entry sat dispatchable two days and a monitor sweep walked past it. The registry's `user-approved YYYY-MM-DD:` audit token means "the user confirmed this override" (ADR-0001); the validator checks only the prefix, and 579 of 659 completed rows carried the prefix on execution narration no user confirmed, while the five rows without it failed the moment they were parsed. Re-witnessed 2026-10-20 (seal census, playbook repo): the corrections gate's degrade-to-exact-match default, written for a certification predating the seal file, is the path most squash-landed plans take, because the squash orphans every resolvable seal's anchors; 7 of 37 seals anchored on main, and the two open plans refused that day were the two whose seals resolved (see #141).

**See also:** #130 (an absence signal needs an exact probe), #135 (a warning-posture catch must be ledgered), the completed plan `docs/history/plans/completed/2026-10-23-prompt-log-stale-check-deleted-origin-served.md` (the token-drift sibling row landed covered and its origin deleted per the covered-row rule; its writer-rule fix lives in the `doc-hierarchy` and `plans` skill text).

## 137. A Readiness Verdict Is the Oracle's Exit, Never a Reading of Its Inputs

**Principle:** Family H (verify the real thing: the certification oracle is `scripts/plan_readiness.py`; the seal file and the review sidecars are its inputs).

**Trigger:** an exec-mode selection deciding whether an open plan is dispatchable, or any report calling a plan "not ready" or "no ready verdict".

**Rule:** run the oracle once per open plan and branch on its outcome line; never infer readiness from the presence or absence of a `ready=yes` span in the seal file, whose entries are anchors and digests, not verdicts. A failing oracle names its failing leg: record that leg verbatim (a stale digest is needs-recert and stays dispatchable; an anchor-leg refusal over unchanged bytes is a filed gap, not a silent skip).

**Why:** witnessed 2026-10-20 (playbook repo): the 06:35 scheduled exec run skipped two certified plans as "certs carry no ready=yes verdict"; rerun, the oracle passed one outright and failed the other only on a squash-orphaned seal anchor over byte-identical bytes. Both were dispatchable within the run's unused mandate.

**See also:** the maintenance survey's Certification bullet (`agents/skills/maintenance/survey-arms.md`), #129 (re-derive state at each acting turn), #141 (the producer side: the landing ends when the oracle passes on the base), backlog row `docs/history/backlog/2026-10-07-corrections-graded-freshness-post-squash.md` (the anchor-leg gap).

## 139. The Removal Gate's Owned Set Seeds From Header Citations; Hand It the Records and Verify the Removal

**Principle:** Family H (verify the real thing: a passing removal gate is a verdict about record migration, not evidence that the worktree and branch are gone).

**Trigger:** running `scripts/worktree_closeout_migrate.py gate-removal` at an authoring or execution closeout whose plan file carries no `Plan review record:` or `Plan review:` header citation (the review records sit in the primary reviews home, but the plan names none of them), or reading the gate's pass as the end of teardown.

**Rule:** the gate seeds its owned set only from those header label lines plus `--claims`; with neither it refuses `empty owned set` by design, and the remedy is a claims file (one repo-relative record path per line, the plan's review records and sidecars) passed through `--claims`, never a header edit to the certified plan (that would stale the bound digest). After the pass, probe `git worktree list` and `git branch --list <branch>` before reporting teardown: the gate's pass may print the sanctioned removal step rather than perform it. Who runs the printed step follows the invocation shape: in a stand-alone gate invocation (no owning run around it) the printed step is the operator's to run, while in an orchestrated plans or execute-plan run cleanup ownership belongs to that run's owning orchestrator, which performs the printed step itself and executes the gate's exact disposition and the done skill's sanctioned branch-closeout sequence, per the Worktree-first standard's Terminal closeout ownership clause (`agents/skills/execute-plan/worktree-first.md`, lifecycle step 6), verifying the worktree and branch are gone where the disposition names removal and preserved-with-report otherwise.

**Why:** witnessed 2026-10-16, 2026-10-20, and again 2026-10-28 (playbook repo, scheduled authoring runs): the certified plans refused `empty owned set`, passed once a claims file named their records, and left the worktree and branch in place after the pass; teardown finished by hand. The printed-step behavior is an investigated origin (`docs/history/backlog/2026-10-11-ad-hoc-worktree-lifecycle-owner-gap.md`), so this lesson records the operating rule, not a fix.

**See also:** #61 (acquire the merge lock at the primary checkout), #104 (the archive gate's covered-row arm), the execute-plan skill's worktree-first module (`agents/skills/execute-plan/worktree-first.md`).

## 140. A Validation Pin Quotes the Prescribed Bytes, and an Absence Arm Carries a Positive Control

**Principle:** Family H (verify the real thing: a plan's validation command is an oracle over the task's own prescribed text and the witnessed failure's exact shape; a paraphrase of either tests nothing the executor will produce).

**Trigger:** authoring a plan's Validation Commands or acceptance criteria for a text edit or a matcher fix; a review round asks what the pin would catch, or whether a passing count could pass on unchanged bytes.

**Rule:** derive each pin from the phrase a task checkbox prescribes, byte-exact, one pin per prescribing checkbox; a vacuity or absence pin (`expect: 0`, "the file is unchanged") pairs with a positive control that fails on the pre-change bytes, or it proves nothing. When the fix targets a witnessed warning or error string, copy the string from the witness record, suffix included, and match the shape the real emitter produces (a leading-token match when the witness carried a trailing redirection, never the whole span), so the regression arm reproduces the witness rather than a tidied paraphrase. Authoring these first costs one pass; a panel that catches them costs a round per defect plus the digest re-bind each fold forces.

**Why:** witnessed 2026-10-20 (playbook repo, two authoring picks in one scheduled run): the first plan's pins paraphrased the prescribed sentences and its vacuity arm had no control, the second plan's regression arm matched a cleaned-up copy of the readiness warning while the witnessed line carried a redirection suffix only a leading-path-token match closes; the panels caught both, at six and five rounds. Plans: `docs/history/plans/2026-10-20-fold-verification-runs-committed-bytes.md`, `docs/history/plans/2026-10-20-readiness-files-coverage-quote-prefix.md`. Second witness 2026-11-25 (playbook repo, a landing-state pin): the pin compared a whole captured stdout variable against the expected verdict line while the emitter appends its own status trailer to every run, so an assertion with the right intent was born-incompatible as written and the run recorded an intent-equivalent verification (exit 0 plus the verdict on line 1) as the deviation of record - the emitter-shape duty extends from witnessed error strings to output-contract trailers: before pinning captured tool output, read the emitter's own output contract and pin the specific lines the assertion verifies, never whole-capture equality.

**See also:** #7 (re-derive a plan's edit inventory from live bytes), #130 (an absence signal needs an exact probe), the plans skill's validation authoring rules (`agents/skills/plans/validation-authoring-rules.md`).

## 156. A Log's Test Counts and RED Inventories Are Counted, Not Recalled

**Principle:** Family H (verify the real thing: a boundary log's numeric claims are themselves checkable claims, and the check runs against the suite and the run output, not the writer's recall).

**Trigger:** writing a boundary or implement log's test-identity summary (how many tests a new class holds, which failures a RED run printed), especially while the run's details are still in memory.

**Rule:** derive each reported count by counting the named source at write time (the test class's methods, the run output's failure list), and let a RED inventory enumerate every failure the run printed - never a hand-picked subset. A reconciling summary total can carry a miscounted composition: omitted rows and inflated counts cancel, and only a per-source recount exposes it.

**Why:** witnessed 2026-10-21 (playbook repo, plan gate-removal-closeout-accounting Task 1): the implement log reported the two new classes one member high each (12/15 against actual 11/14) and its RED inventory omitted two printed gate-side failures, while the summary totals reconciled; the parent's testing-review correction caught both, and nothing in the log's own arithmetic flagged them.

**See also:** #105 (count each class per member on disk - the inventory sibling), user-level UL#337 (record the first actually-failing gate the executed block shows - the authoring-time anchor sibling).

## 159. Fixture Git Runs Under a Pinned Identity, Home, and Clock

**Principle:** Family H (verify the real thing: a fixture's git subprocesses are part of the host environment surface, and inherited environment is uncontrolled input).

**Trigger:** writing or extending test fixtures that create git repositories or launch the CLI under test.

**Rule:** every git and CLI subprocess a fixture launches takes one shared hermetic env: inherited `GIT_*` cleared, HOME pointed at a fixture-local directory, locale and timezone pinned (LC_ALL/LANG=C, TZ=UTC), and the working directory pinned to the fixture root (`cwd=` on the subprocess, `-C` on the git call). The env half alone still leaks: a fixture `git worktree add` that inherits the invoking shell's cwd registers the fixture worktree in whatever repository the session happens to run in.

**Why:** witnessed 2026-10-21 (playbook repo, plan gate-removal-closeout-accounting Task 2): the lock-env helper pinned lock roots but copied the full host environment, so commit dates, message rendering, and identity in fixtures depended on the host's git config and timezone; the fix routed every subprocess through one `_hermetic_git_env` helper. Witnessed again 2026-11-29 (playbook repo, a worktree-facts-resolution plan's fixture suite): fixture `git worktree add` calls without an explicit cwd registered a dozen fixture worktrees in the invoking repository; `git worktree prune` cleared the registrations and the fixture helper now passes `cwd=str(root)` on every git call.

**See also:** #105 (count the source, not the recall - the same derivation-over-recall discipline for fixture claims), #43 (pin the working directory at every shell boundary; the same re-derive-from-disk discipline).

## 161. stdlib Exclusion in Import Probes Needs a Directory-Provenance Leg

**Principle:** Family H (verify the real thing, not the abstraction: the real stdlib is the running interpreter's stdlib directory, not a declared module-name set).

**Why:** witnessed 2026-10-21 (playbook repo): Homebrew CPython 3.15's `unittest` imports `_missing_stdlib_info`, a genuine stdlib-directory module absent from `sys.stdlib_module_names`; the deployment verifier's name-set-only import probe produced 10 clean-home failures, and the directory-provenance leg probed all 55 real manifest entries clean under both CPython 3.14 and 3.15. The gap is environment-silent: it never reproduces in the authoring virtualenv, only on machines with that distribution.

**See also:** `projects/.ai-playbook/python_guidelines.md` #45 (the canonical stdlib provenance rule: the name-set, builtins, and interpreter-directory legs, with a clean-environment preview on every supported interpreter); declined row `docs/history/backlog/rejected/2026-10-21-runtime-verifier-naming-and-remedy-gaps.md` (declined 2026-11-23; the verifier's incident record).

## 162. Grade a Review's Pin Claims With a Mutation Matrix

**Principle:** Family H (credit comes from a killed mutation, not from reasoning that a pin would kill one).

**Why:** witnessed 2026-10-21 (playbook repo, execute-plan Task 2 review): the panel planted five wrong implementations against the new deployment-verification suite; four flipped a test, and one (removing the probe child's `-S` hardening flag) passed the whole suite, naming an unpinned flag that reading had scored as pinned. The matrix converted five hypotheses into 4 verified catches plus 1 filed gap.

**See also:** `projects/.ai-playbook/development_lessons.md` UL#584 (the canonical mutation-matrix review rule: plant each hypothesized wrong implementation, run the targeted tests, record caught or passed, restore, report the caught/total tally, and let the survivors name the pin gaps), #64 (run each mutate-assert-restore cycle from a pristine capture, never an in-place backup), declined row `docs/history/backlog/rejected/2026-10-21-runtime-deployer-test-pin-gaps.md` (declined 2026-11-23; the filed gap this matrix found).

## 168. An Absence Probe Pins the Token Boundary, Not a Bare Substring

**Principle:** Family H (verify the real thing: the probe's pattern must match the shape of the token the claim is about, not a substring that longer sibling tokens share).

**Trigger:** verifying an absence claim (a record-name shape, a flag, an identifier) with grep before writing it into a durable record, where the searched stem is also a prefix of a longer common sibling.

**Rule:** anchor the pattern to the characters that distinguish the token from its longer siblings (a digit or delimiter class after the stem) and run the same pinned pattern against both the working tree and the tip; a bare-substring hit is not presence of the claimed token until the matched lines are read and reconciled against the claim.

**Why:** witnessed 2026-10-21 (playbook repo): an exec-r record-absence check over the execute-plan skill nearly recorded "the skill mentions the shape" because `grep exec-r` matched the "exec-review" receipt paragraph; the pinned form `exec-r[0-9<]` returned no match at the working tree and the tip, which the two-command re-derivation needed for the entry write.

**See also:** #27 (absence findings name their byte source; re-grep at the current tip), #130 (an absence signal needs an untruncated or exact-match probe).

## 173. A Descriptor Field Is a Claim Until the Gate Loop Reads It

**Principle:** Family H (verify the real thing: a declarative spec's self-description is not behavior; consumption is proven at the read site, never inferred from a green battery or from the spec's own legend).

**Trigger:** consolidating procedural validation gates into a declarative descriptor (per-field specs, message-override slots, a gate-routing legend), or reviewing that consolidation.

**Rule:** trace every declared key to the gate loop that reads it, and prove each consumed override slot with a flip pin (mutate the override, watch the emitted message change, restore). A legend may name as descriptor-consumed only consumers that read the descriptor at call time; gates that keep procedural bodies are named as procedural owners. Consumption pins on the descriptor object are not consumption pins on its fields: a dead key passes every behavioral test because no test exercises it. A consolidation also keeps the consumed slots byte-identical to the procedural messages they replace.

**Why:** witnessed 2026-10-21 (playbook repo, plan review-staging-schema-scaffold-and-validation-reuse Task 1 review): the consolidated sidecar descriptor carried a `message` override key no gate loop read (the loop consumes `type_error`; moving the extensions override there restored the pinned refusal bytes exactly). The gate legend claimed classifier and current consumption that stayed procedural. Both fixes landed while the 718-check selftest battery stayed green, and a sibling finding recorded a declared `schema_version` type a mutation probe showed had zero effect.

**See also:** #143 (the mutation matrix: one killed mutant per claimed pin; the per-key flip pin aims that discipline at the descriptor itself), #140 (the byte-exact quoting the restored override satisfies), #30 (build schema-gated artifacts from the validator's own tooling, which the descriptor and its scaffold builder now are).

## 174. A Mode Guard Lives for One Entry Call, Not for the Process

**Principle:** Family H (verify the real thing: a module-global flag set by one CLI mode is process state, and every in-process reuse of the entry point, the embedded selftest first of all, inherits it unless the entry call scopes it).

**Trigger:** adding a module-level suppression or mode flag that an entry point's `finally` consults (telemetry, record writes, outcome lines), or writing the selftest witness that proves the flag's scope.

**Rule:** the entry function saves the flag at entry, resets it, and restores it in its own `finally` after the consulting decision, so the flag describes exactly one call. The witness captures its baseline before the first in-process call of the mode, never after a sibling check has already run it, and pins the positive control on both sides of the mode call (a validation call after the mode call still records). "The process exits right after" is not a scope argument once the selftest reuses `main()` in-process.

**Why:** witnessed 2026-10-21 (playbook repo, plan review-staging-schema-scaffold-and-validation-reuse Task 2 review): the scaffold mode's telemetry guard was raised in the dispatch and never cleared, so `--selftest`, which calls the scaffold in-process four times before its telemetry witness, silently stopped recording its own invocation row while the 747-check battery stayed green; the witness passed because it captured the already-raised guard as its "prior" value. Scoping the guard in `main()` and pinning the post-scaffold validation call restored the row.

**See also:** #173 (a declared slot is a claim until the read site proves it; here the restore pin's baseline was the unproven claim), #159 (fixture isolation of ambient state), #38 (observe the verdict directly, not the green battery).

## 175. Resolve an Append-Only Corpus Conflict by Regenerating, Then Census Every Resolution

**Principle:** Family H (verify the real thing: a conflict resolution that takes one side of a whole-file conflict in an append-only numbered corpus silently discards the other side's later entries; integrity is proven by a census after EVERY resolution, not just the first).

**Trigger:** rebasing a branch whose commits append to an append-only numbered corpus (numbered lessons, changelogs, registries) where every branch commit conflicts against the corpus file, or reaching for `git checkout --ours/--theirs` on such a file.

**Rule:** resolve the first corpus conflict by regenerating (take the upstream tip's corpus and re-append your entries under their re-derived numbers), and re-run the same regeneration discipline at every later commit's corpus conflict in the same rebase - a `--theirs` pick on a later commit takes that commit's whole stale file and silently clobbers everything the upstream added in between. After the rebase, census the corpus: heading numbers strictly increasing, no duplicates, count equals upstream's plus yours. A whole-file side pick is only safe when the file has no upstream-side delta since your fork.

**Why:** the dated witness narratives (2026-10-22 through 2026-11-16) moved to docs/history/lessons-narratives.md Lesson #175 (append-only corpus conflict witnesses). Kept arm statements: "the renumber pass must sweep the branch's every appended entry against upstream's max, not just the conflict blocks; a duplicated-heading grep is the cheap catcher"; "name the sides by role and grep before `git add`, never by merge muscle memory"; "save the dirt byte-exact, `git checkout --` the corpus file, rebase, then re-append the entries renumbered against upstream's fresh max with the corpus's two-blank-line separator restored, and census as above"; "the receipt-ledger gate is the landing-time detector for this family on logs with receipts - run it (or a one-receipt-per-entry census) before retrying the landing after ANY manual conflict resolution"; "a rider commit whose content the conflict resolution folded into an earlier commit becomes empty, and `git rebase --skip` (not --continue) is the resolution".

**See also:** #123 (the own-landed-squash conflict shape; distinct: there the remedy is a reset, here the branch's commits are genuinely new), #143 (one killed mutant per claimed pin; the census is the corpus's pin).

## 176. A Runtime-Attributed Capture Is Checkout-Sensitive and an Honest Empty Is Sanctioned

**Principle:** Family H (verify the real thing: a capture tool that attributes runtime store data by checkout context returns different results from different checkouts of the same repository, and an empty result is a modeled outcome, not a failure to retry).

**Trigger:** invoking a runtime-store capture or attribution CLI from an execution worktree whose records a staging pair needs, or seeing an empty capture where a sibling round captured fine.

**Rule:** generate the capture from the checkout context the store attributes (the primary checkout) and merge the JSON into the sidecar from a temp file; do not assume a same-repo worktree shares the attribution context. An empty capture (exit 0, no stdout) is the tool's sanctioned missing-data outcome - the sidecar legitimately omits the field ("missing stays missing"); retrying the identical invocation does not fill it, and a brand-new mint's window can be honestly empty until attributed turns reach the store.

**Why:** witnessed 2026-10-22 (playbook repo, execution run): the same capture invocation returned a full record from the primary checkout and zero bytes when run inside the execution worktree, and a freshly minted round identity captured empty twice before the run wrote the sidecar without the usage field per the tool's contract.

**See also:** #65 (the capture module's mint/capture contract and its sidecar field ownership), #60 (a dispatch text's coverage claim is not evidence about the disk).

## 203. A Worker's Mid-Flight Rate-Limit Error Is Not the Session's Quota Wall

**Principle:** Family H (verify the real thing: the failure's live boundary, not a pattern match on its error shape).

**Trigger:** a subagent worker (or any delegated unit) dies with a rate-limit-class error partway through its work, while the parent session holds a live mandate it could stand down or pause.

**Rule:** a rate-limit error surfaced inside a delegated worker is evidence about that one call, not about the parent session's quota window. Before pausing the run or arming a resume carrier, run one cheap quota probe from the parent session; a probe that reads the window open means the failure was transient, and the correct recovery is a fresh worker relaunch that reuses the dead worker's fixtures and baselines, not a lane pause. Standing down a whole mandate on a worker-shaped error costs the idle window the probe would have saved.

**Why:** witnessed 2026-10-23 (playbook repo, exec run): a pick's first implementation worker died with a `1302` rate-limit error after roughly twenty-five minutes with zero code edits; the error's shape invited the quota-wall pause posture, but the parent-session probe read the window open with over two hours remaining, and a fresh worker relaunch with the prior worker's fixtures reused completed the task unchanged. Re-witnessed 2026-10-23/24 (playbook repo, authoring run): four panel workers launched as one parallel background batch died with provider streaming-recovery interruptions; the probe read the window open, and relaunching the failed lenses one at a time in the foreground completed each within the two-attempt budget, so a repeated same-shape failure across a parallel batch changes the launch shape before it spends the retry budget.

**See also:** #127 (probe the live boundary before riding a recorded reset; this extends the probe duty from pause postures to worker-failure recovery).

## 207. Dry-Run a Receipt-Consuming Audit Against the Receipt Form Before the Act That Freezes It

**Principle:** Family H (verify the real thing: exercise the auditor and the receipt grammar against each other before an immutable commit locks both).

**Trigger:** a workflow emits a receipt (a log line, commit-message token, ledger entry) that a later audit judges, and the act that carries the receipt (a landing, a removal commit) is about to run without the two having met.

**Rule:** before the landing or removal, run the audit over a rehearsal range containing the exact receipt form the run plans to emit. If the audit cannot resolve the form post-act, the form is fixed at claim time, when it is still cheap to change; a receipt whose witness requires the act's own output (a landing sha inside the commit that creates the landing) is unresolvable by construction and needs a different grammar, not a post-hoc repair.

**Why:** witnessed 2026-10-23 (playbook repo, exec run): two ad-hoc prompt-log prunes with self-referential receipts (`landing in this commit`) flagged REMOVED-WITHOUT-WITNESS after landing; the removal commit was the squash itself, immutable once landed, so the only recognized repair shape (a message-cited landing sha) could not be applied without rewriting landed main. Incident dossier and disposition live in the covering plan `docs/history/plans/completed/2026-10-23-prune-audit-incommit-receipt-witness-arm.md` (the completed sibling's covering plan); its covering arm (the in-commit receipt witness, landed 2026-10-24) resolved the standing flags this lesson's witnesses contributed.

**See also:** #84 (the chained guard that let the failing audit reach the landing at all), #82 (re-derive guard constants; the same from-disk discipline applied to the receipt grammar).

## 208. Verify a Rolling-Log Entry Removal Against the File Tail Before Committing

**Principle:** Family H (verify the real thing: the post-edit file shape, not the edit intent).

**Trigger:** a rolling prompt log entry is removed by a scripted slice or a bulk text replacement, and the commit is about to run without a structural check of the result.

**Rule:** after removing a `## `-headed entry, verify the file tail before staging: zero remaining `## ` entry headers for removed entries, every `EXEC-PROMPTS-PRUNE` receipt line byte-intact and in order, and no orphaned body fragments glued under neighboring receipts. When a follow-up targeted edit is applied to content the script just rewrote, the stale-read refusal is the drift guard working: re-read from disk and redo the edit against the fresh bytes, never re-derive the old_string from memory.

**Why:** witnessed 2026-10-24 (playbook repo, 05:46 exec run, pick 2): a python-slice entry removal followed by a memory-derived Edit spliced the removed entry's body text under the receipt block (origin row path glued mid-sentence into a neighboring entry's Origins lines); the error was caught by a tail inspection (`tail`, plus a `## `-header count) before the commit, and the fix was one deletion against the fresh read. The structural check is two commands; the residue class is invisible to `git diff --stat` counts. Second witness 2026-11-15 (records-backlog exec run): two slice edits in one session, one dropped a sibling receipt line the next commit's slice range silently excluded, the other removed an entry heading but kept the body, landing a headless body under the receipt region; no pre-commit tail inspection ran either time, the residue reached the landing, and only the focused review panel caught it post-commit, costing two repair commits. The removal slice must be asserted against the full pre-write layout (anchors on every boundary index) and the post-write invariants re-grepped in the same bounded span, before staging.

**See also:** #134 (learn commit clobber; the same stale-write-vs-fresh-read family), #202 (grep the touched spans before condensing; the same verify-before-write discipline over log text).

## 209. Prove a Pure Move With a Line-Multiset Equality Check

**Principle:** Family H (verify the real thing: content identity, not symmetric counts).

**Trigger:** a skill-text change claims to be a pure relocation (block moved between sections, no rewording) and the landing evidence is a diffstat showing equal insertions and deletions.

**Rule:** prove the move mechanically: diff the old and new files as multisets of lines (for example Python `Counter(old_lines) - Counter(new_lines)` versus the reverse; an empty difference both ways is the pass), and state the check and its result in the landing receipt. Equal insert/delete counts do not prove zero rewording; the multiset check does, and it costs one short script against `git show <tip>:<path>` versus the working tree.

**Why:** witnessed 2026-10-24 (playbook repo, 05:46 exec run, pick 2): the update-stacked-branches finalize-block relocation was landed on the strength of a line-multiset equality check (`removed == added`, empty both directions) plus the diffstat 14/14; the check caught nothing because nothing was wrong, which is the point - it converts "looks like a pure move" into a checkable claim without a review round, fitting a move the dispatch entry's contract sizes below panel weight.

**See also:** #205 (validate a record against its own round-close bytes; the same content-identity evidence class), #207 (rehearse audits against the receipt form; the same land-the-proof-with-the-act discipline).

## 218. Untracked Per-Worktree Runtime Config Silently Poisons Cross-Worktree Scans

**Principle:** Family H (verify the real thing, not the abstraction: a scan that resolves per-worktree config must treat missing config as data about the worktree, not as an inconclusive verdict about the target).

**Trigger:** any tool that iterates registered worktrees and resolves a path from each one's local facts document (the registered-manifest scan in `scripts/execution_claim.sh` is the witnessed instance); diagnosing an "inconclusive" scan refusal that names no offending worktree.

**Rule:** when a per-worktree config file is untracked (fresh `git worktree add` checkouts lack it), a cross-worktree scan must report WHICH worktree refused discovery, not collapse the whole scan into one inconclusive verdict. The landed verdict line carries the failure family (`facts` or `symlink`), the cause phrase or manifest path, and the registered worktree as tab-separated fields, so consumers print the attribution without re-scanning. On an older build, probe each worktree's config path individually (`ls <wt>/.ai-playbook/facts.md`) before concluding anything about the target. Separately, an identical record-mirror copy at the primary checkout makes single-target scans ambiguous by construction. The scan counts a byte-identical primary-side mirror as one identity (`cmp -s` strictly after the symlink gate), retaining the canonical non-primary worktree; differing bytes or a second non-primary manifest stay multiple. That diagnosis (diff mirror vs target; identical content, no information lost) applies only to those refusing shapes: pause the mirror for the gate call and restore it in the same command chain.

**Why:** witnessed 2026-10-25 (playbook repo, 03:00 exec carrier resuming a task-complete java run): the dead-run conversion arm refused "registered-manifest scan is inconclusive (facts refuse discovery, or a symlinked manifest path)" with no worktree named; two unrelated worktrees (one abandoned residue, one an active peer run) lacked the untracked `facts.md`. After additive copies fixed discovery, the scan refused "ambiguous" because the run's primary-side record mirror counted as a second manifest. Each refusal cost a diagnosis round; neither refusal named its cause. Repaired 2026-10-26 (playbook repo, the dead-run conversion plan's Task 2 boundary): the scan attributes both inconclusive legs and collapses the byte-identical primary mirror.

**See also:** #43 (re-derive from disk at each step boundary), #160 (the claim gateway's atomicity; the same surface).

**Superseded (2026-12-02, witnessed instance only):** `scripts/execution_claim.sh` was deleted by the 2026-11-22 no-shared-files model; the live contract is `docs/history/feature-notes/2026-11-22-simple-concurrency-model.md` (branch name is the claim). The general cross-worktree scan rule above still applies.

## 222. A Machine-Parsed Prose Line Is a Grammar Surface: Extend It Inside Its Grammar and Put Explanatory Prose in a Sibling Bullet

**Principle:** Family H (verify the real thing: the consuming script's self-test over the edited line, not the line read as prose).

**Trigger:** editing a skill-text line that a script locates by prefix or parses by grammar (the review-staging `- Closed enums:` line that `scripts/validate_review_staging.py --selftest` reads is the witnessed instance), or any bullet whose body a validator, hook, or pin suite tokenizes.

**Rule:** keep the parsed line's grammar exact: extend it only with segments the grammar admits, and put authority notes, rationale, or pointers in a new sibling bullet, never as a parenthetical on the parsed line. Run the consuming script's self-test in the same edit, before the commit; a green self-test is the only proof the line still parses, because the prose still reads fine to a human after the break.

**Why:** witnessed 2026-10-25 (playbook repo, plan review-loop-staging-vocabularies Task 1): an `(authority: ...)` parenthetical appended to the Closed enums line made the validator self-test report "no Closed enums line in the skill text" (rc 1) while the bullet read correctly; moving the sentence to its own `- Enum authority:` bullet restored rc 0. See also #219 (the parser side of the same contract).

## 235. A Dead Worker Channel Routes the Review Panel Through Nested Recovery

**Principle:** Family H (verify the real thing: separate channel outage from quota pressure with a probe, then route through the sanctioned recovery path instead of improvising or stalling).

**Trigger:** repeated subagent review-worker dispatches failing with provider transport errors while the driving session itself runs fine.

**Rule:** after two failures, probe quota once (healthy quota plus repeated transport errors is a channel outage, not pressure), back off boundedly, then run the focused panel as the doing-code-review nested-recovery path: the orchestrator runs the lens passes inline, the staging record discloses the recovery, `Review mode:` takes a declared enum value (`verification-only`; no nested-recovery value exists), `Last fix commit:` carries the bare full sha in both record and sidecar, and the r1 sidecar's `extensions.convergence.self_heal_attempt.status` is `unused` (`unknown` is only for later rounds reading a prior record). The landing receipt cites that record.

**Why:** witnessed 2026-10-25 (playbook repo, two ad-hoc landings in one exec run): seven dispatch failures over roughly eight minutes with the quota probe reading continue throughout, and a same-day peer landing recorded the same degradation with the same parent-inline recovery; the first recovery record failed validation three times, on the review-mode enum, the self-heal status, and a sha-with-prose metadata value.

**See also:** #62 (re-derive the validator's declared enums at record-write time, not from memory).

## 237. A Mandated Scan Is Green Only Over Its Own Roots

**Principle:** Family H (verify the real thing, not the abstraction: a gate's pass covers the paths that gate reads, and a publish-time gate over a wider set is the real check for everything outside those roots).

**Trigger:** a per-commit hygiene or lint mandate whose scanner reads a declared subset of the tree (roots or globs), beside a release or publish gate that scans the whole published result.

**Rule:** before trusting a commit-time pass for a file, check whether the file sits inside the scan's declared roots; when it does not, run the publish-scope mode (the explicit file list or the full tree) over that file before committing. Treat the scope gap itself as a backlog row; do not widen the exclusion list at release time to make the publish gate pass.

**Why:** witnessed 2026-10-26 (playbook repo, release of 620 commits): the default public hygiene scan reads `agents/skills` and `projects` only, so six tracked ledger receipts under `docs/history/` carrying absolute home paths passed seven mandated pre-commit scans across four days and surfaced only at the release privacy gate, which scans every published blob. The gate's failure line named all 1342 scanned paths, so the real two hits took a manual reproduction to find.

**See also:** #238 (the record contract that let the receipts leak), #178 (a pre-existing scan failure at the merge base reorders a run).

## 245. A Preservation Assertion Needs the Fixture to Move the Preserved Value

**Principle:** Family H (verify the real thing, not the abstraction: while the seeded value and the current value are identical, an operation that preserves the seeded value and one that re-derives it fresh are observationally equivalent, so the assertion pins nothing).

**Trigger:** writing or reviewing a test that asserts an operation preserves an earlier-captured identity (a start commit, a digest, a record id) when the fixture performs no step between seeding that identity and running the operation.

**Rule:**
1. Make the fixture move the preserved value between seed and operation: commit new work so HEAD advances, or rewrite the bytes so a digest changes.
2. Assert the pair: the operation's output equals the seeded value and differs from the value's current form; the wrong implementation that re-derives the identity fresh at operation time then fails the second half instead of passing the whole suite.

**Why:** witnessed 2026-10-26 (playbook repo, execute-plan Phase 3 r1): both adoption tests asserted the adopted record preserved the interrupted boundary's start commit, but no fixture committed between seeding the boundary and adopting it, so the mutation "start commit = fresh HEAD" survived the entire suite while start-commit resolvability still passed; the fix commits post-boundary work in each fixture and asserts adopted equals prior and differs from new HEAD.

**See also:** lesson 79 in the user corpus (the guard-binding member of the family: neutralize the guard, confirm RED), lesson 80 in the user corpus (the restore member: assert the intermediate mutation, not the restored final state), lesson 330 in the user corpus (one mutation-killing witness per conjunct), #162 (grade pin claims with a mutation matrix; run the hypothesized wrong implementation rather than trusting the pins).

## 246. A Twin-Pinned Test Failing Only on a Branch Is Base Drift

**Principle:** Family H (verify the real thing, not the abstraction: a test comparing branch bytes against a vendored or deployed twin compares against a surface that tracks the default branch, so the failure can localize to the base rather than to the change).

**Trigger:** a receipt-pin or vendored-twin test fails on a run branch in an authoring worktree while the branch's own diff does not touch the pinned source.

**Rule:**
1. Run the same test on the default branch and again after rebasing the branch onto it.
2. Green on both localizes base drift: the twin holds default-branch bytes that the fork-point branch predates.
3. The remedy is the rebase, never an edit to the test, the pin, or the twin; record the drift in the round record as environment, not defect.

**Why:** witnessed 2026-10-26 (playbook repo, execute-plan Phase 3 r1): before the sanctioned rebase the lib suite showed one failure in the execute-plan skill receipt pins and vendored-twin test because main had advanced `agents/skills/execute-plan/SKILL.md` while the branch held fork-point bytes; the test passed on main and after the rebase, and the round record classifies it as base drift, not a defect of the change.

**See also:** lesson 476 in the user corpus (twin identity: a same-inode twin is one deployment surface, not a copy to synchronize), #6 (land a squash only from a tree merged with the current default branch; the same base-freshness discipline at the landing side).

## 247. A Closeout Helper's rc 0 Is Not a Landing Witness

**Principle:** Family H (verify the real thing, not the abstraction: a helper's exit status covers the legs it ran, and a deferred leg is still a success at the process level).

**Trigger:** a finalize-style closeout helper whose landing leg (a squash under the merge lock) can be deferred while the helper still exits 0, followed by any step that records terminal receipts or reports a landed hash.

**Rule:** after a closeout helper returns, re-derive the landing from the default branch itself (the squash subject naming the plan slug, or the archived destination's presence and bytes) before recording any terminal receipt or reporting a hash; never read the helper's landing summary line as the witness. When the landing was deferred behind a peer's held merge lock, complete it by hand under a fresh acquire, and note the egress gate's ack shape: `--ack-egress` must name the detected egress's old path (never the pointer record), and no ack is needed at all when the plans-egress pointer record already sits in the anchored reviews home the gate reads.

**Why:** witnessed 2026-10-26 (playbook repo, done closeout): finalize exited 0, marked the run manifest complete, released the done lock, and printed a landing summary naming the branch commit, while the squash itself had been skipped behind a live peer's merge lock; the default branch did not contain the archive until the landing was re-derived from main's history, confirmed absent, and completed by hand. Two landing retries then failed on the egress ack before the pointer record's evidence legs were recognized as already sufficient. Second witness 2026-11-02 (playbook repo, an exec run's plan landing): the converse arm is enforceable - once the evidence legs ARE satisfied, passing `--ack-egress` becomes a fatal `unused --ack-egress` refusal, so the ack is not a belt-and-suspenders flag but an exact-match argument; retry without it once the egress digest is already carried in the record pair. Third witness 2026-11-03 (playbook repo, an authoring run's finalize), the output-suppressed arm: the finalize's output stream was cut off mid-scan with no completion line ever observed, and the released lock state (`done-lock.sh status` reporting free, the run checkpoint gone) proved the release had completed, so no re-run was needed; completion is a lock-and-manifest property, not an output property, in both directions.

**See also:** #240 (a lock token lost across shells; the token-fenced release arm), #243 (the cherry-pick re-land when the base was rewritten), #34 (base-tip and expected-tip argument semantics).

## 252. An Ancestry Check Never Sees a Squash Landing; Pair It With the Tree Proof

**Principle:** Family H (verify the real thing, not the abstraction: "reachable from the base branch" is the abstraction of landed, and a squash landing is the real shape the abstraction misses).

**Trigger:** code that classifies a commit as on or off the base branch (deferred-landing detection, completion gates, landing-witness checks) in a repository whose landings squash.

**Rule:** use merge-base ancestry as the first arm, never the only one: a squash landing composes a new commit on the base with a different sha, so the source branch's commit is never an ancestor of the base even after its work fully landed. Pair ancestry with a bounded tree-equality scan of recent base history (the commit's tree equal to some base commit's tree, the same squash proof the branch-deletion arm uses), and fail open with a warning when the base branch itself cannot be resolved.

**Why:** witnessed 2026-10-26 (playbook repo, the finalize deferred-squash honesty landing): the new landed/pending classification needed a test that recognizes direct and merge landings through ancestry and squash landings through the tree scan; ancestry alone would classify every legitimately squashed run as pending forever, so a re-run finalize could never complete the withheld state.

**See also:** #247 (a closeout helper's rc 0 is not a landing witness), #73 (post-squash follow-up deltas live on the default tip).

## 254. The Shell's grep Is ugrep on This Host

**Principle:** Family H (verify the real thing, not the abstraction: the `grep` name on this host resolves to a different engine whose regex dialect differs).

**Trigger:** any locator pattern using GNU basic-regex escapes (a literal paren group like `name\)` in a grep argument) in this harness's shell.

**Rule:** on this host the shell's grep resolves to ugrep: patterns GNU grep accepts can error with shapes like "mismatched ( )". Prefer `-F` for fixed-string locators or restructure the pattern without escaped groups; read a ugrep error line as a dialect mismatch, never as evidence that the target text is absent.

**Why:** witnessed 2026-10-26 (playbook repo): a `grep -n "subcommand\)"` locator failed with a ugrep mismatched-parenthesis error while auditing a shell script, costing one retry round. Second witness 2026-10-27: a display-only `grep -E '^\+\+\+'` over a diff failed with the ugrep "invalid syntax" error at the `+++` quantifier, costing one retry round.


## 259. A Peer Strand-Drain of Your Branch Leaves the Run's Closeout Duties Unowned Until You Return

**Principle:** Family H (verify the real thing: a foreign squash landing of your branch is invisible to ancestry and to a whole-tree diff against your tip; your content's landedness is proven path-scoped, and the drained run still owns its release duties).

**Trigger:** returning to a run whose worktree and branch were removed by a peer strand-drain session that landed the branch's content on the base while the run sat between steps (no worktree, no branch, claim and panel record still standing).

**Rule:** the drained run's closeout is a verification-and-release set, never a redo: (1) prove the landing carried your reviewed bytes with a path-scoped diff of your changed files against your reviewed tip (empty output = byte-identical); a whole-tree diff between your old tip and the landing commit reads as a large mismatch because it includes every peer delta that landed between the bases and decides nothing; (2) re-run the affected test class at the new base tip (the drain session landed without your suite); (3) release your execution claim, which now outlives its worktree, through the claim gateway's operand-source arm reading the deleted origin row from the landing's parent (`<landing>^:<row-path>`); and (4) annotate your panel record with the landing witness so the reviewed digest and the landed commit stay linked. Never re-execute, re-land, or re-arm on the strength of a vanished worktree alone.

**Why:** witnessed 2026-10-26/27 (playbook repo, the 20:00 exec carrier run): between the run's review panel and its landing step, a peer session landed the completed branch as squash 9ef8ce21f ("strand drain: landed the 2026-10-26 finalize-honesty exec run's completed branch"), removed the worktree and branch, and left the execution claim standing; the returning session verified byte-identity (empty path-scoped diff of the two changed files vs the reviewed tip), re-ran the finalize test class 19/19 at the new main tip, released the stale claim through `--operand-source <landing>^:<row-path>`, and annotated the panel record with the landing witness.

**See also:** #256 (the rebased-branch landedness proof this run itself landed), #175 (the rebase conflict discipline the same run used mid-flight), #214 (the tight-scope dispatch retry the same run's panel needed).

## 271. Fixture Facts Commit Pre-Branch and Path Assertions Share One Resolve

**Principle:** Family H (verify the real thing: a fixture's staged environment must exist as tracked history at the branch point, and a path assertion is only as sound as both sides' canonicalization).

**Trigger:** authoring a suite test whose fixture branches a worktree and stages environment facts, or asserting equality between a literal temp-dir path and a resolved path on this host.

**Rule:** two arms. (1) A fixture that stages tracked environment files for a worktree-branching test commits them on the fixture base before the test branches; dropping them into the worktree after the branch point leaves them untracked worktree-side, where the run's foreign-dirt gate reads them as foreign dirt and refuses. (2) When a test compares a path built from a literal temp directory against a path from `.resolve()`, derive both sides through the same resolve call; on this host macOS presents user-facing `/var/...` spellings while resolution yields `/private/var/...`, and a one-sided resolve fails every comparison.

**Why:** witnessed 2026-10-27 (playbook repo, the absolute-tmp regression for the migration-manifest destination): worktree-side facts.md tripped the foreign-dirt gate until committed fixture-side pre-branch, and the `/var` duality broke `relative_to` until both sides derived from the resolved worktree root. Second witness 2026-10-30 (playbook repo, an exec-run suite pin over the capture output): the pin first compared a literal temp-dir path inside a substring assertion and failed on the same duality; the fix derived both sides through `.resolve()` with a substring (`assertIn`) shape, which also survives emitted text whose sentence continues past the checked span (the output line's trailing period would have broken an `endswith` pin). Third witness 2026-11-05 (playbook repo, a multi-resource disposition rehearsal fixture): the test keyed its worktree registration map by raw `git worktree list --porcelain` path strings while the fixture-side lookups carried the `/var/folders/...` spelling, so the registration lookup returned None and the first targeted run failed; keying both sides by `.resolve()` cleared it. The worker self-corrected in one iteration, but the lesson had existed since 2026-10-27 with no surface citing it at fixture-authoring time (the discoverability gap is filed as the 2026-11-05 orphan-sweep backlog row). Fourth witness 2026-11-05 (playbook repo, a code-review witness case): the duality made a NEW witness pass for the WRONG reason - the test compared its tempfile root spelling against a `git rev-parse --show-toplevel` spelling inside a branch-guarding equality, the two spellings never matched, so the branch under test never fired and the case was green while testing nothing; the fix derived both sides from the same source (the runner's own manifest export spelling) so the branch, not a path-spelling accident, is the thing under test - when a witness guards a branch reached through path equality, verify the equality can actually hold on the host before trusting the green.

**See also:** #245 (a preservation assertion needs the fixture to move the preserved value).

## 273. Rebuild a Conflict-Resolved Shared Log From the Fresh Base; Never Overwrite the File With a Hunk-Only Extraction

**Principle:** Family H (verify the real tree: a conflict resolution composed by extracting lines is only as complete as the extraction's span; a hunk-only extraction written over the file preserves the hunks and destroys everything around them).

**Trigger:** resolving a rebase conflict in a long shared file (a rolling log, a lessons corpus) by scripting a line-range extraction, then writing that extraction over the whole file.

**Rule:** two arms. (1) An extraction that replaces a file must span the whole file (head, hunks, and tail ranges together); a hunks-only selection is never a file body. When the branch's edits to the shared file are few and mechanical, skip conflict surgery entirely and rebuild deterministically from the fresh base: literal replacements with asserted occurrence counts, boundary-verified line-range removals for consumed sections, the receipt appended last, then re-verify the base-side additions are present in the rebuilt text. (2) Read back the diff stat after every conflict resolution and compare it to the expected edit shape before continuing; a delta an order of magnitude beyond the intended change is a destroyed file, and the recovery is a reset to the base plus the deterministic rebuild, never a repair of the truncated text.

**Why:** witnessed 2026-10-27 (playbook repo, exec-mode max-2 run): rebasing an ad-hoc worktree branch over a main that peers moved six times in a day, a conflict in the ad-hoc rolling log was resolved by extracting only the conflict hunks and copying them over the file, truncating it from about 400 lines to 35; the diff-stat readback (+3/-397 against an expected +3/-56) caught it before staging, the base branch was never touched, and the deterministic rebuild re-applied the branch's three log edits from the fresh base in one pass. The same rebuild also repaired quoting artifacts (printf-dropped apostrophes) that the earlier heredoc-composed edits had left in a receipt line.

**See also:** #93 (resolve a landing conflict by union of intents and re-verify every destructive intent), #268 (boundary-verified line-range removal for whole-section deletions), #94 (script a structural move from and against current bytes).

## 277. A Conflict-Free Rebase Onto a Moved Base Still Stales the Delta Digest

**Rule:** a peer landing on the base branch mid-review invalidates the staged whole-delta digest even when the rebase applies with zero conflicts and both semantic deltas intact: the branch diff's hunk positions shift wherever the peer's landing touched a shared file above the delta's hunks, so `git diff <base>...<head>` re-hashes differently at the new head with no content change. Treat any base move during a review as a digest-invalidating event: after the rebase, re-derive the digest, and re-enter the panel as a rebuild confirm round certifying the new head instead of reusing the prior round's record; the re-entry is owed only when the re-derived digest differs, because peer commits disjoint from the delta's path set leave the three-dot diff byte-identical (blob hashes are content-addressed and no shared file shifts a hunk) and the staged record still names the delta exactly.

**Principle:** Family H (verify the real thing: a whole-delta digest is over diff bytes, and diff bytes carry hunk positions, not just content).

**Trigger:** staging a review record's `Source digest` (or any receipt digest over the branch delta) while the base branch is live under parallel sessions.

**Why:** the dated witness narratives (2026-10-27 through 2026-11-02, five witnesses) moved to docs/history/lessons-narratives.md Lesson #277 (digest-stale witnesses).

**See also:** #182 (a receipt digest binds at the reviewed head, not inside its own preimage); #163 (re-pin every certified home after a tip move); #30 (the validator's checks are the record contract).
## 280. The Origins Gate Seeds From the Markdown Header, Not the Frontmatter Array

**Principle:** Family H (verify the real thing, not the abstraction: the parser's actual input surface, not the data being present somewhere in the file).

**Trigger:** authoring or repairing a plan that declares backlog origins, when the origins data exists in more than one surface form (a frontmatter array and a markdown header block).

**Rule:** a gate that parses the plan document reads only the surface its grammar names, never a semantically equivalent form elsewhere in the file. Declare backlog origins in the plain `Backlog origins (scope of record):` markdown header the origins checker parses; a frontmatter `backlog_origins` array does not seed it. When a coverage gate refuses with "no origins" over a file that visibly carries origins data, suspect a form mismatch before missing data, and re-derive the accepted shape from the checker's parser before editing.

**Why:** witnessed 2026-10-28 (playbook repo, authoring run): two plans carried only the TOML `backlog_origins` array; the coverage gate read "no origins"; adding the header post-certification changed the certified bytes and forced a delta certification round. See also #104 (the origins archive gate's row-disposition refusals); #179 (the disposition-heading grammar).

## 290. A Pathspec Commit Lands the Named Paths' Worktree Content and Ignores Their Index Entries

**Principle:** Family H (verify the real thing: re-derive what a commit actually captured from the commit itself, never from the staging step that preceded it). **Shape trigger:** an index-blob construction (`git hash-object -w` + `git update-index --cacheinfo`) on a file whose worktree copy carries foreign dirt, followed by `git commit -- <path>`; or any commit whose `--stat` deletions exceed the author's own hunks.

**Rule:** the pathspec form of commit takes each named path's working-tree content and never reads that path's staged entry, so on a foreign-dirty file it transplants the worktree's foreign deletions or edits into history even though the constructed blob sits in the index. When the worktree holds exactly the intended content, commit the worktree content deliberately (`git add <path>` plus the pathspec commit, then verify); when the worktree carries foreign dirt that must not be committed, the constructed index entry is not enough: make the worktree file hold exactly HEAD plus own edits for the commit's duration and re-apply the foreign dirt afterward, or plan the corrective commit up front. Either way, verify the landed bytes before building on them: diff `git show HEAD:<path>` against the intended content and read the commit's `--stat` deletions against the author's own hunks.

**Why:** witnessed 2026-10-28 (playbook repo, a learn run over the shared primary checkout): the constructed blob carried HEAD plus the run's two lesson edits only, but the pathspec commit landed the worktree copy, transplanting a peer session's uncommitted deletions of two landed witness blocks into history (caught by the commit's `--stat` reading 4 deletions where the own hunks had 1); base-branch immutability made the repair a corrective restore commit (`f69f12577`) re-adding both blocks, and the intended corpus state was reached only across the two commits. Second witness 2026-10-31 (playbook repo): even the plain `git add <path>` plus pathspec commit arm carries the same hazard on a shared checkout - the index is shared, so the add swept a peer session's staged deletions of the same path into the commit; caught the same way (--stat deletions vs own hunks) and repaired with a corrective restore. Pre-commit mechanical check on a shared checkout: `git status --short` staged column and `git diff --cached -- <path>` before any add. Third witness 2026-10-31 (playbook repo, an exec carrier run's landing): even the staged-column check is insufficient when the sweep source is the WORKING TREE - a plain multi-path `git add` swept a peer session's uncommitted working-tree edits (an unlanded fix plus its fixtures and doc-registry rows) authored between the run's file reads and the add; the `--stat` read missed it because the swept paths were whole-file changes the run had legitimately touched, and the sweep surfaced only through a downstream test suite at the landed HEAD and the focused review panel. So the shared-checkout discipline is two checks, not one: immediately before the landing commit, re-derive the changed-file set (`git diff --cached --name-only`) and diff it against the hunks you authored (a foreign path or a foreign hunk inside a shared path goes back to its owner session before the commit); and after any landing on a shared checkout, run the touched surface's test suite at the new HEAD before declaring the landing done - the suite is the catcher when the diff read is not. Fourth witness 2026-11-03 (playbook repo, the wrong-location authoring run's completion pass on main): the sweep needed NO add at all - two explicit `git add <own-path>` calls followed by a bare `git commit` consumed the shared index wholesale, landing a peer session's PRE-STAGED one-line edit in a path the run never touched; caught on the spot by re-reading `git status --porcelain` in the same message before reporting, and repaired with an attributing revert (`33707a7f9`) so the owner re-lands deliberately. The pre-commit check generalizes: on a shared checkout, ANY commit - not only landings - must be preceded by `git diff --cached --name-only` against the session's own authored set.

**See also:** #227 (a landing's recorded sha comes from the landing receipt: the verify arm); lesson 234's second witness (the sibling capture surprise: a pathspec commit landing the whole staged index); the index-blob construction practice for committing own hunks out of a foreign-dirty file; the commit-form decision table at learn Step 1.8's Commit rule (`agents/skills/learn/step-1-extract.md`, the invocation form this lesson's fifth witness dictated).

Second witness 2026-11-05 (playbook repo, memory-index-load-budget-consolidation execution): a soft-reset rebuild recomposed the archive commit by pathspec with only the renamed file and the deleted row named, silently dropping the staged living-path deletion half of the rename from the committed tree while it stayed in the index; `git ls-files` (an index view) masked the gap and only tree-level inspection caught the two-path state before landing. The family's verify arm is the operative defense both times: read the rebuilt commit's `git show --stat` against the intended tree delta - both halves of a rename are one delta - before building on it.

Fifth witness 2026-11-17 (playbook repo, a learn run's corpus commit on the shared primary checkout): the run staged exactly its own two hunks via `git apply --cached` and then verified `git diff --cached --stat` (13 insertions, 1 deletion) - and still issued the commit WITH a pathspec, which read the path's worktree content (20 insertions including a peer session's foreign lesson hunk) and ignored the verified index. The staged-diff verification passed because it verified the index; the pathspec commit never consulted it. Caught on the spot by the post-commit `--stat` vs own-hunks read and repaired within seconds by a soft reset that dropped the commit (the tip at reset time, verified immediately before) followed by the same hunk staging under a bare index commit, which landed exactly the verified 13+1. The rule's own pre-commit checklist did not include the commit-form check because the earlier witnesses all failed at the staging or add step; the failure moved downstream to the invocation form. The verify arm generalizes: on a foreign-dirty shared file, a pathspec commit is never the invocation - after staging own hunks, commit bare (index-only), then re-read `--stat` against own hunks before reporting.

## 291. A Record Field That Wants a Digest Is Authored Empty or With a Freshly Computed Value, Never With a Composed Plausible-Looking One

**Principle:** Family H (verify the real thing: re-derive from disk at the moment of use). **Shape trigger:** authoring a durable record (review record, receipt, manifest) whose template carries digest fields, while the derivation commands have not all been run yet.

**Rule:** when a record template's digest field cannot be filled from a command output already in hand, leave it empty (with an explicit `pending` note) or stop and run the derivation command before writing the record; never compose a value that merely looks like the right shape (a full-length hex string, a familiar commit prefix) to keep the record template complete. The composed value is worse than an empty field: it reads as evidence, passes format checks, and survives into history. The correction path is the same as the composition path - run the real command and replace the bytes before anything downstream reads the record.

**Why:** witnessed 2026-10-28 (playbook repo, an execution closeout backfilling an exec-review record): the authoring pass wrote a full-length `source_digest:` hex value into the record before any diff-digest command had been run, then self-audited the record, caught that the value was composed rather than derived, ran the real `git diff | shasum`, and corrected the line before the landing gate read it. Nothing downstream consumed the composed bytes, but the record was one gate failure away from citing a fabricated digest as review evidence.

**See also:** #89 (a value quoted from conversation context is not evidence - the transcription variant; this is the composition variant, where no source value ever existed).

**Distinguishing (range digests over a not-yet-existing range):** a real command can also produce a wrong digest when it runs before its input exists: witnessed 2026-10-28 (playbook repo, an exec-run code-family record): `git diff <base>...HEAD | shasum` was run before the staged work was committed, the range was empty, and the field filled with the empty-input digest; the fix is ordering, not composition - commit the range first, then derive the range digest, and re-check the field when the derivation order changes.

## 292. Prompt-Log Worktree Dirt Is Verified Against Its Own Description Before Any Commit Carries It

**Principle:** Family H (verify the real thing: read the diff, not the label). **Shape trigger:** a dirty or staged rolling prompt log described as a prune, cleanup, or residue to carry; any diff whose deletions exceed the described entries.

**Rule:** before a commit carries prompt-log changes, read the diff and check every removed entry or receipt-ledger line against its witness (a removal with its receipt in the same change, or the removal itself recorded in a landed commit); a rewrite that drops the header, whole entry sections, or receipt-ledger lines wholesale is corruption, not a prune - restore it from HEAD instead of carrying it, and record the refused carry. The description a carrier receives (operator wording, a note, a manifest row) is a claim to verify, not evidence; "surface instead of proceeding" applies exactly when the diff contradicts the description. Uncommitted ledger-corruption dirt left in a shared checkout is itself a hazard: unattended sessions commit dirt they did not author, so the restore-and-record is the safe terminal, never leave-and-report alone.

**Why:** witnessed 2026-10-28 (playbook repo, a closeout-completion session): the primary checkout carried uncommitted dirt rewriting PLAN-PROMPTS.md from its 407-line ledger (header, entry sections, and twenty receipt-ledger lines) to a three-line fixture-style stub, described to the session as "the PLAN-PROMPTS.md prune"; the session read the diff, refused the carry, restored the file from HEAD, and verified the full ledger intact. The sibling class is the 42610a0a2 freeze-revert repair (a stale-copy compose that silently restored pruned entries and dropped receipts - damage committed, then repaired by a corrective commit), and the land-worktree prompt-log audit wired 2026-10-28 (plan docs/history/plans/completed/2026-10-28-landing-gate-prune-audit-leg.md) now refuses the committed form; the uncommitted form has no gate, only this read-first rule.

**See also:** #44 (a receipt lives where its auditor parses - the receipted-removal grammar this rule verifies against), #290 (unattended commits sweep foreign staged bytes - the reason leave-and-report is not the terminal).

## 293. Primary-Checkout Dirt Byte-Equal to a Landing's Parent Is a Dead Peer Landing's Stale Snapshot; Restore From HEAD and Leave the Peer's Branch Alone

**Principle:** Family H (verify the real thing: re-derive from disk before acting on a hypothesis). **Shape trigger:** after a concurrent peer run dies mid-landing, uncommitted staged-plus-worktree edits appear in the shared primary checkout whose content looks like a revert of the just-landed work.

**Rule:** diagnose suspect primary-checkout dirt before draining it: byte-compare the dirt against the suspect landing's parent image (`git show <landing>^:<path>` against both the index and worktree bytes). Byte-equality proves the dirt is the dead run's stale pre-landing snapshot (its abandonment froze the primary mid-landing), not a live peer's work; the drain is `git restore --source=HEAD --staged --worktree <paths>` (HEAD already holds the landing, so the restore removes only the stale snapshot), followed by re-running the gates the touched paths feed. Never delete the dead run's branch or residue as part of the drain: a stale claim plus vanished state is not proof the run is dead, and its own closeout owns its artifacts.

**Why:** witnessed 2026-10-29 (playbook repo): right after a landing completed, the primary checkout held a staged revert of that landing's instruction wiring across three files; byte-equality against the landing parent's image proved it was a concurrently-dying peer landing's stale snapshot (its merge-lock hold was abandoned and self-reclaimed), and the restore-from-HEAD drain left the pins suite passing with no peer state touched.

**See also:** #292 (dirt is verified against its own description before any commit carries it - the same read-first discipline, carried shape), #290 (unattended commits sweep foreign staged bytes - the reason the drain cannot wait).

## 295. Prove a Landing Delta by Owned-Path Byte-Identity Instead of a Doomed Replay

**Principle:** Family H (verify the real thing: the delta proof is about the end state, not the commit chain). **Shape trigger:** a landing step wants a rebase onto a moved base whose tip already carries the branch's certified content.

**Rule:** when the rebase exists only to prove the branch's delta and the branch's owned path set is small and closed, prove the delta directly: byte-identity or tree equality of every owned path between the branch tip and the base tip, then skip the replay and record the proof. A multi-commit replay onto a base carrying the branch's content conflicts at every replayed commit even when the end state is byte-identical, and each manual resolution is a fresh corruption surface.

**Why:** witnessed 2026-10-29 (playbook repo): an authoring closeout's branch held thirteen plan-edit commits while the base's certification checkpoint already carried the certified bytes; the replay conflicted at the first commit and would have conflicted at all thirteen, so it aborted and the landing recorded the zero-delta proof (one owned path, identical sha256 at branch tip and base tip), with the teardown sweeps running over the checkpoint commit.

**See also:** #123 (a squash landing absorbs the branch; post-landing branch work rebases as a reset - the refresh context this rule's proof-only context is distinct from), #277 (a conflict-free rebase onto a moved base still stales the delta digest - the digest-re-derivation this proof feeds), #73 (the consumed-branch fact behind the tree-equality deletion arm - the same proof at the teardown boundary).

## 298. A Gate Refusal's Cleanup Can Revert Your Uncommitted Edits

**Principle:** Family H (disk truth: a failed command's cleanup path is part of its side effects, so the working tree is re-derived from disk after any refusal). **Shape trigger:** an edit applied before a refused guarded commit is reported absent by a follow-up grep, or the retry says "nothing to commit".

**Rule:** when a guarded commit tool refuses, assume its refusal path may run owned-delta cleanup over the working tree. Re-read the target files from disk before re-applying your edits. Do not trust a post-refusal grep that reports your edit absent: after a revert it faithfully reads HEAD, which is exactly what your edit's absence looks like. Re-apply mechanically (a scripted string replace, not a remembered patch) and re-verify before the next attempt.

**Why:** witnessed 2026-10-29 (playbook repo): a refused done commit's owned-delta cleanup reverted the session's uncommitted queue-freeze edit; the follow-up grep showed the frozen line still at HEAD and only the tool's "nothing to commit" error revealed the edit was gone; a scripted replace re-applied it and the commit landed.

**See also:** #284 (a mutation check's HEAD restore destroying uncommitted own edits - the sibling self-destruction arm, a cleanup step scoped to nothing it created).

## 300. An Exclusion Filter Keyed on the Audited Token Deletes the Match Class

**Principle:** Family H (verify the real thing: an audit's clean result is evidence only when the query could have surfaced the violation). **Shape trigger:** a defect-hunting grep reads suspiciously clean, and its pipeline carries an exclusion stage keyed on the token family the audit hunts.

**Rule:** an audit query that enumerates violations must not carry an exclusion stage keyed on the audited token family: the sought lines contain the token too, so the exclusion deletes exactly the match class and the audit reads clean over a standing defect. Run the hunt query unfiltered and read every line (or filter only after counting, for presentation), and treat a zero-hit result from a filtered pipeline as unproven rather than clean.

**Why:** witnessed 2026-10-29 (playbook repo, ad-hoc exec run): the pre-landing sweep for dangling reciprocal Cluster pointers piped through an exclusion naming the covered sibling's slug; the dangling pointer lines themselves quoted that slug, so both were filtered out and the sweep read clean until the review panel's Medium finding named both pointers, and the re-run without the exclusion listed them immediately.

## 303. A Multi-Site Prose Fold Adds a Same-Scenario Agreement Check Across Its Touched Sites

**Principle:** Family H (verify the real thing, not the abstraction: each site's pin passing is not the agreement; the agreement is one concrete scenario producing one outcome at every site the change touched). **Shape trigger:** a change that lands one duty or classification as paying folds into several operative prose sites (sibling modules, or two clauses of one file), validated by per-site greps, absence pins, or a pins suite.

**Rule:** before calling such a change green, derive one concrete scenario through every touched site and compare the outcomes (for a deferral/override classification: an interactive session with a live directive, walked through each module's sentence; for an enumeration: one item, checked against both the enumeration that admits it and the clause that excludes it). Fix disagreements at the site the owning contract names, and keep the scenario as the check the next fold over the same sites re-runs. Per-site greps verify that literals are present or absent; they cannot see that two green sites give opposite answers for the same case.

**Why:** witnessed 2026-10-29 (playbook repo, an execute-plan Task 1 folding the stop-before-exhaustion park arm across seven maintenance modules): both round-1 blocking findings were self-contradictions inside the change's own hunks while every grep and the pins suite were green. The zcode.md deferral sentence classified three pauses as overridable where decisions.md's integrity-defer rule made two of them unconditional, and the state-file.md writer enumeration admitted a budget_pause record as a write mode the same edit's other paragraph forbade. The intermediate reviewer derived the scenario the validation set never ran. Re-witnessed 2026-12-03 (playbook repo, the primary-resolution-landing-checkout run): the implementation matched the plan checkbox verbatim and every gate ran green, and the round-1 contract-docs reviewer still derived the live runtime state the witness enumeration excluded (a budget-paused run) that no validation command exercised.

**See also:** #291 (evidence is derived, never composed; the agreement derivation is the derived form a green grep set does not give you), #292 (read the changed text itself, not its description; the same read-first discipline applied across sites instead of within one).


## 304. A Needle-Restating Change Proves Its Validator Blast Radius by Running the Pre-Change Validator Against the New Tree

**Principle:** Family H (verify the real thing, not the abstraction: "the suite passes" does not say which pins the change touched, and a needle restated in the validator can silently vacate a second pin that still names the old wording's target). **Shape trigger:** a change that edits a pins-suite (or any validator's) needle, its region scoping, or the operative text a set of needles matches.

**Rule:** when a change restates a validator needle, run the PRE-change validator copy against the POST-change tree (process substitution or a scratch checkout; the validator must stay read-only on the tree) and read its failure list: exactly one failing entry, the intended restatement target, proves no other pin silently depended on the old wording; a longer list is the real blast radius and every extra entry needs a deliberate disposition before the suite is made green. Then run the post-change suite for the green. The pair of runs is the evidence; either alone hides the class - green-only hides the vacated twin, red-only hides which entry was the intended one.

**Why:** witnessed 2026-10-29 (playbook repo, an execute-plan Task 2 amending the maintenance pins suite's execution-lane stance span pin): the differential run (HEAD pins script vs current tree) returned exactly the one intended failing pin, proving no other pin carried a cap-wording literal that the five-site text sweep could have silently vacated, and the variant-grep sweep for evasive spellings came back clean beside it.

**See also:** #303 (same-scenario agreement across a fold's touched sites; this lesson is the validator-side twin: enumerate what the change touched in the validator, not only in the text), #227 (verify from the receipt/commit, not the staging step).


## 305. Digest Verification Binds to the Invoking Checkout's HEAD, and a Selection Record's Digest Is the Selection-Filtered Digest

**Principle:** Family H (verify the real thing, not the abstraction: the same digest function produces different true values depending on which repo HEAD and which byte scope it is pointed at, so a correct-looking verify can pass against nothing). **Shape trigger:** a workflow step that verifies a review or receipt record's source digest, or that records a digest for a diff-derived review record.

**Rule:** run a record's digest-verify subcommand from the checkout whose HEAD the digest was computed against (the run worktree during execution, not the primary checkout after a boundary), and take the recorded digest from the same selection machinery that defines the record's reviewed scope - the filtered digest, not the raw diff byte hash - unless the record's contract explicitly pins the raw form. An empty-input hash result is the tell that the verify ran against the wrong HEAD: it means the delta against that HEAD was empty, not that the record matches.

**Why:** witnessed 2026-10-30 (playbook repo, an execute-plan Phase 3 code-review closeout): verify-digest first ran from the primary checkout against an empty delta and reported a hash of empty input; and the record's source digest was initially drafted as the raw diff sha before the selection tool's own filter-scoped digest was used, which is what the staging validator actually compares.

**See also:** #227 (verify from the receipt/commit, not the staging step), #54 (helper argument contracts differ between landing modes; the same read-the-actual-contract discipline applied to digest scope).


## 306. A Dispatch-Blocked Review Panel Lands as an Inline Focused Record That Describes What Actually Ran

**Principle:** Family H (verify the real thing, not the abstraction: a review record is an execution claim, and a record claiming workers that never ran is a false claim even when the underlying review was real). **Shape trigger:** a review round whose worker dispatch channel fails outright (provider refuses every launch), forcing the round to run in the parent session.

**Rule:** when subagent dispatch is blocked and the round runs inline, record the round honestly in the review-record grammar: `panel_mode` "focused" with a `selection_reason` naming the dispatch block, `workers_launched` equal to the lenses actually executed, and `material_lens_set` scoped to exactly those lenses, so the "yes" verdict rests on clean coverage of the executed set rather than an unexecuted full roster. Never accept a producer template's full-panel default over what happened; reshape the sidecar and iterate on validator refusals (coverage vocabulary, lens coverage, exact coverage line) until the record validates while staying true. Pair the inline pass with mutation evidence: neuter each guarded mechanism, watch a named test fail, restore, and cite the pair in the record.

**Why:** witnessed 2026-10-29/30 (playbook repo, an execute-plan Phase 3 round): all dispatch attempts were provider-refused, the two-lens review ran inline in the parent session, and the producer's default sidecar claimed a five-worker full panel that never ran; the sidecar was reshaped to focused/2-lens with the block named in `selection_reason` and the material lens set scoped, hard validation then passed with zero degraded warnings, and the canonical identity-qualified round name was adopted via the selection oracle (which returned "reuse" on digest match, binding the record to the round).

**See also:** #286 (a subagent inactivity timeout is not a termination proof; the same verify-what-actually-happened discipline applied to worker liveness), lesson #65's chain-rule witness (a record's self-heal status is the truthful state, "unused" when the arm went unused; the honesty grammar is the same family).

## 309. A Vendored-Twin Byte-Pin Test Judges the Primary Checkout's Uncommitted State
**Principle:** Family H (verify the real thing, not the abstraction: a pin that reads a runtime-deployed twin compares against the deployed bytes, which track the primary working tree, not the committed tree). **Shape trigger:** a vendored-twin equality pin failing in a run worktree while the run's diff touches no twin file.

**Rule:** when a twin-equality pin fails and the run's changed-file set excludes the pinned file, diagnose the twin's sync source before rebasing: resolve whether the deployed twin tracks the primary checkout's committed blob or its uncommitted working tree. A peer session's in-flight uncommitted edit to the pinned file is mirrored into the twin on sync, and the pin fails in every worktree until that edit lands; the remedy is wait-for-landing (or landing first), never editing the twin, the validator, or the run's own copy.

**Why:** witnessed twice 2026-10-30 (playbook repo): a run worktree's vendored-twin pin failed twice; the first failure was real base staleness (the twin matched main, the worktree predated main's update) and a rebase fixed it; the second survived the rebase because a peer session held an uncommitted edit to the pinned skill file in the primary checkout and the twin had synced to those in-flight bytes. Byte-hash comparison of twin vs main blob vs primary working file separated the two cases in one step.

**See also:** #304 (validator blast radius; the same prove-it-before-you-blame-it discipline).


## 310. Repair a Legacy Review Record Only From Its Own Recorded Prose

**Principle:** Family H (verify the real thing, not the abstraction: a closeout gate reads the owned record set as it stands on disk, and a repaired record may attest only what its own bytes already say). **Shape trigger:** a landing or closeout sweep that validates every record a run owns (not only the round being landed), over a record family that spans an older grammar.

**Rule:** budget closeout time for the whole owned set: the review-staging gate reads every owned record, so a legacy-shaped sibling refuses the landing like the current round's record. Repair each legacy record by deriving every missing field from that record's own recorded prose (a finding's consequence, reachability, blast radius, and confidence from what its text already argues; its pattern owner from the lens it was written under; its triage outcome from its recorded disposition), never by composing plausible values. Where a field has no source (a usage mint pair), mint it and disclose the post-hoc mint in the record. Expect the retroactive couplings:

- finding ids are bare integers; a round-suffixed id parses as glued digits (`F1r4` reads as 14);
- per-worker budget excess moves to the record's overflow, with counts and triage outcomes restated;
- chain state is retroactive: once the chain start becomes valid, later rounds' self-heal state flips from `unknown` to `unused` (unknown is legal only while prior evidence is unavailable).

**Why:** witnessed 2026-10-29/30 (playbook repo, an execute-plan closeout): the done sweep's review-staging gate refused the landing on the run's owned prior records: the four code-review rounds at 116/116/92/32 errors, plus grammar gaps in the design review and the plan-review record. All were repaired to a hard-validator pass: fields derived from each record's own prose, overflow normalization, post-hoc mint pairs disclosed in usage notes, and later rounds' self-heal states flipped to `unused` once the chain start's repair made prior evidence valid.

**See also:** #30 (build a record from the validator's checks; the multi-record legacy-grammar variant), #291 (a field is derived or left empty, never composed; here extended to every per-finding field), #65 (run id immutable after r1; chain state is retroactive), #175 (census every appended entry; here census the whole owned set), #308 (mirror the owned set to the primary home before worktree removal; the durability half).
## 322. Prove a Serializer-Owned File Round-Trips Before Hand-Editing It

**Principle:** Family H (verify the real thing, not the abstraction: the "machine-maintained" label is the abstraction; the round-trip diff is the real thing).

**Trigger:** about to hand-edit a data file whose canonical form a serializer defines (a registry, lockfile, or generated config with one canonical dump function).

**Rule:** first run the serializer over the current bytes and diff. A mismatch is pre-existing drift, not a property of your edit. Never re-serialize inside a semantic edit: the drift rewrites unrelated siblings' bytes and smears the diff. Never let textual insertion become the standing practice either: every future editor inherits the constraint. Land a normalize-only change first - serializer output over current content, nothing else - then edit on the round-tripping base. Shape validators do not see key order, so a green check proves nothing about the round-trip.

**Why:** witnessed 2026-10-30 (playbook repo, agent-type-affinity plan Task 2): registering a blocker in the machinery registry surfaced that the file no longer round-trips under its writer's sorted-keys dump - three removals rows carry unsorted keys. The entry went in as a textual tail insertion; the drift went to a backlog row (docs/history/backlog/2026-10-30-machinery-registry-canonical-serializer-non-round-trip.md).

**Why (second witness):** witnessed 2026-11-20 (playbook repo): the registry regressed to non-round-trip again after the 2026-10-31 normalization; a maintenance landing inserted rows textually with unsorted keys from `duty:producer-exec-record-grammar-warning` onward, and no gate reads key order, so `machinery_inventory.py --check` stayed green over the drift. The authoring run's fallback (targeted in-place edit preserving the on-disk form, deviation recorded as a plan assumption) is this rule's prescribed behavior; the regrowth is filed as a backlog row.

**See also:** #320 (the same-run re-derivation discipline for machinery-gate state; there the red set, here the byte shape).

## 470. Verify the Provenance of a Pre-Existing Session-Dir Baseline Before Capture-Once or Default-Lookup Adoption
**Disposition (renumbered 2026-11-16):** this lesson landed as a duplicate `## 337.` (two-owner race 2026-10-31, both owners numbering concurrently; the fixture-derivation lesson keeps #337) and was renumbered to 470, keeping the earlier #337 stable.

**Principle:** Family H (mechanics: run-artifact paths keyed only by plan slug are shared across run kinds - the authoring closeout and a later execution run of the same plan resolve the same `{tmp_dir}/execute-plan/<slug>/` directory, so a capture-once guard ("skip if present") and a gate's default manifest lookup happily adopt the foreign run's bytes).

**Trigger:** starting an execution run whose plan-slug session directory already exists in the primary checkout with `closeout-baseline.json` / `closeout-migration.json` from a completed authoring run.

**Rule:** before the Phase 0 baseline capture or any closeout gate resolves a pre-existing artifact at the canonical session-dir path, verify provenance from the file itself: the baseline's captured checkout against this run's worktree, the migration manifest's recorded branch/worktree against this run's identity, and mtimes against the run start. Foreign-run residue is relocated to non-colliding names beside the canonical path (records preserved, never deleted; the default lookups then resolve only this run's artifacts) before the fresh capture runs.

**Why:** witnessed 2026-10-31 (playbook repo): a 2026-10-30 plan's primary session-slug dir carried the completed authoring run's baseline (1.6 MB, captured from a since-removed worktree) and its migration manifest (naming the removed authoring branch); the capture-once guard would have adopted the foreign baseline and the closeout gate's default `--migration-manifest` lookup would have read the foreign manifest at teardown. Both relocated to `*.authoring-<date>.bak` names; the run captured its own fresh baseline. Discovery itself rode a truncated `ls | head` survey that had first reported the slug dir absent - lesson 130's shape, caught before harm.

**See also:** 130 (absence signals need untruncated or exact-match probes), 269 (the one-baseline capture-once discipline this check protects), 315 (a stale closeout manifest blocks teardown; mark, never delete), 319 (a baseline can sit in the wrong checkout). Second witness 2026-10-31 (playbook repo, completion-pass execution run over an already-executed plan): the new run's Phase 0 bootstrap did not adopt-and-relocate but **overwrote** the prior run's session-dir `manifest.md`, `briefing.md`, and `closeout-baseline.json` outright (the fresh manifest was written before the pre-existing files were noticed), destroying the prior run's scratch state; the durable evidence survived only because it lives outside the session dir (the exec-review record and the landing commit). The check is therefore bidirectional: before ANY write into an existing plan-slug session dir, relocate the foreign bytes first - provenance verification protects adoption, and a write-path pre-check protects against clobbering.


## 339. Discharge the Resume Carrier You Armed Before Resuming the Run In-Session

**Principle:** Family H (verify the real thing) applied to scheduling primitives: an armed automation is a live mutation waiting to fire, not a record.

**Trigger:** any session that armed a one-shot resume/pause carrier and then recovers the blocked work itself (manual resume, early wall lift, operator nudge).

**Rule:** before resuming the blocked run in-session, delete or disarm the carrier you armed for that resumption; an armed resume payload delivered into a second session while the origin session is live creates a two-owner race over the same execution claim, run worktree, and landing. When the delete primitive is absent from the session's toolset, record the armed id in the run manifest as a parked duplicate-in-waiting and let the carrier-born session's own re-observation (live-session discovery ladder) route it to re-observe rather than re-execute.

**Why:** witnessed 2026-10-31 (hard-mode-clause-pointer-residuals exec run): the origin session armed a 110-minute resume carrier at the quota wall, the wall lifted early, the origin session resumed and drove the run through review rounds in-session, and the carrier fired mid-run; the carrier-born session staged the archive/landing while the origin session was writing review records, and the race resolved benignly only because both sides re-observed from disk (the origin session stopped at the staged-archive discovery and handed off; the carrier-born session's working-tree squash absorbed the origin session's uncommitted completion-pass amendments). See also lesson 127 (probe-first) whose discharge clause this lesson extends to the origin-session resume path.

## 340. Durably Record a Review Round's Findings Before Any Fix or Pause Leg

**Principle:** Family H (verify the real thing) applied to review handoff: findings that exist only in conversation or as a summary line are not evidence a successor can fix against.

**Trigger:** any session that receives a review round's findings and then pauses, dies at a usage wall, or hands off to a fix worker.

**Rule:** before launching the fix leg or ending the session, write the round's findings to their durable record (the review record or the run manifest's full finding bodies, not titles alone); a successor that inherits only finding titles must re-derive them with a fresh verification pass and treat the re-derivation as the review of record, refuting as well as confirming each inherited title.

**Why:** witnessed 2026-10-31 (resume over a quota-dead execution run): the dead session's round-1 review returned four findings but recorded only their titles in the run manifest before dying at the fix-worker launch; the resume session could not fix against titles alone and had to re-run the review fresh, which confirmed three findings (each reworded to the actual on-disk defect) and refuted one - the lost record cost a full re-review and nearly let a refuted finding drive a code change. Duplicates the family of writing the landing receipt before the lock (see #100's receipt rule) at the review-handoff boundary.

**See also:** #225 (write the review wave record pair before the wave boundary pause), #260 (durable primary-home record pair before interrupt-prone boundaries and takeover landings), #401 (persist orchestrated review worker returns on arrival before synthesis).

## 341. Verify the Diff Surface After Any Delegated Reviewer Returns

**Principle:** Family H (verify the real thing) applied to worker delegation: a worker's brief is not an enforcement mechanism.

**Trigger:** any session that dispatches a delegated reviewer (or any read-only-briefed worker) over a working tree with uncommitted work.

**Rule:** after a delegated reviewer returns, inventory the working tree (`git status --porcelain` + diff) and classify every changed path as own-authored or worker-authored before staging anything; a read-only-briefed worker that nonetheless authored files leaves edits that would otherwise ride the next commit unacknowledged. Adjudicate each such edit explicitly: keep it with a recorded disclosure (and re-run the affected gates), or revert it - never fold it silently.

**Why:** witnessed 2026-10-31 (same run as #340): the reviewer subagent, briefed read-only, also authored a regression test and a fixture edit beyond its report; the overstep surfaced only when the orchestrator's post-fix `git status` showed a third modified file, and the test was kept with a disclosure and a full suite re-run. The defect class is silent co-authorship: the edits were on-topic and green, which is exactly why an unverified fold would have been invisible.


## 351. An Uncommitted Authored Edit in a Shared Primary Rides a Peer's Whole-File Commit

**Principle:** Family H (attribution is written to be read by history; git commits by path, not by hunk ownership).

**Why:** witnessed 2026-11-01 (playbook repo): two learn sessions authored the project lessons corpus concurrently; the faster session's explicit-path commit landed its own hunks together with the other session's uncommitted lesson and witness append, so the absorbed lesson (349) is durable and byte-correct on main but attributed to a commit subject naming only the absorbing session's work, and no `committed:` receipt names it. The stager-side own-edit check (lesson 134) protects against staging foreign hunks; nothing protected the authored-but-uncommitted side. Re-witnessed 2026-11-13 (sanctioned variant, playbook repo): an operator-approved joint carry landed one session's two rolling-log entries via a parallel session's learn commit whose subject names neither entry; the pre-carry worktree blob id recorded before the carried write and a post-landing `git log -1` plus blob re-derivation identified the true witness commit per this rule's re-derive duty.

**Rule:** in a checkout shared with live peers, commit authored corpus hunks in the same bounded span as the gated write (marker, edit, scan, commit), or record their blob ids (`git hash-object`) so swept content stays attributable; after any parallel commit lands on a file this session edited, re-derive what actually landed (`git log -S` on an authored span) before reporting the receipt.

**See also:** lesson 290 (a pathspec commit lands the path's working-tree bytes), lesson 134 (the stager-side own-edit check), lesson 349 (the recording surface owes the routing, the same session's other capture).

## 352. Derive an Interrupted-Manifest Census From the Full Listing Under the Classifier's Own Predicate

**Principle:** Family H (verify the real thing: a residue count is a measurement, and every shortcut view substitutes a different predicate for the classifier's own).

**Trigger:** a drain or survey turn censuses undisposed interrupted manifests from the boundary classifier's listing (one line per manifest: `root_matches_current_repo`, `lock`, `dispositioned`, `adopted`, `created`) instead of classifying per record.

**Rule:** (1) Derive every count from the FULL listing through an AND-chain over all three state fields (`root_matches_current_repo=no`, `dispositioned=no`, `adopted=no`); a tail window undercounts, a one-field or two-field grep overcounts. (2) `adopted=yes` lines are adoption-terminal, not residue: they never enter the drain census. (3) Live-root lines route to proposal-only resume or adopt, never into the dead-root count. (4) A growth alarm compares only predicate-stable numbers: recount under the current AND-chain before declaring growth against an older census. (5) Quote field names and separators from the listing's current bytes; a remembered grammar matches nothing and reads as a clean zero.

**Why:** witnessed 2026-11-01 in a scheduler-turn drain: a tail window showed 3 undisposed manifests where the full listing held 5 dead-root residue lines; the post-drain raw grep returned 7, 2 of them `adopted=yes` adoption-terminal lines; a same-day recount briefly returned 0 on comma separators the listing has never used. The census recorded only the AND-chain recount (pre-drain 5, post-drain 1, the persistent witness-refused head).

**See also:** lesson 45 (a boundary's live root is its checkout match), the user-level corpus's lesson 540 (why adopted lines exit the census), the user-level corpus's lesson 541 (a truncated listing is not an absence verdict: the presence/absence twin).

## 353. A Lock Acquire's Success Is Read From Its Captured Output, Not From a Wrapped Conditional's Exit Status

**Principle:** Family H (verify the real thing: an operation's effect is proven by inspecting its captured output, and a wrapper's exit status can pass while the effect never happened).

**Why:** the dated witness narratives (2026-11-01 through 2026-11-08, three witnesses) moved to docs/history/lessons-narratives.md Lesson #353 (eval-acquire fail-open witnesses).

**Rule:** capture an acquire command's stdout into a variable first, verify the lock directory and token fields are non-empty in that captured string, and only then evaluate it into the environment; never write a conditional that wraps `eval "$(cmd)"`, because an empty substitution is a silent pass, not a proof the hold was taken. The same discipline applies to any wrapper whose contract is "print export lines": emptiness of the captured output is the refusal signal, checked explicitly before the dependent steps run.

## 354. A Whole-File Baseline Migrate Can Clobber the Destination's Newer Tracked Files

**Principle:** Family H (verify the real thing: a baseline-relative carry moves whole-file bytes, not deltas, so it can silently revert destination-side content that is newer than the baseline).

**Why:** witnessed 2026-11-01 (playbook repo, an exec-run closeout): invoking the closeout migrate with a foreign worktree checkout as its baseline copied that worktree's stale copies of shared tracked corpus files (the project lessons corpus and the document registry) over the primary checkout's newer bytes and staged them, silently reverting peer content that had landed on the primary mid-run. The clobber was repaired by unstaging and restoring the affected tracked paths from HEAD, then re-validating the registry still held this run's landed rows.

**Rule:** before running a baseline-relative migrate from a foreign checkout, diff the baseline's versions of the destination's shared tracked files against the destination's HEAD and refuse (or re-capture the baseline) when the baseline is older; after any migrate run, inspect its staged set and revert every tracked-file hunk the migration did not author, treating any staged entry outside the migration manifest's own outputs as a clobber to undo before continuing. A clean exit from the migrate proves the carry ran, never that the destination was not rewound.

## 356. Never Rebuild a Stale-Base Branch With `reset --soft`

**Principle:** Family H (verify the real thing: a rebuilt commit must be verified as a tree, and a soft reset's success says nothing about which tree the new commit carries).

**Trigger:** a landing refuses on a stale base while the run's own work sits in uncommitted edits or unrebased local commits, and the fix is rebuilding the branch onto the moved tip.

**Rule:** do not rebuild via `git reset --soft <tip>` plus a re-commit: soft reset moves the ref but keeps the pre-reset index, so the rebuild commit silently carries the stale fork tree, and the squash landing applies it as a diff that rewinds every peer landing the tip gained. Rebuild the tree instead: `git reset --hard <current tip>`, cherry-pick the run's own commits, then verify the candidate against the tip on foreign paths (only the run's own paths may differ) and re-run the pre-landing verifications before retrying.

**Why:** witnessed 2026-11-01 (playbook repo, an authoring run's landing): a stale-base refusal was "recovered" by a soft reset plus re-commit, producing a clean-looking commit whose tree was the old fork point; the rewind was caught by inspecting the candidate tree pre-landing, and the hard-reset-plus-cherry-pick rebuild passed the same checks first try. See also #243 (the cherry-pick re-land is the standing recovery shape), #354 (same family: whole-file carries revert newer destination content).

## 357. Gate a Covered-Flip on Its stdout Lines, Not Its Exit Status

**Principle:** Family H (verify the real thing: a partial flip reports itself on stdout while exiting zero, and a format-sensitive grep can confirm a flip that did not happen).

**Trigger:** a landing closeout flips backlog origins to covered with the origins checker's mark-covered mode, over a backlog that mixes row formats.

**Rule:** after a covered-flip, gate on the printed per-origin `covered:`/`skip:` lines and the final marked count, never the exit status alone (the mode's documented contract is exit 0 on no-op-with-skips). Pre-flight each origin for a `Status:` header before flipping: the hardening-note row format ships without one and must gain `Status: open` first. Verification greps over origins must match both field forms: plain `Status: covered` and the bold `- **Status:** covered` form the transfer-in mirror writes.

**Why:** witnessed 2026-11-01 (playbook repo, an authoring run's landing): one of two origins was skipped for a missing header and the skip surfaced only on reading stdout; the first verification grep false-negatived on the bold form. See also #353 (the same exit-status family on lock acquires).

## 359. A Cited Landing Sha Is Verified by Ancestry, Not Existence

**Principle:** Family H (verify the real thing: a landing citation is proven by reachability from the base branch, and object existence is not reachability).

**Trigger:** consuming a plan line, record, or code comment that cites the landing commit of a past change, when the cited sha was taken from run telemetry or a sibling record instead of derived from the base branch's own history.

**Rule:** a squash landing keeps the pre-rewrite objects in the object store, so `git cat-file -e <sha>` succeeds on a dangling pre-rewrite twin and an existence probe certifies a citation that never landed. Before repeating or building on a cited landing sha, run `git merge-base --is-ancestor <sha> <base-branch>`; derive the true landing sha from the base branch's history or the origin row's covering commit, never from a worktree record. A twin that fails the ancestry check is replaced by the ancestor whose subject matches, and every citing span is corrected in the same change.

**Why:** witnessed 2026-11-01 (playbook repo, an authoring run's confirm round): a plan's defect narrative cited the landing sha of the partial-arm incident it documented; `git cat-file -e` passed while `git merge-base --is-ancestor` failed, proving the citation a pre-rewrite twin of the live landing the origin row names; the plan folded the correction in three places before freeze, and the same dangling sha survives in a code comment the run flagged out of scope. Second witness 2026-11-02 (playbook repo, an execution run): a plan's seed shas came from a divergent peer execution lineage (neither an ancestor of the base branch), so the run could not anchor against them at all; the remedy generalized the twin-substitution arm to byte-identity: verify the peer-lineage object's blob equals a main-ancestry twin per record (`git show <sha>:<path>` compared byte-wise), substitute the ancestry-passing twin, and record the substitution at the constant and in the archived plan's disposition, never silently.

**See also:** #132 (committed text names paths and dates, never branch-local shas: the authoring-side twin), #169 (the row-citation rot this extends to commit identities).

## 360. Re-Run Pre-Compaction Decisions on Fresh Reads Before Executing Their Writes

**Principle:** Family H (verify the real thing: the decision inputs as they stand at execution time, not as a pre-compaction summary carried them).

**Trigger:** resuming from a context compaction with a queue of prepared writes (a park, a carrier arm, a state edit) whose decision inputs were read before the compaction.

**Rule:** a summary's queued decisions are conversation context, not disk evidence; the standing precision rule that governs quoted values governs the session's own pre-compaction conclusions too. Before executing any queued write, re-run that decision's own gates over fresh reads: the state file's current decision and pending_dispatch fields (a sibling carrier may have completed or re-shaped the mandate), the probe the decision cited (a provider window can roll mid-turn), and any lock the write contends. A gate result that flips kills the queued write; record the flip instead of writing the stale plan.

**Why:** witnessed 2026-11-01 (playbook repo, an automation-born author turn resumed from compaction): the pre-compaction plan queued a stop-before-exhaustion park plus a timed resume carrier, computed from a 97-percent probe and an unclaimed mandate read about 90 minutes earlier. At the write boundary a fresh state read showed a parallel carrier had already completed the mandate and landed it, so nothing remained to park, and a fresh probe showed the five-hour window had rolled mid-turn (57 percent used, the reset re-keyed about two hours later than the recorded one), so the resume carrier would have been a duplicate-in-waiting over a live loop. Both queued writes died to the two fresh reads; executing either would have polluted pending_dispatch and armed a pointless carrier.

**See also:** #127 (probe the live boundary before riding a recorded reset; the quota-axis remedy this lesson re-applies at compaction resume), #13 (re-derive the work item's unclaimed state before a long run's final write; the same discipline pointed at the session's own decision outputs), #7 (re-derive inventories from live bytes at execution start).

## 362. A commit:path Existence Probe Exits 128 for a Missing Path, Not 1

**Principle:** Family H (verify the real thing: a subprocess probe's failure modes are enumerated from the tool's contract, not assumed two-valued).

**Trigger:** scripting a history walk that resolves `<commit>:<path>` blobs per commit (rev-list loop feeding `git cat-file -e` / `git show`) where some commits legitimately predate the path.

**Rule:** `git cat-file -e <sha>` is two-valued (0 exists, 1 missing), but the `<commit>:<path>` form is three-valued: a path absent from the commit's tree exits 128, and `subprocess.check=True` turns that ordinary shape into a crash mid-walk. Existence guards over commit:path operands must branch on returncode (`== 0` present; any nonzero for the expected-missing case) and skip the entry, and the guard belongs on parent-record lookups too, not just the head lookup, since older commits fail first. Verify the exit code against the tool, never against the surrounding test's expectations.

**Why:** witnessed 2026-11-02 (playbook repo, an execution run's test rework): a rev-list walk resolving per-commit record blobs crashed with returncode 128 on the first commit whose tree predated the record file; the fix guarded both the commit lookup and the parent-record lookup with returncode checks, after which an absent-blob entry was skipped instead of raising. Note the sibling trap: `cat-file -e` on a bare sha exits 1, so the same guard written for the sha form is wrong for the path form.

**See also:** #359 (existence is not ancestry for a bare sha; this lesson covers the exit-code axis of the same probe family).
## 363. A Target-Checkout Ownership Preflight Runs After the Landing That Moves the Ref

**Principle:** Family H (verify the real thing: the preflight reads the target checkout's working tree, and the target only holds landed bytes).

**Trigger:** composing an authoring run's closeout legs in one chain and running the worktree-removal preflight while the plan still lives only on the unlanded branch.

**Rule:** the removal preflight (`worktree_closeout_migrate.py owned-files-clean --expect-plan`) refuses when the owned plan's byte-identical copy is absent from the target checkout at the same repository-relative path. For a plan authored in the worktree, the primary checkout cannot hold that copy until the landing moves the ref and the checkout updates, so a pre-landing preflight run refuses by construction and no pre-landing retry can pass. Order the closeout land-first: land, then run the preflight, then remove the worktree. A pre-landing refusal naming the owned plan as missing from the target is an ordering signal, not a worktree defect to repair.

**Why:** witnessed 2026-11-01 (playbook repo, an authoring run's closeout): the preflight ran ahead of the landing leg and refused with the plan missing at the primary; the remedy was reordering the legs (land, then preflight), after which the identical preflight invocation passed unchanged.

**See also:** #359 (post-landing facts: a landing citation is certified by the landed history, not the worktree), #43 (the per-call shell that makes each closeout leg its own cwd context).

## 364. A Suite Measured Above the Shell Foreground Cap Runs in the Background From the First Attempt

**Principle:** Family H (verify the real thing: the command's actual runtime against the shell's hard foreground cap, before choosing the launch shape).

**Trigger:** about to run a repo validation command that is a full fixture-heavy suite (here: the done-gate pair `scripts/test_done_sweep_gates_lib.py` + `scripts/test_done_run_wrapper.py`) whose duration a prior run has already measured above the cap.

**Rule:** the shell's foreground timeout caps at 600 seconds and cannot be raised past that, so a suite measured above it is unrunnable in foreground by construction. Launch such a suite as a background shell on the first attempt and read the pass/fail counts from the output file the tool names; do not spend a foreground attempt discovering the cap, and do not treat the timeout event as evidence about the suite's outcome.

**Why:** witnessed 2026-11-01 (playbook repo, done-setup-staging-doc-foreign-arrival-default Task 1): the plan's full-suite validation command (633 tests plus subtests) ran 1838.66s (about 31 minutes); the foreground attempt hit the 600s cap and was moved to background mid-run, completing only on its own afterward.

**See also:** #338 (the same timeout-moved-to-background event strands a lock hold; background-first also keeps lock-holding helpers off the kill path), #286 (a harness timeout report is not a termination proof; read the result from the output file, not from the timeout event).

## 370. A Stage-0 Index Probe Reads an Unmerged Entry as Absent

**Principle:** Family H (verify the real thing: a probe's "absent" answer enumerates
the tool's state space, and a conflicted index holds states a stage-0 probe cannot see).

**Trigger:** scripting a staged-set audit or rewind preflight whose membership oracle is
a `git rev-parse :<path>` probe, on an index that can hold conflict stages.

**Rule:** `git rev-parse :<rel-path>` resolves stage-0 entries only: an unmerged
(conflicted) path exits 128 with "not at stage 0", so a probe keyed on the exit code
classifies a staged-but-conflicted file as absent from the staged set. The same entry IS
listed by `git diff --cached --name-only -z` and is repairable by
`git restore --source=HEAD --staged --worktree -- <path>`. Index-membership oracles for
audits use the diff-cached listing (NUL-delimited) or `git ls-files -u`; reserve the
stage-0 probe for checks that specifically mean "resolvable at stage 0", and settle a
disagreement on a live merge-conflict fixture before trusting either answer.

**Why:** witnessed 2026-11-02 (playbook repo, exec run): a closeout-migrate rewind
guard's staged-set read probed entries with `rev-parse :rel` and read rc 128 as absent
while the diff-cached listing showed the entry staged; verified with a live
merge-conflict fixture (probe 128, listing present, restore succeeds), which upgraded
the shape from a review hypothesis to a staged finding on first-hand evidence.

**See also:** #362 (the commit:path probe's exit-128 family; this lesson covers the
index-stage axis of the same probe shape), #112 (verify the index, not only the
worktree, after restore-based reconciliation).

## 402. A Landing Gate's Evidence Leg Resolves Only the Homes It Names; Mirror Gate-Required Records Into the Source Worktree

**Principle:** Family H (verify the real thing: read where the gate actually reads, not where the corpus canonically lives). **Shape trigger:** a pre-landing or landing gate whose refusal names an evidence record while the run's records were all authored at the primary checkout of a worktree run.

**Rule:** before invoking a worktree landing, check which checkout each evidence-consuming gate anchors at and copy every gate-required record byte-identically into the homes that checkout resolves - the plans-egress pointer into the source worktree's reviews home, not only the primary's. The worktree landing's check-archive leg anchors at the source worktree precisely so the record survives the primary checkout staying byte-unchanged during composition; a record present only at the primary fails the leg with a missing-evidence refusal that reads like the record does not exist.

**Why:** witnessed 2026-11-05 (playbook repo, same execution): the landing refused twice on the exec-review evidence leg while the pointer sat complete at the primary reviews home; a byte-identical copy into the worktree's reviews home (the code comment names the anchor: the run's exec-review record exists on the source worktree's disk) passed the leg on the next attempt.

**See also:** #290 (verify the real thing's commit arm), the land-worktree help text naming the source-worktree anchor.

**Superseded (2026-12-06):** this entry keyed its landing-gate steps on the retired `land-worktree` helper and its `check-archive` evidence leg; lesson #99's 2026-11-22 simplification (`e7abdec40`) retired both while keeping helper-routed landings mandatory through `scripts/land_squash.sh`. Lesson #287 owns the reviews-home mirror rule against the live landing route; this entry's witnesses stand as history under that owner.

## 407. A Carrier Run's Ledger Outcome Is Not Evidence of Mandate Execution

**Principle:** Family H (verify the real thing: an outcome claim is re-derived from the artifacts the outcome implies, never trusted from the ledger that recorded it). **Shape trigger:** a harvest, verification, or resume pass reading a scheduled run's outcome field to decide what executed.

**Rule:** before recording or routing on a carrier run's outcome, re-derive mandate completion from the artifacts the mandate would have touched (landing commits, archived plans, flipped origin rows) and from the host telemetry's terminal events. Three divergence shapes were witnessed in one 24h window: a run recorded failed (attempts 0, empty error field) whose plan landed hours later through an out-of-band session resume; a run recorded running for 3+ hours past its fire; and stale terminal push events attributed to already-terminated run ids. Record the divergence itself: the ledger outcome, the artifact evidence, and which one the written record follows.

**Why:** witnessed 2026-11-05/06 (playbook repo, the 24h harvest pass): the 10:00 WET one-shot's run ledger holds outcome failed with an empty error field and attempts 0 while its plan's execution landing exists on main the same night (998d1dade, committed 00:26 after an out-of-band resume of the same session); the failure cause survives only in host telemetry, and two sibling carriers the same night show the stale-running and stale-push shapes. A harvest that trusted the ledger would have recorded the mandate as failed and re-dispatched landed work.

**See also:** #408 (the dispatch-race death signature behind one of these failures).

## 433. A Plan's Twin-Diff Validation Line Measures Landing Lag Under a Symlinked Runtime

**Principle:** Family H (verify the real thing: a validation gate must measure the property it
names). **Shape trigger:** authoring a plan that touches skill files and reaches for a
`diff <repo-file> "<runtime-home>/<file>"` validation line because a twin-pinned test's failure
message asks for one.

**Rule:** before prescribing a runtime-versus-repo diff as a plan validation gate, resolve the
runtime root's on-disk identity. When the runtime skills home is a symlink into the primary
checkout, the diff compares the executing worktree's file against the primary checkout's tracked
file: GREEN at base, structurally RED from the owning edit until the landing, and a trivial
self-compare after it, so the line never measures twin drift. State the structural equality
instead (the tracked file is the runtime twin; the landing refreshes it) and leave twin-drift
coverage to the standing twin-equality tests; any retained diff line is scoped to the landed tree,
as the diff-line precedent itself does.

**Why:** witnessed 2026-11-10 (published-stack-review-coverage-gap authoring series): a fold copied
the diff-line precedent from a completed plan without its landed-tree qualifier; the next round
measured the lines RED mid-run and self-comparing post-landing, four workers staged the defect
(blocking), and the follow-up fold dropped the lines and re-worded the twin entry to the symlink
reality.

**Distinguishing from #369:** #369 owns the sync timing (never write the twin mid-run); this
lesson owns the gate prescription (never prescribe a worktree-versus-runtime diff that cannot go
green mid-run). **See also:** #309 (twin-pin diagnosis), #26 (fold surface sweep).

## 443. A Landing Sweep's Span Couples Your Commit to Every Archive Landed Inside the Window

**Principle:** Family H (verify the real thing: a range-provenance gate turns another session's landing defect into your refusal).

**Trigger:** a rolling-log commit or closeout evaluation refuses on an archive-ceremony finding whose archived plan your run never touched.

**Rule:** read the refusal as foreign first: the gate sweeps the run's manifest span, so an archive a parallel session landed inside your window, including one missing its own execution-evidence record, fails your transaction with remedies that belong to the archiving side (produce the record, bind a live receipt, or land a marked reconstruction). Never edit the foreign plan's evidence, never re-baseline the span to dodge the scan (that requires closing the live boundary and is span-gaming), and do not loop retries while the defect stands: bounded-retry once from a fresh boundary whose span starts after the defective landing (the gate goes quiet per its own range provenance), file or find the repair row for the missing record, and report the coupling witness. Long gate passes widen the exposure: every peer landing inside the window grows the span the sweep then evaluates.

**Why:** witnessed 2026-11-12/13 (playbook repo): a two-entry rolling-log emission was refused once on HEAD drift and then again on archive-ceremony naming an archived plan (landed by a parallel closeout sweep minutes earlier inside the same span) that had no exec-review record; every remedy in the refusal message belongs to the archiving session's lane, and a fresh setup postdating the defective landing goes quiet per the gate's own range provenance while the underlying record stays missing for its owning lane to repair.

**See also:** #344 (retry a blocked teardown after a wait before parking - the bounded-retry versus park split this rule applies), #423 (verify each imported finding's load-bearing premise against the source - the same re-derivation discipline behind this rule's foreign-defect read).
## 444. A Fired Carrier Is Not a Produced Run: Verify an On-Disk Artifact Before Treating the Ask as Satisfied

**Principle:** Family H (verify the real thing: a fire event is not the payload's execution).

**Trigger:** any record about to treat a scheduled carrier's ask as satisfied or executed from the fire alone (a stand-down report, a memory record, a scheduler-state write, a harvest coverage claim, a successor decision).

**Rule:** a fired carrier is evidence only that the runtime launched a session, never that the payload ran. Before writing satisfaction or execution into any durable record, verify a produced artifact exists on disk: the session transcript carries at least one content-bearing assistant record within the run's lifetime (an assistant record with text parts or output tokens above zero, created after the run's `created_at`; the operational test the zero-turn census arm pins), a landed commit, or the payload's own output file. When the artifact check fails, the ask is unsatisfied: report it as dropped with the runtime status cited, and let the payload's own lane recover it (re-arm, successor dispatch, or the next capable session), never mark satisfaction from the fire.

**Why:** witnessed 2026-11-12/13 (playbook repo): a 02:01 harvest carrier and a 01:51 exec twin both stopped with runtime status `error` and zero assistant turns; the exec slot was covered only because its twin armed independently, and the harvest ask lay dropped for 13 hours until the operator re-issued it. Every downstream consumer (scheduler state, memory records, the harvest coverage itself) had no signal, because each treated the fire as the run; the recovered 24h analysis re-derived the drop only by reading the runtime task records.

**See also:** #189 (read the capture file before trusting a silent exit's framing), #423 (verify each load-bearing premise against the source; the same discipline behind the artifact check).
## 452. Review Staging Sidecars Pin the Run ID to r1 and Reject String Finding Ids

**Principle:** Family H (verify the real thing: the validator's pinned shapes are the record).

**Trigger:** writing a plan-review staging pair generator for r2+ of an existing artifact chain, or re-minting a review-run-id for a resumed round.

**Rule:** the run_id is series-pinned to r1's mint; the validator refuses a changed run_id in later rounds, so a reserved re-mint for a resumed round stays unused and the r1 pair carries forward; sidecar finding ids are integers, never `F<N>` strings; current-v1 sidecars dated on or after the extended-field floors require `record_kind`, `last_fix_commit` (agreeing with the Metadata line; a real sha on one surface and none on the other refuses), `prior_findings_filter`, `review_mode`, `risk_signals`, `soften_watchlist`, `verdict` (the bare `no` spelling), and an `extensions` object, and reject unknown top-level fields (the mint pair lives in `extensions.convergence.self_heal_attempt`).

**Why:** witnessed 2026-11-14 (playbook repo, handoff-reconciler authoring r2 staging): the first r2 pair failed five successive hard-lint classes (string ids, missing extended fields, coverage shape, verdict spelling, run-id pin); each is a named validator error, but a generator built from an r1 template predating the floors walks all five.

**See also:** #395 (canonical record exemplar over hand-built records).

## 453. Fold-Time Byte Budgets: the 512/4096 Checkbox Limits Bite Expanded Fold Wording

**Principle:** Family H (verify the real thing: budget the fold's own bytes like its growth).

**Trigger:** a review fold that expands a plan checkbox's given/expects wording, or a cap-closure declaration.

**Rule:** the executability contract enforces 512 UTF-8 bytes per checkbox item and 4096 per-task aggregate at the Phase 0 boundary and again at the readiness gate; a fold that merges several cells' coverage into one long checkbox fails the certification close; split each folded cell into independently verifiable checkboxes at fold time and budget the task's aggregate before committing. The cap-closure vocabulary splits by surface: the plan section's body entries say folded/accepted (the validator matches finding patterns against them), while the record's Triage marks say fixed/dropped/done and must agree with the sidecar's first-token value; `extensions.cap_closure` carries exactly `plan_section` (`## Residual findings (cap closure)`), `round`, `residuals`, `pre_fold_digest`.

**Why:** witnessed 2026-11-14 (playbook repo, same run's cap closure): the readiness gate refused three classes in sequence (section vocabulary mismatch, a missing Review Scope inventory entry for a new Task Files path, five over-cap checkboxes), then the 4096 aggregate forced a task split with cross-reference renumbering; each fix moved the digest and required the sanctioned sidecar re-bind, so the close cost four gate cycles that fold-time splitting would have avoided.

**See also:** #442 (byte-ceiling pre-budgeting at pick time), #215 (fold sweep discipline).

## 454. A Clean Certification Round Stages Nothing and Overflow-Routes Its Non-Blocking Findings

**Principle:** Family H (verify the real thing: the validator's pinned shapes are the record).

**Trigger:** a certification round whose blind probe returns zero blocking findings but reports non-blocking ones, or any round being staged as a yes-verdict record.

**Rule:** stage nothing: `findings` stays empty, the counts carry the staged zeros (`by_severity` all zero), the triage rows report zero across staged/echo/blocking, and the non-blocking findings go to `overflow` as finding-shaped objects (never Critical or blocking); omit `counts.overflow` (the budget-overflow precedent's shape) so no parity arm fires; the md's severity sections each read "None." with the non-blocking findings rendered under the Overflow manifest using demoted `#####` headings; the Metadata and Counts lines all read zero staged; the verdict section carries the clean-round phrase ("0 unresolved blocking findings; clear certification round"), the certification routing note, and the terminal workflow-reflection paragraph. The validator's clean-verdict path accepts this shape as-is, first pass.

**Why:** witnessed 2026-11-14 (playbook repo, same artifact chain's certification round): the shape passed preflight and hard on the first attempt, where every staged delta round of the same series needed multiple validator iterations; the near-miss is that overflow items and staged findings share most fields, inviting a half-staged shape that would trip the verdict or conservation rules.

**See also:** #452 (sidecar extended-field floors), #32 (seal shape), #92 (cap-closure record rides the highest round).

## 456. Review-Staging Hard Gates: Findings Need F-Numbered Blocks, Echo Attributions Count Toward Worker Budgets, and Lens Owners Are a Closed Vocabulary

**Principle:** Family H (verify the real thing: derive the staging pair's shape from the validator's grammar, not from the narrative conventions of the record).

**Trigger:** synthesizing a plan-review staging pair from worker returns when the round has cross-worker echo groups, non-canonical pattern ids in the returns, or an attempt whose wall time landed near its per-attempt timeout.

**Rule:** the markdown finding blocks must be `#### F<N>.` in continuous document order - severity-word prefixes (`#### M1.` / `#### L1.`) fail the finding-conservation arm with "no finding sections" even though every section exists; the mint-pair `review-run-id` must be the bare 32-hex id (annotations like "(series-pinned from r1)" break the capture grammar - move the prose to the budget-direction line); a pattern's lens owner must come from the validator's closed set (architecture, consistency, documentation, implementation, quality, security, simplification, testing, unknown - worker-coined owners like `wording#` or `correctness#` refuse); and the per-worker finding budget counts every staged finding listing that worker, echo participations included - the fix for an over-budget echo is dropping the echo worker from the workers list (keeping the corroboration in the Analysis and noting the merge in the dedup table), never dropping the finding.

**Why:** witnessed 2026-11-14 (playbook repo, the same artifact chain's r7 and r8 staging rounds): the r7 pair failed with twelve conservation errors from M/L-prefixed headings plus a malformed run-id mint pair and four non-canonical lens owners; the r8 pair failed on three overflow `wording#` owners and a testing budget breach where the third Low was an echo participation. Each fix is mechanical, but the narrative-shaped record walks them one validator run at a time; deriving the shape from a passing same-family pair's blocks (headings, workers lists, pattern owners) before writing avoids the walk.

**See also:** #452 (run-id pinning and extended-field floors), #454 (clean-round shape).

## 458. A Fold That Extends a Counted Set or Lengthens a Criterion Re-Sweeps Every Count Surface and Re-Runs the Full Create-Boundary Gate in the Same Pass

**Principle:** Family H (verify the real thing: a fold's mechanical obligations are measured over the whole artifact, not over the surfaces the finding named).

**Trigger:** a review fold whose fix extends a counted set (a finding widens a task's scope, adding members to a family a count needle enumerates) or whose edit lengthens any criterion or checkbox line, inside a loop whose delta rounds run only the staging and name gates.

**Rule:** before writing the fold, sweep every surface in the artifact that states the affected count - grep the count words across the whole artifact and classify each hit operative versus append-only round history - and correct every operative hit in the same fold; and when the fold lengthens any criterion, re-run the artifact's create-boundary mechanical gate (the readiness validator's full mode) in the same fold pass, because a per-item limit the create boundary enforces (a UTF-8 byte cap per criterion) is invisible to the focused rounds' gate set and surfaces only at the round-close full gate, forcing a criterion split and one more confirm round.

**Why:** witnessed 2026-11-14 (playbook repo, one authoring lane's r2 through r6): the r2 fold extended a task criterion with a note-arm citation; r3 found the family count stale on two surfaces and fixed exactly those two; r4 found a third surface (the decision-points receipt the r1 fold had last touched) still carrying the old count - three consecutive rounds staging one fold_defect each, flat 1 to 1 to 1, all one root class (pairwise count propagation). The r4 fold's exhaustive count-bearing sweep produced a zero-finding confirm at r5. Separately, that same r2 growth had pushed the criterion to 667 bytes against the 512-byte per-item cap; no focused round measured it; the round-close full gate caught it and the split-plus-confirm (r6) followed. Both checks are cheap; skipping either costs a full round.

**See also:** #455 (convergent fold scope and the flat-blocking tripwire), #285 (fold remediation text can breach the byte limit), #454 (a clean certification round stages nothing and overflow-routes).

## 482. Companion Artifacts Ride a Plain Commit Before a Runner Log-Write, Never the Runner's Staged Set

**Principle:** Family H (verify the real thing: each transaction's staging surface is exclusive by design, so the commit order is derived from what each step consumes, not from intention).

**Trigger:** a primary-checkout session writing a rolling prompt log through the done runner (`done_run.sh commit --stage <log>`) while companion artifacts (review records, certification seals, origin-row flips) also need landing, in a checkout shared with live peers.

**Required behavior:** commit companion artifacts in a plain scoped commit FIRST (explicit pathspec over owned paths, the own-edit check clean), leaving the index foreign-free; then run the runner with the declared log unstaged (the runner stages it itself); never stage companions beside or after the runner invocation. The two constraints pin the order jointly: the two-path pre-stage guard refuses ANY foreign staged path (not only logs), and the landing sweep refuses staged `.ai-playbook` paths, so a records-after-runner order re-lands them as a second commit the next sweep rejects as staged residue.

**Why:** witnessed 2026-11-18/19 (playbook repo): the authoring landing's records rider landed clean under exactly this order (records commit, then the runner); the next day's monitor prune refused twice ("a staged path outside the declared owned log set") while a peer's staged plan-file rename shared the index, and the retry sequence (records-first backfill commit, then the runner) cleared the sweep. The refusal's residue shape is also part of the mechanic: a refusal after the runner has staged the log leaves owned staged residue standing (the cleanup path's BLOCKED RECOVERY line), unstaged before the next attempt.

**See also:** #480 (the record commit's staged-set ownership check), #141 (the seal anchors' landing-order sibling), lesson 290 (the pathspec worktree-bytes trap).

## 488. Audit Intra-Delta Churn for Excluded-Path Classes, Not Just the Tip Tree

**Principle:** Family H (verify the real thing: when the published artifact includes
intermediate trees, a gate over end states verifies an abstraction of it).

**Rule:** before publishing squashed history (a release, a replay), audit the delta range
for each excluded-path class (ignored audit homes, charter-empty record dirs) at
intermediate states: `git log --diff-filter=A -- <class-root>` over the delta plus an
ls-tree check at every group-end tree. A file force-added inside the delta and untracked
by a later commit never appears in the tip tree or the base..tip diff, so tip-tree-only
gates and net-diff checkers both pass while the intermediate squash commits publish the
bytes.

**Why:** witnessed 2026-11-20 (playbook repo, release of about 700 commits): force-added
ignored audit-home records rode the pile; the tip tree was clean, the privacy gate
passed, and the published intermediate trees still carried the records; the operator
rejected the release and the fix was a filtered replay with a force push.

**Shape trigger:** any squash or rewrite flow whose verification scans only end states.

See also: lesson 489 (the filter-repo replay mechanics that removed the class), same release-replay family.

## 489. Range-Scoped filter-repo Keeps Base-Tracked Paths; a Sweep Commit Removes Them

**Principle:** Family H (verify the real thing: after a path-filtered rewrite, diff the
rewritten tip against the intended result instead of trusting the filter's scope).

**Rule:** `git filter-repo --invert-paths --path X --refs base..tip` drops only changes
made inside the range; paths already tracked in the base's tree survive in every
rewritten tree. Removing a path class from a delta-only rewrite needs a sweep commit on
top of the rewritten pile, or including the base in the rewrite and rehashing the older
history. Verify with diff-list equivalence: each squashed group's diff must equal its
range's diff minus exactly the filtered paths.

**Why:** witnessed 2026-11-20 (playbook repo, delta-only release replay): 53 base-tracked
record rows survived the range filter in every rewritten tree; the sweep commit deleted
them, and the diff-list audit caught the shape before publishing.

**Shape trigger:** partial history rewrites that must leave pre-range history untouched.

See also: lesson 488 (the intermediate-tree audit the replay answered), same release-replay family.

## 493. Classify a Capped Runner's Timeout Wave by Duration and Queue Wait Before Attributing It

**Principle:** Family H (verify the real thing: the timeout outcome's own fields say which suites ran and which were never started).

**Shape trigger:** a capped parallel test runner reports a wave of timeout outcomes and the newest diff is the tempting attribution.

**Rule:** classify before attributing. A timeout whose duration sits near the per-suite cap is real strain; a timeout whose duration is near zero with queue_wait near the global budget is a queue drain (the runner cancelled it unstarted at the global cap). Attribute against the baseline failing-suite set by suite name, never by count, and never blame the current diff for a load-shaped wave without that classification.

**Why:** witnessed 2026-11-21 (playbook repo, two post-remediation inventory runs under the memory guard): both runs pinned at the runner's 270 s global budget under host load 12-32; run one showed 6 strained suites (58 s durations) plus 14 drained unran (0.1 s durations, queue_wait near 266 s); run two showed 15 strained plus 16 drained, including a suite that runs 0.54 s standalone stretching 100x. The seven real failures matched the pre-existing baseline exactly in run one and no guard breach fired: the wave was host contention against a pre-existing 267-of-270-second budget edge, not the diff. The drain signature is near-zero duration plus queue_wait at the budget.

**See also:** #286 (the same read-what-actually-happened discipline for worker liveness), and the five-minute-residual row owning the inventory's time budget (docs/history/backlog/2026-11-09-required-test-suite-five-minute-residual.md).

## 494. Cite a Reporter's Own TOTAL Row, Never a Per-Row Re-Sum

**Principle:** Family H (verify the real thing, not the abstraction: an aggregate the reporter itself prints is the citation surface; a hand re-sum of its rows is a different number wearing the same label).

**Trigger:** a plan's Gate delta (or any operative text) cites a catch-to-incident ratio from `python3 scripts/gate_liveness_ledger.py show`, and the authoring session computes the totals by grepping and summing the per-gate rows.

**Rule:** read the script's own `TOTAL:` row and cite those values; never re-sum per-gate rows, because the ledger's per-row set carries sub-rows of other rows (for example `dirt-regression` beside `dirt-regression-gate`, `write-manifest` beside its variant rows), so a naive sum double-counts them. Same shape anywhere a reporter prints an aggregate: cite the aggregate with its producing command and date as the pin's provenance, and when a re-derived number disagrees with the printed one, the printed one wins until the reporter itself is shown wrong.

**Why:** witnessed 2026-11-21 (playbook repo, the interactive-adhoc panel-mandate authoring run): the Gate delta cited catches=60/incidents=98 from a per-row `awk` sum while the script's TOTAL row read catches=30/incidents=49; the r1 review's re-derivation staged the citation drift as a finding and the fold had to re-pin from the TOTAL row.

**See also:** #423 (re-derive every digest, path, flag, or identifier from disk before a precision-critical step), #39 (pins over live sources carry derivation provenance).
## 495. Probe git mv's Missing-Parent Refusal Before Pinning the Move in a Plan

**Principle:** Family H (verify the real thing, not the abstraction: a pinned shell step's semantics are measured against the real tool, never assumed from memory).

**Trigger:** a plan task or closeout recipe prescribes `git mv <file> <dir>/<file>` into a directory that does not exist on the tree today (the directory's creation delegated to the move itself).

**Rule:** before pinning the move, probe it: git refuses a missing destination parent with rc 128 ("destination path does not exist ... also used as git dir"? measured: plain refusal, rc 128, git 2.56.1); an explicit `mkdir -p <dir>` precedes the move, and the plan's assumption text states the mkdir as the creation mechanism instead of claiming the move creates the directory.

**Why:** witnessed 2026-11-21 (playbook repo, plan covered-adhoc-rows-retention-home r1 F1): the plan's Task 3 pinned the bare `git mv` into the then-absent `docs/history/backlog/completed/` with Assumption 3 claiming "git mv creates the parent directory"; the reviewer's fixture probe measured the rc 128 refusal and the fold added the explicit mkdir step plus the assumption correction. Second witness, 2026-11-25 (playbook repo, the session-rem skill plan, Task 1): a move into two skill folders that do not exist yet was pinned bare and passed two review rounds; the plan's learn pass caught it, a scratch-repository probe read `destination directory does not exist` at exit 128, and the fold put an explicit `mkdir -p` before the move.

**See also:** #199 (the same probe-first bar for fixture reachability through the gate's enumeration universe), #429-class (the git-mv staging-vs-edit ordering lessons).

## 496. Never Feed a py_guard Child Its Script Through stdin (`python3 -` Reads Empty Input and Exits 0)

**Principle:** Family H (verify the real thing, not the abstraction: a wrapper's process shape changes the child's stdin, so an inherited-stdin assumption is a silent no-op wearing a success code).

**Superseded (2026-11-23):** `scripts/py_guard.sh` now hands the caller's stdin to the wrapped command (plan docs/history/plans/completed/2026-11-23-py-guard-heredoc-stdin-silent-noop-completed.md; the script-file invocation shape stays the recommended form) - no numbered successor lesson; nearest live family: #527 Dry-Run a Landing Test Script Before Its One Real Execution at Landing. Witness narratives (2026-11-21/22 silent stdin no-op witnesses): docs/history/lessons-narratives.md Lesson #496.

## 498. Verify Span-and-Tail Contiguity by Exact Prefix Equality, Not Substring

**Principle:** Family H (verify the real thing, not the abstraction: a check that accepts a neighbor of the pinned bytes verifies nothing).

**Trigger:** a plan, validator, or simulation verifies that a quoted continuation tail sits immediately after a search span (the byte-pinned edit discipline's contiguity predicate), and the checking script tests containment in the following bytes instead of equality with the slice at the span's end offset.

**Rule:** the check is `bytes[idx+len(span):idx+len(span)+len(tail)] == tail` at the span's unique occurrence - exact prefix equality at the offset. Substring containment (`tail in following`) passes a quote off by any amount in either direction (a duplicated delimiter, a missing separator) whenever the correct bytes merely contain the quote; the plan's own contract, which the executor must satisfy byte-exactly, then fails at execution though the simulation passed, and the divergence surfaces only in adversarial review, rounds later. Port a prescribed check's exactness, not just its keywords.

**Why:** witnessed 2026-11-22 (playbook repo, conditional-entry-walk-handling-unpinned authoring): the plan's Tail ledger quoted three of eleven continuation tails one byte off the file (a duplicated closing paren after compression 1's span, two missing semicolons on entries 8a and 8c); the authoring-time fold-prevalidation simulation checked tails by containment and reported all ten contiguous, so the defect rode through the round-2 staging; the round-3 panel's three workers each extracted the continuation bytes at the spans' offsets and staged the mismatches blocking (High); the fold corrected the quotes and the exact-prefix re-run passed clean. Containment is why three adversarial rounds were needed to catch what one exact check catches immediately.

**See also:** #7 (re-derive the edit inventory from live bytes: the same family's span-side twin), #423-class (verify each folded premise against the source before writing it).
## 499. A Prune Receipt the Auditor Does Not Read Witnesses Nothing (`PLAN-PROMPTS-PRUNE` Lives in Committed Bytes, Not the Commit Message)

**Principle:** Family H (verify the real thing, not the abstraction: a receipt recorded where the checker does not look fails closed as if none existed).

**Trigger:** a rolling-log entry removal receipts its prune with the `PLAN-PROMPTS-PRUNE: <slug> -> <token>` line placed in the removal commit's MESSAGE body, while the landing gate's prune-audit classifies removals from the log's or its sibling receipts ledger's committed bytes only (the log-ledger class needs the line in the removal commit's post-image; the tip-receipt class reads the tip's committed ledger image; the commit-message receipt class is a different, narrower form whose token must resolve as a commit).

**Rule:** land the prune receipt line in the log itself or its sibling `<log-stem>-receipts.md` in the same commit that removes the entry. Repairing post-hoc: the tip-receipt class accepts a line appended to the sibling ledger at the tip naming the removed slug with a token that resolves at the tip (a commit digest, or a path present in the tip tree); a repair receipt names no pre-squash commit digest (it would dangle after the landing squash, the dangling-interim-hash class), and it lands with the audit's warning-only `RECEIPT-WITHOUT-REMOVAL` accepted as the honest record of the repair shape.

**Why:** witnessed 2026-11-22 (playbook repo, execute-plan dead-authoring-carrier-residue-undecayed): the Task 3 prune commit carried the complete receipt, both covered origins named, in its message body, and the run's own manifest row recorded that as the receipt; the first `land_squash` attempt refused `REMOVED-WITHOUT-WITNESS` because the audit never reads message bodies for the log-ledger class. The repair landed the line in `PLAN-PROMPTS-receipts.md` (token the covering plan's completed twin) and the standalone audit passed through the tip-receipt class. A receipt in the place the auditor reads is the receipt of record; a message-body copy is a narration of one.

**See also:** #104-class (the origins gate's fold-then-delete shape for origin rows), the prune-audit's fixed evidence precedence (plan-file witness, then commit-message receipt, then log ledger line, then tip receipt) in scripts/check_prompt_log_origins.py.

## 501. The Archive-Egress Evidence Leg Hashes the Egress Bytes, Not the Mint-Time Plan Bytes

**Principle:** Family H (verify the real thing: the archived file's CURRENT bytes are the thing the egress guard evidences).

**Trigger:** a plan egresses to `docs/history/plans/completed/` and the landing gate's check-archive leg greps the slug's exec-review record for the sha256 of the archived file's bytes as they stand at the landing tip, while the receipt carries only the mint-time digest of the plan file at the completion-pass tip.

**Rule:** the exec receipt carries both digests: the final Phase 3 plan bytes (the mint-time record) AND the archive-egress bytes (re-hash the completed twin at the landing tip after any post-archive amendment, for example a witness bullet carried into the disposition from an origin row a peer landing appended to); when the two diverge, the egress digest is the one the guard greps for, and a missing evidence leg is remedied by backfilling the receipt with the re-derived digest, never by re-minting.

**Why:** witnessed 2026-11-22 (playbook repo, execute-plan dead-authoring-carrier-residue-undecayed): the archive commit was amended post-rebase to carry a peer witness into the disposition, so the completed twin's bytes diverged from the receipt's recorded plan digest; the landing refused with `missing evidence leg: exec-review record ... whose content carries the egress bytes' sha256 4954ff12...`; the receipt was backfilled with the digest re-derived from the tip tree and the landing passed.

**See also:** #423 (re-derive every digest from disk before a precision-critical step), the check-archive evidence legs in scripts/land_squash.sh.

## 503. A Landing Gate Built on a Marginal Per-Suite Time Cap Flaps `failed` with Zero Failures; Re-run the Same Inventory Uncapped Before Believing It

**Principle:** Family H (verify the real thing: the runner's own per-suite outcome fields distinguish an assertion failure from a cap kill, and one uncapped re-run of the same tests is the decisive instrument).

**Trigger:** a required-test landing gate whose runner caps each suite's wall time (here at 60 seconds, the override flag refusing any larger value) reports overall `status: failed` while the report's `failures` and `errors` both count zero and the failing entries read `outcome: timeout` - and the gate's stop message blames the tests.

**Rule:** before treating a cap-killer stop as a test regression, classify it from the report's own fields (timeout outcome, zero assertion failures), then re-run exactly the timeout-classified suites - or the whole inventory - through the same tests outside the cap (direct pytest under the memory guard). Land on the uncapped composite (the repository's gates plus one full uncapped inventory invocation) only when the uncapped run is green. Never raise or edit the runner's cap to make a landing pass, and never accept the capped `failed` as a real red without at least one assertion failure behind it. Expect the marginal set to drift: suites whose ordinary duration sits near the cap cross it nondeterministically, and a base-branch content gain can push a previously passing suite over, so the over-cap set is per-run evidence, not a stable list.

**Why:** witnessed 2026-11-22 (playbook repo, the bound-session-loop continuation re-arm run's landing): the required runner reported `status: failed` with `failures: 0, errors: 0` on two full runs (two suites over cap), a third suite crossed the cap after the base branch gained content, the per-suite override refused a larger value ("no more than 60 seconds"), and the uncapped direct inventory run passed deterministically across three executions (1191 passed, 1 skipped, 175 subtests in ~310s) - the landing's first stop was a cap flap, not a regression. Distinct from #493's wave-attribution shape: there each cap kill is attributed to load or queue state per suite; here the cap sits inside the marginal suites' ordinary duration on the host, so every full run re-rolls the same dice and the bounded repair is taking the cap out of the landing path, not re-classifying the wave. Second witness 2026-11-28 (playbook repo, a lessons-tail landing): the release-skill selftest flapped the gate `failed` with zero failures and zero errors - its own duration ran 58 seconds against the 60-second per-script cap after an 86-second queue wait under host load - and the same inventory's clean-scratch rerun passed with no failures; the flap re-rolled exactly the marginal-cap dice this lesson prices, and the landing completed on the rerun without touching the cap.

**See also:** #493 (classify a capped runner's timeout wave by duration and queue wait before attributing it). No instruction-file citation: the gate mechanics live in the runner and landing script this lesson names, both of which already carry the behavior; corpus-side discoverability only (2026-11-15 orphan-sweep discipline).

## 505. A Corpus Past Its Consumers' Single-Read Ceiling Silently Downgrades Whole-File Duties

**Principle:** Family H (verify the real thing: a duty built on a whole-file read degrades silently once the corpus outgrows the read ceiling; probe the capacity bound before trusting the duty).

**Trigger:** writing or enforcing a workflow duty that reads a canonical corpus file wholesale (a fresh re-read before a corpus write, a recall pass, a whole-file digest) in a repo whose corpus grows append-only.

**Rule:** when a canonical corpus crosses the runtime's single-read cap, Read-tool duties fail loudly but scripted and prompt-text duties degrade silently to partial reads; before adding a growth duty or trusting a fresh-read duty, probe the corpus size against the cap and fall back to an index or ranged read derived from the corpus's own headings, never a guessed offset. Put the corpus-size bound (advisory first) beside the corpus's existing growth gates, not after the ceiling is crossed.

**Why:** witnessed 2026-11-22/23 (playbook repo, the 24h harvest window): whole-file reads of the project lessons corpus (903,618 bytes against the 256KB single-read cap) were refused twice, while the learn skill's fresh-read-before-write duty and the recall flows still assume the whole file is readable; each refusal cost a round and no recorded ranged-read recipe existed.

**See also:** #504 (a transcript's last text is not outcome evidence; the same harvest's reads hit the cap). No instruction-file citation: the duty belongs to the learn skill's own fresh-read text and the corpus consumption row (2026-11-23-lessons-corpus-past-whole-read-cap.md); corpus-side discoverability only (2026-11-15 orphan-sweep discipline).

## 508. A Window Or Resume Test Passes Vacuously When Its Late Fixtures Fall Outside The Clock Window Or Rewrite The Same Files

**Principle:** Family H (verify the real thing: a test that cannot fail under the mutation it guards proves nothing).

**Trigger:** a test pins "state added after capture does not change an earlier verdict" for a rule that counts items in a time window, using fixed calendar dates or a fixture helper that names files by index.

**Rule:** date the late fixtures relative to the real now, so a mutated rule whose window ends now would count them; give every fixture call unique file names, so later rows are really new commits; and before trusting the test, run it once against a mutated copy of the code (drop the window bound) and see it fail.

**Why:** witnessed 2026-11-23 (playbook repo, the same readiness rule): the first resume test dated its late rows after the real clock and stayed green with the bound removed; the corrected version still stayed green because the helper rewrote the same row files, so only one row was new. A review worker's mutation run found both.

**See also:** #506 and #507 (the same change set; each bug was found by stubbing or mutating the code, not by reading it). No instruction-file citation: corpus-side discoverability only.

## 509. Never Run A File-Editing Helper Through The Runner Whose File It Edits

**Principle:** Family H (verify the real thing, not the abstraction: a running interpreter holds its script file open at a live byte offset, so the file it executes is mutable state, not a snapshot).

**Trigger:** a probe or patch helper that edits a script file is launched through that same script, as when a wrapper runs the helper while the helper rewrites the wrapper.

**Rule:** copy the runner out first (git show or cp), verify byte identity with cmp, and launch the helper through the copy from outside the tree; mutate the target only through a runner that no longer reads it. Expect the corrupted run to look half-successful: the child finishes and prints, then the reader dies with a syntax error at a shifted offset far from the cause.

**Why:** witnessed 2026-11-23 (playbook repo, an authoring run's em-dash gate polarity probe): the helper ran through `scripts/py_guard.sh` while rewriting that same file; bash continued from its saved offset into shifted bytes, failed at line 270 with rc 2 after the child had already printed success, and the run read as a guard defect instead of a self-edit. Re-run through a cmp-verified copy outside the repo passed all polarities.

**See also:** #496 (the same wrapper's process shape severs the child's stdin), #43 (shell tool calls reset cwd between calls). No instruction-file citation: corpus-side discoverability only.

## 510. Trim wc -l Output Before An Integer Comparison On BSD Userland

**Principle:** Family H (verify the real thing, not the abstraction: measure the tool's actual output shape before parsing it; BSD userland does not print the POSIX minimal form).

**Trigger:** a pinned shell gate that compares a command-substituted count, for example `test "$(wc -l < file)" -le N`, authored or run on macOS.

**Rule:** on macOS `wc -l < file` pads the count with leading spaces, so the quoted comparison fails with an integer-expression error; pipe through `tr -d ' '` (or use awk) before the comparison, and prove the gate in both polarities with the trim in place: a bound one below the real count must fail.

**Why:** witnessed 2026-11-23 (playbook repo, an authoring run's line-count gate): the raw form failed with an integer-expression error on this host; the trimmed form gated at 285 lines and a negative control at 284 failed as designed.

**See also:** #506 (a shell gate fed by a pipe or process substitution misreads its listing). No instruction-file citation: corpus-side discoverability only.

## 511. A Dependent Read Must Not Ride The Same Tool Batch As Its Mutation

**Principle:** Family H (verify the real thing, not the abstraction: re-derive state from disk after a mutating command; a batch sibling's effect is not visible to a same-batch reader).

**Trigger:** read and mutation calls issued together in one parallel batch, where the read's target is created, moved, or modified by the mutation.

**Rule:** order-dependent calls are sequential: run the mutation, re-derive the resulting state from disk (git status, ls), then issue the read in a later call. A batched read can execute before the mutation lands and fail as file-not-found even though the batch as a whole succeeded.

**Why:** witnessed 2026-11-23 (playbook repo, a decline pass): the Read of a moved backlog row rode the same batch as the git mv; the Read ran first and failed with "File does not exist", while re-deriving from disk showed the move had landed and the delayed Read passed.

**See also:** #43 (the shell tool resets cwd between calls, the same class of hidden runtime state). No instruction-file citation: corpus-side discoverability only.

## 512. Control-Prove A Shared-Bound Raise Against Deliberately Tight Fixtures

**Principle:** Family H (verify the real thing: attribute a new red with a controlled before/after comparison on the same host, not with ambient-load reasoning).

**Trigger:** a fix, review fold, or plan prescription raises a shared harness bound (a timeout, cleanup grace, retry count) that multiple tests import, while some fixtures deliberately pin the old tight value to exercise fast-failure paths.

**Rule:** before applying the raise, inventory the bound's call sites and mark fixtures that pin it tight on purpose; after applying, run a stash-based pre/post control on the same host (green before, red after) before attributing any new red to ambient load. Without the control, a deterministic fixture breakage masquerades as a flake and drives blind re-sizing of unrelated bounds.

**Why:** witnessed 2026-11-23 (playbook repo, the required-suite self-test recalibration): the certified plan's cleanup-grace raise from 0.1s to 1s deterministically broke the 1s cancellation fixture (pre-fix control 3/3 pass, post-fix 3/3 pidfile errors on the same host); the raise was withdrawn and the plan amended with the evidence.

**See also:** #304 (the pre/post validator pair for a restated needle, the same control-pair shape for validators). No instruction-file citation: the rule is local to this repo's harness machinery; corpus-side discoverability only.

## 513. Derive Destructive Predicates From A Constraint Clause's Variant Enumeration, Never From Its Example Names

**Principle:** Family H (verify the real thing: reconcile a predicate's matched set against the clause's enumerated variant families before an irreversible action, not the named example shape).

**Trigger:** a plan constraint or standing rule enumerates variant families a match predicate must cover (optional run-id infix tokens, same-round sidecar suffixes, sibling extensions), and the predicate drives deletion, overwrite, or archive over a corpus whose copy the predicate targets is the only durable one.

**Rule:** build the predicate to cover each enumerated family explicitly, anchoring on the stable slug prefix and tolerating the clause's optional tokens between it and every enumerated suffix; then reconcile before executing: list the family's actual corpus members, match them against the predicate, and treat any unmatched member of an enumerated family as a stop, never a deletable file. A glob derived from the clause's example names matches the example shape only, and on a destructive path the gap surfaces as silent loss with no gate refusal.

**Why:** witnessed 2026-11-24 (playbook repo, the reviews-staging-home age-bound sweep execution): the exclusion glob anchored on the bare-round shape of a standing plan's cited review-record series and missed its run-id infix variants, so 11 series members (rounds r2 through r6, their same-round sidecars, and a reconciliation record) were deleted in the age-bound pass although the constraint clause named infix variants explicitly; the gitignored home was their only durable copy, no sibling checkout held one, and in-session recovery was host-refused (snapshot mounting needs root; backup mounts refuse reads). The Phase 3 panel caught it from the run's own deletion evidence; the landing discloses the loss and the operator-side recovery route in the sweep record.

**See also:** #186 (the mint-side twin: an untokened name fails a gate loudly, while this lesson's under-matching predicate deletes silently), #32 (the machine-resolvable seal shape this corpus cites for staged review artifacts). No instruction-file citation: the rule is local to this repo's constraint-clause and gitignored-home conventions; corpus-side discoverability only.

## 514. Load the Gated Artifact's Owning Spec Before Its First Submission

**Principle:** Family H (verify the real thing: the emitter verifies the artifact against the gate's named spec, not against the consumer skill's summary of it).

**Trigger:** a skill's text defers a gated artifact's semantics to a single-homed spec ("the phrasing here is only the summary; the script's module docstring owns the semantics"), and the session is about to draft that artifact's first submission of the run.

**Rule:** read the owning spec before drafting the first submission, and draft the gated fields against its exact grammar. On a refusal, re-read the spec before rewriting; the refusal message plus memory of the summary is not the spec.

**Why:** witnessed 2026-11-24 (playbook repo, two investigate entries emitted in one session): the entry checker requires each disposition line to end at its evidence-basis citation (the closing paren or the path's final character), a rule the checker's module docstring states in full while the skill text only says dispositions "cite their evidence basis". Drafting from the summary phrasing cost three fail-rewrite-resubmit cycles across the two entries: a sentence period trailing the closing paren, then an evidence path buried mid-line. The docstring was one read away at drafting time. Re-witnessed 2026-11-27 (playbook repo, two plan-lane entries emitted by a session-audit run): the loop ran two more cycles because the refusals were treated as iteration signals rather than as the spec; the checker's violation message carried the full line-ending rule throughout (landed 2026-09-30), and the owning docstring stayed unread until after the entries passed.

**See also:** #423 (quoted values re-derived from disk at precision-critical steps), #427 (read the citer before calling a refusal operator-gated). No instruction-file citation: the emitting surfaces are skill-governed and the skill text already names the owning docstring; corpus-side discoverability only (2026-11-15 orphan-sweep discipline).

## 523. Verify The Trailing Boundary Of A Shared Append-Only Index On Both Sides Of An Append

**Principle:** Family H (verify the real effect: an append's success covers your own bytes, not the file's boundary state).

**Trigger:** appending a record to a shared, concurrently-written index file (a memory index, a receipt ledger, a queue file) where sibling sessions can append between your read and your write.

**Rule:** before appending, verify the file ends with a newline and append with a newline guard so the record starts on a fresh line; after appending, re-read the tail and verify the record occupies exactly one line that starts at a line start and the record it follows is intact. Never assume the previous writer ended cleanly: a missing trailing newline glues the new record onto the neighbor's line, and every line-oriented consumer then misparses both.

**Why:** witnessed 2026-11-24 (playbook repo, author walk): a parallel session appended its index record without a trailing newline, gluing the next session's one-line record onto the end of the same line; a `grep -n` for the record's id surfaced the match mid-line, and the repair split the line back into two records. The boundary check is two commands and would have prevented the extra repair write.

**See also:** #208 (the removal-side tail invariants for rolling-log edits - the same boundary discipline on the delete path).

## 525. Price Every Prescribed Review Round Into The Budget That Gates The Run

**Principle:** Family H (verify the real thing, not the abstraction: a declared budget is an abstraction; it is only as good as its enumeration of the run's actual prescribed consumption schedule).

**Trigger:** authoring or trusting an execution budget for a run whose procedure launches review rounds, panels, or other verification work at its own boundaries.

**Rule:** an execution budget covers the run's whole window cost: implementation task-shape weights plus one pricing row per prescribed review round, priced from the round's panel composition (round count times the worker count it launches). A budget that prices only implementation work makes the quota pause threshold arrive at the certification round - the point where the stranded branch carries the most unreviewed work - converting an estimation gap into the run's most expensive pause point. When the declared cost and the prescribed verification schedule cannot both fit the window, resolve at authoring time: trim scope or reorder verification before the wall.

**Why:** witnessed five times between 2026-10-31 and 2026-11-24 (playbook repo): every quota-wall pause stranded the run at or immediately before its certification or review phase; the freshest run declared 3.5h against a roughly 5h window, priced six implementation tasks and no review rounds, and crossed the 92 percent pause threshold immediately before its round-2 panel with six unlanded commits on the branch. The weight table's own calibration sentence ("calibration defaults updated as landed runs provide data") names the standing update duty the pricing row exercises; the skill-text fix rides the backlog row and its exec entry.

**See also:** #82 (ceremony-cited values re-derived from disk - a budget a gate consumes is the same class of precision-critical value). No instruction-file citation: corpus-side discoverability only.
## 527. Dry-Run a Landing Test Script Before Its One Real Execution at Landing

**Principle:** Family H (verify the real thing, not the abstraction: `bash -n` proves a composed command parses, not that its interpreter selections resolve, and a validation script whose first real execution is the landing attempt itself meets every composition error at the most expensive moment).

**Trigger:** authoring a test script or command string that will run exactly once, inside a throwaway worktree, as a landing gate's test command, when authoring-time validation stops at `bash -n` and grep pins.

**Rule:** during authoring, execute the script once for real against the intended interpreters and PATHs (a dry run whose mutating steps are understood and harmless, or a scoped subset), and compose every wrapper invocation with the wrapper's own interpreter: a `.sh` wrapper runs as `bash wrapper.sh ...` or from PATH, never through a different interpreter (`python3 wrapper.sh` parses cleanly and raises SyntaxError at runtime). On test failure the landing keeps the branch and deletes the worktree, so the fix costs a fresh worktree plus a second landing attempt.

**Why:** witnessed 2026-11-25 (playbook repo, the emission-alignment plan authoring run): the landing test script chained `python3 scripts/py_guard.sh python3 scripts/plan_readiness.py ...`; py_guard.sh is a shell wrapper, python3 raised SyntaxError on it, and the landing stopped after keeping the branch and deleting the worktree; `bash -n` had passed the script because the composition is syntactically valid. The corrected form `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 ...` ran green on the second attempt. Re-witnessed 2026-12-04 (playbook repo, the family-shard execution run): the session again chained `python3 scripts/py_guard.sh python3 ...` first and hit the same SyntaxError; the wrapper-first form ran green on the retry. The interpreter-first shape keeps recurring because the guard lives in a scripts path and reads like a Python-side helper; the wrapper is the entrypoint and owns the interpreter position.

**See also:** #496 (the sibling py_guard invocation-shape family: a wrapper's process shape changes the child's runtime), #386 (authoring-time sweeps front-load gate failures; this lesson is the script-execution species: front-load the one-shot script's own execution). No instruction-file citation: corpus-side discoverability only.

## 532. Point the Lean Check at the Plan's Active Path

**Principle:** Family H (verify the real thing, not the abstraction: a gate
answering "skipped" is not the gate running; an outcome line reads as evidence
only when the scope test actually admitted the target).

**Trigger:** running `scripts/cause_check.py lean-check` (or any gate scoped
to active plans) for a plan that already sits in an archive directory, with
the archived path passed as `--plan`.

**Rule:** invoke the lean check with the plan's ACTIVE path under `plans_dir`
even after the file was archived - the gate resolves the archive rename
itself; never pass the archived `completed/` path. The scope check classifies
archive directories as out-of-gate-scope and returns a pass-shaped "skipped
(out of Gate scope)" instead of an error. A wrong-path invocation therefore
reads as a completed no-op, and the lean evidence the record claims never
exists.

**Why:** witnessed 2026-11-25 (playbook repo, an execute-plan run closeout):
the lean check invoked with the plan's post-archive `completed/` path
returned "skipped (out of Gate scope)", and re-reading
`scripts/cause_check.py` showed the `in_gate_scope` archive-dir exclusion
behind it while the rename resolution expects the active path; the corrected
invocation with the active-path spelling returned OUTCOME: pass on the same
landed bytes. Witnessed again 2026-12-05 (playbook repo, a
landing-correction closeout): the pre-landing probe with the archived
`completed/` path skipped as out of Gate scope while the branch still
refused at the landing gate; the active-path spelling measured the real
delta (pass after the approved correction).

**See also:** #423 (re-derive each load-bearing premise from disk: the
skip's harm is a record claiming evidence the invocation never produced).
No instruction-file citation: the trigger is a specific closeout invocation;
corpus-side discoverability only.

## 533. Stamp Time-Bound Records From a Clock Read, Never From Narrative Elapsed Time

**Principle:** Family H (verify the real thing: a timestamp, a deadline judgment, or a liveness call is a record-bearing claim about the system clock, and the running narrative's sense of elapsed time is not that clock).

**Trigger:** writing a manifest stamp, a missed-fire or stale-marker judgment, a next-fire comparison, or any record asserting when something happened or whether a deadline passed.

**Rule:** derive every timestamp and clock comparison from a system clock read at write time; before declaring a missed fire, a deadline breach, or a stale carrier, re-read the clock and re-derive the other side's recorded times from disk with a fresh listing - a fresh listing of the carrier's own recorded times outruns a remembered schedule.

**Why:** witnessed 2026-11-25 (playbook repo, a maintenance exec session): narrative timestamps in the session's ephemeral reporting ran roughly 90 minutes ahead of the real clock and produced a false missed-fire alarm against a healthy recurring carrier; a fresh carrier listing (its recorded last-run and next-fire times) refuted the alarm. The durable artifacts carried dates only, which confined the error to ephemeral surfaces; any consumer keying on the drifted stamps (a liveness alarm, a scheduler arming decision) would have parked or double-fired work.

**See also:** #140 (pin the emitter's real output shape, not an assumed one). No instruction-file citation: the trigger is run-bookkeeping narration; corpus-side discoverability only, #124 (owner).

## 534. Measure a Resource-Fit Claim at the Boundary of Use

**Principle:** Family H (verify the real thing: a claim that an existing script fits a memory or time limit is a measurement of that script at the boundary the new design will use, never an inference from sizes or counts).

**Trigger:** a design hands off to an existing script, reuses its output-directory model, or states that its loads fit a limit; the supporting evidence is a row count, a file size, or a run in another state.

**Rule:** before the claim enters a requirements note or a plan, run the script under the real limit, on the real inputs, exactly as the design will invoke it. For a tool that keeps checkpoints per output directory, a fresh directory is a cold start that re-reads the whole history. Read how long the script holds what it reads, because a row count says nothing about that. An unmeasured claim is written as unmeasured.

**Why:** witnessed 2026-11-25 (playbook repo, authoring the session-rem skill plan): the notes called the weekly audit's reader "inside the default guard ceiling" from two row counts. A guarded run at the planned boundary, a fresh output directory, peaked at 1225 MiB and was killed; the weekly audit lane had been killed twice within the same hour, its checkpoint stuck for days. The plan gained a task that bounds the reader's log phase, and the daily hand-off a persistent directory.

**See also:** #495 (probe the real tool before pinning the step), #535 (the same authoring session's count-pin witness). No instruction-file citation: the plans skill already requires a probe for behavioral claims; this lesson narrows what counts as one for resource limits.

## 535. A Count Pin's Simulation Renders Prose-Prescribed Content Too

**Principle:** Family H (verify the real thing: an exactly-once gate is measured on a rendering of every insertion the plan prescribes, and a content list written in prose is such an insertion).

**Trigger:** a plan pins an exact occurrence count of a phrase in a file one of its tasks creates, and another item prescribes content for that file in words (a list of facts or bullets the implementer will word).

**Rule:** in the authoring-time simulation, render one faithful wording of every prose-prescribed list beside the fenced snippets, then count each pinned phrase in the rendered file. An occurrence audit (the pin appears somewhere in the task text) is not an exactly-once check. When a carried sentence and a prose list state the same fact, give the sentence one home, such as the opening of the bullet that states the fact.

**Why:** witnessed 2026-11-25 (playbook repo, the session-rem skill plan, first review round, blocking): a count-1 pin met a hard-gate bullet the plan prescribed in prose. The authoring simulation rendered only the fenced block and read 1; the reviewer's simulation carrying both read 2, so a faithful implementation would have failed its own gate. The fold mapped each carried sentence onto one gate bullet and scoped the pin to it.

**See also:** #458 (a fold that extends a counted set re-sweeps every count surface), rule 44 of `agents/skills/plans/validation-authoring-rules.md`, which now names prose-prescribed lists.

## 536. A Skill's Tests Live in Its Folder, Run by the Skill

**Principle:** Family H (verify the real thing: the owner of a test is the skill that ships the code under test, so the test travels with it and runs where that skill says).

**Trigger:** a plan or skill adds unit tests for a script bundled inside a skill folder.

**Rule:** put the tests in the skill's own `tests` folder, and have the skill's instructions say when to run them and name the command (for example after any change to the script, or when a run reports an unrecognized input shape). Do not add them to the repository's required test suite, teach that suite to look inside skill folders, or bridge them into the top-level scripts folder. That folder is for scripts the scheduled loop resolves from its deployed home.

**Why:** operator direction of 2026-11-25 (playbook repo), given twice. A plan had proposed teaching the required suite to inventory skill folders. It was told that the test only needs to be run by the skill itself, then "absolutely no. skill's tests should be run by this skill only", clarified as the skill knowing when to run it and doing it when needed. The reasoning accepted with it: the reader imported only the standard library and its tests ran on hand-built fixtures, so the automatic run would have added a rule with no incident behind it.

**See also:** #495 (probe the real tool before pinning the step). No instruction-file citation: the convention rides the plan that first applied it and a backlog row for the skill-writing guides; corpus-side discoverability only.

## 538. A Landing Test Wrapper Inherits cwd and Interpolates Nothing

**Principle:** Family H (verify the real execution context: the wrapper runs where the landing helper runs it, and a quoted interpolation word-splits at the first space it carries).

**Trigger:** passing a wrapper script or a command string to a landing helper's test flag, with the string interpolating a path-bearing variable, or the wrapper changing directory itself.

**Rule:** write the test invocation as a small script file that takes no interpolated values and inherits the working directory the landing helper gives it. Never cd inside it to the primary checkout: the suite then runs the base's tree and reports green against the wrong bytes. Never expand a variable into a quoted command string: a space-bearing PATH entry fragments the string at its first space, and the failure surfaces as a bare tests-failed stop with no diagnostic.

**Why:** witnessed 2026-11-26 (playbook repo, an ad-hoc landing): the first attempt expanded the venv PATH inside double quotes and a space-bearing PATH segment split the command. The fixed wrapper then cd'd to the primary checkout and ran the base tree's six-test suite green instead of the branch's eight tests, caught only because the expected count was known. The final wrapper inherited the landing cwd and ran eight of eight.

**See also:** #521 (the same flag's compression trap), #43 (re-enter the worktree in every command; this lesson extends it to wrappers a landing helper invokes). No instruction-file citation: corpus-side discoverability only.

## 539. Deconflict a Shared-Watermark Audit Against a Peer-Completed Window Before Rerunning

**Principle:** Family H (verify the real shared state: the window watermark on disk, not the intent to rerun).

**Trigger:** a scheduled audit whose evidence for a window is the digest written by whichever run mined it, and a reason to rerun that audit inside a window a peer may have completed.

**Rule:** before rerunning a watermark-advancing audit, read the shared state for a peer-completed window first. The rerun would advance past the peer's window and overwrite the recorded digest with an empty-delta one, replacing real evidence with a clean-looking zero. When the peer's completion is confirmed, skip the rerun, record the deconfliction, and let the change under test prove itself through its own suite and probes; a rerun serves only a window no run has mined.

**Why:** witnessed 2026-11-26 (playbook repo, the friction-audit lane): the peer session had completed the cadence hours earlier (watermark current, consecutive failures zero); a rerun to confirm a just-landed streaming fix would have replaced the window's real digest with an empty-delta one. The rerun was skipped and the fix's proof rode the branch suite and a cold-start probe instead.

No sibling See-also: the constraint is module-local to the lane's shared state. No instruction-file citation: corpus-side discoverability only.

## 541. Price the Whole Fleet Before Trusting a Per-Carrier Window Estimate

**Principle:** Family H (verify the real shared budget: the window's live consumers, not one carrier's remaining-minutes reading).

**Trigger:** resuming, firing, or admitting a heavy carrier into a live quota window after reading the window's percent-and-minutes probe, when other parked mandates, scheduled carriers, or worker fleets may drain the same window concurrently.

**Rule:** before the admission, read the fleet that shares the window (state-file live children plus the lane's other live sessions), price their joint drain against the remaining minutes, and admit only what fits together. When the fleet does not fit, stagger: release the most urgent mandate, re-probe, then release the next, or hold the lower-urgency resume at the next fresh-probe boundary. A per-carrier reading that passes alone is not evidence the set fits.

**Why:** witnessed 2026-11-26 (playbook repo): two parked mandates resumed at the same window-start minute; each probe was truthful (96 percent free, then 24 percent used with 288 minutes left) and each admission passed the runtime-fit comparison; the two sessions plus their review fleet exhausted the window in twenty-four minutes and all five processes died on the usage-limit refusal, stranding a mid-review plan execution and a staged row. Fix tracker: docs/history/backlog/2026-11-27-live-window-joint-drain-strands-concurrent-heavy-carriers.md.

**See also:** #203 (a worker-shaped rate-limit error is evidence about that one call, not the parent window; probe before pausing; this lesson prices the fleet before proceeding). No instruction-file citation: corpus-side discoverability only.

## 542. Derive Carrier Liveness From Activity, Not Stale Outcome Labels

**Principle:** Family H (verify the real execution state: recent activity, not a recorded outcome field).

**Trigger:** any census, monitor, or session sweep that classifies pre-armed or queued carrier sessions by their stored outcome field (completed, error) before the carriers' scheduled fire time.

**Rule:** treat a queued carrier session's outcome label as stale creation-time state, never as a run result: re-derive liveness from activity recency (message or part timestamps, process presence) before acting on it. A census that reads outcomes alone misfiles live waiting carriers as dead and can double-report or re-arm them.

**Why:** witnessed 2026-11-27 (playbook repo): a session census reading the runtime's task index found three carriers due at the 02:00 reset labeled completed or error and nearly filed them as finished or dead; activity timestamps two minutes fresher showed all three mid-work, one of them concurrently running a learn-and-investigate flow. The labels were creation-time handshake outcomes the runtime had not overwritten.

**Additional witness:** A maintenance closeout counted four registered worktrees as active workers. The next scheduler survey identified two live peers and a free slot, alongside a separate hold from future launches. The worktree registrations established ownership and the scheduler read addressed current activity (docs/history/questions/2026-11-28-fleet-admission-separation-recurrence.md).

**See also:** the carrier-fire-failure-silent-gap row (a real turn-one death still leaves no fleet-visible record; this lesson keeps a waiting carrier from being mistaken for one). No instruction-file citation: corpus-side discoverability only.

## 543. Record Suite Collection Counts per Landing Attempt

**Principle:** Family H (verify the real collected set: the count is part of the attempt's evidence, not noise).

**Trigger:** a required-suite or full-suite run that stops a landing with a collected-test count below the expected total, before treating the red as a suite regression or rerunning blind.

**Rule:** record the collected count with each landing attempt. When a later attempt on the same tree reports a shortfall against the previous count, diagnose collection first (runner mismatch, cache or conftest drift) and only then read failures as test failures; a shortfall the same-tree rerun refutes is environmental, and the rerun is the bounded repair, not a gate defect.

**Why:** witnessed 2026-11-26 (playbook repo): a landing's required suite stopped once at 1,339 collected against the expected 1,389; the same-tree rerun collected 1,389 and passed, and the landing proceeded. The transient cost one full suite run because no attempt record carried the count to compare against. Second witness 2026-11-28 (playbook repo, the same landing): the capped full run collected 1344 against the previous attempts' 1384 - a 40-test shortfall with zero failures - and the same-tree clean-scratch rerun collected 1384 and passed, so the shortfall was a collection transient, the recorded counts decided the diagnosis, and the rerun was the bounded repair.

**See also:** the repository guidelines' testing rule that a collected count far below a suite file's test-definition count is a runner mismatch, not a small suite. No instruction-file citation: corpus-side discoverability only.

## 545. Derive Recorded Timestamps in the Writing Script, Never Hand-Typed

**Principle:** Family H (verify the real thing, not the abstraction: a recorded clock value comes from the clock, not from the session's running estimate of it).

**Trigger:** any state record, registry, receipt, or manifest a session writes with timestamp fields (last_run_at, recorded_at, decided_at, outcome_checked_at and their siblings).

**Rule:** every timestamp a process persists is computed at write time by the same process that writes the record, never typed from the session's sense of the current time. A resumed or long-running turn's internal clock drifts, and the hand-typed value lands minutes off (in this witness, twelve minutes into the future), poisoning every later consumer. The first real clock reading in a turn is the authority for values written later in that turn; when a hand-typed value is caught on a cross-check, correct it in the same turn before any consumer reads it and name the correction in the report.

**Why:** witnessed 2026-11-27 (playbook repo): a resumed scheduler turn hand-typed a registry's last_run_at and next_due twelve minutes into the future; the next command's date cross-check exposed the drift and both fields were corrected in the same turn, with real-time derivation moved into every later write script.

**See also:** #126 (run the committed bytes, not a transcription - the same anti-transcription discipline applied to verification inputs there and to recorded clock values here), #423 (re-derive every precision-critical value from disk), #124 (owner).

## 547. Retry a Failed Suite from Clean Scratch with a Base-Branch Control

**Principle:** Family H (verify the real thing: a retry's single red becomes branch evidence only after a clean-scratch rerun and a base-branch control both pass).

**Trigger:** a landing or gate suite that fails on exactly one test on a retry, where a previous stopped attempt already ran, before diagnosing the branch bytes.

**Rule:** before reading a failure as a branch regression, clear the failed attempt's scratch: the runner's JSON report lives at one fixed gitignored path (docs/tmp/test-suite-fast-feedback-runner-report.json), no machinery clears it, and a stopped attempt's report survives into the retry. Run the base branch as the control; a failure both legs refute is environmental, and the bounded-repair stop still stands. Record the diagnosis no further than source inspection supports: only artifact facts verified on disk.

**Why:** witnessed 2026-11-27 (playbook repo, a landing retry): attempt two failed one timing-budgeted test (a queue-wait floor); removing the leftover report coincided with the suite passing clean on the branch and on main, while the runner source performs no golden comparison, so the branch bytes were never shown faulty and the first session's golden-accounting wording was retraced as interpretation.

**Witness 2 (2026-11-28, playbook repo, a plan-authoring landing):** the failure shape was a shard timeout: the suite reported failed with zero failures and zero errors, the culprit visible only as `outcome: timeout` on one shard record (collected 0 of 27 under an 8-worker window). The same two-leg refutation applied; read the per-suite records, because the top-level failure count stays at zero.

**Witness 3 (2026-11-28, playbook repo, a withdrawn-question landing):** the fourth refusal hit in a calm window (load 4.75/6.05, under thresholds an earlier success had used) and the flapper changed suites again: a consult-gate suite whose shard record read `outcome: accounting_error` while carrying a real unittest error (rc 1, errors 1, counts exact). The shard label alone misleads; classify from the shard's `output_tail` and the suite-level rollup, then run the two-leg refutation (standalone green on branch and main, 67 tests plus 6 subtests each); the fifth attempt landed.

**See also:** #543 (the same-tree rerun as the bounded repair for collection-count transients); #556 (the skip-with-report landing these refutations unlock). No instruction-file citation: corpus-side discoverability only.

## 548. Embedded Validation Pipelines Use The POSIX-Portable sed Form

**Principle:** Family H (verify the real thing, not the abstraction: an embedded shell pipeline runs on the execution host's userland, not the authoring machine's; a GNU-only regex extension passes authoring and then silently matches nothing under BSD sed).

**Rule:** sed BRE extensions `\?` and `\+` are GNU-only; under BSD sed the quantifier matches nothing, so a count-extraction pipeline yields an empty string and its integer comparison fails. Author embedded validation pipelines in the `-E` POSIX ERE form (for example `sed -nE 's/^Ran ([0-9]+) tests? in .*/\1/p'`); when a validation block fails on quantifier syntax at execution time, correct the block to the portable form as a recorded plan correction instead of installing GNU tooling on the host.

**Why:** witnessed 2026-11-27 (playbook repo, exec run Task 1 boundary): a plan's two Ran-count pipelines were authored as `sed -n 's/^Ran \([0-9]*\) tests\? in .*/\1/p'`; the implement worker's standalone gates used the equivalent `-E` form and flagged that the plan's own block can never pass on this host (no gsed installed, /usr/bin/sed is BSD). The block was corrected and the correction recorded in the plan header before the final-gate boundary.

**See also:** #510 (BSD wc -l output shape before an integer comparison), #183 (a scripted structural edit is claimed only after a tree check - the same run-what-the-host-runs discipline). No instruction-file citation: corpus-side discoverability only.

## 552. Remove Variable Literals with awk, Not Bash Pattern Substitution

**Principle:** Family H (verify the real thing: a shell construct's behavior is a property of the host's shell build; exercise the construct under the real interpreter before a gate depends on it).

**Trigger:** any bash script or validation gate that strips or replaces a variable literal with `${var//"$lit"/}` style substitution, on a macOS host or any interpreter whose version is unverified.

**Rule:** before a gate relies on pattern substitution, run that one construct under the actual interpreter (`/bin/bash`, never the login shell) against the real literal, bounded by a timeout. On Bash 3.2 the substitution can fail to return outright, deterministically, for specific two-word literals, while the same line behaves in other shells. Strip variable literals with an awk `index`/`substr` loop instead; it is version-stable. A hang in a scratch run is a gate defect, not a scratch defect.

**Why:** witnessed 2026-11-28 (playbook repo, plan authoring): a validation gate's `${flat//"$lit"/}` never returned under `/bin/bash` 3.2.57 for two hyphenated two-word literals; `bash -x` traced the stop to the substitution line; an awk index/substr helper replaced it and a ten-state scratch matrix then behaved exactly as designed.

**See also:** #548 (author embedded validation pipelines in the POSIX-portable sed form; the same host-userland discipline for a different construct), #547 (clean-scratch retry with a base-branch control). No instruction-file citation: corpus-side discoverability only.

## 553. Defer a Measured Count to Run Time or Pin Its Commit

**Principle:** Family H (verify the real thing: a count is true only at the commit it was measured at).

**Trigger:** a plan, a record, or a gate that asserts a measured count (files, folders, sentences, matches) taken at a branch base or another moving ref, while parallel branches are in flight.

**Rule:** a count in a plan is consumed at execution time, so either let the task measure it when it runs, or pin the count to the exact commit and re-check at the pre-execution boundary. A count pinned only to a date or a branch name goes stale while parallel branches land, and the review then carries the correction instead of the plan carrying the measurement.

**Why:** witnessed 2026-11-28 (playbook repo, plan review round 1): a plan asserted 46 first-party skills from its branch base while the primary checkout had landed one more skill folder; the reviewer flagged the arithmetic against 51 folders on disk; the fold removed the count and gave it to the census task.

**See also:** #423 (re-derive every precision-critical value from disk), #544 (pin measured values against committed bytes). No instruction-file citation: corpus-side discoverability only.
## 554. An Invocation Refusal That Runs No Check Does Not Consume the Bounded Retry

**Principle:** Family H (classify a refusal by what it actually executed: a usage error that runs zero checks is not a gate block).

**Trigger:** a landing or gate command refuses while the bounded-repair discipline is live, before deciding whether the one retry is spent.

**Rule:** classify the refusal by what it executed, not by when it appeared. A usage refusal that runs zero checks (an argument validator naming an accepted value set, a missing required environment variable) is an invocation error: correct the invocation and re-issue at no retry cost. Only a refusal after the gate's checks actually ran (tests executed, a check reported) consumes the bounded repair's one retry. When the refusal's output does not name its layer, inspect the tool's entry path before counting the retry.

**Why:** witnessed 2026-11-28 (playbook repo, a landing under host load): the first attempt stopped at the tests gate on two timing-sensitive suites (a real gate block), and the bounded retry then misfired twice on invocation errors (a worker-count flag outside the accepted set, a missing required test-venv environment) before the corrected invocation passed the full inventory; neither misfire had run a single test, so the one retry stayed available and the landing completed inside the bounded-repair discipline. Reading either misfire as a spent retry would have stopped a green landing for bookkeeping.

**See also:** #543 (a collection-count transient refuted by the same-tree rerun is environmental, and the rerun is the bounded repair), #547 (the clean-scratch retry shape). No instruction-file citation: corpus-side discoverability only.

## 555. Anchor Scripted Plan-Body Edits on File Structure, Not on a String the Plan Quotes Elsewhere

**Principle:** Family H (a guard that asserts the absence of a string fails when that string also appears inside quoted or residual text the file legitimately carries).

**Trigger:** a scripted same-commit archive or amendment edit to a plan body, before writing the edit.

**Rule:** when a script edits a plan file by append or replace, anchor on structure (the file's verified tail, a line index, or a heading at the file's end), never on a substring membership check like `assert "## Section" not in text`: the section name can appear inside quoted task clauses or residual-findings text the plan carries verbatim, so the guard trips on text that is not the section. Chain every step of such a script with `&&` (or run it as one file), so a mid-script failure cannot leave the surrounding shell commands executing unconditionally; the 2026-11-28 slip aborted at the anchor assert while the follow-up `git mv` lines still ran, splitting the archive move from its same-commit Disposition append into two commits.

**Why:** witnessed 2026-11-28 (playbook repo, this run's archive): the append script asserted `"## Disposition of question file" not in text`, but the plan's own Task 1 clause and residual findings quote that exact heading, so the assert aborted after the for-list prune had already written, while the unchained move commands executed anyway; recovery re-derived the tail and landed the Disposition append as a follow-up commit (the squash landing re-merged the shape, but the in-branch record was split). Re-witnessed 2026-12-04 (playbook repo, the family-shard run's task-span derivation): a byte search for a section start (`## `) matched inline code quoting a heading, and a newline-anchored search returned no match because the target was the final section, whose span runs to end of file. Span location is the same family: match heading anchors at line starts, and read a last-section span as to-EOF rather than to the next heading.

**See also:** #486 (receipts live in boundary records, not plan-body text). No instruction-file citation: corpus-side discoverability only.

## 556. Land a Flake-Blocked Change with Skip-with-Report, Not a Gate Bypass

**Principle:** Family H (verify the real thing: a landing that completes through a focused test command carries its full refusal evidence in the landing commit, so the skip stays a recorded disposition, never a silent dilution of the gate).

**Trigger:** a landing gate that refused repeatedly on environmental flake, every refusal two-leg-refuted per #547, the branch diff provably disjoint from the flapping surfaces, and the retry budget spent.

**Rule:** rerun the sanctioned helper unchanged with a focused test command proportional to the diff: the suites that exercise the changed records' machinery, plus a zero-reference grep for any deleted file. Record in the landing commit message the refusal history with dates and load, each refutation's standalone result, the focused command with its counts, and the bounded-repair clause or operator direction invoked. Never edit the gate, never skip the helper's mechanics, never land without the recorded report.

**Why:** witnessed 2026-11-28 (playbook repo): the required-suite gate refused four times in one day on two flake shapes; the fifth attempt landed a one-file markdown deletion via the focused record-machinery suites (122 tests plus 23 subtests) with the whole history in the commit message, and the gate's own code was never modified.

**See also:** #547 (the refutation protocol that must clear every refusal first), #554 (a refusal that runs no check never spends the retry). No instruction-file citation: the bounded-repair rule already names skip-with-report as a sanctioned response; corpus-side discoverability only.

## 571. Declare a Plan Header's Triggers From the Gate's Live Count, Not the Origin Entry's Excluded Census

**Principle:** Family H (verify the real thing: the certification oracle's live corpus count outranks a recorded census that used a different exclusion set).

**Trigger:** authoring a plan whose header copies a `Triggers:` line from the origin prompt entry's cause check, where that check recorded Seen with a stated exclusion set (the group's own origin rows, prior plans); running the pre-round readiness gate on such a plan.

**Rule:** the header's Triggers declaration comes from the gate's own computation (`scripts/plan_readiness.py` counts every corpus record naming the plan's Surface with no exclusion set and refuses `needs-operator: T1 fires (Seen N) but the Triggers line says T1 no`); when the gate's count crosses the threshold because the group's own rows count, declare T1 yes and cite cause evidence that survives the landing riders (the surface's defect lines, the archived parent plan), never the origin rows the riders delete; record the divergence and its basis in the plan's Assumptions.

**Why:** witnessed 2026-11-29 (playbook repo, the digest-reader-honesty authoring run): the origin entry recorded Seen 2 with the four origin rows excluded; the gate counted Seen 7 and refused the pre-round check; declaring T1 yes with surviving evidence paths (the `session_digest.py` catch lines and the archived parent plan) passed the gate and kept the lean Resolution intact.

**See also:** none. No instruction-file citation: corpus-side discoverability only.

## 582. A Review Fold Stays Inside the Plan's Declared Review Scope

**Principle:** Family H (verify the real thing: the plan's surface list is the landing gate's admission contract, not review-round guidance).

**Trigger:** a review round folds a finding by editing a file outside the executed plan's declared Review Scope surfaces (the production code and tests lists).

**Rule:** apply every fold inside the plan's declared files; when the strongest fix lands outside them, record the advisory for a follow-up surface instead of editing in-run. When a landing refuses on the lean check naming an out-of-scope path, repair by reverting that fold to the declared set and rerunning the gate, never by widening the plan or the gate mid-run.

**Why:** witnessed 2026-12-02 (playbook repo, execution run): an exit-hybrid fold aligned a sibling template's prepend dedupe; the file was not in the plan's declared production list, and the landing's lean check refused the branch ("outside the plan surfaces"). Reverting the fold to the declared set and rerunning landed green; the advisory rode the exit report for a follow-up surface.

**See also:** #560 (a pinned-text edit re-runs the reader's validation block), #423 (a fold's premise verifies against the source).

## 583. Verify Exec-Prompt Origins on Disk Before Counting or Picking Entries

**Principle:** Family H (verify the real thing, not the abstraction: a file under `docs/history/prompts/exec/` is not proof its origin item is open).

**Trigger:** surveying, counting, picking, or reporting the next target from `docs/history/prompts/exec/` during maintenance or backlog capture.

**Rule:** before counting or picking any `docs/history/prompts/exec/*.md` entry as live work, confirm on disk that an `Origins:` file still exists under `docs/history/backlog/` and lacks a live `plan/` or `fix/` claim. Entries whose origins closed via plan archive or decline are unpruned zombies, not dispatchable work.

**Why:** witnessed 2026-12-02 (playbook repo, interactive maintenance exec): probing `Origins:` on disk showed 6 of 8 remaining exec prompts pointed to deleted origins (5 closed by plan archives, 1 by meta-freeze). A 7th had 1 deleted origin and 1 live `plan/` claim, leaving 1 live entry; two same-day backlog rows miscounted filenames as 4 to 6 live entries.

**See also:** #564 (re-derive every carried pointer from disk), #580 (verify prompt instructions on disk before trusting them).


## 607. A one-shot automation armed from a session fires back into that session

**Principle:** Family H

**Rule:** arming a one-shot carrier from a bound session does not produce fresh context on this runtime. The fire recycles into the arming session's own conversation as a new turn. Route fresh-context continuation through a fresh chat or the recurring parent's fire instead. Never arm a one-shot successor expecting a new session to receive it.

**Why:** witnessed twice on 2026-12-05 in `sess_38162aab`. `automation-e91c9644` fired 18:04 and `automation-1be58ceb` fired 18:28. Both delivered their payloads as turns in the same conversation that armed them. Earlier witness: 2026-12-02, `automation-f9c9b344` (fire delivered into the arming session). A context-wall successor walk that takes the fresh-chat clocked create from a bound session therefore gets no fresh context. The bound session must end at its boundary and leave the durable handoff for the parent's fire or an operator fresh chat.

**See also:** #339 (armed resume payload delivered into a second session makes a two-owner race), #564 (re-derive every carried pointer from disk).

## 638. Derive an Exact Site Inventory by Exhaustive Sweep, Not Targeted Greps Seeded by the Origin Row

**Principle:** Family H (verify the real thing: an inventory claimed as exact is a measurement over the surface files, not a restatement of the row's named forms).

**Trigger:** authoring a plan whose scope or Assumptions claims a complete site list (for example "the sites are exactly lines N and M") on a basis of targeted greps for the forms the origin row names.

**Rule:** before claiming an exact site inventory, run one exhaustive mechanical enumeration over each surface file (every interpreter start, command line, or defect-form instance, pattern-class wide rather than form-specific), and derive the validation battery's presence pins and forbidden needles from that sweep's output so every enumerated site flips; a grep that only confirms the row's named forms verifies nothing beyond the row, siblings inside the same must-fix files stay invisible, and a battery built on the partial inventory under-verifies the plan's own absolute claims.

**Why:** witnessed 2026-12-07 (playbook repo, the lessons-index guard authoring run): the plan claimed "exactly" four bare-invocation sites from greps seeded by the origin row's named forms; the r1 review panel's full interpreter-start enumeration found three sibling bare invocations inside the same two must-fix files (a sharded-corpus dup-check alternative and both migrate procedure commands), falsifying the plan's correctness criterion, Outcome sentence, and inventory bullet while every Done-when grep still passed; the fold widened the plan from four to seven sites and extended the battery from four pins and two needles to seven pins and five needles.

**See also:** #571 (the same verify-the-live-surface principle applied to the Triggers header's count source), #7 (re-derive the edit inventory from live bytes at execution start; this is the authoring-side species).

## 655. A Digest Cross-Check Reproduces the Recorded Derivation, Not an Adjacent Hash

**Principle:** Family H (verify the real thing, not the abstraction: the comparison object of a precision-critical digest check is the byte object the recorded digest was derived from, not the producing tool's stdout).

**Trigger:** re-verifying a recorded content digest before a precision-critical step (commit, landing, lock, archive) when the record was produced by a tool that also prints its own content hash in its output (span tools, seal printers, receipt or digest reporters).

**Rule:** reproduce the recorded derivation pipeline when re-deriving a digest. When the producing tool prints its own content hash in its output, compare against that printed hash; never pipe the tool's stdout through a hash command and compare the result. Wrapper text (status lines, verdict lines, headers) makes the two figures incomparable and turns a true match into a false mismatch. On a mismatch, re-run the recorded pipeline and read the record's own digest source line before declaring drift.

**Why:** witnessed 2026-12-09 (playbook repo, execute-plan Step 1.3 span-digest equality): the launch record held the task-span sha that the span tool prints inside its own output; the boundary re-check piped the tool's spans-only stdout through a hash command, got a different figure, and read it as worktree drift; re-reading the tool's printed task-span line resolved the mismatch as a wrong-object comparison over an unchanged span. The repo rule to re-derive every digest from disk was followed and still produced the false alarm: re-derivation must reproduce the recorded derivation, not merely run some hash over nearby bytes.

**See also:** #652 (a declared literal verification scans the complete drafted set), #423 (a fold verifies each imported finding premise against the source).

No instruction-file citation: corpus-side discoverability only.

## 658. A Mechanical Verdict Grep Reads the Whole Record, So Keep Gate Tokens Out of Finding Titles

**Principle:** Family H (verify the real thing, not the abstraction: a gate that "reads the verdict" greps the whole file, not the verdict line).

**Trigger:** writing a plan-review record whose finding title or quote contains a verdict token the commit gate greps for.

**Rule:** the plan-review gate hook matches `No-Go`, `ready=no`, and `Ready for execution: No` anywhere in the newest review file. Reword a finding title or quote that names such a token (for example, say "the not-ready verdict token") and keep the real verdict line the only place it appears. Read the hook's grep before assuming it parses a field.

**Why:** witnessed 2026-12-12 (playbook repo, a plan review record): a finding title quoted a gate token and the hook blocked a plan commit although the verdict was Go. Rewording the title cleared it.

**See also:** #456 (review-staging hard gates and their closed vocabularies). No instruction-file citation: corpus-side discoverability only.

## 659. A New Lens Rule Sits Under the Phase Whose Run Condition Covers Its Target Diffs

**Principle:** Family H (verify the real thing, not the abstraction: a rule's heading is its run condition, not a topic label).

**Trigger:** adding a rule to a review lens file that has phases with their own run conditions.

**Rule:** name the phase and its run condition for the new rule, place it under that phase, and give it a pattern tag that findings can cite. A rule under a phase that does not run on the targeted diffs never fires, and an untagged rule cannot be cited.

**Why:** witnessed 2026-12-12 (playbook repo, a documentation-lens change): a prose-clarity rule was first written under the missing-documentation phase, which runs only when code changes lack docs, so it would not fire on comment-only diffs and had no tag. A reviewer found it; moving it to the prose phase and tagging it fixed it.

**See also:** #28 (routing state sweeps the composed duty chain, not only its declaration). No instruction-file citation: corpus-side discoverability only.

## 660. A Claim Slug Follows the Branch Convention, Not the Dated Plan Filename

**Principle:** Family H (verify the real thing, not the abstraction: a claim check is only as good as the name it searches for).

**Trigger:** writing an execution child brief, or any claim name, for a plan whose filename starts with a date.

**Rule:** derive the claim slug by dropping the leading `YYYY-MM-DD-` from the plan basename, so the claim is `exec/<slug>-t<N>` as the existing branches show (plan `2026-12-13-deployed-prompt-hook-drift-probe` claims `exec/deployed-prompt-hook-drift-probe-t1`). Before dispatching, list `git branch --list 'exec/*' 'plan/*'` and match on the slug, not only on the exact name about to be created, so a peer's claim under the convention is seen.

**Why:** witnessed 2026-12-14 (playbook repo, a maintenance exec run). The orchestrator briefed two children with the dated slug, so `exec/2026-12-13-racing-question-file-appends-corrupt-frontmatter-t1` did not collide with a parallel run's `exec/racing-question-file-appends-corrupt-frontmatter-t1`. The parallel run landed the plan first. The child's landing stopped on a rebase conflict, and its branch was force-deleted, leaving two unreferenced squash commits. The second child used the same dated form and avoided a collision only by timing.

## 661. A Budget Cap Makes a Larger Input a No-Op: Compute the Effective Value Before Tuning

**Principle:** Family H (verify the real thing, not the parameter name: a constant whose formula is capped has a smaller effective range than its name suggests).

**Trigger:** tuning a timeout, grace, or budget whose value comes from a formula with min or max bounds.

**Rule:** Before choosing a candidate value, compute the effective value at each candidate from the formula. Candidates above a cap produce the same effective value, so a result that does not change between them cannot be caused by that input.

**Why:** witnessed 2026-12-16 (playbook repo, the self-test grace experiments). The worker snapshot budget is `min(0.5, max(0.1, grace / 4))`. Grace 2 already reaches the 0.5 cap, so grace 5 would change nothing on that budget. Measured: the snapshot failed 37 of 40 calls at grace 0.1 and passed 40 of 40 at grace 1 and 2. Witnessed again 2026-12-17: the global-deadline plan assumed the cleanup grace was not an input, but the same formula feeds the collect worker's snapshot budget (0.075 s at grace 0.1), so the assumption held only until the formula was computed. Witnessed again 2026-12-18: a plan keyed a hang rule to the 60 second per-script limit, but the gate runs the runner's default routine context, which does not enforce that wall (a hang ends by the 90 second silence stop), so the rule would never have fired in the gate; a plan review caught it by reading the runner source. Check which mode the real invocation uses before relying on a limit that only one mode enforces.

## 663. Reproduce a Failing Suite Under the Runner's Own Environment Before Classifying It

**Principle:** Family H (verify the real thing: a direct call is a different environment from the harness that reports the failure).

**Trigger:** classifying the failures of a test suite by running its file by hand.

**Rule:** Run the file with the same interpreter and PATH the task runner uses (the configured test venv first on PATH), or through the task runner itself. Only after that, read the failures. An environment error is not a test result.

**Why:** witnessed 2026-12-16. A direct `python3 -m unittest` call without the venv on PATH failed dozens of tests with `RuntimeError: run the required-suite runner with the configured test virtual environment active`. The same file under the venv had one real failure. Witnessed again 2026-12-17: `python3 -m unittest` with the system interpreter, which has no pytest, made the collect step fail with an empty `collection_error` before any test ran.

## 673. Attribute a Branch or Worktree to Its Creator From Its Reflog, Not From Its Name

**Principle:** Family H (verify the real thing, not the abstraction: a name is a label, the creation record is the evidence).

**Trigger:** stating who created a branch or worktree, or whether this session owns it, before any cleanup or removal.

**Rule:** Read the branch's creation entry first: `git reflog show --date=iso <branch>`, where the oldest line reads `branch: Created from <base>`, and the commit history. State ownership only from that record and from this session's own actions. A naming pattern or an assumed session type is not evidence.

**Why:** witnessed 2026-12-18 (playbook repo, a cleanup question about two work branches). The first answer attributed both to another session's investigate run from their names and timing, with no record checked. The reflog then showed the creation times and that both came from main. It did not name a session, so the owner stayed unverified. Ownership decides removal: a peer's worktree can hold unlanded work. See also #649 (reflog timestamps).
