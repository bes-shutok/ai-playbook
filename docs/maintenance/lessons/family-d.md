## 6. Land a Squash Only From a Tree Merged With the Current Default Branch

**Principle:** Family D (recover and land through the owning machinery against current state;
a stale-base tree transplanted onto an advanced default branch silently reverts peers).

**Trigger:** a temp-index or worktree squash landing where the branch base predates the
default branch's current tip, and the squash commit is built from the branch tree directly
(`read-tree <branch-tip>` then `commit-tree -p main`).

**Required behavior:** before building the squash commit, integrate the current default-branch
tip into the run branch (merge or rebase; resolve conflicts faithfully, the clause now pinned
by the operative conflict-content discipline: each conflict block resolves by union of
intents with its post-resolution re-verification duty, lesson 93 below and the landing
critical section in agents/skills/execute-plan/SKILL.md) and build the squash
from the merged tree. Then diff the squash against the old default tip and require every
changed path to be attributable to the run: peer-added paths appearing as deletions (or peer
edits appearing as reversals) are the clobber signature - undo the ref move
(`update-ref` with both old and new), merge, and re-land. Tree-identity of the squash against
its source tree proves nothing about peer safety; that gate must be paired with the
run-scope diff check.

**Why this matters:** the founding incident narrative moved to docs/history/lessons-narratives.md Lesson #6 (stale-base squash clobber witness).

Checkout-side sibling: this lesson owns peer safety at the ref move; live-checkout freshness after the move is owned by the post-landing reconciliation implementation and the stale-checkout discriminator in the Worktree-first standard (agents/skills/execute-plan/worktree-first.md). Witnessed 2026-10-24 (same repo, ad-hoc exec run): when the default branch moved mid-landing and the first squash rebuild rebased the DETACHED squash commit onto the new tip, tree-equality against the branch broke; the correct rebuild rebase is of the source branch itself (`checkout <branch> && rebase main`), and the squash is then recomposed from it - never rebase the detached squash.

Amend-side sibling: **base-branch immutability** - once a commit is reachable from the base branch it is never amended; corrections land as additive follow-up commits; amend is legal only inside a session's own unlanded branch before the landing critical section (origin docs/history/backlog/2026-10-02-base-branch-commit-immutability.md; witness: the 2026-10-02 18:09 amend of a peer's landed tip, folded in four minutes after another session landed it). The same expectation covers every record citing a landed sha: a cited sha is expected to stay reachable and immutable, so an amend of the cited commit surfaces as a cross-check mismatch in each record holding the old sha; the guard (`scripts/base_branch_amend_guard.py`: `check-head` refuses an amend with HEAD on the base branch, `reflog-scan` reports foreign `commit (amend)` entries) stops the commit path or names the rewrite instead of letting it pass silently. Second witness 2026-10-22: a peer session amended the landed main tip mid-run and a concurrent lander's reflog-window audit surfaced it as a backward-move FAIL; the reconciliation (verify the peer's tree delta is its own additive change, record the finding in the landing record) needed no operator stop, and the guard's true catch stands.

Commit-form sibling: the landing commit itself is built from the staged index inside the worktree, the staged set derived mechanically from the branch delta (`git diff --name-only <old-base>...<branch>`) - a pathspec commit silently skips worktree-absent (deleted) paths, and a hand-built list rots at the first fold; tree equality against the branch tip is the gate that catches every commit-form drift (full rule: user-corpus lesson 545, derive a landing commit's pathspec from the branch delta).

## 8. Pass a Single-String Space-Split Tool Option as One Quoted Argument

**Principle:** Family D (single source of truth: the script's own argument contract, what its
parser declares and what its consuming helper accepts, is the invocation spec, not the
calling recipe's quoting).

**Trigger:** invoking a capture or migration script whose option is declared as one string
value that the script splits on whitespace (here `worktree_closeout_migrate.py capture
--dirs`), when a skill recipe shows the values as separate quoted arguments.

**Required behavior:** Before invoking, read the script's parser declaration and the helper
that consumes the value: an option consumed by a string-splitting helper takes ONE argument,
so the working form is `--dirs "<dir-a> <dir-b>"`; two separate quoted values make the
parser reject the second as unrecognized. When a skill recipe and the script contract
disagree, the script contract wins for the immediate call, and the recipe is a defect to fix
at its owning skill (record it; do not silently work around it forever).

**Why this matters:** The execute-plan capture recipe shows `--dirs "{reviews_dir}"
"{tmp_dir}"` (two arguments), but the script's dirs helper splits one raw string, so the
recipe's shape is rejected at parse time and the closeout baseline never gets captured that
way. This run's baseline capture succeeded only with the single quoted space-separated form.

**See also:** `agents/skills/execute-plan/SKILL.md` (capture recipe; since the 2026-10-22 landing it passes no `--dirs` and resolves all four dirs from facts).

**Second witness (2026-10-21, execution closeout):** the same `--dirs` operand is also a hand-maintained twin of the script's facts-resolved family: the recipe pins three dirs while `FACTS_DIR_KEYS` resolves four (`review_certs_dir` joined on 2026-10-18), so the run's code-family seal was never baselined and had to be mirrored by hand before teardown; when the script can resolve the list from facts, pass no operand (the 2026-10-22 landing removed the operand from the recipe; the origin row is deleted per the covered-row rule). Shell corollary from the same closeout: zsh does not word-split an unquoted variable, so `--files $LIST` with a newline-joined list arrives as one path (`path must not contain a newline`); pipe through `xargs` or use `${=LIST}`. Third witness (2026-11-07, done setup):
a multi-flag claim set built into a shell variable and passed as `$CLAIMS` arrived
as one argument (`unknown argument: --owned-review ...`); the fix is bash array
expansion (`"${CLAIMS[@]}"` under `bash -c`), not a zsh variable. Fourth witness
(2026-11-20, release replay): the same no-split rule hit a `set -- $pair` operand
twice in one session (a per-span tally and an audit loop), each arriving as one
argument; wrap multi-word operands in `bash -c`.

## 12. A Ref-Level Landing Is Not Done Until the Post-Landing Reconciliation Runs

**Principle:** Family D (recover and land through the owning machinery against current
state; a ref advance moves the branch without refreshing any other checkout).

**Trigger:** landing by a ref-level move (compare-and-swap `update-ref`, push, or any
tail that does not merge inside each live checkout) while any checkout holds the base
branch, then reporting done without a reconciliation pass.

**Rule:** After the ref move, run the post-landing reconciliation over every live
checkout of the base branch before reporting done (`python3 scripts/reconcile_post_landing.py
--base <branch> --pre-tip <old> --post-tip <new>`); its exit-1 block rows are named work,
never a silent pass. A skip re-flares the stale-index class in that checkout: the stale
index materializes a staged reversal of exactly the landed paths.

**Why:** witnessed 2026-10-02 (playbook repo): two compare-and-swap landings advanced
the default branch while the primary checkout sat on it, each leaving staged deletions of
the just-landed files until the reconciliation restored them; an earlier peer landing's
skip left the same flare for a later session to adjudicate. Re-witnessed 2026-10-22
(playbook repo, exec-mode ad-hoc run): two more ref-move landings left the primary's
staged index and working tree holding the landed paths' pre-landing bytes; the run
repaired by hand (index reset, then checkout of the three landed paths) instead of
running this lesson's reconciliation helper, which itself traces to the hand-composed
landing form of lesson 99.

**See also:** Lesson 6 (land from a tree merged with the current tip - the pre-move half
of the same fence); Lesson 10 (prove the base and the completion marks); the
`check-landing` refusal mode of `scripts/reverse_squash_guard.py` (the stale-base half).

## 13. Re-derive the Work Item's Unclaimed State Before a Long Run's Final Write

**Principle:** Family D (recover and land through the owning machinery against current
state; a shared work queue's membership is state, not a snapshot).

**Trigger:** an execution (or any finalizing run) over a shared queue whose setup read -
target selection, claim, certification - happened at run start, followed by a long
in-run review loop before the final write (landing, closeout, or archive).

**Rule:** Immediately before the final write, re-derive the target's still-valid state
from the shared source of truth: the work item still exists where the queue keeps
unclaimed work (not archived or completed by a peer), the run's claim still names this
session, and no peer record (landing commit, archive move, receipt) now covers the same
unit. A peer completing the same item mid-run makes this run a superseded duplicate:
stand down without the final write, tear down the run's branches/worktrees/claims, and
record the supersession - never land a second copy of landed work.

**Why:** witnessed 2026-10-07 (playbook repo): an execution run selected a landed plan,
executed all tasks, and folded a zero-blocking review round while a parallel peer
execution of the same plan landed its own copy on the default branch and archived the
plan mid-run; the duplicate was caught only by the r2 verification worker's diff-base
observation, not by any mechanical gate, because every gate re-ran inside the run's own
worktree over the run's own branch bytes. The run stood down before landing; the
branch, worktree, and claim were torn down; the only unique deltas were wording-level
comment sweeps already tracked as the peer's residual rows.

**See also:** Lesson 12 (the post-landing reconciliation - the after-the-write half of
the same prove-current-state family); Lesson 6 (land from a tree merged with the
current tip); the execution blueprint's state-first successor-dispatch park (the same
re-derive-before-primitive discipline at dispatch time).

## 14. Capture Every Export an Acquire Prints; Release Locks Inside Their Freshness Window

**Principle:** Family D (a multi-field env contract is part of the lock's state; the
acquire output is the only complete copy of it).

**Trigger:** any direct `scripts/done-lock.sh` acquire that prints several `export VAR=...`
lines (done locks or manually acquired merge locks) while the matching release runs later
in the session, and whose locks decay by a staleness window.

**Rule:** export every variable the acquire prints, in the acquiring shell, immediately,
and keep them beside the run record - never just the token. Release inside the stated
staleness window. A release rebuilt from memory (one variable of several, or after the
window) is refused with a tool error, and a lock past its window decays by freshness on
its own: verify with the status subcommand instead of retrying the refused release. Keep
the two `done-lock.sh` namespaces (`DONE_LOCK_*` vs `MERGE_LOCK_*`) distinct when
acquiring locks directly; for branch landings, invoke `scripts/land_squash.sh land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]`
directly instead of pre-acquiring the merge lock yourself, because `land_squash.sh` now
acquires and releases the merge lock internally.

**Why:** witnessed 2026-10-07 (playbook repo): an authoring self-landing captured only
`MERGE_LOCK_TOKEN` from `merge-wait-acquire`, which prints `MERGE_LOCK_DIR` and
`MERGE_LOCK_TOKEN`; both post-landing release attempts refused (`refusing shared session
load`, then `lock directory missing metadata`), and by then the 10-minute staleness
window had elapsed, so the lock had decayed (`merge-status: free`). The landing itself
was safe inside the window; only the release path was dead. The machinery-side release
gap is owned by the done-lock-release-mode-dispatch backlog row. Historical witness
2026-10-19 (same repo, pre-2026-11-22 `e7abdec40` simplification): before `land-worktree`
was removed and `land_squash.sh` took ownership of its own merge lock, a landing was
attempted under the done lock (`wait-acquire`'s `DONE_LOCK_*` exports) and the removed
`land-worktree` subcommand refused for `MERGE_LOCK_DIR`, illustrating that the merge
namespace (`merge-wait-acquire`) is a separate lock from the done lock even though one
holder may hold both.

**See also:** Lesson 13 (re-derive state before the write); Lesson 15 (the peer-landing
twin of this rule); #61 (let `land_squash.sh` own the landing merge lock).

## 15. Re-derive a Memorized Procedure's Owning File at Execution Time When Peers Land on the Same Repo

**Principle:** Family D (a procedure's source of truth is the file at the current tip;
a session-start read is a snapshot).

**Trigger:** a long session that read a workflow's procedure early, then executes a later
step of that workflow after peers have landed commits on the same repository.

**Rule:** before executing any step whose procedure came from an earlier read, re-read
the owning skill or script from the current tip. A peer landing can move a subcommand
between scripts, retire a flag, or reshape a step between your read and your execution;
the fail-loud aborts in the step (unknown command, empty echo) are the designed catch,
not a bug to work around.

**Why:** witnessed 2026-10-07 (playbook repo): this session's done closeout invoked
`done-lock.sh write-manifest` from its session-start skill read; a peer execution landing
earlier the same day (cf43eec4) had moved the manifest writer into the sweep-gates lib
(`done_sweep_gates_lib.py write-manifest`), so the call returned `unknown command` with
`OUTCOME: tool_error`, the empty-echo abort fired as designed, and the step was re-derived
from the current skill bytes before continuing.

**See also:** Lesson 13 (the work-item twin of this rule); Lesson 14 (capture the full
env contract when you do re-derive at acquire time).

## 17. Record a Helper's Flag Gotcha in the Recall Corpus, Not Only Session Memory

**Principle:** Family D (a session-side note is a snapshot for one session; the
corpus is the recall surface).

**Trigger:** a helper refuses with a semantic you have seen before, and the earlier
note lives in chat memory rather than the lessons corpus.

**Rule:** when a helper's flag semantics bite and you recognize the bite from your own
history, capture the gotcha in the project corpus before the run ends, with the flag's
actual contract in one line. A memory line does not surface through recall hooks; the
corpus does.

**Why:** witnessed 2026-10-07: a squash-landing helper's `--expected-tip` is the base
branch's expected tip, not the source branch's; the gotcha was recorded in session
memory from a prior cycle, was not in this corpus, and re-bit the same day, costing a
refused landing and a retry.

## 18. Supply the Boundary-Claims File and Take the Foreign Set From the Gate's Own Refusal

**Principle:** Family D (a gate's refusal message is the authoritative enumeration of
what it actually checked).

**Trigger:** a closeout gate aborts with a claim-or-foreign violation, or a verify
subcommand fails on paths that are clearly evidence quotes, not records.

**Rule:** pass the boundary-claims file explicitly when the run claimed records;
without it the derivation scrapes the plan body and noise-fails on bare `.md` quotes.
When a pre-run emit preview disagrees with the writer's candidate set (different tree,
truncated count), take the foreign list from the refusal message's own named paths,
merging rounds until the write passes. When the run owns any staging doc, pre-build
the foreign list before the first write as the emission complement (re-run the emit
flag with the owned claims attached) and pass it up front.

**Why:** witnessed 2026-10-07: the emit preview wrote 2198 of 4506 candidates and
walked only the nested legacy reviews tree; three write-manifest rounds each named a
different slice before the merged list passed, and verify-records noise-failed on 107
quoted source paths until the claims file was supplied. Witnessed 2026-10-15:
skipping the pre-build refused the first manifest write on 2700 unpartitioned
candidates, costing a lock release and a full setup retry.

Re-witnessed 2026-10-20 (playbook repo, execution-run closeout): a pre-built foreign
list excluded the run's two owned staging records by a shape suffix
(`-code-review-r[12].md$`), which also dropped every peer record of that shape and
inverted them into the owned set; setup refused with the claim-or-foreign violation
naming them and exited holding the lock. Anchor an exclusion to the artifact's full
identity (the slug-qualified path), never to a shape its peers share; the
slug-anchored list passed on the retry after a hand release.

## 23. A Governance Protocol Without an Operative Home Binds Nobody

**Principle:** Family D (single source of truth: a rule's enforcement surface is
the operative contract that references it, not the analysis prose that proposed it).

**Trigger:** executing a program whose governing protocol lives only in an audit
or analysis document, while the skills, guidelines, and validators that will do
the work carry no reference to it.

**Rule:** before routing work that a governance protocol governs, land the
protocol's operative home first (the guideline section, the skill's stage arm,
the validator check), and route the protocol-carrying item before the work that
depends on it. A protocol only an analysis document states is invisible to every
contract that acts; its violations surface only through the operator reading the
output.

**Why:** witnessed 2026-10-10: an admission protocol prescribed by an audit
(warning-only until first true catch, stated sunset, pre-registered removals
row) was skipped by three same-day plan routings that added a hard-exit gate and
tracking surfaces, because no skill contract or guideline referenced the
protocol; the operator caught the violations, and the reconciliation plus the
protocol's durable-landing routing followed.

**See also:** Lesson 21 (a mandated durable record owes a mandated landing path).

## 34. Re-Derive Landing-Helper Flags From Current Usage and Refusals, Never From Memory

Current `scripts/land_squash.sh` accepts one command and three flags:
`land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]`. Any
unrecognized flag (including removed flags from earlier versions) exits 3
(`OUTCOME: tool_error`, `unknown argument`) without mutating the branch.

**Rule:** before any landing-helper invocation, re-derive each accepted
argument and its referent from the current script's usage text or refusal
messages, never from memory or a familiar flag name. On a usage refusal,
re-derive and retry; never force. For current tip-subject, committed-bytes,
and post-stop branch-consolidation recovery behavior, see #574.

**Principle:** Family D (a helper's current usage and refusal message are
the authoritative enumeration of the contract; read them before re-deriving
the argument mapping).

**Why:** historical witnesses from before the 2026-11-22 simplification
(`e7abdec40`, which removed `probe`, `land-worktree`, `--expected-tip`, and
`--expected-base`): witnessed 2026-10-12 (playbook repo), when the first
`land` of a clean r1-ready branch passed the source tip as `--expected-tip`
and was refused ("base branch tip moved: refs/heads/main is at <base> but
--expected-tip is <the value you passed>"); the refusal text alone
disambiguated the mapping (`--expected-tip` and `--expected-base` both
named the current base tip on `land`) and the retry passed. Re-witnessed
2026-10-22 (exec-mode ad-hoc run): the first `land` invocation passed the
source branch tip again, was refused by the same mapping, and passed after
re-derivation. Third witness 2026-11-14 (authoring run, removed
`land-worktree` subcommand): the flag referent inverted per subcommand, with
`land-worktree` refusing unless `--expected-tip` named the source worktree's
HEAD while `land` expected the base tip.

**See also:** #54 (derive helper argument contracts per subcommand from
current usage), #574 (current `land` tip-subject, committed-bytes, and
stopped-landing consolidation behavior).

## 35. Lock Exports Die at the Tool-Call Boundary; the Hold Record Is the Recovery Source

An agent session's shell invocations are separate processes: the `MERGE_LOCK_DIR`/`MERGE_LOCK_TOKEN` (or `DONE_LOCK_*`) exports from an acquire step are absent in a later tool call, and a release run there reports `tool_error` ("re-export them from your acquire Step 0 output"). The hold's own metadata record (the lock root's `meta.env`) carries the same token and holder identity, so the owner can recover the exports without any bypass arm.

Rule: run every mutating step of a lock lifecycle that must share the lock
context (land, release, finalize) in the SAME shell invocation as the
acquire when possible; when a later call is unavoidable, re-export from the
recorded hold metadata only after confirming the recorded token matches your
own acquire output; never use `--from-holder` for a hold you still own and
can re-export, and never release a hold whose holder identity is not yours. 2026-11-01 re-witnesses (the 10:49 author carrier): the merge lock's exports were lost between tool calls mid-landing and re-exported from the acquire output (the recovery source working as designed), and the done-lock retry guessed the worktree's lock directory by listing the lock root and taking the first entry - which named a foreign run's hold; a lock directory is never derived by listing, only from the acquire echo or the hold's own meta.env.

**Principle:** Family D (a hold's own records are the single source for its
recovery; the env path and the metadata path must name the same token before
either is used).

**Why:** witnessed 2026-10-12 (playbook repo): a merge-lock release after a
multi-call landing window refused with the lost-exports error; the hold's
`meta.env` token matched the session's acquire output and the re-exported
release passed on the first retry.

Re-witnessed 2026-11-01 (exec run): the acquire output itself can be lost by
display filtering - a `tail -2` over `merge-wait-acquire` kept only the token
export, so the first `land-worktree` refused with `requires MERGE_LOCK_DIR
set`; the remedy was release-and-reacquire with the output captured whole to
a file. Capture an acquire's full output to a file, never tail-filter it:
every export line is load-bearing.

Re-witnessed 2026-11-01 (authoring run): the acquire exports were captured into plain shell variables in the same call but never exported, and the helper subprocess refused the identical `requires MERGE_LOCK_DIR set`; composing acquire and helper in one shell is necessary but not sufficient - the pair must be `export`ed (or prefixed on the helper invocation) so the child process inherits it.

Re-witnessed 2026-10-16 (playbook repo): the lock families also differ in
export names, so one shell is not enough by itself: the done lock's
`wait-acquire` prints the `DONE_LOCK_*` pair while the landing consumer
wants `MERGE_LOCK_*`; alias the pair in the same acquire shell
(`export MERGE_LOCK_DIR="$DONE_LOCK_DIR"
MERGE_LOCK_TOKEN="$DONE_LOCK_TOKEN"`) before `land-worktree`, and the
first landing attempt stops refusing with `requires MERGE_LOCK_DIR set`.

Re-witnessed 2026-10-29 (playbook repo, ad-hoc exec run): a post-landing
merge-lock release rebuilt its exports from the hold's `meta.env` and
refused twice before passing; the recovery translates names rather than
copying them, because `meta.env` stores bare field names (`lock_token=`)
while the release reads the prefixed `MERGE_LOCK_DIR`/`MERGE_LOCK_TOKEN`
exports. Build the recovery env by mapping each meta field to its export.
name, and reuse the acquire output's printed values where they survive
instead of re-deriving paths by glob.

Re-witnessed 2026-10-30 (playbook repo, execute-plan done closeout): a final
closeout's `finalize` refused with "done lock status is not free after the
release" while the lock root named a dead holder, and the from-holder release
arm refused in turn on its own gate (pin mismatch against the dead holder's
record). The sanctioned remedy stayed inside the lesson's rule: the stale
hold's own `meta.env` token was mapped onto the prefixed `DONE_LOCK_DIR`/
`DONE_LOCK_TOKEN` exports and passed to a direct `release-repo`, after which
status read free and `finalize` passed. A dead holder is the one case where
the direct release replaces the from-holder arm; confirm the holder is
actually dead (no live session owns the token) before reaching for it.

Second arm re-witnessed 2026-10-29 (playbook repo, the
primary-log-branch-drift-at-commit execution closeout): the same
stealable dead hold also yields to the plain `acquire` path itself (the
dead-holder grace reclaims it and prints fresh exports); releasing those
exports token-fenced and re-running `finalize` passed identically. Either
recovery arm works once the holder is verified dead; the acquire arm
avoids hand-mapping the meta fields.

## 40. A Ref-Only Landing Moves the Branch, Not the Checkout

A temporary-index landing updates the default-branch ref without touching any
checkout's index or working tree. The primary checkout afterward reads its
pre-landing bytes as if current. Its status can show the just-landed files as
staged deletions, and `git merge --ff-only` reports "Already up to date"
because only the ref moved. The next pathspec commit there stages those stale
bytes, silently reverting what the landing (or a peer landing rider) put on
the branch.

Rule: after any landing that moved a ref without a checkout (CAS, temp-index,
commit-tree), classify the primary checkout's paths against the landed tree
before composing any commit there. A path byte-current against the tip blob
stays. A stale ancestor of the tip blob is restored from the tip. Uncommitted
local work stays as a named block and is never staged. Rebuild shared-log
edits from the tip's bytes (`git show <branch>:<file>`), never from disk
bytes. Treat a ref-only advance as invalidating every derived read (status,
diff, log spans) until each is re-derived from the ref.

**Principle:** Family D (state-first: after a ref-only landing the branch ref
is the only truth; a checkout's on-disk bytes are not evidence of the
branch's content).

**Why:** witnessed 2026-10-12 (playbook repo, three independent sessions in
one afternoon): two pathspec commits from stale primary bytes resurrected a
peer's pruned dispatch entry and deleted its prune receipt, and a third
session's post-landing primary showed its own just-landed plan file as a
staged deletion; each repair rebuilt the file from the landed tip's bytes
with per-path classification, leaving uncommitted peer dirt untouched.

## 42. A Scratch Worktree Checks Out a Commit, Not Your Working Tree

`git worktree add --detach <path>` (and any worktree add without a branch
carrying the edits) materializes the named commit only. Uncommitted rewiring
in the authoring checkout - a mid-refactor script, an unwired helper, a
half-converted call site - does not exist in the scratch checkout, so a probe
suite run there exercises the pre-edit bytes and reports against the very
defects under repair. Several green or red probe results in a row can be
statements about two different trees.

Rule: before probing repair work from a scratch worktree, commit the work
under test to a branch first and add the scratch checkout at that branch tip;
never at the authoring HEAD while edits are uncommitted. When a probe result
contradicts the expected post-repair behavior, verify the bytes the probe
actually read (`git -C <scratch> rev-parse HEAD`, `git -C <scratch> diff HEAD
-- <probed-path>` empty) before debugging the probe logic or the repair.

**Principle:** Family D (state-first: a worktree's checkout is a snapshot of
one commit; on-disk edits elsewhere are not part of what a probe there reads).

**Why:** witnessed 2026-10-14 (playbook repo): a 14-arm probe battery against
a heredoc-router rewiring kept failing on the old wiring because the scratch
worktree was detached at the pre-edit HEAD; the fix was committing the rewire
first and re-adding the scratch checkout at the new tip, after which the same
probes passed unchanged.

## 43. A Per-Call Shell Resets cwd to the Primary Checkout

A shell tool that starts every call in the session's default checkout does not
persist `cd` across calls. A multi-call sequence inside an ad-hoc worktree
silently returns to the primary checkout after every call, so the next command
composed without an explicit re-entry runs against the base branch's checkout.
A landing rider executed there commits to the base branch ahead of its witness
and outside the merge lock, the exact violation the worktree-complete landing
class prevents, and the repair needs an additive restore because a
base-reachable commit is never amended.

Rule: in any worktree-scoped phase, begin EVERY shell call with an explicit
re-entry (`cd <worktree> &&` as the first compound) and verify placement
before any write, stage, or commit (`pwd`, `git rev-parse --show-toplevel`,
current branch). Address artifacts in another checkout by rooted paths
(`git -C <root>` or absolute), never cwd-relative; the reverse slip (a
cwd-relative refresh of a primary-resident artifact from the worktree) misses
it the same way.

Second witness 2026-11-01 (the same carrier's ad-hoc run): a validation
selftest composed without re-entry ran against the primary checkout and
reported every arm green - green because the primary still held the
pre-change script, not because the change passed. Validation commands are
writes-adjacent: the same re-entry and toplevel verification applies before
trusting any pass/fail verdict produced in a worktree phase.

**Principle:** Family D (state-first: the checkout a command runs in is part
of the command's state; verify it at every call, never assume it persisted
from the previous one).

**Why:** witnessed 2026-10-14 (playbook repo): an authoring landing's
prompt-log prune and its rider commit ran in the primary checkout because the
shell cwd reset between calls, pruning the dispatch entry on main before the
landing carried its plans-root witness; the repair took an additive
byte-identical restore (9c1721098, 6ea0cc270) plus a worktree re-run of the
landing tail. Same run, second slip: a claim heartbeat refresh read from the
worktree against the primary-resident claim file and missed it. Siblings:
#39, #40, #42.

Runtime variant, witnessed 2026-10-16 (ZCode Bash): that runtime's shell
PERSISTS cwd across calls and across summarization gaps, so the slip arrives
inverted - a stale unexpected directory (here a reviews-home subdirectory)
survived a compaction, and `git status` run from it still answered correctly
because git walks up to the repo root, hiding the misplacement until a
repo-relative probe or write resolved against the wrong base. Same rule,
plus one addition: after resuming a session, run `pwd` before the first
relative-path operation.

## 48. A Claim Line in a Frozen Artifact Is Provenance, Never Cleanup Debt

**Principle:** Family D (single source of truth: a claim's live state has one
mutable home, the registry file; copies of the claim inside artifacts that
left digest-integrity review are provenance snapshots, not state).

**Trigger:** teardown of a run whose reviewed artifact carries a header line
pointing at the run's registry entry (claim, lease, lock) that teardown
deletes.

**Rule:** teardown cleans the registry surface it owns, never the reviewed
artifact: a line citing a registry entry inside an artifact that exited
digest-integrity review is permanent provenance, and removing it after the
terminal review round is an out-of-process delta the integrity rule reverts.
Delete the registry file; leave the line.

**Why:** witnessed 2026-10-14 (playbook repo): an authoring teardown removed
the plan header's authoring-claim line after the final review round; the
post-round digest-integrity rule classified the removal as an unclassified
delta and the removal was reverted, and the landed plan keeps the line by
convention (archived plans carry it as provenance) while no skill text
documents the line's persistence.

## 49. Draft Inside the Byte Cap When the Gate Measures Bytes

**Principle:** Family D (single source of truth: the cap's authoritative
measure belongs at composition time, the same place the text is written, not
at a downstream gate).

**Trigger:** authoring structured items (checklist entries, table rows,
record fields) whose acceptance gate enforces a per-item byte budget.

**Rule:** when a downstream gate enforces a per-item byte budget, measure the
budget while drafting each item (a one-line shell probe over the drafted
item), not at gate time: a gate-time miss forces splitting complete,
already-reviewed items, and every split risks dropping acceptance coverage
that the original item carried.

**Why:** witnessed 2026-10-13/14 (playbook repo): two authoring cycles needed
seven gate-time checklist-item splits in total across the plan readiness
gate's per-item cap; each split was a rework pass over items that were
complete at first draft. Recurred 2026-10-17: a third cycle spent five more
gate-time splits across three commits with this rule already in the corpus;
the durable fix is an authoring-side operative duty, not another corpus note.

## 50. Compose the Landing Subject From the Live Landing Contract, Not Lane Habit

**Principle:** Family D (recover and land through the owning machinery against current state; derive landing-subject conventions from the live script or verifier on disk, never from lane vocabulary or retired checks).

**Trigger:** preparing a squash-landing commit subject for `scripts/land_squash.sh` or for any repository whose landing tooling classifies commits by subject.

**Rule:** derive the landing commit's subject from the live landing machinery on disk before invoking the helper, not from lane habit or a remembered check. In this repository's current `scripts/land_squash.sh` (`land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]`), there is no message flag and no subject-grammar guard (both removed on 2026-11-22 in `e7abdec40`; see Example); follow #574 for current tip-subject composition, committed-bytes-only behavior, and stopped-landing consolidation recovery. Where another repository or verifier does enforce a subject grammar on disk, read its current constant before landing so mechanical verification keeps coverage.

**Example:** historical witnesses from before the 2026-11-22 simplification (`e7abdec40`, which removed the landing-claim grammar check and guard constant from `scripts/land_squash.sh`): an authoring landing used `author: land ...`, the retired single-commit sweep refused the anchor as not a landing-claiming commit and fell back to a manual rev-list count, while a same-day landing using the guard's own `plans: land ` prefix classified cleanly. Second witness 2026-11-03 (playbook repo, authoring run): a landing message prefixed `docs: land ...` passed landing but printed the helper's then-active grammar warning naming the recognized prefixes after the composition window had closed. Third witness 2026-11-15 (playbook repo, ad-hoc exec lane): an ad-hoc landing subject prefixed with the changed surface's name printed the same retired grammar warning because the guard's recognized set carried no ad-hoc prefix.

**See also:** #500 (pre-simplification grammar witness), #574 (current `land` tip-subject, committed-bytes, and stopped-landing consolidation behavior).

## 52. A File-Creation Tool Writes Where the Path Says, Not Where the Shell Stands

**Principle:** Family D (state-first: the checkout a write lands in is part
of the write's state; a file-creation tool resolves absolute paths, so a
habitual repo-root path bypasses worktree placement that shell discipline
would have caught).

**Trigger:** creating a new run artifact (backlog row, note, record) with a
file-creation/edit tool while the run executes in an ad-hoc worktree.

**Rule:** when a run executes in a worktree, compose every new-file path
under the worktree root explicitly, even for paths that "obviously" belong to
the repo layout: a Write/Edit call given the primary checkout's absolute path
creates the file there directly, outside the worktree's branch, and a later
stage-by-path fails with a pathspec miss. Detect the slip as an untracked
file appearing in the primary checkout's status; repair by moving the file
into the worktree, not by staging from the primary.

**Why:** witnessed 2026-10-15 (playbook repo): an execution run in a worktree
created a new backlog row via its habitual primary-checkout absolute path;
`git add` in the worktree failed with `pathspec did not match`, and the file
had to be moved into the worktree before staging. Witnessed again 2026-11-25
(same repo, execute-plan run in a worktree): the same creation-tool habit
wrote the new backlog row at the primary path, caught by the same pathspec
miss; the same move-into-the-worktree repair applied before staging (the
witness's evidence surface is the run session transcript, not a repo
artifact; the run's repo-side manifest incident line from the same minutes
carried a retracted misattribution).
Sibling: #43 (the shell cwd reset; this is its file-tool analogue).

## 54. Derive Helper Flag and Argument Contracts per Subcommand From Current Usage

**Principle:** Family D (single source of truth: read the helper's own usage
per subcommand at call time; never generalize one subcommand's flag contract
to its siblings or carry retired flags across a script rewrite).

**Trigger:** invoking `scripts/land_squash.sh` or any multi-subcommand helper
after an argument refusal, or applying a corpus lesson about a helper's flags
without checking the current script's usage line.

**Rule:** read the helper's current usage at call time and derive every
subcommand, flag, and positional argument directly from it rather than from
another subcommand or a memorized invocation. Current `scripts/land_squash.sh`
accepts only `land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]`,
where `<task-branch>` is the branch NAME (verified against `refs/heads/<branch>`),
never a worktree path; any non-`land` subcommand or unrecognized flag
(including interfaces retired on 2026-11-22 in `e7abdec40`; see Why) exits 3
(`OUTCOME: tool_error`: usage error on non-`land` subcommands, `unknown argument`
on unrecognized flags). When working
with any multi-subcommand helper, never assume identically named flags share
the same referent across sibling subcommands. A usage probe is not exempt:
`scripts/land_squash.sh --help` itself exits 1 (`tool_error` shape), so guard
any help or usage probe with `|| true` under `set -euo pipefail` and read the
usage line from the script text instead.

**Why:** historical witnesses from before the 2026-11-22 simplification
(`e7abdec40`, which removed `land-worktree`, `probe`, and `--expected-tip`):
witnessed 2026-10-15, 2026-10-20, and 2026-10-23 (dead-run-resume-claim-conversion
landing): in the pre-simplification helper, `land` checked the BASE branch tip
for `--expected-tip` while `land-worktree` checked the SOURCE branch tip, so
applying `land`'s base-tip rule to `land-worktree` repeatedly caused refusals
(and on 2026-10-20 left the caller's merge hold orphaned across the shell
boundary, recovered per #109). Re-witnessed 2026-10-21 (scheduled execution
run): the then-active `probe` subcommand was invoked with a worktree path and
refused `source branch unresolvable`, establishing the still-live rule that
`land_squash.sh` takes the branch NAME, never the worktree path.

**See also:** #34 (re-derive landing-helper flags from current usage and
refusals), #62 (re-derive a script's flag grammar at invocation), #574
(current `land` tip-subject, committed-bytes, and stopped-landing
consolidation behavior).

## 59. When a Tool Call Loops, Switch Channels Instead of Retrying

A tool-emission loop is selection failure, not tool failure: the same
read-only call materializes twice in a row while a decided mutating
call stays unsent. Stop emitting that tool family immediately. Record
the decided action through a channel that still works (a file write, a
state edit), let that durable artifact carry the decision to its
executor, and close the looped surface for the rest of the session. A
refusal on the first real attempt breaks the loop, where a retried
listing cannot: listings are free and self-reinforcing, while a
mutating call always returns new information.

**Principle:** Family D (state-first: when one output channel degrades,
the durable record is the decision, and the degraded surface is stood
down, not retried).

**Why:** the dated recurrence narratives (2026-10-16 through 2026-11-24) moved to docs/history/lessons-narratives.md Lesson #59 (emission-loop recurrences). Kept arm statement: "The witness adds two shapes: in-context rule text does not immunize against the loop, and the recovery boundary is a new operator directive, not any user turn."

**See also:** #43 (the checkout a command runs in is state; this is
its emission-surface analogue).

## 60. A Dispatch Text's Coverage Claim Is Not Evidence About the Disk

A rolling-log entry's own prompt encodes facts as of its writing
(a row "is covered" by a plan, a defect "is live"); those claims age
against the moving tip like any other quoted value. Before executing an
entry's destructive or fixing instruction, re-derive the claim's
predicate against current disk bytes with a probe (read the named code
paths, run the classifier or gate on a rebuilt witness shape), and let
the probe's outcome pick the branch - execute, stand down, or record
already-fixed - never the prompt's assertion.

**Principle:** Family D (state-first: the artifact on disk is the
source of record; a written instruction's description of that artifact
is a stale read).

**Why:** witnessed twice 2026-10-16 (playbook repo, one resume run):
the valid-document-removal entry ordered row deletion on a coverage
claim the disk refuted (the origin's removal shape was within-file,
still refusing; the run stood down at its own stop condition), and the
gate-removal glob entry ordered a regex repair that had already landed
upstream (probes showed both citation forms matching; the real residue
was only the parked teardown, which then completed).

**See also:** the repository guidelines' precision-critical rule
(a value quoted from conversation context is not evidence); this is its
dispatch-text analogue.

## 61. Let land_squash Own the Merge Lock; Acquire Manual Locks From the Checkout Consumers Key On

**Rule:** for branch landings, do not manually acquire the merge lock before
invoking `scripts/land_squash.sh land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]`:
the helper acquires `done-lock.sh merge-wait-acquire` from the primary
checkout internally only for the `git merge --ff-only` critical section and
releases it on exit (pre-acquiring the merge lock in the caller blocks the
helper's own acquire). When a caller acquires a checkout-keyed lock directly
via `scripts/done-lock.sh` outside `land_squash.sh`, run the acquire and
release from the checkout root every consumer validates against (`done-lock.sh`
merge mode now keys per-repository via `--git-common-dir`, while done mode
stays keyed per-worktree on `--show-toplevel`).

**Principle:** Family D (state-first: the lock record is keyed state; write
it from the checkout every consumer validates against, and never duplicate a
lock the helper itself owns).

**Trigger:** staging a landing from a linked worktree, or manually acquiring
a checkout-keyed lock (`scripts/done-lock.sh`) in a multi-worktree repo.

**Why:** historical witness 2026-10-16 (playbook repo, before per-repository
merge-lock keying in `done-lock.sh` and before the 2026-11-22 `e7abdec40`
simplification that removed `land-worktree` and moved merge-lock acquisition
inside `land_squash.sh`): the caller ran `merge-wait-acquire` inside the
authoring worktree and the removed `land-worktree` command refused on the
`repo_root` mismatch (`merge lock record repo_root ... does not equal this
repository's primary checkout root`); acquiring at the primary checkout
resolved the mismatch and landed the same bytes unchanged.

**See also:** #14 (capture every acquire export), #35 (lock exports die at
the tool-call boundary; the hold record is the recovery source), #43 (a
per-call shell resets cwd to the primary checkout), #54 (derive helper flag
and argument contracts per subcommand from current usage), #574 (current
`land` tip-subject, committed-bytes, and stopped-landing consolidation
behavior).

## 63. Key Ledger-Edit Predicates on Stable Identifiers, Not Human Phrasing

**Rule:** when a script asserts on or edits an append-only ledger whose
records share phrasing across days (for example the scheduler state file's
per-fire children entries), key the match predicate on the record's stable
identity fields (target slug plus session or automation id), never on a
human-phrased date or title prefix; scheduled fires reuse the same phrases,
and a loose prefix matches a different day's record.

**Principle:** Family D (state-first: match the record by its identity
fields; prose inside the record is description, not a key).

**Trigger:** editing or asserting on a state file or ledger that several
scheduled fires append to with near-identical wording.

**Why:** witnessed 2026-10-16 (playbook repo): a state-file edit keyed on
the loose prefix naming "cycle 2" matched the previous night's fire entry
with the same phrase; the assertion failed loudly, and re-keying the
predicate on the entry slug plus session id edited only the intended record.

**See also:** #15 (re-derive a memorized procedure's owning file at
execution time); #60 (a dispatch text's coverage claim is not evidence
about the disk).

## 64. Never Probe Pin Mutations with sed -i.bak

**Rule:** a pin mutation probe (mutate a pinned substring, assert the test
suite fails, restore) must not run through `sed -i.bak` in a repeated
loop: each pass replaces the pinned substring with the marker AND
overwrites the same `.bak` file, so after two probes the backup is
mutated bytes too and the "pristine" restore target is corrupt. Do the
mutate-assert-restore cycle in one Python script with a `finally` block
that rewrites the original content it read at start, or restore with
`git checkout -- <path>` from a verified-clean HEAD before each probe.

**Principle:** Family D (state-first: capture the pristine bytes once at
run start and restore from that capture, never from a derived backup
that earlier iterations have already touched).

**Trigger:** any change that runs more than one in-place mutation probe
against the same file in one validation battery.

**Why:** witnessed 2026-10-16 (playbook repo): two successive
`sed -i.bak` probes against `agents/skills/execute-plan/SKILL.md` left
both the file and its `.bak` carrying "MUTATED" where pinned text
belonged; the follow-up "pin not found" assertion fired on already
mutated bytes and looked like a pin bug rather than probe corruption.
Restored from `git checkout --` (HEAD held the landed state) and re-ran
the probes in pure Python.

**Extension (2026-10-23 witness, prune-range landing):** the continuity the
validator enforces is read from the prior record's sidecar, not its prose: a
successor round's run id is bound to the prior `.stats.json`'s
`extensions.convergence.self_heal_attempt.run_id` (a doc-line run id copied
from the prior record's metadata still refuses), the `Supersedes:` pointer
needs a matching `Superseded by:` line on the prior record, the doc's
`Coverage:` line must equal the sidecar's `coverage.outcome` string, and a
worker carries at most two non-blocking Low findings before the remainder
moves to overflow. A version-1 finding's pattern owner must be one of the
declared shared lens owners (`architecture`, `consistency`, `documentation`,
`implementation`, `quality`, `security`, `simplification`, `testing`,
`unknown`); and `scripts/produce_exec_review_record.py` is single-worker and
names its output by the plan-review series, so a multi-worker code-review record
(per-worker budgets, an overflow table) is composed by hand in the prior round's
exact shape and validated hard, never produced.

**See also:** #15 (re-derive a memorized procedure's owning file at
execution time); #62 (re-derive a script's flag grammar at invocation).

## 65. Take the Review Machinery's Validator as the Contract Over the Recipe

**Rule:** the review-round machinery's durable invocation contracts live in
its validator and selector, not in a run's recipe text: (1) a series'
review-run-id is minted at r1 and immutable across its rounds, so a recipe
that says "fresh mint per round" is wrong by the validator's grammar
("run_id cannot change after r1 in the same artifact chain"); (2) the
selector allocates the next round number from staged records only, so
stage the prior round's record before requesting the next round, or the
selector re-allocates a round that already ran; (3) plan-level gates anchor
path resolution to the checkout they run from (plan_readiness anchors
plans_dir to the cwd repo), so run them from the checkout that owns the
plan. When a validator refusal contradicts recipe wording, the validator
wins: fix the artifact, never the gate.

**Principle:** Family D (state-first: a tool's enforced invariant is the
contract of record over any prose describing it).

**Trigger:** staging, validating, or gating review rounds from a resume
recipe, checkpoint note, or dispatch text.

**Why:** witnessed 2026-10-16 (playbook repo): an r2 record staged with a
fresh mint was refused for run-id continuity; a later round was allocated
past an unstaged r2 because the selector counts staged records only; and
a plan-readiness gate refused with "plan file resolves outside plans_dir".
Fourth same-shape witness 2026-10-23 (playbook repo, exec closeout): full
`plan_readiness` run from a run worktree refused "no review artifact for
feature slug" because the plan-review r1/r2 records lived in the primary
checkout's reviews home only; the identical invocation from the primary
passed, so the checkout owning the review records runs the gate.
when run from the primary checkout for a worktree-owned plan. All three
resolved by following the tool's contract over the recipe wording.

Second witness (2026-10-21, execution run r2): the exec rounds' run-id continuity binds across the code-family chain too (an r2 minted fresh was refused); a code-family record validates only through `--source-code-repo <root> --source-code-plan <sidecar>` against a seal block whose `round_start_digest` equals sha256 of `git diff <reviewed_base>...<reviewed_head>` (`--source-plan` reads the plan family and refuses with `source_kind mismatch`); and the code-review name shape does not satisfy the plans-egress evidence leg, which greps `*-plan-review-<slug>-exec-r<N>.md` for the archived bytes' sha256, so the backfill completion record is written before `check-archive`.

Third witness (2026-10-22, execution run r2 landing): the egress record's anchored name grammar puts the `-plan-review-` segment BEFORE the slug (`<date>-plan-review-<slug>-exec-r<N>.md`, the slug occupying the whole hyphen-bounded tail); a record named `<date>-<slug>-plan-review-exec-r<N>.md` leaves an empty slug segment in the guard's anchored regex and silently fails the evidence leg even though the file carries the right digest. Derive the name from the guard's record grammar, not from the error message's shorthand.

Fourth witness (2026-10-22, execution run landing): the egress evidence record is two-sided - the archive gate demands its presence in the gitignored reviews home, while the landing's reviews-home egress fence refuses the branch that TRACKS it. A receipt staged with `git add` (needed for lesson 172's force-add in other gitignored homes) turns a green check-archive into a landing refusal; the record stays untracked (`git rm --cached`), verified by re-running both gates.

Fifth witness (2026-10-23, authoring run): rule (3)'s checkout-ownership anchor extends to the lane's own state artifacts. The authoring claim file lives at the primary checkout's claim home even while the run edits in its worktree, so a periodic claim refresh pointed at the worktree path aborts with FileNotFoundError; refresh from the owning checkout's path, not the session's current cwd - the same shape as rule (3), mirrored: the gate runs from the checkout that owns the plan, the state artifact refreshes from the checkout that owns the claim. The refresh site must also still hold a readable operand: when the run's own branch has already consumed the claim's origin row (deleted ahead of the landing), the worktree-side refresh refuses "plan operand not readable", and the refresh re-runs from a checkout whose tree still carries the row (the primary at base) - the same checkout-ownership anchor extended from the claim file to the row the refresh reads.

Sixth witness (2026-10-24, dual-mode scheduler session, exec Phase 3 and authoring cap round): the sidecar's declared `plan_identity` extension is itself the name trigger - a record whose sidecar declares the identity must carry the identity-qualified name (`...-p<identity>-r<N>.md`); the legacy-shaped name refused. Self-heal status `unknown` is reserved for a genuinely absent prior round record; when prior rounds exist and the arm went unused, the truthful status is `unused`, with the chain run id adopted from the surviving prior round's sidecar (a fresh mint was refused under run-id continuity). And a reconstructed historical record validates against the bytes it certified (the pre-archive plan bytes), never against the plan's current archived home: a post-archive re-validation fails on source_digest mismatch by construction - a validation-target error, not a record defect.

Seventh witness (2026-10-27, execution run landing): the backfill record's producer shares the naming trap: `scripts/produce_exec_review_record.py` derives its filename from `--artifact-slug`, whose default (the plan basename) carries no `-exec-` token, so a pair can validate clean at `--hard` and still miss the egress evidence leg's name scan. Pass `--artifact-slug <slug>-exec` explicitly when producing the plans-egress record.

Eighth witness (2026-10-30, self-heal-before-unknown-remedy execution run, three arms in one closeout): the checkout-ownership anchor extends to the closeout machinery's own inputs. The boundary-mirror manifest lives in the PRIMARY checkout's session dir even when the mirror subcommand runs from the worktree (a worktree path refused `manifest not found`); the continuity probe's baseline captured in the worktree session dir is COPIED to the primary session dir, never recaptured there; and the code-family chain's `round_start_digest` is the canonical `reviewed_scope_bytes` from `scripts/corrections_record.py` (the diff with bookkeeping-prefix pathspec exclusions), whose sha256 differs from a raw `git diff <base>...<head> | shasum` - derive the digest through the corrections-record reader, never the raw pipe.

Ninth witness (2026-12-05, authoring run, six-unit closeout): rule (3)'s mirror arm, where the owning checkout cannot own the read. The plan's review records sat in the run worktree's own reviews home, and a full `plan_readiness` certification run FROM that owning worktree still refused "no plan review round for slug" under the primary checkout's reviews path. The gate resolves `reviews_dir` from the plan checkout's `facts.md`, which a worktree checkout does not carry (the file is untracked), so the resolution falls back to the primary reviews home even when the worktree holds the records. Running from the primary refuses identically (the records are not transferred before certification), so this arm has no checkout that resolves it; the contract's own `--reviews-dir` flag is the sanctioned override: point it at the worktree's reviews home for in-worktree certification. The `--pre-round` probe needs no flag (it is review-record-independent by design). The refusal text names the primary path, which invites pre-certification record transfer as the remedy; the flag precedes any transfer.

**See also:** #62 (re-derive a script's flag grammar at invocation); #60
(a dispatch text's coverage claim is not evidence about the disk).

## 66. Re-Survey the Filing Destination at Write Time While a Peer Closeout Is in Flight

A shared state note that names a filing duty ambiguously (for example
"filed, or left to the maintenance survey") authorizes a re-derivation,
not the write itself. Immediately before creating a derived record
(backlog row, residual-ledger entry, receipt), list the destination
directory again, and treat a peer session whose landing or closeout is
seconds to minutes old as a filing owner-in-waiting: its closeout may
contain the same filing, richer than the one about to be written. When
the peer's record already exists, fold instead of writing: stand down,
keep the peer's version, and witness the reconciliation. A duplicate
caught only after the write costs a removal commit on top of the filing.

**Principle:** Family D (state-first: the destination listing at write
time is the only current evidence about what a live peer has already
filed; a state note is a stale read the moment its writer moves on).

**Trigger:** filing a derived record whose duty was learned from a
shared state file or session note, while the peer that produced the
underlying work is still live or has landed within the hour.

**Why:** witnessed 2026-10-16 (playbook repo): a shepherd session
derived a residual-ledger row duty from a state entry that left the
filing ambiguous, wrote its own row while the delegated session was
still closing out, and the delegated session filed its richer row less
than two minutes after its landing; the duplicate was caught on the
next read and removed in its own corrective commit, keeping the peer's
record.

**See also:** #13 (re-derive the work item's unclaimed state before a
long run's final write: the queue-work execution shape of the same
write-time discipline); #60 (a dispatch text's coverage claim is not
evidence about the disk: the read-time half of the state-first family).
## 67. Sweep Every Text-Assertion Layer When Retiring Operative Text

**Rule:** when a change retires or rewords a named span of operative
corpus text (a policy value, a doctrine sentence, an enum literal), sweep
every layer that asserts on that text in the same change: the pin and
checker suites AND the test fixtures and golden files. Grep the whole test
surface for the removed literal, not only the owning files and the one
enforcement layer the change already names; a removal validated against
the owning files and its pins alone can strand another layer's pinning
assertion and turn a standing gate bundle red.

**Principle:** Family D (single source of truth: retired text surviving
in a fixture is a stale copy; a removal checklist is a consumer
inventory, and test fixtures asserting corpus text are consumers).

**Trigger:** a task whose acceptance is a zero-match grep over skill or
corpus files, or any retirement of a named text span from operative
files.

**Why:** witnessed 2026-10-16 (playbook repo): a policy consolidation
retired a policy value from two skill files and re-keyed the four pins
targeting the removed arm, but a standing test fixture's profile-by-policy
matrix asserted the removed authorization span verbatim; the plan-gate
bundle regressed, caught only by the task's intermediate review. The
change's consumer inventory had enumerated pins and docs but not the test
suite.

**See also:** #60 (a dispatch text's coverage claim is not evidence about
the disk); #63 (key predicates on stable identifiers, not human phrasing).

## 68. Relay the Fetched Listing Whole and Rerun a Zero-Recognition Verdict

**Rule:** when a tool's fetched output (an automation listing, a query
result, an inventory dump) is passed on as decision input to a mechanical
checker that keys recognition predicates on fields beyond the summary
lines, the input must be the faithful full record set, never a
hand-trimmed transcription. A verdict computed with recognition
zero-matches against an input the checker reports as used may have booked
wrong durable state as a side effect; re-run the check with the faithful
listing before echoing any verdict as decided, and expect the rerun to
correct the checker's own bookkeeping rather than hand-editing the state
file.

**Principle:** Family D (single source of truth: the fetched tool output
is the source of record; a hand-trimmed transcription is a divergent copy
that silently fails every predicate reading the dropped spans).

**Trigger:** relaying a tool listing to a second checker under
output-size pressure, when the relay drops fields the checker's
recognition literals live in (prompt bodies, embedded payloads), and the
checker both decides and books.

**Why:** witnessed 2026-10-17 (playbook repo): a done closeout's
rearm-on-touch check ran against a hand-trimmed scheduler listing with
prompt bodies dropped; the recognizer matched zero automations,
classified the armed recurring parent fresh-absent, and booked a
parent-absent-since fact into the scheduler state file. The rerun with
the full listing recognized the parent, flipped the verdict to parent-ok
with no re-arm owed, and cleared the wrongly-booked absence itself.

**See also:** #24 (a standing automation's prompt is its identity: the
dropped spans were exactly the identity carrier); #60 (a dispatch text's
coverage claim is not evidence about the disk: the same read-fidelity
family on the human side).


## 69. Derive a Downstream Match Pattern from the On-Disk Names, Not from a Citation's Prose

**Rule:** when a mechanical check derives the record names it expects to
exist from a durable document's citation line (a plan's review-series
citation, a changelog reference), re-derive the actual record names from
the directory at check time and reconcile the citation to disk before
enforcing the match; prose citations lag on-disk naming (an infix present
on the records but absent from the citation line), and a glob built from
the citation false-refuses on records that exist.

**Principle:** Family D (disk-first: the on-disk names are the source of
record; a citation's prose is a lossy copy of them).

**Trigger:** writing or enforcing a gate whose expected-file set comes
from a document's citation of record names rather than from a directory
listing.

**Why:** witnessed twice (playbook repo, 2026-10-16 and 2026-10-17): two
archived plans' review-series citations lacked the `-p<hash>` infix the
on-disk series records carried; the archive gate-removal glob built from
the citations reported the series missing and refused the landing, and
the bounded remedy each time was a citation-only commit, a re-land, and a
re-run of the gate.

Third witness (2026-10-31, playbook repo, session-channel-zcode-runtime-derivation-empty execution): the inverse citation form - the plan header carried a literal `-p*` infix segment, which the gate-removal series primitive does not parse (its recognized forms are a concrete `-p<8hex>` token or no infix segment at all, the tokenless form matching the optional infix), so the series reported zero members over records that existed. The remedy was again citation-only: reword the archived plan's citation to the tokenless series form (commit e160db2d6) and re-run the gate. When authoring a plan-header series citation, copy the form from a record pair that passes the gate, never from memory.

Fourth witness (2026-11-14, playbook repo, authoring closeout): a review fold widened the citation to a slug-wide wildcard form, `*plan-review-<slug>*-r*.md`; the matcher treats only a leading `*` or `YYYY-MM-DD` as a date head and escapes every other character literally, so the trailing wildcard was matched as a literal asterisk and the series reported zero members. Unlike the prior citation-only remedies, the defective citation rode a full certification round (the r5 round staged ready=yes over bytes carrying it) before the teardown's gate-removal refused, so the remedy cost a re-certification round over the one-line fix. The cheap catch is pre-fold: run the consumer's matcher over the proposed citation token before folding a review finding that reshapes it, and never widen a template-form citation past the grammar the matcher documents.

**See also:** #62 (re-derive a script's contract at invocation, not from
memory); #63 (key predicates on stable identifiers, not human phrasing).


## 71. Identify the Pinned Gate Invocation Before Repairing a Validator Refusal

**Rule:** when a hard gate refuses and repair looks necessary, first confirm
the exact invocation the owning workflow pins as the gate. A validator that
exposes several modes (a strict full consult, a structural pre-round probe)
can refuse in the stricter mode while the pinned gate invocation passes; the
stricter consult's refusal is not the gate's refusal, and repairing the
artifact the stricter mode trips over (record surgery, metadata backfill) is
unrequested work on a surface the gate never consults.

**Principle:** Family D (state-first: the gate's own invocation form is part
of the gate's state; run the pinned form, never a re-derived variant).

**Trigger:** a readiness, validation, or boundary gate refuses and the next
instinct is to edit records, sidecars, or metadata to unblock it.

**Why:** witnessed 2026-10-17 (playbook repo): a dispatch run executed the
readiness validator's strict consult, hit an ambiguous-series refusal rooted
in a legacy review record, briefly added an identity line to the record, and
only then found the pinned Step 0.5 invocation (`--pre-round`) passes because
it never consults review records; the record edit was reverted. The refusal
class itself is real and was routed to the authoring lane (origin row
`docs/history/backlog/2026-10-17-review-record-legacy-identity-blocks-readiness.md`).

**See also:** #36 (measure the full gate's private dimensions before round
one - the authoring-side inverse: pre-round passing while the full gate
refuses).

## 75. A Review Certification Covers the Panel's Checks, Not the Authoring Gates

**Rule:** a review record's ready verdict is evidence about the panel's own
findings only; it never re-runs the authoring-side mechanical gates (the
pre-round readiness probe among them). When an execution-start structural
gate refuses a freshly certified plan, treat the refusal as a plan defect
whose authoring-time gate run was skipped: re-derive the gate's current
grammar from disk, apply the minimal semantics-preserving plan-maintenance
remedy (canonical-form rewrite, its own commit), re-run the gate, and
continue. Never edit the gate mid-lane and never read the certification as
an override; the review side's scope audit is a subset of the pre-round
probe, so a skipped authoring run leaves exactly this gap.

**Principle:** Family D (the gate on disk is the contract of record; a
certification's prose is a snapshot of one panel's coverage).

**Trigger:** an executor's structural gate refuses a plan whose review
series ends in a ready verdict.

**Why:** witnessed 2026-10-17 (playbook repo): a r4-certified plan failed
`plan_readiness.py --pre-round` at execution start on prose-form class
anchors, a form the anchors-grammar probe refuses; no review round had run
the pre-round probe and the authoring session had skipped the plans-skill
mandate to run it before round 1; the canonical-anchor rewrite passed the
gate unchanged in semantics. Re-witnessed 2026-11-01 (playbook repo, an
authoring run's round 1 preflight): the same probe refused a plan whose
checklist `Commit:` items carried no class tag; adding
`[class: IMPLEMENTATION_REQUIRED]` to every checklist anchor passed the
gate unchanged in semantics - the untagged-anchor variant of the same
grammar gap.

**See also:** #65 (take the validator as the contract over the recipe),
#60 (a dispatch text's coverage claim is not evidence about the disk).


## 86. List the Live Carriers Before Arming a Scheduled One-Shot

**Principle:** Family D (state-first: the automation listing at arming time is the only evidence about coverage already standing; the ask's own wording is a stale read the moment an earlier ask armed).

**Trigger:** any scheduling ask on a repository that already runs scheduled carriers, especially a resume ask following an operator pause, which may itself have armed one.

**Rule:** Follow `AGENTS.md` (`Scheduling asks (verb contract)`): list existing automations before arming so overlap is visible, create a new carrier for an ask that adds or re-issues a mandate, and patch only on an explicit move of the asking session's identified carrier; payload-side checks (branch claim, merge lock, disk re-derivation) resolve any runtime collision.

**Why:** witnessed 2026-10-18 (playbook repo): three one-shot carriers covering the same wall-clock window fired together, and two sessions executed the same authoring resume in parallel. The collision resolved cleanly because the coordination surfaces held: the second reader adopted the stale claim through its own takeover rules, detected the winner's staged record diverging from its own panel returns at the staging surface, and stood down before any mutating write (#13's discipline at the staging boundary). Both sessions had still spent full review panels, and the redundant session's findings survived only in its conversation. The duplicate-parent tripwire covers the recurring loop carrier; nothing gated stacking ad-hoc one-shots. Second witness 2026-11-16 (same repo): three identically-prompted exec one-shots armed in one operator window all fired within the same second, and their sessions raced the same two queue entries; both races resolved through the disk re-derivation at work time, after one session had built a full duplicate implementation before runtime checks stood it down (under the superseded patch-never-stack wording, pre-arm listing had been meant to prevent stacking). Third witness 2026-11-29 (same repo, sess_ac196e84 / sess_483448c3): two sessions following the old patch-never-stack wording patched the same carrier in opposite directions within half a minute; the operator corrected the rule live that an ask adding or re-issuing a mandate creates a new carrier, while patching is only for an explicit reschedule or move of one carrier.

**See also:** #13 (the run-side stand-down when a peer lands the same unit mid-run), #66 (the write-time destination re-survey while a peer closeout is in flight).

## 87. A Stand-Down Routes Its Uniquely-Held Evidence Before Ending

**Principle:** Family D (state-first: once the winning session owns the lane, its records are the only capture surface; evidence held only in the stood-down session's conversation has no disk existence after that session ends).

**Trigger:** standing down on a collision (a peer took the claim, landed the unit, or owns the staging surface) while holding review-panel returns, measurements, or witness notes the winner's records do not carry.

**Rule:** Before ending, route every uniquely-held item of evidence durably: name it in the stand-down report with its full substance (measurement, anchor, concrete fix), or file it beside the winner's record once the lane settles. A report is durable; a conversation transcript is not.

**Why:** witnessed 2026-10-18 (playbook repo): a redundant session's two-worker review panel returned three measured residuals the winning session's certified record and residuals row do not carry; they survived only because the stand-down report named each with its measurement and concrete fix, which is what let the follow-up pass route them beside the winner's row. Listing under #86 exposes overlap context while payload-side checks resolve the collision; this rule contains the cost when a parallel session stands down.

**See also:** #86 (listing exposes overlap; payload-side checks resolve collisions), #13 (the stand-down discipline whose report carries the evidence), #66 (fold into the winner's record instead of writing a duplicate).

## 97. Compose an Exact-Match Edit Anchor From a Fresh Read, Never From an Earlier View

**Principle:** Family D (state-first: the bytes on disk at edit time are the only anchor of record; a remembered span is a stale read).

**Rule:** when drafting an exact-match replacement, read the target span immediately before composing the anchor, and after any multi-line edit to a syntax-bearing file run that file's parser (or at minimum a diff review of the single edit) before anything else consumes the file.

**Why:** witnessed 2026-10-19 (playbook repo): a help-text edit was anchored from a `sed` view read several operations earlier; the reconstructed anchor differed from disk by one punctuation character and the edit landed at a shifted boundary, turning a closing paren into a tuple and breaking the module's syntax. The corruption surfaced only in a later diff review; a parser run immediately after the edit would have named it in one line. Same family as #94's fresh-bytes rule, narrower shape: per-edit anchors, not scripted structural moves.

**Shape trigger:** any exact-match edit whose old text is quoted from memory, from an earlier read, or from a command output rather than re-read at edit time.

## 105. Count Each Partition Class per Member, Never by Subtraction

**Principle:** Family D (disk-first: a class membership is a property of the member, established by testing the member; a complement count derived from an unverified total is a guess carrying a measurement's label).

**Trigger:** an inventory or audit that splits a population into classes (resolving vs dangling links, tracked vs stray files, matching vs non-matching records) and reports per-class counts into a durable artifact.

**Rule:** count every class by probing each member directly (resolve the link, stat the file, run the predicate), and reconcile the measured classes' sum against the population total. Never derive a class count by subtracting another class's count from the total, and never classify a member by pattern-matching its target text or name: the pattern proves the text's shape, not the property. A count not obtained by direct per-member measurement must not be labeled as measured or verified on disk.

**Why:** witnessed 2026-10-18 (playbook repo): a runtime-home inventory classified the home's symlinks by target-text glob and derived the resolving class as the complement of the backup-link count (73 of 126). Per-link resolution showed 66 resolving and 60 dangling, because 7 live-named links whose target text named the primary checkout pointed at files retired from the repository. The subtraction-derived partition passed as a disk measurement into a filed backlog row until the review panel probed per link.

**See also:** #69 (derive a match pattern from on-disk names, not from a citation's prose - the false-refuse sibling of this false-pass shape); #78 (prove landedness from witnesses, not diff metrics); #74 (treat a zero-count success as unverified until the consulted tree is confirmed).

## 109. A Lost Lock-Acquire Capture Orphans the Hold

**Rule:** parse the merge-lock acquire's stdout into its variables inside the same shell invocation that runs it (capture once, extract each field), and run the landing in that same shell; a capture construct that yields empty (quoting or subshell loss) leaves the hold acquired with no usable token record, and the exiting shell orphans it. Recovery for an orphaned hold: verify the hold record's holder pid is dead, run the orphaned-release subcommand (`merge-release-orphaned`), then redo acquire plus landing in one shell. Never leave an orphaned hold standing and never re-acquire over one.

**Principle:** Family D (a hold's own records are the recovery source; the orphaned-release arm exists for a hold whose owner output is gone).

**Why:** witnessed 2026-10-19 (playbook repo): the acquire's eval-style capture produced empty lock variables, the landing refused on the missing `--message`, and the exited shell left the hold orphaned; the orphaned-release subcommand passed after the holder-pid check, and the same-shell redo landed unchanged.

Second witness (2026-10-27, playbook repo, exec-mode ad-hoc run): the lock directory itself was externally deleted between the acquire and the landing helper's invocation (a peer's cleanup swept it), so the helper refused "merge lock directory does not exist" while this session's holder was alive. That state is not an orphaned hold - no hold record survives to recover - so the orphaned-release arm does not apply; verify the directory's absence on disk, then re-acquire and run the landing in one invocation, which also shrinks the window the two-step composition exposes to the next external sweep.

Third witness (2026-11-19, playbook repo, authoring run's PLAN-PROMPTS freeze): acquire, edit, and commit ran in one shell, but the landing sweep refused the commit on checkout record-state gates and the shell exited without a release, leaving the hold orphan-held by a dead pid. Recovery per this rule: verify the holder pid dead, run `done-lock.sh release-orphaned`, redo the transaction. The one-shell discipline covers the happy path only: a refusal path that skips release strands the lock when the shell dies, so release or finalize inside that shell before exit, or the orphaned-release recovery applies.

**See also:** #35 (lock exports die at the tool-call boundary; the hold record is the recovery source), #34 (re-derive landing-helper flags from refusal messages).

## 110. A Resumed Run Takes Over the Inherited Execution Claim Before Work

**Rule:** a session resuming another session's execute-plan run re-binds the inherited claim at start per the claim gateway's stale-foreign-takeover arm (re-read, unlink while it still names the foreign session with a stale `updated:`, recreate under this session's id); a claim refreshed inside the cadence window is a fresh foreign claim and refuses the start instead. A continuation that skips the takeover cannot release at closeout (release is owner-bound and refuses a foreign session id); after the worktree is removed, its discharge is the claim gateway's sweep arm, which deletes claims whose plan is landed and whose branch holds no worktree.

**Principle:** Family D (the claim's session line is keyed state; rebind it where the release will read it).

**Why:** witnessed 2026-10-19 (playbook repo): a resumed run inherited the original session's claim and skipped the takeover, so closeout `release` refused on a session-id requirement; the sweep after worktree removal deleted the run's own claim (plus one already-spent peer claim) and the closeout completed.

**See also:** #35 (the same one-shell discipline for lock context), #96 (the same closeout's bulk answers for transferred reviews).

## 112. After a Restore-Based Reconciliation, Verify the Index, Not Only the Worktree

**Principle:** Family D (state-first: a checkout's restore writes more surfaces than the one you read back; the index is the silent one).

**Trigger:** any post-landing reconciliation or stale-checkout restore that runs a wholesale or containment-delta restore arm over the primary checkout, before declaring the checkout clean.

**Rule:** after a restore-based reconciliation completes, read `git status --porcelain` (index plus worktree), never a working-tree diff alone: a restore arm can leave the pre-restoration bytes staged in the index while the worktree holds the fresh bytes, presenting later gates with unowned staged dirt that looks like a peer's staging violation. The remedy is a per-path `git restore --staged` after confirming the staged bytes equal an ancestor blob (the stale-checkout discriminator's half-synced arm), never a blanket reset. A porcelain entry whose staged and unstaged diffs are both empty is index stat-staleness, not dirt: `git update-index --refresh` clears it; refresh before dirt attribution or before any gate whose pre-refusals read the porcelain snapshot.

**Why:** witnessed 2026-10-19 (playbook repo): a landing's reconciliation receipt reported a wholesale restore plus per-path containment-delta restores with exit 1; the working tree matched the new tip, but the index still held the pre-landing ancestor blob of the restored log file, and the checkout read as carrying a foreign staged reversal until the index entry was cleared. The receipt's exit code was the only surface that flagged the block; the index residue surfaced only through the porcelain read. Witnessed again 2026-10-28 (playbook repo): a primary checkout carried the pre-landing freeze blob staged on a log path the landing had touched; `git log --find-object` resolved the staged bytes to an ancestor commit before the path was cleared, preserved as a labeled stash per the foreign-dirt preserve precedent rather than discarded. Third witness 2026-11-03 (playbook repo, pre-landing): the primary checkout showed a staged-looking `M` on a diagnostics log with empty staged and unstaged diffs on both sides; one `git update-index -q --refresh` cleared it, separating stat staleness from the content-divergence arms above before a landing's staged-state pre-refusal could misfire.

## 122. The Execution Landing Does Not Archive the Plan; the Archive Move Is Its Own Landing

**Principle:** Family D (state-first: what the landing tool actually mutates, not what the ceremony implies).

**Trigger:** a plan execution's merge-locked landing, when concluding the executed plan is archived by that landing itself.

**Rule:** the squash landing lands branch content only; the executed plan's move from the plans root to the completed archive is a branch commit the executor composes and lands through a second landing call (the egress backfill record carrying the archived bytes' sha256 gates it). After the implementation landing passes, verify the plan's archive location on disk before teardown; a missing move means the archive landing is still owed.

**Why:** witnessed 2026-10-19 (playbook repo, execution run): the first landing passed with the egress record present, but the plan stayed at the plans root; the move was composed as a branch commit and landed as a second squash. The same shape repeated the prior day's run, and the gate-removal squash-accounting row records the accounting twin of it. Third witness (2026-10-21, certification-seal-landing-survival landing): when the archive move rides the same squash, any post-squash step that resolves the plan's review series by identity (the readiness oracle keys `plan_identity` to the pre-archive active path) finds nothing at the completed path; run such a step against the pre-archive identity or order it before the move (residual L1 in `docs/history/backlog/2026-10-21-seal-landing-survival-review-residuals.md`). Fourth witness (2026-11-21, maintenance false-stop execution): running `plan_readiness.py` on the completed path returned `no review artifact`; validating R14 with `--source-plan` set to the pre-archive path resolved the archive twin and passed. Use the pre-archive identity for readiness and review lookups after a move. See also #104 (the origins archive gate's covered-row arm) and #107 (the egress record the archive move wants).

## 123. A Squash Landing Absorbs the Branch; Post-Landing Branch Work Rebases as a Reset

**Principle:** Family D (state-first: the branch no longer contains unique history once its squash landed).

**Trigger:** rebasing a branch onto a moved main after the branch's content already landed as a squash commit.

**Rule:** once a branch's content landed as a squash, every branch commit conflicts against its own landed copy at rebase - the rebase replays identical changes onto text that already contains them. The remedy is not conflict resolution but a reset: point the branch at the new main and re-apply only the genuinely residual commits (a post-landing archive move, a late rider) as fresh commits, then land that. Detect the shape by the conflict appearing in the branch's own hunks, and confirm with a grep of main for the branch's distinctive added lines before touching the rebase.

**Why:** witnessed 2026-10-19 (playbook repo, execution run): after the implementation landing passed, main moved; rebasing the branch for the archive-move landing conflicted inside the branch's own test file, with the HEAD side already carrying the corrected lines; the branch was reset to main and the archive move recommitted, landing cleanly. See also #112 (the staged residue the same landing left in the primary index) and #101-family (landing critical sections serialize under the merge lock; peers move main between a certification and its landing).

## 125. The Learn Marker Recipe Binds Every Project-Corpus Write

**Principle:** Family D (the write gate is part of the corpus's state, not part of the learn invocation).

**Trigger:** appending to `docs/maintenance/development_lessons.md` from any flow - a harvest duty, a closeout, an ad-hoc fix - where the session does not think of itself as running learn.

**Rule:** refresh the skill-gate learn marker per the skill-gate README (the `session_channel.py` subprocess verbatim, then `skill_gate.py --write-marker learn`) before EVERY write to the project lessons corpus, whoever owns the surrounding flow; a write without its marker is silent missing telemetry, and skipping it because the write is not a learn run is the failure.

**Why:** witnessed 2026-10-19 (playbook repo): a maintenance closeout's harvest appended four lessons straight to the corpus without the marker; the gate is edit-time and no validator caught the miss; only a later learn run's corpus-gate re-read surfaced it.

**See also:** #38 (a verdict-bearing command's status must be observed directly).

## 128. After a Completed Rebase the Next Rebase Is the Plain Form; Past a Diverged Fork Rebase Only the Owned Range

**Principle:** Family D (recover and land through the owning machinery against current state).

**Trigger:** a landing refused as stale-base while the merge lock is held, on a branch that may carry commits older than the current work.

**Rule:** two disciplines. First, once a branch has been rebased onto a base, the next refresh is the plain form (rebase onto the new tip); re-using an earlier onto-boundary after the branch moved replays the entire main line into conflicts. Second, when the branch forked long ago, inspect the range between the fork and the owned work: stray commits below the owned range stay behind (rebase with the owned base as the boundary), hunks in shared rolling logs resolve to the target side when the target already carries the re-witnessed line, and the landing retry runs immediately under the still-held lock because the base races peers; re-verify the certified digest after every replay.

**Why:** witnessed 2026-10-19 (playbook repo): an authoring branch forked before a main rewind carried era-stray commits that surfaced only as landing conflicts; the landing refused stale twice as peers landed through the window, a mis-boundary second rebase replayed the main line, and the plain form then landed all nine owned commits cleanly with the certified digest unchanged while the strays stayed behind for their own disposition.

## 132. Committed Witness Lines Name Paths and Dates, Never Branch-Local Shas

**Principle:** Family D (single source of truth: a committed record cites identities that survive the landing, and a pre-landing commit sha is not one of them).

**Trigger:** writing a registry audit note, a lesson witness, a backlog row, or any other tracked text that cites the run's own commits while the run's branch has not yet landed.

**Rule:** a squash landing erases every pre-landing sha, so a committed witness that cites task-boundary or address-pass commits dangles on the base branch the moment it lands; name the artifact paths, the dates, and the record files instead, and keep shas in the gitignored run records (manifest, sidecars, receipts) where they are telemetry. Sweep the branch's tracked diff for seven-plus-hex sha literals before the landing call. The done skill's rule names only the landing digest; this is its general form.

**Why:** witnessed 2026-10-20 (playbook repo): a registry audit note cited three task commits and two address commits, and a lesson witness cited a boundary commit; a pre-landing rebase renumbered all of them and the squash would have left six dangling references on main. Caught by a pre-landing sweep and rewritten as paths and dates in one additive commit.

**See also:** #82 (ceremony-cited review records carry the full digest re-derived from disk: the digest a record MAY carry is the artifact's content hash, never a commit identity).
## 134. A Direct Commit's Pure-Reversal Hunk Is a Peer Clobber, Not an Edit

**Principle:** Family D (single source of truth: every staged hunk is attributable to the session's own edit; a hunk that only removes text a newer landing added is the stale-read clobber signature, whatever the landing path).

**Trigger:** committing by explicit path in a shared checkout (a learn, investigate, or backlog commit on the base branch) while peers land, when a staged path's hunk is pure deletion, is a pure addition of text you did not write, or the path is outside the commit's declared edit set.

**Rule:** lesson 6's run-scope diff check applies to direct commits as much as to squashes. Before `git commit`, word-diff each staged path against HEAD. A hunk that only removes text is foreign unless you deleted it on purpose; `git log -1 --format=%cd -- <path>` newer than your last read of that file proves it reverses a peer landing. Then re-read the file from HEAD, re-apply your edit, and never stage a path the commit's purpose does not name. A pure-addition hunk you did not write is the same signature in the resurrection direction (a peer's just-pruned span re-added by a stale-read write), so the path-age test runs on every staged path whatever its hunks' direction. When the path sits under a pinned surface (`agents/skills/maintenance/`), run the pins suite before committing; a red pin on the base branch stays red until some later run happens to execute the suite.

**Why:** witnessed 2026-10-19 (playbook repo): a learn commit (ce3a984b8) nine minutes after a peer landing (19866b067) staged `agents/skills/maintenance/survey-arms.md` with a pure deletion of the sentence that landing had added. The commit's subject named lessons and a backlog witness, not that file. The pins suite went red on main and stayed red for a day, until an unrelated ad-hoc run's suite reconciliation traced it with `git log -S` and restored the sentence byte-verbatim (a42e0e1d4). Re-witnessed the same day in the resurrection direction: an investigate entry commit (563d2e2e, 15:39) written from a read taken before a peer's direct commit seventeen seconds earlier (0c6a66f3f) had pruned a dispatch entry re-added that entry as a pure-addition hunk inside the commit's own declared rolling log; neither the pure-deletion signature nor the declared-path test fires on that shape, the path-age test does, and the resurrected entry stayed dispatchable for about twenty hours until the next monitor prune (93fff300b).

**See also:** #6 (the squash-landing form of the same signature), #129 (re-derive state at each acting turn), learn Step 1.8's own-edit staging check.

## 138. A Skill Root's Authored Set Is Its Tracked Top-Level Directories

**Principle:** Family D (single source of truth: the repo-authored skill set is the tracked, one-level-deep tree under the skills root; a runtime cache nested beneath it is neither loaded by the runtime nor owned by the repo, so a checker that scans it reports on files nobody here authors).

**Trigger:** a skill tree under a discovery root holds a nested or gitignored subtree (a vendor sync cache, a runtime's own synced-skills directory); a sweep checker warns about a path under it; or a nested skill fails to appear in a runtime's skill list.

**Rule:** scope skill-tree checkers to the tracked set (`git ls-files` under the root, or depth one), never a bare recursive glob. Diagnose a missing skill by depth before frontmatter: the runtime discovers skills directly under each root, so a `SKILL.md` two levels down is not found however valid it is. Never hand-edit a nested externally managed cache to silence a checker; the next sync overwrites the edit.

**Why:** witnessed 2026-10-20 (playbook repo): the description-length checker (`rglob("SKILL.md")`) warned at every landing about two files under the gitignored `agents/skills/synced/` cache written by an external skills sync; neither appears in the runtime's loaded skill list, while all 47 top-level skills do.

**See also:** #135 (a warning nobody reads is no gate), AGENTS.md Vendored Asset Sync Rules (autonomously managed trees are never vendored or hand-edited), `how-to-write-skills` frontmatter requirements (the authoring cap).

## 141. Seal Anchors Die in the Squash: Re-Run the Oracle on the Base

**Principle:** Family D (single source of truth: a record field a gate resolves through git must name an identity that exists on the base branch after the landing; #132's run-record carve-out holds only while no verifier consumes the sha).

**Trigger:** closing a plan review round in an authoring worktree writes the seal's `round_start_commit` and `round_close_commit`; a rebase or squash landing follows; or a landing report declares the plan execution-ready without an oracle run on the landed base.

**Rule:** both history rewrites the workflow prescribes orphan the commits a seal names. The pre-landing rebase makes the validator refuse in-branch until the anchors move to the replayed tip; the squash landing removes every branch commit from the base's ancestry. So the landing is complete only when `scripts/plan_readiness.py <plan>` passes on the base branch. On an anchor-leg refusal over byte-identical bytes, re-anchor both commit fields to the landing commit, whose plan blob re-hashes to the sealed digest. Record the move in a `landing_note:` line and leave the gate alone. Expect the refusal when the seal is correct: a seal that resolves for the record's round is verified, while one that fails to resolve (short shas, a round mismatch) degrades to the exact-match rule and passes with a warning.

**Why:** witnessed 2026-10-20 (playbook repo): an authoring landing (`docs/history/plans/2026-10-20-usage-wall-probe-before-timed-resume.md`) reported complete with teardown done, and the oracle on main refused its lesson-#32-compliant seal on the anchor leg; the pre-landing rebase had already forced one in-branch re-anchor of the same fields. A seal census found 7 of 37 seals anchored on main; of twelve open plans, the two refused were the two whose seals resolved for their latest round, and the rest passed through the degradation warning or on re-anchored seals. The re-anchor passed the oracle without touching the bytes or the gate.

Prevention witness (2026-11-18, an authoring landing): the landing rider re-bound the certified round's seal entry (round_start_commit/round_close_commit) to the landed squash commit before the seal was committed, so the corrections grading resolves its anchors on the landed history instead of taking the degrade-to-exact-match default; the pre-squash rounds' anchors were left as history (unresolvable after the branch teardown), the graded round being the certified one - re-binding the one round that grades beats re-scanning the seal afterwards.
**See also:** #137 (the consumer side: an anchor-leg refusal over unchanged bytes is a filed gap, never a silent skip), #132 (committed witness lines never cite branch-local shas), #136 (a fail-open default for the unknown case becomes the common path), #32 (the machine-resolvable seal shape), backlog row `docs/history/backlog/2026-10-07-corrections-graded-freshness-post-squash.md` (fix of record: an unorphaning anchor leg or a landing-written `landed_as` witness).
## 143. Serialize Mutation-Probe Workers Against Peer Review Workers Sharing One Worktree

**Principle:** Family D (single source of truth: a reviewer's reviewed-files-unchanged guard reads the shared tree as evidence, and a peer's sanctioned temporary mutation makes that evidence lie).

**Trigger:** an orchestration that runs several review workers concurrently against one worktree, when any worker validates tests by temporary mutation (mutate the code or a fixture, run the suite, revert).

**Rule:** a testing worker's temporary mutation probes are writes to the reviewed tree, so every other worker's unchanged-files check observes them and can raise a false external-writer alarm against the author under review. Either serialize the probe-mutating worker against peer workers, or have each worker pin before and after digests of the files it reviews and attribute a digest change to its own disclosed probes before raising the alarm. A probe-mutating worker must disclose its plan to the orchestrator up front so the serialization decision can be made before the round starts.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 1 review): a correctness worker's reviewed-files guard fired mid-round while a concurrent testing worker ran disclosed, fully reverted mutation probes; the tree re-verified byte-identical and the alarm was attributed to the probes. Without the disclosure the signal would have stood as an unexplained integrity failure.

**See also:** #64 (probe mechanics: never probe pin mutations with an in-place editor that leaves residue), #31 (a worktree's untracked run artifacts are the run's own estate to protect).

## 145. A Deliberate Duplicate Is Pinned by a Same-Fixture Parity Test

**Principle:** Family D (single source of truth: a deliberately duplicated recipe is one contract in two copies; the parity pin is what makes the second copy a view of the first).

**Trigger:** adding or reviewing a helper copied between modules instead of imported (to preserve a dependency direction or keep a leaf dependency-free), and any later edit to either copy.

**Rule:** when duplication is deliberate, pin both copies with one parity test over the same fixture (a real end-to-end leg plus a synthetic-input leg where the contract has edge shapes); without the pin, drift between the copies is silent, because no import failure or suite asymmetry can surface it. Name the owning original in the copy's docstring so the pin's intent is discoverable.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 2 review): the staging validator grew its own copy of the primary-checkout resolver the done-sweep gates library owns (docstring names the owner; no import, preserving dependency direction); the review flagged the missing parity pin, and one same-fixture parity test (a real two-worktree leg, a fabricated porcelain-list leg) closed it.

**See also:** #143 (the same task's serialization rule for review workers sharing one worktree).

## 150. An Owed Offset Survives Only on a Tracked Path with an Owner

**Principle:** Family D (single source of truth: a disclosed obligation is authoritative where it is tracked; a run log's disclosure is a witness, never an owner).

**Trigger:** landing a change that grows skill text past its byte budget while the repo's offset discipline still runs at review time, and recording the owed offset in the implement log.

**Rule:** carry the owed byte offset onto a tracked surface a later run actually reads (a named later task's existing item in the same plan, or an open backlog row naming the file and the owed size). A disclosure that lives only in the run's log leaks when the log is archived, because nothing later reads it back; the tracked row, not the log line, is the record the pricing obligation consumes.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 3): a skill-file byte growth was priced at review time and carried explicitly onto the plan's existing later-task anti-growth item, updating the owed total in the same change; the carry, not the log disclosure, is what keeps the debt collectable.

Re-witnessed 2026-10-20 (playbook repo, corrections-chain Task 4): the carried debt was paid by exactly the route the rule predicts. The targeted later task read the owed total and landed it as deletions-only trims of superseded enumeration text (1978 bytes from the same file against the owed 1959), leaving the file net-negative for the plan; the tracked item was read back and collected, not rediscovered.

**See also:** the skill-text anti-growth rules in this repository's AGENTS.md (review-time pricing pending the byte-budget gate).

## 151. A Contract Edit Sweeps Its File's Disclaimers and Case-Space Inventories

**Principle:** Family D (single source of truth: a contract's same-file mirrors and case-space inventories are derived views; updating the source without the views leaves the file contradicting itself).

**Trigger:** rewriting a contract sentence or adding a case to its case space in a shared doc that also carries a single-homing disclaimer or an inventory enumerating that case space.

**Rule:** in the same change, sweep the file's sibling prose surfaces that scope against or enumerate the edited contract. A "does not restate it" disclaimer must carve out mirrored pinned sentences that legitimately restate part of the contract; every enumeration of the contract's case space gains the new case. The sweep crosses the file boundary when the enumeration lives on another file's owned surface (a helper's docstring, a README's pinned-idiom sentence): grep the repo for the contract's artifact names, not just the edited file. An unscoped disclaimer over-claims, a stale inventory under-claims, and both read as the file disagreeing with itself.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 4 review): the skill-gate README's "does not restate it" disclaimer was contradicted by its own pinned idiom sentence, and the lessons-recall README (the contract's designated owner) gained a new precedence source while its own per-session isolation inventory still stopped at the earlier cases. Two one-line folds closed both (the disclaimer scoped to the pinned sentence; the inventory gained the clause).

Re-witnessed 2026-10-21 (playbook repo, corrections-chain operator-ack r1 review): one same-file residue and two cross-file ones (a helper docstring; a README pinned-idiom sentence whose consumer inventories missed the derivation's new third consumer class); the cross-file pair drove the extension above (`docs/history/backlog/2026-10-21-corrections-contract-doc-residues.md`).

Re-witnessed 2026-10-30 (playbook repo, agent-type-affinity plan Task 1 review): a new exemption token declared in decisions.md's fresh D1/D2 sentences was missing from the same bullet's closed sanctioned-reason enumeration and fall-through list; the plan review staged it blocking and the fix pass wove the token into both.

**See also:** #26 (the fold-time re-sweep of scope-declaring plan surfaces), #67 (the retirement-direction sweep over pin and fixture layers), #144 (executable-prose co-evolution for a refusal's help), #145 (the pinned mirror a disclaimer must carve out).

## 155. An Agreement Test Pins the Cross-Reference, Not Only the Shared Vocabulary

**Principle:** Family D (single source of truth: a consumer surface's restatement of a canonical rule is bound to it by the reference, not by the vocabulary; a vocabulary-only pin passes on an unbound restatement that then drifts into an independent rule).

**Trigger:** writing or reviewing a text-contract test that asserts a producer doc and a consumer doc agree on a canonical rule (skill text, contract docs), or folding a review finding into one.

**Rule:** the agreement test asserts the cross-reference itself - the consumer-side phrase tying the surface to the canonical definition, byte-exact per #140 - alongside the shared vocabulary and operand shapes. Vocabulary presence holds whether or not the binding pointer exists, so a vocabulary-only agreement test cannot catch a consumer silently becoming an independent statement of the rule.

**Why:** witnessed 2026-10-21 (playbook repo, plan gate-removal-closeout-accounting Task 1 review): the skill-text agreement class pinned the producer's canonical rule arms and the consumer's prescribed invocation operand shape, and both held while nothing bound the consumer text to the producer's rule; the fold asserted the consumer-side cross-reference phrase, making the binding itself the pinned contract.

**See also:** #140 (the byte-exact quoting the phrase assertion inherits), #145 (the parity pin for deliberately duplicated logic - a distinct shape from a referenced restatement), #151 (the edit-time sweep over sibling surfaces that restate a contract).

## 158. A Doc That Names a Command Names the Executable Form

**Principle:** Family D (single source of truth: prose that restates a command the code prints is a consumer restatement, bound to the executable form, not to an idealized one).

**Trigger:** writing or reviewing operator documentation that paraphrases a command a script prints or runs.

**Rule:** settle the documented form by running the surrounding procedure, not by what the procedure should require: a live probe showed plain `git worktree remove` refuses on any untracked file while the gate does not promise a porcelain-clean tree, so the documented command is the forced form plus its verification precondition, verbatim with the script's printed line.

**Why:** witnessed 2026-10-21 (playbook repo, plan gate-removal-closeout-accounting Task 2 review): done SKILL.md step 5 said "without force, using the sanctioned command the pass printed" while the pass printed `git worktree remove --force`; the operator following the doc verbatim hits exit 128 on the first untracked file.

**See also:** #155 (the agreement pin that holds such a restatement to the canonical form), #149 (doc/code drift as a review finding class).

## 163. Re-Pin Every Certified Code-Family Home After a Tip Move

**Principle:** Family D (single source of truth: the certified range is one fact recorded in four homes, and a tip move invalidates all four together).

**Trigger:** a clean code-family review round has been certified (seal block, sidecar, record, plans-egress backfill record) and the branch tip then moves: a bookkeeping boundary commit (the residual row the round itself backlogs), a pre-landing rebase onto an advanced base, or a merge-base change that alters the branch delta.

**Rule:** treat the four homes as one record keyed on `reviewed_base...reviewed_head`: after any tip move, recompute the delta digest at the new merge-base, rewrite the seal block's anchors and range, the sidecar's `certified_range` and `source_digest`, the record's Round and Source digest lines, and the backfill record's range and digest, then re-run the staging validator through the code-source context before the lock. A home left at the old tip refuses later with `the round-start bytes do not re-hash` or `is not an ancestor of HEAD`, and the plan-family landed-anchor recovery does not apply to the code family.

**Why:** witnessed 2026-10-21 (playbook repo, certification-seal-landing-survival execution): r2 was certified at the fold tip, then the residual-row append, the rebase onto the advanced main, and the base re-pin each required a hand re-pin of all four homes (three re-pins, each re-validated green). The Step 3.4 sentence already calls backlog rows bookkeeping outside the digest, while the code-family digest hashes the whole branch diff; that seam is the open row `docs/history/backlog/2026-10-21-code-family-certification-stale-after-tip-moves.md`.

**Second witness** (2026-11-16, playbook repo, churn-trigger-degraded-round-comparability execution landing e73e009fc): a pre-landing rebase replayed the certified range unchanged (the recomputed range digest was byte-identical) and the four homes were re-pinned to the replayed base/head, but `verify-digest` still refused at the post-archive tip: its advance rule hashes the process HEAD, and the archive move is a reviewed-path delta (the plans root is not a bookkeeping prefix), so the refusal fires by construction at every plan-execution landing that archives its own plan. The binding freshness evidence at that boundary is the staging validator re-run through the code-source context (`--source-code-repo` with `--source-code-plan` and `--verification-head` at the replayed range head); record the refusal and its advance-rule reason beside the passing validator run in the run manifest, and never read the refusal as a stale certification.

**See also:** #65 (the validator is the contract over the recipe); #123 (post-landing rebase semantics); #128 (rebase range after a completed rebase).

## 164. Quote a Closed Vocabulary From Its Validator at Every Producer Surface

**Principle:** Family D (single source of truth: a validator's closed enum owns the field's vocabulary; a producer-facing surface that mandates the field without quoting the owner's values invents a scale that refuses at validation time).

**Trigger:** assembling worker prompts, shared catalogs, or sidecar instructions for a pipeline whose downstream validator enforces closed vocabularies; or writing a catalog line that mandates a field by name without stating its allowed values.

**Rule:** before dispatch, extract each closed set from its validator and paste it verbatim into every producer-facing surface that mandates the field. Parent-side mapping of a near-miss value onto the closed enum at synthesis is recovery, not prevention: it costs a refused record and a revalidation pass every time the invented scale diverges.

**Why:** witnessed 2026-10-10 (playbook repo: three vocabularies refused across one authoring session's review rounds) and re-witnessed 2026-10-21 (plan-validation-command-undefined-repo review r1): the lens-worker return schema offered `verified|likely|speculative`, the staging validator's closed enum is `hypothesis|strong-evidence|verified`, and synthesis mapped the finding to `strong-evidence` before the re-run passed. The worker-facing catalog (`agents/skills/review-agents/severity-calibration.md`, "Required on every finding") mandates `confidence` without enumerating it, so every assembled prompt reinvents a scale.

**See also:** #146 (the refusal wording routes the diagnosis once it fires; quoting the enum keeps it from firing), the 2026-10-10 review-loop dispatch-closed-vocabulary origin row, folded into `docs/history/plans/completed/2026-10-23-review-loop-staging-vocabularies.md` (the adoption fix and the fourth-vocabulary witness), review-staging's closed-enums line (the doc-side statement this rule extends to the worker side).

## 167. Mirror Untracked Run Records Out of a Worktree Before the Closeout Stages Run

**Principle:** Family D (state-first: the only copy of a gate-required run
record must never live in a directory whose contents the closeout stages
rewrite, and a record-bearing claim about a deletion names its producer).

**Trigger:** a done-run closeout executes from an execution worktree whose
reviews home still holds untracked records (review records, exec backfills,
seal witnesses) not yet copied to the primary checkout's home, or a
mid-run gate reports a previously present record missing.

**Rule:** before the closeout stages run, copy every untracked record from
the worktree's homes to the primary checkout's homes; and when a record is
nonetheless lost mid-run, recreate it from the run's session logs, re-mirror
it, and file the unknown producer as an open issue rather than naming a
mechanism the code does not show. The witness below initially misattributed
the deletion to the docs-branch sync's restore pass; reading the code before
writing the rule shows that pass is create-only (`O_EXCL`, skips existing)
and neither the sync nor the done commit stage carries an untracked-file
deletion leg, so the producer is unattributed; the 2026-10-27 closeout enumeration left it unresolved and closed the row with the mirror-before-closeout preservation arm landed.

**Why:** witnessed 2026-10-21 (playbook repo, scheduled execution run): a
gate-required exec backfill record vanished from the worktree reviews home
after the commit stage's docs-branch sync pass, and the landing gate flagged
it missing; the record was recreated from session state and re-mirrored, but
the run's closeout record blamed the sync pass, an attribution the
archaeology (2026-10-22, learn capture) could not confirm - the lesson text
was rewritten from the misattributed to the open-attribution form rather
than letting a wrong mechanism stand in the corpus.

**See also:** #31 (worktree recreation is not recovery for untracked run
artifacts - a witnessed deletion class with a known producer), #166
(transfer the run inputs in before the done boundary setup - the inbound
half of the same reviews-home discipline), the closed backlog row's
landing (producer unresolved after the 2026-10-22 enumeration; this
rule's second arm is the landed mirror-before-closeout preservation).

## 169. A Backlog-Row Citation in Durable Text Rots at the Covering Landing

**Principle:** Family D (single source of truth: once a covering landing deletes its row, the row's durable fact lives in the landing commit's receipt line, not in a path that no longer exists).

**Trigger:** writing or reusing a rejected-alternative, cluster, or witness citation that names a `docs/history/backlog/*.md` path, especially one copied from an older entry's citation line, or authored by the same change that deletes the cited path (born stale: no prior rot window exists to catch it).

**Rule:** re-derive every backlog-row citation from disk (existence probe plus `git cat-file` at the tip) immediately before reuse; when the covering landing deletes the row (the covered-row rule; ad-hoc landings print `EXEC-PROMPTS-PRUNE` receipts), cite the covering landing commit or the `completed/` twin instead of the row path; the entry checker accepts a `.md` span without resolving it, so the author owns the resolution. When the deletion rides the same change that writes the citation, cite an anchor that already exists at authoring time - the row's admission commit or the change's own archived covering record - never the future landing's sha; phrase the citation without a backticked repo path when the change's own validation sweeps taught paths for existence, so no path-sweeping gate pins a file the landing removes.

**Why:** witnessed 2026-10-21 (playbook repo): a live EXEC-PROMPTS entry's rejected-alternative still cites a row its own ad-hoc landing deleted the day it landed (6b7c41018); the next entry's draft nearly copied that citation and the existence probe caught it before the write. Second witness 2026-11-29 (playbook repo, an execution run's Phase 3 r1): a newly authored skill cited the backlog origin row its own landing deletes in the same change, and the run's post-landing validation block sweeps every backticked repo path in taught text with a `test -e` probe, so the born-stale citation would have failed the landing's own gate; the fix re-cited the row's admission commit, dropped the backticked path (the archived plan's covering record names the row), and the full validation block ran green at the fixed head.

**See also:** #69 (derive downstream match patterns from on-disk names, not citation prose), #130 (an absence signal needs an untruncated or exact-match probe).

## 170. Multi-Path Commands Take Separate Arguments; Options Precede the `--` Separator

**Principle:** Family D (the consumer's grammar is the invocation spec: git treats everything after `--` as a pathspec and each argument as exactly one path).

**Trigger:** composing hygiene scans, add, or commit commands over a list of paths held in a shell variable.

**Rule:** pass each path as its own argument (individual variables or an array expansion); one quoted space-joined scalar collapses into a single pathspec and fails with "did not match any files", and an option placed after `--` (including `-m`) is read as a pathspec too. Either failure prints a pathspec error, so stop and rebuild the invocation rather than quoting the list harder.

**Why:** witnessed 2026-10-21 (playbook repo): one investigate Stage 0 commit failed twice in a single invocation, first from a hygiene scan handed one quoted path-list scalar (`OUTCOME: tool_error`) and then from the commit's `-m` sitting after the `--` separator; the commit landed only with per-path arguments and the message before `--`.

**See also:** #8 (the inverse contract: a single-string space-split tool option as one quoted argument), #43 (a per-call shell resets cwd to the primary checkout).

## 171. A Log-Audit Base Is the True Merge-Base, Not a Remote Ref

**Principle:** Family D (derive audit inputs from ref state at run time; a remote-tracking ref is a cached claim, not evidence).

**Trigger:** running a history-audit script (a prune-audit, an origins check) with `--base` pointing at a remote-tracking ref.

**Rule:** compute the audit window's base with `git merge-base HEAD <remote>` (or the landing's recorded parent) in the same invocation. A remote-tracking ref can trail main, and auditing against it reports already-covered history as violations. A violation produced against a stale base is re-derived against the merge-base before it is believed, and a pass on a stale base is not a pass either.

**Why:** witnessed 2026-10-20 (playbook repo): a prune-audit with `--base origin/main` reported a REMOVED-WITHOUT-WITNESS for a commit main had already covered; the rerun against the true merge-base passed on the first invocation.

**See also:** #62 (the same script's flag vocabulary), #6 (the stale-base sibling for landing machinery).

## 172. A Gitignored Directory Can Hold Tracked Files; New Files There Need a Forced Add

**Principle:** Family D (state-first: ignore rules govern untracked candidates only; the tracked set is independent state).

**Trigger:** adding a new file under a gitignored path (for example a runtime state directory) whose sibling files are already tracked.

**Rule:** when `git add <path>` refuses with "the following paths are ignored", treat the refusal as information about the layout, not an obstacle: check that the directory already holds tracked content, and when the new file belongs in that tracked set, add it with `git add -f` deliberately. Afterwards confirm intent with `git ls-files -i -c --exclude-standard` (empty). Neither a silent plain-add drop nor a blanket force-add habit is acceptable. Within the `.ai-playbook/` audit home the never-force-add rule governs (the seal and every audit-home artifact stay untracked; an ignore refusal there ends the staging attempt; see agents/skills/plans/SKILL.md round-close and agents/skills/maintenance/template-authoring.md closeout).

**Why:** witnessed 2026-10-20 (playbook repo): adding a review-certification seal under `.ai-playbook/review-certs/` was refused because the directory is gitignored while its seal files are tracked; the forced add landed the seal. The lesson's tracked-seal premise was removed when landing plan ignored-audit-home-tracked-index-fence untracked the inventoried records.

**See also:** #43 (per-call shell resets), #171 (derive audit inputs from current state).
## 177. An Authorization Decision Must Consume the Guard's Failure Signal, Not Print Beside Its Report

**Principle:** Family D (state-first: a decision line is evidence only when the signals it depends on flow into the decision, not merely into the same output).

**Trigger:** writing or reviewing a guard whose failure reasons are computed into a report, disposition, or finding list while the gated action's authorization line and exit code are produced by a separate code path.

**Rule:** an authorization decision (a removal command line, an action-allowed verdict, an exit code) must take the guard's failure signal as an input: compute the signal once, propagate it into the decision branch, and let a failed guard hold the action and fail the outcome. A guard whose evidence reaches only the printed report is inert; the gated action prints as authorized beside a report that names the failure.

**Why:** witnessed 2026-10-21 (playbook repo, plan gate-removal-closeout-accounting Phase 3 risk lens): worktree-mode gate-removal computed a retained disposition whose reasons carried failed guards (linked sibling worktree, missing migrated artifact, unreadable ref) yet still printed the `removal: git worktree remove --force` authorization line and ended `OUTCOME: pass`; fix 1af769c59 propagates a `removal_blocked` flag from the guard computation into the removal decision and the sweep verdict, so a failed guard holds the on-disk worktree and fails the outcome.

**See also:** #167 (a record-bearing deletion claim names its producer; the same report-vs-decision split hides the producer), #165 (a stale readiness digest certifies bytes no round produced - the sibling shape of evidence computed but not consumed).

## 190. A Lock Helper's Caller-Pin Variables Are Mode-Prefixed, Not Shared

**Principle:** Family D (single source of truth: read the helper's per-mode
environment surface before composing an invocation; #54's generalization
guard, applied to env names).

**Trigger:** composing a script around a helper whose two modes share
semantics (done lock, merge lock) and setting one "holder" variable for
both.

**Rule:** grep the helper for the exact env names each mode reads before
the first invocation, this helper's pins are `DONE_LOCK_HOLDER_PID` /
`MERGE_LOCK_HOLDER_PID` (with `*_HOLD_PIN` siblings), and a mode-neutral
guess (`LOCK_HOLDER_PID`) is silently ignored: the acquire succeeds, the
meta records the fallback holder (a process that is not yours), and the
caller's own verify step then refuses what it just acquired.

**Why:** witnessed 2026-10-23 (same execution): the gateway set
`LOCK_HOLDER_PID=$$ LOCK_HOLD_PIN=1` for both modes; done-mode acquires
recorded the invoking subshell's PID instead, the gateway's
records-verification arm refused every acquire (`holder_pid record is
N, want the gateway pid`), and the cause surfaced only from a
done-lock.sh source read after two fixture debug cycles.

## 192. An Un-Classifiable Landed Subject Repairs by Tree-Identical Message-Only Amend

**Principle:** Family D (recover and land through the owning machinery against current state).

**Trigger:** the just-landed base-branch tip carries a subject the post-landing verifier refuses to classify, found at the first post-landing audit, sha unconsumed.

**Rule:** prevention stays #50: compose the subject from the guard's recognized grammar before landing. Once the mis-subjected tip is already the base branch's head from your own landing, two repair arms exist. (a) Message-only amend: fix only the subject; tree and parent stay untouched, so the verifier classifies the new tip. The amend is a non-descendant ref pair and one permanent `backward-move:` row in the base reflog audit; the landing record names the deliberate, tree-identical deviation, and the row is never cleaned up later. (b) Leave the tip and hand-run the verification the guard can no longer anchor, losing guard coverage for every later walk over the range. Arm (a) trades one explained reflog row for restored coverage; arm (b) keeps a pristine reflog at the price of permanent lost coverage. Revert-and-re-land is out: it doubles the reflog churn and orphans the first landing. The amend arm is bounded to the just-landed, unconsumed tip of the same session; a sha with downstream consumers falls under #6's immutability note and only arm (b) applies. A content-empty landing is a different defect class: its repair is an additive corrective commit naming the content-bearing sha, never an amend.

**Why:** witnessed 2026-10-23 (playbook repo): a resume-carrier landing composed a free-form subject with no landing-claim prefix; the single-commit sweep refused the anchor (exit 2). A message-only amend re-titled the tip into the `plans: land <slug> (...)` grammar with the identical tree and parent, and the reflog-window audit flagged the amend as one backward-move row, named in the landing record and memory.

**See also:** #50 (the prevention rule this lesson assumes), #6 (the immutability boundary for consumed shas).

## 198. unittest discover Under-Collects Plain-Function Test Suites; Run scripts/ Suites With pytest

**Principle:** Family D (a documented verification command that silently runs a fraction of the suite is a false-green factory; the runner contract must match the suite style).

**Trigger:** running the repository's `scripts/` test suites via the documented `python3 -m unittest discover -s scripts -p 'test_<name>.py'` invocation and reading a tiny test count (one) as a pass.

**Rule:** when a suite file defines its tests as module-level pytest-style functions (fixtures by argument name), unittest discovery collects none of them; verify with pytest (`python3 -m pytest scripts/test_<name>. -q` style) and treat a suspiciously small collected-count as a runner mismatch, not a small suite. A landing that ran only the discovery-collectable subset has not run its suites.

**Why:** witnessed 2026-10-23 (playbook repo): `unittest discover` over `test_done_sweep_gates_lib.py` ran 1 test and passed, while the file holds 337 plain-function tests; `pytest` on the same file collected and ran 353 (plus subtests) and caught three real failures in freshly written fixtures that the discovery run had reported green.

**See also:** #74 (treat a zero-count success as unverified until the consulted tree is confirmed; #198 is its collection-count arm); the repository guidelines' unittest discover recipe needed a pytest arm for plain-function suites (landed in the guidelines' Testing Guidelines, witness the covering ad-hoc landing).

## 212. Run done_run finalize From the Checkout Holding the Run's done-session Scratch

**Principle:** Family D (state-first: a composed script's directory resolution is part of its contract; anchor to the checkout that owns the state).

**Trigger:** closing out an execute-plan run whose done-session scratch (`docs/tmp/done-session/`) lives in the run worktree, while the shell's cwd has reset to the primary checkout.

**Rule:** run `done_run.sh finalize` from the checkout that holds the run's `docs/tmp/done-session/` scratch (the run worktree); the `--manifest <path>` alternative is dead guidance (finalize parses the flag but no arm reads it), so the owner-checkout rerun is the sole remedy; re-export the acquire-step lock tokens in the same command, since the release arms read them from env. The finalize's checkpoint-refresh arm resolves the done-session directory from cwd even when `DONE_RUN_MANIFEST` is exported, so a primary-checkout invocation refuses "no run manifest found for run_id" and degrades the closeout to warning-only skips that leave a resume-shaped checkpoint behind.

**Why:** witnessed 2026-10-23 (playbook repo, exec mandate pick 1 closeout): the first finalize ran from the primary checkout with `DONE_RUN_ID` and `DONE_RUN_MANIFEST` exported and still refused the checkpoint refresh, remove, and manifest finalize (all warning-only, nothing mutated); re-running the identical command from the run worktree resolved the manifest and finalized cleanly. The `DONE_RUN_MANIFEST` env path resolves from any checkout, but the checkpoint arm's session-dir scan is cwd-relative, so the env alone never completes the closeout. Ordering corollary (second witness, 2026-11-03, an authoring closeout): the teardown gate passed and the worktree was removed BEFORE finalize ran, destroying the owner checkout's done-session scratch (manifest, marker) with it; finalize then ran from the primary on a missing manifest (the tolerated one-line note) and only the token-verified release completed the run - in any worktree placement, finalize precedes the worktree removal, or the manifest disposition happens before the teardown gate. Third witness 2026-11-14 (playbook repo, an execution closeout): two finalize invocations from the primary cwd produced the unbound-resolution warning shape again; the manifest was marked complete by the standalone `finalize-manifest` run from the owner worktree and the token-verified release closed the run, the sanctioned close shape when the cwd reset between tool calls makes the bound invocation impractical.

**See also:** #65 (run a validator from the checkout owning its state; the same checkout-scoping family), the lock-export lesson at the env-per-shell rule (acquire exports are absent in later tool calls).

## 213. Re-derive a Parked Run's Disposition From Live State Before Discharging the Resume

**Principle:** Family D (state-first: a parked payload copy and its memory note are a snapshot from park time, not a liveness record; the durable state file is).

**Trigger:** resuming a parked or deferred run (a pending re-arm with a payload copy, a budget-pause park, an operator-paused lane) by executing the parked artifacts directly, or on a resume order typed into the pausing session.

**Rule:** before executing any step of a parked resume, re-derive the run's current disposition from the live surfaces: the state file (is the park field still set? does a takeover or child entry name this run?), the landing surface (does the artifact already sit at its landed home? does a certification record or seal exist?), and the worktree/branch census (do the run's homes still exist?). Any discharged signal (cleared park field, takeover entry, landed artifact, removed worktree) stands the resume down before any worker dispatch: report the peer's completion and consume only the residue the peer left.

**Why:** witnessed 2026-10-24 (playbook repo): a paused authoring pick was resumed from its parked payload while the recurring loop carrier had already taken the same resume, certified the plan, and landed it. The resuming session read the payload and the memory note, not the state file's takeover entry, and spent a full certification worker on the moot round before its environment report surfaced the takeover. Re-witnessed 2026-11-01 (playbook repo): a queued payload's cold-start assertion was stale by fire time because sibling runs had advanced the registry state; the fire-time session re-derived the disposition from the durable state record. Re-witnessed 2026-12-05 (playbook repo): after a sibling session discharged the park and landed the unit, the pausing session read a typed resume order as a fresh walk, though the park field was cleared and a `children[]` note named the discharge. A host hook failure stopped it before any write.

**See also:** #86 (list the live carriers before arming one; the arming-side twin), #77 (a claim file is not evidence of liveness), #13 (re-derive before the final write; this is the same discipline at the resume's first step).

## 215. The Dispatch-Fallback Deciding Turn Still Walks the Full Step Order

**Principle:** Family D (a fallback changes who executes, never which steps run; durability checkpoints bind the deciding turn like any other executor).

**Trigger:** a review round executed in-session after dispatch refusals, followed by landing and teardown in the same deciding turn.

**Rule:** the in-session fallback path inherits the replaced path's full step order: the certification-time record-durability checkpoint (commit the artifact bytes to the primary checkout's canonical home; mirror owned review records and sidecars from the worktree's gitignored homes to the primary homes) precedes the worktree removal, and the removal preflight and gate-removal run before the removal regardless of who executed the round. A deciding turn that jumps from certification to teardown destroys exactly what the checkpoint exists to preserve.

**Why:** witnessed 2026-10-24 (playbook repo): a deciding-turn certification round landed its plan and recorded the seal, then removed the run worktree before the record-durability checkpoint ran; the r1-r3 review-record series staged only in the worktree's gitignored reviews home was destroyed, and the seal had to witness the series gap with the last round declared authoritative. The machinery was present and correct; the deciding turn skipped its ordering.

**See also:** #214 (the fallback's dispatch recipe), #139 (hand the removal gate the records and verify the removal).

## 216. A Bounded State-File Field Asserts Its Bound After the Write

**Principle:** Family D (state-first: a documented bound is part of the write's success condition; a write that succeeds byte-wise can still violate the field's invariant).

**Trigger:** any scripted append to a field with a documented cap (here: the scheduler state file's `children[]` keep-last-20).

**Rule:** slice the concatenated list, not the appended element - `(old + [new])[-20:]`, because `old + [new][-20:]` binds the slice to the one-element literal and caps nothing - and re-read the file after the atomic replace to assert the count. A plain append with no trim violates the same cap and is caught by the same post-write assert.

**Why:** witnessed 2026-10-24 (playbook repo), twice in one session: a Step 6 rewrite appended with the cap applied to the literal only, growing the field to 39 entries against the documented 20 until a separate fix pass noticed and trimmed; the closeout's later plain append pushed the field to 21 with no trim at all. Both writes reported success; only a post-write count catches the violation at the write site. Re-witnessed twice in one session 2026-12-09 (playbook repo, two exec runs' in-session children[] claims): each writer asserted the cap before appending (length at most 20 pre-append) and skipped the post-write count, leaving 21 recorded with the verifier failing keep-caps; the remedy each time was the locked trim of the oldest entry after asserting it terminal, restoring 20. A pre-write assert checks the state before the write and says nothing about the write; only the post-write count binds.

**See also:** #13 (re-derive before the write; this is its assert-after twin), the `children` field paragraph in `agents/skills/maintenance/state-file.md` (the cap of record).

## 223. A Migration Manifest Destination Is a Presence Contract Until the Teardown Gate Consumes It: Consolidate Migrated Artifacts After gate-removal, Not Before

**Principle:** Family D (recover and land through the owning machinery against current state: the teardown gate verifies the destinations the migration recorded, byte-presence only, so the recorded paths must still exist when it runs).

**Trigger:** a closeout migration collision-renamed a run artifact into a `.wt-` twin (a review seal, a manifest, a state file) and the run wants to merge the twin's content into its canonical sibling before tearing the worktree down.

**Rule:** run `worktree_closeout_migrate.py gate-removal` while every recorded destination is still on disk; merge or delete a collision twin only after the gate prints `OUTCOME: pass`. When the merge already happened, recreate the recorded destination path (the gate checks presence, not content) rather than editing the gate or the manifest. A twin merged elsewhere reads as `migrated artifact(s) missing under the target`, and a presence refusal is bounded-repair territory, never a reason to touch the validator.

**Why:** witnessed twice 2026-10-25 (playbook repo, both picks of the 01:18 exec carrier): the code-family seal block was merged from the `.wt-` seal copy into the primary seal file and the copy deleted; gate-removal then refused both teardowns naming the missing recorded destination, and recreating that path passed the gate. Third witness (2026-10-30, self-heal-before-unknown-remedy execution run): a merge-lock collision put the round's certification-seal block only in the `.wt-1` twin; after the block was installed at the canonical path, the gate still refused with the same missing-destination shape, and the clearing remedy was restoring the twin BYTE-IDENTICAL to its migrated bytes (not a presence-only stub) - when the twin's true bytes are known, recreate with content. The collision-rename itself is tracked in docs/history/backlog/2026-10-21-closeout-migration-collision-renames-run-mirrors.md. See also #177 (the gate's guard-propagation side).

## 224. Prove a Hold's Owner Dead from the Host Session Store Before a Takeover

**Principle:** Family D (state-first: the liveness verdict is read from a durable host record, never inferred from a stale claim stamp or a recent commit).

**Trigger:** deciding whether to reclaim a foreign execution claim or finish another session's paused execute-plan run (D-9 forbids reclaiming a live holder and requires a liveness proof for a dead one).

**Rule:** derive three facts from disk before the takeover: (1) the holder session's last activity from the host session store (`~/.zcode/cli/db/db.sqlite`, `session.time_updated`, the row matched by its title or slug); (2) that the silence spans the holder's own quota-window expiry (its recorded reset time plus the window) while sibling sessions in the same store are writing; (3) that the automation listing holds no armed successor carrier for that run. Only all three together are the proof. A stale `updated:` stamp on the claim is not death (a holder mid-round leaves its claim un-refreshed), and a recent commit on the run branch is not life (the witnessed holder committed four minutes before it died).

**Why:** witnessed 2026-10-24 (playbook repo, the 22:00 one-shot carrier): the stranded run had its r2 folds committed at 21:29 and its r3 record written, its claim still read `updated: 16:09`, and nothing on the run branch distinguished mid-closeout from dead; the session store showed the holder's last write at 21:33 against a window that expired about 21:52 while two sibling 22:00 sessions were active, and the listing held no successor, so the takeover landed the certified work (`2d592af72`) instead of opening a fresh plan beside stranded certified work.

**See also:** #110 (the resumed run re-binds the inherited claim before work); the directives home D-9 (bounded wait, then holder identity and a next action).

## 225. A Review Wave's Record Pair Is Written Before the Wave Boundary Pause, Because Worker Transcripts Die With the Session

**Principle:** Family D (state-first: the durable record of a completed round is the staging record pair on disk, never the orchestrator's context or the workers' returned text).

**Trigger:** a review round has completed (every worker returned, the address pass is committed) and the budget gate at the next wave boundary says pause; or any pause signal arrives between a round's close and its record write.

**Rule:** the wave boundary is reached only after the closing round's staging record and sidecar are written and validated; the gate is probed after that write, never before it. The round's inputs (each worker's returned findings, verbatim or near-verbatim) are appended to the round's session log as each worker returns, so a record that still has to be written at resume is composed from logged worker output rather than from a one-line manifest summary. A WIP checkpoint commit does not cover this: review records and session logs are gitignored, so the only durable copies are the ones the session writes to disk itself before it stops.

**Why:** witnessed 2026-10-24 (playbook repo, execute-plan Phase 3): a full five-worker round completed, its nine folds landed as the fix commit, the manifest took a four-line summary of the lenses, and the budget gate paused the run at the r2 wave boundary before the r1 record pair existed; the round's log held only its launch header. The resume session had to reconstruct nine findings, their anchors, and the panel counts from the summary and the fix commit's diff, disclose the reconstruction in the record's provenance, and still spend a validator repair cycle on the per-worker budget, all of which one record write at the round's close would have made unnecessary.

**See also:** #215 (the deciding-turn fallback still walks the record-durability checkpoint before teardown; this lesson is the same checkpoint at the pause boundary), #167 (mirror untracked run records out of the worktree before closeout stages run), #127 (probe the boundary before riding a recorded reset; the probe comes after the record write, not before), #260 (durable primary-home record pair before interrupt-prone boundaries and takeover landings), #340 (durably record round findings before any fix or pause leg), #401 (persist orchestrated review worker returns on arrival before synthesis).

## 226. A Claim Release Whose Operand Origin Was Deleted Rebuilds the Operand From the Landing's Parent, Not From Memory

**Principle:** Family D (state-first: re-derive the release operand from git object storage; the gateway validates the operand file, and a paraphrased copy risks failing that validation).

**Trigger:** releasing an execution claim after the claim's plan operand (a covered backlog row) has been deleted by its own landing - the sanctioned covered-row lifecycle leaves no on-disk operand, and the release refuses on an unreadable or basename-mismatched file.

**Rule:** restore the exact origin bytes from the landing's parent commit (`git show <landing>^:<origin-path>` written into a gitignored scratch directory under `docs/tmp/`), keep the original basename (the gateway derives the artifact slug from the FILENAME only), run the release against that restored path, then delete the scratch file in the same command chain. Never hand-retype the operand: the restored bytes are the record the claim was taken against.

**Why:** witnessed 2026-10-24 (playbook repo, ad-hoc exec run): all three entries' origin rows were deleted in their own landing commits, so every closeout's claim release refused "plan operand not readable"; the workaround (origin bytes via `git show <landing>^:<path>` into a gitignored scratch dir, release, remove scratch) worked first try for all three, and the slug-from-filename derivation is why the basename must survive the restore.

**See also:** #212 (run closeout tooling from the checkout holding its scratch), #218 (untracked per-worktree runtime config poisons cross-worktree scans; the gitignored facts copy is the same class of untracked dependency).

## 227. A Landing's Recorded Sha Comes From the Landing Receipt, Never From the Base Tip After Peers Land

**Principle:** Family D (state-first: the landing sha is a value the landing step produced and recorded; the base branch tip is a shared moving pointer that any peer landing advances).

**Trigger:** writing a record field that names "the commit this run landed" (a terminal receipt's `last_commit_sha`, a scheduler-state `landed_as`, a memory line, a closeout report) while other sessions land on the same base branch.

**Rule:** take the sha from the landing's own output (the `land-worktree` receipt, or `git log --format=%H -1 -- <archived plan path>` scoped to a file only this landing touched), then verify it with `git merge-base --is-ancestor <sha> <base>` and confirm `git show --stat <sha>` lists this run's files. Never resolve `<base>` or primary-checkout `HEAD` as the landing sha: a peer landing between the squash and the record write turns that value into the peer's commit.

**Why:** witnessed 2026-10-25 (playbook repo): a terminal receipt first recorded the base-branch tip, which was a peer's landing that had arrived minutes after this run's squash; the correction came only because the run's memory line already named the squash. The re-derive-from-disk rule was satisfied in letter (the value came from disk), but the wrong disk pointer was consulted.

**See also:** #132 (committed witness lines never cite branch-local shas; this lesson is the landed-side twin), #86 (peer carriers landing in the same window are the normal case, not an anomaly).

## 228. An Absence Conclusion Resolves on the Duty's Write Surface

**Principle:** Family D (state-first: an existence check is only as good as the read surface it resolves; a near-miss reconstructed path reads as a silent false absence, and a null recorded field silently redirects the read to a surface the run never wrote).

**Trigger:** concluding "no claim / no manifest / no progress" from a path reconstructed from memory, or through a recorded-field fallback, immediately before a dispatch-grade decision (lane release, failure marking, re-dispatch).

**Rule:** take the read path from the owning skill's pinned text at decision time, never from working memory; when a checker resolves through a record's additive field and the field is null, resolve the missing pointer through the record's surviving companions (the claim's `branch:` line plus a worktree listing) before reading "absent"; and an active-run cross-check (recent branch commits, dirty worktree) outranks a stale-or-absent pointer read, so when the two disagree, stop and re-derive instead of dispatching into the disagreement.

**Why:** witnessed 2026-10-25 (playbook repo, scheduler turn): three wrong-surface reads (a nonexistent claims directory taken from memory, a date-prefixed manifest glob, the primary checkout's plan file for a worktree-scoped run whose entry carried no worktree field) all agreed the run was dead; the turn deleted the armed carrier and created a re-dispatch, then the run's own worktree listing (a branch commit 75 minutes old, 21 checked boxes, a manifest written 2 hours prior) contradicted it, and the dispatch was withdrawn pre-fire.

**See also:** #27 (absence findings name their byte source; the vintage sibling), #15 (re-derive a memorized procedure's owning file at execution time), #226 (rebuild a deleted operand from the record, not memory).

## 229. Attribute a Run Worktree Through the Session Store's Message Payload

**Principle:** Family D (state-first: the attribution is only as good as the read surface it resolves; a UI task index answers "which session", never "which worktree").

**Trigger:** needing the owning session of a run worktree, branch husk, or detached checkout (an operator asks which live session to prompt for cleanup) and reaching for the task or UI index first.

**Rule:** the task index's `workspace_path` records only the primary workspace and never a run worktree, so it cannot bind a worktree to its session. Search the host session store's message payload for the worktree or branch name; the `message` table's payload column is `data` (there is no `message` column; check the schema before the first query of the day). Join `session` for the title, and bind subagent sessions to their carrier with a `session.parent_id` self-join. Treat a missing per-session model-io rollout file as rotation, not death: retention holds about three files and rotates mid-investigation; liveness comes from the session row's `time_updated` plus repo-side activity.

**Why:** witnessed 2026-10-25 (playbook repo, operator-asked stale-worktree sweep): the task-index query over worktree-shaped workspace paths returned zero rows for sessions that existed; a `m.message` column guess errored until the schema read showed `data`; and two live sessions' rollout files vanished between greps while their owners kept landing commits.

**See also:** #224 (prove a hold's owner dead from the same store before a takeover), #228 (absence resolves on the duty's write surface), #78 (prove branch landedness from witnesses).

## 234. A Prune Receipt Shares Its Commit With the Removal It Receipts

**Principle:** Family D (state-first: a receipt is a record-bearing claim about repository state; the state must hold in the commit the receipt names, and the prune auditor reads per commit, not per branch).

**Trigger:** closing an EXEC-PROMPTS or PLAN-PROMPTS entry: the prune receipt (`EXEC-PROMPTS-PRUNE: <slug> -> landing in this commit`) is being appended while the entry span or covered origin row is deleted.

**Rule:** the removal and its receipt share one commit. Delete the entry span (or origin row) and append the receipt in the same commit, then run `check_prompt_log_origins.py --prune-audit --base <merge-base>` before landing and require PRUNE-OK with zero warnings. On a pre-squash branch the two edits sit in separate commits, so squash them (soft-reset to the fix commit and recommit) until receipt and removal are one; `RECEIPT-WITHOUT-REMOVAL` is the receipt-without-removal half, `REMOVED-WITHOUT-WITNESS` the removal-without-receipt half.

**Why:** the dated witness narratives (2026-10-25 through 2026-11-16) moved to docs/history/lessons-narratives.md Lesson #234 (prune-receipt refusal witnesses). Kept arm statements: "the operative defense is verification, not mechanism trust: re-derive what a commit captured with `git show --stat` before building on it, #227's verify arm"; "the reset point must precede the REMOVAL commit, not merely the receipt rewrite."; "The sanctioned shape is additive: append a separate `EXEC-PROMPTS-RECEIPT-RIDER: <slug> -> ...` line naming the landed commit and carrying the clarification, leaving the landed receipt line byte-unchanged; the audit stayed green on the additive line."; "The pre-amend defense is the same re-derivation the verify arm already prescribes, sharpened for the amend form: require an empty `git status --porcelain` (or re-stage every authored path) before `--amend`, then `git show --stat` the amended commit against its message's claims."

**See also:** #62 (re-derive the audit's flag grammar at invocation), #227 (a landing's recorded sha comes from the landing receipt).

## 239. Recover a Mid-Run Branch From a Peer Base-Branch Rewrite With a Cherry-Pick of the Branch Range

**Principle:** Family D (state-first: the branch's commits survive in object storage even after the base rewrite unreachables them; recovery re-derives from git, not from rebase mechanics).

**Trigger:** mid-run, the base branch tip moves via a peer history rewrite (amend-style), so the run branch's old base is no longer reachable, its already-landed twin commits vanished from the base ancestry, and their content survived.

**Rule:** do not rebase the run branch onto the rewritten base: the merge-base predates the rewrite, so rebase replays the whole shared history (hundreds of commands) and must be aborted. Recover with `git cherry-pick <old-base>..<branch>` onto the rewritten base: the range resolves to the run's own commits regardless of the rewrite, applies cleanly when content was preserved, and yields a fast-forwardable chain. Verify preservation per file and keep the base's newer bytes for files the plan never touches (a tracked ledger is the witnessed instance). Re-derive the branch tip from the worktree's branch reflog before the CAS landing: `git rev-parse HEAD` lies after HEAD has been re-pointed at the base during recovery attempts, and a sha typed from session memory fails with `nonexistent object` (the cheap failure; a plausible-but-wrong sha that passes is the expensive one the two-value update-ref exists to catch).

**Why:** witnessed 2026-10-26 (playbook repo, exec run): a peer rewrote main mid-run, discarding the run's first-plan landing commit and turning `git rebase main` into a 619-command replay (aborted). The cherry-pick of the run range applied all five commits cleanly; the only delta was a ledger file the plan never touches, where the base's newer bytes were kept. A first CAS landing attempt failed on a memory-quoted sha, a second on `rev-parse HEAD` after HEAD had moved; the reflog-derived tip landed the two-value update-ref first try.

**Why (second witness):** witnessed 2026-11-20 (playbook repo, an authoring run): the same rewrite shape recovered with a bounded rebase instead of the cherry-pick: `git rebase --onto main <old-base>` replays only the run's own commits (two here) and leaves the peer's replayed squash commits behind, where the plain `git rebase main` form had replayed the whole shared lineage and conflicted (aborted); the certified plan digest survived every replay unchanged. #128's owned-base boundary is what makes the rebase safe where the boundary-free form this rule forbids is not.

**See also:** #6 (base-branch immutability and the amend guard that names the rewrite), #227 (a landing's recorded sha comes from the landing receipt, never from the moving base tip).

## 240. A Lock Token Lost Across Shells Is Freed by a Fresh Acquire's Dead-Holder Auto-Clean, Then a Token-Fenced Release in the Same Shell

**Principle:** Family D (state-first: the lock's liveness is a property of its recorded holder, re-derived at acquire time; an exported token is shell state, not durable record).

**Trigger:** the landing-critical-section lock was acquired in one tool-call shell and the critical section runs in a later shell, so the token export is gone while the hold remains.

**Rule:** a hold whose recorded holder is dead and past the grace window is not stolen: a fresh `acquire` auto-removes it as an abandoned hold and prints the removal, after which an immediate token-fenced `release` in the SAME shell frees the lock cleanly. Never split the acquire and release across tool-call shells, and never release by deleting lock files by hand.

**Why:** witnessed twice 2026-10-26 (playbook repo, one exec run): the merge-landing-lock token exports died with their tool-call shells, leaving dead-holder holds that blocked the next landing; a fresh `merge-acquire` in each case printed `removed abandoned lock` and the same-shell fenced `merge-release` restored the free state, confirmed by `status`. Third witness 2026-11-02 (playbook repo, an exec run's squash landing): the hold can be even more fragile than the exports - the lock DIRECTORY itself vanished between two tool-call shells even though the earlier acquire had printed pass, so the later shell's release had nothing to release; the remedy is the same one-shell shape, acquire + land + release composed into a single command so no leg depends on state from a prior shell.

**See also:** #212 (run closeout tooling from the checkout holding its scratch - the same shell-lifetime boundary), the dead-holder grace contract in `scripts/done-lock.sh` usage text.

## 242. Size an Anti-Growth Byte Payment Before Drafting the Addition

**Principle:** Family D (state-first: the deletion budget is a disk-measurable quantity, derived before the addition is drafted, not discovered by iterating).

**Trigger:** a landing into text governed by a byte-neutral anti-growth rule (a change that grows a file must delete equivalent bytes in the same change), where the payable bytes are restated clauses in the target paragraphs.

**Rule:** first grep the target paragraphs for restated clauses (duplicated pointers, parentheticals restating a canonical section, recaps of rules owned elsewhere), sum their bytes with `wc -c` against the pre-change baseline, then draft the addition to fit the measured budget, and verify parity once. Never draft the addition first and discover parity through repeated measure-trim-measure loops.

**Why:** witnessed 2026-10-26 (playbook repo, ad-hoc exec landing): the byte payment was drafted first and took three successive measure-trim-measure `wc -c` iterations to reach parity; measuring the payable restated clauses up front sized the budget in one pass and the addition could have been written to it directly.

**See also:** #237 (a scan is green only over its own roots - the same derive-from-disk discipline applied to verification scopes).

## 243. A Branch Stranded by a Diverged Base Re-Lands by Cherry-Pick

**Principle:** Family D (recover and land through the owning machinery against current state).

**Trigger:** a rebase or landing against the base branch when the branch's fork point is no longer an ancestor of the base tip (the base was force-moved to a divergent line while work sat on the abandoned line).

**Rule:** when the fork point fails the ancestor check against the base tip, a plain rebase replays every unlanded commit since the true merge base - in a squash-landing repository, the whole abandoned line. Abort it, re-point the run branch to the current base tip (`git checkout -B <branch> <base-tip>`), and cherry-pick only the run's own commits, resolving shared rolling-log conflicts by union of intents (the run's removals and insertions apply onto the target's fresh layout; peer content stays byte-identical). At the retry the base pin and `--expected-base` must equal the newly computed merge base (#34), and the freshness gate re-refuses each tip race, so the retry-under-held-lock discipline (#128) applies. A panel digest over the merge-base-form diff survives the re-point while peer commits touch none of the run's paths, so the reviewed verdict and digest stay valid across replays.

**Why:** witnessed 2026-10-26 (playbook repo, ad-hoc exec landing): a branch forked hours before the base moved to a divergent line; the plain rebase computed a ~600-commit replay, the cherry-pick landed through one more tip race, and a stale base pin was refused once by the parentage gate before the refresh.

**See also:** #128 (rebase boundaries below an old fork; the plain form after a completed rebase), #34 (base-tip and base-pin argument semantics after a sanctioned replay).
## 244. Adding the Denied Class Falsifies the No-New-Class Sentence and Its Skill Twin

**Principle:** Family D (single source of truth: a footprint-denial sentence describes the change rather than the artifact, so the diff adding the denied class falsifies it, and the mirrored twin in the owning skill is the same claim's second copy).

**Trigger:** adding a refusal class, gate, or lock to a wrapper whose header contract sentence, or whose owning skill's mirrored prose, denies exactly that footprint ("adds no new refusal class").

**Rule:**
1. Treat the denial sentence as falsified by the same diff; rewrite it, in that diff, from denial to exact admission (the one class, its shapes, plus a one-line plan citation).
2. Rewrite the owning-skill twin to the same admission in the same change; grepping only the edited file never surfaces the twin.
3. Do not impose a same-length constraint on the rewrite: a sentence that denied a class must now admit one, so information strictly grows and length parity is unsatisfiable by construction.

**Why:** witnessed 2026-10-26 (playbook repo, execute-plan Phase 3 r1): `scripts/done_run.sh`'s header claimed the runner added no new refusal class while the same diff added the incompatible-transition-inputs class, and the twin in `agents/skills/done/SKILL.md` denied the same class; the blocking fix rewrote both to the one-class admission with the three shapes enumerated.

**See also:** #151 (the same-change sweep over disclaimers and case-space inventories; this is the behavior-edit variant, where the code, not a prose edit, is the source the prose must follow), #145 (a deliberate duplicate is one contract in two copies; a prose twin without a parity pin drifts silently).

## 248. A Peer Plan's Byte Pin Colliding With Reworded Remedies Resolves to the New Canonical Text

**Principle:** Family D (single source of truth: union-of-intents merges keep both prose sides because prose describes; a byte pin is not prose - it asserts the artifact's current canonical bytes, so when two plans collide on those bytes the newer rewording wins and the older pin moves).

**Trigger:** a replayed or cherry-picked re-land where the run reworded a remedy or contract string that a peer plan's test pins byte-for-byte.

**Rule:** resolve the collision by updating the peer pin to the new canonical text (the pin's own witnessing intent - the behavior dimension it checks - is unchanged), and re-run the full suite after any replay whose peer commits touch the run's own paths: the re-land lesson's digest-survival condition (peer commits touching none of the run's paths) does not hold there, so the reviewed verdict does not carry across the replay.

**Why:** witnessed 2026-10-26 (playbook repo, done closeout): the re-land kept a peer plan's terminal-release test pinning the old orphan-classification remedy line while the run's plan had reworded that remedy into a multi-arm form; the focused adoption class stayed green and the full wrapper suite failed once post-merge. Updating the pin's expected bytes to the new canonical line and re-running the class and the suite closed it.

**See also:** #243 (the cherry-pick re-land and its digest-survival condition), #244 (the no-new-class sentence and its twin), #128 (rebase forms).

## 256. A Pre-Landing Rebase Invalidates Every Landedness Proof Keyed on Recorded Branch Shas or Their Trees

**Principle:** Family D (state-first: a rebase rewrites the branch's commit and tree identities while leaving the content delta intact, so any sha or tree recorded before it names a commit that will never appear on the base branch).

**Trigger:** a closeout or honesty check that decides "landed" by asking whether a recorded branch commit (an owned-commits ledger line, a run manifest tip) is an ancestor of the base branch, or whether its tree appears among the base branch's recent trees, in a repository whose base-freshness gate forces a rebase whenever peers land first.

**Rule:** prove landedness from the content delta or the landing receipt, never from a pre-rebase identity: check `git diff <base> <branch>` for emptiness after the landing, or read the `land-worktree` receipt's new tip (#227); when a check must stay sha-keyed, refresh the recorded shas as part of the rebase step (rewrite the ledger lines with the post-rebase tips before finalize runs). Read a "landing deferred" verdict that follows a rebase as a candidate false negative and re-derive before acting on its resume duty.

**Why:** witnessed 2026-10-26 (playbook repo): an ad-hoc landing rebased twice while peers advanced the base, then squash-landed; the finalize leg's day-old deferred-squash honesty arm scanned the base for the ledger tip's tree, found the pre-rebase tree absent, printed LANDING DEFERRED, and withheld the manifest's complete marking although `git diff main <branch>` was empty and the landing receipt named the new tip. The resume duty it printed (re-run finalize) can never succeed on that ledger.

**See also:** #78 (prove landedness from witnesses, not diff metrics), #227 (the landing sha comes from the receipt, never the base tip), #123 and #128 (what a rebase does to a branch under squash landings).

## 260. Write the Round's Review Records to the Durable Home Before Any Interrupt-Prone Boundary; a Takeover Landing Inherits None

**Principle:** Family D (state-first: panel evidence that lives only in session context does not survive the session; the reviews home is the record of record).

**Trigger:** an execution run holds folded panel findings or a dispatched confirm round when it approaches a pause-shaped boundary (operator interrupt, budget pause, stand-down), or a second session considers adopting a branch another run left behind.

**Rule:** at every pause-shaped boundary the round's staged record pair goes to the primary reviews home before the pause stands, even mid-round (an r1 record naming the staged findings beats no record); an adopting session that lands an adopted branch cites the records it finds there, and when none exist it runs its own focused confirm round over the branch delta and cites that record in the landing message, never landing certified-only-in-session work without a citation.

**Why:** witnessed 2026-10-26/27 (playbook repo): an exec run's second pick was panel-certified in session (r1 findings folded, r2 confirm dispatched) when the session was interrupted before any record was written; a peer strand-drain landed the branch with no panel citation in its message, and the interrupted session reconstructed the r1/r2 records post-landing against the landed bytes - the review evidence survived only because the session resumed.

**See also:** #259 (the drained run's own closeout duties - this lesson is the write-side and adopter-side complement), #65 (the review machinery's validator is the contract over recipe prose), #225 (write the review wave record pair before the wave boundary pause), #340 (durably record round findings before any fix or pause leg), #401 (persist orchestrated review worker returns on arrival before synthesis).

## 283. A Redirection Write Truncates Its Destination Even When the Producer Emits Nothing

**Principle:** Family D (state-first: the write surface commits before the producer's success is known).

**Trigger:** transforming a tracked file through a shell redirection (`sed ... <source> > <dest>`, or any `producer > existing-tracked-file`) where the producer's input is re-derived mid-flow and may be stale or absent.

**Rule:** a redirection opens and truncates the destination before the producer runs, so a producer that fails or emits nothing (a stale source path, a filter with no matches) silently reduces an existing tracked file to zero bytes; the command's non-zero exit does not undo the truncation. Before any in-place-by-redirect write to a tracked file, verify the producer's source exists and its output is non-empty: write to a temp file, check it, then move over the destination (or capture to a variable and test it first). A sudden zero-byte tracked file after a transform is this shape, and `git checkout -- <path>` restores it.

**Why:** witnessed 2026-10-28 (playbook repo, a backlog-row retirement pass): a `sed` transform over a living backlog row redirected into the row's completed/ twin, but the living origin row had already been archived by an earlier landing, so sed read nothing and truncated the existing twin to 0 bytes; the truncation was caught on the immediate post-write re-read and restored with `git checkout --`. The redirect was chosen over `sed -i` precisely to avoid the in-place self-overwrite class, trading it for this truncation class instead.

**See also:** #130 (an absence signal needs an untruncated or exact-match probe); the chained-command exit-gate family (a producer failure must stop the chain that consumes it).

## 289. A Zero-Plan Closeout's Branch-Only Gate-Removal Needs the Migrate-Manifest Shape, Not the Scoped-Copy Record

**Principle:** Family D (state-first: a consumer's enforced input contract is the shape of record, not a producer-side record that merely describes the same artifacts). **Shape trigger:** a branch-only `gate-removal` (`--branch` without a worktree) after a zero-plan closeout refuses with "branch-only closeout produced no branch accounting" although the session manifest lists every transferred artifact with verified digests.

**Rule:** the branch-only adjudicator reads the migration manifest's shape, not the zero-plan scoped-copy record's: the manifest must carry a `branch` list whose latest record binds (`branch` naming the source branch, `source` the worktree) plus `migrated` entries (`destination`, `verified: true`, `sha256`) for the transferred gitignored artifacts. When no execute-plan transfer-out wrote one (the zero-plan fallback's session manifest deliberately adds no migration-manifest field), hand-build that shape and pass it at an explicit `--migration-manifest` path, deriving the fields from the adjudicator's reader in `scripts/worktree_closeout_migrate.py` (records[-1] is the authoritative binding; migrated entries need per-artifact digests), then re-run the gate: only a pass that adjudicates the branch (ancestry-accounted or exact-tree-accounted) authorizes its removal.

**Why:** witnessed 2026-10-28 (playbook repo, an ad-hoc EXEC run's post-landing teardown): pointing `--migration-manifest` at the zero-plan scoped-copy manifest found no branch record and the gate refused instead of adjudicating; reshaping the same file into the migrate shape (branch record plus digest-verified migrated entries) produced `exact-tree-accounted` and `OUTCOME: pass` on the next run unchanged.

**See also:** #65 (the validator as the contract over the recipe); the Worktree-first standard's Transfer-out-and-deletion baseline-less arm; the done skill's zero-plan skip-record paragraph.

## 296. A Corrective Closeout Migrate Cannot Unrecord a Prior Run's Manifest Entries

**Principle:** Family D (state-first: an append-merged record is durable by design, so a corrective re-run of the producing tool cannot retract what an earlier misconfigured run wrote; clearing requires deleting the record, never re-running). **Shape trigger:** a closeout migration re-run after hand-cleaning mis-migrated residue still fails the branch-accounting gate on entries naming paths that were just removed.

**Rule:** when a closeout migrate mis-fires (an over-broad `--dirs` override, a wrong baseline scope) and the residue is cleaned by hand, delete the migration manifest before the corrective re-run: the manifest writer append-merges each section into any existing file, so the corrective run's zero entries leave the prior run's renamed/migrated rows standing, and the gate-removal branch accounting reads them as artifacts that must exist under the target, retaining the branch for operator resolution. Verify the corrective manifest reads clean (empty migrated/renamed) before the gate-removal pass.

**Why:** witnessed 2026-10-29 (playbook repo, an execution closeout): a first migrate run with an over-broad `--dirs` override foreign-renamed tracked edits as `.wt-` residue in the primary checkout; after hand-cleaning the residue, the re-run over the same manifest path appended nothing and the gate-removal pass retained the branch on the phantom entries; deleting the manifest and re-running produced the clean empty manifest the gate needed.

**See also:** #288 (a stale-baseline migrate reports a clean zero - the zero-delta silence this rule's manifest-clearing complements), #289 (the branch-only gate-removal's manifest shape requirement - the same consumer reading these entries).

## 297. A Foreign Finalized Manifest Binds the Done Commit Gate Session-Wide

**Principle:** Family D (state-first: shared durable session state binds later operations, and the gate's refusal names the binding that actually fired, not the one you selected). **Shape trigger:** a done runner commit refuses with a manifest-not-bound error although this run's own manifest is present and freshly set up.

**Rule:** when a done runner commit refuses with "the selected run manifest is not bound to the newest root-confirmed marker" and the binding names another run's finalized manifest in the same shared done session, do not delete or edit the foreign manifest and do not retry through re-setup; a fresh setup and an explicit manifest selection re-refuse identically. The bounded remedy is a plain path-scoped commit of exactly this run's own files under the still-held done lock, with ref and OID re-verified. File a defect row for the binding gate. The refusal is per-session state, not persistent corruption.

**Why:** witnessed 2026-10-29 (playbook repo): after a peer run's finalized foreign-suffixed manifest landed in the shared done session, three commit attempts refused identically, fresh setup and explicit manifest selection included; the plain path-scoped commit landed cleanly and the next session's freeze committed normally. Defect row: docs/history/backlog/2026-10-29-done-run-commit-manifest-binding-refusal.md.

## 301. Compose a Prompt-Log Branch So Each Receipt Line Lands Once

**Principle:** Family D (state-first: a per-commit gate reads the branch's intermediate states as history, so the commit sequence itself is part of the audited state, not only the net diff). **Shape trigger:** a landing gate that audits per-commit deltas flags a line the branch itself introduced earlier in the same branch.

**Rule:** the prompt-log prune audit walks per-commit deltas, so a receipt line an early branch commit adds and a later branch commit rewrites presents a removal in the rewriting commit's delta even though the net branch diff only ever adds it. Compose before landing: when a fold or rider pass must amend a receipt line, squash the composition onto the implementing commit (`git reset --soft` to it, re-commit once) so the line is added exactly once in its final form, and re-run the audit over the recomposed branch.

**Why:** witnessed 2026-10-29 (playbook repo, ad-hoc exec landing): the prune audit flagged RECEIPT-LINE-REMOVED-WITHOUT-WITNESS against the fold commit that reworded the receipt line an earlier branch commit had added; squashing riders and fold into the implementing commit left one adding commit and the re-run reported PRUNE-OK.


## 317. Egress the Closeout Migration Manifest Before Worktree Removal; Reconstruct With Re-verified Digests if Lost

**Principle:** Family D (state-first: a gate's required input must exist outside a surface the teardown itself deletes). **Shape trigger:** a closeout whose transfer-out writes `closeout-migration.json` inside the run worktree, followed by a landing that removes the worktree while gate-removal is still pending.

**Rule:** write or copy the closeout migration manifest to a surface that survives worktree removal (the primary session home or the run records home) BEFORE the worktree is deleted; gate-removal runs after teardown in the branch-only mode and needs `--migration-manifest`. When the manifest is lost with the worktree anyway, reconstruct it in the adjudicator's migrate shape (branch record plus per-artifact `migrated` entries with `destination`, `verified: true`, `sha256`), re-verify every digest against the PRIMARY checkout's surviving copies rather than trusting session notes, and disclose the reconstruction in a provenance note inside the manifest; the branch-only adjudicator reads the shape, not the writer, so a verified reconstruction passes unchanged.

**Why:** witnessed 2026-10-30 (playbook repo, an execution run's teardown): the transfer-out manifest lived only in the worktree and vanished with it; the branch-only gate-removal refused without `--migration-manifest`. A 17-entry manifest was reconstructed from the session records with each digest re-computed against the primary copies, carrying a `reconstructed` note, and the gate returned `exact-tree-accounted` on the next run. Second witness 2026-11-22 (playbook repo, an authoring run's closeout): a manual `migrate` invocation skipped the done skill's copy-manifest-to-primary leg, so the manifest was lost with the worktree and the branch-only gate re-run became unavailable. The adjudication had already happened (the run held the manifest-bearing `exact-tree-accounted` verdict of record from the pre-removal gate pass), so the post-removal branch deletion proceeded on that verdict plus a fresh tree-equality proof against the landing tree, naming the unrerunnable gate re-run as a reported deviation; reconstruction was moot and was skipped rather than fabricated.

**See also:** #289 (the migrate shape the branch-only adjudicator reads); #315 (marking dead rows, never deleting them).

## 327. Hash the Ceremony Record's File Bytes, Never a git show of the Pre-Commit Head

**Principle:** Family D (digest binding: a ceremony record's sha256 is computed over the artifact's on-disk bytes at the verification point, not over a head-revision read that may not contain them yet).

**Trigger:** producing or re-pinning an archive-ceremony receipt (or any digest-bound record) while the record file is staged or written but the committing commit has not landed yet, and the digest command is assembled from a `git show` habit.

**Rule:** compute the record digest with `shasum -a 256 <path>` (or equivalent) over the file itself; a `git show HEAD:<path>` read at that moment exits quietly (or on an empty pipe) when the bytes are staged but not yet committed, and hashing the empty input silently produces the well-known null-string digest (e3b0c44…), which the ceremony then binds and the gate later refuses. If a head-revision read is used, assert it returned bytes before hashing; a null digest is always a bug, never evidence.

**Why:** witnessed 2026-10-31 (playbook repo, a done-run commit): the archive-ceremony gate required a `*-plan-review-<slug>-exec-r<N>.md` record carrying the archived plan's sha256; the first attempt read the plan via `git show HEAD:` while the archived bytes sat only in the index, hashed empty input, and bound the null digest before the gate refused.

**See also:** #10 (prove completion marks, not diff shape), #326 (closeout ordering binds the worktree root).

## 365. The Archive-Egress Receipt Carries the Archived Bytes' Digest, Which the Disposition Fold Changes

**Principle:** Family D (digest binding: a ceremony record's sha256 is computed over the artifact's on-disk bytes at the verification point, not over a head-revision read that may not contain them yet).

**Trigger:** about to satisfy the plan-archive egress gate for a plan whose archive commit folds the `## Disposition of migrated backlog items` section onto the archived copy.

**Rule:** the egress gate hashes the archived file's bytes as the landing sees them, which includes the disposition fold appended at the archive step, a different digest from the exec receipt's `source digest` of the reviewed pre-fold plan bytes. Compute the egress sha from the archived path's on-disk bytes in the worktree after the fold is written, and backfill BOTH digests into the receipt (source digest for review identity, archived-bytes digest for the gate) before the first landing attempt.

**Why:** witnessed 2026-11-02 (playbook repo, prune-audit-standing-flags landing): the receipt carried only the pre-fold plan-bytes digest (c573c90c…), the gate demanded the post-fold archived bytes' digest (aa95dcf8…), and the first landing refused with the missing-evidence leg; appending both digests to the receipt passed the identical invocation unchanged.

**See also:** #327 (bytes at the verification point), lesson on the mirrored-evidence-leg homes (both `.ai-playbook/reviews/` copies), #363. #383 (the digest-binding sibling).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #383 (the digest-binding sibling); the egress-gate machinery text is the load-bearing home and already carries the rule, so the citation stays corpus-side.

## 366. land-worktree's --expected-tip Is the Source Worktree Tip, the Opposite Referent of land's

The same flag changes referent between the squash-landing helper's modes: in
`land` mode `--expected-tip` is the base branch's expected tip (lesson 34),
while in `land-worktree` mode it is the SOURCE worktree's checked-out branch
tip, and the refusal names that ("source worktree's checked-out HEAD
<source-tip> does not equal --expected-tip <the value you passed>").
`--expected-base` carries the primary base pin in both modes.

Rule: never carry a flag mapping across modes of the same helper; re-derive
each mode's argument referent from that mode's own refusal text, and pass
both `--expected-tip` (source branch tip) and `--expected-base` (current
main tip) on every land-worktree retry.

**Principle:** Family D (a gate's refusal message is the authoritative
enumeration of the contract; the mapping is per-mode, not per-helper).

**Why:** witnessed 2026-11-02 (playbook repo): a strand-adoption landing
passed main's tip as `--expected-tip` following lesson 34's `land`-mode
rule and was refused by land-worktree with the source-tip message; the
re-derivation and retry landed. The first land attempt also failed the
archive-egress gate (missing exec receipt), which was minted and the
landing retried, so two fail-then-retry rounds mutated nothing.

## 371. A Shared JSON State File's Element Shapes Are the Last Writer's, Not Your Read's

**Principle:** Family D (state-first: the file's current bytes are the only shape of
record; a read is a snapshot of one writer's moment).

**Trigger:** a closeout, dispatch, or park write into a JSON state file that several
sanctioned writers rewrite whole (the scheduler state file's `children[]`, decision, and
queue fields), while peer carrier sessions are live.

**Rule:** when the write touches one entry inside an array, do not assume the element
shape the read showed: a peer rewrite between the read and the write can change a field's
JSON type or an entry's shape wholesale (entries from dicts to strings), so a prepared
write built on the stale shape crashes or clobbers. Shape-check every element the write
touches against the fresh bytes at the write boundary; on a shape mismatch, re-read the
file, write only this session's own entries adapted to the current shape, preserve every
peer entry unchanged, and record the drift. A lost race yields and retries on the fresh
shape; it never forces the stale read's shape back over the file.

**Why:** witnessed 2026-11-02 (playbook repo, an authoring run's final closeout write):
the turn's read showed `children[]` entries as dicts; concurrent peer sessions rewrote the
state file before the write (the children array shrank, several entries and the decision
fields were rewritten as strings), and the prepared full-structure write raised
`TypeError: string indices must be integers`. The drift-retry (fresh re-read, update only
the session's own dict-shaped entry, emit the decision fields in the current string shape,
preserve peer entries) landed the closeout without clobbering a peer.

**See also:** #195 (the memory-index variant: repeated staleness refusals are a race
signal resolved by one atomic rewrite of the target lines; the JSON shape-drift variant
here surfaces as a crash, not a refusal, because the stale shape still parses), #63 (key
ledger-edit predicates on stable identifiers, not human phrasing), #360 (re-run queued
decisions on fresh reads; the same fresh-read discipline pointed at the write's shape
assumptions).

## 373. Clear a Blocked Log Write With a Sha-Verified Unstage-Restage Window

**Principle:** Family D (recover and land through the owning machinery against current state: the refused gate reruns on genuinely clean state and is never edited, bypassed, or staged around).

**Trigger:** a mandated shared-primary transaction (the rolling-log write's `done_run.sh` class) refuses on a staged path outside the declared owned set, while the write's own bytes are checker-green and an explicit operator direction authorizes completing the interrupted write.

**Rule:** record the foreign path's staged blob sha and verify its worktree bytes hash to the same blob; `git restore --staged` only that path (the index entry drops, worktree bytes untouched); rerun the refused transaction; `git add` the path back; verify the staged blob sha is byte-identical before reporting success. The operator direction gates the window: a foreign staged entry is another session's in-flight state, so without direction the response stays stand-down and park. Calibrate any working-tree drift guard from the drafted artifact's actual line count before entering the window; a bound set from an estimate aborts mid-window and strands the hold abandoned.

**Why:** witnessed 2026-11-02 (playbook repo, operator-directed self-heal): a checker-green investigate entry landing refused three times over a peer's hours-old staged row; the window landed the entry (0ec10c5bd) with the peer's staged state restored byte-identical, and the same window landed the follow-up remedy entry (9c7fd1610). The one mid-window abort was self-inflicted: a numstat ride-along bound of 38-52 lines against an entry that is 34 lines; the bound, not the tree, was wrong.

**See also:** #344 (retry a blocked teardown after a wait before parking - the park-versus-retry split this rule's operator gate refines), #351 (an uncommitted authored edit rides a peer's whole-file commit - the ride-along hazard the worktree-untouched rule and the pre/post sha equality guard against), #243 (recover and land through the owning machinery - the family's cherry-pick sibling).

 Remedy arm re-witnessed 2026-11-02 (playbook repo, authoring run): when the blocked write's content is a non-time-critical mark (an entry freeze line) and the blocking bytes are a LIVE peer's unstaged edits to the same file (not the staged shape this lesson's window remedy clears), the sanctioned move is to defer the commit entirely - keep the mark in the working tree, proceed with placement, and let the peer's next whole-file log commit carry the mark durably; verify the mark landed on main before relying on it (the landing sweep's mixed-worktree-file refusal is the signal distinguishing this shape from the staged one).
## 375. A Stale-Base Authoring-Branch Rebase Conflicts at Every Plan-Touching wip Commit After the Certification Checkpoint

**Principle:** Family D (recover and land through the owning machinery against current state: the prescribed stale-base remedy rerun to completion, not aborted).

**Trigger:** an authoring self-landing refuses with "landing base stale" after peer landings moved the default branch, while the certification-time checkpoint has already placed the plan's final certified bytes on the default branch.

**Rule:** rebase the authoring branch onto the current default tip inside the worktree and expect every plan-touching `wip:`/fold checkpoint commit to conflict (both sides added or modified the same plan path); resolve each conflict to the default branch's certified checkpoint bytes (`git checkout main -- <plan>`), never to the worktree-side intermediate state. The wip and fold commits collapse against the already-final bytes (identical content drops them or leaves empty commits to skip), and only the branch-unique riders survive; verify the rebased tip's plan bytes hash to the certified digest, then re-run probe and landing with the updated tip.

**Why:** witnessed 2026-11-02 (playbook repo, an authoring closeout): the first landing refused over four peer commits; per-commit conflict resolution to the certified bytes collapsed seven checkpoint commits into the checkpoint and left the two rider commits (residual backlog rows, covered flip) as the branch's whole delta, and the retry landing passed on the first attempt. Re-witnessed 2026-11-14 (playbook repo, an authoring closeout): main advanced three times under the lane, so two further re-rebase cycles were required after already-successful resolutions, one of them after the probe had already passed once; each replay again resolved the plan add/add conflicts to main's certified bytes (the fold commits collapsed or were dropped as empty), leaving only the rider commits as the branch's delta, and the final landing passed on its first attempt. Attempting to preserve the worktree-side intermediate bytes would have reverted the certification checkpoint.

**See also:** #372 (the checkpoint-twin hazard for path-equality gates - the same checkpoint creating the collision surface this rule resolves), #65's sixth-witness extension (the sibling shape: pre-landing rider on main then branch rebase), #7/#6 (the stale-base landing family this remedy belongs to).

## 378. Land Through the Sanctioned Landing Helper, Subject Composed Before Landing

**Principle:** Family D adjacent (the owning machinery already prescribes the landing path; improvising it re-derives its guarantees worse).

**Trigger:** an execution or ad-hoc run reaches the landing step and the executor assembles the landing from raw git commands (a manual squash, a `commit-tree`, a CAS `update-ref`) instead of invoking `scripts/land_squash.sh`.

**Rule:** run every landing through `scripts/land_squash.sh land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]` with the final landing subject already authored on the task branch tip BEFORE invoking the helper (see #574 for current tip-subject composition, committed-bytes-only behavior, and stopped-landing consolidation recovery). Do not manually pre-acquire the merge lock or hand-roll a squash, `commit-tree`, or `update-ref`: the helper owns the squash, rebase, `--test-cmd`, `cause_check.py lean-check`, internal merge lock, primary-branch check, and `git merge --ff-only` critical section, avoiding ref-only index residue, empty-tree landings, and post-landing subject churn. Once a commit is reachable from the base branch, never amend it (`agents/skills/done/SKILL.md` Step 2 #6).

**Why:** historical witness 2026-11-02/03 (playbook repo, maintenance exec run landing the shared-seam fence, before the 2026-11-22 `e7abdec40` simplification that retired `probe`, `land-worktree`, `--message`, caller-held lock handoff, and the parentage-gate/porcelain-snapshot/path-exclusive-restore legs): the landing went in via manual squash + `commit-tree` + `update-ref` with a stub message (`3d2262b66`), `git commit --amend` refused on the detached empty commit ("would make it empty"), and the message was rewritten through a second `commit-tree` + CAS round-trip (`2c39a721f`) while holding the merge lock (a retired ref-only workaround that no longer applies under `git merge --ff-only`); `template-execution.md` already named `land_squash.sh` as the path. A secondary effect of that ref-only landing: the primary checkout's index showed stale reverse-rename entries until touched; verify any post-landing staged entry is a byte-identical residue (0/0 diff) before restoring it, never blanket-unstage. Post-hoc invariant audit 2026-11-16: parentage, two-commit shape, and ref hygiene passed, but the landing commit's tree was identical to its parent (it landed no bytes) and repo-wide pickaxe found the plan's operative skill spans and companion pins in no commit's operative surfaces (plan and records documents only, never agents/ or scripts/) - the plan was archived as executed over records-only commits (remedy row: docs/history/backlog/2026-11-16-shared-seam-fence-operative-bytes-never-landed.md).

**See also:** #65's witness family (landing-side disclosure and rider discipline), #99 and #264 (route landings through `land_squash.sh`), #373 (sha-verified unstage-restage for foreign staged entries - the same scoped-not-blanket restore rule on the primary), #574 (current `land` tip-subject, committed-bytes, and stopped-landing consolidation behavior).

## 384. Once New Roots Converge, the Fix Loop Is the Finding Source

**Principle:** Family D adjacent (the churn triggers own this exit; the discipline is recognizing the signature early instead of paying for it in rounds).

**Trigger:** a review series whose staged findings stop shrinking while fold-defect classifications stay flat, under a constraint set (byte caps, per-item limits) that forces every fix into compressed rewrites of clause-dense text.

**Rule:** read the convergence ledger per class, not the total: when new-root findings fall toward the fresh-panel floor while fold-defect findings hold flat, the fix loop has become the primary finding source, and the highest-value next action is a fold-time mechanism walk (exercise every amended check against its exact byte arithmetic and clause neighbors before committing the fold) plus the churn-trigger exit, not another round. Compression under caps is the mechanism: fixing a finding compresses prose, compression creates ambiguity, disambiguation regrows bytes, the cap forces splits and more compression, so each fold manufactures the next round's findings.

**Why:** witnessed 2026-11-03 (playbook repo, five-round authoring series): new-root staged findings fell 7, 6, 4, 4 across r2-r5 while fold-defect findings went 2, 5, 5, 5; every blocker after r3 was introduced by a fix fold (an unsatisfiable derived formula, a tail measure that could never fire, an enumeration omission), both churn triggers fired, and the loop exited through the operator-authorized cap-closure terminal shape; the rounds a fold-time mechanism walk would have front-loaded are exactly the fold-defect class. Second witness 2026-11-07 (playbook repo, dispatch-admission authoring series, blockers 6, 7, 1, 2, 2 to an operator-authorized cap closure): the r4 and r5 blockers were folds naming a new input (a manifest operand source, a session identity inside a lib arm) that the consuming code path could not reach; the walk includes tracing every input a fold introduces to its reachable source.

**See also:** #380 (one-violation-per-run gates mint rounds: the same round-burning shape from the gate side), #381 and #382 (per-fold discipline: the diff is the landed-ness; sweep the claim class). #336 (the byte-balance pricing sibling).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #336 (the byte-balance pricing sibling); churn-trigger exit text owns the enforcement.

## 390. A Late Closeout-Baseline Capture Marks the Run's Own Product as Pre-Existing

**Principle:** Family D (state-first: the baseline records the run-start inventory, not a snapshot of whenever capture happens to run).

**Trigger:** a worktree closeout whose Phase 0 closeout-baseline is missing, discovered at the commit run's migration refusal, after the run's gitignored artifacts already exist.

**Rule:** when the baseline is genuinely absent from both the worktree and the primary session dir, reconstruct the run-start inventory instead of capturing late over the finished state: run capture, then remove this run's own product files (review record pairs, seals, the session-dir scratch) from the captured map so the delta-driven migration sees them as new, and record the late capture as a capture-failure deviation in the completion report. A raw late capture folds the run's product into the pre-existing set, the migration then skips exactly the artifacts it exists to transfer, and the stranding surfaces only later as a teardown-gate refusal.

**Why:** witnessed 2026-11-03 (playbook repo, an authoring closeout): the Phase 0 baseline was missing everywhere; the commit run's refusal remedy named the primary session dir (also absent); a raw recapture would have marked the run's nine product files pre-existing and migrated none of them. The reconstructed map (nine entries removed, the deviation recorded in the baseline itself) migrated all ten expected files digest-verified on the next commit run, and the teardown gate consumed the migration manifest cleanly.

**See also:** #212 (finalize owns the owner checkout's scratch; the same worktree closeout), the capture recipe's quoted-operand lesson (#24-family, closeout-baseline --dirs).

## 391. An Actionability Probe Runs Against Every Surface an Entry Names, Never One Exemplar

**Principle:** Family D (evidence-first: the probe's green verdict is per-surface, never an entry-wide pass inherited from one measured exemplar).

**Trigger:** an authoring selection probes an origin whose entry names several acquisition surfaces, checking only the surface the defect report exemplifies.

**Rule:** before scoping a move arm against a named surface, run the same measured probe against every surface the entry names; a surface that measures already compliant converts its arm to a pinning (characterization) arm instead of a move arm, and the plan says so. A probe that covers one exemplar certifies nothing about its siblings in either direction: the unprobed sibling can be already fixed (witnessed) or differently broken, and both errors surface only at review.

**Why:** witnessed 2026-11-03/04 (playbook repo, the done-run-setup-stdout-export-emission-split authoring run): the D2 actionability probe verified done_run.sh setup's mixed-stdout defect against current source and passed the plan through with a move arm for both named surfaces; review r1's measured probe found the done-lock.sh acquire and wait-acquire echo already eval-safe (blocked stdout zero bytes, success stdout exactly the two export lines, diagnostics on stderr), making the lock script's move arm a no-op that r1 flagged blocking (stale-current-state premise). The fold converted the arm to a pinning task and the delta round certified clean.

**See also:** #317 (the execution-side sibling: simulate the prescribed fix for every variant the acceptance quantifies, a sibling shape can re-mask when one representative instance was probed), #386 (run the structural probe at every review boundary; the same extend-the-probe discipline at the fold boundary).

## 393. Claim-Presence Checks Match Both Filename Conventions, Never the Checking Session's Own Key Alone

**Principle:** Family D (evidence-first: a clean race verdict is a per-convention finding, never an inherited pass from one key).

**Trigger:** an authoring-selection race re-check scans the claims directory with a pattern keyed on the checking session's own filename convention (its entry slug) before authoring.

**Rule:** a claim-presence check lists the claims directory and matches on both keys that exist in practice, the entry slug and the origin row basename; convention-divergent claim filenames (slug-keyed versus origin-basename-keyed) are mutually invisible to a single-key glob. The canonical claim filename is the backlog-item basename (the AUTHORING CLAIM duty in `agents/skills/maintenance/prompt-templates.md`), and a noclobber create guards the filename, not the origin, so an off-convention claim file both evades peer discovery and gets no collision refusal at create time. On any hit, run the collision disposition (stand down, adopt, or first-landed-wins) before authoring starts, not first at the duplicate-origin coverage gate at landing time; a race discovered after two full authoring runs have proceeded burns the loser's whole review series on text that can never land.

**Why:** witnessed 2026-11-03 (playbook repo, twin 18:13 auth carriers over one PLAN-PROMPTS entry): both sessions authored competing plans; the loser's 18:22Z race re-check reported clean while the winner's origin-basename-keyed claim file had been created the same minute in the same directory; the winner landed 78a05db85 at 20:15:06Z (its own four-round certified series), while the loser sat paused at a usage wall and its r1-r4 series and worktree were discarded unread. The activation plan that landed models the collision as an authoring-time Assumption and delegates it to claim and landing machinery, which deconflicted only the landing.

**See also:** #394 (the same two-sessions-one-slug geometry at the record-series layer), the duplicate-origin coverage gate's first-landed-wins precedent (the backstop that bounds the damage once it happens).

## 401. Persist Orchestrated Review Worker Returns to Disk on Arrival, Before Any Synthesis

**Principle:** Family D (durable records land where their consumers read them; session-volatile context is not a record home). **Shape trigger:** a parent-orchestrated panel whose lens workers return findings into the parent conversation, with staging synthesis still ahead and any chance of a context compaction between arrival and write.

**Rule:** the moment a lens worker's return arrives, write it verbatim to a per-worker payload file beside the round's session logs before synthesizing anything; the staging record's panel table (per-worker raw/solo/echo counts) is reconstructable only from those payloads. A return that lives only in conversation dies with the next compaction, and a round whose attribution is unrecoverable is void, not stageable: this run lost a full two-worker round (findings survived as distilled text, per-worker attribution did not) and paid a replacement certifying round to re-cover the same bytes. The void is honest when documented in the round log with the re-verified fix lineage; the persistence habit is cheaper than the void.

**Why:** witnessed 2026-11-05 (playbook repo, memory-index-load-budget-consolidation execution, review r2): the first dispatch's returns compacted away before staging, disk grep for the findings' attribution came back empty, and the round was voided with the address pass applied from the distilled summary; every later round persisted payloads on arrival and staged cleanly.

**See also:** #225 (write the review wave record pair before the wave boundary pause), #260 (durable primary-home record pair before interrupt-prone boundaries and takeover landings), #340 (durably record round findings before any fix or pause leg); the review-staging record contract's panel-table fields (the fields the payloads must let you rebuild).

## 421. A Fold That Moves a Contract or Boundary Re-Derives the Far Side

**Principle:** Family D adjacent (a fold's fix is itself a state-changing transaction; its blast radius is derived from the system, not read off the finding's text).

**Trigger:** a review-round fix changes a contract surface (an exit code, a mode, a threshold, a cap) rather than prose.

**Rule:** the fold-time mechanism walk (#384) gains two arms for contract-moving folds. (1) Trace every contract the fix changes (exit semantics, output shape, state) to its downstream consumers and reconcile each consumer's expectation in the same change; when one consumer requires green while the promoted gate must fail, design the two-surface exit contract (the gate fails on its own surface; the suite-facing mode reports and exits 0) inside the same fold, never as a later patch. (2) When the fix moves a classification boundary (lowers a cap, tightens a threshold), re-derive the complete population on the new far side from disk or state; a row that was green under the old boundary carries no exemption, and a plan task that closes the breach set must be sized for the re-derived set, not the remembered one.

**Why:** witnessed 2026-11-07 (playbook repo, operative-file-read-budget-gate authoring r2-r3): the r1 fix promoted the existing warning-only byte-budget gate to blocking exit-1 while the pins suite's capture arm treats any non-zero gate exit as a suite failure; the two expectations were mutually unsatisfiable until a two-surface exit contract and a pins rewire joined the fold, and the same fold annotated an existing test file `*(new)*` without checking disk. The r3 blind probe then caught the calibration arm: lowering the ceiling to the single-read budget left the sub-ceiling ratchet caps breaching (six breach rows instead of four), and the closure task was unclosable until a two-class taxonomy (blocking ceiling class, advisory sub-ceiling growth watch) re-derived the design.

**See also:** #384 (the fix loop as finding source; these are two more arms of its fold-time mechanism walk), #304 (prove a restatement's blast radius by running the pre-change validator against the post-change tree), #206 (the blind probe is the only instrument over the fold's coverage claims; the re-derived breach set was exactly its catch).

## 422. A Live Foreign Hold on the Closeout Commit Resolves Through Sanctioned Partial State Past One Bounded Wait

**Principle:** Family D (state-first: the run's records are already durable before the marking leg; a deferred leg with a bound re-entry beats an open-ended wait while holding own locks).

**Trigger:** a closeout or landing commit is refused on live foreign state (a peer's staged writes, a held lock) and the holder is not reclaimable.

**Rule:** wait one bounded window sized to the surface's normal span. If the hold persists, take the sanctioned partial state: release only own locks, record a bound re-entry one-liner (the exact commands and the manifest id) on the durable state surface the next session reads, complete the teardown (worktree removed, branch deleted at the expected OID, claim released after an ownership re-check), and leave the marking leg to the next session that finds the blocking surface clean. Never touch the peer's bytes, never hold own locks through an open-ended wait, and never strand the run's records as untracked residue; the manifest, seal, and review series are preserved to primary before the deferral.

**Why:** witnessed twice 2026-11-07 in one session (playbook repo, two authoring closeouts): the first run's done commit was held by a peer staged write and a roughly 75-second poll outlasted it, so the run completed in-lane; the same day's second run was held over four minutes by a live peer's staged PLAN-PROMPTS.md write (49 insertions), the bounded wait expired, and the run took the sanctioned partial state (lock released, recovery one-liner on the scheduler state's children entry, worktree removed, branch deleted at the expected OID, claim file deleted after an ownership re-check, dispatch carrier verified still armed). The pair sizes the boundary: the bounded wait is the whole difference between the two outcomes.

**See also:** #389 (acquire a lock once per closeout generation), #420 (read the refused transaction's standing rules before improvising).

## 449. Verify Every Seal Anchor's Existence at Mint Time; a Nonexistent Anchor Surfaces Under the Wrong Leg's Refusal

**Principle:** Family D (verify each identifier against the source system at write time; a gate's refusal names legs, not root causes).

**Trigger:** minting a certification seal entry by hand, with anchor shas copied or typed from terminal output rather than re-derived through git plumbing.

**Rule:** before writing the seal, resolve every anchor sha with git plumbing (`git cat-file -t <sha>`) and assert it names the intended commit: a transcription error (dropped or transposed characters) produces a syntactically valid but nonexistent hex40 that no eye catches, and the readiness gate's seal legs misdiagnose it - the observed refusal named the dating leg ("the round-start commit postdates the round-close commit: the seal entry's anchors were moved") for a sha that resolved to nothing, sending the repair toward anchor-move forensics instead of a one-line transcription fix. The repair itself is an ownership-checked transcription fix in every seal copy, with the certified digest unchanged; existence verification at mint time prevents the round trip.

**Why:** witnessed 2026-11-14 (playbook repo, an authoring closeout's plan-readiness run): the minted seal carried a nonexistent `round_start_commit` beside the real fold commit sharing its first nine characters; the repair re-pointed both seal copies at the real commit after `cat-file` verification, and the readiness gate re-ran green.

**See also:** #423 (re-derive every digest, path, flag, or identifier from disk before precision-critical steps; the general discipline), the plan-readiness seal-break backlog row (the sibling diagnostics-separation defect: the refusal text does not say which leg fired).

## 451. Probe a Deployed Copy's Topology Before Pricing a Digest-Equality Ship-When

**Principle:** Family D (disk-first: the deployed path's on-disk identity is the source of record for a release condition; model it from a probe, not from the origin row's noun phrase).

**Trigger:** pricing an operations-follow-up release condition whose closure evidence compares a deployed copy's digest against the repo-local original, or writing any Assumptions bullet that names a deployment mirror.

**Rule:** run `ls -la` plus `realpath` on the deployed path before pricing the closure. Through a symlink both digests read the same file, so digest equality is satisfied before the work lands and forever after; an operator performing the prescribed sync records a vacuous closure. Price a closure that can fail instead, for example the holding checkout's HEAD containing the landing commit, and correct any out-of-scope row whose reason assumed a copy.

**Why:** witnessed 2026-11-14 (playbook repo, an authoring r4 certification round): the plan priced the deployed runtime script as a mirror file whose digest must be synced, while the deployed path was a symlink into the primary checkout and the origin row itself said "referenced not vendored"; the certification panel probed the path, the closure was re-modeled to a landing-commit check, and the wrong out-of-scope reason corrected. Three prior review rounds missed it because no reviewer probed the topology.

**See also:** #69 (derive expectations from on-disk state, not from prose); the review-plan skill's Signal-to-Noise rule that an agent's empirical assertion is a claim to re-probe, the discipline the certification panel applied here.
## 460. A Same-Slot Twin Carrier Parks on the Sibling's Uncommitted Log Edit

**Principle:** Family D (recover and land through the owning machinery against current state; a landing refused on shared-path dirt is a bounded wait, never a foreign-state fix).

**Trigger:** two same-slot one-shot exec carriers both pick from the same rolling prompt log, each ad-hoc landing touches that log (entry prune with receipt), and one sibling carries an uncommitted freeze marker or staged edit on the shared log path in the primary checkout when the other's landing gate runs.

**Rule:** the landing gate's dirty-path refusal on a foreign uncommitted edit is the sanctioned block: never stage, discard, or commit the sibling's bytes. Park the landing, continue the run's remaining pick work in its own worktree (worktree-first keeps the overlap safe), and poll the shared path on a bounded interval while the sibling's landing phase proceeds; when the sibling lands the overlapping target first, apply skip-if-done (verify the sibling's landing and its tracked rider on disk, delete the duplicate branch unlanded, never re-land the entry) instead of racing a second landing of the same target.

**Why:** witnessed 2026-11-15 (playbook repo, twin one-shot carriers in the same hour slot): this lane's first landing refused twice on the sibling's unstaged freeze marker on the shared log; bounded polling at one-minute intervals ended when the sibling committed, and one rebase onto the moved base later the landing passed. While the landing sat parked, the sibling landed this lane's second-pick target mid-run; the duplicate branch was deleted unlanded after verifying the sibling's landing bytes and its tracked rider on disk. The worktree-first split is what made the parked landing cost nothing but wall time.

**See also:** #43 (re-enter the worktree in every command; shell cwd resets to the primary between calls), the fleet's twin-slot skip-and-continue doctrine in the maintenance decisions home.

## 483. The Queue-Aging Carve-Out Reads Per-Entry Hold Records, Not Per-Turn Reasons

**Principle:** Family D (single source of truth: an enforcement surface reads its exemption evidence from the records it enumerates; the same evidence recorded one level up is invisible to it).

**Trigger:** a maintenance-loop survey whose lane decision holds a landed-unclaimed queue entry (occupancy, quota, dependency, or any sanctioned hold) while the queue-aging bound (three consecutive no-dispatch surveys) is in force.

**Required behavior:** write the sanctioned hold reason onto each held entry's own census record at every no-dispatch survey (a per-entry field in the `queued_execution` entry), not only into the turn's decision record; the aging carve-out counts a survey as hold-explained only when the entry's own record carries the hold, so a window whose entries carry empty hold fields fires the starvation bound even when every survey's decision record named a real hold.

**Why:** witnessed 2026-11-14..19 (playbook repo): a landed-unclaimed pile aged five days while the execution lane was repeatedly held by fresh peer execution claims, but the entries' hold fields were never written - prior surveys recorded the holds only at the decision level, so the carve-out found every window survey unexplained and the starvation bound fired (`turn_error: queued-execution-starved`). The rebuild pass stamps each entry's hold at census time; hold-explained surveys can no longer feed the bound.

**See also:** the maintenance skill's `queued_execution` census arm (the hold-explained carve-out is its fourth additive exception).

## 491. Re-Land Direct Base-Branch Writes After a Peer History Rewrite

**Principle:** Family D (state-first: whether a run's write survives is a property of the current base lineage, re-derived after any rewrite; branch-committed work recovers through the branch replay, direct base writes do not).

**Trigger:** mid-run, a peer history rewrite of the base branch, and the run had committed directly to the base (a rolling-log entry freeze, a receipt, a state edit) rather than on its own branch.

**Rule:** after any peer rewrite, re-verify every direct base-branch write the run made by reading the new tip. Branch work recovers through the replay mechanics (#239, #128); a direct write that landed on the discarded lineage vanishes silently, the rewritten log carrying no trace of it. Re-land each missing write as a fresh transaction at the new tip: for a prompt-log freeze, a fresh done-lock acquire plus `done_run.sh commit` with `--expected-ref`, `--expected-oid`, and `--log-expected` all re-derived from the new tip, then verify the frozen entry's bytes at the new tip before resuming the lane.

**Why:** witnessed 2026-11-20 (playbook repo, an authoring run): the PLAN-PROMPTS entry freeze committed to main was lost when a peer release replay rewrote main mid-run, and the new tip's entry carried no `Frozen:` line. The re-anchored freeze (fresh lock, done_run commit re-derived from the new tip) landed on the new lineage and the authoring continued unblocked; the branch-side work rebased around it (#239 second witness).

**See also:** #239 (branch recovery from the same rewrite), #128 (the owned-base boundary that keeps the replay bounded).

## 529. Unowned Steps of a Recurring Payload Re-Derive at Every Fire

**Principle:** Family D (single source of truth: a procedure with no single home is re-created as a private copy at every run).

**Trigger:** arming, patching, or accepting a scheduled payload (a recurring carrier or a daily ask) that performs a multi-step job, when any step of the job names no skill, reader, or procedure of record.

**Rule:** before a recurring payload is armed, walk its steps and resolve each one to an owner: a skill that owns the verb, a reader that already performs the mechanical part, or a written procedure. A step whose only description is the prompt line has no owner; give it one first (an owning skill that references the existing reader by invocation and one data map), because an improvised step is affordable once and is a tax at every fire. A one-off ask may still improvise.

**Why:** witnessed three times between 2026-11-23 and 2026-11-24 (playbook repo, three fires of a daily session-analysis ask in 36 hours): the payload named the skills for filing findings, but no skill owned reading the session store and no procedure of record named the job; each fire re-discovered the store location, the table shapes, the ordering rule, and the census vocabulary (millions of tokens and dozens of turns before any analysis), wrote its reader to a temporary path the next fire never found, and improvised a multi-gigabyte read, while a watermark-driven reader for half of the sources had shipped months earlier with no skill referencing it. The operator redirected the fix from a reader plus a recipe line to a dedicated skill; the row and its plan-lane entry carry the dossier.

**See also:** #257 (a payload that restates a subset of a standing contract's gates de-scopes the contract: the same payload-authoring discipline seen from the subtraction side), #86 (list the live carriers before arming), #53 (discover integration capabilities before declaring an operation missing). No instruction-file citation: corpus-side discoverability only.

## 530. A Symlinked Runtime Twin Makes Its Sanctioned Sync Read as Primary-Checkout Dirt

**Principle:** Family D (state-first: resolve what a write target aliases
before adjudicating writes into it; a restore decision needs the path's true
identity).

**Trigger:** a run whose skill-text runtime twins resolve through a symlink
into the primary checkout (for example `~/.agents/skills` pointing at the
primary checkout's `agents/skills`), beside a parent-side
primary-cleanliness discipline that treats unexpected tracked dirt as
worker fallout.

**Rule:** before restoring primary-checkout dirt to HEAD, resolve what the
dirty path aliases and compare its bytes against the run worktree branch's
version of the same path. The surviving sanctioned write is the
write-lands-outside case: a real-copy twin, or a link resolving outside the
primary checkout and outside every other repository and run worktree, keeps
the sanctioned sync write, and the write lands outside the primary checkout,
so this dirt adjudication never arises for either class. On work authored
after the twin sync real-path duty landed, an aliased equal-bytes write is
not sanctioned: adjudicate it by the default below when it appears mid-run,
and the landing's dirty-path refusal governs whatever is left standing. The
pre-duty aliased case is adjudication history: for plans authored before
the duty landed (2026-12-05), a twin-sync path whose bytes equaled the
branch version was the run's own sanctioned sync, left standing through the
run's worker phases and restored only at the landing critical section,
where the ff-only merge re-landed the same bytes and re-synced the twin
through the same path, both copies verified byte-equal after the landing.
Bytes equal to HEAD instead of the branch, an aliased post-duty write, or
dirt on a path that aliases nothing, keep the default adjudication
(byte-compare, restore, or stop for attribution).

**Why:** witnessed twice in one hour (playbook repo, 2026-11-25, an
execute-plan run in a worktree): two sanctioned twin syncs (cp from the
worktree over the symlinked twin path) were each read as foreign worker
dirt and restored to HEAD, silently reverting the deployed twins to the
broken pre-plan forms; the Step 1.4b design review and the Task 2
intermediate reviewers caught both regressions, and the first
misattribution briefly landed here as a worker-discipline lesson with an
invented relative-path mechanism before the symlink was discovered and
this rewrite replaced it. Third witness 2026-12-05: an interactive session
outside execute-plan restored such a copy before it had read this rule;
its fix row is the covering plan
`docs/history/plans/completed/2026-12-05-symlinked-twin-sync-task-writes-primary-checkout.md`.
Sibling: #52 (paths resolve where they say, not
where the shell stands; the aliasing variant). Residual dependency: the
rule names this repo's twin-sync and landing machinery, so it stays a
project lesson.

## 562. A Task-Segment Slice Must Take Its End From the Next Task Heading or EOF, Never a Named Section

**Principle:** Family D (state-first: derive the boundary from the document on
disk, not from an assumed section order).

**Trigger:** a script or edit pass that slices one task's block out of a plan
file by two heading indexes (for example `s.index("### Task N:")` and
`s.index("## Some Section")`).

**Rule:** before slicing, verify the named end anchor sits AFTER the start
anchor in the file's actual byte order; when it does not, take the segment to
the next `### Task` heading or to EOF. A plan file may order reference
sections (Evaluation Criteria, Review Scope, Validation Commands) before its
task headings, so a fixed end-name indexes behind the start, and
`s[:start] + s[end:]` with `end < start` silently duplicates the whole tail
region instead of failing loudly. If the operation already wrote, repair from
the pre-write source (`git show HEAD~1:<path>`) before staging anything, and
never amend a commit that has already landed.

**Why:** witnessed once (playbook repo, 2026-11-29, an execute-plan run's
checkbox-ticking pass): the tick script sliced Task 4 to `## Evaluation
Criteria`, which precedes the tasks in that plan, duplicated the 82-line tail
into the worktree file, and committed it; the count check (`ticked: 0` with a
5-box task) surfaced it, the file was rebuilt from `HEAD~1`, the boxes were
re-ticked with an EOF-bounded slice, and the local unlanded commit was
amended before the landing. A louder shape: assert `end > start` before
slicing, so the pass fails instead of duplicating.


## 664. Check the Backlog and Main for an Existing Row Before Filing a New One

**Principle:** Family D (single source of truth: two rows for one problem drift apart).

**Trigger:** filing a backlog row for a failure that a run has just seen.

**Rule:** Before creating a row, search `docs/history/backlog/` for the same `where:` path and key phrase, and re-check `main` after fetching it, because a parallel session may have filed the row. If a row exists, extend it instead of creating a second one.

**Why:** witnessed 2026-12-16. A row `2026-12-16-required-suite-saturated-reds-not-fixed-by-grace.md` was already on `main` from another session. It covered two tests. The follow-up was added to that row (landed `59c698e99`) instead of as a duplicate.


## 667. Resolve Placement From the Worktree Policy Before the First Write

**Principle:** Family D (single source of truth: a generic "branch first" rule and the project's worktree policy disagree, and the skill that writes names neither).

**Trigger:** a run is about to write or commit tracked files: a question record, a backlog row, a lesson, or a plan checkpoint.

**Rule:** Read the project's `worktree_policy` fact and load its placement module before the first write. Under the `worktrees` policy, claim a branch with `git branch`, work in a worktree on that branch, and land it through the placement module. Never switch the primary checkout's branch. A generic "branch first" instruction does not name a worktree and does not override the policy.

**Why:** witnessed 2026-12-17 (playbook repo): a run that was told to move 11 answered question files ran `git checkout -b` in the primary checkout and committed there, against `worktree_policy = "worktrees"`. The answer skill named a "resolved placement root" but not the resolver, so the run had no pointer to the policy. The same failure had been filed and closed as covered on 2026-12-16 (see lesson #668).

Witnessed again 2026-12-18 (playbook repo): a question-answer edit was written into the primary checkout before `worktree_policy` was read, and an earlier question commit on `main` was taken as the placement rule. Git history shows what earlier runs did; it does not override the persisted policy. Read the fact first, then write.
