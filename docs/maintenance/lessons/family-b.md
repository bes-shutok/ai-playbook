## 55. Compose the Plan-Archive Rider Before the Landing Critical Section

**Principle:** Family B (ordering: a gate that classifies by diff shape only
sees what the landing range carries; a missing rider is not an error, it is a
silently absent side effect).

**Trigger:** a plan-execution landing is about to run, and the plan file is
still at the plans root with no archive rider commit composed on the run
branch.

**Rule:** the archive egress gate fires only when the landing range itself
moves a plan out of a plans root; a landing built without the archive rider
passes every gate and lands the ticked plan unarchived at the plans root.
Compose the archive move (and the completion-pass disposition section) as a
rider commit BEFORE the landing critical section. Recovery after such a
landing is a second mini-landing: fresh branch off the moved base tip,
cherry-pick only the archive rider commit, probe, lock, land; do not rebase
the original run branch, whose content commits already live in the base tip
through the squash and conflict against themselves.

**Why:** witnessed 2026-10-15 on two same-day execution landings: the first
run composed the rider pre-landing and the egress gate verified its review
evidence; the second run landed without the rider, the gate stayed silent
(no egress in range), and the repair needed the recomposed-branch
mini-landing above plus an orphan staged-copy cleanup in the primary
checkout (staged ancestor-blob bytes of the plans-root path the rename
deleted).

**See also:** #54 (the landing helper's flag contracts), #51 (scoped range
edit anchoring).


## 57. A Per-Commit Gate Reads History, Not the Tip

**Principle:** Family B (ordering: a gate that classifies each commit's
diff in the unlanded range keeps judging that history no matter what
the tip's bytes say afterwards).

**Trigger:** a pre-landing audit refuses a range-carried change (an
unwitnessed index-entry removal, an egress move), and the tempting fix
is to restore the expected bytes at the tip.

**Rule:** byte-level repair cannot clear a per-commit gate: the
offending commit still rides the branch and every re-run re-reads it.
While the branch is unlanded, rewrite the history instead - `git reset
--soft` onto the base, then re-commit the work in clean layers so every
removal carries its own witness. Once landed, the gate's record is
history and the remedy is an additive follow-up, never an amend.

**Why:** witnessed 2026-10-16 (playbook repo): after an over-pruned
entry was restored byte-identically from the base, the prune audit
still refused with the same unwitnessed-removal finding because the
rider commit still carried the deletion; the same audit passed after
the soft-reset re-commit showed exactly one witnessed removal.

**See also:** #55 (same gate family: the landing range decides), #56
(the interior-inventory assertion that prevents the over-prune).


## 79. Reconcile Tracked-File Deltas Before Worktree Removal

**Rule:** a run's teardown step that removes its worktree runs into
`git worktree remove`'s clean-tree gate over TRACKED files: ceremony steps
that append to tracked files (a finalize writing telemetry rows into a
tracked ledger) leave the worktree dirty and the removal refuses. Land the
tracked delta as an additive primary-checkout commit first, after verifying
the diff is exactly the ceremony's appended lines; gitignored residue never
blocks the gate, so after tracked reconciliation a forced removal is safe
for gitignored artifacts already migrated out.

**Principle:** Family B (ordering: a clean-tree gate sees the tree as the
run's own preceding steps left it; reconcile the run's tracked mutations
before the step that demands cleanliness).

**Trigger:** a worktree-bound run whose closeout ceremony writes into
tracked files, followed by worktree and branch teardown.

**Why:** witnessed 2026-10-16 (playbook repo): a plan run's finalize
appended three override rows to the tracked gate liveness ledger inside the
run worktree; the subsequent removal refused on the modified tracked file.
The delta was verified as exactly the appended lines, landed as an additive
primary commit, and the forced removal cleared the worktree.

**See also:** #55 (compose landing-critical artifacts before the critical
section: the same ordering family at the landing boundary); #73 (re-apply
post-squash follow-up deltas from the default tip).

## 81. Run the Done Boundary Setup Before Any Production Edit

**Principle:** Family B (ordering: a gate that classifies the tree at setup time must observe the tree before the run mutates it).

**Superseded (2026-10-29):** by the landed worktree-run workflow (the run opens its worktree with its own Phase 0 setup and closeout-baseline capture; done setup runs once at the final closeout) - no numbered successor lesson; nearest live family: #166 Transfer the Run Inputs In Before the Done Boundary Setup. Its 2026-11-04 staged-own-product arm stays live: recover that done-boundary refusal class with the ownership grant `setup --owned-path <path>`; narrative: docs/history/plans/completed/2026-10-17-done-setup-task-owned-start-dirt-claims.md. Witness narratives (2026-10-16/17 start-dirt refusals; 2026-11-04 staged-own-product refusal): docs/history/lessons-narratives.md Lesson #81.

## 146. A Fail-Closed Refusal Names an Absent Input Absent, Not Only Unreadable

**Principle:** Family B (error-policy propagation: absent and unreadable are distinct unsuitability causes of a guard, and the refusal message routes the operator's first diagnosis).

**Trigger:** writing or widening a fail-closed refusal message for input that may simply not exist yet (a record never written) alongside genuinely corrupt or undecodable input.

**Rule:** the refusal distinguishes an absent input from an unreadable one, or names both worlds ("absent or unreadable"), so a never-recorded input does not read as corruption; widen the message rather than replace it, preserving the refusal tokens callers and tests match on.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 2 review): an absent state file refused with "is unreadable", reading as corruption rather than never-recorded; the message widened to "absent or unreadable" with the docstring and comment naming both, and every existing token assertion held unchanged.

**See also:** #142 (the catch tuple behind the same refusal).

## 154. A Refusal's Remedy Points at the Surface the Flagged Defect Lives On

**Principle:** Family B (error-policy propagation: the remedy line routes the operator's first repair the way the refusal wording routes the first diagnosis; a remedy naming one canonical surface strands the class members whose defect lives elsewhere).

**Trigger:** writing or widening a gate refusal's remedy text for a refusal class whose flagged items can live on more than one input surface, or aggregating several refusal classes behind one shared remedy arm.

**Rule:** the remedy directs the repair to the surface where the flagged defect actually lives, derived per flagged instance; a class-aggregate arm prints each refusal class its own remedy rather than one shared line, and a remedy that cannot close the class it prints for (a migrate re-run for a citation refusal) is never printed for that class.

**Why:** witnessed 2026-10-21 (playbook repo, plan gate-removal-closeout-accounting Task 1 and its review): the closeout gate's aggregate refusal arm printed the migrate remedy for every class, including citation refusals no migrate run can satisfy; the class split fixed that, and the review then caught the new citation remedy naming the plan header for claims-file refusals - the fold directs the repair to the surface where the citation lives.

**See also:** #139 (which artifact closes the empty-owned-set refusal), #144 (the help text a conditional refusal co-evolves), #146 (the refusal wording routing the first diagnosis), #71 (identify the pinned invocation before repairing).

## 157. A Mode Created to Adjudicate One Thing Cannot Pass on a Skip

**Principle:** Family B (fail closed where the surface owns the decision: an outcome verdict is machine-readable authorization, and a skip that leaves the mode's only question unanswered is a refusal, not a pass).

**Trigger:** adding or reviewing an epilogue that maps internal skip/early-return shapes onto an OUTCOME line, in a mode (or flag combination) whose sole purpose is producing that verdict.

**Rule:** in a mode whose only authority is the verdict it prints, a missing disposition (any skip shape) maps to fail with the skip reason echoed; the worktree-mode skip-then-pass stays defensible only where an independent gate owns the underlying decision. Enumerate every reachable skip shape and give the fail arm a probe, not just the pass arm.

**Why:** witnessed 2026-10-21 (playbook repo, plan gate-removal-closeout-accounting Task 2 review): the branch-only gate failed only on an explicit retained status, so a missing manifest, a manifest with no branch record, an unresolved branch, or a non-git target all fell through to OUTCOME: pass, exit 0, with zero branch accounting; OUTCOME: pass is what the done operator sequence keys on, and the probe proved each shape live.

**See also:** #154 (the refusal names the surface the defect lives on - the skip line the fail arm echoes), #131 (fail-open report shapes).

## 165. Full-Mode Plan Readiness Stales on Progress Ticks; Run Pre-Round at Task Boundaries

**Principle:** Family B (ordering: a check that binds to byte identity runs after the last write that changes those bytes, never between writes).

**Trigger:** executing a certified plan whose Validation block or Done-when invokes full-mode `plan_readiness.py` while tasks remain; the first boundary's checkbox ticks have already changed the plan bytes the certification sidecar digests.

**Rule:** at task boundaries run only the `--pre-round` invocation (structural checks, review record not consulted); run the full-mode invocation once, at Phase 2, after the corrections chain's zero-round re-bind binds the certified record to the final ticked bytes. A full-mode exit 1 mid-run naming a stale sidecar digest is the boundary's own ticks, not a task defect: record it as a witnessed deferral naming Phase 2 on the boundary row and never edit the plan, the sidecar, or the validator to clear it; stash-prove the failure pre-exists the task's change before attributing it.

**Why:** witnessed 2026-10-21 (playbook repo, plan-validation-command-undefined-repo execution): Task 1's boundary commit ticked four checkboxes; Task 2's implement pass then inherited full-mode exit 1 on the r3 sidecar digest, stash-proved the failure present without its own change, and deferred the re-bind to Phase 2 instead of working around it, keeping the task's five gates green and the plan bytes untouched. Second witness (2026-10-31, playbook repo, a plan-execution Phase 2): the re-bind was a fresh focused plan-review round re-producing the record against the final ticked bytes (new round, run id carried from r1) - never an implement worker or a sidecar edit; the folded disposition section counts as a bytes change, so the re-bind round runs after it.

**See also:** the fold-side twin at the review-loop lesson on re-binding the closure certification's `source_digest` after a cap-round fold (the same digest-binding invariant at the review side), #43 (shell cwd resets between calls; re-derive at each boundary).
## 166. Transfer the Run Inputs In Before the Done Boundary Setup

**Principle:** Family B (ordering: a setup step that resolves project facts observes the transferred tree, so the transfer-in precedes it).

**Trigger:** entering a fresh ad-hoc worktree for a run that will commit through the done boundary.

**Rule:** run the Worktree-first transfer-in (the facts file and the reviews home) before `done_run.sh setup`, even though the boundary setup is the first edit-time action: the setup's run-manifest writer resolves the facts keys and refuses without them, and a refused attempt leaves the done lock held by the now-dead shell. A transferred-in reviews home also needs the setup's staging classification before the manifest write: enumerate unclaimed candidates with the sweep-gates lib's `--emit-foreign-candidates` invocation and re-run setup with `--foreign-review-from`. Release an abandoned hold only with the original token from the failed setup's own stdout, after corroborating the lock's meta.env repo_root against the checkout - never by stealing it from a fresh acquire path.

**Why:** the dated witness narratives (2026-10-21 through 2026-11-22) moved to docs/history/lessons-narratives.md Lesson #166 (transfer-in setup refusal witnesses). Kept arm statements: "the operative token for the run's later boundary legs is the newest successful setup log's, never a refused attempt's"; "The recipe may name the lock, but the resume re-derives the directory and token from the run's setup log before touching it."; "the classifier matches repo-relative paths"; "documents present before the run-start marker classify foreign without the flag"; "the pre-lock emit-then-filter recipe (the run's own three records excluded from the candidates file, since a path both owned and foreign refuses)"; "the remedy was a whole setup re-run passing --foreign-review-from from the start (the dead first generation's token abandoned; the operative token still only the newest successful setup log's)".

**See also:** #81 (the boundary setup precedes every owned edit; the transfer-in is not an edit and precedes the setup), #104 (archive origin rows covered, never rm).

## 178. A Pre-Existing Scan Failure at the Merge Base Reorders the Run Before Its Own Picks

**Principle:** Family B (ordering: a blocked gate is the run's highest-urgency item, ahead of the work the run was picked for).

**Trigger:** an ad-hoc or plan run whose required validation suite (pins, hygiene, readiness) fails at the run's own merge base, with the failing span owned by an already-queued item rather than by the run's delta.

**Rule:** when a landing-required suite fails at the merge base, re-derive from disk that the failure pre-exists the branch (run the suite at the base tip), then treat the failing span's reconciliation as the run's first landing: if its owner entry's timing gate has lifted, execute that entry inside the run, consuming one of the run's slots, before landing the picked work; never land around a red suite and never record the failure as the run's own defect. A suite failure that only the base shares is a queue-ordering fact, not a landing blocker for the span's fix.

**Why:** witnessed 2026-10-22 (playbook repo, exec-mode run, max 3): the pins suite failed at the merge base on a live-vs-archive backlog twin owned by an EXEC-PROMPTS dedupe entry whose freeze had just lifted; executing that entry as slot one unblocked both remaining landings, and the originally-planned third pick (medium urgency) dropped off instead.

**See also:** #99 (the landing runs through the landed helper), #34 (the landing helper's flag contracts), and the ad-hoc backlog arm's broken-span reconciliation clause (`agents/skills/maintenance/decisions.md`).
## 185. A Re-Bind Round's Seal Binds round_close_commit to the Commit Where the Certified Bytes Landed

**Principle:** Family B (ordering and identity: a seal's close anchor is the commit whose tree carries the certified bytes, not whatever commit is HEAD when the seal is written).

**Trigger:** closing a Phase 2 progress-tick re-bind round (lesson 165) whose corrections chain terminates in a seal entry for a round certified before the plan's landing squashes moved the tip past the certified bytes.

**Rule:** set the re-bind seal's `round_close_commit` to the ancestor commit at which the certified round's bytes landed (the covering squash landing commit), never the current tip. The staging validator refuses the tip-bound shape ("hop commit dated before the seal entry's round-close commit") because every hop in the chain predates a tip anchor by construction. Derive the value from git history (the commit whose subject carries the covering landing), not from a predicted future sha.

**Why:** witnessed twice in one run (2026-10-22, playbook repo, exec-mode max-3 run, two plan executions): each Phase 2 re-bind round first drafted the seal with the then-current tip as `round_close_commit` and hit the same seal-integrity refusal; re-binding the close anchor to that plan's covering landing commit cleared both.

**Third witness (2026-10-23, authoring certification r2):** the identical refusal fires on a corrections row's `evidence_commit`, not only on a seal's close anchor: an initial anchor at the round-start commit refused with "hop commit dated before the seal entry's round-close commit", and re-pointing the hop at the commit whose tree carries the corrected bytes (here the round-close commit itself) cleared it. The general form covers both artifacts: every hop's commit anchor is the commit whose tree carries the bytes that hop claims, at or after the chain's close anchor.

**See also:** #165 (the re-bind duty this seal closes), #182 (the digest-binding invariant the same records carry), #32 (the machine-resolvable seal shape).

## 186. Execution Review Records Resolve Through the Canonical Artifact Slug, and a Certification Round Stages Blocking Findings Only

**Principle:** Family B (ordering and identity: a review series is keyed by the plan's canonical artifact slug, and the round verdict is a function of the staged-findings set).

**Trigger:** producing an execution-run review record pair with `scripts/produce_exec_review_record.py` during execute-plan Phase 3, then running the full readiness gate over the assembled series.

**Rule:** pass `--artifact-slug <print-artifact-slug output>` explicitly: the producer's default (the kebab-cased date-prefixed plan filename stem) names records the readiness gate's series resolution cannot see, so the gate keeps reading the authoring series' last round and reports a false stale-digest refusal ("plan bytes changed after review r5") even though a fresh certified round exists on disk. And stage blocking findings only at a certification round: the producer derives the sidecar verdict mechanically (any staged finding yields verdict `no`, an empty staged set yields `yes`), so deferred watchlist rows belong in the finding round's triage columns, never in the certification round's findings list (D-8 clause 2: non-blocking findings never force a re-round). Also match the small schema surfaces the hard validator enforces: `--round` takes the integer continuing the authoring series' numbering, and the metadata `Last fix commit:` line must equal the sidecar sha byte-for-byte.

**Why:** witnessed 2026-10-23 (playbook repo, maintenance-plan-authoring-authorization execution): four readiness-gate refusals in a row (stale r5 digest, verdict no, metadata disagreement, then resolution) collapsed once the pair was re-produced under the artifact slug with an empty certification findings list. Second witness 2026-11-02 (playbook repo, an exec run's archive-egress gate): the round number must stay OUT of `--artifact-slug` - passing `<slug>-exec-r1` made the producer emit `...-exec-r1-r1.md`, which the egress gate's `*-plan-review-<slug>-exec-r<N>.md` grammar cannot match; the record was deleted and re-produced with the bare `<slug>-exec` so the producer appends `-r1` itself. Third witness 2026-11-02 (playbook repo, an authoring run's name-shape probe): the plan-review series' optional identity token sits BETWEEN the artifact slug and the round number (`<date>-plan-review-<slug>-p<8hex>-r<N>.md`); renaming a pair to `<...>-r<N>-p<8hex>.md` fails the same probe even though every token is present, and the probe's refusal message prints the discovery glob - derive the rename from that glob, not from the token's order of mention in the template prose. Fourth witness 2026-11-04 (playbook repo, an authoring run's r1 round close): the pair was minted with infix-less round names because the plan's own declared series prose showed the no-infix glob, while the sidecar's plan_identity field made the infix mandatory; the probe refused at round close and the repair renamed both artifacts under `identity_token(plan_path)`. Mint-time rule: build the identity-qualified filename from the probe grammar and the identity helper at write time, never from the plan's series prose - the prose is declarative, the probe grammar is the contract. Fifth witness 2026-11-21 (playbook repo, an authoring run's r1 round gates): the untokened shape rode THREE surfaces at once - the plan's declared series glob, the phase-0 round-start record's artifact paths, and the panel dispatch prompt - so the panel minted untokened paths, the name probe refused at the gates, and the repair renamed the pair under `identity_token(plan_path)` and folded the plan's Metadata glob to the tokened series in the same batch; phase-0 records and dispatch prompts that name artifact paths must use the tokened shape or defer naming to the gate grammar. Producer-side constraints (witness 2026-11-14, an execution closeout's egress record): the findings JSON rejects an `overflow` key outright, and the staging validator's per-worker Low budget (max 2) applies at production, so over-budget worker findings must be merged into combined findings before the producer runs, not after.

**See also:** #182 (the digest preimage the certification binds), #185 (the seal's close-anchor identity), and the series-token-infix lineage (per-worktree series tokens) for the sibling naming surface.

## 188. A Redirection Chain Is Processed Left to Right: `2>/dev/null >&2` Discards stdout

**Principle:** Family B (shell mechanics with a silent failure mode; #184's
neighbor).

**Trigger:** appending an error-suppression suffix to a command whose
output should reach stderr, e.g. `sed ... file 2>/dev/null >&2`.

**Rule:** order redirections by their dependency: `>&2` clones stdout to
whatever fd 2 is AT THAT MOMENT, so `cmd 2>/dev/null >&2` sends stdout to
/dev/null (fd 2 was already re-pointed); write `cmd >&2 2>/dev/null` when
the output must reach the real stderr and only the command's own
diagnostics belong in the bit bucket.

**Why:** witnessed 2026-10-23 (playbook repo, dead-run-resume-claim-
conversion execution): the claim gateway's refusal paths echoed captured
helper stderr through `sed 's/^/  /' "$err" 2>/dev/null >&2`, and every
echo silently vanished, six refusal arms carried no evidence lines, the
test suite asserted on strings that could never appear, and the debug cycle
cost a full instrument-and-rerun pass before a five-line isolation test
showed the ordering as the cause. The fix is mechanical and untestable by
reading: only a fixture that captures the chained form catches it.

## 189. A Nonzero Function Return Dispatched After a Semicolon Exits Under `set -e`

**Principle:** Family B (shell mechanics; #184, #187, and #188 are the
neighbors).

**Trigger:** capturing a function's verdict with `fn; rc=$?` inside a
`set -e` script, intending to branch on `rc`.

**Rule:** a bare simple command's nonzero status trips `set -e` before the
`rc=$?` assignment ever runs (the script exits with the function's status);
dispatch through a condition context, `if fn; then rc=0; else rc=$?; fi`,
or `fn || rc=$?`; the same applies to arithmetic and test builtins in
unprotected positions.

**Why:** witnessed 2026-10-23 (same execution): the claim gateway called
its conversion arm as `try_dead_run_conversion "$holder"; rc=$?` and the
arm's deliberate nonzero verdicts (2 = no context, 3 = lost race) became
silent whole-script exits carrying the function's own status, eight test
failures with exit code 2 and no message pointed at the call site only
after the if-context rewrite. Re-witnessed 2026-11-13 (playbook repo, an
emission transaction): `checker > out 2>&1; rc=$?` under `set -e`; the
checker's legitimate nonzero verdict (pre-existing violations it reports)
killed the script before the capture line, and because every byte of
output was redirected into the capture file the turn failed with zero
terminal output - when a `set -e` script dies silently, read the capture
file first, then check the dispatch form. Re-witnessed 2026-11-25 (playbook
repo, a landing-test script): a no-match guard helper was authored as
`expect_no_match() { grep -qF "$needle" "$file" && { echo FAIL; exit 1; }; }`
under `set -e`, so on the guard's clean outcome grep's rc=1 became the
helper's return and the next plain call site killed the whole script on a
passing check - the authoring-side sibling of the dispatch rule: a guard
helper whose clean verdict rides the probe's failure code returns 0
explicitly on that path (`if grep -qF ...; then ...; fi`), never leaking
the probe's status as the helper's return.

## 196. Re-Probe the Toolset at Each Session Instance Before Honoring a Recorded Absence

**Principle:** Family B (identity: an environment verdict binds the instance that wrote it, not the lineage; cap-blocked is not toolset-absent).

**Trigger:** resuming or continuing a session whose conversation or state records say the toolset lacks scheduling primitives (the reduced-toolset terminal park), before acting on that record.

**Rule:** re-probe with one real primitive attempt (an actual create, not another listing) at each new session instance before honoring a recorded toolset absence; a continuation can carry primitives its pre-continuation instances lacked. In the other direction, a refused create is not proof of absence: name which blocker fired (a lingered-spawner create cap lifts by deleting the own spawner; an absent primitive lifts by nothing), and record that distinction, never a bare "reduced toolset".

**Why:** witnessed 2026-10-23 (playbook repo): the pending_rearm park carried two recorded toolset-absent discharge failures (2026-10-22 23:05, 2026-10-23 04:08), and the resumed instance's first real create succeeded first try, arming the D-3 carrier; the same day a peer session corrected its own earlier "listing-only toolset" record to "the primitives were present, the cap was the blocker". Both misread directions landed in records within one day.

**See also:** #194 (re-derive mutable state at the point of action; this is its instance-scoped environment-fact arm), #160 (probe by attempting, not by listing).

## 217. A Shared-Index Squash Landing Commits the Whole Index: Verify the Staged Set Is the Run's Own Immediately Before the Landing Commit

**Principle:** Family B (shared-checkout assumption; the staged set you commit is whatever the shared index holds at commit time, not whatever you meant to stage).

**Trigger:** a squash landing built with `git merge --squash` (or any commit form that consumes the shared index) in a checkout other sessions share, especially one where you staged, stashed, or unstaged paths around a blocked merge.

**Required behavior:** immediately before the landing commit (not just before the merge), re-derive the staged set with `git diff --cached --name-only` and require every path to be one the run owns; a foreign staged path is parked for its owner, never swept into the landing. Stash/unstash cycles around a blocked merge make this check load-bearing: a stash restored with `--index` puts the peer's dirt back into the exact index the next commit consumes. This is the landing-commit sibling of the own-edit word-diff check on corpus commits (#134): that check guards authored record commits, this one guards the landing's mechanical index consumption.

**Why:** witnessed 2026-10-25 (playbook repo): a peer session's staged `document-registry.md` deletion blocked a squash merge; the landing session stashed the dirt, merged, restored it with `--index`, then ran the landing commit, and the peer's staged deletion landed inside the run's landing commit (caught in the post-landing self-audit; the diff sat recoverable in a stash). A pre-commit `--cached` cross-check would have refused it at the write site. Re-witnessed 2026-11-01 (playbook repo, an exec run's record commit): the sweep is not landing-only: a receipt commit made with a plain (non-pathspec) `git commit` in the shared primary consumed the shared index wholesale and landed a peer session's pre-staged deletions of three backlog rows alongside the receipt; base-branch immutability forced an additive restore commit for the repair, and the owning peer must re-stage if still intended. The `git diff --cached --name-only` ownership check applies to every commit in a shared checkout, record commits included, not only landing commits.

**See also:** #6 (build the squash from a tree merged with the current default branch), #134 (own-edit check for record commits; same foreign-content class, different commit surface), lesson 545 in the user corpus (derive a landing commit's pathspec from the branch delta).

## 219. A Heading-Sliced Section Parser Must Treat Slice End as a Terminator, Not a Failure

**Principle:** Family B (error-policy direction: the end of a data slice is valid input, so it routes to termination, not to an exception).

**Trigger:** scripting a mechanical resolution over a conflict or diff in a rolling log whose sections are delimited by headings (resolving a rebase conflict over `docs/history/backlog/PLAN-PROMPTS.md` is the witnessed instance), or writing any "take from here to the next `## ` heading" slice.

**Rule:** when a section is delimited by the NEXT heading, the last section in the slice has no delimiter: treat end-of-slice as the terminator in the same branch as a found heading. A `StopIteration` (or a not-found refusal) from the next-heading search on the final block is a parser bug, not data corruption; the bounded response is to add the end-of-slice arm and rerun, never to conclude the log is malformed.

**Why:** witnessed 2026-10-25 (playbook repo, rebase-conflict resolution over the plan-prompt log after a peer landing): the resolution script located each entry by the next `## ` heading; the pruned entry was the LAST block in the conflict slice, the search found no following heading, and the script died on StopIteration mid-resolution, costing one round before the terminator arm was added.

## 261. A Dead Session's Per-Worktree Done Lock Recovers From meta.env Through the Orphaned Arm, Never From a Recaptured Export File

**Principle:** Family B (ordering/state: the lock's own on-disk record is the recovery source of truth; a captured shell transcript is not an export file).

**Trigger:** resuming work after a session died holding a per-worktree done lock (mid-run interrupt, quota wall, crash), with the acquiring shell's env exports lost.

**Rule:** recover the hold from the lock directory's own `meta.env` (token, label, holder pid, repo_root): verify the recorded holder pid is dead, then release via the lock script's orphaned arm with only the lock directory path in env - the verified-dead gate is the release's authority, not a re-supplied token. A `tee` capture of the setup banner is not a sourceable export file (interleaved status lines abort `source` mid-file), so "re-export from your acquire output" fails when the only capture is the banner; the env-less orphaned release keyed by the recorded directory is the working path, and it works even after the worktree the hold keyed on is gone.

**Why:** witnessed 2026-10-26/27 (playbook repo): an exec run interrupted between two worktree picks left both per-worktree done locks held by dead shells; sourcing the tee'd setup outputs failed on their non-export lines, and both holds released cleanly through the orphaned arm (holders verified dead, ages 8-9 hours) after their worktrees had been removed by other sessions. Second witness 2026-11-03 (playbook repo): the arm released an authoring run's per-worktree hold whose holder had been dead for hours, before finalize-manifest completed the run (#387).

**See also:** #166 (transfer the run inputs in before the done boundary setup - the same run's first refusal, whose failed setup releases its own hold), #43 (re-derive checkout state at every call).

## 262. Merge a Run Worktree's Telemetry Ledger Into the Primary Home With a Uniqueness Pass

**Principle:** Family B (ordering: the closeout append is a merge between two ledgers that may share history lines, not a union of disjoint ones).

**Trigger:** a worktree-scoped run's closeout copies or appends gitignored telemetry ledgers (landing-costs, invocation-costs) into the primary checkout's metrics home.

**Rule:** pass the merged ledger through an exact-duplicate filter (`sort | uniq` for line-structured jsonl) in the same change as the append, and sanity-check the merged unique-line count against the sources: a worktree-side ledger can carry lines the primary already holds, and a plain append silently multiplies them in a gitignored file nobody reads until its numbers matter.

**Why:** witnessed 2026-10-27 (playbook repo): the primary landing-costs ledger reached 545 lines carrying 114 unique across runs; a 1.5-hour-old worktree's own ledger held 109 lines for a one-landing run, so the naive append tripled several rows before both ledgers were deduped in the same change. The mechanism that seeds a fresh worktree's metrics home with primary history is identified (2026-10-27): the docs-branch sync's branch-only restore leg materializes docs-tracked ledgers into the run worktree whose closeout runs the sync there; removed by the restore-leg skip in linked worktrees (scripts/docs_branch_sync.sh).

**See also:** #167 (mirror untracked run records out of a worktree before the closeout stages run).

## 263. Precheck the Session's Primitives Before Planning a Duty Leg That Needs One

**Principle:** Family B (identity: a duty's primitive legs bind the executing session's actual toolset, not the duty text's assumption; a leg planned against an absent primitive surfaces only at emission time and drags the plan into a re-emission loop).

**Trigger:** an automation-born session reading a duty whose text orders a specific primitive emission (a delete-first ordering, a create, an update), before planning that leg.

**Rule:** precheck the executing session's toolset for the primitive a planned leg needs; when it is absent, record the proven-absent leg once beside the duty decision (naming the duty and the missing primitive) and proceed with the leg-free work. Never reach for the absent primitive mid-plan: the failed reach tends to re-emit the session's last successful read call, and a repeated-identical-call flag is the signature. When no create is owed, a lingered spawner ages out on its own, so the missing delete leg costs nothing once recorded.

**Why:** witnessed 2026-10-27 (playbook repo): a fired resume session planned the turn-start carrier re-arm duty's delete-own-spawner leg from the duty text alone, found its toolset listing-only at emission time, and re-emitted its verification listing three times (harness-flagged as repeated calls) before naming the leg proven-absent; no create was owed, so the delete was moot and every listing was pure waste.

**Distinguishing from #196:** #196 governs honoring an absence RECORDED by a prior instance (re-probe with one real attempt); this governs planning a leg against a live absence in the current instance (precheck before planning, record once, stop emitting).

**See also:** #196 (re-probe recorded absences at each session instance; cap-blocked is not toolset-absent).

## 264. Route a Worktree-Complete Landing Through land_squash.sh; a Hand-Composed Squash Detaches at the Base, Never at the Branch Tip

**Principle:** Family B (mechanics: `git merge --squash <branch>` produces the branch's delta only when HEAD is not already the branch tip; a squash of a branch into itself stages nothing - and the sanctioned landing path avoids the whole question).

**Trigger:** landing a run branch as a squash merge from an execution worktree, at the point of composing the landing critical section.

**Rule:** every worktree landing (plan landings, plan execution landings, ad-hoc maintenance landings) routes solely through `bash scripts/land_squash.sh land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]`; the operative text (`agents/skills/execute-plan/worktree-first.md` Lifecycle step 4 and `agents/skills/done/SKILL.md` Step 3) never authorizes a hand-composed equivalent, and the helper owns the full landing sequence (worktree-cleanliness refusal on uncommitted tracked changes, squash and rebase onto the base branch, `--test-cmd` and `cause_check.py lean-check` outside the lock, internal merge-lock acquire and release around the primary-branch check and `git merge --ff-only`, one retry, no forcing). Follow #574 for current tip-subject composition, committed-bytes-only behavior, and stopped-landing consolidation recovery. When a hand-composed squash is nevertheless being diagnosed or repaired outside a normal landing, detach at the base the landing builds onto (the current default-branch tip), never at the source branch's own tip: a detach at the branch tip makes `git merge --squash` a silent no-op ("nothing to commit, working tree clean").

**Why:** historical witness 2026-10-27 (playbook repo, before the 2026-11-22 `e7abdec40` simplification that retired `land-worktree --branch <source-branch> --expected-tip <sha> --message <text>`, caller-held merge-lock handoff, lock-record verification, `check-landing`, parentage/tree-equality, CAS, and porcelain-snapshot checks): an ad-hoc landing session hand-composed the whole critical section (detach, `merge --squash`, commit, parentage gates, CAS) instead of invoking the helper; its first squash attempt detached at the branch tip and staged nothing, and the second attempt passed its re-derived gates but skipped the helper's then-active pre-refusals. The landing itself verified clean, and this correction is the additive record of the deviation (the base-branch immutability rule keeps the landed commit untouched).

**See also:** `agents/skills/execute-plan/worktree-first.md` Lifecycle step 4, `agents/skills/done/SKILL.md` Step 3, #99 (route the landing critical section through the landed helper), #574 (current `land` tip-subject, committed-bytes, and stopped-landing consolidation behavior).

## 265. Derive a Reconciliation's Declared Values From the Live Artifact, Never From the Origin Row's Prose

**Principle:** Family B (identity: a change whose contract is "reconcile a declaration to observed state" copies values from the observed state itself; the origin row's description is a pointer, not the source).

**Trigger:** executing an entry whose fix is a declaration edit (a schema example, an enum, a field paragraph) that must match a live file, at the moment of writing the declared values.

**Rule:** read the live artifact (the state file, the module, the observed writes) and lift every literal - enum values, entry key spellings, entry shapes - from it directly before writing the declaration; when the live artifact carries more than one spelling of a key, the declaration admits both. Then check the delta the same way the reviewer will: diff the declared values against a fresh read of the live file, not against the origin row.

**Why:** witnessed 2026-10-27 (playbook repo): a schema-reconciliation edit declared the state notes array with the single key spelling the origin row described, while the live state file carried two spellings (nine `at`-keyed entries, four `ts`-keyed) - the review panel blocked r1 on the declaration reproducing the exact lag the entry existed to close. The same run's fold pass then re-committed the class in miniature: an explanatory date qualifier added during the fold was falsified by the live file (the "legacy" spelling was the newer one), and r2 blocked on the fold itself. Prescribed remedy both times: drop to what the live bytes show, word nothing the live artifact does not witness.

**See also:** the record re-derivation fence (investigate Stage 4) for the same class at record-write time.

## 266. Number Review Findings in Document Order, Not Discovery Order

**Principle:** Family B (mechanics: `validate_review_staging.py` checks that a staging record's finding blocks read in severity-major order with ascending finding ids across the whole document; ids are position stamps, not discovery stamps).

**Trigger:** staging a review round whose blocking or medium findings were discovered after lower-severity ones (the common worker-return order), at the point of assigning F-ids.

**Rule:** assign finding ids in the order the findings will appear in the staging document (severity groups first, ascending within each), and mirror that numbering in the sidecar's findings array; when a medium or blocking finding arrives after lows were numbered, renumber both halves before writing instead of reordering the document around the discovery sequence.

**Why:** witnessed 2026-10-27 (playbook repo): an r2 record staged four findings in discovery order (two lows, then a medium, then a low) and failed the ordering gate ("findings are not ordered by severity then ascending finding ID"); the repair renumbered the medium to the id its severity position implied in the markdown and the sidecar together, since fixing either half alone trips the finding-conservation gate.

**See also:** the staged-record repair discipline (read the validator's check families before drafting, not one error class at a time).

## 267. Drain an Exec Strand as Work-Plus-Riders: a Completed Branch Can Land Without Its Closeout Riders

**Principle:** Family B (ordering: a stranded run's branch carries the work but not necessarily the run's closeout paperwork; a drainer that lands the branch alone re-creates the strand at the record layer).

**Trigger:** an exec-mode survey finds a top pick whose work already sits committed-but-unlanded on a worktree branch (a prior session's strand), at pick-time freeze.

**Rule:** drain, never redo: re-run the branch's focused suite at its tip, rebase onto the moved base, land through the merge-locked worktree-complete helper, then diff the branch delta for the run's closeout riders (the covered origin-row deletion, the log entry prune with its receipt line, the panel-record annotation). A delta touching only the work files lacks them; supply the missing riders in a follow-up primary commit naming the landing commit as witness, because the riders-ride-the-branch rule is already spent once the branch landed. Converse duty on the execute side: land the riders on the branch before the landing boundary, since a later drainer will not know to recreate them (the drained run's own side is #259).

**Why:** witnessed 2026-10-27 (playbook repo, the 03:00 exec carrier run): both top EXEC-PROMPTS picks sat fully executed but unlanded on worktree branches from a prior interrupted run. Pick 1's branch carried its own origin-row deletion and entry prune, so its landing was self-contained; pick 2's delta touched only the two script files, so after its landing (3a089c866) the origin row and entry section stranded until follow-up 32a6ad90a supplied the prune, the receipt, and the row deletion.

**See also:** #259 (the drained run's closeout duties), #260 (records to the durable home before the boundary), #264 (the sanctioned helper landing).

## 268. Express a Whole-Section Deletion as a Boundary-Verified Line-Range Removal, Not an Edit Anchored on the Neighbor Heading

**Principle:** Family B (mechanics: a single replacement whose old text is the following section's heading inverts the intended direction when the replacement text re-includes the removed section, turning a deletion into a duplication).

**Trigger:** removing a whole multi-line section from a large tracked file (a consumed rolling-log entry, a long module) with one anchored replacement call.

**Rule:** before a whole-section removal, verify the section's boundary lines from disk, then delete by line range instead of anchoring a replacement on the neighbor heading; if a replacement is used at all, its replacement text must be derivable from the old text by pure subtraction. Re-read the working-tree diff for direction before staging: insertions where deletions were intended (the removed section's text reappearing at the anchor) are the inversion signature - stop, restore the file, and redo the removal; never commit past it.

**Why:** witnessed 2026-10-27 (playbook repo, the 5 am exec carrier run): deleting the consumed EXEC-PROMPTS entry section, the removal was drafted as a replacement anchored on the next section's heading with the old section text re-emitted inside the replacement, which duplicated the entry instead of deleting it. Caught at once by comparing intent to result, reverted with a checkout, and redone as a boundary-probed line-range deletion (boundaries confirmed by printing lines 3 and 29-31 first) whose result was read back before the receipt was appended.

**See also:** the log's standing write discipline (targeted section edit prepared from a fresh read; re-read and compare before every write).

## 269. A Swept Skip Record Downgrades a Closeout Retry to Capture

**Principle:** Family B (ordering: a multi-attempt ceremony's reuse arm is only as durable as the proof record it reads; a proof record under a swept scratch root survives until the next sweep pass, and the retry reads its absence as first-run state).

**Trigger:** a ceremony leg that reuses a baseline or honors a skip record living under a sweepable scratch root, at the retry after a failed attempt.

**Rule:** before retrying a failed closeout attempt, re-derive the predecessor attempt's proof state from the run's own records (the log lines naming the skip or bypass), not from the artifact paths alone; when a skip or baseline proof vanished between attempts, name the sweep as the consumer and restore or re-record the proof before the retry. A retry that silently changes arm (skip honored becomes capture performed) is a contract violation to stop on, never a fallback; never capture a late baseline to satisfy a retry.

**Why:** witnessed 2026-10-27 (playbook repo, a plan-execution closeout): the first commit attempt ran the valid-skip-record bypass arm (`closeout-baseline-skip.json` beside the absent Phase 0 baseline) and failed at a later leg; the docs/tmp sweep then consumed the skip record; the retry found neither the baseline nor the skip and captured a real baseline, where the closeout contract reuses the one pre-work Phase 0 baseline or its valid skip record, never capturing a late baseline (scripts/done_run.sh, the ad-hoc commit arm).

**See also:** #82 (ceremony-cited records re-derived from disk at the point of use), the record re-derivation fence (investigate Stage 4).

## 270. Copy Primary-Home Run Records Into the Run Home Before Verify-Records

**Principle:** Family B (identity: a containment check resolves its home from the closeout target, so a record written to a different home is foreign by construction no matter who wrote it).

**Trigger:** a run whose closeout records were written directly to the primary reviews home (the no-mirror remedy after the docs-branch sync's symlink-escape refusal), approaching the closeout leg whose citation check resolves the reviews home from the worktree target.

**Rule:** before the verify-records leg, copy each record the ceremony will cite from the primary reviews home into the run's reviews home; a citation outside the target-resolved reviews home is refused by design, and the copy is the working bridge, not a contract change. Do not answer the refusal by weakening containment to accept the primary home, and do not stop writing records to the primary home (the no-mirror remedy stands).

**Why:** witnessed 2026-10-27 (playbook repo, a plan-execution closeout): the exec-review record written to the primary reviews home was refused by the archive-ceremony's verify-records leg (the check keeps only citations resolving under the target's reviews home, scripts/worktree_closeout_migrate.py); copying the record into the run's reviews home cleared the leg.

**See also:** #96 extension (the no-mirror remedy this bridge serves), #260 (records to the durable home before interrupt-prone boundaries).

## 278. Provision the Gitignored Facts Block Into a Fresh Ad-Hoc Worktree Before Done Setup

**Principle:** Family B (ordering: a boundary script's facts-block resolution is a precondition the run provisions, not a failure the run diagnoses).

**Trigger:** starting an ad-hoc (no-plan) run in a freshly created worktree of a repo whose `.ai-playbook/facts.md` is gitignored, before running the done boundary setup.

**Rule:** copy the primary checkout's facts block into the worktree before the first done setup invocation - `mkdir -p .ai-playbook` first (a fresh worktree has no gitignored home at all, so a bare `cp` onto the worktree path fails), then copy the file - and re-run setup once. A setup failure whose output names facts-block resolution ("cannot resolve plans_dir from .ai-playbook/facts.md") in a fresh worktree is this exact shape, never a repo misconfiguration; the file is machine-local by design and never rides the branch.

**Why:** witnessed twice in one session 2026-10-27 (playbook repo, the 20:00 exec run's two ad-hoc picks): each fresh worktree's first setup emitted the facts-resolution tool error, and the first remedy attempt failed again because the copy skipped the missing parent directory; after `mkdir -p` plus copy, setup passed on both. The same gitignored-facts class already has a test-suite row and a done-setup surface; the suite row's scope is test-only, so the setup surface stays distinct. Third witness 2026-10-31 (playbook repo, an execute-plan worktree run): the plan-execution path hits the identical shape - the fresh claim worktree's first done setup refused the same facts resolution, and the same mkdir-plus-copy cleared it on retry.

**See also:** #270 (copy primary-home run records into the run home), the facts-hermeticity backlog row (the test-suite sibling).

## 284. A Mutation Check Must Not Restore From HEAD Inside a Worktree Holding Uncommitted Own Edits

**Principle:** Family B (ordering: the verification procedure runs after the work it must not destroy, and its cleanup step is scoped to what the check itself created).

**Trigger:** running an apply-and-revert mutation check (apply a candidate change, run the affected test, revert) in a worktree where the checked-out source file also carries the worker's own uncommitted edits for the pass in flight.

**Rule:** a mutation check's revert step that restores from `HEAD` (`git checkout HEAD -- <path>`) discards every uncommitted edit the same worktree holds for that file, including the worker's own in-flight pass edits, and the check still exits green - the destruction is silent. Snapshot the worker's own edits first (stash or copy), or run the mutation check on a scratch copy of the file (the in-session fallback's established shape), never a bare HEAD restore in a dirty worktree. After any mid-pass mutation check, re-verify the pass's edits are still present before continuing; a validation battery that suddenly reports the pre-edit baseline is the symptom.

**Why:** witnessed 2026-10-28 (playbook repo, an exec run's address pass over a review finding): the dispatched worker's own mutation check ran `git checkout HEAD` on the script under edit, wiping the pass's accumulated edits mid-flight; every edit had to be re-applied in full and the validation battery re-run. The cross-worker overlap sibling (a mutation check's transient red confusing a sibling) is separately witnessed; this is the self-destruction arm, which no existing lesson covered.

**See also:** the mutation-check overlap lesson (transient red from concurrent apply-and-revert cycles); the scratch-copy in-session fallback.

## 299. An Exact-Ancestor Unfreeze Reads as a Leaked Revert

**Principle:** Family B (error-policy direction: a legitimate change that is evidence-indistinguishable from a violation class needs the gate's own authorization arm, not a reworded change or a bypass). **Shape trigger:** a guarded commit restoring a file to an earlier committed version is refused as a leaked revert.

**Rule:** restoring a file to an exact ancestor vintage (releasing a freeze by restoring pre-freeze bytes) is byte-indistinguishable from a revert leak, so a cached-diff guard correctly refuses it. Look inside the refusing gate for a purpose-built authorization (here `--authorize-ancestor-restoration <path> <staged-blob-id>` naming the restored blob id) instead of splitting the change, restaging around the guard, or editing the validator mid-lane.

**Why:** witnessed 2026-10-29 (playbook repo): the unfreeze of a queue entry restored pre-freeze bytes exactly matching the ancestor vintage; the cached-diff guard refused the commit as a leaked revert, and the authorize flag with the staged blob id landed it in one step.

## 318. A Repo-Wide Pins Failure From Stale Prompt-Log Entries Is Peer Residue; Repair as a Bounded Rider, Not a Block

**Principle:** Family B (scope discipline: a shared checkout's cross-session residue is not this run's defect, but a landing that consumes it must repair it within bounded authority). **Shape trigger:** `check_maintenance_pins` reports "prompt log has no all-served (stale) entry" at the primary checkout while the run's own changes never touched the prompt log.

**Rule:** verify each named entry is actually fully served (its landing exists on main) before touching it; prune only the provably served entries with the prompt log's own receipt form (`PLAN-PROMPTS-PRUNE: <slug> -> <landing receipt>`), landing the prune as a rider commit in the same run, and print the pins result in the run output. Never widen the prune to unserved or in-flight entries, never edit the pins gate, and never block the run's landing on a failure the run did not author.

**Why:** witnessed 2026-10-30 (playbook repo): a landing-window pins reproduction failed over three fully-served prompt-log entries left unpruned by peer sessions; all three were verified served against main, pruned with receipts in a rider commit, and the pins gate passed.

**See also:** #53's bounded-repair responses; the machinery admission protocol's bounded-repair clause.

## 326. Run the Done Finalize Before Worktree Removal; the Manifest Leg Binds the Worktree Root

**Principle:** Family B (ordering: a closeout leg whose input is bound to the run worktree runs before teardown, not after).

**Trigger:** sequencing a done-run closeout when worktree removal or branch deletion (gate-removal, closeout migration) is available before the finalize, and the finalize has not run yet.

**Rule:** run `done_run.sh finalize` from the run worktree BEFORE any worktree removal or branch deletion; the finalize's manifest leg re-verifies the session manifest's `repo_root` fingerprint against the checkout that must still be the run worktree. A post-removal finalize refuses with a fingerprint-shaped message ("manifest schema_version 1 repo_root fingerprint is not supported by this finalizer") even when the manifest bytes were copied out beforehand - the leg judges the root, not the bytes. Teardown ordering: finalize (this lesson) → record mirror and manifest egress (#308, #317) → worktree removal and gate-removal. When teardown already happened, report the failed leg honestly and release the locks; do not fabricate the leg or re-run it from a reconstructed directory.

**Why:** witnessed 2026-10-31 (playbook repo, an execute-plan run closeout): gate-removal passed and the worktree was removed first, then finalize ran from the primary checkout with the session manifest copied out; the manifest leg refused on the root-fingerprint check while the lock releases ran cleanly, degrading the closeout to a reported-failed leg with the session scratch preserved as evidence.

**See also:** #212 (finalize runs from the checkout holding the done-session scratch), #308 (mirror the owned record set before worktree removal), #317 (egress the migration manifest before worktree removal).

## 328. Closeout Mirror Operands Take the Manifest's Living Tuple, Never a Re-Derived Equivalent Path

**Principle:** Family B (ordering/identity: an operand that a verifier matches by tuple equality must come from the record that names it, not be re-derived from the tree's later state).

**Trigger:** running a worktree closeout mirror (e.g. `worktree_closeout_migrate.py boundary-mirror`) after the plan has already landed and archived, and supplying the plan's post-landing path (the `completed/` archive path) because that is where the file now lives.

**Rule:** take each path operand verbatim from the session manifest's recorded tuple - for the plan, its living `docs/history/plans/<file>` path - even when the file has since been archived or moved and the living path no longer resolves in the current checkout. A tuple-mismatch refusal naming the recorded vs supplied path is a wrong-operand refusal, not a gate defect: re-run with the manifest's value, never edit the mirror or the manifest. The same discipline covers the claim-release operand (`--operand-source <landing>^:<path>`) and the ack-egress path: each is anchored to a tuple some record already holds.

**Why:** witnessed 2026-10-31 (playbook repo, a plan-execution closeout): the boundary-mirror leg refused on a `plan_path` tuple mismatch after the run passed the plan's freshly archived path; re-running with the manifest's living path cleared it on the first retry.

**See also:** #43 (re-derive state at each boundary - derivation is for *state*, operands come from records), #323 (the same gateway's atomic-take contract).

## 329. Transfer Session Logs Into the Run Worktree Before Any Boundary Mirror

**Principle:** Family B (mechanics: `boundary-mirror` copies each `--mirror-path` source from the run worktree to the primary; a source that exists only at the primary is a missing file on the worktree side, so the leg exits 1 with per-path copy errors even though the data is safe).

**Trigger:** running a worktree-placed execute-plan run whose Phase 0 transfer-in did not bring the session directory (`{tmp_dir}/execute-plan/<PLAN_SLUG>/`) into the worktree, then invoking `boundary-mirror` with `manifest.md` or task logs among the mirror paths.

**Rule:** before the first boundary mirror, make every planned mirror source readable inside the run worktree: either complete Phase 0's transfer-in for the session directory, or copy the current primary session dir into the worktree before the leg (and re-sync after the primary-side manifest gains rows, so the next boundary's mirror source is current). A first-attempt failure listing every path as "copy error ... No such file or directory" against the worktree is this gap, not a mirror defect: repair by making the sources present, then re-run; receipts and the manifest row land on the retry.

**Why:** witnessed 2026-10-31 (playbook repo, a worktree-planned plan execution): every boundary mirror failed on the first attempt with all paths missing (session logs lived only at the primary because transfer-in was skipped), cleared on the first retry after the session dir was copied into the worktree; the pattern repeated at all three task boundaries.

**See also:** #328 (the same helper's operand-tuple rule), #326 (mirror the record set before worktree removal).

## 330. Quote `=`-Leading Tokens in zsh Compound Commands

**Principle:** Family B (mechanics: zsh performs equals expansion (`=cmd` expands to the command's path) on unquoted tokens beginning with `=`, and the resulting "word too long"-style `not found` error aborts the whole compound line, so a cosmetic echo label silently kills every command after it).

**Trigger:** composing a zsh compound command that includes a decorative separator such as `echo ===HEADING===` or `echo ===` mid-chain, before commands whose output is the actual decision input.

**Rule:** quote any token starting with `=` (`echo '=== heading ==='`) or drop decorative separators from compound commands entirely; never let a label abort the data-producing commands behind it. When a compound command exits nonzero, check whether anything after the offending token actually ran before trusting partial output.

**Why:** witnessed 2026-10-31 (playbook repo, a maintenance survey turn): `echo ===DIRECTIVES===` aborted the `;`-chain twice, once discarding the directives-heading grep behind it, and the failure was initially misread as a script error.

**See also:** #43 (re-derive state at each boundary), lesson on unquoted variables in zsh (no word splitting, in #132's corollary).

## 331. Register the Archived Plan in the Document Registry's FIRST Table Before the Landing Commit

**Principle:** Family B (mechanics: the doc-registry validator parses only the first markdown table in `docs/maintenance/document-registry.md`; a new row appended under a later section's table is present in the file bytes but invisible to the validator, so the archive gate classifies the archived plan path as an unregistered immutable write and refuses the landing).

**Trigger:** landing a plan archive (`done_run commit` with the `completed/` plan staged) when the plan path has no registry row yet, and the row is added by anchoring on a familiar late-file row instead of the first table.

**Rule:** before `done_run commit`, add the completed-plan registry row to the FIRST table of `docs/maintenance/document-registry.md` (insert after the last row of that table, not beside a matching-content row deeper in the file), then run `python3 scripts/doc_registry_validator.py validate` and confirm the new path resolves as registered before the landing attempt.

**Why:** witnessed 2026-10-31 (playbook repo, exec run automation-7bb77c96 landing `doctrine-text-precision-residuals`): the row was inserted beside the semantically nearest existing row (~line 904, a later table); `done_run commit` passed most gates and then refused at doc-registry with `HARD immutable path written without override` plus the note "registry row text naming ... is present in the registry file but outside the parsed first table", costing two extra landing attempts before the row was moved into the first table.

Second witness 2026-11-20 (playbook repo, execution of `docs/history/plans/completed/2026-11-19-codex-incomplete-run-owner-status-unavailable.md`): the new plan and origin rows were added below the parsed table, where the validator reported them unregistered; moving them into the first table removed those warnings.

**See also:** lesson 323 (execution_claim take creates its own worktree - second witness same run: the first `take` invocation in this session also refused on a pre-created worktree), and the lock-export re-derivation lesson (meta.env recovery - re-witnessed twice in the same run's finalize).

## 332. Chain a Gate's Dependent Mutations with `&&`, Never Resume with `;`

**Principle:** Family B (mechanics: in a shell line `gate && echo ok; mutation`, the `;` separator runs `mutation` regardless of the gate's exit status - the `&&` binding ends at the `;` - so a failed validation gate does not stop the staging or commit placed after it).

**Trigger:** a compound command where a check-or-gate command is followed by mutating steps (a `git add`, a commit, a file write) in the same line with any `;` between the gate and the mutation, or a multi-command tool call whose later halves depend on an earlier half's success check.

**Rule:** every command whose correctness depends on a preceding gate must be reachable only through `&&` from that gate (or an explicit exit-status check between them); a `;` after a gate makes the gate decorative for everything after it, and a pipe does the same in a second way: `gate | tail` reports the filter's exit status and truncates the gate's verdict lines, so a refusal never reaches the chain and its prescription is cut off - check the gate's own status (`set -o pipefail`, or run the gate undecorated) whenever a later step depends on it, and never truncate a gate's output that carries its own failure report. When a gate fails mid-line, fix the cause and re-run the whole line; never let the tail of a `;`-chain land partial work behind a red gate.

**Why:** witnessed 2026-10-31 (playbook repo, an authoring closeout): a scripted multi-replace edit fixed two of three flagged lines; the em-dash gate re-run exited 1 on the third line, but the chain continued through a `;` into `git add` plus `git commit`, landing a partial fix as a commit; the miss was caught only by re-running the gate and cost a second fix commit. Re-witnessed the same day (the learn/investigate harvest closeout): a done_run commit refusal was masked by a `| tail` pipe so the finalize ran anyway, and two finalize runs' failure verdicts (a prescribed release-only retry with corrected env) were truncated away by `tail`, turning a self-diagnosing refusal into an hour-long silent-hold mystery.

**See also:** #330 (the sibling abort shape: a mid-chain expansion error kills the tail and is misread as a script error), #36 (the gate belongs in the pre-round sweep - this lesson is the command-shape rule that keeps a re-run's failure from being bypassed).

## 333. Deep-Copy Shared Structures When Authoring the Next Round's Sidecar From the Previous One

**Principle:** Family B (mechanics: a dict or list reused as the seed for a second artifact is aliased, not copied - in-place mutations made while filling the second artifact retroactively corrupt the first).

**Trigger:** authoring a multi-round record pair (an r2 `.stats.json` seeded from r1's, a template copied per finding) where the authoring script mutates shared containers in place.

**Rule:** when each round's sidecar is built by mutating a structure loaded from the previous round's sidecar, deep-copy the shared containers (per-round count dicts, staged-findings lists, coverage maps) before mutating; a shallow copy aliases nested dicts, so r1's counts silently absorb r2's numbers and the validator's parity check refuses the pair on a cross-round count mismatch that no single file explains.

**Why:** witnessed 2026-10-31 (playbook repo, an execution run's Phase 3 code-review pair): the r2 sidecar script copied the r1 sidecar at the top level and mutated nested `counts` in place; the validator refused with a staged-findings parity error only after r1's counts no longer matched r1's record, and the repair was a deep copy of the counts dict before the r2 mutations.

**See also:** #30 (derive the sidecar from the validator's checks, not by iteration - this lesson is the aliasing trap inside that authoring step), #65 (the honest state rule the counts must reflect). #335 (the record-family authoring sibling).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; discoverability carried by the existing See-also from #335 (the record-family authoring sibling); no owning-surface citation because no skill step is load-bearing on it.

## 387. After an Orphan Release, Complete the Landed Run With finalize-manifest

**Principle:** Family B (ordering: the lock release and the run's manifest completion are separate legs; the corpus surface's drain disposition and the owner checkout's manifest are different records of one run).

**Trigger:** resuming a run whose holder died and whose setup exports are lost beyond re-export, with the run's work already landed, at the point of closing the run.

**Rule:** release the hold through the orphaned arm, then complete the run with `finalize-manifest --run-id <id>` (the classify-refusal remedy ladder's own completion tool); it marks the owner manifest complete and handles the checkpoint. Never source a session fence, and never re-enter a landed, drained run through a setup re-entry: a peer drain dispositions the primary-resolved manifest copy (`work-verified-landed`) while the owner checkout's copy stays open, and that disposition records the interregnum instead of doing the owner's physical closeout, which stays with the resumed owner session.

**Why:** witnessed 2026-11-03 (playbook repo, an authoring closeout resumed after context compaction): the orphaned arm released the worktree hold (holder dead for hours), finalize-manifest completed the owner manifest, and a same-day scheduler-turn drain had already dispositioned the primary-resolved copy; both records described one run from two surfaces, and only the owner copy still owed a leg.

**See also:** #261 (the orphaned arm this extends past the lock release), #259 (the drained run's closeout-duty split this witness sharpens).

## 448. Budget the Review Series for the Classifier's Fold Routing: a Substantive Fold Takes a Fresh Round, Not the Exempt Path

**Principle:** Family B (route on the mechanism's actual classification, not the fold's intent; budget downstream rounds at plan time).

**Trigger:** planning a plan-review round series whose later rounds will fold findings into the plan bytes, when the round budget or certification route assumes a delta round can certify any fold.

**Rule:** the delta classifier exempts only punctuation/case-only edits; a fold that adds or removes non-blank lines is a substantive fold and classifies as unclassified, which refuses the cheap certification route and takes the fresh-round route instead - for a plan whose rounds will definitely fold text, budget one whole-plan fresh panel after the first fold plus one delta certification round for the final residual fold, and never plan the series as "fold then delta-certify" for a text-bearing fold. The unclassified fold's own delta round (a blind correctness-completeness probe plus the folded findings' owning workers) verifies the fold but does not consume the full-panel budget - it is a third kind of round, distinct from both.

**Why:** witnessed 2026-11-13 (playbook repo, this authoring run's r1-to-r3 series): both folds (the r1 twelve-finding fold and the r2 four-finding fold) were refused by the classifier as unclassified, so the r2 round had to be a whole-plan fresh panel and the certification rode r3's delta round over the final fold; a series planned as fold-then-delta at r1 would have stalled at the first refusal. The round budget for a short plan (2 full-panel rounds) still covered the series, but only because the fresh round was spent knowingly.

**See also:** the plans skill's Plan Quality Gate (round-budget and cap-closure rules; the classifier's own exempt-class definition), #442 (budget ceiling crossings at pick time; the same plan-time pricing duty for bytes).

## 450. A Bulk Text-Rewrite Tool Runs on Its Owning Surface Only; Check the Diff Scope Before Staging

**Principle:** Family B (a rewrite tool's operand scope is the tool's contract, not the caller's convenience; containment is checked, not assumed).

**Trigger:** invoking a scoped rewrite script (a fence, formatter, or normalizer written for one artifact family) over a file outside that family, to "also clean" it in the same pass.

**Rule:** a bulk rewrite tool mutates every matching span in its operand, including committed bytes other runs own - run it only on its owning surface (the plan-bytes em-dash fence on plan files, not the lessons corpus, whose prose legitimately carries its own punctuation conventions); after any bulk rewrite, read `git diff --stat` and confirm the changed-span set is exactly the intended write; every hunk outside the intended write reverts to HEAD (revert, don't commit), and the authored content re-applied without the fence pass.

**Why:** witnessed 2026-11-14 (playbook repo, a learn step): the plan-bytes em-dash fence was run over the lessons corpus and substituted 21 spans, 15 of them pre-existing committed lesson lines owning their em-dashes; the diff-stat check caught the scope breach before staging, the file reverted to HEAD, and the two authored lessons were re-appended clean.

**See also:** the hygiene-before-commit discipline (scan over the drafted text, never over a bulk-rewritten operand wholesale), #449's sibling principle (verify the write's scope from the diff, not from the tool's exit code).

## 461. An In-Progress Rebase Is Resumed Continue-Only, Never Re-Launched

**Principle:** Family B (ordering and identity: diagnose the operation's live state before launching a new instance of it).

**Trigger:** resuming a branch integration after a prior tool call (or a crashed invocation) left a rebase mid-conflict, before typing any new `git rebase` command.

**Rule:** detect an in-progress rebase first (`git status` reporting an interactive rebase, the `.git/rebase-merge` directory present in the checkout owning the operation); a fresh `git rebase <base>` over one refuses mid-flight with the rebase-merge-exists error, and the refusal is not a license to abort blindly, because the branch may already hold resolved picks. Recover with a continue-only loop: resolve each conflict (for plan-byte conflicts, restore the certified bytes), `git add` the resolved paths, then `GIT_EDITOR=true git rebase --continue`, repeating until the rebase completes. A fresh rebase restarts the whole pick series and re-fights conflicts already won.

**Why:** witnessed 2026-11-15 (playbook repo, an authoring run's pre-landing rebase): the first recovery attempt invoked a fresh rebase while the worktree's rebase stood mid-progress with four conflicts queued, and git refused with the rebase-merge-exists error; the continue-only retry (restore the certified plan bytes per conflict, add, continue) completed in four iterations, dropped all six already-empty wip picks, and parked the branch exactly at main's tip for the squash landing.

**See also:** #183 (a scripted structural edit is claimed only after a tree check - the same verify-the-live-state discipline at the conflict-resolution boundary).

## 472. A Claimed Deletion Must Be in the Staged Change; `rm` Alone Never Stages

**Principle:** Family B (scope discipline: a landing's receipt is an assertion about the landed change's contents, and bookkeeping legs ride the same staging operation as the prose they document).

**Rule:** when an ad-hoc landing's receipt or commit message claims a file deletion (the covered-row rule's same-change deletion, a prune's entry-section removal, any "deleted ... in the same change" clause), the deletion must be verified in the index before the commit, not just in the worktree: run `git status --porcelain` immediately before committing and confirm every claimed removal shows as a staged `D` (or include the deletion in the same `git add` pathspec as the edited files). A filesystem `rm` only touches the worktree; a commit that stages edited paths by name silently lands a receipt that over-claims, and HEAD keeps carrying the "deleted" artifact as live state until the panel or a survey notices.

**Why:** witnessed 2026-11-16 (playbook repo, ad-hoc exec run pick 1): the origin-row `rm` ran before the `git add`, which staged only the three edited files by path; the landing commit and its receipt both claimed the row deleted, while the deletion sat as unstaged dirt and the row stayed tracked and `Status: open` at HEAD. A convergent three-lens review panel caught it and the amend folded the deletion into the same change. Second witness, same class and same day (this log's RECEIPT-RIDER for the deployed-home reconcile): a rider's first landing attempt amended its commit while its unstaged append was left behind, so the landed receipt's own companion text was missing.

**See also:** #290 (pathspec commits land worktree bytes, not the index shape), #319 (re-derive from disk before blaming a predicate).

## 475. Commit the Landing Riders in the Branch Before Land-Worktree; the Squash Composes the Branch's Committed Delta Only

**Principle:** Family B (ordering: a receipt's claim set is bounded by the change the landing mechanism actually composes).

**Trigger:** closing out an ad-hoc or execution run whose landing should carry companion record edits (a rolling-log prune receipt, an origin-row deletion) alongside the operative delta.

**Rule:** before `land_squash.sh land-worktree`, commit the companion record edits in the source branch itself. The squash composes the branch's committed delta; uncommitted working-tree mutations on other paths do not ride - the landing tail restores them as worktree residue - so a landing-commit message claiming them over-claims. If a landing already landed over-claimed, complete the remainder (prune, row deletion, record transfer) in a named follow-up commit citing the landing.

**Why:** witnessed 2026-11-17 (playbook repo, an ad-hoc exec landing): the entry prune and origin-row deletion sat uncommitted in the source worktree at landing time; the squash carried only the two committed scripts files while its message claimed the prune, and the remainder had to land as a follow-up commit (`ff8222a26` then `a5215625a`). The second landing of the same session committed the rider in the branch first and composed cleanly (`b70883d36`).

Second witness 2026-11-25 (playbook repo, an execute-plan run, plain `land` subcommand): `land_squash.sh land <branch>` is stricter than `land-worktree` - it refused outright ("worktree has uncommitted changes", OUTCOME: fail, branch kept) until the run committed its archive-transition rider in the branch first, then landed cleanly (mainline squash `33ab10eee`). For `land`, uncommitted dirt stops the landing rather than riding as restored residue; commit-then-land is the only path.

**See also:** #290 (stage own hunks and commit bare: the mixed-author corpus variant of holding HEAD plus own edits for a commit).

## 476. Slice a rolling-log entry exactly at the heading pair, then re-grep the removed span for receipts and live pointers before committing

**Principle:** Family B (scope discipline: a log section's byte span is not the record's ownership span; durable records straddle section boundaries and point inward from outside).

**Rule:** when pruning a rolling-log entry by removing the span between its heading and the next heading, cut exactly at the two `^## ` heading lines and then verify the removed span before staging: (1) re-grep the span for `EXEC-PROMPTS-PRUNE` / `RECEIPT-RIDER` tombstone lines, which are durable landing records that may sit between the pruned entry and its neighbor and outlive it; (2) before deleting any origin row in the same change, grep the repository for live `Cluster:` pointers and witness citations naming that row and retarget each in the same commit. A greedy slice or an untidied pointer turns a faithful receipt into an undeclared deletion, and the closing panel sees the collateral instead of the change.

**Why:** witnessed 2026-11-17 (playbook repo, exec run, two picks, same session): pick 1's entry-section slice deleted the tombstone receipt a rider cites (it sat between the pruned entry and the next heading), caught by the focused panel's correctness lens and restored byte-verbatim from the parent commit; pick 2's origin-row deletion left two live backlog rows' Cluster lines pointing at the deleted filename, the panel's one blocking, folded by retargeting both pointers to the covering commit. Both misses rode landings whose receipts otherwise claimed faithful change-sets.

Second witness 2026-11-20 (playbook repo, Codex provider plan landing): the commit deleted the provider-availability origin and added an open residual whose `Cluster:` line still named that deleted row. The archived plan is the durable home for that origin's disposition (`docs/history/plans/completed/2026-11-19-codex-incomplete-run-owner-status-unavailable.md`).

**See also:** #290 (pathspec commits land worktree bytes, not the index shape), #379 (commit-scoped change-set evidence), #472 (a deletion claim is verified in the index before the commit).

## 480. A Primary-Checkout Record Commit Verifies the Staged Set Is Its Own Before Composing

**Principle:** Family B (a commit publishes only its own change-set) crossed with record integrity.

**Rule:** before any record commit in a checkout shared with concurrent sessions (a certification checkpoint, a log write, a corpus edit), enumerate the staged set under the done lock and classify every entry as own or foreign by word-diffing against this session's hunks; a foreign staged entry, including a dead peer's stranded deletions and renames, stops the commit for reconciliation and never rides into history. After a peer run dies mid-finalize in the shared checkout, drain or park its stranded staged delta before the next record write lands on top of it.

**Why:** witnessed 2026-11-19 (playbook repo): an execution session landed its plan, then died mid-finalize leaving stranded staged deletions and renames in the primary checkout; the next authoring session's freeze was gate-correctly refused on that foreign staged state, but the following certification-checkpoint commit composed over the unverified shared index and published the dead peer's half-done finalize as history: the peer's freshly filed open backlog row was deleted and its executed archive rename reverted to pre-execution bytes on main, leaving an executed plan reading `Executed: no` and dispatchable again while the true executed bytes survived only as untracked worktree residue. Every neighboring commit class (log writes, learn commits, landings) already carries this check; the checkpoint class had none.

**Red flags:** a record commit whose staged set was never enumerated under the done lock; a `git status` carrying staged D/R entries no live session claims; a living plan whose `Executed:` header contradicts a `completed/` twin on disk.

**See also:** #423 (re-derive each load-bearing premise from disk), #290 (stage own hunks and commit bare), #475 (commit landing riders in the branch before the squash), #479 (re-read the enforcing tool's operand contract at use time).

## 492. Bind a Zero-Hop Round's Seal round_start Anchors to the Bytes the Round Reviewed

**Principle:** Family B (identity: a seal entry's anchors bind the digest chain the certification actually verified).

**Trigger:** writing the round-close certification seal entry after a fresh post-fold round that reviewed already-folded plan bytes and edited nothing.

**Rule:** `round_start_commit`/`round_start_digest` resolve the exact plan blob the terminal round itself reviewed (its sidecar `source_digest`); for a round that edited nothing, start and close anchors are the same commit. Never bind round-start to the pre-fold state earlier rounds reviewed: with zero corrections rows the grader accepts only `source_digest == round_start_digest` and refuses anything else as a bare rewrite, so a seal drafted from the earlier state must be re-anchored to the post-fold bytes before closeout.

**Why:** witnessed 2026-11-21 (playbook repo, an authoring run's round close, plan known-red-baseline-stales-under-landing-traffic): the first seal draft bound round-start to the pre-fold commit and digest; the staging preflight refused "bare rewrite: the declared digest matches neither the round-start digest nor a verifying chain" (the zero-hop arm of the corrections anchor leg); re-anchoring both anchors to the round's own reviewed tip - the blob sha256 verified with `git show <sha>:<plan> | shasum` before writing - passed clean and cleared the degraded-corrections warning.

**See also:** #32 (the machine-resolvable seal shape), #186 (the same records' slug resolution, naming infix, and certification staging rules), #166 (the closeout setup this seal precedes).

## 497. Re-anchor Plan-Local References When Transcribing Prescribed Prose Into a Skill File

**Principle:** Family B (write for the cold reader: demonstratives and scoped licenses bind to their authoring context; a verbatim transplant into another file severs them silently).

**Trigger:** a plan task prescribes inserting prose into a skill file with wording transcribed from the plan's own task items, and that wording contains demonstratives ("that same bullet", "the preceding item") or scoped licenses whose antecedent is the plan's anchor structure, not the skill file's.

**Rule:** before committing transcribed prose, resolve every reference inside it against the DESTINATION file, not the plan: a demonstrative with no antecedent in the destination is rewritten to name its referent ("licensed by the preceding archive bullet's backfill clause"), and the named referent is verified unique in the destination file. The review-time probe is mechanical: grep the inserted text for "that same", "this bullet", "the above", "the same section" and resolve each against the destination bytes.

**Why:** witnessed 2026-11-21 (playbook repo, execute-plan Task 2 of archive-ceremony-receipt-carrying-gap-at-adhoc-landings): the Step 1.2b contract-docs worker caught the inserted plan-lifecycle bullet carrying "backfill completion record licensed by that same bullet", where the license (with its contemporaneous-evidence condition) lives in the preceding anchor bullet, and the post-commit backstop does not enforce that condition, so the dangling demonstrative licensed a discipline-skipping misreading; the one-line reword named the referent. Second witness, same run's Task 3: the inserted phase-0-placement sentence glossed the pending_dispatch park-with-payload fallback as "the Child dispatch ladder's last-resort rung", a concept-shaped citation whose disk label names a different mechanism (the pairing-rule park lives in the "Reduced-toolset terminal" rung; the literal "Last resort" rung is the loop-dark report-only path the sentence's own purpose clause excludes), caught blocking at the round-1 review and repaired by naming the rung its disk text actually carries plus citing the ladder file directly.

**See also:** #465-class (read the destination's established register before styling inserts), #80-#82-class (registry-row shape pins; the same transcription-fidelity family).
## 506. A Shell Gate Fed By Process Substitution Or A Pipeline Reads A Failed Listing As Nothing To Check

**Principle:** Family B (error-policy propagation: the failure policy of the fallible listing must reach the gate that consumes it).

**Trigger:** a shell gate builds its input list with `while read ...; done < <(cmd)` or `cmd | while read ...` and decides pass or refuse from what the loop saw.

**Rule:** capture the listing first (`out="$(cmd)" || stop ...`, with `pipefail` set), then loop over the captured text. Call the stop helper in the main shell, never inside a command substitution: the substitution captures its output and its exit, so the refusal message is lost. Pin the arm with a test that stubs the listing command to exit 1 and asserts the gate refuses with exactly one outcome line.

**Why:** witnessed 2026-11-23 (playbook repo, a landing helper's new plan check): the changed-plan list came from `git diff -z` through process substitution; review showed a failing `git diff` produced no plans and the landing passed ungated. The first repair called the stop helper inside `$(...)` and printed nothing; the stub-git test caught both.

**See also:** #508 (a guard test must be proven against the mutation it guards). No instruction-file citation: the rule is local to shell gates; corpus-side discoverability only.

## 522. Bound A Plan Task-Section Span By The Next Task Heading, Never By The Next Heading Of Any Level

**Principle:** Family B (re-derive the span from the live bytes: a section boundary inferred from heading level silently truncates when prescribed content carries heading literals).

**Trigger:** extracting a single task section from a plan file for a span-preserving check (marker-flip-only `task_scope_digest` verification, scope census, per-task diff bounding).

**Rule:** a task section's reliable end bound is the next sibling `### Task` heading (or EOF), never the next `## ` heading: a task's prescribed content block routinely fences a `## Disposition` (or other `## `) literal, and a heading-level-bounded regex (`.*?(?=\n## )`) truncates the section at the fence's first such line, dropping the tail clauses from every downstream digest or count. Fail loud on the expected checkbox count before writing, so a truncated span surfaces as an assertion, not as a silent digest mismatch.

**Why:** witnessed 2026-11-24 (playbook repo, exec run): the digest pre-computation bounded Task 1's section by `\n## ` and captured only 3 of its 5 checkboxes because the task's prescribed Disposition block opens with a fenced `## Disposition` line; the write-side assertion (`count == 5`) refused before any marking, and the fence-safe bound (next `### Task`) recomputed clean pre/post digests for all four tasks. A truncated span that had passed unnoticed would have failed the marker-flip-only digest equality with a confusing mismatch pointing away from the real cause.

**See also:** #82 (ceremony-cited values re-derived from disk - the digest recipe is ceremony, the section bytes are the source of truth).

## 557. A Task Checkbox's Named Rule Cross-Checks the Plan's Terms and Approval Record Before Its Text Lands

**Principle:** Family B (single source of truth: an acceptance checkbox's literal is a pointer into the plan's defining sections, and when the pointer names a different rule than those sections and the approval record do, the defining sections govern).

**Trigger:** executing a plan task whose checkbox names a specific selection rule, gate, or paragraph anchor, while the plan's Terms/Outcome (or the operator decision record the plan cites) define that role under a different name.

**Rule:** before landing the prescribed text, cross-check the checkbox's named anchor against the plan's own Terms, Outcome, and cited decision record; when they disagree, the defining sections and the approval record govern, the checkbox wording is treated as the drafting slip, the resolved wording lands, and the adjudication is recorded in the run's durable records (pass record, manifest) without editing the plan bytes mid-run. Never let the checkbox literal alone harden into operative text.

**Why:** witnessed 2026-11-28 (playbook repo, execution run): Task 1's checkbox said the execution defer names "the execution lane's own D1 rule selection re-run", while the plan's Terms (work-conserving mandate) and Outcome and the answered question file defined the conservation selection as the Exec-mode selection rule, urgency-first; the implement worker followed the checkbox literal, and the intermediate review's correctness lens caught the contradiction before the boundary commit. The defer landed with the Terms-conforming wording and both pin surfaces were updated in the same focused fix.

**See also:** #423 (verify a folded finding's load-bearing premise against the source; the same bar the executor applies to its own checkbox inputs). No instruction-file citation: the plan checkbox discipline is corpus-side guidance only.

## 559. An Unattended Run Resolves a Skill's Stop-for-Direction Cap Through Its Standing Decide-and-Proceed Authorization, Recording the Disposition

**Principle:** Family B (single source of truth: when a skill's pause-for-user text conflicts with the operator's standing pre-authorization for automation-born runs, the authorization layer governs and the conflict is recorded, not improvised silently).

**Trigger:** an unattended maintenance-dispatched execute-plan run whose intermediate-review round cap says stop for user direction while the dispatch payload carries standing decide-and-proceed pre-authorization.

**Rule:** the run applies the mechanical fix, verifies it parent-side (scratch probe over the named shapes plus fresh validation) instead of launching a further review round, records the cap conflict and the disposition in the pass record and manifest, and leaves any non-mechanical residue recorded for the next review surface. An interactive run without the standing authorization still stops at the cap.

**Why:** witnessed 2026-11-28 (playbook repo, automation-born execution run): the Step 1.2b two-round cap fired on a fix-delta bug; the run fixed the two-line ordering defect, proved it with a scratch probe over every live target shape, and recorded the override, keeping the unattended run alive without a third worker round.

**See also:** #557 (the checkbox cross-check discipline this run's adjudications followed). Skills-side note: the cap's unattended-run arm is filed as a backlog row.

## 565. A Work-Time Disposition Keys on What the Fired Session's Payload Transmits, Never on Dispatch-Side Intent

**Principle:** Family B (single source of truth: a fired session's payload text is the only dispatch context it can read; a discriminator keyed on deciding-turn-side intent the dispatch slice does not serialize is unenforceable at work time).

**Trigger:** amending operative skill text whose condition distinguishes payload classes (continue-versus-stand-down, defer-versus-stop) while the dispatch channel transmits a fixed template block with fills, and a claimed carve-out class (an operator-directed ask relayed through the same blueprint) would carry no distinguishing text in its payload.

**Rule:** before landing a payload-wording discriminator, enumerate the dispatch channels that produce the payload and verify each discriminated class differs in transmitted bytes; when a claimed carve-out class is byte-identical to the default class, narrow the carve-out to the classes the payload actually discriminates and record the relayed subclass's disposition beside the operator authority that governs it - never leave operative text claiming a safety disposition the reading session cannot decide from what it holds.

**Why:** witnessed 2026-11-29 (playbook repo, the select-next execution run): the amendment carved operator-directed single-target asks out of select-next keyed on payload wording, but the scheduling dispatch slice transmits only the blueprint block with the plan fill, so a deciding-turn-relayed ask was byte-identical to a loop dispatch; the blind correctness probe rated the over-claim blocking and the contract-docs lens converged independently, both proposing the same transmitted-text narrowing, which landed in the address pass.

**See also:** #557 (the defining sections govern over a checkbox literal; the same decisive-side mismatch one layer earlier), #423 (verify a folded finding's load-bearing premise against the source). No instruction-file citation: corpus-side guidance only.

## 585. Authored Shell Loops Must Not Bind zsh Special Variables

**Principle:** Family B (mechanics: zsh ties the `path` array to `PATH`, so binding it as a loop variable silently destroys command lookup for every later step in the same script).

**Trigger:** authoring validation or cleanup command blocks that loop with `while IFS= read -r <var>` and can run under zsh.

**Rule:** never bind a shell special variable (`path`, `status`, `functions`, `hash` in zsh) as a loop or scratch variable in an authored command; use a distinct name (`changed_path`). When the block must survive zsh, prove it with `zsh -n` plus one live zsh execution of the whole block, not `bash -n` alone; the signature failure is a later step dying with exit 127 (command not found) after the loop ran.

**Why:** witnessed 2026-12-03 (playbook repo, authoring run, Round 2 review): a plan's validation block looped `while IFS= read -r path` ahead of an EXIT trap that removed its temp home; under zsh the loop clobbered the `path` array tied to `PATH`, so the trap's removal command resolved as not found and the block would exit 127; `bash -n` and `zsh -n` both passed and only a live zsh run surfaced it; the fold renamed the loop variable.

**See also:** #184 (an unquoted `=` word in zsh: the same genus, a token inert in bash killing a zsh chain), #8 (zsh does not word-split an unquoted variable).

## 592. An Authoring Surface Names Every Landing Gate Its Artifact Meets

**Principle:** Family B (single source of truth: the authoring surface's named check list is the author-facing contract for its file class; a landing gate absent from that list surfaces only as a landing-time rewrite).

**Trigger:** authoring a file whose class meets a prose or structure gate at landing (a question file, a prompt entry, a backlog row), or landing a new gate over an authored file class.

**Rule:** before leaving an authored file, run every gate its class meets at landing, not only the gates the owning skill text names. A gate that a sibling surface names and this surface omits is a corpus gap: file it. When a change adds a prose gate, sweep every authoring surface whose file class the gate covers. Do it in the same change, adding the runner line to each surface. Do not treat a landing catch as proof the gate is optional, and do not add machinery to fix a naming gap.

**Why:** witnessed 2026-12-03 (playbook repo, a maintenance session's tail): a question file passed the named structural lint, then failed `scripts/check_sentence_length.py` with 6 sentences over 25 words at landing composition and needed a full rewrite. The structural lint does not run the sentence check. Sibling surfaces (`agents/skills/investigate/SKILL.md`, `agents/skills/receiving-review/SKILL.md`, `agents/skills/how-to-write-skills/SKILL.md`) name the runner in their pre-commit steps; the question standard did not. Captured as `docs/history/backlog/2026-12-03-question-standard-omits-sentence-length-gate.md`.

No instruction-file citation: corpus-side discoverability only.


## 603. Carry Every Exception Arm Across a Handler Re-Point
**Principle:** Family B (a centralized fallible op must carry each call site's raise/degrade policy)

**Rule:** when a refactor replaces an inline error-handling block with a call through a new abstraction, enumerate the replaced handler's exception arms first and carry each one over (or record its deliberate retirement) before writing the replacement. An exception arm is surface behavior, and the re-point diff never shows its loss as a deletion because the arm vanishes inside the replaced block. Pin each surviving arm with an adversarial probe (a fault injected at the dependency boundary), not a substring check.

**Why:** witnessed 2026-12-04 (playbook repo, family-shard execution Task 3 review r1): re-pointing the lessons-recall hook's project-corpus read through the new loader dropped the inline `except OSError` arm; a chmod-000 replica probe showed the hook discarding the healthy user-corpus menu on an unreadable project corpus, a regression invisible in the diff, caught only by the adversarial probe and fixed in the focused round.

**Trigger:** a diff that swaps inline try/except handling for a call into a shared helper, loader, or client.

## 615. A Failed zsh Glob Aborts the Whole Command Line

**Principle:** Family B (mechanics: zsh aborts the entire input line when filename generation matches nothing, instead of passing the pattern through).

**Trigger:** composing a multi-command zsh line where an early command's argument carries a glob over a possibly empty directory.

**Rule:** never let a possibly-empty glob sit mid-chain ahead of commands whose effects you need. Run the glob-dependent command as its own call, or pre-check the directory, so a zero-match glob cannot cancel the rest of the line.

**Why:** witnessed 2026-12-06 (playbook repo, an answer-flow survey): a chain opened with `grep -l pattern docs/history/prompts/plan/*.md` against an empty directory. The shell refused the line with `no matches found`, and the three later commands never ran. The re-run split the glob command out, and each probe answered on its own.

**See also:** 330 (an unquoted `=` token kills the chain the same way), 43 (state re-derivation per call); no instruction-file citation, corpus-side discoverability only.

## 623. Delete a Plan's Origin Row at the Archive Commit, Never as a Pre-Landing Rider, When Its Cause Evidence Names That Row

**Principle:** Family B (landing mechanics compose each artifact at the boundary whose checks can still see its inputs).

**Trigger:** landing a lean plan whose header carries a `Cause evidence:` line resolving to its own backlog origin row. The row's deletion is staged as a branch rider.

**Rule:** keep the `Executed:` flip as the only pre-landing rider. Delete the origin row in the same run's post-landing archive commit, after the executed evidence exists. The landing duty's "same landing" reads as the landing sequence, not the same commit.

**Why:** witnessed 2026-12-06 (playbook repo). The pre-landing rider deleted the row, and land_squash's test-cmd readiness run refused with `needs-operator: Cause evidence ... does not resolve`. The bounded remedy restored the row on the branch and landed. The row deletion then moved into the archive commit that carried the plan to `completed/`. The open gap row `docs/history/backlog/2026-12-05-plan-readiness-oracle-misses-header-execution-dependency.md` witnesses the oracle side.

**See also:** #55 (the archive rider composition beside the landing critical section).

No instruction-file citation: corpus-side discoverability only.

## 628. An Authoring Lane Landing Stays an Open Plan; the Archive Step Belongs to the Execution Closeout

**Principle:** Family B (archive-rider ordering: the archive move, the Executed flip, and the origin-row deletion are the execution closeout's riders, and no other lane may run them; a landing that leaves them undone is complete, not truncated).

**Trigger:** landing a plan authored in the authoring lane, when executor-shaped closeout machinery (archive-and-cleanup, the archive commit recipe) is at hand in the same session.

**Rule:** After the landing helper passes on an authoring branch, stop at the open-plan state: the plan stays at the plans root with Executed: no, origin rows stay on disk, and only the consumed prompt entry is deleted. Run the archive move, the flip, and the row deletions only when an execution run owns the plan's closeout, inside that run's archive commit.

**Why:** witnessed 2026-12-06 (playbook repo). An authoring run archive-committed a freshly landed plan: completed-directory move, an Executed yes flip, and three origin-row deletions, before any execution existed. The executor-shaped archive step pattern-matched because both lanes share the same landing helper and cleanup toolbox. Corrective commits restored the open state; the plan's own lifecycle docs pin which lane owns the archive.

**See also:** #623 (the row deletion rides the archive commit; this lesson pins which run owns that commit), #432 (verify the committed blob after the move).

No instruction-file citation: corpus-side discoverability only.
## 635. A Walk Decline Route Resolves Through the Owning Skill's Remedy Table
**Principle:** Family B (single source of truth: when a selection walk declines on a concept owned by another skill, that skill owns the remedy routing, and the entry's trigger flag is only a proxy signal for consulting it).

**Trigger:** a walk carries a decline rule keyed on another skill's trigger taxonomy, and an entry carries the trigger flag while its own cause pass resolved to a lean remedy with no ask condition.

**Rule:** before declining on the referenced concept, read the owning skill's routing text and apply its remedy for the flag's case. A trigger that "does not by itself ask the operator" never declines on its flag alone; a repeat-offender surface never asks by itself, and a passing lean fix goes ahead. Decline only when the entry's own pass ends in the owning skill's ask conditions. Record the resolved reading in the run report so the next walk does not re-derive it blind.

**Why:** witnessed 2026-12-07 (playbook repo). An unattended authoring carrier walked a single plan-lane entry whose cause check fired the recurrence trigger far past its threshold while the entry's verdict resolved lean with no ask condition. The walk's decline rule reads as "recurrence: write a question file instead of a fix". A literal reading deletes the entry and its origin rows and files an operator question. The owning skill states a trigger starts a cause pass and never asks by itself. The entry stayed queued behind a named skip and no question file was written. The wrong reading is destructive: it deletes queued work on a proxy flag.

**See also:** #622 (declare the Triggers line from the counted inputs; the flag-declaration sibling), #565 (a disposition keys on transmitted text; the same single-source shape one layer out).

No instruction-file citation: corpus-side discoverability only.

## 645. A Guard Enforced by Statement Order Needs a Test That Pins the Order

**Principle:** Family B (discriminating power: when a check guards by statement ORDER instead of a second explicit check, the suite must combine the reordered shape's inputs into one case; behavior-only cases all pass under the reorder).

**Trigger:** implementing a lean guard whose safety comes from one statement running before another (a containment check preceding a fallback rebind, a validation preceding a mutation), with no second check that would catch a swap.

**Rule:** add one case whose inputs make BOTH statements matter at once: the early statement's refusal target must be reachable while the late statement's path also resolves. A case that writes the early target alone (or the late target alone) passes under either ordering and pins nothing.

**Why:** witnessed 2026-12-07 (playbook repo). The cert-leg relocation fallback guards containment purely by statement order (the containment refusal precedes the answered/ rebind; the plan deliberately spends no second containment call to stay lean). The review's mutation pass showed a reordered implementation, containment after the rebind, passed all six prescribed cases: each case exercised one side only. One added case, an out-of-tree recorded path beside an existing answered copy, failed under the reorder and passed pristine, closing the blind spot for six changed lines.

**See also:** #55 (composition ordering beside a landing; the same ordering-is-the-guard shape one layer out).

No instruction-file citation: corpus-side discoverability only.
## 644. Pick an Authoring-Lane Landing's test-cmd From Branch Content, Not the Plan's Execution Gates
**Principle:** Family B (discriminating power: an authoring lane's landing and an execution lane's landing validate different artifacts; a test-cmd copied from the plan's Validation Commands tests artifacts the branch does not yet contain).

**Trigger:** landing an authored-but-unexecuted plan branch (`Executed: no`) through `scripts/land_squash.sh land`, with a `--test-cmd` copied from the plan's `## Validation Commands` block or its task checkboxes.

**Rule:** derive the landing's `--test-cmd` from what the branch actually contains. An authoring lane's branch holds the plan document, lifecycle riders, and pre-existing suites; the plan's prescribed test files (a new `scripts/test_<slug>.py`, for example) and its live-corpus gates come into existence or turn green only during execution. A Validation-Command-derived test-cmd fails before the lock with `file or directory not found`, the helper keeps the branch, and the fix is a swapped test-cmd, never a branch edit.

**Why:** witnessed 2026-12-08 (playbook repo): the first landing of an authoring branch ran the plan's focused-pytest test-cmd naming `scripts/test_lessons_corpus.py`, which Task 1 creates at execution time; the helper stopped (`tests failed (before the lock)`) with the branch kept, and the corrected test-cmd (the branch's real content: router dispatch suite plus lessons module selftest) landed first try.

**See also:** #264 (land_squash owns the landing sequence and runs test-cmd outside the lock), #574 (amend the branch tip message before re-landing a stopped attempt).

## 657. Verify Helpers Over Primary-Only Audit Homes Run Against the Primary Checkout

**Principle:** Family B (worktree/gitignored-home class: a home that never rides the branch exists only in the primary checkout, so every read of it must resolve there).

**Trigger:** a worktree-scoped run's post-write verification, readiness read, or audit read targets a gitignored primary-only audit home (the scheduler state file, the reviews home, the facts block) with a repo-relative path resolved from inside the worktree.

**Rule:** run the verify/read from the primary checkout or pass the primary checkout's absolute path. A worktree-relative path resolves against the worktree's own filesystem, where the gitignored home does not exist, and the read fails as a file-not-found tool error instead of a finding. The failure is a path-resolution miss, never evidence that the home is missing or corrupt; re-run against the primary root and expect zero state change.

**Why:** witnessed twice in one session 2026-12-09 (playbook repo, two exec worktree runs). The state-file verifier run from a fresh exec worktree with a repo-relative path exited tool_error (No such file or directory) against the worktree-local path. The plan readiness gate run from a worktree needed the reviews home's primary absolute path for the same reason. Both cleared on the primary-rooted path with zero state change.

**See also:** #278 (the setup twin: copy gitignored facts into a fresh worktree before setup; this lesson is the verify twin: read the primary-only homes from the primary). No instruction-file citation: corpus-side discoverability only.
