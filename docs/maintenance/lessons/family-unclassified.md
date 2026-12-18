## 26. A Fold Must Re-Sweep Every Scope-Declaring Surface, Not Only the Task Text

**Principle:** Family unclassified

A review fold that enlarges a plan's operative span set (an edit area, a
predicate, a scope enumeration) must re-sweep every surface that restates the
scope, Terms, Gist & Examples, Outcome bullets, Assumptions, Review Scope,
Standing constraints, in the same fold, not only the task text it amends.
Task text is the instruction of record, but executors, later folds, and
auditors reconcile against the summaries, and a summary left behind re-creates
the exact defect the fold closed at the summary layer. Two rounds of the same
authoring cycle staged the identical finding class (`fold-incomplete-summary-surfaces`)
against two different folds before the pointer-form fix landed ("the span set
Task 3 names"), which makes the summaries structurally unable to lag.

**Why:** witnessed 2026-10-10 in the machinery-admission-protocol plan's review
series: the r1 fold's ad-hoc-span enlargement and the r3 fold's log-mediated
enlargement each left Gist/Outcome (and the r3 fold left Terms) stating the
narrower enumeration; r2 F1 and r4 F1 staged the same class both times.

Companion discipline: prefer the pointer form in summaries ("the span set
Task N names") over restating enumerations; a pointer cannot drift.
Re-witnessed 2026-11-10 (published-stack-review-coverage-gap authoring series): a fold changed a
restated value's unit on three of its four surfaces and left the decision-points trailer carrying
the retired unit; the next round staged the lag as its only Medium finding. The sweep key is the
changed value's vocabulary, not the edit area's surface list: grep the old value's phrase across
the whole plan and amend every hit in the same batch.

## 27. Absence Findings Name Their Byte Source; Re-Grep at the Current Tip

**Principle:** Family unclassified

A review finding that asserts something is missing (a marker line, a freeze
entry, a queue row) is only as good as the copy it was read from. When the
target file lives on a moving branch, a worker reading a checkout copy whose
vintage predates the last landing reports the pre-landing world as fact, and
the false absence rides into staging as a finding that costs a full
adjudication round to discard.

Rule: an absence finding on a fast-moving file names its byte source (path
plus commit or digest), and a blocking absence claim is re-derived at the
current reference tip (`git show <tip>:<path>`) before it is staged; an
adjudicator discards an absence finding whose vintage cannot be produced.

**Why:** witnessed 2026-10-10 in an authoring cycle's r1: a worker staged the
queue entry "carries no Frozen line" as a finding, but the freeze had landed
on main before the round; the worker's copy of the queue file predated it,
and the finding folded as a discarded false positive.

## 28. Routing State Sweeps the Composed Duty Chain, Not Only Its Declaration

**Principle:** Family unclassified

A plan that introduces routing state (a mark, flag, or precedence promise) into a composed instruction set must, at authoring and again at review, enumerate every consumer that reads the routing predicate - including the duties and stages the plan does not edit - and pin enforcement at the site where the routing decision is made. Routing prose where the state is declared ("routes as the highest-precedence candidate", "clears only by X") enforces nothing: a consumer with a fixed duty order that reads only its own ready-predicate still treats the marked item as an ordinary candidate, and the state's own sanctioned clearing event (a prune by a landing born of that dispatch) then launders the leak. The authoring-side check is one sweep: list the consumers, name the comparison each makes, and add the hold where the ordering lives.

**Why:** witnessed 2026-10-10 in the renewal-trigger plan's certification: the Renewal-pending mark carried precedence and clearing prose, but the monitor's fixed duty order ran dispatch before the renewal duty and read only "top surviving unfrozen entry", so a freeze-cleared marked entry stayed a dispatch candidate; the cross-session finding staged the gap post-certification and the next version folded the bounded dispatch hold into both composed surfaces, certified in the final round (seal: docs/history/review-certs/investigate-renewal-trigger.md).

Companion discipline: when adjudicating a deliberate enforcement absence, record it in Assumptions with the rejected alternative, so the Terms' liveness promise cannot over-claim the drafted enforcement.

## 29. A Script That Spawns Child Interpreters Inherits Your PATH Problem

**Principle:** Family unclassified

Invoking a repo script with one interpreter does not fix the interpreter its
own subprocesses spawn. A wrapper shelling a bare `python3` resolves whatever
`PATH` holds at run time, so a script fine on its own fails under an agent
session whose `PATH` lacks the project's tooling venv, and a "nested" call
(`python3 <venv-python> script.py`) fails differently again (the outer
interpreter parses the venv binary as source). The failure surfaces far from
the cause, as a parse error or a slug-derivation abort inside the child.

Rule: when a repo documents a tooling venv, prepend its bin directory to
`PATH` for the whole session before the first script invocation, and invoke
the venv binary directly, never as an argument to another interpreter; a
script that shells child interpreters is validated in the same environment
its children will see.

**Why:** witnessed 2026-10-11 (playbook repo): an execution-claim helper
aborted with "artifact slug derivation failed" because its own `python3`
subprocess was the system 3.9 (no `tomllib`), while the invoked venv binary
was fine; the same session also hit the nested-invocation SyntaxError shape.

## 30. Build a Schema-Gated Sidecar From the Validator's Checks, Not by Iteration

**Principle:** Family unclassified

A review-staging sidecar and its Markdown record form one validated pair, and
the validator couples the surfaces: enum spellings, a commit field's canonical
"none" on both sides, worker counts equal to panel rows, required severity
groups even when empty, and a section heading whose exact shape a regex
anchors. Drafting the sidecar from memory and fixing validator errors one at
a time burns a round per mismatch, because each fix can trip the next coupled
invariant.

Rule: before authoring a schema-gated artifact by hand, read the validator's
check list and satisfy every coupling in one draft; treat any validator error
as a prompt to re-read the full check family, not a single predicate, and
prefer producing the artifact with the schema's own tooling over hand-writing
it when one exists. The derivation discipline covers the artifact's name too:
take the sidecar path the machinery emits or names in its own refusal (the
validator derives the sidecar name from the record's name by replacing its
`.md` suffix), never a hand-composed double extension.

**Why:** the dated witness narratives (2026-10-11 through 2026-11-07) moved to docs/history/lessons-narratives.md Lesson #30 (sidecar validator round-trip witnesses). Kept arm statements: "the residual schema surface lives exactly in the sections no tool writes, so a scaffold mode or schema reference has to cover those too." "every finding row needs real worker attribution, not just the counts" "invented descriptive tags never pass." "Also re-confirmed the code-source gate's pairing shape (`--source-code-repo` plus `--source-code-plan` pointing at the SIDECAR path, not the markdown)." "On the first record of a new date period, re-derive the shape from the validator and the scaffold (`validate_review_staging.py --scaffold`), run the validator in soft mode before finalizing, and never treat last round's passing pair as the current contract."

**See also:** #335, #346.


## 31. Worktree Recreation Is Not Recovery for Untracked Run Artifacts

**Principle:** Family unclassified

A worktree deleted and re-added from its branch tip restores only tracked
content. Every untracked run artifact it held (review records, worker
reports, a gitignored facts copy) is silently gone, and the loss surfaces
later as a missing file a gate or a reader expected to exist. Local APFS
snapshots can recover the corpus, but mounting one requires root.

Rule: before any delete or restore of a worktree, inventory its untracked
corpus and copy owned artifacts to the primary checkout; treat
`git worktree add` as provisioning, never as recovery; attempt snapshot
recovery only when the root password is available, and otherwise document the
loss in the surviving record that replaces the lost chain.

**Why:** witnessed 2026-10-11 (playbook repo): the authoring worktree was
externally deleted mid-review-round and restored from the unchanged branch
tip; the three prior review records, their worker reports, and the gitignored
facts copy were lost (snapshots existed, mount refused without sudo); the
certifying round's record carries the continuity note.

Re-witnessed 2026-10-12 from the recovery side (playbook repo): the removed
worktree's seven review-record markdowns were lost, but their validated
`.stats.json` sidecars had already reached the primary reviews home, and the
records were rebuilt byte-faithfully from the sidecars plus the session's
generator state, cross-checked by sidecar digests and a fresh validator run
over the landed bytes.

## 32. Write Certification Seals in the Machine-Resolvable Shape

**Principle:** Family unclassified

The seal parser resolves only `## round N` headers carrying snake_case fields
(artifact, round_start_commit, round_start_digest, round_close_commit). Both
legacy corpus shapes (human-labeled "## Round N" sections and flat
"- Artifact:" bullet lists) parse as zero entries, so a seal written in the
corpus's visible style silently fails every consumer while looking correct.

Rule: append new certification seals as `## round N` blocks with the four
snake_case fields; keep prose in the preamble above the first header (only
lines before the first header are free-form); verify with the parser before
relying on resolution.

**Why:** witnessed 2026-10-11 (playbook repo): a seal draft copied the
corpus's "## Round 7" exemplar shape and the validator still reported no
resolvable entry; rewriting in the machine shape resolved the round
immediately. Re-witnessed 2026-10-29 (playbook repo): a vacated-round
annotation appended inside an existing round block as prose made the parser
return None for the whole file, so every round's seal unresolved, and the
validator's degraded-grading warning read identically to a missing entry,
misdirecting the first repair toward appending the seal; annotations to an
existing block ride as extra `key: value` field lines. Third witness
2026-11-02 (playbook repo, an authoring closeout): the block shape was
correct but the commit fields carried a short 9-hex sha, and the entry again
read as unresolved (the same degraded-grading warning); rewriting the two
commit fields as full 40-char SHAs resolved the round with no other change,
so the resolvable-shape rule covers the field values too: record full
resolvable SHAs, never abbreviations. Fourth witness 2026-11-03 (playbook
repo, an authoring closeout): the same degraded warning fired again from a
seal drafted with short anchors. The first attribution - the review-plan
skill's own seal example teaching the short shape - was falsified by the
record re-derivation fence (0 hits for the cited value in the working tree
and at HEAD; the example's placeholders are full-form 40-hex), and the
re-derivation localized the short anchors to the working-tree cert corpus's
older short-form exemplars plus the duty paragraph's silence on the
HEX40 field shape; the skill-text fix landed as the duty-paragraph shape
clause (the covered row's deletion rides its EXEC-PROMPTS-PRUNE receipt:
review-plan-seal-duty-hex40-shape-clause).

## 36. Measure the Full Gate's Private Dimensions Before Round One

**Principle:** Family unclassified

A readiness validator can carry checks its pre-round invocation never runs: the
evidence-envelope limits (per-criterion and per-task byte caps) lived only in
the full gate, so a plan sailed through four review rounds and a certification
before the done-boundary gate refused on a 597-byte criterion, then again on a
4096-byte aggregate, each refusal costing a fold and a fresh round. A second
copy of the same shape: fold text adopted from a review finding verbatim
(without re-grounding it in the code it names) reintroduced a defect as a
blocking finding one round later.

Rule: before the first review round, run the plan through every gate dimension
the eventual done or execution boundary will enforce, not only the structural
pre-round subset; and fold every review fix by re-deriving its claim against
the artifact it names (the function, the routing arms, the live pins file),
never by transcribing the finding's prose.

**Why:** the dated witness narratives (2026-10-12 through 2026-11-03) moved to docs/history/lessons-narratives.md Lesson #36 (pre-round gate placement witnesses). Kept arm statements: "the gate run belongs at every fold commit (the pre-round invocation), not only before round one, because a fold that edits criteria can create envelope debt the next close inherits." "A repository's mechanical text-policy gates (em-dash added-lines, public hygiene, pins) belong in the same pre-round sweep over the authored bytes." "the gate run now precedes every round launch." "the full-gate run belongs before the first certification round and after every fold commit."
## 37. Detached-HEAD Done Setup Needs an Explicit Lock Label

**Principle:** Family unclassified

`done_run.sh setup` derives its done-lock label from
`git branch --show-current` with an `|| echo unknown-branch` fallback, but that
command exits 0 with empty output on a detached HEAD, so the label composes
empty, and `done-lock.sh wait-acquire` refuses with `--label requires a value`
(`OUTCOME: tool_error`) on every retry, a reproducible setup failure that
looks like a lock-backend fault. Pass setup's own `--label TEXT` explicitly
whenever the closeout runs in a detached continuation checkout (the recorded
workaround for the dispositioned-manifest classifier blocker lands in exactly
that shape).

**Why:** witnessed 2026-10-12 (playbook repo): two setup attempts in a fresh
detached continuation worktree failed with the lock tool_error while a manual
`wait-acquire` in the same checkout passed; the only delta was the empty
label.

## 38. A Gate's Refusal Cannot Ride a Pipeline Tail or Discarded Stderr

**Principle:** Family unclassified

A verdict-bearing command gates control flow through its exit status, and a
pipeline returns the LAST command's status: `gate ... | tail -n 3` turns a
refused gate into a passing composition and the run continues past the
refusal. The same masking family discards a producer step's stderr and
swallows its status, so its output never lands and the consumer step operates
on a missing input without noticing.

Rule: run a gate whose verdict controls the next step with its status observed
directly (`if ! gate ...; then ...`), never as a non-final pipeline element;
when a step produces input a later step consumes, verify the artifact landed
(path probe, digest match when precision matters) before consuming it; never
append `2>/dev/null` to a step whose failure changes what the next step
should do.

**Why:** the dated incident narratives (2026-10-12 through 2026-11-01, five same-shape witnesses) moved to docs/history/lessons-narratives.md Lesson #38 (pipe-tail gate refusals).

**See also:** #608.


## 39. A Linked Worktree's .git Is a File, Not a Directory

**Principle:** Family unclassified

Inside a linked worktree `.git` is a file holding a `gitdir:` pointer, so any
hand-run composing repo-internal paths from `$PWD/.git/...` (a temporary
`GIT_INDEX_FILE`, a lock path) targets a non-directory and fails. Resolve the
real git dir first (`git rev-parse --git-dir`) and derive index and lock paths
from it. In the primary checkout the two agree, which is why the assumption
survives until the first worktree run.

**Why:** witnessed 2026-10-12 (playbook repo): a temp-index landing attempt in
an ad-hoc authoring worktree failed on `GIT_INDEX_FILE="$PWD/.git/..."` and
unblocked only after re-deriving the path from `git rev-parse --git-dir`.

## 73. Re-Apply Post-Squash Follow-Up Deltas From the Default Tip

**Principle:** Family unclassified

**Rule:** once a squash landing has consumed a run branch, that branch is
dead for follow-up work: its commits already live in the default branch as
one squash commit, so rebasing the branch onto the moved tip replays each
original commit onto content that already contains it and self-conflicts.
For a follow-up delta (a citation fix, a wording correction), start from the
default branch state: reset the touched file to HEAD (`git restore
--source=HEAD --staged --worktree <path>`; a bare `git restore <path>` reads
the index and can silently restore a stale staged version), apply only the
delta, commit fresh, and land the result as its own small corrective commit
through the same landing machinery.

**Why:** witnessed 2026-10-17 (playbook repo): a citation-only follow-up to
a freshly squash-landed plan was attempted as a rebase of the landed
authoring branch and conflicted against the squash's own plan file on the
default tip; the working route was abort, hard-reset to the default tip,
re-apply the one-line citation delta from the HEAD version, and land the
one-line corrective. During that repair a bare `git restore` silently
restored the stale staged pre-landing version because the index still held
it.

Teardown sibling (2026-10-23, authoring run closeout): the same consumed-branch fact puts the branch tip outside the landing commit's ancestry by construction, so `git branch -d` refuses with "not fully merged" on every cleanly squash-landed branch. The bounded delete is not a bypass: prove tree equality between the branch tip and the landing commit (`git rev-parse` both `^{tree}`), then `git branch -D`.

**See also:** #6 (integrate the current default tip before building a
squash), #10 (prove the landing base and the completion marks).


## 74. Explicit-Root Every Validator Invocation That Audits Another Tree

**Principle:** Family unclassified

**Rule:** a tool that resolves its anchor (the repository root, a log path,
a reviews home) from its own location or from the invoking shell's cwd can
audit a different tree than the one under review and report a vacuous
success, a zero-count pass, or a refusal about the wrong precondition. When
the state under audit lives in an ad-hoc worktree and the shell cwd resets
to the primary checkout between calls, pass explicit worktree-rooted paths
for every path argument, and treat a zero-count success (zero removals,
zero matches, an empty listing) as unverified until the tree the tool
consulted is confirmed. The arm binds in both directions: a scan over a
canonical gitignored home (the reviews corpus, a shared ledger) must
resolve that home from the primary checkout, never from the invoking
worktree's transfer-in copy, whose partial population turns every absent
name into a false finding (an over-count, the mirror of the vacuous zero).
The arm reaches the invocation's resolved inputs too: when the invoking
checkout owns no facts document (the runtime facts home is untracked, so
ad-hoc worktrees own none), repo-scoped TOML keys resolve to nothing and
the gate refuses on the missing key - hand that invocation the explicit
anchored value instead of moving the gate to another checkout. The arm's
write side: an append to a canonical gitignored home from a worktree phase
resolves the home's primary path explicitly, because a worktree-relative
append writes a fork copy the teardown deletes and the canonical home
silently misses the entry.

**Why:** the dated incident narratives (2026-10-17 through 2026-11-29, six witnesses) moved to docs/history/lessons-narratives.md Lesson #74 (explicit-root refusal witnesses).

**See also:** #43 (a per-call shell resets cwd to the primary checkout),
#68 (relay the fetched listing whole and rerun a zero-recognition verdict),
#71 (identify the pinned gate invocation before repairing a refusal - the
mode-variant sibling of this root-variant).


## 77. A Claim File Is Not Evidence of a Live Session

**Principle:** Family unclassified

**Rule:** a freshness-dated claim, lock, or manifest written by one session
is a statement about when that session last wrote, not about whether it is
still running. Before any decision that treats it as a live peer (a
stand-down, a queue skip, a dispatch refusal), corroborate liveness with the
record's own named resources: does the recorded worktree or branch still
resolve, has any progress artifact (a checkpoint commit, a record
heartbeat) moved since the claim, and - for execution claims - has the
claimed plan already landed? A claim whose plan is landed and whose worktree
is gone is stranded residue, whatever its timestamp says.

**Why:** witnessed 2026-10-17 (playbook repo): an exec survey stood down
twice on execution claims whose owning sessions had finished - one plan had
already landed and its worktree torn down, and three more orphaned claims
pointed at plans landed days earlier; the runs (manual ad-hoc sessions) had
taken claims through the gateway but never loaded the execute-plan closeout
that releases them. The stranded files read as live peers under the
freshness rule and starved the queue against nobody.

**See also:** #71 (identify the pinned gate invocation before repairing a
refusal - the release contract existed; the manual runs never ran it),
#43 (re-derive checkout state at every call).

## 78. Prove Branch Landedness From Witnesses, Not From Diff Metrics

**Principle:** Family unclassified

**Rule:** under squash landings, `git cherry` and any branch-vs-main diff
statistic are the wrong instruments: patch-ids never match a squash, and
`git diff main <branch>` mostly measures how far main has moved past the
branch. To decide whether a branch's work already landed, use witnesses: the
branch's unique commit subjects (`git log main..<branch>`) matched against
landing commits on main ("check: land <plan>", "plans: land <plan>",
subject-identical squash twins), the plan file's presence under the plans
root's `completed/` archive, and the memory or receipt lines naming the
landing digest. Delete a branch only when a witness names its content or a
recorded disposition covers it; a unique commit with no witness is unlanded
work, whatever the diff says. The same two-dot trap bites review briefs: a reviewer handed `git diff main` against a stale-base branch reads the base's newer commits as branch delta and files findings against work the branch never touched; pin the review brief to the three-dot form (`git diff <base>...<head>`) or the recorded base sha.

**Why:** witnessed 2026-10-17 (playbook repo): a residue sweep first ran
`git cherry main <branch>` over fourteen branches and counted 1-19
"unlanded" changesets everywhere, then a `diff --shortstat` that showed
tens of thousands of phantom insertions; both metrics inverted (landed
branches read unlanded). The witness route - unique-commit subjects against
main's landing commits plus the `completed/` archive - classified every
branch correctly, and one branch the metrics flagged as residue turned out
to hold a parked certified landing whose tip is its only copy.

**See also:** #73 (re-apply post-squash follow-up deltas from the default
tip), #72 (a landing's commit message can read like an execution landing).

## 96. Scope Worktree Reviews Transfer-In To The Consumed Series

**Principle:** Family unclassified

A fresh execution worktree's wholesale reviews transfer-in (the Worktree-first standard's step 2 copy) seats thousands of foreign staging docs in the worktree, and the done setup's write-manifest claim-or-foreign gate then refuses them all as "neither owned nor foreign" (witnessed 2026-10-18, done-setup-task-owned-start-dirt-claims execution). The gate's own bulk answers are the remedy: pass `--claim-none` when the run owns no staging doc in the reviews home, and scope the transferred copy to the review series the run actually consumes so the readiness gate still resolves. The primary checkout's staging docs are never touched by the trim; they are copies. Second witness (2026-10-26, interactive exec mandate): the wholesale `cp -Rs` mirror of the reviews and seal homes also broke the commit run's docs-branch sync, which refuses any archive symlink escaping the checkout root: a primary-corpus entry that is itself a symlink is mirrored as a symlink naming the primary checkout's absolute path, and the sync refused the worktree-side copy twice in one run (the seal home first, then the reviews home). Remedy arm: a run that writes its review records directly to the primary corpus home needs no corpus mirror at all; skip the reviews and seal transfer-in entirely (the sync skips an absent home) and let the canonical home hold the records.

## 98. Verify a Scripted Plan-File Edit by Count Invariants Before Commit

**Principle:** Family unclassified

**Rule:** any scripted edit to a plan file (checkbox ticks, box rewrites, batch replacements) verifies mechanical count invariants before the commit: line count within an expected delta, checked/unchecked box counts before versus after, and exactly one title heading. A tick script that only mutates the first checkbox before each pattern can silently duplicate the whole document or splice lines; the duplication is invisible to the script and to a casual diff.

**Why:** witnessed 2026-10-19 (playbook repo): a takeover session's Python box-ticking edit grew the plan file from 250 to 499 lines (a full body duplicate plus a mangled splice line) and committed it; the corruption was caught only by an independent execution reviewer, not by the edit script, the committer, or any gate.

**See also:** #94 (script structural moves against current bytes), #97 (compose edit anchors from a fresh read).

## 99. Route the Landing Critical Section Through the Landed Helper, Never a Hand-Composed Squash

**Principle:** Family unclassified

**Rule:** every branch landing runs through `scripts/land_squash.sh land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]` (per `agents/skills/execute-plan/worktree-first.md` Lifecycle step 4 and `agents/skills/done/SKILL.md` Step 3); a hand-composed rebase-plus-squash-plus-merge sequence reproduces the surface shape but silently skips what the helper owns: rejecting uncommitted tracked changes in the branch worktree, squashing and rebasing onto the base branch outside the lock, running `--test-cmd` and `cause_check.py lean-check` on changed top-level plans before lock acquisition, managing the merge lock (`done-lock.sh merge-wait-acquire` and `merge-release`) around the primary-branch check and `git merge --ff-only`, retrying once with no forcing while keeping the branch on stop, and routing through `scripts/OUTCOME_CONTRACT.md` exit codes (`0`/`1`/`3`). For current tip-subject composition, committed-bytes-only behavior, and recovery after a stopped attempt, see #574.

**Why:** historical witnesses from before the 2026-11-22 simplification (`e7abdec40`, which retired `land-worktree`, `reverse_squash_guard.py check-landing`, `check-archive`, and the parentage/tree-equality/compare-and-swap gates while keeping helper-routed landings mandatory): witnessed 2026-10-19 (playbook repo), when two plan-execution landings were hand-composed (manual rebase, manual squash commit, manual `git update-ref` with the parentage gate run by hand) and moved executed plans into `completed/` without the then-required `check-archive` egress gate. Re-witnessed 2026-10-22 (exec-mode ad-hoc run): the first ad-hoc landing was hand-composed (`git merge --squash` plus a hand commit in the primary checkout) before the run routed its second landing through `scripts/land_squash.sh land`. Re-witnessed again 2026-10-22 (parallel exec-mode run, max 3): both worktree landings were hand-composed (manual rebase, `git commit-tree` squash plus two-value `git update-ref`), skipping the helper's then-active parentage and tree-equality gates.

**See also:** #34 (re-derive landing-helper flags from current usage and refusals), #264 (route worktree landings through `land_squash.sh`), #574 (current `land` tip-subject, committed-bytes, and stopped-landing consolidation behavior), `agents/skills/execute-plan/worktree-first.md` Lifecycle step 4, and `agents/skills/done/SKILL.md` Step 3.

## 100. A Ref-Only Landing Into a Peer-Held Primary Checkout Leaves Reversal-Shaped Staged Residue at Switch-Back

**Principle:** Family unclassified

**Rule:** when a landing moves the base-branch ref while the primary checkout is held by a peer session on its own branch, the primary's index cannot be reconciled in-turn; record it and expect reversal-shaped staged residue (the landed archives un-archived, deleted rows re-added, landed edits stripped) to appear when the peer switches back to the base branch. Any working-tree reader after the switch-back (a plans-root census, a survey, the operator's `ls`) sees the reversal until it is cleared; verify the index against `HEAD` before treating working-tree state as landed truth, and clear reversal residue only after confirming the staged bytes are pre-landing snapshots.

**Why:** witnessed 2026-10-19 (playbook repo): three squash landings moved `main` while a peer landing held the primary checkout on a non-base branch; the peer's staged snapshot became a byte-level reversal of all three landings at switch-back, and the operator read the plans as "still on main".

**See also:** #77 (a claim file is not evidence of a live session).

## 101. Disk-Verify Adopted Reviewer Phrasing Before a Fold Lands It

**Principle:** Family unclassified

**Rule:** when a review fold adopts a reviewer's suggested replacement text verbatim, every referent the adopted phrasing names gets the same on-disk verification a finding gets before the fold commits; adoption is not triage. The same check binds authoring: an operative clause's coined machinery name is disk-verified against landed text or explicitly marked new before the plan reaches review.

**Why:** witnessed 2026-10-18/19 (playbook repo): the r2 fold adopted "the recipe's existing escalation paths and attempt bound" verbatim; "attempt bound" had zero occurrences in the cited recipe (the named surface lives one file up in the maintenance SKILL.md), the defect survived four delta-focused rounds that never re-read folded text, and the plan's span needle would have frozen the dangling citation permanently; the r7 contract-docs worker caught it only by chasing the citation. Witnessed again 2026-11-28 (playbook repo, plan authoring): an outcome clause dispatched "the strand-drain or resume arm", a name with zero occurrences in operative text (the operator answer named only a dispatch; the drain leg was the origin row's wording), and the clause's reset trigger read a record the plan's own stranded definition excludes; three of five review workers converged on the dangling names and the fold grounded the dispatch in the landed resume-shaped pairing, marking the new token as minted by the change.

**See also:** #96 (scoped reviews transfer-in), #89 (a value quoted from conversation context is not evidence).

## 102. Post-Certification Plan Byte Changes Route Through a Delta Round

**Principle:** Family unclassified

**Rule:** the readiness gate binds the latest review sidecar's source digest to the landing bytes, so any post-certification plan edit (a gate-prescribed re-chunk included) is followed by a focused delta verification round over exactly that diff; the executability contracts (512 UTF-8 bytes per criterion, 4096 per task aggregate, canonical anchors-entry shape) bite plans whose criteria grow across review folds, and re-chunking is the gate's own prescribed remedy.

**Why:** witnessed 2026-10-19 (playbook repo): a plan certified at r8 grew to 2178-byte criteria and a 6357-byte task aggregate across nine rounds of folds; the landing-time gate refused, the split re-chunk restored the limits, and the r9 delta round (zero findings, clause-by-clause coverage check) restored the gate to pass.

**See also:** #99 (route the landing critical section through the landed helper).

## 103. Reconcile a Plan Whose Precondition a Peer Completed During Review

**Principle:** Family unclassified

**Rule:** when a rebase onto the moved main reveals a peer landing already performed one of the plan's steps (with its covering row deleted), replace the stale steps with completed-precondition verification items that name the peer's covering witness commit and carry a fallback arm to the filed prescription, then run a focused delta round over the reconciliation diff; never land a plan whose steps contradict the tree an executor will meet.

**Why:** witnessed 2026-10-19 (playbook repo): peer commit 6f6082dd8 re-keyed the stale schedule-ask pin to the exact short needle the plan prescribed and deleted the covering fix row while the plan sat in review; the reconciliation (verify items + fallback) passed the r10 delta round and the pinned baseline stayed green.

**See also:** #100 (peer-held primary checkout landings), #85 (release-summary claims follow the witness).

## 104. A Landed Plan's Backlog Origin Row Folds and Deletes in the Same Change

**Principle:** Family unclassified

**Rule:** a landed plan's backlog origin row is deleted in the same change that completes the item, with no `Status:` flip and no move. A record citing the closed item cites the deleting commit or the covering plan under `docs/history/plans/completed/`. No origins-named gate remains in the done boundary, the landing helper, or any script (derived from disk 2026-12-06). The repository guidelines' fold-and-delete clause is the contract and its only enforcement, and the accepted disposition set is that clause alone. Restoring a covered row under `docs/history/backlog/completed/` is the warning-only posture defect the 2026-11-09 posture flip named, never a served disposition.

**Why:** witnessed 2026-10-19 (playbook repo): the silent-strand row was `git rm`-ed as the covering witness and the archive gate refused twice (missing = straggler) until the row was restored under the backlog completed archive with `- **Status:** covered (<plan path>)`; the default completed directory is `docs/history/backlog/completed`, not the plans completed dir.

Re-witnessed 2026-10-20 (playbook repo, execution run): the plan's origin row was deleted by following the repository guidelines' covered-row bullet literally; the closeout's origins gate refused the done commit until the row was restored under the backlog completed archive with a done status naming the covering plan, costing a repair commit before the landing. Both dated witnesses demonstrate the retired shape: the archive gate they appeased is retired, and the guidelines' fold-and-delete clause is the served disposition.

**See also:** #100 (landing helper contracts), #80 (done boundary setup).

## 106. Run-Tmp Evidence Needs a Durable Copy Before Any Done Boundary Step

**Principle:** Family unclassified

**Rule:** evidence a later phase must consult (the pins-suite baseline, the session manifest) is kept outside the run's gitignored `docs/tmp/` scratch as well as in it; after any `done_run.sh` step, re-verify the scratch copies still exist before relying on them, and re-derive from the base commit when a scratch file is gone.

**Why:** witnessed 2026-10-18 (playbook repo, execution run): the run's own tmp directory was emptied twice across done boundary steps, taking the recorded pins baseline with it; the baseline was recovered by re-running the suite at the merge base in a scratch checkout and byte-comparing the tail. The sweep treats untracked tmp as residue, so anything only in tmp is one boundary step from loss.

**See also:** #74 (treat a zero-count success as unverified); #80 (done boundary setup).

## 107. The Plan-Egress Guard Wants Its Exec-Review Record Written Before the Landing Call

**Principle:** Family unclassified

**Witness (2026-10-23, dead-run-resume-claim-conversion landing):** the
receipt was backfilled only at the first landing refusal, mid-critical-
section, merge lock held, recovered by re-exporting the lock env from the
acquire output file, the exact cost the production point below exists to
avoid; write the record before acquiring the lock.

**Rule:** before a plan execution's merge-locked landing, write the execution review record under `.ai-playbook/reviews/` named `*-plan-review-<plan-slug>-exec-r<N>.md` (hyphen-bounded) carrying the archived plan bytes' sha256; the egress guard reads it at the plans-root archive move and refuses the landing without it, and the worktree reviews home is where the record must already sit. Production point: the execute-plan flow writes the initial receipt at its Step 3.5 exit decision, when Step 3.5 selects Phase 4 (the blocking-clean exit and the satisfied residual-acceptance exit alike; a continue decision writes none); refresh point: Phase 4 refreshes the receipt's digest to the final archived plan bytes after the archive disposition section and before the archive commit and its `check-archive`; the landing call then only reads the record.

**Why:** witnessed 2026-10-18 (playbook repo, execution run): the first `land_squash.sh land-worktree` attempt refused at the plans-egress leg naming the missing record and the exact digest it must carry; writing the record and re-landing under the held lock passed. The record doubles as the migrated execution evidence. Second witness 2026-10-24 (playbook repo, two-pick exec carrier run, pick 2): the record existed but lacked the digest line, the landing refused at the same leg with the digest named in the refusal, and the digest backfill plus re-land under the still-held lock passed; the refusal message naming the exact expected sha256 is what keeps the mid-critical-section recovery bounded.

**See also:** #100 (landing helper contracts), #104 (archive gates fail closed).

Re-witnessed 2026-10-20 (playbook repo, execution run): the run's two `-code-review-r<N>` records carried the archived plan's sha256, yet the first landing attempt was refused because the guard matches the `-exec-r<N>` name grammar, not the digest alone; the receipt was written after the refusal and the second attempt landed. Fourth same-shape witness in a week: the receipt belongs to the Step 3.5 Phase 4 exit, not to the landing retry. Fifth witness 2026-10-31 (playbook repo, completion-pass run): the egress digest is **asymmetric by change shape** and the writer must derive it from the guard's own read rule, not from the file it hashed - for a rename egress the guard hashes the NEW-path bytes at the built commit (`rev:new`), for a deletion the parent-side bytes (`rev^:old`). A rename-of-unticked-bytes landing refused on the boxes leg (parent-side read), and after landing the ticks at the root first, the renamed-egress record still refused because it carried the pre-disposition digest while the guard wanted the disposition-appended archived bytes; re-producing the record against the archived path (round 2) landed it. Corollary: land every plans-root byte change (checkbox ticks included) at the root path BEFORE the archive move, so both read shapes see the same evidence.

## 108. An Evidence Digest Comes From the Bytes on Disk, Never From a Command's Fallback Output

**Principle:** Family unclassified

**Rule:** when a gate or record requires a digest of specific bytes, compute it by hashing the artifact's bytes on disk (`shasum -a 256 <path>`) at claim time and confirm the path resolved; a string captured from a command that failed and fell back to echoing its argument (a failed rev-parse printing `main:<path>` verbatim) is not the digest. Before a digest enters a durable record, shape-check it (fixed-length lowercase hex) and re-derive it a second time.

**Why:** witnessed 2026-10-19 (playbook repo, execution run): while satisfying the plan-archive egress guard (lesson 107), the first digest capture took a literal `main:docs/...` string from a failed rev-parse fallback; a shape check caught it before any gate consumed the record, and re-hashing the worktree file produced the digest the guard accepted.

**See also:** #107 (the egress record that demanded the digest); #105 (measure a class by probing members, never by derivation); #78 (prove landedness from witnesses, not diff metrics).

## 133. update-ref --stdin CASes One Ref with a Single update Line, Never verify Plus update

**Principle:** Family unclassified

**Rule:** a `git update-ref --stdin` transaction that compare-and-swaps one ref expresses the swap as a single `update <ref> <new> <old>` line (the old-value check is built into the update); adding a `verify <ref> <old>` line for the same ref before the update makes git reject the whole transaction as multiple updates to that ref, so the composed CAS never lands. A detached-HEAD swap is the same single `update HEAD <new> <old>` preceded by `option no-deref`.

**Why:** witnessed 2026-10-20 (playbook repo, authorized-restoration landing in `scripts/done_run.sh`): the first composed transaction input paired `verify` and `update` on the same ref and git refused it; the landed form is the single `update` old-value check per ref, probed against attached and detached HEADs.

**See also:** #100 (ref-only landings), #123 (post-landing branch work rebases as a reset).

## 179. The Origins Consult Reads the Disposition-of-Migrated-Items Heading, Not Origins Dispositions

**Principle:** Family unclassified

**Rule:** when a plan must document the disposition of a deleted backlog origin so `scripts/check_plan_origins_closed.py` passes at archive, write the section under the literal heading `## Disposition of migrated backlog items`; a `## Origins dispositions` heading does not satisfy the consult and the gate still refuses.

**Why:** witnessed 2026-10-22 (playbook repo): an execution deleted its covered backlog origin rows outright per a plan's no-archive-copy disposition; the archive-ceremony origins gate classified the deleted row as a missing straggler and refused. Adding the dispositions under the consult's canonical heading (used by six archived precedent plans) resolved it; the literal-heading variant returned False from the consult and still exited 1.

## 180. A Subagent Without Fan-Out Runs the Review Panel Inline and Records the Mechanism

**Principle:** Family unclassified

**Rule:** when an execution runs inside a subagent whose runtime exposes no sub-agent fan-out, the doing-code-review panel runs as sequential fresh-adversarial lens passes over the same delta, and the review record's Metadata carries a Panel mechanism note naming the inline shape and the repo precedent; the run never fabricates worker rows, skips the review, or defers the panel to a later turn.

**Why:** witnessed 2026-10-22 (playbook repo, exec-mode max-3 run): all three ad-hoc landing records carry the same deviation ("panel executed inline; this runtime exposes no sub-agent fan-out"), each validated by the review-staging validator with verdict ready=yes zero blocking; the recorded mechanism is what keeps the records mutually consistent for a later audit.

**See also:** #178 (the same run family), `agents/skills/review-agents/review-panel-selection.md` (the focused-panel recording shape the note borrows).

## 181. A Stale cwd Turns Path Operations into Primary-Tree Edits

**Principle:** Family unclassified

**Rule:** shell tool calls reset cwd to the primary checkout between calls, so every destructive or path-sensitive command (rm, mv, git checkout/restore, absolute-path redirects) must run inside the same call chain that cd's into the run worktree AND verifies `git rev-parse --show-toplevel` first; on a suspected stray write to the primary tree, `git status --porcelain` plus `git checkout -- <path>` recovers, and the run reports the near-miss even when no landing byte was affected.

**Why:** witnessed 2026-10-22 (playbook repo, pick 2 of the max-3 run): the execution subagent twice deleted the covered origin backlog row in the PRIMARY working tree from a stale cwd before landing; both restores succeeded pre-landing and no landed byte was affected, but each incident only surfaced because the subagent happened to re-check `git status`.

**See also:** #43 (re-enter the worktree in every command - this lesson extends it from working-directory hygiene to destructive-operation gating).


## 182. A Receipt Digest Cannot Sit Inside Its Own Preimage; Bind It at the Reviewed Head

**Principle:** Family unclassified

**Rule:** when a landing commit must carry a receipt line containing a content digest (for example the ad-hoc arm's `Ad-hoc-panel-pass: <record path> <digest>`), the digest's preimage is the branch diff at the reviewed head, not the landing commit's own diff: the receipt line is a post-review rider that necessarily changes the bytes, so demanding the digest cover the final landed diff is an unsatisfiable fixed point. Derive and three-way-check the digest (receipt == staging record `Source digest` == re-derived) over the reviewed head's diff, verify the only post-digest delta is the receipt line itself, and route that rider bytes back through the panel as a fresh confirmation pass so no byte lands unreviewed.

**Why:** witnessed twice 2026-10-22 (playbook repo, exec-mode max-3 run): both worktree landings via `commit-tree` squash plus compare-and-swap `update-ref` hit the same shape - a digest computed over the landing diff can never appear inside that diff, so each run bound the digest at the reviewed head (payload bytes), documented the binding in the staging record, and re-entered the receipt insertion through a confirmation panel pass; both validators accepted the record and the three-way equality held at the recorded head.

Re-witnessed and refined 2026-10-27 (playbook repo, exec-mode max-2 run): one landing bound the digest over the content head preceding the receipt and documented the receipt as bookkeeping outside the digest domain, and the focused panel challenged the carve-out as under-documented; the refinement avoids the fixed point entirely for log-embedded receipts - the receipt line the rolling log carries holds no digest at all (the log's standing digest-free receipt grammar), and the `Ad-hoc-panel-pass` digest over the full delta lives only in the landing commit message, where the three-way check (receipt == record `Source digest` == re-derived) holds exactly with no post-digest delta left to enumerate.

Re-witnessed 2026-11-26 (playbook repo, an ad-hoc landing): a pre-landing rebase onto a peer commit changed the base side of the branch diff, so the receipt digest derived at the reviewed head no longer re-derived at the landed head even though the reviewed files stayed byte-identical. Reconcile by tree identity (byte-compare the reviewed files across both heads), never by sha equality, and the reconciliation is derivable only because the staging record pins the reviewed base and head identities beside the digest. Expect the mismatch at the landed head; stop only when the tree-identity check fails too.

**See also:** #99 (the hand-composed landing form this digest shape rides on), #112 (verify the index, not only the worktree, after restore-based reconciliation).

## 183. A Scripted Structural Edit Is Claimed Only After a Tree Check of the Exact Intended Delta

**Principle:** Family unclassified

**Rule:** any script-driven multi-line edit (python `str.replace`, section splice by `str.index` anchors, heredoc splice) that a follow-up claim will narrate (a review fold, a landing, a receipt) must verify the edit landed as intended before the claim: assert the replacement count or compare before/after bytes, anchor `index` calls on strings proven unique in the file (an anchor that occurs earlier splices the wrong region and can duplicate whole blocks), and after any conflict resolution grep the file for leftover conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`) before committing. A `replace` that matches nothing is a silent no-op in every scripting language; the fold claim then over-delivers versus the tree and only an independent re-read catches it.

**Why:** witnessed 2026-10-22 (playbook repo, ad-hoc landing review r2): a fold script's `str.replace` no-op'd on a one-word byte difference ("same stranding class" vs "same defect class") and its `s.index` end-anchor matched a receipt line occurring earlier in the file than the entry being removed, duplicating a 14-line receipt block while leaving the target entry unremoved; the review panel's re-derivation from disk caught both, and the same run later landed a stray conflict-marker line that a post-resolution grep would have caught pre-commit.

**Second witness (2026-11-15, playbook repo, an authoring landing's rider prune):** a BSD sed range-delete over a backlog entry (`/start/,/end/{/end/!d}`) exited 0 and deleted nothing, the entry heading still on the line it occupied before, while a receipt-insert sed over the same file worked, so the range expression was trusted on a sibling command's success; the repair was a deterministic python slice (locate the heading index and the next sibling heading, assert zero receipt lines inside the range, delete the slice) with post-checks that the heading count reached zero and the receipt count exactly one. An anchor-based range operation needs the same post-write count asserts as a replace: exit 0 plus a sibling success proves neither that the range matched nor that it deleted.

**See also:** #74 (treat a zero-count success as unverified until the consulted tree is confirmed - this lesson extends it from read probes to write claims); #69 (derive the match pattern from on-disk names, not citation prose - the read-side sibling).

## 184. An Unquoted `=` Word in zsh Expands and Aborts the Chain Before the Next Command

**Principle:** Family unclassified

**Rule:** in zsh command chains, never emit a bare separator argument whose text begins with `=` (for example `echo ===` or `echo ==-done`): zsh performs `=word` filename expansion (the PATH-command form) on it, fails with `=word not found`, and exits the `&&`-chained call before the subsequent steps (an amend, a gate, a release) run. Use `printf '%s\n' '...'`, quote the argument, or pick a marker without a leading `=`.

**Why:** witnessed 2026-10-22 (playbook repo, ad-hoc landing): a landing chain used `echo ===` as a visual separator between the file fix and the `git commit --amend`, zsh aborted on the expansion, and the amend and all downstream gates silently did not run in that call; the next call then operated on a half-landed state.

**Second witness (2026-10-23, learn turn):** two ad-hoc recon chains lost every step after an unquoted `===label===` echo separator (`zsh: ==WORKTREES=== not found`); with `&&` joins the pre-separator steps still ran, so the symptom reads as missing output rather than a dead call. Quote the marker or pick a leading-dash form.

**Third witness (2026-11-16, maintenance exec turn):** the same `echo ====` separator aborted two more recon chains mid-session (`zsh:3: === not found`) after the agent had already read corpus context this turn; every step after the separator in each compound call was lost. The recurrence is discipline-side, not documentation-side: the rule exists at #184 and #330 with the same shape, so no backlog row is opened; the remedy is to stop emitting `=`-leading separators entirely in this repo's shell calls.

**See also:** #181 (shell tool calls reset cwd between calls - the same class of chain-boundary assumption turning one call's failure into the next call's surprise).

## 201. A Primary-Checkout docs/tmp Session Home Is Sweep-Eligible Mid-Run; Keep the Run's Logs Worktree-Side

**Principle:** Family unclassified

Witnessed 2026-10-23 (done-dirt-regression-valid-correction-path execution): the run's `docs/tmp/execute-plan/<slug>/` home in the PRIMARY checkout, manifest, briefing, implement log, was found deleted twice within an hour while the run was live (unattributed sweeper; peer sessions run tmp sweeps and done closeouts concurrently on this checkout). The execution-claim files were untouched both times; only the execute-plan session home vanished. Rebuild cost: reconstructing logs from in-context records with provenance notes.

Rule: a live execute-plan run must treat the primary-checkout session home as volatile, not durable. Before every write to it, verify the directory still exists and re-create from the run's durable state on absence; keep the authoritative copies (manifest, briefing, implement/review logs) in the RUN WORKTREE's own `docs/tmp/` home, which no peer sweep reaches, and mirror to the primary only as a best-effort boundary record-mirror. Never treat a vanished session log as evidence that the step it recorded did not run, re-derive from the worktree, the commits, and the workers' returns.

Re-witnessed 2026-11-01/02 (done-setup-staging-doc-foreign-arrival-default execution, mirror-side gap): parent-side writers landed the run's briefing and the task review log in the PRIMARY home only while the implement log landed worktree-side, so the next leg's read of the named review log at the worktree home found nothing. On absence at the worktree home, check the primary mirror home before reporting the artifact missing, and copy the bytes back worktree-side to restore the authoritative home.

## 204. Flush Worker Outputs to the Session Home Before Any Context-Compaction Risk

**Principle:** Family unclassified

**Rule:** a review round's worker outputs are durable state, not transcript state: the orchestrator appends each lens verdict (verbatim, with finding blocks) to the session-home round log as it returns, before launching the next worker or doing any other work. A round record is never synthesized from a summary of lost outputs; when outputs are lost anyway, the affected lenses re-run fresh rather than staging reconstructed evidence.

**Why:** witnessed 2026-10-23 (playbook repo, exec run): three of five Phase 3 lens results survived only as condensed in-context summaries after a context compaction, unrecoverable for verbatim staging; the honest remedies cost three full re-runs over the post-fix HEAD. Two compounding gaps: outputs never written to the session home mid-round, and a compaction landing mid-round.

**How to apply:** at review orchestration time, treat "worker returned" as incomplete until its output is on disk in the session home; batch staging document writes only after every contributed output is durably logged. If staging from condensed summaries is ever tempted, re-run instead, reconstructed evidence lines are fabrication-adjacent and fail the record's purpose.

**See also:** #201 (session-home sweep eligibility mid-run; same durability theme on the storage side).

## 220. A Compact H-M Clock Token in a Scheduling Ask Is a Time, Not a Range: Confirm by Echoing the Concrete Clock Time

**Principle:** Family H (interpretation of an operator's compact notation: resolve a shorthand against its most local reading, and confirm by restating the resolved value, never by paraphrasing the shorthand back).

**Trigger:** a scheduling ask whose time token has the shape `H-M` or `HhMM` with an am/pm marker (witnessed: "schedule at 9-17 pm" / "9h17 pm").

**Rule:** read a compact hour-minute token as the single time `H:MM` (with the am/pm marker applied), never as a range or a pair of endpoints. When the resolved time still admits a second reading, ask one confirmation question whose options each name the CONCRETE resolved clock time (for example "21:17"), not a restatement of the shorthand; arming a carrier on an inferred reading is the failure shape.

**Why:** witnessed 2026-10-24/25 (playbook repo, one-shot exec carrier arm): "9-17 pm" was read twice wrongly (first collapsed to a single 21:00 fire, then re-read as an hourly 21:00-16:59 window), each misread patched in place after an operator correction; the intended reading was 21:17. Two avoidable correction rounds; both would have been prevented by echoing "21:17" before the first arm. Applied as prescribed 2026-11-11: two compact `1-33` asks in one scheduling cluster (one per day), each confirmed on the concrete-time question before arming; zero misreads.

## 221. Amend an Armed One-Shot Carrier In Place: the Patch Preserves the Id the Records Already Name

**Principle:** Family D (mutation over recreation for stateful references: when durable records already name a resource id, correct the resource, never replace it).

**Trigger:** correcting a just-armed schedule carrier after an operator correction to its time, window, or payload.

**Rule:** patch the existing carrier's cron expression, title, and payload through the update primitive instead of deleting and recreating it; the automation id stays stable, so the memory note, the scheduler state references, and any receipts naming the old id stay valid across the correction. A delete-and-recreate mints a new id and strands every record that named the old one.

**Why:** witnessed 2026-10-24 (playbook repo, exec carrier automation-d04dd5bc corrected twice in place, from a single 21:00 one-shot to an hourly window and back to a 21:17 one-shot): each update primitive call changed cron, title, prompt, and recurrence in one step while preserving the id, so the one memory note tracked the carrier across both corrections with only its time line refreshed.

## 241. Plan-file checkbox writes can silently vanish before the boundary commit

**Principle:** Family unclassified

**Rule:** a plan-file edit made inside a boundary shell call (checkbox marking, marker refresh, manifest append) is not done until the commit proves it: after `git add`, check `git diff --cached --stat` names the plan file, commit, then re-verify with `git show --stat HEAD` and `grep -c '\- \[ \]' <plan>` (expect the unchecked count to drop). If the plan file is missing from the staged set or the count did not drop, re-apply the edit as its own verified commit before any later phase reads the boxes; never batch the re-mark into a later commit and never trust the earlier write.

**Why:** witnessed three times in one execution run 2026-10-26 (playbook repo, plan `landing-subject-grammar-end-to-end`): python checkbox edits printed success inside the boundary call, but the boundary commits carried only the code files, the worktree read clean at HEAD, and a Phase 3 review lens later found all 22 boxes unchecked. Cause unresolved (suspect: a plan-protection hook or a racing peer process reverting unstaged plan bytes mid-call); the cheap per-boundary verification above catches the loss at the boundary where the rewrite is one command.

## 258. A Scripted Section Splice With a Start Index Past Its End Index Silently Duplicates the Span Between Them

**Rule:** when a script rewrites a document by splicing (`text[:start] + segment + text[end:]`), an `end` index resolved independently of `start` can land before `start` (the end anchor matching an earlier occurrence), and the splice then silently duplicates everything between the two anchors instead of failing. Derive the end anchor by searching AFTER the start index (`text.index(anchor, start)`), assert `end > start` before splicing, and verify section-heading counts (or file size sanity) after any scripted structural edit before committing it. Witness: the 2026-10-27 ad-hoc-worktree-lifecycle-owner-gap exec run, where `t.index('## Assumptions')` matched an earlier section than `t.index('### Task 3:')` and the unchecked-box-marking splice doubled ~8KB of plan body; the corruption rode a boundary commit and was caught only by the Phase 3 adversarial panel.

**Principle:** Family unclassified

## 276. A Per-Form Fixture Loop Accumulating History Pins Only Its First Form

**Principle:** Family unclassified

**Trigger:** writing one subTest (or loop iteration) per recognized form where each iteration commits its witness into one shared per-method scratch fixture and the code under test scans the whole fixture history.

**Rule:** rewind the fixture to the pre-loop base at the top of every iteration (`git reset --hard <base>` in a scratch repo, or build a fresh fixture per form), so each iteration's history carries only its own witness; then prove the pins discriminate by mutating the subject away from one non-first form and expecting that form's pin to fail - a green suite under that mutation means the loop is order-masked and pins nothing past the first form.

**Why:** witnessed 2026-10-27 (playbook repo, ad-hoc landing): a per-prefix subTest loop committed each form's landing subject into the one scratch repo its setUp created while the sweep's landedness matcher scans the whole branch, so every later subTest was satisfied by the first form's commit; two panel workers independently verified that dropping any non-first prefix from the matcher left the suite green. The fold added the per-iteration reset, and the confirm round re-verified discrimination with a negative control (deleting the reset line returned the subtests to green).

## 279. Re-Derive a Plan's Authoring-Time Measured Set at Execution; the Count Is a Floor, Not the Batch

**Principle:** Family unclassified

A plan that bounds its work by a measurement taken at authoring time ("the 21 em-dash hits") is naming a set that rots: the live corpus kept changing between authoring and execution, and the execution-time re-measure found 585 hits where the plan said 21. Treat the recorded count as evidence the class of defect exists, never as the batch to fix: re-run the measurement at execution start, fix the current set inside the plan's declared path scope, and capture the delta (measured-then vs measured-now, plus any residue outside the declared scope) as a durable backlog row instead of silently widening or silently ignoring it. **See also:** #7 (re-derive the plan's edit inventory from live bytes at execution start); this lesson adds the count-as-floor framing, the shrink-vs-grow direction, and the residue-outside-declared-scope capture that #7 does not name.

**Why:** witnessed 2026-10-27 (this repo, plan `2026-10-04-maintenance-doc-hygiene-review.md` Task 1): the vendored agterm skill alone had grown 477 new em-dashes after the plan's measure; an executor that fixed exactly 21 would have passed its own checkbox while leaving the done-when (zero live-corpus hits) permanently unreachable.

## 286. A Subagent Inactivity Timeout Is Not a Termination Proof; Verify Liveness From Disk Before Relaunch

**Principle:** Family H verify-before-relaunch. **Shape trigger:** a host harness reports a subagent "inactive for Nms" (or similar timeout error) mid-task.

A harness inactivity signal is not evidence the worker stopped: the witnessed run kept editing its owned files for roughly forty minutes after the timeout was reported, then went quiet without ever writing its required session log. Before relaunching a timed-out worker or taking over inline, verify termination from disk: re-stat the task's owned paths across a stability window (no mtime movement), check for the session log the worker was required to write before returning, and confirm the run branch tip is unchanged. Only a stable window with no log and no tip movement counts as verified terminal. Record the observed state as the relaunch's pre-restart record (branch tip, in-flight paths, lost-evidence inventory such as RED-pass evidence that died with the worker) so the resume verifies against disk instead of conversation memory, and reconstruct lost discipline evidence in a scratch copy rather than stashing or resetting the real worktree.

**See also:** #342 (errored subagent hand-back as liveness-unknown, subsuming usage-limit, timeout, and stream-failure errors); the execute-plan timeout and recovery rules; the Worktree-first standard's Live-session discovery ladder. Re-witnessed 2026-10-31 (playbook repo, exec run): after two workers stalled at the inactivity wall in one task batch, the resume was addressed to the wrong stalled worker's agent id (the earlier task's, not the current one's), burning roughly half an hour of dispatch on a resume that could not advance the stalled task - liveness verification and address verification are separate checks, and the resume must be sent to the agent id that owns the stalled task. Re-witnessed 2026-11-05 (exec run, quota-wall variant): a host usage-limit error surfaced at the parent's next tool call, and the parent drafted the relaunch record assuming the launch died before starting; disk showed the worker had run for a substantial span and died mid-task with its implementation edits and RED evidence already on the branch - a host error message names a limit, never the worker's progress, so the pre-restart record must be derived from disk state (diff stats, fixture logs, mtime) and never from the error's apparent timing. The corrected record's adopt-and-verify relaunch recovered the run without re-paying the work.

## 287. The Archive-Egress Evidence Leg Reads the Resolving Checkout's Reviews Home; Mirror the Exec Receipt Into the Run Worktree Before the Retry

**Principle:** Family H gates read the checkout they resolve, not the session's memory of where records live. **Shape trigger:** a landing routed through `scripts/land_squash.sh` whose evidence-consuming check refuses with a missing-record message naming a reviews-home path while the named record verifiably exists in the other checkout's reviews home.

The evidence-consuming checks around a landing (the plan-readiness cert's reviews-home resolution, the staging validator, the review-artifact transfer verification) read `.ai-playbook/reviews/` inside the checkout they run from, and a worktree-completed run's records may sit in the other checkout's home while the retry runs from the placement root or the worktree. When a landing attempt or its retry reads an empty home, mirror the exec receipt and any cited review record byte-identically into the home of the checkout the check runs from before the retry. A refusal that survives a receipt re-derivation from the other home is this exact shape, never a missing record: re-check which home the resolving checkout holds before editing the receipt.

**Why:** the dated witness narratives (2026-10-27 through 2026-11-03) moved to docs/history/lessons-narratives.md Lesson #287 (mirror-the-record witnesses). Kept arm statement: "verify the demanded digest is actually present (`grep -c <digest> <record>` in both homes) before retrying the landing, and note the evidence-satisfied ack becomes an unused-ack refusal (the ack is an alternative exit, not an additive leg)".

**See also:** the Worktree-first standard's Transfer-in mirror-skip paragraph; the resolve-at-use digest rule.

## 288. A Baseline-Relative Closeout Migrate Reports a Stale-Baseline Strand as a Clean Zero

**Principle:** Family H a success-shaped empty result is distinguishable from a correct empty result only if the tool itself says which one happened; otherwise the reader supplies the optimistic reading. **Shape trigger:** a closeout migrate leg that copies "new or modified versus a baseline" reports `Migrated 0` while the run's owned paths visibly hold records.

**Rule:** when a baseline-relative closeout migrate completes with zero migrated entries, re-derive the zero against the run's own records before teardown: compare the run worktree's owned paths against the primary checkout directly and check the baseline capture's timestamp against the newest owned-path mtime. A baseline captured after the run's edits (the common shape: capture at closeout start, edits from the implement and review phases before it) diffs empty by construction, and the carry must then be done as a manual worktree-versus-primary delta; a shared telemetry ledger in both trees is append-merged, never replaced, or the primary's live rows are truncated. Never treat the clean `Migrated 0` line itself as the carry proof.

**Why:** witnessed 2026-10-28 (playbook repo, an execution closeout): the baseline-relative migrate reported `Migrated 0` for a run holding 35 run-era records and 221 scratch files; the records were recovered by a direct delta carry with an append-merge of the shared invocation ledger, and the silent-zero gap is tracked with a warning-only report arm in docs/history/backlog/2026-10-28-closeout-migrate-zero-delta-silence.md (entry closeout-migrate-zero-delta-silence in docs/history/backlog/EXEC-PROMPTS.md). Second witness 2026-10-31 (a resumed dead run's closeout): after a session-dir sweep ate the baseline and a late recapture was made mid-closeout, the re-run migrate's adjudication skipped the run's review records entirely (the fresh capture postdated them, so the empty diff read as already-carried); the carry was completed as a manual scoped copy of the skipped records into the staging set with digest verification of each copied file against its worktree original, and the manual-delta remedy extends to per-record copying, not just whole-tree deltas.

**See also:** the Worktree-first standard's closeout migration paragraphs; the same-run mirror replacement landing's receipt-gated transfer.

## 316. Bash case patterns match slash-bearing tails

**Principle:** Family unclassified

**Source:** release privacy diagnostics execution 2026-10-30 (worktree 2026-10-26-release-privacy-diag, commit 4974e1318).

In bash, a `case` glob like `"$root"/release-draft.*` matches paths with slashes in the `*` tail - case patterns treat `/` as an ordinary character, unlike pathname globbing. A guard `case $p in "$root"/name.*) [ -f "$p" ] && delete;; esac` therefore admits files NESTED inside a `name.*` directory. When a guard means "directly under", add an explicit dirname equality check beside the glob; and write the selftest for the nested case, not only outside-root and nonmatching names.

## 319. Re-Derive a Sweep/Retention Refusal Before Blaming the Predicate; the Baseline May Be in the Wrong Checkout

**Principle:** Family unclassified

**Trigger:** a worktree-migration leg refuses `closeout-baseline.json: baseline file not found` right after the landing sweep's docs-tmp-sweep reported the session dir removed as `(plan archived)`.

**Rule:** before filing a mechanism gap, re-derive both sides from disk: the sweep's retained proof-family list (`PLAN_SLUG_PROOF_FILES` in scripts/done_sweep_gates_lib.py: closeout-baseline.json, closeout-baseline-skip.json, closeout-migration.json) and the actual contents of the session dir the sweep removed. When the worktree session dir genuinely holds no baseline, the refusal is a placement defect, not a sweep defect: a Phase 0 capture executed after a shell cwd reset silently lands the baseline in the primary checkout while the run lives in an ad-hoc worktree. Remedy shape: the capture output names its placement, the migration refusal's remedy clause points at the primary checkout's same-slug session dir, and a late recapture is recorded as a deviation, never silent.

**Why:** witnessed 2026-10-30 (playbook repo, exec pick 1 closeout, landing 0a3c1ee34): the first write of this lesson blamed the retained-family list; archaeology for the follow-up backlog row showed the list already retained the baseline pair and the sweep kept its contract, so this lesson replaced its own wrong mechanism the same session.

**See also:** #43 (worktree cwd resets between shell calls), #317 (egress the migration manifest before worktree removal).

## 323. execution_claim take Creates Its Own Worktree; Never Pre-Create It

**Principle:** Family unclassified

**Rule:** for an execute-plan run's claim (`scripts/execution_claim.sh take ... --worktree-parent ...`), let the gateway create the worktree and branch atomically. Pre-creating the worktree or branch with `git worktree add` first makes `take` refuse ("branch is held by an existing worktree"), and the remedy is a destructive bounded cleanup (`git worktree remove --force` + `git branch -D`) before re-taking.

**Why:** witnessed 2026-10-31 (machinery-witness-ref-validation execution): the run pre-created the worktree per the branch-naming convention, take refused, and the invocation's freshly written claim had to be cleaned up by the gateway itself before the retry.

**See also:** #321 (deriving validator-gated artifacts from the owner's scaffold rather than hand-provisioning).

**Superseded (2026-12-02):** `scripts/execution_claim.sh` was deleted by the 2026-11-22 no-shared-files model; the live contract is `docs/history/feature-notes/2026-11-22-simple-concurrency-model.md` (branch name is the claim).

## 324. A Second-Truncation Timing Test Needs a Crossed-Second Boundary to Discriminate

**Principle:** Family unclassified

A timing-order test whose two sides are truncated to whole seconds (`timespec="seconds"`, floored) and whose marked operation is sub-second cannot discriminate: a capture recorded AFTER the walk truncates to the same second as one recorded before, so `assertLessEqual(captured, mark)` passes for both the correct and the regressed order (witnessed 2026-10-31, closeout-migrate-zero-delta-silence run: the mutation check moved `captured_at` after the walk and the test passed 10/10). Fix: make the marked walk deterministically cross a second boundary (`time.sleep(1.1)` after the mark) or drive the module clock through a seam. General rule: when an assertion compares truncated readings, prove the regression class truncates to a strictly different bucket before trusting the test; verify with a scratch-copy mutation, not reasoning alone.

## 325. Producer Findings JSON: Split Workers and Drop Out-of-Scope Residuals Before Staging

**Principle:** Family unclassified

**Trigger:** building the findings JSON for `scripts/produce_exec_review_record.py` when the round's findings mix fixed, backlogged, and out-of-scope items across severities.

**Rule:** the per-worker non-blocking Low budget (max 2) keys on each finding's `workers` field, which defaults to one worker - attribute findings across the declared panel worker names explicitly, or Lows that belong to different lenses pile onto the default worker and the validator refuses the pair. Findings that are real but outside the reviewed plan's scope are not staged findings: give them `status: dropped` with `dropped_reason: out-of-scope` and a note pointing at the backlog row that records them, because a staged set yields sidecar verdict `no` and the certification round needs the empty set. Also note the two producer enums that refuse late: `triage` is one of pending/deferred/done/dropped/fixed (never prose), and the plan operand must byte-match the JSON's `plan` value.

**Why:** witnessed 2026-10-31 (execute-plan claim-procedure-pointer run): four refusal cycles (budget exceed on the default worker, unknown `overflow` key, triage prose, plan-path mismatch after archive) before the pair validated; splitting `workers` and dropping the out-of-scope set cleared it in one draft. Second witness 2026-11-02 (playbook repo, an exec run's Phase 3 pair): the same cycles repeated, plus `severity` must be capitalized (`Medium`, not `medium`) - a third producer enum refusing late; the per-worker Low cap has no producer-side overflow valve, so related Lows must be bundled into one finding (with an explicit `workers` list) before producing.

**See also:** the artifact-slug rule (L3346 block, "pass --artifact-slug") (the same producer's slug and verdict shapes).

## 334. Force Base-10 on Zero-Padded Version Components in Bash Arithmetic

**Principle:** Family unclassified

`$(( ))` treats a leading-zero component as octal, so a zero-padded version component like `08` makes the arithmetic expression fail (or silently misbehave), and an unguarded `if (( ... ))` then falls through as false instead of comparing versions. Prefix every parsed version component with `10#` (`10#${BASH_REMATCH[1]} * 100 + 10#${BASH_REMATCH[2]}`) before arithmetic.

**Why:** witnessed 2026-10-31 (playbook repo, execute-plan r1 intermediate review over the docs-branch runner preflight): the new below-floor check computed `major*100+minor` from regex groups, and the reviewer proved a stub `Python 3.08` tripped the octal error, degrading to the old raw `tomllib` failure instead of the preflight diagnostic. Real CPython never zero-pads, so no test or run caught it - only the adversarial review did.

**See also:** #307 family (adversarial review catching unreachable-input defects); keep the guard when hand-parsing any dotted version in bash.

## 335. Author a Validator-Valid Review Pair From a Passing Twin, Never From Memory

**Principle:** Family unclassified

The review-staging validator's date-conditioned required fields accumulate per date fence (freshness Metadata lines, `Coverage:`, mint pair, `extensions.convergence.self_heal_attempt`, sidecar `record_kind`/`review_mode`/`risk_signals`/`coverage`/`triage_outcomes`), and hand-recalling the set produces a predictable iterate-on-ERROR loop. Draft from the validator's `--scaffold`, then merge the extended sidecar fields from the newest passing pair of the same record family, and mint the run identity with `review_usage_capture.py mint` - the started-at key is `minted_at_ms`, not `review_started_at_ms`, and sidecar top-level keys outside the closed set are rejected (mint fields belong in `extensions`, and the two Metadata lines must carry the mint values verbatim).

**Why:** witnessed 2026-10-31 (playbook repo, execute-plan run): the archive-egress exec completion record took six validator round-trips to green because each fence surfaced one more missing field; the repair that stuck was copying a passing plan-review sidecar's extended fields and re-minting. Markdown/sidecar disagreement on `Last fix commit` (`none` vs a real sha) is its own named gate - keep the two surfaces byte-agreeing. Second witness 2026-10-31 (corrections-chain-recursion-refusal-and-pins r1, hand-authored without the scaffold): fifteen round-trips surfaced the same field ladder plus three silent-parse traps - metadata bullets parse only in bold form (`- **Pattern**:`; a plain `- Pattern:` reads as absent), sidecar finding ids are ints ordered by severity then id, and unattributed non-blocking Lows share one unnamed budget bucket that overflows into the sidecar `overflow` array with a Markdown Overflow manifest twin. Third witness 2026-11-02 (playbook repo, exec resume carrier run, two ad-hoc pick records): the sidecar `panel` array was omitted three separate times (the validator names it: `counts.workers_launched` does not match panel launches), the closed v1 pattern-owner set rejected `premortem#` and `concurrency#` prefixes (remap into the valid owner set), `#### F<N>.` heading prefixes are required (a `G` prefix reads as absent), and a Medium block under the `### Low` heading fails section placement.

Fourth witness 2026-11-16 (playbook repo, plan-review delta round r2 over a fold): the delta round's fresh mint run_id written into the sidecar `extensions.convergence.self_heal_attempt` fails the staging validator's chain check (run_id cannot change after r1 in the same artifact chain); the fresh mint pair belongs in the round's Markdown Metadata lines only, while the sidecar carries r1's chain state verbatim. **See also:** #333 (deep-copy shared structures when authoring the next round's sidecar - this lesson is the record-family authoring sibling), #35 (lock exports die at the tool-call boundary - re-witnessed by the same run's landing), #30 (owner).

**Disposition (orphan sweep 2026-11-15):** corpus-internal only by the audit, but its See-also family (#333, #35) is the consult-at-need wiring; no owning-surface citation because the mint-recipe home (review-staging) names the producer directly, not this lesson.

## 336. Price a Byte-Balance Criterion Against the Mandated Contract at Authoring Time

**Principle:** Family F (verification before commitment) - a plan whose done-when demands zero
net byte growth for a file while also mandating new contract content must be priced at authoring
time, not trusted to consolidation.

Shape trigger: a plan task pairs an additive contract change with a byte-neutrality criterion on
the same file.

Rule: before the plan leaves authoring, estimate the mandated addition's irreducible byte cost
(command literals, row enumerations, the contract's named members) against the demonstrably
removable redundant prose in the destination text. If the addition exceeds what consolidation
can free, scope the criterion in the plan itself (for example "no growth beyond the mandated
contract") or record the expected residual as a plan assumption. Discovering the infeasibility
at execution forces a choice between breaking the done-when and deleting carried-forward
operative behavior - and the executor should always take the second horn (record the honest
residual) rather than compress semantics to hit a number.

**See also:** #384 (compression-under-caps churn - the same byte-budget pressure family), #581.

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #384 (the compression-under-caps sibling, same byte-budget pressure family); no owning-surface citation because the byte-budget gate owns the enforcement.
## 337. Derive Consumer-Side Test Fixtures From the Producer's Actual Write Path

**Principle:** Family H (verification before commitment) - a green suite proves only the
fixture shape it feeds, so hand-shaped fixtures must be derived from the producer, not from
the consumer's convenience.

Shape trigger: new consumer code that validates or binds records another component writes
(manifests, receipts, claim files, provisioned state).

Rule: before writing the consumer's tests, read the producer's actual write path (its writer
function, contract docstring, dispatch/cwd resolution) and mirror that exact shape - field
forms (digest vs raw path), storage location (which side of a worktree split), and the
provisioning side effects that precede the consumer's run (transfer-in copies, ignored-path
state). Witnessed twice in one task (2026-10-31, plan-authoring-stand-down-before-charter
Task 1): the manifest matcher passed 16 green tests against a legacy raw-path, primary-side
manifest shape no current producer writes (the real producer records a digest and resolves
its session dir from the dispatching worktree), and the zero-owned staging scan passed
against a provisioning shape that omitted the mandated transfer-in mirror copies. Both
defects were dead-on-arrival on the normal path despite a fully green suite; both were
caught only by adversarial review probes, not by the tests. When the producer is a script,
run it once in the fixture setup and assert against its real output instead of hand-writing
payloads.

Witness: 2026-10-31 (playbook repo, landing-diagnostic-own-plan-target exec run): the identity
binding plus outcome matrix added ~2100 irreducible bytes; narrative consolidation freed ~750;
the residual +1356 was recorded in the exec review and the implementation commit message.

**See also:** the skill-text anti-growth rules in the repository AGENTS.md (pay-for-growth
discipline; its review-time pricing is this lesson's authoring-time analogue).

## 342. Treat an Errored Subagent Hand-Back as Liveness-Unknown, Never as Termination

**Principle:** Family H (verification before commitment) applied to delegation: a harness-side
error message is not a worker-termination proof.

**Trigger:** any dispatch whose result arrives as a host error (usage limit, timeout, stream
failure) rather than a worker return.

**Rule:** an errored hand-back verifies nothing about the worker's process state: the error may
have killed only result delivery while the worker keeps executing host-side. Treat the worker
as liveness-unknown and re-observe it (disk writes, log mtimes, branch state) before any
duplicate dispatch, state mutation, or parallel resumption of its task; the Live-session
discovery ladder's re-observe-before-edit rule applies with full force here.

**Why:** witnessed 2026-10-31 (plan-authoring-stand-down-before-charter run): a fix worker's
hand-back arrived as a usage-limit error, the parent recorded a usage-wall pause and armed a
timed resume, then a later in-session dispatch ran the same fix round in parallel - while the
"dead" worker had kept working, applied all fixes, committed the task, and landed the entire
plan. The two-owner race produced rewritten history on the run branch and only luck kept the
landings identical; lesson #339 records the carrier side of the same incident, and #340 the
findings-record side, but neither captures the root: an errored hand-back is not a death
certificate.

**See also:** #286 (inactivity timeout is not a termination proof; disk-verification recipe across mtime stability window, session log, and branch tip). Re-witnessed 2026-12-03 (playbook repo, an exec run's implement worker stopped by the account usage wall mid-task): the host's failed status plus disk quiescence (frozen log, half-landed hunks, one file untouched) verified real termination, and the sanctioned resume was the same worker messaged in-session with its context intact, the remaining scope spelled out, and an explicit warning that its own recorded gate results predated its edits; no duplicate dispatch, no race, and the worker reconciled its partial hunks before continuing.

## 343. Grep Sibling Suites for Byte-Pinned Output Before Changing a Command's Output Format

**Principle:** Family H (verification before commitment) applied to output contracts: a summary
line is an interface, and some of its consumers are byte-exact test pins living outside the
changed file's declared scope.

**Trigger:** any edit that changes a script's stdout/stderr wording, order, or trailing format.

**Rule:** before committing an output-format change, grep the whole `scripts/` test corpus for
the exact output literal (and its stable prefix), not only the plan's declared `Files:` and
validation commands; a pin in an unrelated sibling suite (for example `_FINALIZE_SCAN_TAIL` in
`scripts/test_invocation_telemetry.py` pinning `done_run.sh` finalize output) fails after the
landing even when every declared validation command is green. When a pin must move, re-baseline
it fixture-stably (mask environment-varying spans the way the suite's normalizer already does),
name the re-baseline in the commit message, and add the pinned-file to the run's scope record.

**Why:** witnessed 2026-11-01 (done-finalize-missing-record-scan run): appending
` corpus_root=...` to the scan summary passed all three declared validation commands and the
full 195-test wrapper suite, yet broke 5 exact-equality tests in the telemetry suite; only the
Step 1.2b intermediate review caught it, because the pinned file was outside the plan's scope
and validation set. See also #341 (verify the diff surface after delegated reviewers).


## 344. Retry a Blocked Teardown After a Wait Before Parking; Complete It While Persisting the Disposition

**Principle:** Family D (verification before commitment) applied to closeout stands-down: "refused" is not yet "unresolvable".

**Trigger:** a closeout, teardown, or accounting gate (gate-removal, residue sweep, foreign-dirt ladder) refuses and the tempting next move is to park the worktree/branch for the operator.

**Rule:** before parking a blocked teardown: (1) wait and re-run the refusing gate, rule out transient causes and confirm the blocker is not an active peer; (2) when the refusal provably cites inactive material (a completed foreign run's gitignored scratch, a destination drained by the sanctioned sweep lifecycle, a source worktree already gone), find a way to complete the teardown anyway and persist the change durably, for example, prune the stale rows from the gitignored migration manifest, never by editing or bypassing the gate; (3) the durable disposition of record is a backlog row (or the covering log entry, cluster-joined, when an investigation already covers the defect class), not only the scratch-record note.

**Why:** witnessed 2026-10-31 (exec carrier run session-status-facts-parse-shape-gap): the session parked a landed branch plus worktree on a gate-removal refusal citing a foreign gate report pruned from primary; the operator corrected that a wait-and-retry plus a persisted-completion route existed, and the teardown then passed (branch exact-tree-accounted, worktree and ref removed at the proven OID) with the second-witness row `docs/history/backlog/2026-10-31-gate-removal-shared-slug-second-witness.md` as the record. Complements #213 (re-derive a parked run's disposition from live state): #213 governs discharging a parked resume; this lesson moves the boundary earlier, verify liveness of the blocker before the park is created at all.

## 346. Draft Structured Records From the Validator's Scaffold Mode, Never From an Exemplar Copy

**Principle:** Family H (tool-bounded artifact authoring).

**Why:** witnessed 2026-11-01 (playbook repo, the 10:49 author carrier's plan-review staging pair for docs-tmp-retention-redesign): the r1 record pair was composed by copying a recent passing exemplar, and the hard validator refused it six times over closed vocabularies the exemplar happened to satisfy by construction - the `blast_radius` enum (global|multi-service|single-service|local), the kebab-case risk-signal tag set, the attempt-ledger's ISO-string timestamps and per-worker attempt numbers, and the soften-watchlist row-parity table shape. The owning skill's recipe states the rule verbatim ("draft every staging pair from the validator's generated scaffold instead of from memory: run the optional scaffold mode, fill every placeholder, keep the generated structural shapes") and the scaffold prints every one of those shapes; the six refusals were all re-derivable from the scaffold's first output.

**Rule:** when a skill ships a generator, scaffold, or selector for a record's structural shape, run it first and compose into its output; an exemplar copy teaches voice, not schema, and every closed vocabulary the validator enforces must come from the generator (or the validator itself) rather than from a specimen that predates the current descriptor.

**See also:** lesson 187 (the same run's chain-shape failures - both arms of one discipline: verify what you emitted, generate what you must emit), #30 (owner).

## 347. An Actionability Probe Traces the Expectation Chain, Not a String-Presence Grep

**Principle:** Family H (selection-time verification depth).

**Why:** witnessed 2026-11-01 (playbook repo, the 10:49 author carrier's first authoring pick): the pre-provision actionability probe for the gate-removal-drained-destination entry grepped for the refusal arm's string, found it live at HEAD, and proceeded to provision claim, freeze, and worktree; the full-depth probe run later inside authoring read the classification logic the arm had grown (the trio landing's swept-artifact demotion), found the origin's Expected disjunction already satisfied and the row's first consumer disposed, and the run stood down post-provision - the provisioning churn (worktree, done setup, freeze commit, close-as-covered commits) existed only because the probe verified a literal instead of the expectation chain. The deeper probe is cheap: the item's Expected section names the surfaces; reading those surfaces and the commits that touched them settles every expectation in minutes.

**Rule:** before provisioning work for an item whose satisfaction is the open question, evaluate every expectation the item states against current source - the named surfaces, the commits that touched them since the item was written, and each disjunctive route - rather than confirming one symptom string still exists; a symptom can persist while the item is already served (and a symptom can vanish while the item is not).

**See also:** lesson 345 (a mutating command is never a throwaway probe - the same verification-first posture on the execution side).

## 348. Repo-Local Scripts Run Without `python3 -I`

**Principle:** Family H (invocation-form verification; stack-canonical rule).

**Why:** witnessed 2026-11-01 (playbook repo, the 10:20 auth carrier's scheduler turn): a runtime script was invoked under `python3 -I` and died at import with `ModuleNotFoundError` on its sibling module before any of its own code ran; re-running without `-I` worked unchanged in the same shell. `-I` strips the script's own directory from `sys.path`, which is the load mechanism for flat sibling-import layouts.

**Rule:** apply `-I` only when executing untrusted content; run the repository's own trusted scripts with plain `python3`. Full rule: `projects/.ai-playbook/python_guidelines.md` #40.

## 349. A Recurring Report-Only Finding Owes an Owning Row, Not Another Recording

**Principle:** Family G (feedback-loop posture: the recording surface owes the routing, not just the record).

**Why:** witnessed 2026-11-01 (playbook repo, the 11:00 auth carrier's scheduler turn): the consultative prune-audit has held standing REMOVED-WITHOUT-WITNESS flags since the receipt convention landed (2026-10-28), twenty-three flags in three subclasses (covered-row deletions with no receipt on any surface, a ledger rewrite that ate sixteen prior receipt lines in one commit, and one receipt written but not resolving at its removal commit), yet consecutive survey turns each recorded only the subsets they happened to run, report-only, and no backlog row owned the class, so nothing routed the flags to repair and every turn re-paid the derivation.

**Rule:** when a report-only arm's finding class survives into a second run's output, the same turn files or extends the owning backlog row (full witness set, subclass split, and the named triage question); a report-only posture defers the fix, never the record's ownership, and a survey that re-records an unowned finding is spending the turn to preserve noise.

**See also:** lesson 44 (the receipt grammar the flagged removals skipped), lesson 62 (re-derive the flag grammar at invocation), lesson 171 (the audit base derivation), lesson 347 (verify the expectation chain, the same depth-over-literal posture on the provisioning side).

## 350. Land a Descendant Branch onto a Dirt-Carrying Primary by Ref Plumbing, Then Reconcile the Peer's Working Copy

**Principle:** Family E (shared-state non-interference; landing mechanics).

**Why:** witnessed 2026-10-31/11-01 (playbook repo, the 22:58 exec carrier's ad-hoc run): main held a live peer's uncommitted residue (staged row deletions plus an unstaged prune of the shared exec-records queue file) that overlapped a path the run's own landing touched, so a working-tree merge would have refused or folded foreign hunks into the landing commit. The run instead fast-forwarded the main ref to its own descendant tip with update-ref (no working-tree write), then repaired only the landing's own paths back to HEAD (targeted `git reset -q --` and `git checkout HEAD --`), leaving every foreign staged and unstaged entry byte-identical. A follow-up check caught the second-order hazard: the peer's working copy of the shared queue file still carried the run's two consumed entry sections, so the peer's pending commit would have resurrected landed-and-pruned entries; the run surgically removed exactly those sections from the working copy, re-verified the peer's unstaged diff equaled its own prune, and left the rest untouched.

**Rule:** when the primary checkout carries foreign uncommitted changes, land an own-descendant branch by ref plumbing (update-ref fast-forward plus targeted index and worktree repair of only the landing's paths), never a working-tree merge; after the ref move, re-derive the foreign working copy of any shared file the landing also touched and reconcile it to HEAD plus the peer's own delta, so the peer's pending commit cannot resurrect consumed state. Never stage, revert, or commit a foreign hunk.

## 361. A Scripted Whole-File Transform Verifies Its Anchor Matches Before Writing

**Principle:** Family unclassified

A checkbox-marking edit run as a python `str.partition` transform silently corrupted a plan file: the anchor substring failed to match (unstable on-disk state), `partition` returned empties, and the script still wrote `head + separators` over the file, truncating the Tasks section. `str.partition` never signals a missed match, so a whole-file rewrite built from partitioned parts must abort when any expected anchor is absent or any replacement count is zero, and the written result must be re-grepped for its expected markers before the step reports success. Prefer one deliberate file edit per checkbox over a scripted sweep; a scripted sweep that finds nothing to change must fail loudly, not pass through. (Witness: gate-removal-inherited-manifest-rows Task 1 checkbox marking, 2026-11-01, restored from HEAD.)

**Extension (2026-11-02 witness, an authoring run's plan-review fold script):** the count guard has an upper bound too: a global str.replace whose anchor also matched an unintended second location duplicated a companion checklist item (under the wrong sibling task's span name) into another task's body; a post-write grep caught it. A replacement that must land exactly once verifies its count equals the expected count, not merely nonzero, and a fold output is re-grepped for the inserted marker AND for the sibling spans it must not leak into before the step reports success.

## 367. A Stand-Down on Same-Runtime Stale-Claim Strands Starves the Queue; Adopt or Remove First

**Principle:** Family unclassified

When every open plan's execution claim is stale but the owning sessions are
from the same runtime (the claims' session/runtime_id lines identify them),
the strands are adoptable work, not foreign work: check each strand's owning
session and worktree state, resume the run (take over the worktree, rebase,
continue execution), or remove it as leftover, and file backlog rows for
what cannot be adopted this turn. Only genuinely foreign or unknown-runtime
strands park untouchable. Standing down on them 0/N starves the plan queue
while dead worktrees accumulate, and peer sessions may land the strands
during the park anyway.

**Why:** witnessed 2026-11-02 (playbook repo): two exec carriers stood down
0/1 citing "all open plans same-target-held by peer pre-review strands";
the operator corrected the reading, and the same survey showed two of the
four strands had already been landed by peers while the third was fully
executed (23/23 tasks) and adoptable; the adopted strand landed the same
turn (137c50ebd). The correction's durable home is the operator feedback
memory; this lesson is the corpus witness.

## 368. A Posture Knob Shared by N Destructive Arms Needs the Off Pin on Every Arm

**Principle:** Family unclassified

**Rule:** when one posture knob gates several destructive arms, the posture
matrix (on / report-only / off, at minimum off vs the default) is pinned per
arm, never once for the family: one arm's off pin proves nothing about its
siblings, and a fall-through where `off` behaves like `on` is exactly the
shape a single-arm matrix hides. Every new destructive arm inherits a
posture-pin checklist item in its own fixture set, and a review panel over
such a knob probes the off posture empirically (a real fixture invocation
per arm), not by reading one arm's branch.

**Why:** witnessed 2026-11-02 (playbook repo, the docs/tmp drain-arms run):
the docs_tmp_drain_arms knob landed with off honored in arm 1 only; arms 2
(dead-root marker drain) and 3 (proof-family drain) tested only the
report-only branch and fell through to quarantine-and-discard with the knob
at off. The full suite was green - only arm 1 had an off fixture - and
three r1 panel workers independently probe-verified the deletion (a
pre-window foreign marker and a whole terminal proof-family session
vanished with the knob off) before the fold gated both spans and added the
missing pins. The miss cost a blocking High finding and a fold round on a
surface whose entire safety story is that knob.

## 369. Sync the Vendored Skill Twin In the Landing Change, Never Mid-Run Before It

**Principle:** Family unclassified

**Rule:** a same-change vendored-twin sync (repo skill file -> the runtime
skills home) happens in or after the change's own landing commit, never
mid-run while the bytes are unlanded (the twin sync real-path duty in
plans/task-design owns the per-class timing and keeps the sanctioned
mid-run write for a real-copy twin and for a link resolving outside every
repository and run worktree): peer sessions run vendored syncs that
mirror the runtime home back into the primary checkout, so a mid-run twin
write lands the unlanded bytes into the primary working tree as modified
dirt that reads as foreign. When such dirt appears, compare digests against
the branch's copy before misreading it as foreign: byte-identical dirt
resolves itself at the landing (the landing makes it zero-delta).
Under the twin-sync retirement, for work authored after the duty landed
(2026-12-05), that disposition no longer holds: the landing's dirty-path
refusal governs byte-identical primary dirt too; pre-duty plans adjudicate
per lesson 530's preserved history, which owns that era's adjudication;
lesson 530's narrowed rule (family-d) owns post-duty work.

**Why:** witnessed 2026-11-02 (playbook repo, the docs/tmp drain-arms run):
the done SKILL.md twin was synced mid-run right after the skill edit; a
peer session's vendored sync mirrored the unlanded paragraph into the
primary checkout, and the closeout's primary-status check showed
`M agents/skills/done/SKILL.md` with the branch's own not-yet-landed text.
A digest comparison against the run branch's copy (all three copies
byte-identical) resolved it in one step; had the bytes differed, the dirt
would have misread as a peer's edit or, worse, invited a checkout -- of
content the run owned. The twin was re-synced after the fold and matched
the landed bytes at landing time.

## 372. A Path-Equality Gate Self-Exemption Needs the Primary-Path Declaring Operand After a Certification Checkpoint

**Principle:** Family unclassified

**Rule:** a gate whose self-exemption compares the declaring artifact by resolved path alone cannot recognize the declaring artifact once a byte-identical twin exists elsewhere; the certification-time checkpoint that places certified plan bytes on the primary checkout creates exactly such a twin. When a coverage or duplicate gate is run from an authoring worktree after that checkpoint, resolve the declaring operand in the primary checkout (`--check-coverage <primary>/docs/history/plans/<plan>.md --repo-root <primary>`) so the path-equality exemption matches, and treat a worktree-relative declaring operand as suspect whenever a checkpoint twin exists. The general shape: an exemption keyed on identity must key on every identity the procedure can produce, or the caller must canonicalize the operand to the path the scan enumerates.

**Why:** witnessed 2026-11-02 (playbook repo, authoring run): after the certification checkpoint placed the plan bytes on main, the duplicate-origin coverage gate run with the worktree-relative declaring operand named the primary twin as the covering plan and failed `OUTCOME: fail` on a correct certification; re-running with the primary-path declaring operand passed. The twin-counts-as-citer behavior is correct for byte-different plans; only the identical-bytes case is the false conflict. See also #280 (the same gate's origins-form mismatch: frontmatter array versus markdown header; a form lesson, not an identity lesson), #365 (a landing's archived bytes' digest changes under a later fold; a digest-fidelity family neighbor).

## 374. Budget a Plan's Byte Balance Across All Its Tasks at Authoring

**Principle:** Family unclassified

**Trigger:** an execution run reaches a later task whose standing constraint requires the edited file's operative-byte delta at or below zero, after an earlier task already spent the file's only retired-paragraph payment, and the new task adds genuinely new semantics with no dedup source left.

**Rule:** when a plan's standing constraint prices byte balance per file, the authoring pass must sum the constraint across ALL of the plan's tasks against the file's total available payment (retired paragraphs, in-file duplications), not validate Task 1 against its own retired bytes and leave later tasks unpaid. When a later task's required content structurally exceeds the remaining budget (this run measured the irreducible new content at ~800 bytes against a 212-byte remainder), the executor's sanctioned shape is: compress maximally, disclose the residual in the boundary commit and manifest, and file a byte-debt backlog row naming the payment path - never silently mark the GREEN checkbox, never stop to ask.

**Why:** witnessed 2026-11-02 (playbook repo, maintenance-self-heal-first-on-blocks execution): Task 1 paid its rewrite from the retired 448-byte Blocker recovery paragraph (net -52), leaving Task 2's stale-baseline + AI-owned arms (+610 own, +558 cumulative) with no payment source; three fix/compression passes proved the target infeasible and the disclosed-debt shape carried the landing (bb9908367).

**See also:** the repository guidelines' anti-growth rules (review-time pricing until the byte-budget gate lands), #65's witness family for the landing-side disclosure discipline, and #575 (measure the balance at char level on single-line paragraphs).

Sixth witness extension to #65 (2026-11-02, execution run landing, three-way landing): the two-sided egress record gains a third placement arm. The record committed ON the run branch refuses the landing ("reviews-home egress in the landing"), and the archive gate reads the record from the PRIMARY's reviews home - so when the branch cannot carry it and the worktree-side mirror was not used, the sanctioned shape is a pre-landing rider commit on main (pathspec-scoped when the primary holds foreign staged state), with the branch rebased onto the new tip before the squash. The sequence that stuck: land the record on main, rebase the branch, re-run probe + land-worktree with the updated --expected-tip/--expected-base.

## 377. A Peer Landing Can Commit a Stale-Byte Revert of a Just-Landed Shared File

**Principle:** Family unclassified

**Trigger:** after a landing on a shared skill/doc file, a peer lane's later landing touches the same path and its tree no longer carries the just-landed content - the clobber is COMMITTED history, not uncommitted dirt, so the lesson-249 phantom restore-from-HEAD does not apply (HEAD itself holds the reverted bytes).

**Rule:** attribute before touching: read the peer commit's diff for the shared path in full - if the hunk is a pure revert of the own landing's bytes (carries none of the peer's own change), restore the path from the own landing's commit (`git checkout <landing-sha> -- <path>` + a scoped commit) and file a tracked backlog row naming the peer's still-unlanded amendment for its owning lane - never adopt, re-derive, or silently re-implement the peer's content; if the hunk mixes the peer's own change with the revert, land only the own-side restore and let the owning lane re-land its piece. Post-landing verification must therefore grep for the own landing's distinctive content at HEAD, not only `git status --porcelain` (the phantom check), because a clean status can coexist with committed clobber.

**Why:** witnessed 2026-11-02/03 (playbook repo, private-project-skills landing ef52887c4): the auth-lane completion pass d4374b9b2 landed SKILL.md bytes that predated ef52887c4, reverting the whole project-local-skills sub-section; its diff carried none of the peer's own lead-clause amendment, so the restore (4dc1ffabe) came from the own landing's commit and the peer's unlanded amendment was tracked for its owner (row 2026-11-02-lead-clause-amendment-unlanded-skilled.md, c8b80956e) instead of being adopted. The initial restore attempt from HEAD would have committed the clobber.

**See also:** #249 (post-landing stale-bytes phantom - the UNCOMMITTED sibling; this rule extends the post-landing status read with a HEAD-content grep for landing-touched shared files), #134 (stale-write-vs-fresh-read family), #108-adjacent attribution recipe (verify the reverse-diff names nothing the landing did not touch).

Seventh witness extension to #65 (2026-11-02, execution run landing, main-rider digest correction): the completion record's egress digest is GATE-QUOTED, not pre-image-derived - the archive gate's refusal names the exact sha256 it matches against (bytes at the gate's own resolution point, not the obvious pre-image tip), and a rider minted from a self-derived pre-image sha costs one extra rider+rebase+re-land round-trip; mint the record with the value quoted verbatim in the refusal (or leave a placeholder and patch it from the refusal text) instead of re-deriving.

## 379. Pin a Plan's Change-Set Validation to the Landing Commit, Never to a Moving Ref

**Principle:** Family unclassified

**Trigger:** a plan task's acceptance or Validation Commands section states a change-set expectation as a diff against a branch ref (`git diff --stat main shows exactly ...`, `git diff --name-only main -- <paths>`), on a repository with parallel landing traffic.

**Rule:** an exact-set diff expectation anchored to a moving ref (main, a base branch) races unrelated landings and fails on the conforming path even when path-scoped, because peer commits land inside the same paths between authoring and execution; the stable form is commit-scoped: `git show --name-only --format= HEAD` (or the recorded landing commit) checked against the task's own Files list. If a broader surface check is wanted, diff against the merge base captured at execution start and compare only membership of the task's own paths, never exact-set equality of the whole output. Reviews should treat a branch-anchored exact-set expectation as a blocking invalid-validation-claim finding on any repo with live peer landings.

**Why:** witnessed twice in one session (playbook repo, 2026-11-02, the wrong-location-lead-clause authoring run): r1 staged the branch-anchored expectation `git diff --stat main shows exactly the two plan files changed` as blocking (main-side drift file already present); the r1 fold path-scoped the command but kept the main anchor, and r2's fresh panel re-falsified it with three drift files now inside the pinned paths (peer landings on the same day); only the r2 fold to `git show --name-only --format= HEAD` survived r3 certification. The recurrence across two rounds is the lesson: the fold fixed the scoping half while keeping the unstable anchor half.

**See also:** #78 (diff-vs-main measures drift, not work: same root cause from the landedness side), #171 (a log-audit base is the true merge-base: the merge-base arm when a broader surface check is wanted).

## 380. A Gate That Reports One Violation at a Time Mints a Round per Violation

**Principle:** Family unclassified

**Trigger:** a validation gate in a review or certification loop runs repeatedly against artifacts a session revises between runs, or its record contract (identifier chain, enum, filename rule) rejects shapes that later rounds legitimately produce.

**Rule:** a gate that exits at its first defect converts N independent defects into N full review rounds, and every rejected-but-legitimate record shape forces callers to rediscover the accepted form by trial. Report the full violation set in one pass, each violation with its evidence, before exiting non-zero; when a record contract rejects a caller-produced shape, the report names the accepted forms in the same message. Pair the reporting with an authoring-time preflight that runs every pinned validation command once before the first review round, so unsatisfiable gates fail at authoring, not at certification.

**Why:** witnessed across one harvest window (playbook repo, 2026-11-02 to 11-03): certification runs churned r4 through r8 on sequentially reported refusals; the run-id chain rule rejected coordinator-supplied identifiers in four of seven reviewed sessions; one round listed four separate record-side adaptations forced by closed enums and filename rules; a fold-missed second over-cap item re-blocked a plan at r3 after the prior round had passed. Re-witnessed 2026-11-03 (playbook repo, authoring run): the readiness gate reported one violation per run (a classification-tag refusal, then a 512-byte checklist-item breach), and the caller converged it in one pass only by pre-measuring every checklist row's UTF-8 byte length and fixing all over-limit rows in one fold. Durable home: docs/history/backlog/2026-11-03-certification-gates-sequential-reporting-churn.md. Re-witnessed 2026-12-09 (playbook repo, plan authoring): the plan's pinned em-dash command passed bare paths and exited 2 (subcommand contract), and plain file mode silently skipped the new .py operand without the all-files escape; an authoring-time preflight run of each pinned command would have surfaced both before the first review round.

**See also:** #374 (budget byte balance at authoring: the preflight arm's landed precedent), #379 (pin change-set validation to the landing commit, never a moving ref), #321 (derive validator-gated artifacts from the owner's scaffold, never a recent record).

## 381. A Fold's Landed-ness Is Its Diff, Never Its Message

**Principle:** Family unclassified

**Trigger:** a review fold lands as a commit plus record annotations (a commit subject, a record counts note, a seal close) that name what the fold changed, and the next certification round trusts those claims instead of the bytes.

**Rule:** before recording a fold as landed, re-derive every claimed change from the fold's own diff, hunk by hunk; a commit message or record note asserting a change the diff does not contain is a false completeness claim, and the fold is not landed until the bytes carry it.

**Why:** witnessed 2026-11-02 to 11-03 (playbook repo, an authoring run): a fold commit's subject claimed a scoped outcome bullet while its diff touched only the evaluation criteria, implementation notes, and a checkbox, leaving the Outcome section's unscoped sentence intact; two certification rounds later a fold-completeness check flagged the contradiction as a blocking finding, and the completion fold cost a full panel round. The record's counts note repeated the same claim, so the false completeness propagated across surfaces.

**See also:** #36 (re-derive fold claims against the artifact they name), #85 (release-summary claims follow the witness).

## 382. Fold a Stale Claim's Whole Class, Not Its Named Instance

**Principle:** Family unclassified

**Trigger:** a review finding names one stale or unscoped claim on a surface that carries several structurally identical claims (a headline summary, before/after paragraphs, numbered outcome bullets, evaluation criteria, done-when lines).

**Rule:** the fold's scope is the claim class, not the named instance: enumerate every line of the same kind and fix all of them in the same fold, or the next round re-mints the identical finding one line away and burns a certification round.

**Why:** witnessed 2026-11-02 to 11-03 (playbook repo, an authoring run): a plan's byte-identity exemption was summarized without its directory scoping on two adjacent summary surfaces; successive folds fixed each named line (an outcome bullet, then a gist summary) while the other kept the stale predicate, re-minting a blocking finding twice; the round that finally swept every summary-level line in one pass certified clean.

**See also:** #36 (the gate run belongs at every fold commit), #381 (a fold's landed-ness is its diff).
## 392. A Plans-Root Hit Is Not an Open-Plan Signal; the Origin Row's Status Line Is

**Principle:** Family unclassified

**Trigger:** an exec-lane survey enumerated dispatchable plans by listing the plans root and treating every `.md` hit as open work.

**Rule:** landed plans keep a copy at the plans root by convention (the archive rider is a separate authoring-flow leg), so root presence proves nothing about openness. Derive each candidate's state from its backlog origin row's `Status` line (`covered (<plan path>)`) and the plan's review series before selection; a root-presence survey overcounts the candidate set and can re-land covered work.

**Why:** witnessed 2026-11-04 (playbook repo, exec takeover run): nine root hits, six already landed on main; the picked candidate itself had a prior landing (ec4e61e39, r5 ready), and the branch's r6-r22 chain was a certified post-landing scope extension, distinguishable only through the origin row plus the review-series tail. The re-landing stayed safe only because the increment was real, certified content, not a duplicate delivery of the same bytes.

**See also:** #55 (the archive rider the landed plan still owes at its own closeout), lesson on stale cross-turn observations (re-derive peer state at turn start; the same freshness duty applied to the plan inventory itself).

## 394. Same-Named Review-Record Series Are Not the Same Series; a Shared-Path Transfer Compares Against the Landed Seal First

**Principle:** Family unclassified

**Trigger:** a closeout transfers a run's review-record series from its worktree to the primary checkout's runtime reviews directory, where another session's series for the same plan slug may already sit under identical filenames.

**Rule:** record filenames derive deterministically from the plan slug (the panel token is slug-keyed), so two independent sessions authoring one entry mint identical series paths. Before any transfer or overwrite at a shared runtime path, compare the local series' per-record source digests and verdicts against the landed plan's seal round digests; a mismatch is a foreign series: discard it locally, never copy over it. Gitignored runtime paths produce no merge conflict to warn, so a blind transfer silently replaces the certified record set with an uncertified one and the landed plan's review-record citation starts resolving to the wrong verdicts.

**Why:** witnessed 2026-11-03/04 (playbook repo, the same twin collision as #393): the primary runtime reviews directory held the winning session's certified r1-r4 (r4 verdict yes, seal rounds citing its commits) while the loser's worktree held its own r1-r4 over different plan bytes under the identical filenames (verdicts no); the loser's pending resume recipe carried an unconditional transfer leg that would have overwritten the certified series had it fired blindly after the wall.

**See also:** #393 (the authoring-side sibling of this geometry), #390 (the closeout transfer family's baseline discipline).

## 413. A Stale-Claim Takeover Verifies the Peer's Work, It Does Not Trust It

**Principle:** Family unclassified

When an execution run goes silent and its claim goes stale (no run manifest, zero marked checkboxes, but task commits on the registered branch), the takeover path is: re-read the claim immediately before the unlink, adopt the registered worktree and branch unchanged, then re-derive every GREEN pin yourself before marking a single checkbox - the peer's commit subjects matching the plan's prescribed commit messages are evidence the tasks were attempted, never that they were verified. Mark all checkboxes only after re-running the pinned suites, and scope the plan's RED-step claims to what the takeover can actually prove (name the commit sequence as the RED evidence source, and split out any witness the takeover shows was green on the parent implementation too).

**Why:** witnessed 2026-11-06 (certification-gates-full-violation-reporting takeover of codex run 01a1acdb): the takeover review's testing-fidelity lens found the plan's exclusivity-witness RED claim was false as written - the fixture was green against the first-failure implementation - so the honest execution record needed both the scoping note and a deferred row for the unpinned flip.

**How to apply:** in a takeover execution record, state exactly which verifications the takeover re-ran, attribute RED-step observations to their actual source, and file a durable row for any claim the re-verification disproves instead of silently rewording the plan.

## 415. The Readiness Byte-Cap Probe Reports Only the First Offending Task; Split Every Over-Cap Item in One Pass

**Principle:** Family unclassified

The readiness validator's executability probe (`scripts/plan_readiness.py`, `extraction_rule_executability_problem`) reports only the first over-cap checklist item in task-sorted order, so a fold that grows acceptance bullets past the per-item cap (512 UTF-8 bytes) in two tasks surfaces one task per gate run and the second defect hides behind the first until the next round. Witnessed 2026-11-07 (plan `docs/history/plans/2026-11-07-producer-code-family-record-arm.md`): the review round's split fixed task-1's 1027-byte bullet, the gate went green on task-1, and only the next certification panel's probe run exposed task-2's 617-byte drift-canary bullet behind it. When any fold or split grows acceptance items, run the readiness probe over the whole plan before re-staging and split every over-cap item in the same pass; the per-task aggregate cap (4096 bytes) hides behind the same first-task-wins reporting.

## 416. Slug-Keyed Certification Seal Files Collide Across Same-Slug Plans

**Principle:** Family unclassified

The round-close seal file `.ai-playbook/review-certs/<artifact-slug>.md` keys on the artifact slug (the filename stem minus its date prefix) and accumulates one `## round N` block per certified round; `corrections_record.load_seal_entry` returns None when a round number matches multiple plan-family blocks ("zero or multiple family matches"), so a plan whose stem shares a landed sibling's slug inherits the sibling's seal blocks in its transferred worktree copy and its own certification-seal lookup degrades to the exact-match digest rule (the staging gate's `corrections grading degraded` warning). Witnessed 2026-11-07: the 2026-11-04 sibling plan's `## round 3` block collided with the 2026-11-07 plan's `## round 3` in the same slug-keyed file. Before a certification round whose slug matches a landed plan, move the foreign same-round blocks out of the local seal copy (the primary checkout's durable file keeps them; append own blocks to it at closeout) and re-run the staging gate so grading is not degraded.

## 417. Date-Stripped Session Slugs Collide Across Sibling Plans Sharing a Stem

**Principle:** Family unclassified

The execute-plan session directory (`{tmp_dir}/execute-plan/<PLAN_SLUG>/`) keys on the date-stripped artifact slug, so a plan whose stem shares a landed sibling's slug (here `producer-code-family-record-arm`, 2026-11-04 authoring run and 2026-11-07 execution run) resolves to the SAME primary session directory, and the boundary mirror's stable-tuple check reads the sibling's manifest first (invocation-validation refusal) while a naive mirror would clobber the sibling's retained `manifest.md`/`runtime_state.json`. Witnessed 2026-11-07 (execution run for `docs/history/plans/2026-11-07-producer-code-family-record-arm.md`): the boundary-mirror refusal named the 2026-11-04 run's session id; the sibling records were backed up as `*.prev-20261104.*` before mirroring. Before a run whose slug matches a landed sibling, inventory the primary session directory at Phase 0, back up the foreign records, and pass the worktree manifest by ABSOLUTE path to every mirror invocation (the relative form resolves against the shell's post-reset cwd, the primary checkout, not the worktree).

## 424. A Paused Run's Report Enumerates Its Standing Resources by Path

**Principle:** Family unclassified

**Trigger:** an authoring or execution run pauses (quota wall, operator gate, deferral) or ends with the loop not closed, and the report's cleanup line covers only what was removed or confuses unrelated registrations with this run's standing resources.

**Rule:** the final report carries two separate lines: cleanup status (what this session removed, receipts included) and standing state (every resource still held by path: the worktree root, the branch and its tip, the claim file, any held lock or armed carrier, the pause record's path). Bind standing resources to this run's manifest or claim and to the user's named scope; unrelated registrations are not evidence that this run retained resources. A generic "cleanup clean" line is not standing state; a reader cannot tell from it whether teardown is complete or deliberately deferred, and will ask.

**Why:** witnessed 2026-11-07 (playbook repo, an authoring run paused at an operator gate): the run report's cleanup line said only that the session's own surfaces were untouched; the operator then had to ask whether the ad-hoc worktree and branch had been removed, when the correct answer was "no, deliberately: the paused run's untracked review records live only inside that worktree, and teardown would destroy them." Second witness: after a run's worktree and branch were removed, a follow-up treated unrelated registered worktrees as if they blocked a user-requested conditional action; the user clarified those resources were not created by this run. Third witness (2026-11-22): after the plan's own branch and worktree were removed, a follow-up treated unrelated registrations as a reason to defer a conditional action; a fresh inventory matched each remaining live worktree to a different plan.

**See also:** #422 (sanctioned partial state past one bounded wait: the bound re-entry one-liner is the standing-state line's durable twin), #85 (release-summary claims derive from evidence, not memory), `agents/skills/self-heal/SKILL.md` §Resource cleanup disposition.

## 425. Probe for a Live Foreign Worker Before Committing After a Stale-Claim Takeover

**Principle:** Family unclassified

**Trigger:** an execution takeover adopts a stale foreign claim and its registered worktree, and the worktree carries uncommitted in-progress work.

**Rule:** between the takeover and the first commit, probe the worktree for live foreign activity (running test/fixture processes owned by other sessions, freshly written fixture or log files, new commits appearing on the registered branch); a live worker observed there is the interrupted-replacement shape: delete the session's own claim, stand down, and leave the worktree and its uncommitted diff untouched. The takeover contract's freshness decay decides who may adopt, never whether the prior owner died; "stale" is a timeout, not a liveness verdict.

**Why:** witnessed 2026-11-08 (playbook repo, the archive-rider-sweep-ordering resume run): the session took over a claim stale past the two-hour cadence and adopted a worktree holding a ~747-line uncommitted Task 2 diff; foreign pytest runs and fixture processes from other sessions kept appearing in the same worktree over the next hour, proving the prior run was alive and iterating. Racing it would have double-committed Task 2 and contested the landing; the stand-down (claim released, zero commits, worktree intact) preserved both runs.

**How to apply:** after adopting, run one process listing and one `git log` freshness check on the registered branch before any mutation; on any foreign write signal, follow the stand-down arm instead of the commit lane, and record the liveness evidence in the stand-down report.

## 426. A Worktree-Hosted Readiness Gate Can False-Fail Stale on Base Churn

**Principle:** Family unclassified

**Trigger:** a plan-readiness or digest gate fails stale inside a run worktree while the same plan path passes in the primary checkout.

**Rule:** before treating a stale-digest refusal as a re-cert trigger, run the same gate once in the primary checkout and compare the plan bytes' digest against the sidecar; a worktree-only failure with byte-identical plan and sidecar is base churn (the worktree's older validator copy), and the remedy is the bounded mechanical rebase onto the moved default tip, never a review round.

**Why:** witnessed 2026-11-08 (playbook repo, the archive-rider-sweep-ordering resume run): `plan_readiness.py` failed with "sidecar source_digest is stale" in the run worktree while exiting pass in the primary checkout; plan sha256 and the r5 sidecar digest were identical in both checkouts (81e4aad7); the worktree's older gate copy was the only difference. Reading the refusal as plan drift would have spent a fresh review-plan re-cert round on unchanged bytes. Second witness (2026-11-09, the backlog-completed-dir-regrowth exec run): one landing sequence hit the stale-base refusal twice, each against a different peer landing that had moved the tip minutes apart; each resolved by the bounded mechanical rebase, and the repeated shape inside a single run is what makes the baseline-first cross-check worth running before the first rebase, not only after a second refusal.

**How to apply:** the cross-check is two commands: `shasum -a 256` the plan in both checkouts and run the gate in the primary; only a mismatch there is a genuine re-cert input.

## 427. A Coverage-Gate Conflict Names a Citer: Read the Citer Before Calling the Refusal Operator-Gated

**Principle:** Family unclassified

**Trigger:** the duplicate-origin coverage gate refuses an authoring landing ("first-landed wins") naming another plan as the covering citer, and the remedies it prints (supersede the later plan, or an explicit revival) do not fit the run.

**Rule:** before reporting the refusal as operator-gated, open the named citer and read its own dispositions for the shared row. When the citer records the row as deliberately left open (an out-of-scope bullet, a "stays open" disposition), the conflict is a scope-block mis-declaration in the citer, not competing coverage: the row belongs on the citer's `Cluster:` line, the shape already used for related rows a plan does not consume. Correct the citer's header there, file a backlog row for the gate's false-conflict class, and re-run the unchanged gate; never edit the gate. Run the self-heal recovery check once before any stop report; a refusal message alone is not evidence that the stop is unrecoverable.

**Why:** witnessed 2026-11-08 (playbook repo, a one-shot author run): a four-round certified plan's landing was refused because a completed sibling plan listed the origin row in its scope-of-record block while its out-of-scope bullet and Origins dispositions kept the row open for a separate plan. The run deleted its claim and reported a park for the operator without invoking self-heal; the operator then ordered the self-heal, which re-homed the row to a `Cluster:` line (de1f7ae54), re-ran the gate to pass, and landed 4909ab7e7. Running the gate at pick time would have surfaced the citer before any review round was spent.

**How to apply:** on a coverage refusal, `grep` the citer for the row basename and read every hit; a keep-open disposition routes to the Cluster re-home; a real competing coverage keeps the gate's remedies.

**See also:** #393 (collision disposition before authoring, the gate as the landing backstop), #154 (a remedy points at the surface the defect lives on).

## 428. A Fold That Reframes a Predicate Re-Derives Its Polarity, and a New Pin Checks Byte-Identical Fixtures

**Principle:** Family unclassified

**Trigger:** a review fold rewrites a behavior sentence into its dual framing (a prune-set statement into a retained-set contribution, an allow-list into a deny-list), or adds a new keep or refuse pin beside existing characterization pins.

**Rule:** after the rewrite, re-derive the sentence's direction against the code that consumes it (which set means kept), and check its conclusion, the Outcome, and the pinned tests all state the same direction. For a new pin, ask which existing fixtures are byte-identical to the new one as the reader sees them; when two pins demand opposite outcomes for inputs the reader cannot tell apart, the fold must record the discriminator design, not leave it to the executor.

**Why:** witnessed 2026-11-08 (playbook repo, an authoring run's r1 fold): rewriting a retention bullet from the prune side to the referenced-set side inverted it (in the consumer, referenced means retained), and a new keep pin collided with two existing post-removal pins over byte-identical manifests. Both were r2 blocking findings that the fold itself introduced; r3 and r4 then converged clean after the section-presence discriminator was recorded.

Second witness 2026-12-18 (playbook repo, an authoring run's r2 fold): a fold placed a delete step "after the slot is held and before an exit 75", but that exit happens only when no slot was ever held. The two anchors belong to different exit paths, so the step had no place to run; r3 found it as the only blocking finding. When a fold anchors an action between two events, check that both events occur on one path.

**See also:** #423 (verify each imported finding premise at fold time; this is the same duty over the fold's own rewrite), #206 (the delta round's blind probe catches fold-introduced coverage claims).

## 429. Edit a Plan's Bytes Before Its Archive Rename, or the Rename Stages Stale Content

**Principle:** Family unclassified

**Trigger:** an execution completion pass marks a plan `Executed: yes` and appends a disposition section with in-place edits, then `git mv`s the plan to the completed/ archive in the same change.

**Rule:** stage (or at least `git add`) the plan's content edits before the rename, or run the rename first and edit the archived path afterward. A bare `git mv` after uncommitted content edits stages the rename against the HEAD blob, so the egress bytes land stale (missing the Executed flip and the disposition section) and only a post-commit `git status` catches it.

**Why:** witnessed 2026-11-09 (playbook repo, the closeout-migrate-stale-landing-sha-comment exec run): sed + heredoc edits to the plan preceded the `git mv`; the rename commit captured the pre-edit blob, surfacing a modified archived file afterward. Amended before landing; no gate fired, the discipline gap was caught only by inspection. Re-witnessed 2026-11-26 (playbook repo, an exec run's completion pass): the Executed flip and uncommitted plan ticks preceded the `git mv`; the commit staged the rename against the HEAD blob while the flip and ticks stayed unstaged, caught by the post-commit `git status`; amended before landing. Re-witnessed 2026-12-01 (playbook repo, the selection-shadow-dispositions exec run): the flip preceded the `git mv`; the rename staged the HEAD blob; the landed-archive SHA-256 verification caught the stale bytes pre-landing, and add + amend + re-verify landed clean. Third ordinal witness: the standing decline re-affirmed; the prescribed archive-bytes digest verification is the catch layer; no new machinery.

**How to apply:** in the completion pass, order as: edit plan bytes -> `git add` the plan -> `git rm` origin row -> `git mv` plan to completed/ -> commit; or rename first, then edit. Either ordering makes the rename carry the final bytes.

**See also:** #426 (worktree-hosted gates and stale-bytes classes), #80 (closeout record digest requirements), #432.

## 430. An Aggregation Key Must Cover Every Fan-Out Dimension of the Producing Run

**Principle:** Family unclassified

**Trigger:** a reducer or loader groups records produced by a fan-out (per worker, per shard, per thread, per process) and keys the group by a subset of the producing labels.

**Rule:** when writing an aggregation over records the producer emits per fan-out unit, enumerate the producer's full label set and include every dimension in the group key (merging across a dimension means merging its lists explicitly, never letting the key drop units); add a regression fixture with at least two values in the omitted dimension.

**Why:** witnessed 2026-11-09 (playbook repo, Task 1 review of the consult-profiling harness): `load_sample_sets` grouped by `(kind, repeat, cls)`, omitting the worker dimension, so a multi-worker loaded run kept only the highest worker's file and silently dropped the rest, the analysis record for Task 2 would have been computed from one worker's slice. The blocking finding was caught only because the review exercised a multi-worker fixture.

**See also:** #423 (verify a finding's premise against the source), #206 (delta-round blind probe).

## 431. Edit and Write Require a Same-Session Read Tool Call

**Principle:** Family unclassified

**Trigger:** an Edit or Write is refused with "File has not been read yet" (or "modified since read") after compaction or resume, in a fresh subagent, or on a file read only via shell or a prior subagent report.

**Rule:** treat the refusal as expected read-state loss, not a defect: run the Read tool on the file and retry the edit unchanged. Plan ahead: the first edit after compaction needs a fresh Read, shell reads do not count as a Read, and read state never crosses a subagent boundary in either direction.

**Why:** witnessed 2026-11-09/10 (playbook repo, 24h window): 9 "File has not been read yet" refusals across six automation-born sessions and one subagent, plus 4 "modified since read" races; each self-healed with one Read plus retry. Re-witnessed 2026-11-24: mid-session harness re-injection of the auto-memory index refused the next Edit until a fresh Read. Re-witnessed 2026-11-28 (24h fleet window): ~12 refusals, dominated by parallel-writer races on the auto-memory index and plan files (opened `docs/history/backlog/2026-11-28-memory-index-write-contention-fleet-parallel.md`). Re-witnessed 2026-11-21 to 2026-11-28: the unattributed friction audit logged 186 Edit and 23 Write read-precondition refusals; the separate session-rem 7-day digest logged 200 unclassified Edit/Write errors across 76 top-level ZCode sessions. These refusals were not limited to compaction, resume, or subagent cases; preceding shell-read order stays unverified because the reader omits command order. Three follow-on friction-audit runs recorded in the origin row (2026-11-30 to 2026-12-02) logged 16 more Edit not-read and 2 stale-read (1 Edit, 1 Write) refusals.

**See also:** #97 (fresh-read edit anchors), #195 (twice-refused edits become one atomic rewrite), #360 (re-run pre-compaction decisions on fresh reads).

## 432. An Archive Commit Staged Through `git mv` Can Land Pre-Edit Bytes

**Principle:** Family unclassified

**Trigger:** a run edits a plan file in the working tree (checkbox flips, disposition fold, `Executed:` line), then moves it with `git mv` into the archive directory and commits, and the landing's tree-equality gate refuses with the archived path divergent between the branch tip tree and the working tree.

**Rule:** after any working-tree edit, `git add` the edited path explicitly before the move/commit sequence, and never assume `git mv` carries unstaged working-tree bytes into the commit; on the tree-inequality refusal, commit the diverging bytes (amend) and re-derive the expected tip from disk before retrying the landing.

**Why:** witnessed 2026-11-10 (playbook repo, exec run 20261110T031047Z-6099db40124e): the archive commit landed the pre-edit plan bytes while the disposition edits stayed unstaged; `land_squash.sh`'s tree-inequality check caught it fail-closed before the ref moved. The remedy (add + amend + fresh expected tip) landed clean on the first retry. Witnessed again 2026-12-06 (playbook repo, a question-answer landing): the rename staged through `git mv` after working-tree edits carried the pre-edit blob while the edits stayed unstaged at the moved path, and the landing's worktree-dirty stop refused; staging the moved path and amending landed clean on the retry. Fourth witness 2026-12-09 (playbook repo, an exec run's archive rider): the plan-file content edits (the `Executed:` line and the exec note) were applied before `git mv` but never staged; the commit carried the rename at the pre-edit blob and the moved path showed modified in the working tree after the commit, the bite caught by post-commit inspection instead of a landing gate; staging the moved path and amending landed the archive shape.

**See also:** #327 (re-derive digests from disk), #260 (takeover-landing record citation), #429 (owner).

## 434. Splitting an Operative File Silently Narrows Its Absence-Class Pins

**Principle:** Family unclassified

Source: execute-plan run operative-file-read-budget-gate, Task 2 intermediate review (2026-11-10).

When a plan splits an operative file into router-plus-modules (the load-on-dispatch shape), every pin scoped to that file's path silently narrows to the router stub: absence pins, removed-span `count == 0` pins, and count sweeps keep passing while governing a fraction of the surface that now holds the operative text. The verbatim move guarantees the properties hold on the day of the split, so nothing fails - the loss is entirely future-facing, which is exactly the class a review misses.

Rule: a split task's same change extends every absence-class and count-class pin scoped to the split file to the module set (a module-set variable in the pins suite, sweeps over router plus modules), and the intermediate review enumerates the narrowed pins as its own check. Presence pins re-pointed by path are mechanical; absence pins need the scope decision, and "today-clean" is never the evidence that the pin still tests what it tested.

## 435. A Reconciliation Record Asserts Only Rounds Its Staged Records Witness

**Principle:** Family unclassified

**Trigger:** writing or repairing a review reconciliation record whose summary, findings roll-up, or handoff section describes earlier rounds of the same review series.

**Rule:** every round-level claim (which findings a round staged, which round is next) is re-derived from that round's staged canonical record before it is written. A round with no staged canonical pair is a missing round: the selector allocates it the free slot and the record says so explicitly; never reconstruct a lost round's findings from worker memory, chat context, or prose summaries. A drafted sentence that cannot name the staged record it derives from is deleted, not softened.

**Why:** witnessed 2026-11-10 (playbook repo, published-stack-review-coverage-gap authoring reconciliation): the reconciliation preflight refused the record until two false sentences were corrected. "r3's findings remain in its immutable review record" was false because the churn-triggered r3 never staged a canonical pair, and the Handoff section claimed r4 was next when the record's own round state said otherwise. Reconstruction, not missing data, was the failure: the true state (a free r3 slot) was recoverable from the staging hierarchy alone.

**See also:** #265 (derive declared values from the live artifact), #423 (a fold verifies each imported premise against the source).

## 436. A Landing-Time Compression of Operative Text Runs the Fidelity Audit Against Pre-Edit Bytes

**Principle:** Family unclassified

**Trigger:** a landing or fix task rewrites operative skill or directive text to fit a byte ceiling (compression, condensation, reflow) as part of the same change.

**Rule:** before staging, diff-audit the compressed text against the pre-edit bytes so every enumerated clause, option, example, and routing qualifier survives; this is learn's byte-budget compaction fidelity audit applied at landing time, not only in learn's instruction pass. A green pins suite does not certify wording fidelity: a pin catches only the clauses it names as substrings, and a garbled routing clause between two pinned spans stays green. When headroom forces a clause out, the deletion is named in the change, never silently absorbed.

**Why:** witnessed 2026-11-10 (playbook repo, admission-staleness-and-continuation-pick execution): a same-change compression of the decisions text garbled the "; the claimed-target skip" routing clause; exec review r1 returned ready=no with the garble blocking, and the landing folded the fix before merge. The corpus already owned the audit duty for instruction bullets (learn Step 6); this landing shows the same duty binds any landing-time compression of operative text.

**See also:** #434 (a split narrows pin scope; this lesson owns content mutation inside an unchanged scope), #222 (machine-parsed prose lines are grammar surfaces).
## 437. Gate a Shell Chain by Exit Code, Not by Sequence Position

**Principle:** Family unclassified

A refusal leg that prints JSON and returns 0 does not stop a `cmd1 && cmd2` chain: only a nonzero exit does, and a `;`-sequenced sibling runs even when the `&&` chain short-circuits. When a generated shell command must launch nothing after a refused gate, map the refusal to a distinct nonzero exit in the gated tool AND put the launch-and-cleanup segment inside a brace group that is part of the `&&` chain (`... && gate && { launch; rc=$?; cleanup; exit "$rc"; }`), so a refusal skips launch and cleanup while a launch failure still cleans up and propagates its own exit. Witnessed 2026-11-11 (clocked-order begin-fire fix round: refused begin-fire exited 0, the `;`-sibling launch ran anyway, and the fix's own tests exposed the second half).

## 438. A Machinery Entry Never Claims an Auto-Owned Script Path

**Principle:** Family unclassified

`scripts/machinery_inventory.py` scaffold auto-creates a `script:<path>` owner for every tracked script and refuses any second claimant, so a new machinery entry whose implementation lives in a script must carry `"paths": []` with the file named in its note (precedent: `protocol:codex-quota-wake-lock-fence`). A `paths` claim on that script fails `machinery_inventory --check` and the enforcing `test_machinery_inventory.py` real-tree check deterministically. Witnessed 2026-11-11 (clocked-order handoff-lease entry, Task 1 review round 1).
## 439. A Whole-Document State Writer Reads Inside Its Lock

**Principle:** Family unclassified

Taking a lock around only the write half of a read-modify-write cycle protects nothing when the readers of that file do not take the same lock: the whole-document replace of a snapshot parsed before lock acquisition silently reverts any concurrent write, and the targeted-edit drift-retry cannot detect a clobber that lands after the writer's own final pre-read. Read (and drift-check) inside the lock, immediately before the replace, the same protocol the state-file rules mandate for targeted edits. Witnessed 2026-11-11 (clocked-order reconcile_child_projection: scheduler-state read before the scheduler lock; flagged independently by three review lenses; one-turn-bounded, self-correcting, still real). Re-witnessed 2026-11-19 (playbook repo, authoring lane): a freeze transaction's expected-tip CAS baseline was captured from conversation before the lock; a peer's freeze commit landed inside the window and the under-lock assert refused as tip-moved, costing one clean guard release plus a full retry whose fix was exactly this rule - capture every CAS precondition's baseline under the lock, immediately before the compare; the guard held, the round-trip was self-inflicted.

## 440. An Invariant Stored on One Entry Path Must Be Stored on Every Path Entering the Same State

**Principle:** Family unclassified

When a repair surface keys off a stored artifact (here: reconcile restores child rows only for orders carrying child_template), every code path that creates or converts an entry into that state must store the same artifact, or exactly that path's cohort is silently invisible to repair: the happy path passes, the gap surfaces only in the conversion path's own failure mode, and no test fails because the missing store is a skip, not an error. When adding a second entry path (migration, conversion, takeover), enumerate the first path's stored invariants and carry them. Witnessed 2026-11-11 (clocked-order migrate cutover omitted template_extra; the migrated legacy cohort the release gate depends on was unrecoverable; caught in Task 2 review round 1).
## 441. An Evidence Guard Needs Its Counter-Arm Test, Not Just Its Happy Arm

**Principle:** Family unclassified

When archival or completion evidence is defined by a conjunction (live path gone AND twin present), the negative arm that makes the guard safe (live path still present) needs its own discriminating test: tests that exercise only the affirmative arm pass a refactor that drops the guard conjunct entirely, and the failure direction is silent premature deletion, not a red suite. Pin the combined state (twin present + live present) with the exact rejected outcome asserted. Witnessed 2026-11-11 (clocked-order archived-plan disposition guard, Task 3 review).

## 442. Budget a Skill-File Byte-Ceiling Crossing at Pick Time, Not at Phase 3

**Principle:** Family unclassified

**Trigger:** an execution run whose planned insertion grows an operative skill file that sits near a promoted blocking byte ceiling (base bytes within roughly one insertion of the cap).

**Rule:** at plan-pick time, compare the target file's current byte size against the blocking ceiling and pre-plan the pay-for-growth deletion round (sibling-boilerplate dedup, mirror-arm-by-reference compression) as part of the run's budget, instead of letting the Phase 3 review discover the standalone gate red. The report-only suite surface (exit 0 with a breach row) masks the promoted standalone gate's exit 1; a Done-when pinned to the suite posture does not catch it.

**Why:** witnessed 2026-11-12 (playbook repo, recurrence-during-pending-execution-unrecorded execution): the D1 arm's +1292 bytes crossed decisions.md from 99571 to 100863 against the 100000 ceiling promoted 2026-11-10, after this plan's authoring; the plan's own Validation Commands passed (pins suite is report-only) and the blocking gate failed only when the Phase 3 testing worker ran it standalone. The fix cost two sanctioned dedup rounds in-change; pick-time budgeting would have scheduled one. Second witness 2026-11-14 (playbook repo, an authoring run's self-finance commitment): the plan priced a compression-paid insertion against byte-neutrality and the advisory cap line while its own Terms documented the 100000 single-read ceiling; three certification rounds passed the commitment, and the collision surfaced only at execution (the first amendment bound even crossed the ceiling, forcing three focused re-cert rounds). The rule's pick-time comparison must read the gate's blocking ceiling class from the validator at authoring time, and a compression-pay commitment must price the witness-safe compression reservoir by measurement (grep the candidate spans, count bytes), never by assumption.

**See also:** #436 (landing-time compression fidelity audit over pre-edit bytes), #91 (ceiling semantics are the gate's own record).

## 459. A Mutating Runner Verb Run Bare Is a Real Run, Never a Usage Probe

**Principle:** Family unclassified

**Trigger:** an agent needs a repo runner subcommand's argument shape, the runner refuses `--help` as an unknown argument, and the agent re-invokes the mutating verb bare (with no claim flags or operands) to learn the usage from its output.

**Rule:** a mutating workflow verb run bare is not a usage probe: with no claim flags it executes the verb's default path and creates real state (a lock acquisition, a run-start marker, a run manifest) that a later cleanup step must finalize or release. Discover the argument shape from the script's header usage comment or its argument-parse block before the first invocation; when a bare invocation has already run, treat it as a real run of the verb (finalize or complete its state) and never re-run it as if it had been a dry read. The sibling arms are owned elsewhere: a check script's usage-and-exit-0 vacuous pass (#90) and deriving a flags-only CLI's invocation from its rendered usage (#399); this lesson owns the state-creating arm on mutating verbs.

**Why:** witnessed 2026-11-15 (playbook repo, an authoring-lane resume's done closeout): after the setup verb refused `--help` as an unknown argument, the session invoked the verb bare to read the usage from its output; the bare run acquired the done lock, wrote a run marker and a zero-plan manifest, and the closeout had to run a full finalize to release that state before the claimed setup could be re-entered. The runner's usage block lives in its header comments, which the unknown-argument refusal does not print.

**See also:** #90 (a bare check-script invocation prints usage and exits 0 scanning nothing), #399 (the invocation comes from the rendered usage, not a function name).

## 471. Key the Authoring Closeout Baseline to the Plan Filename's Slug, Not the Claim Stem

**Principle:** Family unclassified

**Disposition (renumbered 2026-11-16):** this lesson landed as a duplicate `## 461.` (concurrent-session numbering collision, the second live pair after the 337 race; the rebase lesson keeps #461) and was renumbered to 471, keeping the earlier #461 stable.

**Rule:** a plan-creation session captures its Phase 0 closeout baseline at `{tmp_dir}/execute-plan/<PLAN_SLUG>/` where `<PLAN_SLUG>` is the slug the done runner's `plan_session_slug()` resolves from the PLAN FILE's name (leading date stripped), not the slug of the authoring-claim file stem. When the canonical feature slug (the dispatch entry's slug, which the own-entry prune binding requires as the plan filename minus its date prefix) differs from the backlog-row basename that keys the claim file, the two diverge: capture the baseline under the plan-file-derived slug before setup completes, record the canonical slug in the claim file as a body note (frontmatter keeps its exact five lines), and remove the mis-keyed capture directory the session created. Verify the divergence by reading `plan_session_slug()` before the first plan-file write, never by assuming claim stem and plan stem match.

**Why:** witnessed 2026-11-15 (playbook repo, authoring run whose entry slug differs from its claim stem: the entry slug is the shorter census-arm name, the claim stem the longer backlog-row name): the baseline was first captured under the claim-stem slug; the own-entry coverage rule forced the plan filename onto the entry slug, which would have stranded the closeout's baseline lookup, because the done runner derives the session slug from the owned-plan operand. The divergence check (reading `plan_session_slug()` in scripts/done_run.sh) re-keyed the capture before any plan bytes existed, costing one re-capture instead of a stranded closeout.

**See also:** #269 (a swept skip record downgrades a closeout retry to capture), #319 (a baseline can sit in the wrong checkout), and the session-dir provenance lesson (#470, Verify the Provenance of a Pre-Existing Session-Dir Baseline Before Capture-Once or Default-Lookup Adoption; originally landed as a duplicate `## 337.` from the 2026-10-31 two-owner race and renumbered to 470) for the relocation side of plan-slug session dirs.
## 473. A landing that rewrites a byte-pinned witness target must join the anchor constant in the same change, even though the witness suite can pass at landing time

**Principle:** Family H (silent-acceptance / anchored-witness erosion). Shape trigger: a change rewrites text that a test pins against a git-history anchor (a sanctioned-landing constant, a digest seal, a baseline blob); the pin's acceptance has a baseline arm that absorbs rewrites once the anchor resolves forward.

**Rule:** when a sanctioned landing rewrites any target a named-constant witness pins (here, a directive record pinned by `SANCTIONED_LANDING_SHAS` in the quota-wall doctrine suite), the same change extends that constant by one entry, exactly as the constant's own comment prescribes. Never rely on the suite to catch the missed join: the witness's baseline arm resolves to "the newest committed blob differing from the working tree," so a rewrite is red only while it is the newest commit touching the pinned file - the next unrelated edit to that file promotes the rewrite to baseline and the suite goes permanently green. The missed join surfaces days later as a pre-existing red that an unrelated session must adjudicate and repair, with landing-time attribution already lost.

**Why:** witnessed 2026-11-16 (playbook repo, ad-hoc exec session extending the same suite): adding the preamble anchor left the main witness test red naming a record the session never touched; history walk showed the record was rewritten by a sanctioned landing days earlier whose constant join was missed at landing (reproduced 1-failed on the landing's parent commit, green only with the join). The repair joined the landing to the constant with a disclosure comment, but attribution required a fresh derivation the landing itself should have carried.

**Red flags:** a witness suite passing at landing while the landing edits the pinned file; a red finding naming a record/target the current session never wrote; a constant whose comment says "a future sanctioned landing extends this constant" with no landing-time duty backing it.

## 474. A receipt citing a witness commit verifies that commit's ancestry in the destination history first

**Principle:** Family H (durable-record citation integrity). Shape trigger: a receipt, note, or report names a commit hash as the witness of a landing or change-set, and the hash was found by searching git history rather than by the run's own landing receipt.

**Rule:** before a durable record cites `<sha>` as the covering landing, verify the hash is reachable from the destination branch's tip in that checkout (`git merge-base --is-ancestor <sha> HEAD`), and derive witness candidates from that branch's history (`git log HEAD --grep`), never from an `--all` search: an `--all` hit can resolve only on side refs (automation-pick branches), where `git show <sha>` fails for every future main-history reader. When the substance-bearing landing exists on main under a different hash, name the mainline witness (found by pickaxe or change-set match) beside the side-branch pick instead of citing the side hash alone.

**Why:** witnessed 2026-11-17 (playbook repo, an already-served rolling-log entry's prune receipt): the receipt cited the covering landing by hash found via `git log --all --grep`; a review worker found the hash unreachable from main - it existed only in side-branch automation picks - and had to pickaxe main's history for the identical change-set (origin-row deletion, archive rename, script/test/skill edits under one commit) to name the real mainline witness. The substance verified fine on main; only the citation misdirected, but a durable citation that misdirects every `git show` on the destination branch is the defect class the receipt exists to prevent.

**Red flags:** a witness hash discovered through `--all`, `--branches`, or a side-ref listing; a receipt whose hash a second checkout on the destination branch cannot resolve; a citation whose landing story ("automation pick") differs from the destination history's landing shape.

**See also:** #423 (re-derive each load-bearing premise from disk: this lesson owns the ancestry/reachability shape of that duty for commit-hash citations).
## 477. A scheduler-carried headless launcher resolves every harness binary by absolute path, never bare on PATH
**Principle:** Family unclassified environment contract for unattended dispatch.

**Rule:** any command template a scheduler or daemon fires (launchd plist, cron line, CI step) runs under a bare shell whose PATH is the system default, not the interactive profile; resolve every invoked binary through its discovered absolute path (or an explicit PATH export naming the directory the discovery found) at template-generation time, and gate the generation on the discovery succeeding - a template that only parses is not verified until its launcher string names a path that exists. When a fire still exits 127, read the job's stderr log before re-arming: the sentinel touching proves only that the scheduler ran, not that the payload started.

**Why:** witnessed 2026-11-18 (playbook repo): a fleet of one-shot maintenance carriers armed through the launchd clocked-order chain all fired on schedule and exited 127 - `zcode: command not found` - because the fire command template shells a bare `zcode` that the interactive shell resolves from `~/.local/bin`, a directory launchd's `/bin/sh` PATH never carries; four scheduled sessions silently produced no session while their sentinels recorded fires, and the loss surfaced only when the operator asked why nothing started. The repair re-armed the remaining slots through the same chain with each generated plist patched to the absolute path, and the generation-side fix (resolve via `shutil.which` at schedule time, refuse when unresolved) is backlog-tracked.

**See also:** #42 (a contradictory probe result indicts what the probe read - this extends the indictment to what the template was handed).

## 478. Enumerate the tracked set before any bulk find-delete over a directory that mixes untracked and tracked files
**Principle:** Family unclassified destructive-operation scoping.

**Rule:** a name-based bulk delete (`find ... ! -name PATTERN -delete` and siblings) selects by name, never by git state; before running one over a directory known to hold both untracked residue and tracked content, first enumerate the tracked set (`git ls-files <dir>`), assert none of them matches the delete predicate, and exclude tracked paths explicitly - or stage the deletion through `git rm`/`git checkout` so the index sees every removal. Re-derive the deletion's postcondition from `git status` immediately after the delete, before any later step builds on the tree.

**Why:** witnessed 2026-11-18 (playbook repo): pruning a stale untracked reviews mirror inside a run worktree with a `find ! -name` filter also deleted the directory's only two tracked review records (their names carried no keep-pattern token), surfacing as silent ` D` entries a `git status` read caught before finalize and restored with `git checkout --`; the same delete over a tracked-only directory would have been a history-visible loss caught only at the next tree-level inspection.

**See also:** #138 (checkers scope to the tracked set - the read-side twin of this delete-side rule).
## 479. The origins checker's --mark-covered operand is the PLAN path, not the backlog row

**Trigger:** a landing closeout runs `check_plan_origins_closed.py --mark-covered` during the execution flip and passes the backlog row path.

**Rule:** `--mark-covered` takes the plan file whose origins block names the rows to flip; passing a backlog row yields a silent `no origins; nothing to mark covered` pass with no flip applied. Re-read the flag's help text at use time and verify the flip landed (`Status:` retokenized, `Executed:` yes) before staging the rider.

**Why:** witnessed 2026-11-18 (playbook repo, review-fold-output-prevalidation execution closeout): two invocations passed the row path, both returned `OUTCOME: pass` while flipping nothing; the direct extract_coverage_origin_basenames probe against the plan text parsed the origin fine, isolating the operand mismatch.

**Principle:** Family H
## 484. Load the Plans Phase 0 Module at Authoring Start; the Entry Freeze Is Its Duty

**Principle:** Family unclassified

**Why:** witnessed 2026-11-19 (playbook repo, the interactive `$maintenance author` run for codex-incomplete-run-owner-status-unavailable): the session followed the authoring blueprint's duty list (claim, gates, worktree, plan) and never loaded the plans skill's `phase-0-placement.md`, whose body owns the prompt-log entry freeze the blueprint does not restate; the freeze surfaced only at the completion-claims boundary, which verifies the `Frozen:` line on the default branch, and had to be written late as a primary-checkout log write under the done lock. The completion boundary caught it - the boundary's freeze read is the reason the miss was recoverable - but a mid-authoring peer prune or a stale-takeover walk in the window would have raced an unfrozen entry.

**Rule:** at any authoring session start on this repository, load the plans skill's Phase 0 module (`agents/skills/plans/phase-0-placement.md`) before the claim write, not only the payload blueprint; the entry freeze for the picked prompt-log entry is that module's Phase 0 duty, and a claim create without its matching freeze line is an incomplete Phase 0, to be repaired as soon as noticed by one targeted freeze edit under the log's write-boundary lock, never by restarting the run.

## 485. Run the Public Hygiene Scan on Ported Host-Local Script Bytes at Port Time, Not at Review Time

**Principle:** Family unclassified

**Rule:** when porting a host-local script (anything under `~/.claude/`, `~/.codex/`, or another machine-private home) into the repository, run the public hygiene scan over the ported bytes immediately after the port, before the intermediate review reads them; a verbatim port carries the host's company-specific literals, and the reviewer's time is better spent on behavior than on catching a leak the scanner catches mechanically.

**Why:** witnessed 2026-11-20 (playbook repo, execution of `2026-11-15-pr-review-hook-skill-name-ownership` Task 1): the port of `~/.claude/scripts/pr-skill-reminder.sh` copied a comment naming a concrete company org/repo example verbatim; the implement worker's validation passed all behavior probes and the leak surfaced only at the intermediate review's hygiene run, costing a review round. One scan invocation at port time closes the class.

See also: `projects/.ai-playbook/python_guidelines.md` #43 (decode free-form subprocess output with errors="replace"); witness: a readiness probe crashed on a raw non-UTF-8 commit subject under strict text=True decoding (2026-11-20, checkpoint-anchor probe).

Second witness, same family, different gate (2026-11-20, completion pass over `2026-11-16-nondescript-orphan-lineage-backup-refs`): a peer landing appended three prose bullets carrying U+2014 into a backlog row; the em-dash gate (`check-no-em-dash.sh`) was skipped at landing time and the breach surfaced only at this run's intermediate review, the fix deferred to the completion fold. The rule generalizes beyond the hygiene scanner: run every text-policy gate your landing's own bytes are subject to at landing time, over exactly those bytes.

## 486. Completion-Pass Checkbox Receipts Live in Run Records, Not Beside the Tick

**Principle:** Family unclassified

**Rule:** in an execute-plan completion pass, checkbox receipts never ride the plan text beside the tick: the run logs, the review pass record, and the `task_boundary:` manifest row are the receipt homes. The task-scope digest binds the task section's bytes beyond the checkbox markers (`reconcile_execute_plan_handoff.py` normalizes only the `[ ]`/`[x]` markers), so an inline `(verified ...)` witness suffix breaks the launch-digest equality check at Step 1.3 and reads as a task-scope change.

**Why:** witnessed 2026-11-20 (completion pass over `2026-11-16-nondescript-orphan-lineage-backup-refs`): marking six checkboxes with natural inline witness annotations tripped the recorded-digest equality check; reverting to the completed-twins' plain `- [x]` flips restored equality. Step 1.3's "receipt recorded beside the tick" is satisfied by the boundary's durable records (implement log commands+head, manifest row commit sha), not by plan-body text; the archived twins' marker-only style is the convention of record.

See also: lesson 481 (flip before archive move), same completion-pass family.

## 487. Plan Validation Blocks Over Mutable State Verify Invariants, Never Live Values

**Principle:** Family unclassified

**Rule:** when authoring a plan's Validation Commands block over state that advances independently of the plan (a branch ref, a counter, a queue), verify the recorded state's internal invariants (before==after inside the record, ancestor and reachability relations), never comparing a live resolved value against a byte-recorded one. A `git rev-parse <branch>` equality check against a recorded sha passes only until the next unrelated landing, then reads red forever; a later completion pass over such a block classifies that single failure as time-bound known-red (recorded value verified ancestor of the live branch, invariant witnesses intact) instead of a fix scope.

**Why:** witnessed 2026-11-20 (completion pass over `2026-11-16-nondescript-orphan-lineage-backup-refs`): the block's base-ref check passed at execution (the row's 2026-11-17 outcome line) and failed the resuming session's fresh run with `current base ref main differs from recorded after`: main had advanced by ordinary landings while the executed state stayed untouched (before==after==d2c8b6015, match=yes, ancestor verified). The known-red classification resolved it, but the reddening check misfires at every future re-read of the archived record; invariant-shaped checks stay green.

See also: lesson 481 (flip before archive move), same completion-pass family.

## 490. Brace zsh Expansions Followed by a Colon; Unbraced, the Suffix Parses as a Modifier

**Principle:** Family unclassified

**Rule:** in zsh, an unbraced `$var:text` whose suffix starts with `:` applies zsh history
modifiers to the expansion (`$var:r` strips an extension, `$var:h` a path head), mangling
the argument silently. Brace every expansion followed by a colon
(`"${oid}:refs/heads/main"`), especially in fetch and push refspecs.

**Why:** witnessed 2026-11-20 (playbook repo, release replay): `git fetch "$mirror"
"$oid:refs/release-replay/final"` expanded as `$oid:r` plus the literal remainder, the
fetch targeted a mangled ref name, and the chain lost the worktree setup step behind it.
Witnessed again 2026-11-25 (playbook repo, an investigate emission's record re-derivation):
an unbraced `"$tip:agents/..."` object path expanded through the `:a` modifier into a
filesystem path and an unbraced `"$tip:scripts/..."` one aborted with `bad substitution`,
two retries before the braced `"${tip}:${path}"` form ran; the lesson was in the corpus
and was not recalled at the moment the command was built.

**Distinguishing from #184 and #330:** those cover missing word-splitting and
`=`-leading tokens; this is the third distinct unbraced-expansion trap: the modifier
parse.

## 524. Re-Derive Every Durable Reference A Run Authored Against The Run's Own Rider Deletions Before The Certifying Round

**Principle:** Family unclassified

**Rule:** when a run both cites files in durable artifact headers and deletes or moves files as landing riders, treat the rider set as a mutation the references must survive: before the round that certifies the bytes, re-derive every header token, front-matter path, and cross-reference the branch authored against the rider's deletion set, and drop or redirect any reference a rider consumes. A header line reformatted to a validator's token grammar mid-run is exactly the risk window: the reformatted tokens resolve at write time and die at rider time, and the mechanical gate then refuses after the round budget is spent. Sequence the riders after the header-and-validator closure, and let the final certifying round's byte range include the rider commit.

**Why:** witnessed 2026-11-24 (playbook repo, a plan-authoring run): the `Cause evidence:` header was reformatted to the readiness validator's token grammar (every token must be an existing repo path or commit; prose tokens fail as needs-operator), and the reformatted line cited the run's own design-input prompt entry; the landing rider that covered the origin rows and pruned the dispatch entry deleted that file minutes later, the readiness gate refused on the now-dead token, and two focused review rounds were spent re-certifying the one-line repair. The load-bearing ordering fact: the entry file is consumable by the landing by design, so it can never anchor a durable header token on a branch that carries its own deletion.

**See also:** #519 (author from the cited machinery bytes, not the design-input wording: the same design-input/consumable-file boundary, authoring side). No instruction-file citation: corpus-side discoverability only.

## 551. Sweep Dot-Prefixed Roots With rg --hidden or git grep

**Principle:** Family unclassified

**Symptom:** a citation or placement sweep over `agents/ AGENTS.md projects/` reports zero hits for a root that demonstrably carries matches, and the zero is recorded as a census fact.

**Mechanism:** `ripgrep` skips hidden directories by default, and this repository's shared guidelines root `projects/.ai-playbook/` is dot-prefixed, so every sweep whose pattern would match inside it silently returns nothing; the sweep's output looks like a complete, healthy empty result, not an error.

**Rule:** any sweep whose root set includes a dot-prefixed path in this repository (or any repo with dot-prefixed source roots) must pass `--hidden` to `rg`, or use `git grep`, and a census line that reports a root as zero-hit must say which tool form covered it. A reviewer verifying a sweep's completeness re-derives suspicious zeros with the hidden-aware form before trusting them.

**Why:** witnessed 2026-11-26 (playbook repo, execution run for the run-placement plan). The Task 4 contradiction sweep recorded "projects/ returned zero hits"; the Phase 3 correctness lens re-ran the sweep with `git grep`, found 28 real hits in `projects/.ai-playbook/development_lessons.md` (all history rows, so the disposition survived), and `rg --debug` printed the silent `Ignore(Hidden)` skip. The same artifact shaped the Phase 1 classification and both in-run reviews, which had sampled only matched lines. Cost: one review finding and a run-record correction; no missed operative text this time, but the sweep's guarantee was false as recorded.

**See also:** #391 (probe every named surface: the disk-check discipline over claimed coverage). No instruction-file citation: the fix is the sweep command form itself; corpus-side discoverability only.
## 561. A Parity Fixture Pins Its Storage Classes Per Row on Both Stores Before Its Comparison Counts

**Principle:** Family unclassified

**Rule:** a fixture that proves two paths return the same rows must first prove, inside the same test, what each row actually stored: assert `typeof()` (or the equivalent storage-class read) per row on every table of every affinity variant the fixture builds, and build the insert tuples in the INSERT statement's column order. A parity comparison over a mis-ordered or silently-converted fixture passes vacuously (empty against empty, wrong against the same wrong) and proves nothing.

**Why:** witnessed 2026-11-29 (playbook repo, exec run over the friction-audit store pushdown): the conservative-contract fixture's `session_input` tuples were written in the rows' natural order while the INSERT listed the columns reordered, so every timestamp landed in `session_id`, the table held zero pinned timestamp forms, the scan returned an empty delta, and the parity assertion passed on empty-vs-empty. The fixture's own typeof guard would have caught it but covered only one table of one store. The round-1 testing reviewer caught the misorder by inserting rows through the builder and reading the table back; the fold extended the typeof assertions to both tables of both stores and added a real-typed row just below a whole-millisecond since bound, which then exposed a real conservatism violation in the production clause (SQL dropped real rows the microsecond-rounding arbiter keeps) that the vacuous fixture had been hiding.

**See also:** #558 (a fix that claims input shapes runs those shapes through the fixed code), #423 (a review fold's input verifies against the source).

## 572. Keep Multi-Step Shell Workflows Out of Compounded One-Liners

**Principle:** Family unclassified mechanical discipline (a chain whose failure leg runs forward is not a guarded sequence).

**Trigger:** composing a multi-step agent workflow (a claim refusal that must stop everything, a worktree provisioning, a transfer-in, a marker refresh, a ledger append) as one shell call mixing `&&` and `||`, where a mid-chain step carries its own `||` fallback leg, or as one call whose continuation lines after a heredoc body run unconditionally.

**Rule:** shell `&&` and `||` have equal precedence and associate left, so `A && B || C && D` runs `C && D` whenever `A && B` fails, with the working directory unchanged; and a newline after a heredoc terminator starts a new command that no earlier `&&` guards. When a refusal step must stop the whole workflow, split the steps across separate tool calls or put the sequence in a small script file with explicit exits. After any interrupted compound call, re-derive the side effects from disk (ledger lines, markers, copies at the wrong root) before continuing.

**Why:** witnessed 2026-11-29 (playbook repo, this session's worktree provisioning call and its corpus-append retry minutes later): the `git branch` claim refusal of an occupied target stopped nothing past the `||`; the fallback legs ran at the primary checkout (an identical-file copy error, a stray deliverables ledger append, a marker keyed to the wrong root), and the ledger lines the cleanup sed removed turned out to be a peer session's pre-existing records, requiring a restore. The re-run of the corpus append repeated the shape: the marker refresh's usage error did not stop the heredoc-following commands from reporting success on an unappended file. The `||` leg inventory was derivable from the one-liner itself; the miss was composing the workflow that way at all.

**See also:** Lesson 431 (read the state trigger before acting); no instruction-file citation: corpus-side discoverability only.

## 573. Verify a Landing-Boundary Suite Failure Solo Before Retrying the Full Inventory

**Principle:** Family unclassified

**Trigger:** a squash landing's full required-suite command fails on suites unrelated to the landed diff, at a landing boundary under host load; composing the landing's test command for a docs-only or narrow-diff branch.

**Rule:** before any retry, rerun each non-passing suite solo (single process, no worker pool) on the same branch tip; treat solo-green as a load flake and land with the scoped changed-paths command set the done skill's Step 3 sanctions ("the repository's own required tests for the changed paths") instead of a blind full-inventory retry. The landing helper does not auto-retry test failures (its one retry covers rebase and merge refusals only), so every blind retry is a fresh multi-minute roll of the same dice. When an earlier full inventory already passed on the same bytes, the scoped set is sufficient landing evidence; record the flake diagnosis beside the landing receipt so the corpus's flake row gains the witness.

**Why:** witnessed 2026-11-29 (playbook repo, one authoring session landing five plans): the first landing's attempt one failed on two unrelated suites (the land-squash suite timed out at the 60 second per-script budget under eight-worker contention; the required-suite runner's own self-test suite misclassified a passing shard), both green solo immediately after; the blind second attempt passed, costing about two minutes. The day's second landing burned two more attempts on a third distinct flaking test in the same runner self-test suite (green solo in 1.3 seconds) before the scoped set landed it in one pass. Across the day, four full-inventory attempts produced four distinct flake signatures while every focused rerun was green; the scoped-command landing was the only attempt that ran once and passed. The runner-side defect class is tracked in docs/history/backlog/2026-11-26-required-suite-shard-accounting-flake.md; this lesson is the landing-side discipline that stops paying for it.

**See also:** #386 (authoring-time sweeps front-load gate failures; this is the landing-boundary species: front-load the scoped suite instead of re-rolling the full inventory). No instruction-file citation: corpus-side discoverability only.

## 574. Amend the Branch Tip Message Before Re-landing a Stopped land_squash

**Principle:** Family unclassified

**Trigger:** recovering a stopped `scripts/land_squash.sh land` attempt (rebase conflict, test refusal) and re-landing after resolving main-side drift.

**Rule:** `land` composes the landing commit's message verbatim from the branch tip and lands committed bytes only. Put the intended landing-claim subject on the tip BEFORE the first attempt. After a stopped attempt, re-derive the tip message before re-landing: failed attempts leave the branch consolidated into one squash commit, so the tip's subject is the last fold's or rider's subject, never the landing's, and fold history is flattened (verify content with `git diff <base>..HEAD --stat`, not the commit list). When main moved underneath, rebase the consolidated branch onto main; the expected conflict class is delete-vs-modify on files the run itself deletes (its pruned dispatch entry, its covered origin files), and a peer's content repair of a file whose lifecycle ends at the landing resolves as deletion.

**Why:** witnessed 2026-11-30 (playbook repo, plan-authoring run): the first `land` stopped twice on one delete-vs-modify conflict and left the branch consolidated; the drift rebase replayed a single commit carrying the rider's subject, and the landing went out only after the tip message was amended. The tip-subject mechanic's standing witnesses are the two 2026-11-23 payload-subject landings; this row is the surviving-practice write-down the 2026-11-23 remediation arm authorized (docs/history/backlog/2026-11-23-landing-mechanics-corpus-drift.md), the committed-bytes contract its 2026-11-26 witness. Witnessed again 2026-12-04 (playbook repo, plan-authoring run, first attempt, no stop): a branch whose every commit carried the `wip:` checkpoint marker landed with the first checkpoint's subject on the default branch. The helper takes the tip message verbatim and falls back to the branch's first commit subject only when the tip starts with `wip:`, so an all-checkpoint branch keeps a checkpoint subject either way. The rule's first sentence covers this shape: put the landing subject on the tip before the first attempt, by one final non-checkpoint commit on the authoring branch. Witnessed again 2026-12-09 (playbook repo, three squash landings in one maintenance arc): receipt lines a landing's contract required rode earlier rider commits' message bodies. Each landing came out carrying only the tip's subject line, so the receipts were missing on the default branch. The repair was a guarded message-only amend of the landing tip, run only while `git rev-parse HEAD` still named the landing sha. The fix is the rule's first sentence applied to whole message lines: a receipt a landing must carry sits on the branch tip's message body before the first `land`, not in an interior commit.

**See also:** #573 (the same stopped-landing boundary's test-failure discipline; this is the message-and-branch-state species). No instruction-file citation: corpus-side discoverability only.

## 575. Byte-Balance Gates Measure at Char Level on Single-Line Paragraphs

**Principle:** Family unclassified

**Trigger:** an execution run must satisfy a per-file byte-balance or byte-budget constraint over docs whose paragraphs are single long lines (the maintenance skill and directive files), and the balance evidence comes from a git diff.

**Rule:** measure the balance at character level (difflib opcodes over `git show HEAD:<file>` versus the working bytes, replace counted on both sides) and record those per-file figures as the gate evidence. Line-based accounting (`--numstat`, added/deleted line counters) mis-measures both sides on whole-paragraph lines because an edited paragraph swaps its full line length, so the line view can hide or invent the payment a bytes-priced duty needs.

**Why:** witnessed 2026-11-30 (context-wall plan execution, four skill/directive files): the first line-based accounting overcounted both sides and was discarded; the char-level pass produced the recorded figures and showed the two condensation passes the byte duty actually required.

**See also:** #374 (budget the balance across all tasks at authoring), #336 (price the criterion against the mandated contract).

## 576. Audit Byte-Pay Deletions for Operative Weight, Not Only Story

**Principle:** Family unclassified

**Trigger:** an execution run pays a byte-balance constraint by condensing existing text in the touched file, and the diff's deletion side must be defended at review.

**Rule:** before paying with a deletion, audit every deleted span for operative weight: witness narratives, duplicated parentheticals, and restatements resolvable from their cited homes are payment; a deleted imperative (an instruction telling an actor how to treat a case) is not. Restore lost imperatives in compressed form (a parenthetical clause often suffices) or accept and name the loss in the landing record.

**Why:** witnessed 2026-11-30 (context-wall plan execution, r1 review): five of six deletion hunks were pure restatement removals, but one retired the live instruction to treat a retracted attribution as superseded wherever quoted; the retraction sentence alone still implied it, yet no text instructed the triager. The review restored four words.

**See also:** #575 (measure the balance at char level), #374 (budget the balance across tasks at authoring).

## 577. A Dissolved Disposition Name May Still Live in the Owning Tool's Emitted Vocabulary

**Principle:** Family unclassified

**Trigger:** an operative-text rewrite dissolves a named disposition while the script or tool the rewritten text governs keeps emitting the dissolved name in machine-readable output.

**Rule:** when a skill-text rewrite dissolves a disposition name, grep the owning tool's emitted vocabulary (exit-code maps, JSON verdict strings, help epilogs) for the dissolved name in the same change; a live script-side label the corpus no longer defines needs an explicit read-as mapping clause (or a paired script-side alias) so a consumer parsing the field the text points at cannot implement the dissolved behavior.

**Why:** witnessed 2026-11-30 (dispatch-threshold-work-to-wall plan Task 1 intermediate review): the rewritten exit-3 clause renamed the unfit reading below-threshold-only, but the unchanged probe script's exit map, JSON verdict string, and help epilog still read defer-reset and deferred to the window end; a dispatching session reconciling the JSON label against the corpus could have recreated the dissolved fire-past-reset deferral the plan existed to kill. Caught as an in-diff carve-out; fixed with a one-clause label mapping, byte-paid.

**See also:** #576 (audit byte-pay deletions for operative weight).

## 578. A Multi-Instant Rule Needs Its Consequence Scoped Per Instant

**Principle:** Family unclassified

**Trigger:** a rewritten rule names several check instants (for example the proposed fire instant, the dispatch moment, and a pricing-deferred slot) and attaches one shared consequence sentence.

**Rule:** when a rule names multiple check instants, scope each consequence clause to its named instant (or cross-name the sibling clause that owns the other instants); a generic consequence lets a reader apply the wrong disposition at an instant the rule also names, and the dissolved reading survives at that instant even though the primary home is correct.

**Why:** witnessed twice in one run (2026-11-30, dispatch-threshold-work-to-wall execution): the quota-leg home and then the Step 4 home both gave exit 3 / below-threshold a single consequence covering the fire instant and the pricing-deferred slot, so the slot reading still yielded the dissolved fire-past-reset deferral until review scoped each consequence per instant.

**See also:** #577 (a dissolved disposition name may still live in the owning tool's emitted vocabulary).

## 579. A Witness-Suite Red That Fails at the Merge-Base Is a Fork-Point Artifact When Main Already Carries the Fix

**Principle:** Family unclassified

**Trigger:** a witness-pinned suite fails at a run's branch tip while the branch's own commits touch neither the pinned record nor the suite, and the branch forked before a main-side fix landed.

**Rule:** before re-pinning a constant, adjudicating the red as pre-existing-and-accepted, or widening the branch's scope to carry the fix, run the fork-point forensics: confirm the failure exists identically at the merge-base, confirm main has already landed the fix the red demands, and confirm a clean scratch merge of main into the branch turns the suite green. When all three hold, the red is a fork-point artifact and the landing merge alone resolves it; record the forensics and move on.

**Why:** witnessed 2026-11-30 (dispatch-threshold-work-to-wall execution): test_quota_wall_doctrine's two D-18 record-drift failures at the branch tip were re-derived by three consecutive review rounds before the final pass's testing worker proved the failure predates the branch, main's operator-sanctioned constant join already landed, and a scratch merge of main turned every suite green - three rounds of avoidable re-derivation for a red the merge would close.

**See also:** #473 (join the pinning constant in the same change), #576 (audit byte-pay deletions for operative weight).

## 580. A Plan Prompt's Verification Arm Must Be Run Before the Prompt Lands

**Principle:** Family unclassified

**Trigger:** authoring or revising a plan prompt, backlog row, or investigate entry whose verification instruction names test suites and a runner command.

**Rule:** Run each prescribed verification command form once, in the authoring checkout, before the entry lands. Scope unittest runs to suites that are unittest-style; for pytest-style suites on a host without pytest, prescribe grep-for-named-tests byte-unchanged confirmation instead. A keep-verification arm whose command errors outright invites the executing turn to improvise tooling or misreport the gate as done.

**Why:** witnessed 2026-12-01 (playbook repo): a re-scoped prompt entry closed with "verify each touched suite with focused unittest runs", but one named suite is pytest-style (module-level tests, tmp_path fixture); the prescribed run errored (ModuleNotFoundError: pytest, absent on the host), and unittest would have collected zero tests from it. The other five named suites were unittest-style and load cleanly; the arm was re-scoped to the two edited suites plus grep confirmation for the four verification-only suites.

**See also:** #198 (unittest under-collects plain-function suites; that lesson's pytest remedy still needs the runner installed).

## 581. A Plan's Byte-Reduction Target Must Be Priced Against Its Own Mandated Additions

**Principle:** Family unclassified

**Trigger:** authoring or reviewing a plan whose evaluation criteria or a task checkbox orders a net byte reduction (or any shrink target) on the edited file.

**Rule:** before certification, sum the plan's mandated additions (new predicates, pointers, and exemptions its checkboxes require) against the mass its own constraints authorize for deletion; when the additions exceed the authorizable deletions, the target is unreachable, so set the floor explicitly (or convert the target to the machine-checked lean claim, for example non-test lines) instead of leaving a checkbox the execution can only fail or silently reinterpret.

**Why:** witnessed 2026-12-01 (playbook repo, plan-file-move-destination-check execution): the plan ordered a net byte reduction while mandating a new file-move predicate with an owning-checkout conditional, two exemptions, a lesson pointer, and a pre-review connection sentence; maximal authorized compression still flooried at +89 bytes (lines -3), the deviation was adjudicated acceptable-with-record across the intermediate and Phase 3 reviews, and the enforcing budget gate stayed 0 blocking, so three review surfaces spent their rounds on an arithmetic fact the authoring pass could have computed in one line.

**See also:** #576 (audit byte-pay deletions for operative weight), #336 (owner).

## 593. Verify a Duty's Session-Class Binding Against the Load Graph

**Principle:** Family H A duty sentence reaches only the session classes whose load graph references its home file; binding a duty to a class no loaded file reaches is an unachievable acceptance claim, and narrowing the enumeration to a plausible-sounding set can repeat the same defect.

**Trigger:** authoring or reviewing a plan that lands a duty sentence naming the session kinds it binds (scheduler turn, dispatched child, in-session run), or folding a review finding whose proposed repair narrows a duty's audience.

**Rule:** before pinning a duty's audience, trace the delivery graph mechanically: which files reference the duty's home, and which files each named session class actually loads. Pin delivery in a file every bound class reaches (a writer-mode module consulted on every state write beats a child-blueprint duty set); when one home cannot reach all classes, pin dual delivery, one sentence per reachable home, and keep the acceptance claim at full scope. Never accept a fold's narrowing without re-running the same graph check on the narrowed set.

**Why:** witnessed 2026-12-03 (playbook repo, plan review r2/r3 of the silent-carrier-exits plan): r2 blocked on the exit-note duty binding "scheduler turn" while its home `agents/skills/maintenance/duties-core.md` is loaded only by the three child templates (zero references in `agents/skills/maintenance/SKILL.md` or any scheduler-turn module). The review's own repair, narrowing to "dispatched child and in-session run", repeated the defect: in-session runs also load no file naming duties-core. The sound fold pinned dual delivery (duties-core.md for the dispatched child, a state-file.md writer-mode delivery sentence for the classes no loaded file reaches). Same round priced the sibling trap: a keep-cap's prose home decides which task's file set must carry the verifier mirror, because the state file's mirrored-contract sentence rides keep-cap changes in state-file.md and survey-arms.md only.

No instruction-file citation: corpus-side discoverability only.

## 594. A Landing That Touches a Primary-Dirty Path Needs the Restore Step Stated After the Rescue Commit

**Principle:** Family D Git's fast-forward overwrite check compares the working tree against HEAD, not against the incoming blob, so a landing whose diff touches a path that is dirty in the primary checkout is refused even when the uncommitted content equals the incoming content; a plan whose task lands such a path must state the restore-to-HEAD step between the rescue commit and the landing, with the rescue-first ordering load-bearing in the text.

**Trigger:** authoring or reviewing a plan task that carries primary-checkout working-tree bytes onto a task branch and then lands that branch, while the primary checkout still holds the uncommitted edit at the same path.

**Rule:** when a plan rescues primary-checkout bytes by committing them verbatim on a task branch and lands the branch with the squash-landing helper, add an explicit step that restores the path in the primary checkout to HEAD after the rescue commit and before the landing. State the ordering as the load-bearing part: the rescue commit happens first, so the restore destroys nothing. Never assume content equality lets the merge pass: git refuses the merge on the dirty path and the helper stops on its uncommitted-changes guard. The restore runs in the primary checkout and commits nothing there, so the worktree-first policy stays intact.

**Why:** witnessed 2026-12-03 (playbook repo, plan review r1 of the answer-recording placement plan): the plan's Task 1 carried the primary checkout's uncommitted answer-field edit onto the task branch and landed the branch, and the r1 implementation lens reproduced the refusal in a throwaway repo. The fast-forward merge failed with the local-changes error even with matching content, and the helper stopped on its primary-uncommitted guard (scripts/land_squash.sh:99-102). The fold added the restore step between carry and land, and the r2 fold-diff round verified the ordering and the script mechanics line by line.

No instruction-file citation: corpus-side discoverability only.

## 595. A Record Citing a Tool's Report Re-Derives the Tool's Visible Output Classes First

**Principle:** Family H before a durable record cites a tool's report as the witness of a condition, run the tool or read its source to establish which classes it can actually report; a citation of a report the tool structurally cannot produce is a misattribution, and a verification step built on such a citation cannot fail, so it verifies nothing and must be swapped for a discriminating check.

**Trigger:** writing a plan narrative, backlog row, Done-when clause, or entry that names a checker's or digest's output as evidence, and folding or reviewing a finding about such a citation.

**Rule:** derive the tool's visible classes from its source or a live run before citing its output: name the file set the command reads and the rows it can print. When the cited subject sits in a class the command excludes, reword the witness to a form a probe can actually produce (a landed-blob read, a grep against the cited bytes) and replace the citation-based gate with a check that fails on the defect it claims to catch. Keep the excluded-class command only for the general sanity range it really covers, and say so at the citation site.

**Why:** witnessed 2026-12-03 (playbook repo, plan review r1 of the answer-recording placement plan): the plan's Before narrative attributed the empty-answer witness to the residue digest, and a Done-when clause expected the digest to report no empty-answer row for the witnessed file. The tool's residue computation excludes every file already under the answered folder (scripts/cause_check.py:479-485), so the clause passed both before and after any fix, and the narrative named a report the digest cannot produce; the origin row carried the same misattribution. The fold reworded the witness to the landed blob, readable with git show, and swapped the clause for a discriminating grep. Same family as the vacuous-window witnesses of lesson #508 and the record re-derivation fence the investigate skill owns for entry writes; the distinguishing shape is that the tool runs and reports normally, and only the cited class is outside its view.

No instruction-file citation: corpus-side discoverability only.

## 596. A Plan Adding a Text Gate Over an Existing File Measures the File's Current Bytes First

**Principle:** Family H a plan task that adds a text gate over an existing surface must run that gate on the surface's current bytes before the command is pinned in the plan; a gate whose pre-existing content already fails cannot pass after the change, so the pinned validation command either blocks the executor on unrelated text or invites silently dropping the operand.

**Trigger:** authoring or reviewing a plan whose validation commands or task gates name an existing file as a gate operand, especially when a review fold proposes widening a gate's operand class to a surface the change does not own.

**Rule:** before pinning the gate, run it on the named operand's current state. When pre-existing content fails, scope the plan's gate to the surfaces the change actually touches, per the Done-when range, and record at the gate site why the wider operand is excluded; fixing pre-existing violations is a separate decision with its own scope, never a silent inheritance into this plan's acceptance set. An empty operand class (a gate over files the task never touches) is the sibling defect: pin the concrete path or drop the bullet.

**Why:** witnessed 2026-12-03 (playbook repo, plan review r1/r2 of the answer-recording placement plan): r1 flagged a task gate prescribing the sentence-length check over an operand class the task never touches, and offered scoping the gate to the touched skill file as one fix. Measurement before the fold showed the skill file's pre-existing prose already holds two sentences over the 25-word cap, so scoping there would have pinned a gate that fails on arrival for text this plan never wrote. The fold pointed the gate at the answered question file per the Done-when line and recorded the exclusion reason, and the r2 fold-diff round verified no empty operand class remained and the measured exclusion was carried into the plan text.

**See also:** #592 (an authoring surface names every landing gate its artifact meets). No instruction-file citation: corpus-side discoverability only.

## 598. A Resumed Plan Authored Before a Later Rider Convention Derives Its Riders at Landing Time

**Principle:** Family B landing-closeout riders bind the landing to the conventions in force at landing time, not to the plan's own task list; resuming a plan authored before a convention existed means the run derives and executes the riders itself.

**Trigger:** landing a resumed or older-era plan whose task list predates a landing-closeout rider duty (dispatch-entry retirement, origin-row binding, plan-archive riders).

**Rule:** before landing a plan the run did not author under the current convention set, re-derive the current rider duties from the owning skill text and run each against the landing's content: a task list that predates the duty does not exempt the landing, and the missing riders join the landing or land as their own rider commit rather than stranding the dispatch entry or leaving the origin row unbound. Re-check the prompts tree and the origin row's binding after the landing as the cheap detection pass.

**Why:** witnessed 2026-12-03 (playbook repo, an authoring run resumed a 2026-11-28-era plan stranded at its review cap): the plan's task list predated the landing-closeout rider convention, so its landing carried no dispatch-entry retirement and no origin-row plan binding; the gap surfaced at the post-landing survey (the entry still standing under the prompts tree, the row unbound) and both riders landed afterward through a separate rider mini-worktree, doubling the landing cycle. Same family as lesson 55 (compose riders before the landing critical section); the distinguishing shape is that the plan's own task completeness is not the rider source, the current convention is.

**See also:** #55. No instruction-file citation: corpus-side discoverability only.

## 597. The Scheduler State Write Lock Yields the Lock Path; the Body Reads and Replaces the State Path

**Principle:** Family H a critical-section context manager may yield a sentinel artifact rather than the protected resource; the protected body must read, mutate, and atomically replace the state path it passed in, never the yielded path.

**Trigger:** writing or reviewing a `with scheduler_state_write_lock(state_path, operation=...)` body, or any lock-keeper helper whose yielded value is the lock file rather than the guarded file.

**Rule:** inside the with-block, read the state from the same path expression the lock call received, append or mutate in memory, write a temp file beside it, and `os.replace` the temp onto that same state path. Treat the yielded value as the lock's own artifact: diagnostics only, never read as state, never a write target. The misread fails silently at the read when the lock file carries metadata JSON, surfaces only at the next state read (a count that cannot be right), and the misdirected replace lands in a file whose corruption is invisible to the guard that asked for the lock.

**Why:** witnessed 2026-12-03 (playbook repo, authoring-lane closeout): the closeout body read the yielded lock path, whose file held the lock's held-status metadata JSON, so the append landed on a metadata-shaped dict (children count printed 1 against 19 expected) and the following `os.replace` replaced the lock file's content mid-hold with the stub state while the real scheduler-state.json was never touched; the release write then went to the now-unlinked inode. Repair: restore the lock file to its released-metadata shape, re-run the body against the state path, and verify the appended entry by rereading the real file. Re-witnessed 2026-12-09 (playbook repo, a paused exec closeout): the body again wrote through the yielded lock path mid-hold. The real state file stayed intact; repair restored the released-metadata shape and rewrote the entry against the explicit state path. See also: #423 (re-derive every identifier from disk before precision-critical steps). No instruction-file citation: corpus-side discoverability only.

## 599. Ticking Plan Checkboxes Adds a Word per Checklist Item and Can Cross a Word Ceiling

**Principle:** Family F progress-marking edits are content edits to a prose gate's input. The `[x]` token adds one word per checklist line, so an item sitting at the ceiling crosses it at tick time.

**Trigger:** running `check_sentence_length.py` over a plan file right after ticking its checkboxes, when the same bytes passed pre-tick.

**Rule:** when the gate fails only on lines the tick touched, treat the tick as the cause. Tighten the touched line by one word (drop a filler such as the list "and"), re-run the gate, and record the deviation beside the boundary row. Never untick to satisfy a prose gate; never rewrite untouched plan prose. For a multi-word overshoot, split semantics-preservingly at a clause boundary (a colon before a given clause becomes a period), and locate the misses with the gate's own tokenizer, since paths and hyphen compounds count as many words and naive whitespace counts undercount exactly those lines.

**Why:** witnessed 2026-12-03 (playbook repo, exec on plan-format-stale-readiness-gate-claims): the plan passed at base bytes (0 over 25). The tick pushed line 124's item from 25 to 26 words with the `[x]` token; one dropped filler word restored pass. Witnessed again 2026-12-04 (playbook repo, exec on primary-resolution-landing-checkout): the tick pushed five at-limit checkbox items to 26 words at once, and the first fix round missed three over-limit lines located by naive counts that the gate's tokenizer counts differently; pre-counting the marked text with the gate's own regex reached exit 0 without dropping a clause.

**See also:** none. No instruction-file citation: corpus-side discoverability only.

## 600. The Sentence Splitter Breaks Only at a Terminator Followed by an Uppercase Letter

**Principle:** Family unclassified

**Trigger:** editing or reviewing prose a sentence-length gate checks, when the edit extends a line whose tail carries a lowercase continuation clause.

**Rule:** a sentence ends only at a period, question mark, or exclamation mark followed by whitespace and then an upper-case letter, quote, bracket, or backtick. A lowercase word after a terminator never starts a new sentence, and a semicolon never splits one. When a rewritten span ends before a byte-protected lowercase clause, keep the lead clause at three words or fewer. Verify the over-25 count against the base bytes instead of trusting per-sentence counts.

**Why:** witnessed 2026-12-03 (playbook repo, exec on same-runtime-idle-listing-work-conservation): a rewritten fail-closed span ended with a seven-word clause before the byte-protected lowercase exception sentence. The checker counted the merge as one 29-word sentence, a new over-25 hit on an otherwise clean delta. A reviewer's suggested one-sentence reshape measured 39 words the same way. Three-word leads and a base-versus-head over-25 comparison restored a zero delta.

**See also:** 599 (tick-token regression); none further.
## 614. A Path Token Burns Several Words of the Sentence-Length Budget

**Principle:** Family unclassified

**Trigger:** drafting or tightening prose a sentence-length gate checks, when a clause cites repo paths, file names, or dotted flags.

**Rule:** the word counter splits on underscores as well as dots. `development_lessons.md` counts as three words, `check_sentence_length.py` as four. A three-segment repo path counts as five. Put path citations at the sentence end. Name a file once instead of re-citing its path. Measure the count with the checker after edits, not by eye.

**Why:** witnessed 2026-12-06 (playbook repo, an investigate emission): a Terms sentence citing `est_` and two dotted names measured 27 words while reading as one line. Moving the term definition first and splitting the enumeration at a path citation brought the retell under the gate.

**See also:** 600 (the splitter breaks only before an uppercase letter); no instruction-file citation, corpus-side discoverability only.
## 608. Gate a mutating step on the gate's own captured exit code, never a pipeline tail
**Principle:** Family H (shell rc discipline): a chain's exit status is the status of its last element.

**Trigger:** chaining a commit, landing, or any mutating step after a gate command whose output is piped through a formatter or summarizer (`gate | tail`, `gate | head`), or chained with a statement separator.

**Rule:** capture the gate command's own exit code before any mutation (`gate ...; rc=$?`, or `set -o pipefail` when a pipeline is unavoidable), then gate the mutation on `test "$rc" -eq 0`. A pipeline's `$?` is its LAST element's status, so `gate | tail -2 && commit` reports the summarizer's status, not the gate's: a red gate lands green. Never separate a gate from its mutation with a separator either; both shapes swallow the same signal at the moment discipline matters.

**Why:** witnessed twice in one repository: a red test suite was committed because the suite command was piped through a summarizer before the `&&` commit, and earlier a hygiene scan's failing status was chained into a commit with a separator. Both commits carried failing-gate changes. The fixed shape captures `rc` from the gate itself and makes the commit conditional on it; the summary tail stays for human output only.

Third witness (2026-12-18, playbook repo): a chained `archive-check && ...` let the archive move run after the check returned 1, and the summary reported the move as a success. The check's own exit code, captured before the move, is the gate.

**See also:** #38 (owner).

## 609. A review fold that tightens a reader predicate lands its writer in the same fold
**Principle:** Family C a read predicate is only as real as the writer that satisfies it.

**Trigger:** a review fold adds or tightens a join, precondition, or match that a consumer evaluates against records another component must produce.

**Rule:** when a fold tightens what a reader demands, grep the producing side in the same fold. If nothing writes what the reader now requires, land the writer obligation in the same change or relax the reader; state the writer in the operative sentence, not only the match shape. After the fold, walk one happy-path record end to end through the new predicate before certifying.

**Why:** witnessed in a plan-execution review: a fold tightened a claimant-join to require a lineage key on the matched row, but the claim path never wrote that key. After any claim the join matched zero rows, so every matched record resolved unknown-held forever; with retention protection the held record became an immortal victim that could saturate later writes. The next review round caught the contradiction; the fix landed the writer obligation beside the tightened predicate.
## 610. Read session context from the runtime store's labeled usage rows, not a message proxy
**Principle:** Family H prefer the labeled counter the runtime already persists over reconstructing an estimate from raw content.

**Trigger:** a boundary context reading feeding a budget-gate decision in a runtime that persists per-turn usage rows in a session store.

**Rule:** when the store exposes per-turn usage rows, read the context estimate as `computed_total_tokens / model_request_count` on the latest completed turn (a labeled per-request average), falling back to a content proxy only when the rows are absent. Verify the row exists before trusting any number, and label the estimate with its source when a gate consumes it.

**Why:** witnessed on a boundary reading: a character-count proxy over message rows returned nothing (schema drift between store versions), while the usage table gave a direct per-request reading on the deciding turn. That reading tripped the ceiling and parked the next unit at a safe boundary instead of starting work that would have walled mid-task; the parked unit carried a payload copy and named discharge actors, so the next slot resumed it cleanly.

## 613. Sync the Lessons-Corpus Index Line in the Same Change as the Entry Rewrite

**Principle:** Family unclassified

**Rule:** when a lesson entry's heading changes, update its index line in the corpus index in the same change. The index is the machine-parsed discovery surface, and a stale title teaches readers the retired contract at the layer they scan first.

**Why:** witnessed 2026-12-06: the #104 rewrite renamed the heading and retired the gate statement, and the index line kept the retired title. Three review workers flagged the drift independently; one classed it a same-diff contradiction, and the fix cost a follow-up correction landing. The same-change index convention was already witnessed in the index-maintenance history.

## 617. Add the Promoted Plan to the Answered Question's for-List; Routing Frontmatter Is Not Answer Bytes

**Principle:** Family unclassified

**Trigger:** a plan citing an answered question as its Operator decision fails the readiness oracle with "does not list ... in its for: list" because the question predates the plan and its `for:` names only the origin row.

**Rule:** the authoring session that promotes an answered question's row adds the new plan path to that question's `for:` list in one targeted frontmatter edit, keeping the row entry and never touching the answer bytes. The `for:` list is machine-read routing metadata, and the consumption arm's routing decision is exactly what the field records.

**Why:** witnessed 2026-12-06: the session-rem windows question was asked and answered against its backlog row before any plan existed; the promoted plan's oracle failed needs-operator, and the answer's approval was real but unreadable to the gate until the `for:` addition landed on the authoring branch. Editing an answered history file looks forbidden until the answer/field distinction is drawn; the error message names the missing listing but not the sanction.

## 619. Land From Inside the Worktree and Verify the Base Tip Before Teardown

**Principle:** Family unclassified

**Trigger:** landing a worktree branch through `scripts/land_squash.sh` from a scripted loop that also tears the worktree and branch down.

**Rule:** run the landing helper from inside the placement root (`cd <worktree> && scripts/land_squash.sh land <task-branch> --base main`), the form the done skill pins as "run from the placement root". Never hand the script to `git -C <worktree>`: git reads the script path as a subcommand name, the helper never runs, and the loop's teardown step then removes a worktree and deletes a branch that never landed. Between the landing attempt and any teardown, re-derive the base tip from disk and treat an unchanged tip as not-landed, never as success by absence of a crash; delete the branch only after the base tip carries the landing.

**Why:** witnessed 2026-12-06 (playbook repo, a maintenance run's disposal loop): the landing was scripted as `git -C "$wt" scripts/land_squash.sh land ...`, git refused the unknown subcommand, and the pass's teardown force-removed the worktrees and deleted the branches while main stayed untouched. Nothing was lost: the payloads were re-derivable, and the loop re-ran with the `cd` form. The misparse's exit status was not the catch; comparing the base tip before and after the pass was. See also: #34 (re-derive landing-helper invocation from the documented contract), #264 (route landings through the helper), #574 (re-landing after a stopped attempt), #200 (lane liveness before teardown).
## 640. Re-verify the Branch Base Still Sits on the Base Branch Before Re-invoking a Stopped land_squash
**Principle:** Family unclassified

**Trigger:** re-landing after a stopped `scripts/land_squash.sh` attempt when the base branch's history was rewritten between attempts (a release, an identity repair): the merge-base regresses to an old commit, and the helper's internal squash lands on that stale base.

**Rule:** after a stopped `land` attempt, verify the branch's base is still an ancestor of the base branch (a fresh merge-base read, or the base commit still resolving on the base branch) BEFORE re-invoking the helper. A stopped attempt leaves the branch consolidated into one squash commit (#574). A base-branch history rewrite makes that consolidated commit's parent unreachable from the new tip, so the helper's merge-base read falls back to a months-older commit and the retry squashes the whole interim diff into one mega-commit that conflicts on every replayed file. The recovery that works: extract the run's delta against the pre-run base (`git diff -M <old-base> <old-tip>`), recreate the branch at the rewritten tip (`git checkout -B <branch> <base-branch>`), apply the patch with `git apply --index`, commit once, and land from that pristine state. Never rebase across the rewrite: the replay resurrects content-equivalent commits and conflicts on unrelated old files.

**Why:** witnessed 2026-12-07 (playbook repo): a sanctioned landing stopped on a pre-existing base red (the helper left the branch consolidated on the then-current tip), and a release rewrote main before the retry. The re-invocation computed a months-stale merge-base, produced a whole-interim-diff mega-commit, and stopped on conflicts twice; the delta-patch rebuild applied clean on the rewritten tip and landed on the next attempt. #574 owns the consolidated-branch discipline for normal drift; #491 owns direct base-branch writes after a rewrite; this row owns the branch-landing helper interaction where the two meet.

**See also:** #574 (stopped-landing branch-state and tip-message discipline), #491 (re-land after a peer history rewrite). No instruction-file citation: corpus-side discoverability only.

## 641. Exclude the Actor's Own State Record from a Re-derivation Predicate That Authorizes the Actor's Terminal Action

**Principle:** Family unclassified

**Trigger:** designing a takeover, release, or self-heal action where a session re-derives a liveness predicate (a holder is dead) over state records whose binding join includes the acting session's own entry.

**Rule:** the predicate's binding join must exclude the acting session's own pending record (and its own session id) and bind the counterpart's deadness to the counterpart's own evidence. A join that includes the actor's own live record makes the terminal action unreachable on the primary dispatched path: the actor's own entry targets the same resource and stays nonterminal through the action, so the classification can never fire. Dropping the liveness check instead swings to the opposite failure (deleting a woken holder's resource), so the fix is the explicit exclusion, not a weaker check; name the exclusion at the action site, and keep every by-reference mirror of the mechanics wording the exclusion completely. Mirror sites of record (2026-12-07): the executor claim step's takeover release (`agents/skills/maintenance/template-execution.md`, EXECUTION CLAIM), the authoring claim step's refusal carve-out (`agents/skills/maintenance/template-authoring.md`, BRANCH CLAIM), and the guards' occupancy arm (`agents/skills/maintenance/guards.md`, the Branch arm's stalled-claim clause, inheriting the consult's re-derivation wording with no exclusion of its own).

**Why:** witnessed 2026-12-07 (playbook repo): the stalled-claim takeover plan's landing-time release witness re-derived the stall classification per the survey consult's predicate, whose holder-binding join reads pending `children[]` entries naming the plan; the takeover child's own pending entry targets the same plan and stays nonterminal with a live session id through its own landing, so under the predicate's letter the release leg could never fire on a dispatched takeover (and the activity-only reading would bypass terminal-only deadness at the one moment deletion happens). Three authoring review rounds missed it; a focused execution-time review caught it, and the fix excludes the takeover session's own entry from the join at the release site. The review that catches it asks one question: can the actor satisfy this predicate about itself, on the path where it must?

## 642. Pin an Unattributable Repo Mutation's Actor Role-First From Run Telemetry, Then Record the Gap

**Principle:** Family unclassified

**Trigger:** investigating which session performed a repo mutation (a branch switch, a commit in the shared checkout) when the session store, the session digests, and the state file name no owner.

**Rule:** identify the actor by role before reaching for a session id: run-scoped telemetry logs (the metrics home's per-run logs keyed by run slug, phase-and-timestamped) pin which run performed the work; the captured sessions' spans and transcripts eliminate every attributed candidate; whatever remains is recorded as an attribution gap, never guessed into an id. An actor that leaves durable mutations while absent from every attribution surface is itself a finding-grade fact: the enforcement surface includes agents the session layer does not register, so reconciliation passes must work from telemetry and elimination, not from store membership.

**Why:** witnessed 2026-12-07 to 12-08 (playbook repo): the primary checkout was stranded off main by two commits whose actor was pinned to the run that executed a runtime-manifest repair plan (its execute-plan telemetry phases, landing merge, and torn-down worktree match the strand window and the follow-up-tail content), while the app session store, the session-rem captures, the scheduler state children, the offpeak registry, the clocked orders, and the commit receipts named no session; span-based elimination cleared every captured candidate, and the unrecoverable id landed in the strand row as part of the finding instead of a guess.

**See also:** `docs/history/backlog/2026-12-08-primary-checkout-branch-strand-blocks-landings.md` (the incident row with the full evidence chain); #641 (state-record exclusion in takeover predicates; different surface, same attribution-awareness family).

## 643. Treat a Landing Stopped on an Off-Base Placement Root as a Foreign-Occupancy Report, Never a Self-Adjudicated Hold

**Principle:** Family unclassified

**Trigger:** a landing helper stops because the shared placement root is not on the base branch, and the stopped session must decide what to do with the hold.

**Rule:** treat the stop as a foreign-occupancy report: keep the branch, name the holder branch and tip in the run output, and stand off. Never adjudicate the hold's legitimacy from tree cleanliness or commit-content heuristics, and never switch the shared checkout back under an active foreign session. The stop message carries no holder identity, age, or owner, so the stopped session has no evidence to adjudicate with; a clean tree plus committed docs-shaped changes is exactly what a stranded actor leaves behind, so the "legitimately parked" reading blesses the strand. The model behavior belongs to a survey turn that refused to touch the held checkout and took its blocked-write tax as report-only skips.

**Why:** witnessed 2026-12-07 to 12-08 (playbook repo): a session's Phase 4 landing stopped on the off-main primary, the session assessed the hold as legitimate peer parking (clean tree, committed docs capture) and armed a watcher instead of reporting the strand, and the checkout stayed stranded for hours while scheduler turns burned four guard-blocked state-write skips and another landing queued behind the wall; the operator repaired the checkout the next morning. #640 owns the re-invocation sibling (base re-verify after a stopped attempt); this row owns the hold-assessment sibling.

**See also:** #640 (re-verify the branch base before re-invoking a stopped land_squash); `docs/history/backlog/2026-12-08-primary-checkout-branch-strand-blocks-landings.md` (the incident row).
## 646. Byte-Cap Instruction Edits Need an Execution-Walk Re-Check, Not Wording Equivalence

**Principle:** Family unclassified

A byte-budget edit to operative instructions needs an execution-walk re-check at every step and site, not only wording equivalence: compression that preserves the words can still break the procedure the words encode (a dropped token flips a formula, a retyped token breaks a grep's reach, a per-write mandate collides with a two-write sequence).

Witness (2026-12-08, the sharded-lessons run): three consecutive review rounds blocked on compression-induced drift inside one instruction line's clauses. Each compressed edit passed the stale-phrase sweeps, positive pins, byte caps, and sentence-length deltas, and each broke on execution: the derivation formula lost its plus one, the pre-write re-grep lost the bare-number form that reaches both corpus surfaces, and the per-write fresh-derivation mandate left the second write (the index line) no executable branch because fresh derivation counts the run's own just-written shard body. Only walking the instruction as its reader executes it (which surface does this grep hit; which write does this derivation bind) caught each defect. Fix direction: after any constrained prose edit to an operative line, execute the instruction step by step on paper at each step's site and verify each step's mechanics before calling the edit green; keep the execution-walk inside the same review round that applies the compression.

## 647. A Gating Write-Boundary Check Examines Only the Write's Introduced Delta; Carried Baseline State Never Gates

**Principle:** Family unclassified (gating-input scope at shared write boundaries).

**Rule:** when a shared append-only ledger gains a write-time validation, the check examines only the entries the write introduces. Carried entries already in the store are never gating input; they stay on the store's report-only verifier. A whole-carried-list reading turns persistent malformed inflow into a write freeze. The aging-out escape lives behind the same gated writes, so the poison never leaves. Pin the discriminating witness: a replacement carrying a known-bad carried entry plus a complete introduced entry must land.

**Why:** witnessed 2026-12-09 (playbook repo, plan review r1 caught the defect in the authoring pins before landing). A plan pinned boundary validation over a shared scheduler ledger, and its pins read naturally as whole-list. The r1 panel showed the pinned reading would freeze every wired writer, park writes included, on the next malformed write from any unwired writer. The keep-cap trim could not age the poison out, because appends were exactly what refused. The recorded baseline rule (carried instances never gate, only write-introduced excess) already held in the field contract; the pins had not pinned it. The carried-entry witness was the only test separating the two readings.

## 649. Reflog Walk Timestamps: %ct Reads the Commit's Date; the Entry's Arrival Time Lives Only in the %gd Selector
**Principle:** Family unclassified (pre-gate migration)

**Rule:** a reflog walk that answers "when did HEAD arrive here" must not read `%ct` or `%ci` in its format. Those render the pointed-at commit's committer date, not when the entry was written. Parse the epoch from the `%gd` selector (`HEAD@{<epoch>}`) under `--date=unix`, with a numeric guard that fails closed to the unknown form.

**Why:** witnessed 2026-12-09 (playbook repo, exec run). A strand-age helper read `%ct`. A seconds-old strand of a 2020-dated commit rendered `off base for 3649434m`. The suite stayed green under both semantics: its fixture committed and checked out within one second, so commit time and entry time coincided. Only the adversarial review's probe (old-dated commit, fresh checkout) exposed the gap. A mutation test on the fixed code confirmed the green suite could not discriminate the two readings.

## 650. A Worker Wave Must Fit the Window Share the Budget Gate Reports, Not the Clock Alone
**Principle:** Family unclassified (pre-gate migration)

**Rule:** at a sub-agent wave boundary, compare the wave's expected minutes against the capacity share the quota probe reports. A continue at high used-percent launches the wave into the wall; every worker dies mid-flight, emitting nothing. Park or shrink a wave that cannot fit the remaining capacity. Otherwise expect the dead-leg relaunch after the window refresh. That relaunch is the designed recovery, not a failure. Write the wave's durable record skeleton before the first worker starts and rewrite it after each completed stage, so a walled wave leaves its completed stages on disk.

**Why:** witnessed 2026-12-09 (playbook repo, exec run Phase 3). The budget gate read 88 percent used and continued under the work-to-wall doctrine. The review wave cost about 19 minutes per worker; the window hit its limit minutes in. Both lens workers died with zero durable output: no emit-early log, no findings. The relaunch after the window reset succeeded with identical prompts in the same 19 minutes. The continue was doctrinally correct; the miss was reading continue as the wave fits. Witnessed again the same day (authoring run r1): a five-lens plan-review panel launched at 76 percent used with 204 minutes reported hit the wall minutes in and left zero record bytes; the post-reset relaunch wrote the record skeleton before the lenses started and lost nothing.

## 652. A Declared Literal Verification Is a Final-Pass grep Over the Complete Drafted Set, Not a Running Claim
**Principle:** Family unclassified (pre-gate migration)

**Rule:** a plan whose execution model is byte-exact literal replacement earns its grep-verified assumption with one mechanical pass over every old literal in the final drafted state, run immediately before the review launch and re-run after any post-draft edit to the replacements. Adjacent parallel bullets with near-identical clause tails are the drift hazard: a literal drafted from the sibling bullet's shape carries the sibling's connector, and a spot-check during drafting never sees it.

**Why:** witnessed 2026-12-09 (playbook repo, authoring r1). Ten replacements; nine verified, one (the dirty-primary no-line tail) carried the certification bullet's `and` connector where the file reads `; `, zero matches, High/blocking, a full review round spent on a defect a final-pass grep over the drafted set costs nothing. The assumptions line declared the verification; the declaration outran its coverage for the last-drafted literal.

## 653. Padded Tool Output Needs an IFS Split, Not Glob Suffix Strips
**Principle:** Family unclassified (pre-gate migration)

**Rule:** when parsing space-padded tool output (`uniq -c`, `wc -l`), the padding is part of the format contract. Glob suffix strips anchor on the wrong boundary: `${var%% *}` removes the longest suffix starting at the FIRST space, so a line beginning with padding strips to empty, and each `${var#* }` removes exactly one leading space, leaving padding plus the count inside the following string field — a silent corruption, not an error. Split with `read -r count ident` (default IFS consumes the leading run, preserves internal spaces in the remainder) or normalize explicitly, and reproduce the parse empirically on the tool's real output before pinning assertions on it.

**Why:** witnessed 2026-12-09 (playbook repo, authoring r1). A plan's census helper parsed `uniq -c` lines with `${line%% *}`, `tr -d`, and two `${line#* }` strips; the review panel extracted the helper from the plan fence byte-for-byte, ran it against a scratch repo, and reproduced corrupt share lines (`/4  4 Release Runner <...>`) with every identity — including the configured one — warned foreign, so the census's core discrimination was defeated and the pinned test assertions could not pass. The replacement `while read -r count ident` parse was re-verified against the same padded input before the fold. See also #1686 (family-h1: `wc -l` leading-space padding fails quoted integer comparisons; the same padding-is-format principle with a strip-based remedy).
