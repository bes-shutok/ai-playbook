## 16. An Operator Stop Order Suspends the Stage It Names, Not Finished Stages' Bookkeeping

**Principle:** Family A (a hold directive scopes to the stage it names; completed
stages still owe their recorded closeout).

**Trigger:** an operator order like "stop when X is ready" arrives mid-workflow, and
the workflow's doctrine makes post-X bookkeeping (landing, artifact transfer, teardown)
an automated no-ask step.

**Rule:** before ending a run on a stop order, re-read the governing doctrine and
separate the named stage from the finished stages' bookkeeping. Landing a plan is not
executing it; transfer-out and claim closure are not new work. Run the recorded
closeout mechanics, leave only the named stage unstarted, and report the split
explicitly.

**Why:** witnessed 2026-10-07: a certify-before-execute stop left a certified plan,
its seal, and eleven review records stranded in the ad-hoc worktree with a live
authoring claim; the operator had to ask why the lifecycle was not followed. The
landing doctrine already said landings are automated lifecycle steps with zero asks.

Re-witnessed 2026-10-18 (playbook repo): a "stop when finish authoring" instruction
again gated the closeout after certification, leaving the certified plan unlanded on
its worktree branch. This rule had been in this corpus since 2026-10-07 and was not
recalled at the stop, and the stop report's pending-closeout note still cost an
operator ask ("why is the plan not in the main checkout?") before the closeout ran.

## 80. A Doc-Registry Row Only Parses Inside the Main Table With Its Transition Licensed

**Rule:** an executing session adding its row to the document registry
places the row inside the main parsed table, never after a bullet list or
other non-table block: the gate parses contiguous table rows only, and a
row outside them surfaces as a row-count mismatch that does not name the
parse boundary. The row's `src` column carries the plans-root destination
path (the completed-plan path is what licenses the add/rename transition),
and the `audit` note begins `user-approved <date>:` followed by the
authorization reason.

**Principle:** Family A (validator contract: write the artifact in the
exact shape the validator parses, and derive that shape from the
validator's own parser, not from neighboring prose).

**Trigger:** a landing rider that archives a plan and adds its registry
row in the same change.

**Why:** witnessed 2026-10-17 (playbook repo): two executing-session rows
were first placed after a bullet list (unparsed; the gate reported a
row-count delta on both sides without locating the stray row), then
rejected for a `src` value that named the plan's origin instead of its
destination. The passing shape was re-derived from the gate's checks, not
from documentation.

**See also:** #78 (prove landedness from witnesses: the same re-derive
from the mechanism, not the summary, discipline).

## 82. Ceremony-Cited Review Records Carry the Full Digest, Re-Derived From Disk

**Rule:** a review record cited by an archive or landing ceremony contains
the FULL sha256 of the archived artifact's bytes, and the digest is
re-derived from the file on disk immediately before the write. A truncated
digest fails the ceremony's cross-check, and a digest quoted from session
context is not evidence.

**Principle:** Family A (precision-critical values are re-derived from
disk at the point of use, never carried from conversation).

**Trigger:** writing or backfilling a record whose consumer verifies a
hash against file bytes.

**Why:** witnessed 2026-10-17 (playbook repo): an exec-review record was
first written with a 20-character digest prefix and failed the
archive-ceremony check; backfilling the full on-disk sha256 cleared it.
Re-witnessed 2026-12-03 (playbook repo, an exec run): a task scope record
carried a whole-file plan digest forward from an earlier task's record
instead of re-hashing, and the digest was silently stale after an
intermediate marking commit; the implement worker caught the mismatch
against disk, and the parent corrected the record while the section-bytes
anchor written from a fresh hash had been exact throughout.

**See also:** #78 (prove landedness from witnesses, not diff metrics).

## 83. A Failed Chain Probe Censors the Remaining Verification Probes

**Rule:** a conjunction-chained verification sequence is one aggregate
verdict, not a checklist: when an early probe fails, the later probes never
run, so their results are unknown, not negative. On a mid-chain failure,
split the remaining probes into separate commands and run each to its own
verdict before reporting; when the failed probe keyed on an identifier
captured earlier in the session, re-derive it from disk first, because a
peer's landing can rename or re-date the artifact - a plan file lands under
its landing date, not its authoring date - so the stale name, not the
audited state, is what failed.

**Principle:** Family A (a value quoted from session context is not
evidence: every identifier a check consumes is re-derived from disk at the
point of use).

**Trigger:** a multi-probe verification chain gates a report, and an early
probe fails on a path, digest, or name the session did not re-derive.

**Why:** witnessed 2026-10-17 (playbook repo): a residue-teardown
verification chain keyed its first probe on an authoring-dated plan
filename; the landing peer had re-dated the file, the chain exited on that
probe, and the seal, record, and claim checks behind it never ran. Re-run
as separate commands against disk-derived names, they all passed.

**See also:** #74 (explicit-root every validator invocation that audits
another tree: the same incident's resolution-base half), #43 (a per-call
shell resets cwd to the primary checkout), #62 (re-derive a script's flag
grammar at invocation, not from memory).

## 84. Chain a Guard to the Action It Gates With &&

**Principle:** Family A (a chained sequence's links authorize each other
explicitly: a guard whose failure must stop the tail is joined to the tail
by `&&`, never by a newline or semicolon).

**Trigger:** one shell call runs a verification probe (an assertion, a gate,
a size check) and then the write or commit that probe protects.

**Rule:** join a guard and the action it authorizes with `&&` so the guard's
failure aborts the tail; a newline- or `;`-joined sequence runs the action
whatever the guard's verdict. Keep independent verification probes as
separate commands so each result is individually known (#83's censoring
direction); the `&&` chain is for the guard-to-action dependency.

**Why:** witnessed 2026-10-17 (playbook repo): a landing rider's prune
assertion failed on a misremembered byte cap, but the newline-joined commit
after it ran anyway, landing the covered-flip edits without the prune
receipt; the prune was redone as its own commit with the assertion passing.
Re-witnessed 2026-10-23 (playbook repo, exec run): a pre-landing prune-audit
joined to the landing with `;` failed, and the landing ran anyway; the
landing itself was sound and the breach was recorded as a deviation, but the
class repeated exactly as this rule predicts. Third witness (2026-10-31,
playbook repo, the stub-writer forensics run, hash-identity attributed in the
origin row disposition of plan 2026-10-28-plan-prompts-stub-writer-forensics):
Fourth witness (2026-11-24, playbook repo, the audit-lane aggregates commit): a gate mis-invoked
with a bare path exited 2 loudly (the #90 hardening held) and its `&&`-joined echo correctly
skipped, but the newline-joined `git add`/`git commit` after it ran anyway; the commit was
gate-verified clean only after the fact, and the shape held exactly as this rule predicts.
the hazard reached live-path damage, not just a skipped gate - an ad-hoc
smoke command joined its fixture `cd` and a relative-path redirect with `;`;
the `cd` failed (`no matches found: /tmp/tmp.*`) and the write ran anyway in
the caller's default cwd, the primary checkout, wholesale replacing the
tracked prompt log. Probe commands that seed fixture paths must join with
`&&` and anchor their writes with an explicit path or a cd-success guard.
Fifth witness (2026-11-29, playbook repo, an author-mode session's investigate
entry emission): `scripts/check_investigate_entries.py --log` printed four
evidence-basis violations (a red verdict) and the emission chain's commit and
landing tail ran anyway; the repair branch re-cited each disposition's
evidence at its line end and landed only after a standalone checker run
returned green. Reading the guard's printed output is not gating on it: the
ordering "check, then commit" satisfies the temporal wording while running
the action whatever the guard's verdict, which is exactly the shape this
rule forbids.

**See also:** #83 (the inverse chaining failure: an early probe exit censors
the remaining probes), #82 (re-derive the guard's own constants from disk).

## 88. Re-Derive Prepared Edit Spans After a Branch Switch

**Principle:** Family A (precision-critical values are re-derived from the state that will be edited, at edit time; a span prepared from one tree's bytes is a quoted value the moment that tree changes).

**Trigger:** a multi-step turn that switches branches or checkouts between reading a file's structure and editing it: a line-range edit prepared on one branch's bytes, executed after a later switch lands different bytes. Second trigger (2026-11-16 witness): a shared checkout with a live peer - a peer landing between the boundary read and the mutation reorders the file with no branch switch at all, so same-session line indices go stale without any checkout event.

**Rule:** Line numbers and spans prepared for a targeted edit are valid only for the bytes they were read from. After any branch switch, checkout, or landing reconcile changes the working tree, re-derive the span from the current tree before the cut. The same re-derivation covers audit-gated lines written in the same pass: a receipt whose target token is prose fails the audit: the token must resolve to a commit digest or a path present in the edited tree. In a checkout shared with live peers, derive the boundaries and apply the cut inside one script, keyed by content (the section heading plus the expected next heading as an asserted pair), never by line numbers carried from an earlier tool call; a wrong-section deletion is recoverable from HEAD only when noticed in the same turn's diff.

**Why:** witnessed 2026-10-18 (playbook repo): a rolling-log entry prune prepared by line numbers on an authoring branch (whose bytes carried a branch-only freeze line) was executed after switching to a fresh branch off the base; the shifted lines deleted the neighboring entry's heading, and the prune audit flagged the removal without witness. The redo cost an extra commit cycle; the audit caught it, not the editor. Second witness 2026-11-16 (playbook repo): a rolling-log entry removal derived its line bounds from a grep run earlier in the turn; a concurrent peer session's landings reordered the log between the grep and the mutation script, and the cut deleted the preceding entry's Rejected alternatives tail instead; the wrong-section deletion was caught in the same turn's diff and restored from HEAD before the landing.

**See also:** #82 (ceremony-cited values re-derived from disk), #7 (re-derive an edit inventory from live bytes at execution start).

## 90. Gate Scripts With Subcommands Refuse Bare-Path Invocations Loudly, Not Silently

**Principle:** Family A (verify the tool contract before reading an exit code: a usage message with exit 0 is not a clean scan).

**Trigger:** invoking a repository check script with a bare file path when its CLI requires a subcommand (for example `check-no-em-dash.sh <path>` instead of `check-no-em-dash.sh file <path>`).

**Rule:** Before treating a check script's exit 0 as a pass, confirm the invocation matches the script's usage header; a subcommand-taking script called with a bare path prints its usage and exits 0 without scanning anything. Call the documented subcommand form, and when composing gate chains, let the script's own usage text resolve the form rather than assuming a positional contract.

**Why:** During an authoring run, an em-dash gate was invoked as `check-no-em-dash.sh <plan.md>`, which printed the usage text and exited 0; the run recorded "em-dash clean" from a scan that never ran. The correct `file` subcommand form was recovered from the usage header only after a later gate failed for an unrelated reason. Second witness 2026-10-24 (exec run): a certified plan's own Validation Commands carried the bare `bash scripts/check-no-em-dash.sh || exit` form, so the declared gate was vacuous until the implement worker substituted the `added-lines` subcommand and reported the deviation. Third witness 2026-11-01 (exec-run review): even the right subcommand can scan nothing - the authored sweep prescribed bare `added-lines`, whose default diff window (working tree vs HEAD) was empty at the prescribed run time because the checkpoint-commit duty had already committed the plan bytes; the r1 panel caught the vacuous pass and the fold pinned an explicit `--base <branch point>`. Rule extension: a diff-window gate's window must be pinned to a base predating the bytes under test - an exit 0 from an empty window is the silent sibling of the usage-and-exit-0 pass. Fourth witness 2026-11-15 (authoring closeout): the `touched` subcommand run pre-commit over a mid-closeout tree returned `OUTCOME: tool_error` because the plan-scoped fixer leg was fed the rider's backlog paths; the diagnosis scanned the candidate bytes directly (a codepoint loop over the rider's two files, zero hits) and re-ran `touched` on the committed tree (empty touched set, expected once the bytes were committed clean) instead of re-running the gate against the dirty tree. Operand honesty is window honesty's loud twin: a touched-set gate's honest operand is the committed tree, and a pre-commit run mixes the run's own staged scope with foreign dirt until the scoped tool leg errors. Fifth witness (2026-11-29, exec run): the `added-lines` mode aborts exit 2 when a pathspec names an untracked new file, before scanning anything; the sanctioned recovery is `git add -N` (intent-to-add, index annotation only) so the diff window sees the file, and the gate's loud abort is the honest shape - never silence an untracked-pathspec refusal by dropping the path from the scan.

**See also:** #68 (verify the executing context's primitives before dispatch: the same verify-the-contract discipline at the CLI boundary).

## 91. Ceiling a Computed Schedule Time to the Whole Minute the Chain Arms

**Principle:** Family A (verify the tool contract before invoking: a schedule surface arms whole-minute fire times, so a computed sub-minute time is a refusal, and flooring it would silently shrink the margin the schedule exists to preserve).

**Trigger:** deriving a clocked-order (or any wall-clock carrier) fire time from a probe reading or reset timestamp plus a margin.

**Rule:** After computing fire = anchor + margin, ceiling to the next whole minute before invoking the schedule surface; never truncate. Rounding down can land the fire inside the walled window the margin was measured to avoid.

**Why:** witnessed 2026-10-18 (playbook repo): a re-arm computed reset 11:53:21 plus a 10-minute margin as 12:03:21; the clocked-order chain refused the sub-minute request, and the retry at 12:04:00 armed cleanly. The chain's own helpers round reset times up to the whole minute; a caller-computed time must do the same.

**See also:** #86 (list the live carriers before arming a scheduled one-shot).

## 92. The Cap-Closure Certification Record Rides the Series' Highest Round

**Principle:** Family A (precision-critical values are re-derived at validation time: the landing sweep hard-validates the series' highest round against the current plan bytes, so a closure record numbered below a pre-fold round leaves stale bytes as the validation target).

**Trigger:** closing a plan loop at its round cap with the cap-closure terminal shape, where the folding round produced the final plan bytes but an earlier-numbered record carries the closure extension.

**Rule:** After folding the cap round's findings, make the closure certification record the series' highest round and re-bind its sidecar `source_digest` to the folded bytes; the extension's `round` value moves with the renumber. A highest round whose digest predates the fold refuses the landing sweep on a stale digest.

**Why:** witnessed 2026-10-18 (playbook repo): a series carried the cap-closure certification at a round number below a pre-fold record that remained the highest; the landing sweep refused on that highest round's stale digest. Renumbering the certification record above it, with the digest re-bound to the folded plan bytes, let the same sweep pass without touching the validator. Second witness 2026-11-01 (playbook repo, execute-plan run): a canonical plan-review record was minted before the plan's bytes received their final edits (a scope-line fix and the archive-time disposition fold), so its digest no longer matched the bytes that landed; the repair was re-minting the record over the final on-disk plan bytes immediately before landing, not patching the digest by hand.

**See also:** the review-staging skill's cap-closure extension keys (the sidecar contract this numbering duty completes).

## 111. A Structural Range Delete Still Owes Its Contents an Ownership Inventory

**Principle:** Family A (bounded deletion: an anchor pair locates a region; it never vouches for every line inside it).

**Trigger:** pruning a rolling-log entry, removing a config block, or deleting any section found by heading or delimiter match, when foreign records accumulate between the same anchors.

**Rule:** before deleting a section selected by structural anchors (heading to next heading), inventory the range's contents and classify each foreign record (a receipt line, an annotation, a trailing note) for preservation; delete only the lines the operation owns. Re-read the fresh bytes before the deletion and never trust a remembered layout: receipts and notes migrate between entries as peers land.

**Why:** witnessed 2026-10-19 (playbook repo): a plan's landing rider pruned its own dispatch entry with a heading-to-next-heading range delete and silently removed the neighboring landing's receipt line that sat at the range's tail; the execution review caught it, not the prune audit, which counts entry removals but not foreign receipt-line removals (the same audit gap the row docs/history/backlog/completed/2026-10-15-plan-prompts-prune-end-anchor-overreach.md recorded; its witness survives at docs/history/plans/completed/2026-10-20-plan-prompts-prune-range-content-inventory.md, the covering plan that row's Done line names). Witnessed again 2026-10-28: a landing's own-entry prune deleted heading-to-end-of-file and swept the log's five trailing foreign receipt lines; the deleted-receipt audit across the landing diff caught it in teardown and the receipts restored byte-exact from the pre-landing parent blob. See also #44.

## 129. Re-Derive Repository State at Each Acting Turn of a Session

**Principle:** Family A (state facts are re-derived from the repository at the point of action, never carried from conversation).

**Trigger:** an interactive session whose turns span idle gaps (hours to days), about to file a record or start work based on a prior turn's repository-state conclusions.

**Rule:** an earlier turn's repository-state observations (worktree and branch existence, run manifests, plan location, review-series contents) were true when made, not when reused. Peer sessions may complete, archive, or rebuild the work between turns. Before any write or plan step in a later turn depends on those claims, re-derive them with the turn's first probes: the worktree list, the branch table, the plans root, the review-series listing, and the freshness of any claim or manifest the work keys on.

**Why:** witnessed 2026-10-19 (playbook repo): a conversation resumed two days after its opening turns and filed a row directing work on run state read from the earlier turns; peers had meanwhile revived, executed, and archived the run and removed its worktree and branch, so the row was stale on arrival and was deleted the hour it landed (7249dbacc, deleted 517c4e4d7). The same resume found the plan's review series carried eleven rounds the earlier turns never saw. Re-witnessed 2026-10-20: a session relayed a two-day-old stand-down record's conclusion ("the exit is an operator machinery decision") to the operator as still owed; a peer landing had already made that decision and deleted the record's origin row, which one `ls` plus one `git log` on the origin path would have shown.

Witnessed again 2026-12-18 (playbook repo, ad-hoc landing closeout): a session summary reported that a task worktree and its branch had been removed. `git worktree list` and `git branch --list` still showed both, and the claim was corrected only after the operator asked. Re-run both probes before reporting the state.

**See also:** #82 (precision values re-derived from disk at point of use), #124 (dated fields from the operation's own clock).

## 130. An Absence Signal Needs an Untruncated or Exact-Match Probe

**Principle:** Family A (the probe's verdict comes from the complete output, not a visible prefix of it).

**Trigger:** reading membership or containment listings (branch --contains, log --grep, directory globs) where the next decision keys on an expected entry's absence.

**Rule:** when absence of an expected entry is the signal, the probe is either untruncated or an exact targeted match (grep for the one expected value and check its result), never an enumeration piped through `head` or `tail` with the visible portion read as the whole answer; a truncation artifact and a true absence are indistinguishable in a shortened listing.

**Why:** witnessed 2026-10-19 (playbook repo): `git branch --contains <sha> | head -3` listed three authoring worktree branches and cut main from the output; the truncated listing was read as proof the landing was absent from main and that a peer had advanced the branch under review, and the false alarm stood until the probe was re-run untruncated.

**Second witness (2026-12-03, playbook repo, maintenance closeout):** the truncation source was the listing surface itself, not a pipe: a fleet census through the runtime's automation listing (CronList) came back cut at about 32 KB of a 53.6 KB response, hiding every record past the cap, including the paused parent carrier the closeout needed. No id-filtered re-probe form existed, so the expected record was classified cannot-decide (never absence), the parked payload stayed preserved fail-closed, and the unreadability past the cap was reported to the operator.

**See also:** #38 (status and stderr masking: the same genus of a wrapper corrupting a probe's verdict).

## 147. A Precedence-Chain Fixture Clears the Full Source Set Before Pinning

**Principle:** Family A (equivalence-class coverage: a fixture's meaning is fixed by every input that participates in the decision it asserts, not only the member it pins).

**Trigger:** writing or reviewing a test fixture that sets one environment source of a multi-source precedence chain (session identity, config resolution, credential selection) while the other sources are left inherited from the ambient shell.

**Rule:** the fixture deletes every higher-precedence source in the chain before pinning the members the assertion is about (save for restore, clear the full set, pin, assert). An inherited source is an unpinned class: the assertion's meaning then depends on the ambient environment, and agent shells carry session-identity variables ambiently, so a pin-only fixture false-reds a correct implementation exactly in the deployment environment the code targets.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 3 fold): a classifier stimuli arm set only the lowest-precedence session source and passed in a clean shell, but failed as `ambient decoy value != expected derived value` under an ambient higher-precedence variable; the red was reproduced first, then the arm cleared all four sources and verified green under all three ambient decoys.

**See also:** user-level UL#200 (env control inside a fixture suite: a requested fixture runs after a same-scope autouse fixture).

## 160. The Claim Gateway Is Atomic: Never Pre-Create the Run Worktree

**Principle:** Family A (sequence discipline: a gateway that bundles two steps refuses when one step's effect already exists, so the bundling is the interface, not an optimization).

**Trigger:** starting an execute-plan run: creating the ad-hoc worktree manually before (or instead of) the execution-claim `take` call.

**Rule:** obtain the run worktree only through the claim gateway's `take` mode (claim create-or-refuse immediately followed by worktree creation); never `git worktree add` the run branch by hand first. A pre-existing worktree on the branch makes `take` refuse with `branch ... is held by an existing worktree` and rolls back its own fresh claim; the remedy is to remove the manual worktree and branch, then re-run `take` so it creates both atomically.

**Why:** witnessed 2026-10-21 (playbook repo, certification-seal-landing-survival execution, Phase 0): the orchestrator created the worktree, copied facts, then called `take`, which refused on the branch the call's own worktree half had just claimed and deleted its fresh claim; the retry after removing the manual worktree and branch passed on the first attempt. Second witness 2026-10-24 (playbook repo, two-pick exec carrier run, pick 1 Phase 0): the shape recurred from habit alone (the standard git workflow creates the worktree first); the refusal, rollback, manual worktree-plus-branch removal, and retry all repeated. Two recurrences of a purely procedural refusal price a remedy investigation; see backlog row `docs/history/backlog/2026-10-24-execution-claim-take-refusal-remedy-gap.md`.

**See also:** #43 (shell cwd resets between calls; the same re-derive-from-disk discipline at each step boundary).

## 187. Gate a Shell Chain on the Scripted Resolver's Exit, and Anchor a Base-Line Lookup on the Line Start

**Principle:** Family A (verify scripted structural edits before the next mechanical step; #183 and #43 are the neighbors).

**Trigger:** resolving a rebase conflict, or any multi-step edit, where a scripted resolver precedes `git add` and `git rebase --continue` in one shell invocation.

**Rule:** join the resolver and every following mutating git step with `&&` (or run under `set -e`) and verify the resolved file carries zero conflict markers before staging; when a resolver locates a target line by content, anchor on `startswith` of the line's unique opening, never on a substring another line may also contain.

**Why:** witnessed 2026-10-23 (playbook repo, plan-prompts-prune-range-content-inventory landing rebase): a heredoc python resolver aborted on a bad anchor, but the newline-separated `git add && git rebase --continue` that followed still ran and committed a template-authoring.md carrying conflict markers (caught by a marker scan over the rebased commit, recovered with `git rebase --abort`); the bad anchor itself came from `next(l for l in base if phrase in l)` matching a 403-byte sibling line that also contained the phrase instead of the 26k-byte blueprint line. Both failures are silent without the exit gate and the marker scan. Second witness 2026-10-23 (update-stacked promoted-commit execution closeout): a newline-separated teardown chain ran `git worktree remove` and `git branch -D` after the claim release and the closeout gate-removal had both printed `OUTCOME: fail`; the artifacts had been migrated and verified beforehand, so nothing was lost, but the chain never read the refusals. Third witness 2026-10-24 (playbook repo, this exec run's EXEC-PROMPTS fold): the heredoc python fold script asserted the receipt label absent from the extracted entry body, the predicate tripped on the entry's own standing-rules text that legitimately mentions that label, and the newline-separated `git add && git commit` that followed landed the commit without the fold (caught on the immediate `--stat` re-read, repaired by amend); an entry-scoped assertion must anchor on the entry's slug heading or Frozen line, never on a label the entry's boilerplate itself carries. Fourth witness 2026-10-27 (playbook repo, 19:20 exec carrier's squash landing of the doc-hygiene plan): a reverse-replay rebase hit a shared-ledger conflict, the heredoc python union resolver aborted mid-block, and the newline-separated staging that followed committed replayed history carrying conflict markers into the lessons tail; the marker grep over the replay caught it post-commit, and because the base branch's landed commits are immutable the repair was a corrective commit (`cb885ba9a`) rather than an amend, so the guard arm applies to replayed landing history too: run the marker scan before the replay's staging step, not only after. Fifth witness 2026-10-28 (playbook repo, an execution run's pre-landing rebase): the conflict markers landed inside Python module docstrings, where they parse as string content, so an ast.parse check over the resolved file passed while the markers stood; the marker grep is the only check in the family that survives this shape, and it was the step skipped when the resolver errored mid-run and the staging still ran. Sixth witness 2026-10-30 (playbook repo, an execution run's pre-landing rebase after two earlier same-run failures): an earlier resolver script that died mid-assert had already been followed by unconditional `git add && rebase --continue`, committing markers twice before the abort; the rebuilt resolver gated on its own postconditions - assert exactly one marker set per conflict, assert zero markers remaining BEFORE staging, write the resolved file only after all assertions - and the retry then ran clean, so the durable shape is a resolver that asserts-before-staging inside itself, not a resolver plus a separately-remembered staging gate. Seventh witness 2026-11-01 (playbook repo, the 10:49 author carrier's close-as-covered commit): a heredoc python edit asserted an incidental vocabulary item that belonged to the sibling backlog row rather than the log entry, the assert fired as designed, and the newline-separated `git rm` that followed still staged the row deletion for a commit the runner then refused; the staged deletion had to be restored before the retry. The entry-scoped-assertion arm applies with a sharper edge here: the assert that fired was correct to fire, so the family's fix is not only assertion content but CHAIN SHAPE - the compound `cmd1 && cmd2 \` written across a heredoc-consuming command makes the following lines part of the same logical command in some shells, so the heredoc body's exit never gates them; a heredoc-consuming command stands alone as its own statement, and the next statement re-checks its exit. Eighth witness, same turn and same shape at the parse level: writing the continuation `&& \` on the heredoc opener's line made the shell read the body's first lines as commands (`command not found: import`) while the edit still ran - the parse split and the exit gate split are the same defect seen from both ends. Ninth witness 2026-11-28 (playbook repo, the run-placement landing rebase): a union resolver's assert-before-staging guard counted `=======` and `<<<<<<<` as whole-file substrings and false-failed on the lessons corpus, whose own lesson bodies legitimately contain divider-shaped rules and heredoc examples from git lessons; the assert refused to write the correct resolution, so the false positive cost three fix iterations before the granularity was corrected - a marker-absence assert is line-scoped (whole-line equality or a startswith prefix on the marker line), never a substring count, because mixed-content corpora carry marker-shaped sequences inside content.

**See also:** #183 (verify scripted structural edits), #43 (worktree cwd resets between shell calls), and the conflict-content discipline in `agents/skills/execute-plan/worktree-first.md` (union of intents, then re-verify both sides present).

## 191. Fresh-mtime Residue Blocks Are Discharged by Blob Verification Against the Pre-tip Tree, Never by mtime Trust

**Rule:** when the post-landing reconcile or a staging gate names a `fresh-mtime` residue block on a primary-checkout path, classify the residue by content, not modification time: compare the index blob and the worktree blob against the pre-landing parent tree (`git rev-parse <pre-tip>:<path>` against `git ls-files -s` and `git hash-object`); when both are byte-identical to the parent the residue is dead and a targeted `git restore --staged [--worktree] -- <path>` fast-forwards it to HEAD; when a path's worktree blob differs from both the parent and HEAD the path is live dirt, so restore the index only and leave the worktree bytes alone.

**Principle:** Family A (verify scripted structural edits before acting; the block is a heuristic discriminator, not a verdict).

**Trigger:** a done closeout or landing whose `post-landing-staging` gate refuses on primary residue, or a `reconcile_post_landing` receipt whose block rows name `fresh-mtime`.

**Why:** witnessed twice in one session (2026-10-23, playbook repo): a peer landing (1763c1601) had left the primary index and worktree on two paths at the pre-landing parent bytes (its reconcile never completed), which blocked this session's done commit until the blobs were proven equal to the pre-tip tree and the gate's escape applied; the same discriminator then blocked this session's own landing on three paths whose blobs were provably the pre-landing parent, each fast-forwarded after verification. The fresh mtimes came from the reconciler's own earlier sync passes, not from any live writer. Re-witnessed 2026-11-07 (playbook repo, an authoring landing): the landing session set a peer's live unstaged log entry aside for the swap and re-applied it afterward, so its own rewrite minted the fresh-mtime block on the rolling log; the index sat at the pre-landing parent while the worktree held new bytes, and the live-dirt branch of this rule (restore the index only, keep the peer's worktree bytes) cleared it under the done lock.

**See also:** #43 (worktree cwd resets between shell calls), #183 (verify scripted structural edits), the post-landing reconciliation implementation in `agents/skills/execute-plan/worktree-first.md`.

## 193. A Lock Status Read Resolves Its Repository by cwd

**Principle:** Family A (state facts are re-derived from the repository at the point of action, never carried from conversation).

**Trigger:** checking whether a per-checkout lock (a done lock, a merge lock) is held while the hold lives in an ad-hoc worktree of the same repository.

**Rule:** a lock helper whose status mode keys the repository from the shell's working directory reports on that checkout's lock root only; the primary checkout and its worktrees carry independent lock roots, so a status read from the primary answers "free" while the worktree's hold stands. Run the status read from the checkout whose hold the question is about (or resolve the lock root path explicitly) before any conclusion or follow-up action gates on the answer; a "free" that contradicts a recorded hold is resolved by re-reading from the hold's own checkout, never by treating it as license to re-acquire.

**Why:** witnessed 2026-10-23 (playbook repo): a paused run's intentionally held done lock read "free" from the primary checkout and "held" with the recorded token from the execution worktree, same repository, minutes apart; the release path then ran through the recorded exports as planned.

**See also:** #35 (lock exports die at the tool-call boundary; the hold record is the recovery source).

## 194. A Resume Recipe Pins Immutable Anchors Only

**Principle:** Family A (state facts are re-derived from the repository at the point of action, never carried from conversation).

**Trigger:** authoring a pause-handoff contract (a resume recipe, a checkpoint manifest) that a later session, often a different carrier, executes after an uncontrolled gap.

**Rule:** a resume recipe may pin what cannot move while paused: the worktree path, the run branch name, the checkpoint sha of the run's own branch, digests of owned files, and lock tokens and exports recorded at pause time. It must not pin what peers move during the gap: the base branch's tip, the merge-base, or gate operands derived from them. For those, the recipe instructs re-derivation at resume time (for example: pre-landing gates run over the fresh merge-base of the run branch and the base branch, not over a pinned landing base) and names the sanctioned remedy when re-derivation diverges (the pre-lock rebase in the execution worktree). A recipe-pinned base sha that a peer has passed becomes a stale operand that refuses the landing or audits the wrong range.

**Why:** witnessed 2026-10-23 (playbook repo): a paused run's resume recipe pinned the pre-pause base tip as both the landing base and the pre-landing gates' base; peers landed on the base branch during the pause, the landing probe refused the stale base, and the executing session re-derived the fresh merge-base from disk, rebased pre-lock over disjoint deltas, and ran the pre-landing gates over the re-derived base before landing.

**See also:** #128 (rebase discipline past a diverged fork), #129 (the executor-side re-derivation duty this recipe-authoring rule complements).

## 195. Twice-Refused Edits on a Shared Index Become One Atomic Line Rewrite

**Principle:** Family A (a repeated staleness refusal under concurrent writers is a race signal; switch mechanism, do not retry the loop).

**Trigger:** editing a shared, concurrently appended index file (the user-level memory index) while peer maintenance sessions are landing their own entries, and the editor refuses twice in a row with a modified-since-read staleness error.

**Rule:** after the second consecutive staleness refusal on the same file, stop the read-then-edit loop and perform one single-process read-modify-write that matches only the target entry keys, replaces those lines, and writes the file back whole; then verify the lines landed with a fresh grep. Never write from the stale read's full content, never reorder or drop sibling entries (the append-first convention still governs), and never delete an entry to make an edit apply.

**Why:** witnessed 2026-10-23 (playbook repo, learn turn): a peer session appended index entries between each read and edit, so two consecutive edits failed modified-since-read; one python read-modify-write of exactly the two target index lines landed cleanly and a follow-up grep verified both, while the peer's concurrent append survived untouched.

**See also:** #134 (own-edit commit check: never stage hunks this session did not write), #194 (the same family: re-derive shared mutable state at the point of action).

## 197. Stranded Tracked Dirt on a Ledger-Class File Can Be a Row-Dropping Rewrite, Not an Append

**Principle:** Family A (pre-existing working-tree dirt inherited by a new session is unverified peer output; audit before landing, do not attribute blind).

**Trigger:** picking up stranded tracked dirt (a modified ledger, index, or registry file left by a prior session) and preparing to commit it as an attribution landing.

**Rule:** before committing stranded dirt on an append-surface file, run a whitespace-insensitive diff (`git diff -w`) and re-derive that no pre-existing row or entry was removed or replaced by the rewrite; a stale-snapshot whole-file write both adds the peer's row and silently drops rows another writer landed after the snapshot. Split the landing: the stranded append lands as one commit, any dropped rows are restored from the parent commit as a second commit, and both receipts are recorded.

**Why:** witnessed 2026-10-23 (playbook repo): the working-tree `gate_liveness_ledger.json` dirt looked like one appended incident row; the whitespace-insensitive audit showed the rewrite had also deleted the dead-run recovery pre-registration change row from HEAD, so the attribution commit landed the append (8a131767f) and a second commit restored the dropped row (8f967b726) - exactly the clobber shape an open PLAN-PROMPTS entry had witnessed hours earlier.

**See also:** #134 (own-edit commit check: never stage hunks this session did not write without auditing them), #195 (twice-refused shared-index edits become one atomic rewrite).

## 200. Re-Derive Lane Liveness and Mirror Untracked Records Before a Worktree Teardown

**Principle:** Family A (state facts are re-derived from the repository at the point of action, never carried from conversation).

**Trigger:** an operator ask to remove a leftover authoring or execution branch and worktree, or any teardown justified by a merged-ness check.

**Rule:** before removal, re-derive liveness from the repository, not from git topology: under squash landing an authoring branch never advances, so an ancestor-of-main branch can be a live reserved surface and a non-ancestral branch can hold the only copy of certified work. Probe the open backlog rows and rolling-log entries citing the branch's plan slug, and check for a fresh authoring claim; inventory the worktree's gitignored homes (reviews home, authoring claims) for unlanded records and mirror them to the primary checkout; land unique durable artifacts (a plan file lands verbatim with the frozen-entry prune rider) before deleting. Removal then follows on a clean, re-derived-dead lane.

**Why:** witnessed 2026-10-23 (playbook repo, operator-directed cleanup): a fully-merged-looking branch was the reserved surface of a still-open high-priority plan, and a sibling non-ancestral branch held a five-round-certified plan plus its untracked review series; both were recoverable only because the teardown ran the probes and mirrors first, and the rescue landing is `88a718cf8`. Witnessed again 2026-11-03 (playbook repo, an authoring self-landing teardown), the removal gate's own ordering: `worktree_closeout_migrate.py gate-removal` is a pre-removal verification. It refuses on a missing target directory once the worktree is gone, and while the branch is checked out in the live worktree it rules "preserve the branch, delete only the worktree"; its branch-only accounting also needs `--migration-manifest` passed explicitly. Worktree removal therefore precedes branch deletion, and the post-removal branch deletion proceeds on the closeout's own authority rather than a re-run gate's blessing.

**See also:** #167 (mirror untracked run records before the closeout stages run), #46/#104 (landing-shape mechanics); the durability arm is owned by the plans skill's certification-time checkpoint duty in the authoring round-close (its origin row covered by the landing commit).

## 205. Validate an Earlier Round's Record Against Its Own Round-Close Bytes

**Principle:** Family A (precision-critical values are re-derived from disk at validation time: a record binds the plan bytes of its own round, so the validation target is those bytes, not the working tree).

**Trigger:** running the staging validator over a non-final round's record (r1, r2) after later folds changed the plan file, so the working-tree digest no longer matches that record's `source_digest`.

**Rule:** materialize the round's own bytes with `git show <round_close_commit>:<plan path>` into a scratch path and pass that path as `--source-plan`; take `round_close_commit` from the record's seal entry re-read from disk, never from a remembered sha. Rewriting an earlier record's digest to the current bytes falsifies that round's provenance, and validating it against the tree fails for a reason that is not a defect.

**Why:** witnessed 2026-10-23/24 (playbook repo, authoring run): two earlier-round records refused on `source_digest` against the folded working tree; the first retry used a remembered commit and still mismatched, while the re-read seal's close commit produced the recorded bytes and the validator passed with no record edit.

**See also:** #92 (the closure record's digest moves with the fold; this lesson covers the records that must not move), #185 (`round_close_commit` binds where the certified bytes landed).

## 210. Parallel Review Workers Never Mutate the Shared Working Tree

**Principle:** Family A (review evidence integrity: one reviewer's transient experiment must never surface as another reviewer's red).

**Trigger:** a review worker (execute-plan Step 1.2b intermediate pass or a Phase 3 lens) proving test discrimination by applying and reverting mutations to files in the run worktree while sibling workers run the same suite against the same bytes.

**Rule:** review workers treat the checked-out working tree as read-only for the whole pass, temporary apply-and-revert experiments included; a mutation or discrimination check that needs an edited file runs on a scratch copy of the repository (a plain copy or a separate worktree), never in the shared tree, and a worker that cannot obtain a scratch copy reasons about the mutation instead of applying it.

**Why:** witnessed 2026-10-24 (playbook repo, exec run, Task 1 intermediate review): the testing worker's four apply-and-revert mutation checks overlapped the correctness worker's suite runs in one worktree; the sibling observed a transient `OUTCOME: fail` with an output shape no settled version of the script could produce, and only mtime forensics plus a re-run on the settled bytes cleared it. The settled diff digest never changed; the red was pure overlap, and a less careful reviewer would have failed the pass.

**See also:** #204 (worker outputs are durable state; the same discipline on the evidence side), #90 (verify the tool contract before reading its exit code).

## 211. Verify an Applied Fix Against the Behavior It Names, End to End

**Principle:** Family A (a fold recorded as fixed is evidence only when the behavior it names is witnessed, not when the diff that claims it exists).

**Trigger:** a review fold fixes a display/parity defect by adding a config pin, flag, or guard to one stage of a multi-stage pipeline, and the surrounding fixtures exercise only the trivial name class the defect never touched.

**Rule:** before recording a fold as fixed, run the defect's own repro end-to-end against the changed surface and add the fixture that fails without the fix; when a review record or commit message asserts a fold, a later round (or the landing checklist) re-witnesses it in the diff before trusting the record.

**Why:** witnessed 2026-10-24 (playbook repo, exec run): an r1 fold added core.quotePath=false to the diff stage of a diff|check-ignore pipeline to fix octal-escaped warning paths, but check-ignore unquotes its stdin itself and re-quotes its own stdout, so the pin was a verified no-op and the octal form survived; the fix passed the whole suite because every fixture used ASCII names. The same pass's record listed another fold (fixture append-form) as applied with no diff witness; the next round's design lens caught both, one by end-to-end experiment and one by reading the diff against the record.

**See also:** #210 (review workers read-only; the same round's process discipline), #90 (read the tool contract, not the assumed pipeline semantics).

## 214. On Provider Dispatch Refusals, Probe Cheap, Then Go Sequential With Backoff

**Principle:** Family A (a heavyweight request's failure is not evidence about the path; discriminate before standing down or retrying blind).

**Trigger:** subagent dispatches fail with a provider network error ("Network connection failed for the provider request"), especially parallel heavyweight dispatches.

**Rule:** treat one refusal as a request-level outcome until discriminated: dispatch a trivial probe to the same path (a probe success proves the path is alive and the failure is size- or concurrency-specific, not an outage); fall back from parallel to sequential single dispatches with a backoff wait (order of a minute) between attempts; only after probe, backoff, and sequential retries all fail, take the in-session deciding-turn execution and record the refusals in the round's durable record. Never conclude a total outage from parallel heavyweight failures alone, and never re-dispatch the full panel in a tight loop.

**Why:** the dated witness narratives (2026-10-24 through 2026-10-27) moved to docs/history/lessons-narratives.md Lesson #214 (provider dispatch refusal witnesses). Kept arm statements: "Premature stand-down and blind parallel retry were both live failure modes; the probe was the one-command discriminator." "The backoff ladder is a bounded retry, not a guarantee: cap the sequential attempts (three or four) and take the in-session fallback rather than spending the lane's window on refusals." "when a retry is owed after a mid-run death, narrow the prompt's scope (name the exact regions, bound the tool calls) instead of re-sending the identical heavyweight body - the tight retry shrinks the per-request exposure window the failure rides."

**See also:** #213 (the deciding-turn fallback inherits the full step order), #77 (corroborate liveness before acting on a refusal; the same discrimination duty aimed at the provider).

## 230. Write the Pre-Restart Record and Execution Log Before the Long Run

**Principle:** Family A (a relaunched worker re-derives run state from disk records, never from the dead pass's lost context).

**Trigger:** a delegated execution worker with in-flight uncommitted work about to start a long, mostly silent validation span (a full test-suite run) that a worker death could interrupt.

**Rule:** before the long span, append a pre-restart record to the execution log: branch tip, in-flight dirty paths, and per-suite pass/fail state, each item checkable against disk (git status, a targeted rerun) so the next pass can verify it, adopt the in-flight diff wholesale, and skip re-derivation. Append a progress entry as each verification step completes, never only at pass end. Treat a long silent command as a death risk in itself: a run producing no output for longer than the worker runtime's inactivity window can kill the worker mid-validation, so prefer chunked or progress-emitting invocations, or at minimum make the span resumable before starting it.

**Why:** witnessed 2026-10-25 (playbook repo, exec run, Task 1): the first implement worker died inside a multi-minute full-suite run (inactivity cutoff) and the second on a provider network failure; the third pass resumed without loss because the pre-restart record had been written early and verified against disk, and the log carried each completed verification as it happened. Re-witnessed 2026-11-05 (exec run): the implement worker again died at the inactivity cutoff inside a serial suite run that takes tens of minutes, and the relaunch carried the same suite through the window by running it in the background and polling the log every few minutes (each poll being a liveness keep-alive); a post-death suite rerun that progresses only seconds of CPU time over many minutes is a stall, diagnosed from process CPU time rather than wall clock, and a kill-plus-retry cleared the stale fixture state.

**See also:** #204 (flush worker outputs before compaction risk; the same write-early discipline on the review side), #203 (relaunch a dead worker with reused fixtures instead of pausing the lane), #201 (keep the run's logs worktree-side, where the sweep cannot eat them).

## 231. Classify Concurrent-Run Suite Failures by the Alone Re-Run

**Principle:** Family A (a transient failure while sibling agents are active is a contention signal; the alone re-run is the classifier, not regression triage).

**Trigger:** a test suite fails with transient low-level errors in temporary fixtures (for example git init or scratch-repo setup) while sibling workers or review agents are active on the same machine.

**Rule:** before triaging the failures as regressions, re-run the failing suite alone with no concurrent agents. Alone-clean plus dirty-under-concurrency is the contention verdict: record it as contention and spend no regression triage on it. Read-only siblings do not exempt a run: agents that never touch the shared tree can still contend at the machine level (concurrent temp-repo git operations), so keeping review workers read-only does not make concurrent suite runs contention-free.

**Why:** witnessed 2026-10-25 (playbook repo, exec run, Task 1): a combined two-suite validation run concurrent with two read-only review agents produced fifteen transient git init failures in temp fixtures; the failing suite re-ran alone clean, so the failures were contention, not regressions, and no triage of the code under test was spent on them.

**See also:** #210 (review workers never mutate the shared working tree; this is the residual contention shape that discipline does not remove), #195 (a repeated refusal under concurrent writers is a race signal; switch mechanism, not retry).

## 233. A Detached Worktree Is Removed on a Liveness Conjunction

**Principle:** Family A (state facts are re-derived from the repository at the point of action); detachment is a HEAD state, not an activity state.

**Trigger:** a cleanup decision over detached-HEAD worktrees (peer scratch checkouts, pins or tool-home worktrees) that look maximally dead: clean, branchless, and sitting at an ancestor of the default branch.

**Rule:** removal safety is a three-conjunct test, and detachment is none of them. (1) Clean: `git status --short` is empty. (2) Zero-loss: the detached commit is an ancestor of the default branch (`git merge-base --is-ancestor HEAD <default>`), so removal strands no commit. (3) Liveness: a linked worktree's `.git` file (a file, per #39) carries the creation mtime. A HEAD commit dated at or after that mtime is the re-point witness: a worktree created or re-pointed inside the active window is live peer work and stays, however dead the topology makes it look. Detached means only that no branch pins the checkout. A worktree showing no re-point across the peer-activity horizon graduates to `git worktree remove`, which carries none of the branch reconciliation #79 owns.

**Why:** witnessed 2026-10-25 (playbook repo): an operator removal question over two detached worktrees, both clean and ancestral; the `.git` mtimes (18:02, 19:27) and detached commits (19:01, 19:27) showed one re-pointed after creation and one created minutes before the decision, so "detached therefore abandoned" was wrong for both.

**See also:** #200 (branch-bearing lane teardown re-derives liveness from probes and mirrors, not topology), #229 (owner attribution through the session store when one exists), #39 (the link file the mtime witness reads), #79 (tracked-file reconciliation before worktree removal).

## 236. Digest-Verify Tool-Written Bytes in the Staging Shell Before the Commit

**Principle:** Family A (precision-critical values are re-derived at the moment of use: the bytes a commit will carry are digested by the staging shell itself, never trusted from the writing tool's success report).

**Trigger:** an agent-tool file edit (plan body, disposition section, lesson) followed in the same turn by a shell `git mv`/`git add`/`git commit` of that same path.

**Rule:** before staging, re-read the edited file inside the committing shell and compare its sha256 against the expected bytes (the receipt or pre-computed digest); on a mismatch, or on a pure-rename diff (`R100`) where an edit was expected, stop and re-stage from the verified bytes. Never diagnose staged content from the writing tool's success message.

**Why:** witnessed 2026-10-26 (playbook repo, execute-plan Phase 4 archive pass): the editor reported the disposition section written, but the same turn's `git mv` staged pre-edit bytes and the archive commit landed as a 100% rename without the fold; the amend re-staged the real bytes. The same session saw `ls` report a populated directory as empty minutes before listing it in full, so the stale view is real, not hypothetical. Re-witnessed 2026-12-01 (playbook repo, execution archive pass): content edits applied before `git mv` staged the rename at the pre-edit blob and the riders commit carried a pure rename without the flip; the working-tree file held the edits, so a working-tree grep verified nothing - the committed-blob read (`git show HEAD:<path>`) is the check that exposes the loss, and a follow-up commit re-staged the content past the rename. Re-witnessed 2026-12-06 (playbook repo, answer-flow recording): the same turn's `git mv` staged the rename from the index blob while the edit tool's write sat unstaged; this time the pure-rename diffstat caught it before landing.

**See also:** #108 (an evidence digest comes from the bytes on disk), #43 (per-call shell resets mask which checkout staged a write).

## 249. A Compare-and-Swap Squash Landing Can Leave the Primary Checkout's Index and Worktree Holding Stale Pre-Landing Bytes

**Principle:** Family A (state re-derivation at validation time: a ref-move landing advances the branch pointer only; every index and working-tree surface in the primary checkout is stale until a restore pass proves otherwise).

**Trigger:** a worktree-complete squash landing (the compare-and-swap ref update) just landed through the landing helper, and the primary checkout's status is about to be read to report cleanliness, to stage follow-up work, or to attribute dirt.

**Rule:** after every compare-and-swap squash landing, read `git status --porcelain` in the primary checkout before any staging, commit, or cleanliness claim; a staged or unstaged modification whose diff against HEAD is exactly the reverse of the just-landed change (the landed paths' pre-landing bytes) is the landing's stale-bytes phantom, not peer dirt: restore the named paths from HEAD after verifying the diff names nothing the landing did not touch, and never revert or re-land from the phantom. A phantom whose diff names paths the landing did not touch is peer state: touch nothing and report it.

**Why:** witnessed twice in this repo. 2026-10-22 (exec carrier closeout, state-file note): the primary index held a phantom after a landing, refreshed after exact parent-tree verification. 2026-10-26 (interactive exec mandate): after a three-commit branch squashed to one landing commit, the primary's index and working tree for the rolling prompt log held the pre-landing bytes (the newest prune receipt line missing), presenting as a staged modification whose diff removed exactly that line, while the landing's reconcile pass restore count had not covered the path; restoring from HEAD re-anchored the file with only the landed line added, and the final status ran clean. Third witness 2026-11-01 (two-pick exec carrier, both picks' landings): the shape hit three times in one session, pre-edit lesson bytes staged after the first landing, pre-edit skill-text bytes after the second, and a registry-row deletion presenting as staged after a reconcile pass that had already run; each cleared with a `git status --porcelain --untracked-files=no` read plus a restore from HEAD, and the run's final status was clean. One landing can seed several phantoms, and a phantom can reappear after an earlier reconcile pass, so the status read belongs after EVERY landing, not once per run.

**See also:** #100 (a ref-only landing into a peer-held checkout leaves reversal-shaped staged residue: the peer-held variant of reversal-shaped bytes), #89 (a value quoted from conversation context is not evidence).

## 250. Re-Derive Queue Coverage From Disk at Pick Time Under Parallel Lanes

**Principle:** Family A (state re-derivation at validation time: an observation made when work was selected is not the state at the moment work starts).

**Trigger:** any session about to start work on a queued item (a rolling-log entry, a backlog row, a plan) in a repository where parallel sessions dispatch from the same queue, after the session's own snapshot of the queue was taken earlier (at session start or an earlier survey).

**Rule:** immediately before starting work on the item, re-derive its coverage state from disk with fresh commands: the item still present and unfrozen in its log, no landing receipt for its origins in the default branch's history, no peer worktree, branch, or claim holding the item, and no live sibling run recorded against it. A peer-completed item is reported and skipped, never re-executed; a peer-in-flight item is stood down with the peer's commit or worktree named, never raced; and when the session already built partial work, the stand-down records the supersession (the surviving implementation identified) before its own worktree and branch are removed.

**Why:** the dated witness narratives (2026-10-26 through 2026-11-16) moved to docs/history/lessons-narratives.md Lesson #250 (pick-time race witnesses). Kept arm statements: "The freeze marks and landing receipts exist as the disk-truth instruments; the cost lands entirely in sessions that skip the pick-time read." "the survey must precede the first edit, not precede the landing"; "The window this witness adds is between the pick-time read and the landing: the probe has a second boundary, a freshness recheck of the default branch's tip and the item's log section immediately before the panel (or the next mutating boundary after the build), and the productive half of the shape stands: when the race surfaces mid-run, the served arms are verified from disk and the session finishes only the uncovered remainder instead of discarding everything."

**See also:** #89 (re-run the origin's own probe before authoring its fix; the verification-at-action-time family), #249 (a CAS squash landing leaves the primary checkout stale; the same family at the landing boundary), #100 (a ref-only landing into a peer-held checkout; the peer-held variant).

## 251. A Mid-Turn Interrupt Cancels In-Flight Sub-Agent Launches

**Principle:** Family A (state re-derivation at validation time: after an interrupt, the fan-out's true state is what already returned, never what was launched).

**Trigger:** a parallel worker fan-out (a review panel, lens workers, helper agents) with launches still in flight when a new operator message interrupts the turn.

**Rule:** treat a cancelled launch as recoverable, never as a failed review: triage the surviving workers' returned output first and land the folds it ordered, then relaunch the cancelled worker one-for-one with the original prompt over the post-fold bytes, and record the relaunch in the panel row. Sequence deliberately: a fold landing while a worker still reads the diff shifts its line numbers, so the replacement launch should read the final bytes and its run becomes the record's review instead of a stale-byte pass.

**Why:** witnessed 2026-10-26 (playbook repo, ad-hoc exec run): the operator's stop-after-current-pick message arrived mid-panel and cancelled one of two parallel workers before it returned; the other worker's findings were triaged and folded first, the cancelled worker was relaunched over the folded head, and its run anchored the landing record.

**See also:** #250 (re-derive from disk at pick time; the same family under parallel lanes).

## 253. Re-Derive a Stale Classification at the Emission Point

**Principle:** Family A (state re-derivation at validation time: a classification is only as fresh as the point that emits it).

**Trigger:** a multi-step ceremony with an early check-then-act split whose later steps (a child commit, a rider append, a peer landing) can create or change the state the early check classified.

**Rule:** when an early classification gates an action, re-derive it fresh at every later point that emits user-visible output or a durable record, and word a late emission's duty clause for what the later position can actually know: the lock state, the marking outcome, and the ledger content may all have moved since the early check. An early check's duty wording repeated verbatim at a late emission point is a lie about the resumed state.

**Why:** witnessed 2026-10-26 (playbook repo, the finalize honesty landing's panel): the guard-firing child commit could create the ledger's first line after the marking decision, leaving the manifest complete while the summary said squash-pending with no deferral line; the fold re-derived the classification at the summary block and worded the late line's duty "the complete marking above predates this ledger line".

**See also:** #247 (rc 0 is not a landing witness), #252 (the landed classification's two arms).

## 272. Re-Derive a Cold-Start Premise From the Primary Checkout's Live Filesystem

**Principle:** Family A (state re-derivation at validation time: a dispatch premise is another actor's read, and a gitignored state home is invisible to any read keyed on the tracked tree).

**Trigger:** a dispatch payload or consult read asserts a task's state record is missing (a cold start) for a lane whose records live under a gitignored state home, before any action on that premise.

**Rule:** before acting on a cold-start premise, re-derive the record's existence at the task's `state_file` override (or default path) in the primary checkout's live filesystem with a direct probe; a gitignored home makes every record there invisible to a tracked-tree or worktree-side read, which manufactures a cold start whose sanctioned shape (seeding the authorization digest, re-stamping next_due) overwrites a verified record. A cross-check mismatch between the premise and disk stops the run with no sweep and no record write, and the mismatch is reported for the consult-side fix; the payload's own assertion is never the evidence.

**Why:** witnessed 2026-10-27 (playbook repo): the scheduler turn's registry consult recorded "4 registry records cold-missing" and dispatched the re-triage lane as a cold start, while two of the four records existed at their `state_file` overrides under the gitignored `.ai-playbook/friction-audit/` (next_due 2026-11-02 and 2026-11-09); the dispatched child's disk re-derivation caught the mismatch and stopped the run before the record-destroying write shape.

**See also:** #263 (precheck the session's primitives before planning a duty leg: the same before-the-leg precheck family), #172 (a gitignored directory can hold tracked files).

## 274. Never Pattern-Complete a Truncated Sha; Rev-Parse the Full Value at the Point of Use

**Principle:** Family A (state re-derivation: a full object name recalled from conversation context is a plausible-hex fabrication risk, and the tail of a sha is exactly the part memory and transcripts render unreliably).

**Trigger:** any precision step that takes a full sha as an argument (a landing helper's expected tip, a record sidecar's last-fix-commit field, a receipt's digest), when the value at hand is a short prefix seen earlier in the session.

**Rule:** the repo's standing precision rule (re-derive every digest, path, flag, or identifier from disk before a precision-critical step) applies here with a specific mechanism: a truncated sha must never be pattern-completed to full length from recall, because a plausible wrong tail passes every eyeball check and fails only at the consumer. Run `git rev-parse` (or the object form the consumer wants) immediately before the primitive call and paste its output; when a consumer refuses an expected value as unresolvable or mismatched, treat the refusal as the detection working, re-derive, and retry - never re-type the value by hand.

**Why:** witnessed three times in one session 2026-10-27 (playbook repo, exec-mode max-2 run): a review-record sidecar's last-fix-commit field, the same field in the record's Metadata block, and a landing call's expected-tip were each hand-completed from a prefix, and each was caught by its consumer (a staging-validator mismatch twice, the landing helper's unresolvable-tip refusal once, under a held merge lock); each fresh re-derivation produced a different tail than the fabricated one.

**See also:** #82 (ceremony-cited records carry the full digest re-derived from disk), #265 (reconciliation declared values derive from the live artifact, never from prose).

## 275. Re-Pin an Exact Catalog Pin From the On-Disk Union Under Parallel Sessions

**Principle:** Family A (state re-derivation: a pinned enumeration is a read of a shared surface that parallel sessions extend, so a pin failure under concurrency is a stale-read signal, never proof of which catalog is right).

**Trigger:** adding a member to a catalog whose exact-enumeration pin lives in the test suite (a helper's subcommand list, a CLI verb set, an exported-name list) while other sessions land additions to the same surface, and the suite run fails on the pinned list.

**Rule:** re-pin from the catalog as it exists on disk at fix time - the union of your addition and every peer addition already landed beside it - never from your own intended set; resolving the failure by dropping a peer's concurrent member breaks the peer's lane and the next suite run. Keep the pin exact rather than loosening it to containment: the exact enumeration is the mechanism that surfaces undeclared additions, so the fix for a concurrency failure is a fresh read, not a weaker assertion.

**Why:** witnessed 2026-10-27 (playbook repo, exec-mode ad-hoc run): adding a subcommand to scripts/worktree_closeout_migrate.py failed the suite's HelpCatalogTest exact command-list pin; a parallel session had landed its own boundary-mirror subcommand the same day, so the honest re-pin was the union catalog (both additions), and a re-pin to the first session's list alone would have silently deleted the peer's member from the pin.

**See also:** #66 (re-survey the filing destination at write time while a peer closeout is in flight), #163 (re-pin certified homes after a tip move).

## 281. An In-Round Fix Re-Binds the Certification Seal's Start Anchor

**Principle:** Family A (precision-critical anchors: a seal binds the bytes its round certifies, so the start anchor moves with the bytes).

**Trigger:** an authoring certification round folds a disclosed fix mid-round, and the readiness gate then refuses the record pair as a bare rewrite.

**Rule:** re-anchor the in-progress seal round's `round_start_commit` and `round_start_digest` to the fixed bytes and add a disclosure note naming the fold. The refusal fires because the seal's start digest no longer equals the staged record's source digest; the corrections arm it names is scoped to post-certification rewrites, so an in-round disclosed fix answers the refusal by re-anchoring, not by opening a corrections row.

**Why:** witnessed 2026-10-28 (playbook repo, plan-review r2): a mid-round Low fold changed the plan bytes after the seal was drafted; re-anchoring the seal to the fix commit with a disclosure note cleared readiness.

**See also:** #185 (close anchors bind where the certified bytes landed), #205 (an earlier round validates against its own bytes), #32 (the machine-resolvable seal shape).

## 282. A Date Dispute May Be an Author-Committer Field Mismatch

**Principle:** Family A (precision-critical values re-derived from disk: a commit carries an author date and a committer date, and a citation must say which field it means).

**Trigger:** two review records, or a record and a plan text, cite different dates for the same change and one side is about to be discarded as a mismatch.

**Rule:** print both fields (`git log --date=iso --format='%h %ad %cd'`) and match each side's date to its field before discarding a finding or editing text; when writing a landing or drift date into a record, name the field.

**Why:** witnessed 2026-10-28 (playbook repo, plan-review r2): two workers disputed a drift date by days; the two git date fields showed each worker right about a different field, the plan text was correct, and the finding was discarded only after the field check.

**See also:** #274 (derive the value at the point of use, never from memory).

## 294. A Staging Record Writes All Four Severity Groups Even When Empty

**Principle:** Family A (make the contract machine-checkable: the record grammar is the validator's contract, and a soft exit code is not a clean record). **Shape trigger:** synthesizing a review-staging record for a round whose findings do not reach every severity tier.

**Rule:** a review-staging Markdown record carries the Critical, High, Medium, and Low group headings in every round, writing "None." under a group with no findings; the validator refuses a record missing any group, and preflight (soft mode) prints that refusal while still exiting 0, so a soft-mode pass is not evidence the record structure is complete - read the error lines, not the exit code.

**Why:** witnessed 2026-10-29 (playbook repo): a certifying round with no Medium findings omitted the Medium group; the preflight printed the missing-groups error beside the expected stale-digest error and exited 0, and the gap surfaced only because the run read the error lines.

## 307. A Stash Pop on a Shared Multi-Session Checkout Must Name Its Entry
**Principle:** Family A (verify the operand before consuming shared state: `git stash pop` without an argument takes `stash@{0}`, which in a checkout other sessions share may be a deliberately preserved foreign stash, not this session's entry). **Shape trigger:** any `git stash` cycle in a checkout where peer sessions park staged dirt as labeled stashes.

**Rule:** never pop a stash by position alone. Create stashes with a message naming the run, and pop by that resolved ref (`git stash pop stash@{n}` after confirming `git stash list` shows the labeled entry at that position); before popping, `git stash show --stat` the entry and refuse to apply a message this session did not write. A pop that conflicts kept the source entry in this session's witness, which is the only reason the preserved foreign dirt survived the accident; a clean apply would have silently consumed it.

**Why:** witnessed 2026-10-30 (playbook repo): a run-branch rebase used `git stash -q` on a clean tree (a no-op that creates nothing) followed by `git stash pop -q`, which applied `stash@{0}` - a peer session's labeled preservation of a pre-landing freeze blob - into the run worktree as an unresolved conflict, and only the conflict kept the entry in the stash list. The worktree was reset hard and the peer entry left untouched; the branch itself was unaffected because the run's real changes were already committed.

**See also:** #305 (digest verification binds to the invoking checkout; the same shared-checkout discipline at the digest layer).

## 311. An Edit Anchor from a Rendered Read Is Not Disk Truth; Re-Derive from Raw Bytes on First Mismatch

**Principle:** Family A (state re-derivation: a rendering or transfer layer between the agent and the file can disagree with on-disk bytes, so an edit anchor built from a rendered read is a hypothesis, not evidence).

**Rule:** when a precise text-replacement anchor (or a copied pin literal) taken from a rendered file read fails to match the target file, stop re-trying near-identical anchors and re-derive every anchor from raw disk bytes (`cat -et` or equivalent byte-exact output) in the same pass; then re-run the precision-critical capture from raw output, never from the rendered view. Do not assume the file drifted or the tool is broken until the byte-level view is compared.

**Why:** witnessed 2026-10-29 (playbook repo, baseline-repair execution Task 1): the first Edit of a pinned stderr literal failed because the Read render of the pin region disagreed with the source's real line layout; re-deriving the anchor with `cat -et` resolved it immediately, and the same discipline was then applied to every byte-exact capture in the task. A rendered view silently reflowing or re-rendering byte-sensitive regions is exactly where a near-miss anchor would otherwise land as a corrupted pin.

**See also:** lesson 6-style peer-safety rules; the resolve-at-use digest rule (re-derive at the moment of use, never from carried context).

## 312. A Witness Citing a Living Record Path Dies When the Record Moves; Sweep Citations in the Same Change That Deletes the Path

**Principle:** Family A (dangling cross-reference: any durable record that cites another record by living path breaks silently when the cited path is fold-deleted, archived, or renamed).

**Rule:** any change that fold-deletes or archives a record (backlog row, plan, review record) sweeps the guard inventories that cite living paths - the machinery registry's witness refs foremost - and re-points each citation to the record's durable home before the deleting change lands, using the repo's citation precedence (the covering plan's `docs/history/plans/completed/` twin; a `docs/history/backlog/completed/` twin is legacy state and never a citation home). A baseline-repair run that meets a stale witness re-points it to the verified durable home only after confirming the twin's absence/presence (`git ls-tree` plus content head, never exit code alone).

**Why:** witnessed 2026-10-30 (playbook repo, baseline-repair execution Task 3): the machinery registry's `protocol:primary-log-ref-precondition` witness still cited the living backlog origin after peer landings fold-deleted the row and archived the covering plan, turning the check red as baseline drift; re-pointing required verifying the origin's `backlog/completed/` twin did NOT exist (a flawed `git ls-tree` probe exits 0 regardless of match) before selecting the covering plan's `plans/completed/` twin. The re-point was one of 25 standing-drift rows, none an actual defect. Re-witnessed 2026-11-13: the completion pass that archived the stop-gaps plan and deleted its origin rows repaired two stale refs in the same landing yet left its own Task-4 duty row's witness (`duty:carrier-liveness-missed-fire`) citing the deleted origin path, standing red from the 11:06 survey catch to at least 02:00 the next night - the sweep must include registry rows the same landing created, whose re-point duty sits in the registry note's own prose.

**See also:** lesson 311 (re-derive byte evidence from disk, not from tool exit codes); the backlog covered-row citation precedence in AGENTS.md's Commit & Pull Request Guidelines.

## 313. A Receipt Runner Must Capture the Test Process's Exit Status, Not a Pipeline Tail's

**Principle:** Family A (state re-derivation: an rc recorded through a pipeline reflects the last pipeline stage, not the command whose result the receipt certifies).

**Rule:** a suite-inventory or receipt runner captures each command's exit status directly (`cmd > out.log 2>&1; rc=$?`), never through `| tail`/`| tee` whose exit status masks the child's; and before writing a green row it asserts the embedded output actually carries a passing summary (`OK` / `N passed`), refusing to emit `rc=0` over a contradictory body. The passing-summary assertion greps the FULL captured output, never just its tail (unittest's stderr `OK` block can flush before buffered stdout, so a tail-only grep under-audits and certifies an rc=0 row whose passing summary sits earlier in the capture), and the receipt records a per-row summary-witness (the matched passing-summary line) beside the rc so each row's green state is re-derivable from the receipt alone. A receipt whose rc column contradicts any embedded output tail invalidates every rc row in that receipt.

**Why:** witnessed 2026-10-30 (playbook repo, baseline-repair Phase 2): the full-inventory receipt recorded `rc=0` for a suite whose own embedded output two lines below read `FAILED (failures=1)` - the runner captured the pipeline tail's exit status - so a pre-existing red family (a stale done-skill anchor pin) was certified green and the review panel caught it, not the gate that exists to catch it.

**See also:** lesson 311 (re-derive evidence from raw bytes, not rendered views); docs/history/plans/completed/2026-10-30-machinery-witness-ref-validation.md (the machinery witness-ref validation plan, that origin row's durable home).

## 314. Manual Drains of Record-Backed Scratch Need Terminal Proof and Shape-Matched Vetoes

**Principle:** Family A (deletion safety: scratch files in a record-backed directory stay evidence until their producing record proves them consumable; recency alone proves nothing, and a veto that does not match the corpus's citation grammar passes cited files).

**Rule:** when manually draining a scratch directory whose files belong to run records, delete a file only after every applicable arm passes: (1) terminal-state proof from the producing record family, not mtime (a run-id group is consumable when any record in the group carries its terminal marker); (2) a recency gate (nothing newer than the chosen window is deletable, whatever its record says); (3) a reference veto over the durable corpora run with a tree search tool over a fixed-string candidate list, plus a prefix-form pass, because records cite files by glob-shaped prefixes (`name-<timestamp>-*`) that a literal full-path veto never matches; (4) a destination-resolution pass over the open closeout-record family: for every candidate path, also check whether an open run's closeout migration manifest (the recorded `closeout-migration.json` family beside the run records, and the run-ID `worktree-migrate-baseline-<id>-manifest.json` migrate-shape twins under the done-session record home) names that path as a verified destination of a run whose gate-removal has not completed, and retain the path until the owning run's gate passes (or mark the dead rows unverified in the manifest, with the drain's own sealed manifest as the marking witness), because terminal run ids prove the producing run's own files consumable, never the destinations a still-open closeout record claims. Extract embedded record ids with a mid-name match (`-<id-hex>` anywhere after the family prefix), never a stem-anchored one: per-worktree file variants (`name-...-<id>.wt-<slug>.txt`) silently fall into the id-less bucket otherwise. Seal the deletion list first (path, sha256, size, reason) into the record home the directory already owns, and keep one witness file per prefix any open record cites.

**Why:** witnessed 2026-10-30 (playbook repo, the operator-directed docs/tmp drain): the first veto pass (literal candidate paths over durable corpora) reported zero citations while open backlog rows cited three manifest witnesses by glob prefix, and only a follow-up prefix pass caught them before deletion; a stem-anchored id regex misclassified several hundred wt-variant files as id-less; and an in-process read of the whole reviews corpus hung past a tool timeout where the same corpus through the tree search completed in seconds. The destination gap is witnessed the same day from the consumer side (lesson 315): a drain whose terminal-run proof showed the producing run's ids consumable deleted gate-report destinations a parked run's migration manifest still carried as verified rows, stranding the closeout until a hand-run marking recovery.

**See also:** lesson 315 (the consumer-side recovery this destination-resolution arm prevents); lesson 312 (a witness citing a living record path dies when the record moves); lesson 311 (re-derive from raw bytes).

## 315. A Stale Closeout Manifest Blocks Teardown Until Its Dead Rows Are Marked, Not Deleted

**Principle:** Family A (deletion safety, consumer side: a recovery agent inheriting a record whose recorded destinations another sweep removed must repair the record in place with a dated witness, never delete rows or force the gate).

**Rule:** when a closeout gate refuses teardown because verified migration-manifest rows name destinations that no longer exist under the target, recover in this order: (1) prove the missing destinations belong to no live consumer: no live execution claim, no registered worktree, and zero citations of the producing run's ids in durable corpora and memory surfaces; (2) mark each dead row unverified with a dated note naming the removing sweep and the proof, in EVERY section the gate consults (both the migrated and the renamed/replaced sections; the per-worktree variant destinations live in the renamed section, so a fix that touches only the migrated section fails a second gate run); (3) re-run the gate unchanged. Never delete manifest rows (the manifest is an append-log), never edit the gate, never force worktree or branch removal before the gate passes; once the gate passes, delete the branch only at the exact OID the gate's disposition names.

**Why:** witnessed 2026-10-30 (playbook repo, the parked closeout of a landed run): a peer drain session removed gate-report destinations whose run ids the drain's own proof showed terminal, but the parked run's migration manifest still carried them as verified rows, so gate-removal refused and retained the worktree and branch. Marking the dead rows unverified (4 migrated plus 11 renamed rows) with a dated witness note let the unchanged gate pass with an exact-tree-accounted disposition, after which worktree and branch teardown landed cleanly.

**See also:** lesson 314 (the drain-side proof discipline whose gap produced the stale rows); lesson 312 (witness paths dying when records move). Second witness 2026-10-31 (playbook repo, completion-pass closeout, same day as the lesson): the same refusal shape was first resolved by operator-directed raw removal WITHOUT this remedy - the mark-then-rerun path was available and cheaper, and the operator escalation skipped it; the mark was applied retroactively and verified by re-running the unchanged gate, which progressed past the missing-destination leg (its only remaining failure is the post-removal exact-branch identity mismatch, the expected pre-removal-gate state once the worktree is gone). The ordering stands: exhaust the mark remedy BEFORE operator escalation; an operator direction substitutes for the gate pass only when the mark path is exhausted, and the retroactive mark keeps the shared manifest truthful for the next consumer.

## 320. A Baseline-Red Gate's Red Set Is Window-Volatile; Adjudicate Base-Versus-Head in the Same Run

**Principle:** Family A (state re-derivation: a remembered inventory of known failures is a stale snapshot, not a baseline).

**Rule:** when a repo-wide gate (a pins sweep, an inventory check) fails and the failure looks like the recorded baseline red, classify it by re-deriving both sides in the same run - run the identical gate at the base commit and at the head and compare the failure sets - never from a remembered baseline list, however recent. Under concurrent landings the red set can change completely within one working session: an entry red cleared by a peer's prune and a new red introduced by a peer's landing are both normal, so "the baseline was red an hour ago" classifies nothing. A delta contributed by the reviewed branch is the only landing-blocking kind; a base-identical red is recorded with the base evidence beside it, not repaired in the reviewed change.

**Why:** witnessed 2026-10-30 (playbook repo, one interactive session, two ad-hoc landings an hour apart): pick 1 saw a three-entry stale-prompt-log pins red (base-identical, recorded); by pick 2 a peer prune had cleared it and a different peer landing had introduced a new review-plan pin red - the same run's pre-rebase "pins passed" note went stale mid-run, and only a fresh base comparison at each landing boundary classified the reds correctly.

**See also:** #318 (the stale-prompt-log red's repair route as a bounded rider); #319 (re-derive a refusal before blaming the predicate; wrong-checkout baselines).

## 321. Derive Validator-Gated Artifacts From the Owner's Scaffold, Never a Recent Record

**Principle:** Family A (state re-derivation: a gate's required shape is code-owned state that moves; a landed example is a snapshot of yesterday's shape).

**Rule:** when an artifact must pass a validating gate whose canonical shape lives in code (a staging record pair, a receipt, a manifest), derive the artifact from the owner skill's construction recipe or the validator's generated scaffold - never by imitating a recently landed record. Even a same-day record can predate the current gate set, because the validator's gate trio grows faster than records land; imitation then fails validation in several iterate-and-repair rounds, each one a re-derivation the scaffold would have made unnecessary. The owning skill's recipe is the source of record; reading it before the first write is the cheap pass.

**Why:** witnessed 2026-10-30 (playbook repo, one session, two ad-hoc landing records): both staging pairs were authored by imitating same-day records and each needed six-plus validator-refusal rounds to reach pass - missing severity groups, missing Comment/Analysis blocks, missing Review Statistics section, minted run-id pair, soften table, per-finding calibration fields - every one of them shapes the owner skill's scaffold-first recipe already prescribed, which the session read only after the refusals.

**See also:** the review-staging skill's Finding-construction recipe (scaffold before drafting), which owns this rule's mechanical home; #311 (re-derive from raw bytes on first mismatch). Fourth witness 2026-11-02 (playbook repo, an authoring run's r1 plan-review pair composed from the review-plan skill's prose stable-core summary instead of the scaffold): two validator rounds surfaced a distinct shape ladder the prior witnesses had not hit - the verdict sidecar field takes `yes`/`no` (not `ready=yes`), `panel_mode` is the closed enum `full|focused` (not a descriptive label), the coverage `outcome` enum is `clean|replacement-covered|degraded|failed`, `retry_budget` must be an object with positive `per_attempt_timeout_minutes`/`per_worker_max` and every attempt's elapsed must fit it (re-pinned 15 to 20 from measured completions), the Markdown `- Coverage:` line must equal the sidecar outcome, a `### Attempt ledger` section is required beside recorded attempts, and the per-worker non-blocking Low budget (2) moves extras to the `overflow` array with a Markdown manifest twin. The summary that misled is the skill's own "stable-core" copy, which declares it is not the contract; the recipe instruction to run `--scaffold` first is the repair that sticks.

## 345. A Mutating Command Is Never a Throwaway Probe

**Principle:** Family A (verify the tool contract before reading an exit code; a suppressed-error mutating call is an unverified write).

**Trigger:** the urge to append a quick "let's see if this flag works" command to a compound shell line - especially with `2>/dev/null` or `; true` swallowing the outcome.

**Rule:** a probe must be read-only. Any command that creates or mutates state (`git worktree add`, `git branch`, a lock acquire, a file write) is never run as an error-suppressed afterthought in a compound command: run it deliberately, unsuppressed, and consume its outcome. When a mutating command does slip through, discover and remove its residue in the same turn (worktree list, branch list) before any other work - suppressed-error residue is invisible exactly because nobody read the output.

**Why:** witnessed 2026-11-01 (exec run, learn pass): a leftover `git worktree add -b <branch> /tmp/nonexistent 2>/dev/null; true` tacked onto a commit command silently created a registered worktree at a junk path plus a branch; both were discovered only by the post-run `git worktree list` audit and removed in the same session. The suppression that hid the failure also hid the write. Second witness 2026-11-24 (author walk): an unsuppressed `git worktree add -b <branch> <occupied-path>` refused loudly yet still left the branch ref behind, because the branch is created before the path check; the same-turn worktree and branch list audit caught it and `git branch -D` removed it. A read refusal is not residue-free for this command.

**See also:** #34 (land_squash expected values re-derived from disk), #35 (lock exports re-exported from full captured output - the same never-filter-machine-output discipline).

## 355. Post-Round Folds Certify Through Fresh Confirm Rounds, Not Corrections Rows

**Principle:** Family A (precision-critical anchors: a certification binds both the bytes and the corrections chain that authorizes rewriting them; neither can be borrowed).

**Trigger:** an authoring review folds findings after a round closed, and the runtime's session-identity derivation returns empty, so the corrections route cannot name the rewriting session.

**Rule:** when the corrections route is unavailable by construction, do not stage a certification record with a non-null `last_fix_commit` over the post-fold bytes - the hard gate's corrections anchor leg refuses it as a bare rewrite. Route the fold through the post-fix certification mode's own shape instead: restate every pre-fold round as an intermediate (verdict `ready=no`, the record's pre-review source digest, `last_fix_commit` none) and certify the new bytes with a fresh fresh-adversarial confirmation round that runs the hard source-plan validation and seals its own round entry (round start equal to round close when the plan did not change inside the round).

**Why:** witnessed 2026-11-01 (playbook repo, an authoring run's plan review): two finding rounds were folded after closing; the corrections-record emission refused on the empty session identity and offers no explicit-identity input (the session-channel helper gained exactly that input for the marker recipes; the classifier did not), a certification record staged with a non-null `last_fix_commit` over the folded bytes was refused as a bare rewrite, and the intermediates-plus-fresh-confirmation restage cleared the readiness gate without touching any refused gate. See also lesson 281 (the in-round arm: a disclosed fix inside a live round re-anchors the seal instead), lesson 277 (a mid-review base move stales the staged digest the same way), lesson 32 (the machine-resolvable seal shape).

## 358. Never Carry Line Numbers Across Calls on a Peer-Mutated Surface

**Principle:** Family A (state facts are re-derived from the repository at the point of action, never carried from conversation; a line number is derived addressing that decays between calls on a surface parallel sessions rewrite).

**Trigger:** locating an entry in a shared rolling log (headings via grep -n) in one shell call and reading its body with a line-range read (sed -n 'A,Bp') in a later call.

**Rule:** when the target file is a live surface peer sessions mutate (the prompt log, rolling logs, ledgers), do the locate and the read in one pass: a single awk (or grep) pipeline that matches the content anchor and prints the body. A locate-then-range-read split across calls fails silently after a peer prune or insert: the numbers still resolve, but to a neighboring entry's plausible text, not an error. Address by content anchor, never by a number carried from an earlier call. When a body is cross-checked, gate on the entry's own fields (the slug heading, the Frozen line) matching before use; a mismatch is a stop-and-reread, never a reconcile-by-eye.

**Why:** witnessed 2026-11-01 (playbook repo, a scheduler turn's backlog survey): a peer pruned a landed entry from the prompt log between the heading scan (three slugs at fixed lines) and the range reads, so the sed spans returned mismatched entry bodies and one slug's body was initially misattributed to a neighboring entry; the Frozen-line cross-check caught it, and one fresh awk pass over headings plus Frozen lines plus the target entry resolved the true positions.

**See also:** #13 (re-derive the work item's state before the final write), #15 (re-derive a memorized procedure's owning file when peers land on the same repo), #194 (the same family: state facts re-derived at the point of action).

## 376. A Script Setup Entrypoint Does Not Subsume the Skill's Phase 0 Capture Duties

**Principle:** Family A (state re-derivation: an entrypoint's responsibilities are what its code does, not what the skill that usually wraps it would have done).

**Trigger:** an authoring or execution run routes through a bare script entrypoint (for example `done_run.sh setup`) instead of the owning skill's full phase walk, and the closeout's baseline-backed migration later refuses with "baseline file not found".

**Rule:** when a run skips the owning skill's phase walk and calls the script entrypoint directly, run the skill's Phase 0 capture duties explicitly before any plan-file write; a bare setup does not capture the closeout baseline. If the skip is discovered only at closeout, the sanctioned recovery is the late recapture (`capture --out <session-dir>/closeout-baseline.json` then migrate), recorded as a capture-failure deviation in the run record - never an implicit-empty-baseline migration, which the tool refuses by design.

**Why:** witnessed 2026-11-02 (playbook repo, an authoring self-landing run): the run invoked `done_run.sh setup` directly (which printed the done-lock env and ran the residue sweep but never wrote `closeout-baseline.json`), and the closeout `migrate` refused until a late capture ran; the migration then completed with 1 file moved and 0 collisions, but the deviation is a recorded capture-failure the next auditor must weigh. The cheap pass is capturing at Phase 0 alongside setup.

**See also:** #269 (the one-baseline capture-once discipline), #319 (a baseline can sit in the wrong checkout), the foreign-run-residue provenance check that governs recaptures into an existing session dir.

## 383. The Cap-Closure Seal Anchors the Certified Bytes, Not the Reviewed Bytes

**Principle:** Family A (precision-critical values are re-derived at validation time: the corrections anchor leg verifies the declared digest against the seal's round-start digest, so the seal must bind the exact bytes the certification declares).

**Trigger:** closing a loop through the cap-closure terminal shape, where the final round's sidecar `source_digest` is re-bound to the post-fold-plus-residual-section bytes while the seal entry for that round was drafted from the round's pre-fold review state.

**Rule:** after the cap-closure plan edit, anchor the certified round's seal entry at the checkpoint carrying the certified bytes (round_start_commit and round_close_commit both resolve the blob whose bytes hash to the re-bound digest); the authoring-checkpoint duty supplies that anchor (a fresh checkpoint and exact-byte anchor after every later plan edit, consumed by the round-close seal). A seal drafted from the reviewed pre-fold state passes nothing: with the entry resolvable, the anchor leg grades the declared digest against the round-start digest and refuses the sanctioned re-bind as a bare rewrite; without the entry, the certification degrades to the exact-match rule with a named warning. The pre-fold review state still lives in the record's own metadata; the seal documents the certification, not the review.

**Why:** witnessed 2026-11-03 (playbook repo, authoring run): the first seal draft anchored the round's reviewed pre-fold bytes, and the staging validator refused with a bare-rewrite message the moment the entry resolved; re-anchoring the entry at the cap-closure checkpoint (whose blob hashes to the re-bound digest) passed both the staging validator and the readiness gate, and the post-squash diagnostic's not-an-ancestor anchor checks held because the squash landing orphans authoring-branch commits by design.

**See also:** #92 (the closure record rides the series' highest round with the digest re-bound), #378 (compose the landing message before the lock: the same compose-before-critical-section discipline for the seal). #365 (the egress-digest sibling). #385 (the checkpoint-collision rebase sibling, same Family A anchor discipline).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #365 (the egress-digest sibling, same digest-binding family); the plans skill's seal duties own the enforcement, so no skill citation here.

## 385. Resolve a Checkpoint-Collision Rebase With the Replayed Commit's Bytes

**Principle:** Family A (the rebase replay must stay self-consistent; the landing composes from the branch tip, never from an intermediate resolution).

**Trigger:** an authoring landing meets its own certification-time checkpoint as a stale-base refusal: the base branch already carries the certified plan bytes (an add/add conflict on the plan path) while the authoring branch replays a history of fold commits onto them.

**Rule:** resolve each replayed add/add conflict with the replayed commit's version of the file, not the base's: taking the base's certified bytes at the first conflict desynchronizes every later fold diff and forces conflict churn through the whole chain, while the branch-side resolution replays the chain self-consistently and the final tip still equals the certified bytes (identical content on both sides). Verify the outcome by the tip's digest (unchanged from the pre-rebase certified digest) and the branch-vs-base diff (only the landing's intended riders remain).

**Why:** witnessed 2026-11-03 (playbook repo, authoring run): the certification-time checkpoint had landed the plan on the base; the stale-base rebase hit an add/add on the plan path at the first replayed fold; the branch-side resolution carried all 17 replayed commits through cleanly and the post-rebase tip hashed to the same certified digest, leaving a branch delta of exactly the covered-origin rider.

**See also:** #92 (the digest re-bind the certified bytes carry), #379 (pin change-set expectations to commits, never moving refs). #383 (the Family A re-derived-anchor sibling).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #383 (the Family A re-derived-anchor sibling); the Worktree-first standard's rebase duty owns the enforcement.

## 386. Run the Pre-Round Structural Probe Before Review Round One and After Every Fold Batch

**Principle:** Family A adjacent (the probe is already mandated at the first-review boundary; the discipline is extending it to the fold boundary, where the certification path cannot see structure).

**Trigger:** a plan-review series whose certification passes while mechanical readiness failures accumulate: the readiness gate short-circuits at the first failure class (stale sidecar digest, duplicate marker, missing tag), so each fix reveals the next, and the deep structural probes (executability byte limits, aggregate caps) never run at all until the sidecar finally binds.

**Rule:** run `python3 scripts/plan_readiness.py --pre-round <plan>` (a) after the last plan-file write and before launching the first `review-plan` round, alongside the text-policy sweep, and (b) after every fold batch, before the next round or the certification attempt. The pre-round probe runs the structural set review-record-independently, so it sees everything the full gate's early returns would mask; a clean pre-round plus the certified round is the minimum certification input. Byte-limit splits are content restructuring: after splitting oversized criteria or dividing a task, re-run the probe AND re-certify (the restructure can strand work items across the new task boundary, born-GREEN cases under RED labels, and ownership drift for moved edits).

**Why:** witnessed 2026-11-03 (playbook repo, authoring run): certification passed at r4 (ready=yes, zero blocking) but the gate then churned r5-r7 one failure at a time (duplicate `*(new)*` annotation, two missing class tags, a Ship-when-only class on a task checkbox), and the 512-byte/4096-byte executability limits surfaced only at r8, masked since r1 by the stale-sidecar early return; the repair split six items and divided a task, which produced three more blocking rounds (r9-r10) of boundary drift before the clean r11. One pre-round probe at authoring time would have front-loaded every structural failure into the pre-review sweep. Witnessed again 2026-12-05 (playbook repo, authoring run): a `Cause evidence:` header carrying prose tokens the oracle's token grammar cannot resolve survived two clean review rounds because the probe never ran at the sweep (the sweep orders only the text-policy gates); certification refused with `needs-operator:` until a mechanical format commit landed, and a pre-round probe would have refused the header before round one.

**See also:** #384 (the fix loop as finding source: the same churn economics from the convergence-ledger side), #380 (one-violation-per-run gates mint rounds).

## 388. A Plan-Scoped Origin Exclusion Governs mark-covered's Whole-Block Flip

**Principle:** Family A (identity: the covered-flip rider's bytes are governed by the plan's certified scope text, not by the tool's block-wide default).

**Trigger:** a landing closeout runs the origins checker's mark-covered mode on a plan whose origins block names an origin the plan's certified text excludes, such as an out-of-scope sibling row.

**Rule:** mark-covered flips every named open origin and has no partial mode; when the plan's certified gate delta or scope text promises an origin stays open, revert that row to HEAD bytes before the rider commit and stage only the certified flips, naming the partial flip in the commit message. A flip that missed the landing recovers as an additive follow-up commit naming the landing sha; the landing-residue sweep flags that post-landing shape, and the flag is the honest record, never a reason to leave the false open state standing.

**Why:** witnessed 2026-11-03 (playbook repo, a plan-landing closeout): the landing carried no covered flip; the recovery ran mark-covered, which flipped the excluded sibling row too; reverting the sibling pre-commit left a one-row flip matching the plan's certified gate delta, and the sweep flagged the follow-up commit as expected.

**See also:** #357 (gate the flip on its stdout lines, not its exit status).

## 389. Acquire a Lock Once per Closeout Generation

**Principle:** Family A (identity: one acquire mints the hold's generation identity; a second acquire mints a rival generation, it does not re-enter the first).

**Trigger:** resuming a closeout in a fresh shell while a lock the same session acquired earlier is still on disk, and re-running the acquire verb to re-check it or under a different label.

**Rule:** run the acquire verb exactly once per closeout generation; carry its exports through later shells from a scratch capture under the run's session directory (#35). The recorded holder is the acquiring shell, dead by the next tool call, so a later bare acquire takes the dead-holder steal path: it removes the lock dir and mints a fresh generation whose meta.env replaces the first, leaving the first token nowhere. Recovery after a clobber: verify the recorded holder PID is dead, release through the orphaned arm, re-acquire once with the exports captured in the same step, and corroborate the release against a fresh meta.env fingerprint before the critical section. Distinguish: a genuinely lost capture with the setup witness intact is #109's recovery arm, not this self-inflicted clobber.

**Why:** witnessed twice in one closeout (2026-11-03, playbook repo, an authoring self-landing): a speculative done-lock acquire under a new label orphaned the setup generation (only its fingerprint had been held, now unrecoverable), and a speculative merge-wait-acquire did the same to the held merge-lock generation mid-landing.

**See also:** #35 (exports die at the tool-call boundary), #109 (lost-capture arm), #261 (orphaned-arm recovery from meta.env), #387 (complete the run after the orphan release).

## 395. done_run commit's ref Flags Are a Rolling-Log Pair, Not a Branch Pin

**Principle:** Family A (precision-critical invocation values are re-derived from the tool's usage text at composition time; a remembered ceremony line is not the contract).

**Trigger:** composing a done runner commit leg for a closeout whose checkout sits on an authoring or execution branch, and reaching for a ref-pinning flag to bind the commit to that branch.

**Rule:** in `scripts/done_run.sh commit`, `--expected-ref` and `--expected-oid` are one pair (both or neither) that flips the commit into the primary rolling-log transaction, the ref-bound compare-and-swap over a rolling prompt log. A plain path-scoped closeout commit in any checkout takes neither flag: the setup boundary records the checkout's ref, and the captured-tree transaction needs no pin. Passing the ref alone is a usage refusal (exit 3) that fires after setup has acquired the lock and written its manifest; recover by closing the standing manifest (finalize-manifest on a live root), then re-run the ceremony without the flag.

**Why:** witnessed 2026-11-04 (playbook repo, an authoring worktree's final closeout): the commit leg carried a bare `--expected-ref refs/heads/<authoring-branch>` modeled on the rolling-log write shape and refused with "one pair; give both or neither" before staging anything; the standing un-finalized manifest then blocked the retry until finalize-manifest closed it. The same run's primary prompt-log prune used the pair correctly: the pair belongs to that transaction only.

Second witness 2026-11-14 (authoring closeout): the commit leg also refuses with exit 3 when invoked without `--subject` ("a --subject is required (the why-first landing message)"), before staging anything; carry the subject on the first attempt.

**See also:** #389 (one acquire per closeout generation: the same ceremony-cycle economy when a leg refuses), #45 (remedy selection for the interrupted boundary the refusal leaves standing). #399 (the done-script contract sibling).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #399 (the done-script contract sibling); the done runner's usage text owns the contract, so no instruction citation.

## 396. mock.patch.dict Cannot Delete os.environ Keys; Delete Explicitly and Restore via addCleanup

**Principle:** Family A (a helper's documented semantics are re-read before composing an environment-isolation fixture; the patch-then-restore reflex is not the contract).

**Trigger:** making a test hermetic against ambient `GIT_*` environment variables by patching `os.environ` with `unittest.mock.patch.dict`.

**Rule:** `mock.patch.dict` only adds or updates keys; deleting a key (passing `{k: ...}` removal form) raises `TypeError` on the real `os.environ` mapping. To strip ambient variable families from a test process, delete the keys explicitly in the fixture setup and restore them with `addCleanup` (or save/restore in `try/finally`); an in-process subprocess helper that already ships a filtered env (`corrections_record.hermetic_git_env`) is the model, but it only covers calls that accept an `env=` argument, so one unpinned call (for example a `git rev-parse` probe with no `env` parameter) leaks the ambient environment into the test.

**Why:** witnessed 2026-11-04 (playbook repo, the producer range-arm suite): the fixture pinned cwd and subprocess env but the repo-root probe inherited `GIT_DIR`/`GIT_WORK_TREE`; the attempted `patch.dict` sanitize raised `TypeError` and the fix landed as explicit delete plus `addCleanup` restore; a hostile-env re-run then proved the isolation.

**See also:** #391 (probe every named surface: the same leak found by enumerating each git entry point rather than trusting one fixture posture). #397 (the same test-writing family).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #397 (the same test-writing family); the fixture-hermeticity sections of projects/.ai-playbook/python_guidelines.md own the practice.

## 397. A Same-Process sorted() Expectation Cannot Witness frozenset-Order Normalization

**Principle:** Family A (a determinism contract's witness is checked for seed-independence, not assumed from a green run).

**Trigger:** asserting that a rendered output derived from set/frozenset members is order-normalized, where the test computes its expectation with `sorted()` in the same process.

**Rule:** a same-process `sorted()` expectation coincides with raw frozenset iteration whenever the process hash seed orders the members sorted (measured ~12.5% blind rate for two-element string sets), so such a test is only a probabilistic witness and a dropped `sorted()` normalization passes most CI runs. Pin the normalization with a seed-independent assertion instead (`all(list(t) == sorted(t) for ...)` over the constant) or a byte-exact expected rendering; the repeated-inputs byte-identity test can never catch it either, because both runs share the seed.

**Why:** witnessed 2026-11-04 (playbook repo, the producer flag-surface task's intermediate review): the 11-mutation matrix found the lens-ordering normalization's witness blind under 15/120 hash seeds, and the fold added the seed-independent ordering assertion beside the rendering pins.

**See also:** #396 (the sibling fixture-isolation capture from the same review pass; the same test-writing family).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #396 (the same test-writing family); determinism assertions are pinned per suite, no instruction citation.

## 398. A Pointer Note Describes Its Target by Reading It, Never by Intent

**Principle:** Family A (documentation claims about an artifact's contents are re-derived from the artifact's bytes before landing, like any precision-critical value).

**Trigger:** writing a tracked landing-path note, citation, or pointer that characterizes what a referenced document or example contains (for example, "the grammar home documents the code-family record shape").

**Rule:** read the target's actual surfaces before wording the characterization. A pointer note that describes the target by what it was meant to cover, rather than by what its bytes show, misdirects the future executor the note exists to route, witnessed twice in one pass (two independent review lenses flagged the same mischaracterization), with the fix being a wording scope-down to the surfaces the target actually carries, plus a pointer to where the missing surfaces truly live.

**Why:** witnessed 2026-11-04 (playbook repo, the producer code-family plan's Task 3): the origin-row landing-path note credited the validator's grammar home with code-family coverage the housed plan-family example does not carry; the fold reworded the note and attributed the code-family surfaces to the producer docstring where they actually live.

**See also:** #397 (the sibling review-witness capture from the same run), #391 (probe every named surface: the same read-the-actual-thing discipline). #399 (the Family A surface-claim sibling).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #399 (the Family A surface-claim sibling); review-staging's pointer duties own the practice.

## 399. Module-Level Parser Arguments Are Not a CLI-Registration Witness

**Principle:** Family A (a surface's registration is witnessed at the surface it renders on, never at its construction site).

**Trigger:** asserting that a CLI renders a piece of text (an epilog, a usage block, a mounted example) whose construction is verified at module level.

**Rule:** module-level construction (an `epilog=` kwarg, a formatter class) does not prove the CLI registers and renders it: a future `_main` refactor can drop the kwarg with every module-level test and `--selftest` staying green while the rendered `--help` silently loses the content every refusal citation points at. Pin the rendered surface itself, one standing cell invoking the CLI help path (`parser.format_help()` or a subprocess `--help`) asserting the example's title line and the citation token appear, so the unmount mutation fails a named check.

**Why:** witnessed 2026-11-04 (playbook repo, the producer code-family run's Phase 3 r1): the grammar-home pair was validated by calling the builder directly and a mutation dropping `epilog=`/`formatter_class=` left all 60 suite tests and 853 selftest checks green while `--help` contained zero occurrences of the example; the fold added the standing `--help`-surface check and the mutation replay then fails exactly it. Witnessed again 2026-11-05 (playbook repo, a maintenance session's admission consult): the session invoked the consult script with a subcommand named for its internal `check_admission` function; the CLI renders no subcommands (flags-only, confirmed at the usage line), and the failed invocation cost a discovery cycle. The function name in the module is not CLI surface; derive the invocation from the rendered usage.

**See also:** #391 (probe every named surface: the enumeration discipline that finds the untested surface), #397 (same-run witness-strength family). #395, #398 (the done-script and surface-claim siblings).

**Disposition (orphan sweep 2026-11-15):** consult-at-need; See-also wired from #395 and #398 (the done-script and surface-claim siblings); the standing help-path pin cell is the enforcement.

## 400. A Harness-Inactive Worker May Have Already Written Its Worktree

**Principle:** Family A (a worker's output is witnessed at the disk it wrote, never at the harness's terminal marker).

**Trigger:** an implement sub-agent returns an inactivity/timeout marker, and the next step is relaunching it or adopting the inline fallback.

**Rule:** before treating a harness-marked-inactive worker as dead-with-no-output, diff the run worktree: uncommitted edits to the task's `Files:` list are the worker's delivered work even when it never returned a report or wrote its log. Adopt the recovered diff through the parent's own verification (read the full diff, run the task validation, fix failing cells) instead of relaunching a duplicate that would collide with the hidden edits, and record the provenance in the task's implement log. The liveness rule stays unchanged: verify termination first; the marker alone is not that verification in either direction.

**Why:** witnessed 2026-11-05 (playbook repo, the done-run-setup-stdout-export-emission-split execution run): two consecutive implement workers were marked inactive at the 10-minute boundary with "no log, no changed files" read from a stale pre-write listing; both had in fact delivered the complete Task 1 move work (+33/-40 production, +223 suite cells) in the worktree. The first suite run then executed the recovered bytes and its 2 failures localized to the workers' own over-tight cells; the recovery, not a relaunch, salvaged the whole task.

**See also:** #391 (probe every named surface: the disk-check discipline that finds the hidden edits).

## 404. Test setUp Must Capture Host Env Before Applying Hermeticity Pins

**Principle:** Family A (a save/restore fixture captures the true host state, never the pins it is about to apply).

**Trigger:** a test class both strips host environment variables for hermeticity and applies process-env pins (lock dirs, HOME, config redirects) whose values the class also wants restored.

**Rule:** run the strip-and-capture BEFORE applying the pins into the process env: the pins' own values (for example devnull config redirects) then sit in `os.environ` at capture time, so the saved map records pin values instead of host state, the restore re-applies the pins after cleanup, and the process env stays mutated for every later test in the same pytest process. Capture-first ordering makes an unset host key absent from the capture, the pop-marker fires, and restore converges on the true host values in both the host-set and host-unset directions.

**Why:** witnessed 2026-11-05 (playbook repo, the closeout-clobber-guard-review-residual-trio execution run, review r4): a shared strip helper added in r3 was invoked after the hermeticity pins in both twin setUps, so `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM` survived cleanup as devnull for the rest of the pytest process and a host-set value was silently discarded; two lenses reproduced it empirically (in-process runs of one test per class, before/after cleanup) and the fresh adversarial round priced the environment-mutation class at Medium.

**See also:** #397 (same-run witness-strength family), #400 (the same run's worker-recovery lesson).

## 405. Worktree Transfer-In Is Need-Scoped; a Bulk Reviews-Copy Strands the Done Setup

**Principle:** Family A (state the contract's scope, not just its name; a wholesale copy of a shared gitignored home manufactures foreign state).

**Trigger:** provisioning a fresh authoring (or execution) worktree whose transfer-in step names the reviews home among the gitignored inputs.

**Rule:** transfer in only the review artifacts this run needs and owns (for a pre-plan authoring run: none; the run's own staging records are written later); never bulk-copy the primary checkout's whole `.ai-playbook/reviews/` corpus into the worktree. The done setup's claim-or-foreign gate enumerates every staging candidate on disk: a copied corpus becomes hundreds of candidates that are neither owned nor foreign, the manifest write refuses, and the remedy is deleting the copies (the primary home stays canonical) or bulk-marking them foreign - both recoverable, both avoidable.

**Why:** witnessed 2026-11-05 (playbook repo, this authoring run): a `rsync -a` of the primary reviews home into the fresh worktree seeded ~500 foreign records; `done_run.sh setup` refused at write-manifest with the claim-or-foreign violation listing the full copied corpus, and the start-empty invariant had to be restored by hand before setup could pass. Second witness 2026-11-06 (playbook repo, closeout-migrate-supplemental execution run): the converse need-scoped miss - the facts document itself (`.ai-playbook/facts.md`) was never transferred in at Phase 0, and `done_run.sh setup` at the final closeout refused at the run manifest with "cannot resolve plans_dir"; the named remedy (copy the primary's facts block, creating the .ai-playbook parent) cleared it. The transfer-in set is need-scoped in both directions: not too much (the corpus), not too little (the facts block the setup gates resolve).

**See also:** the Worktree-first standard's Transfer-in implementation (the start-empty invariant is fresh-worktree-only and the inputs are the ones the readiness gate resolves).

## 406. The Staging Validator's Attempt-Ledger Parser Needs a Following Heading; a Final-Section Ledger Parses Zero Rows

**Principle:** Family A (a section-extraction regex over Markdown consumes up to the next heading; a document ending on the extracted section yields an empty extraction, not its content).

**Trigger:** composing a review-staging pair whose `### Attempt ledger` section is the document's last section (no trailing `### ` heading after the table).

**Rule:** end the staging Markdown with a trailing low-stakes section after the Attempt ledger (for example a `### Notes` block), or reorder so the ledger is never final: the validator's coverage-parity arm extracts the ledger section with a lookahead that terminates only at the next `### ` or `## ` heading, so a final-section ledger extracts nothing, the parsed row count reads 0 against the sidecar's non-empty `attempts[]`, and the record refuses with `Attempt ledger rows 0 != sidecar attempts[] N` even though the table itself is well-formed.

**Why:** witnessed 2026-11-05 (playbook repo, this authoring run's r1 plan-review pair): the first validator pass failed with exactly that disagreement while the ledger table carried all three workers' rows; adding a trailing `### Notes` section cleared it without any table change. Prior witnesses (#311 family, lesson corpus hits on the ledger's required presence) covered the section's existence, not the extraction terminator.

**See also:** #311 (re-derive from raw bytes on first mismatch), the review-staging validator's coverage-parity arm (the enforcing surface).

## 408. Retry a Carrier's sessionNotFound First-Send Rejection Before Re-Arming

**Principle:** Family A (a failure is classified from the telemetry surface that observed it; a transport-layer rejection is not a payload failure). **Shape trigger:** a scheduled one-shot carrier whose first prompt send is rejected seconds after a burst of session-resume calls, or whose run ledger records failure within seconds of the send acknowledgment.

**Rule:** classify the host's session-not-found send rejection as a dispatch race, not a mandate failure: retry the fire once after roughly 30 to 80 seconds (both witnessed recoveries), and treat a task-failed record that lands within seconds of the acknowledgment with an empty error field as the race's death signature. A death needs a deliberate re-arm, after checking whether a sibling carrier for the same mandate is mid-retry, so the re-arm does not double-fire the payload; the empty ledger error means the signature exists only in host telemetry.

**Why:** witnessed 4 times across two nights around 2026-11-05/06 (playbook repo maintenance carriers): the same send-rejection signature on four one-shot fires; two recovered on a retry 30 to 80 seconds later and executed their mandates; one died at the next scheduler step with the ledger recording failure, empty error, and no payload execution; the fourth is the pre-window instance. None of the four left a descriptive error in any run record.

**See also:** #407 (the ledger-divergence family these deaths feed).

## 409. A Git Probe's Non-Zero Exit Does Not Distinguish Absent Target From Failed Probe; Key the Shape on Output, Not rc

**Principle:** Family A (a status-code probe collapses two failure worlds, "the queried object is absent" and "the probe itself failed", into one signal, so callers observing rc alone cannot tell a normal negative from a broken environment).

**Trigger:** adding failure reporting to a git-scripting path whose probe uses `git rev-parse --verify <ref>:<path>` (or any single-rc probe) to test object existence.

**Rule:** when a probe's negative outcome must be distinguished from a probe failure, choose a probe whose output encodes the shape: `git ls-tree HEAD -- :(literal)<rel>` returns rc 0 with empty output for a genuinely absent path, rc 0 with one row for a present path, and rc != 0 for a real probe failure, three worlds, one call. Key the decision on output presence, treat rc != 0 as the failure world, and pin both negative shapes with witnesses; never report rc != 0 as a failure of a run whose only condition was an ordinary absent path.

**Why:** witnessed 2026-11-05 (playbook repo, closeout-migrate-supplemental execution, Task 1 intermediate review): the new failure-reporting arm treated any `rev-parse --verify` rc != 0 as a failed HEAD probe, so every normal new-artifact carry (path absent at target HEAD, rc 128 "fatal: Needed a single revision") emitted a false WARN and a false failure-manifest entry, polluting the exact adjudication surface the section was built to make trustworthy; retargeting to the ls-tree output-shape probe collapsed the false positives with no behavior change for real failures.

**See also:** #114 (failed lookup two worlds: absent vs transcription); the migrator's `_head_blob_or_error` (the enforcing surface).

## 410. Test a Pre-Lock Race Window With a Deterministic Foreign-Hold Fixture, Never by Polling or Sleeps

**Principle:** Family A (a timing-window test whose interleaving depends on scheduler luck is flaky by construction; the window must be forced by a deterministic hold the test itself controls).

**Trigger:** adding a regression witness for code that changes behavior when a peer mutation lands between one of the code's probes and its lock acquire (or any check-then-act span under an external lock).

**Rule:** force the window with a deterministic foreign-hold fixture: acquire the lock in a foreign hold first, launch the migrate (or the guarded operation) in a worker thread so it blocks at the acquire, use the operation's own probe seam (a wrapper or interceptor that fires an event after the pre-lock probe returns) to know the window is open, perform the peer mutation only then, release the hold with a generous max-wait, and join. The assertion then reads the deterministic refusal. Never poll a simulated peer, never sleep a fixed interval, never key the window on wall-clock luck.

**Why:** witnessed 2026-11-06 (playbook repo, closeout-migrate-supplemental execution, Task 2): the in-lock re-scan witnesses needed a peer commit to land between the pre-flight probe and the lock acquire; the suite's new `_acquire_foreign_hold`/`_interleaved_migrate` idiom (hold → thread blocked on acquire → event at pre-flight return → window action → release → join) made both drift halves deterministic, and the review confirmed no polling anywhere; earlier sessions' peer-polling attempts were the flake source this idiom retires.

**See also:** #211 (verify the fix against the behavior it names end to end), #210 (reviewer-overlap transient, review evidence integrity); the migrator suite's `_acquire_foreign_hold` (the enforcing fixture).

## 411. Spawn-Count Assertions Are the RED Discriminator When Set Equality Cannot Differ Between Implementations

**Principle:** Family A (an assertion suite that both implementations satisfy is not a regression witness; when the behavior contract includes HOW a result is computed, the computation's observable shape, external command count, call args, is the assertable surface).

**Trigger:** writing a witness for a batching refactor whose output contract (offender set, prevented set) is required to stay identical to the serial implementation's.

**Rule:** when a refactor's acceptance is "identical results, fewer probes", pair the set-equality assertions with a spawn-count assertion at the subprocess seam (a counting wrapper recording argv categories): the set assertions pin the contract, the count assertion is the only test that is RED against the unbatched implementation and GREEN against the batched one, pure result-equality cannot red against either, so a test carrying only it does not discriminate. Keep the count pin scoped (one walk vs per-path loops) and let a failure-count mismatch refuse or fall back rather than silently skipping a batch tail.

**Why:** witnessed 2026-11-06 (playbook repo, closeout-migrate-supplemental execution, Task 3 intermediate review): the plan's "set-equality RED" witness could not red because old and new implementations return the same sets by requirement; the counting witness pinning `(rev-list, find-object) == (1, 1)` was the only RED discriminator (serial probing reads `(0, 2)`), and the reviewer accepted it by the plan's own green-preserving precedent.

**See also:** #410 (deterministic fixtures for race-window witnesses); the migrator suite's counting wrappers (the enforcing pattern).

## 412. Runbook Text Naming a Diagnostic Surface Must Derive the Stream From Source, Not From the Failure's Importance

**Principle:** Family A (documentation accuracy: a sentence that tells an operator where to look, stdout, stderr, a manifest section, is itself a behavioral claim about the code and inherits its verification duty).

**Trigger:** writing or rewording runbook prose that routes a reader to a report surface (a log stream, a record section) during a documentation task.

**Rule:** before writing the routing sentence, verify each named surface against the source (grep the print/write sites for the `file=` argument or the append site for the section), and re-verify after every reword, a fix round that corrects one claim (which section records what) can silently introduce the opposite error on the adjacent claim (which stream carries it), so the re-read covers the whole sentence, not just the edited clause. Document actual behavior over the plan's imagined wording even when the plan's phrasing is quotable.

**Why:** witnessed 2026-11-06 (playbook repo, closeout-migrate-supplemental execution, Task 4, two review rounds): the first draft claimed left-untouched dispositions were manifest rows (they are report lines only); the fix reworded it but named stderr for lines that plain-print to stdout, and only the second review caught the swapped inaccuracy, the reviewer's source citations (:1815/:1861/:1927 stdout, :2677-2683 stderr) settled it.

**See also:** #311 (re-derive from raw bytes on first mismatch); the migrator's prevented-clobber reporting (the routed surfaces).

## 414. An Eval-Safe Acquire Stream Is Eval'd Verbatim; Re-Prefixing Its Export Lines Silently Loses the Lock Env

**Principle:** Family A (a stream documented as eval-safe carries its export prefixes as payload; any text transform before `eval` is itself the defect surface, and its failure is silent because the mangled assignments still parse).

**Trigger:** composing a lock script's acquire output into the shell env, especially when wrapping the capture in a generic `sed 's/^/export /'` habit or when the acquire's success banner is confused for unprefixed assignments.

**Rule:** when a lock acquire documents its success stdout as eval-safe (export-prefixed assignment lines, diagnostics on stderr), `eval` the captured output verbatim and never re-prefix it: `sed 's/^/export /'` over an already-prefixed stream produces `export export NAME=...`, which evals into nothing without any error, so the shell holds no env and the later token-checked release refuses with a missing-env message that reads like a lost capture rather than a mangled one. If a transform is unavoidable, assert the eval'd result (`[ -n "$DONE_LOCK_DIR" ]`) immediately, and on failure re-read the raw capture before any recovery.

**Why:** witnessed 2026-11-06 (playbook repo, authoring run's PLAN-PROMPTS freeze write): the freeze transaction eval'd the acquire output through a re-prefixing sed, the env never materialized, the done_run commit landed fine, and the post-commit release refused `release requires DONE_LOCK_DIR and DONE_LOCK_TOKEN in env`; the hold was closed through release-orphaned (holder pid verified dead) instead of the token-checked env arm. The acquire script had been pinned eval-safe by construction (its stdout is exactly the export lines), so the only defect was the wrapper.

**See also:** the acquire-output-handling family in the lock lessons above (capture whole, never tail-filter; compose and export in one shell; alias DONE_LOCK_* to MERGE_LOCK_* when the consumer differs), #389 (one acquire per closeout generation).

## 418. Check a Proposed Record Shape Against Its Validator Before Offering It as an Option

**Principle:** Family A (verify against the owning contract before acting; an operator approval does not make an uninstallable shape installable).

**Trigger:** offering the operator a reconstruction, backfill, or substitute review record as a recovery option, before writing it.

**Rule:** draft the proposed record in a temporary directory with the owning producer or the validator's scaffold, run the hard validator over it, and only then name the shape as an option; state in the option which fields the contract forces (for example a required digest), and never offer a shape that has not passed.

**Why:** witnessed 2026-11-07 (playbook repo, an archive-ceremony recovery): an approved "honest-minimal" exec-review reconstruction that omitted any digest claim proved uninstallable at execution, because the staging validator requires a stats sidecar with `source_digest` even for `legacy-import` records. The approval cost a parked run and a second operator decision; the workable shape (producer-emitted, digest labelled as attachment identity only, sidecar verdict `no`) was derivable from one validator run before the offer.

**See also:** #346 (draft structured records from the validator's scaffold).

## 419. A Range-Scoped Gate Going Green Is Not Proof the Defect Was Repaired

**Principle:** Family A (a gate verdict is evidence only over the targets its derivation surfaced).

**Trigger:** a landing-sweep gate that derives its targets from the active run manifest's diff range (archive-ceremony shape (b) and similar) reads green on a defect nobody repaired.

**Rule:** before recording a gate red as resolved, re-run the gate's own target derivation and confirm the defect left the target set because it was fixed, not because the active manifest's `start_commit` moved past it. When it only fell out of range, record it as latent (it returns under any boundary that starts earlier) and keep its repair or backlog row open.

**Why:** witnessed 2026-11-07 (playbook repo): an archived plan lacked its exec-review record; by the next session the active manifest started after the archive commit, so a "check whether it is already fixed" step saw no finding for it while the gate failed on a different archive. No record existed; enumerating the derivation's surfaced archives showed the plan had simply left the range.

**See also:** `docs/history/backlog/2026-11-07-archive-ceremony-exec-review-record-gap.md` (the incident row and its post-rider re-sweep arm); #191 (classify by content, not by the gate's heuristic).

## 420. Read a Refused Write's Standing Rules, Not Only Its Script, Before Improvising Around It

**Principle:** Family A (the remedy for a refusal is often owned by rule text beside the code, not by the code that refuses).

**Trigger:** a primary-log or landing transaction refuses on foreign state, and the next step is a hand-rolled workaround.

**Rule:** before improvising, read the refused transaction's own standing rules (for rolling-log writes, the `Write boundary rule` in the log's Standing rules block) as well as the refusing script. When the rule defines an operator-gated remedy, take it exactly (record blob ids first, act only on explicit operator direction for that path) or stand down; never substitute a set-aside of your own.

**Why:** witnessed 2026-11-07 (playbook repo, an authoring freeze): the session read the runner's pre-stage guard source, missed the log's operator-gated foreign-staged remedy, and unstaged a peer's staged bytes without direction or a recorded blob id. The bytes survived only because the peer re-staged the same blob later.

**See also:** #191 (dead-residue classification); #290 (pathspec commits land worktree bytes); `docs/history/backlog/2026-11-07-rolling-log-freeze-foreign-bytes-setaside-recipe.md`.

## 447. The Staging Validator's Row Accounting Keys on Exact Cells: Ledger Header, Per-Lens Coverage, Panel-Row Launch Counts

**Principle:** Family A (a parser extracts structure by exact cell or row shape; paraphrase reads as absence or overcount).

**Trigger:** composing a review-staging pair whose attempt ledger, coverage block, or worker counts deviate from the canonical exemplar's shape even slightly (renamed header cell, combined lens list, relaunch rows entered as workers).

**Rule:** three row-accounting keys the validator enforces literally: (1) the Attempt-ledger table's header row is skipped only when its first cell is exactly `Attempt` - a paraphrase like `Attempt id` makes the header parse as a data row and the row-count parity check refuses with a one-row surplus; (2) `inherited_coverage` rows are per-lens - each row names one lens and that lens must appear in `material_lens_set`, so a combined lens value like `architecture, simplification` is rejected rather than split for you; (3) `counts.workers_launched` counts `panel[]` rows - relaunch attempts belong in the coverage `attempts[]` ledger with their `attempt_number`, never as extra panel rows, and the Markdown "Workers launched" line must mirror the panel-row count.

**Why:** witnessed 2026-11-13 (playbook repo, an authoring run's r2 and r3 plan-review pairs composed by hand from a prior passing pair): all three keys surfaced as distinct validator refusals on the first preflight of each record. The repair that stuck was editing the two surfaces (sidecar and Markdown) together in each case, keeping the parity invariants (ledger row count, coverage-line mirror, workers-launched mirror) green in the same edit.

**See also:** #311 (re-derive from raw bytes on first mismatch), #406 (the attempt-ledger extraction terminator; the sibling parser arm), the staging-shape ladder lesson (Fourth witness 2026-11-02; the closed field vocabulary those witnesses pin).

## 462. Added-Lines Gate Hits on Untouched Paths Are Moved-Base Artifacts

**Principle:** Family A (state re-derivation at validation time: the base a diff-window gate is pinned to is itself mutable state under parallel lanes).

**Trigger:** running an added-lines diff gate with `--base <branch>` from an execution branch while peer landings advance that base, and the gate reports violations on paths the branch never touched.

**Rule:** triage the hit against the base first, not the content: re-derive the base (rebase onto the current tip) before judging any added-lines finding; a peer deletion of a tracked file on the moved base makes the local branch's untouched copy read as a whole-file addition, so the file's pre-existing violations are inherited from the base, not authored by the branch. A hit whose path is absent from the branch's own delta is a stale-base artifact by construction.

**Why:** witnessed 2026-11-15 (two concurrent exec carriers sharing one base): one lane's landing deleted a backlog row on the shared base; the sibling branch's added-lines em-dash gate then refused on that row's pre-existing em-dash although the sibling never touched the file; the bounded rebase onto the moved tip cleared the finding with zero content change, and the r2 gates ran clean.

Recurred 2026-11-24 (playbook repo, the state-edit-corruption execution's final-pass boundary): a peer landing pruned the run's own plan prompt entry on the moved base; the branch's `added-lines --base main` em-dash gate then reported the whole deleted entry file as added lines (six hits on em dashes the branch never authored) while every content gate stayed green. The rebase onto the new tip inherited the deletion and the gate returned to exit 0 with no content change; the first red arrived only minutes after a green run, the moved-base signature this lesson pins.

**See also:** #90 (the gate-window honesty family: pin the window, then pin the base), #249 (stale surfaces after a compare-and-swap landing), #457 (a rebase invalidates pre-composed citations; the same moved-base family at the receipt layer).

## 463. Anchored Producers Resolve Relative Refs Against the Primary Checkout

**Principle:** Family A (state re-derivation at validation time: a ref is only as good as the repository root it resolves against).

**Trigger:** invoking the execution-review record producer's range mode from an execution worktree with a branch-relative ref (`HEAD`, a branch name) in either `--range` half.

**Rule:** pass explicit resolved commit SHAs for both range halves whenever the invocation cwd differs from the repository root the producer anchors on; the range arm anchors repository resolution on the output directory (the primary reviews home), never the ambient cwd, so a literal `HEAD` half silently resolves to the primary checkout's tip - the minted digest then covers the wrong delta or the empty-reviewed-scope refusal fires with base equal to head.

**Why:** witnessed 2026-11-15 (exec carrier): minting from the worktree with `merge-base(main, HEAD)...HEAD` produced an empty-reviewed-scope refusal naming both endpoints as the primary's tip; the producer's docstring states the out-dir anchoring deliberately, so the defect is the relative ref, not the tool - re-minting with explicit SHAs resolved it first try.

**See also:** #335 (author validator-valid review pairs from a passing twin, never from memory), #457 (re-derive every digest and identifier from disk at precision-critical steps).

## 465. A Wedged Host Shell Leaves File Tools: Author, Record, Resume

**Principle:** Family A (durability under partial degradation: degrade to the channels that still work and make the residue re-derivable, never claim completion).

**Trigger:** an unattended carrier run on a host whose shell layer hangs past the tool timeout on trivial commands (echo, ls) while the harness file tools (read/write/edit) stay responsive, typically under load from parallel carriers.

**Rule:** author the payload edits through the file tools, gate nothing, commit nothing, delete no tracked record, and stop with an honest report recording each authored path, the owed same-change duties (gates, panel, origin-row deletion, log prune with receipt), and a do-not-redo marker in durable memory; when the shell recovers, re-run the gates, run the review panels, and land each pick as its own commit pair (surface + origin-row deletion, then the log prune with receipt through the ref-bound runner) instead of redoing the edits. Note for that recovery: the rolling-log commit runner refuses a PRE-STAGED log delta; leave log edits unstaged in the working tree and let the runner stage them.

**Why:** witnessed 2026-11-16 (exec carrier bbcaf1d0, 01:00 payload): the shell hung over 40 minutes on `echo` while both picks' edits were authored via file tools; the pause record (paths, owed duties, do-not-redo) let the resumed turn finish the two landings in minutes without re-authoring or double-landing, and the pre-stage refusal shape was hit and identified on the first runner attempt.

**See also:** #457 (re-derive every digest and identifier from disk, never conversation context), #351 (an uncommitted authored edit in a shared primary rides a peer's whole-file commit: the attribution risk the recorded residue avoids).

## 468. Re-Check the Landing Log and Working Tree for a Peer's Race Before Working a Rolling-Log Pick

**Principle:** Family A (a decision input derived once at session start is stale the moment a peer lands; the pick's served-state is re-derived from git at work start, not carried from the survey).

**Trigger:** starting work on a rolling-log entry in a checkout shared with live exec sessions; the entry was surveyed as ready earlier in the same session (or in a prior turn).

**Rule:** immediately before the first owned edit of a rolling-log pick, re-check the destination repo's git log and the entry's region in the log itself: a peer exec session races the same urgency-ordered picks and may have landed the operative change and its closeout between the survey and this session's start. If the entry's receipt names a landing, verify the demanded scope is served on disk (the entry's own verification greps, not the receipt's claims), then complete only the missing remainder; the two sessions' roles resolve by what landed, not by who picked first. Fold only the findings your own focused panel produced: a peer's closeout folds its own panel's lows and never carries yours, so a post-closeout fold commit naming your panel's verdict is the sanctioned remainder, not duplicate work. Path-scoped commits keep the intersection with foreign in-flight work empty.

**Why:** witnessed 2026-11-16 (playbook repo, exec mandate over two same-day entries): both picks were raced. Pick 1's operative re-land landed in this session; a peer session completed the closeout (archived-plan reconciliation, origin-row deletion, entry prune) and folded its own panel's lows, leaving this session's two panel mediums for a separate fold commit. Pick 2 inverted the roles: the peer landed the operative scoping and the full closeout; this session verified the scope served on disk and dispatched nothing. Both entry receipts recorded the raced-closeout shape. Second witness 2026-11-17 (exec mandate, single pick): the exec session detected the race mid-pick; the editing tool's modified-since-read refusal plus a fresh-mtime working-tree diff whose shape matched the session's own entry; the peer's write still in flight, not landed; the session stood down from the pick, committed nothing foreign, and resolved the roles later by git log (the peer landed the pick as 8eac1bf52), the in-flight-write detection shape this Why previously lacked.

**See also:** #88 (same family one layer down: a peer mutation between read and cut inside one session), #358's one-pass locate-and-read (the log-region re-check mechanics), the maintenance shared-checkout collision list (peer sweep of uncommitted files, staged-index races).

## 481. Run the Origins Execution Flip Before the Archive Move

**Principle:** Family A (identity: the flip's witness derives from the plan path argument and the tool verifies that path exists, so the flip is bound to the plan's living path, not its archived one).

**Trigger:** an execution closeout runs the origins checker's `--mark-covered --execution-flip` after `git mv` already moved the plan to the completed directory.

**Rule:** run the execution flip while the plan still sits at its living plans-root path, then move the plan. The checker refuses a moved plan two ways: passing the archived path makes the row's recorded living-path witness read as "a different plan" (`refusing to mark covered: ... first-landed wins`), and passing the recorded living path as a bare string fails the tool's own file-existence check (`plan file not found`, `tool_error`). The flip edits only the backlog row, so running it pre-move is always safe; on the primary-checkout lane (no worktree, no branch) there is no pre-squash rider span, so the pre-move flip composes into the archive commit directly.

**Why:** witnessed 2026-11-19 (playbook repo, a read-only-verification-lane execution closeout): the flip ran after the `git mv` and hit the first-landed-wins refusal; re-running against the recorded living path string returned `tool_error` (file not found); unstaging the move and running the flip at the living path retokenized the row to the covered witness and normalized the plan's `Executed:` header on the first pass.

**See also:** #479 (the `--mark-covered` operand is the plan path), #388 (the flip's scope is the plan's certified origins block), #357 (gate the flip on its stdout lines, not its exit status).

## 502. A Peer Landing That Replaces the Model Supersedes an In-Flight Run's Procedure

**Principle:** Family A (a value quoted from session context is not evidence: the operative rules are re-derived from disk at the point of use, and a peer landing can have replaced them mid-run).

**Trigger:** an execution or closeout in flight on a branch when a foreign tip move lands a coordination-model change: shared files split or deleted, landing, claim, or closeout machinery replaced, skill files rewritten.

**Rule:** before the next operative step after a foreign tip move, re-read the owning skill files from disk (the maintenance skill's router plus the modules it names) and route the run's remainder through the new machinery. Never rebase the old branch onto the new model: its edits target files the new model deleted or split, so the rebase conflicts wholesale. Re-land only what survives: deltas whose target files still exist byte-identically go on a fresh task branch from the new tip (cherry-pick the surviving commits), landed with the new landing command; already-landed content whose homes the new model rewired is the new model's to restructure, never re-landed. Delete the old branch only after byte-verifying every surviving delta landed (diff the file against the new tip). Superseded old-model ceremony state (a withheld marking, a checkpoint) dies with the old placement: report it honestly, never force it through deleted machinery.

**Why:** witnessed 2026-11-22 (playbook repo): a peer landing replaced the coordination model while this run sat between its execution landing and its closeout landing; the closeout's lessons commit was the only surviving delta, re-landed through the new landing script on a fresh task branch after re-reading the five rewritten maintenance skill files per the operator's directive; the old branch was force-deleted only after its surviving file proved byte-identical on the new tip, and the old closeout's withheld complete marking was reported rather than forced. Second witness, same day (the 19:34 authoring carrier's session): the same landing class struck mid-authoring rather than mid-closeout; the run re-read the skill set at the operator's direction, re-keyed its frozen entry's witness to the surviving branch-claim form, and its first landing attempt stopped on this exact lesson race, conceded to the landed record, and re-landed only its distinct deltas (a backlog row and an investigate entry).

**See also:** #423 (re-derive every digest and path from disk before a precision-critical step), #83 (a failed chain probe censors the remaining verification probes; the same re-derive-from-disk family).

## 504. A Session Transcript's Last Text Is Not Evidence of Its Outcome

**Principle:** Family A (a value quoted from session context is not evidence: the operative state is re-derived from disk at the point of use).

**Trigger:** a session-mining or harvest pass classifies a mined session as stranded, unfinished, or dead from its stored transcript alone: the last visible text parts read mid-analysis and no closing report text follows them.

**Rule:** before recording any outcome claim about a mined session (landed, stranded, interrupted), re-derive the outcome from landing evidence, not from the transcript tail: git probes over the session's active window (`git log --since`/`--until` around the session's own timestamps, `--diff-filter=A` on the artifacts it names), the session store's tool-part sequence (the last tool actions, which extend past the last texts), and subagent linkage for dispatched workers. A transcript whose texts end mid-analysis proves only that no closing narrative was written; the durable work may have landed minutes earlier. State the verdict with the probe receipts.

**Why:** witnessed 2026-11-22 (playbook repo, a 24-hour harvest pass reading the same-day 02:00 automation's transcript): the last texts read mid-analysis ("before analyzing, I need to check..."), inviting a false stranded-harvest finding; git probes showed the rows and prompt entries that session authored landed at 02:42 and 02:48, minutes before its quota-wall stop - the tail was the absence of a report, not the absence of landings. The same pass's earlier reading of a second same-ask session's tail had already produced one miscast.

**See also:** #423 (re-derive every digest, path, and identifier from disk before a precision-critical step), #502 (a peer landing replaces the coordination model mid-run; the same re-derive-from-disk family). No instruction-file citation: the consumers are session-mining runs whose duties already live in the maintenance harvest text; corpus-side discoverability only (2026-11-15 orphan-sweep discipline).

## 515. Scope A Qualifier To The Obligation It Governs, Never To A Whole Multi-Obligation Duty Paragraph

**Principle:** Family A (a qualifier binds only the span it scopes; an obligation placed outside the qualifier's reachable states is dead letter, not an exception arm).

**Trigger:** one operative duty paragraph carries several obligations whose enabling states differ (a census report that must land even on a stop, a conversion that requires a usable-allowance reading, a yield that fires exactly when the shared qualifier is false), and a single head-of-paragraph qualifier gates the whole paragraph.

**Rule:** attach each obligation's precondition to that obligation's own sentence; reserve a paragraph-head qualifier for states shared by every obligation in the paragraph. Before landing, walk each obligation against the qualifier's state domain and confirm it is reachable in every state its own text requires: a "still wins" or "still lands" sentence must be reachable in the state that defeats the head qualifier, and when a state defeats the qualifier while the obligation must fire there, move the qualifier down to the sentences that need it. Apply the same reachability walk to obligation modality: an obligation the plan states as an order must land as an imperative, never as a restriction on a pool ("draws only from") that a compliant session can satisfy vacuously by doing nothing.

**Why:** witnessed 2026-11-24 (playbook repo, the authoring-dry-exit-backlog-selfserve execution, Step 1.2b contract-docs review): the new dry-exit duty paragraph scoped its whole application on the quota probe reading continue, while its final sentence required the census report to still land when a low 5h reading wins; the plan's own Terms defined a low 5h reading as the probe not reading continue, so the census obligation was unreachable exactly where the plan required it (Medium blocking). The focused fix moved the probe qualifier onto the conversion sentence alone; the re-review then caught the sibling modality defect (the already-waiting-authoring order carried as a pool restriction), both fixes folding into the task's single boundary commit.

**See also:** #255 (the placement-side reachability genus: a rule is landed only where the surrounding structure lets its operative case reach it; this lesson's qualifier-scoped rule is the trigger-side species). No instruction-file citation: corpus-side discoverability only.

## 516. A Validator-Resolved Header Value Carries Resolvable Tokens Only; Prose Goes Beside The Line

**Principle:** Family A (a field a machine parses token-wise takes only tokens the parser can resolve; human-facing gloss lives in adjacent prose, never inside the parsed value).

**Trigger:** a plan or record header line whose value a gate resolves by splitting on whitespace and checking each token against the repository (a `Cause evidence:` line, a citation or digest line), written with a parenthetical prose gloss after the tokens.

**Rule:** keep the parsed value to exactly the resolvable tokens (`path:line`, bare commit digests, comma-separated with no prose words); move the narrative (what the evidence shows, which commit introduced what) into the body prose that already discusses it, and run the owning readiness gate on the authored bytes before certification, because the failure surfaces at the readiness boundary after review, where it reads as a needs-operator stop instead of a text fix.

**Why:** witnessed 2026-11-24 (playbook repo, this plan's authoring run): the Cause evidence header carried `path:line (the persisted choice ...; commit 013fbfd95 introduced the profile keys)`; `plan_readiness.py`'s evidence resolver splits the value on whitespace and resolves every token, so the gloss tokens failed and the full readiness gate printed `needs-operator: Cause evidence (the does not resolve` after three certified review rounds, at the closeout boundary. The fix stripped the value to the one resolvable `path:line` token; the gate then passed unchanged. Witnessed again 2026-12-06 (playbook repo, authoring run): the value joined two resolvable `path:line` tokens with the prose word `plus`, and the whitespace-split resolver refused on the prose token at the pre-round gate; stripping to the single load-bearing token passed unchanged.

**See also:** #32 (the same machine-resolvable-shape principle for certification seals).
## 517. jq Stage Pipes Forward The Matched Element, And `not` Binds Inside Its `select`

**Principle:** Family A (a pipeline stage's output is the previous stage's own output, not the ambient input; boolean negation applies to the expression it is piped into).

**Trigger:** composing a jq program over a JSON document with array mutations (`map`, `select`, `| update`) in a one-shot targeted edit, especially when the program chain continues past the array stage.

**Rule:** two jq composition traps, both witnessed in one turn: (1) a stage pipe forwards the inner stage's output, not the root document, so `(.children[] | select(...) | mutate) | <later stages>` pipes the single matched CHILD ENTRY through every later stage and the atomic replace writes that entry as the whole file, silently dropping every sibling field; mutate arrays with `(.children |= map(...))` when later stages must still see the root document. (2) `not` belongs inside its `select`'s parentheses: `map(select((X | startswith("p"))) | not)` applies truthiness `not` per element (every JSON object becomes `false`), turning kept notes into booleans; write `map(select((X | startswith("p")) | not))`.

**Why:** witnessed 2026-11-24 (playbook repo, one interactive maintenance turn's targeted scheduler-state edit): both corruptions in one turn, each caught by the pre-edit backup plus post-write verify-and-restore with zero durability loss (state-edit-corruption-inline-recovery-gap plan, origin row docs/history/backlog/2026-11-24-state-edit-corruption-inline-recovery-gap.md; the read-only verifier the plan landed standardizes the check leg). Same family as #216's slice-versus-append keep-cap trap (that lesson pins the trim slice and the post-write count assert; this lesson pins the stage-pipe forward and the `not`-precedence bindings beside it).

## 518. Guard The Shutdown Flush Before Re-Raising A Pinned Exit Code

**Principle:** Family A (identity: a pinned exit contract, exactly one final OUTCOME line and a fixed exit code, is falsified not only by unhandled exceptions on the compute path but by the interpreter's own shutdown-time stdout flush after the handler has already re-raised the code).

**Trigger:** a script whose entry point wraps the whole body to emit one canonical outcome line and pin the exit code (an OUTCOME_CONTRACT executable), invoked by callers that may close the pipe early or run under a dead stdout.

**Rule:** the catch-all's re-raise arm must make the interpreter's shutdown flush harmless before re-raising: flush inside the handler under its own try/except, and on flush failure redirect fd 1 to `os.devnull` (`os.dup2`), so the interpreter's at-shutdown flush of buffered stdout cannot raise BrokenPipeError past the handler and replace the pinned exit code with an interpreter exit (witnessed: 120 post-wrap, bare 1 pre-wrap). Both lines live inside the except block; a bare `sys.exit(3)` or a bare re-raise still loses the race.

**Why:** witnessed 2026-11-24 (playbook repo, the state-edit-corruption-inline-recovery-gap execution): the verifier's `__main__` wrap pinned exit 3 for post-verdict exceptions, but a dead-pipe probe exited 120 with no OUTCOME line (the shutdown flush of the buffered OUTCOME line raised BrokenPipeError after the handler re-raised SystemExit(3)); the guarded flush plus the devnull redirect fixed both probes (dead-stdout usage error exits 3, `--help` exits 0, no tracebacks). Same family as the contract's no-line rule: contract-literate callers read a missing line as tool error, exit-only callers read a wrong code as a success-family value. Fix lineage: r1 F10, r2 F7 (.ai-playbook/reviews/2026-11-24-state-edit-corruption-inline-recovery-gap-code-review-r1.md, -r2.md).

## 520. Scope A Landing's Em-Dash Check To Added-Lines Mode Over Surfaces With Pre-Gate Residue

**Principle:** Family A (a check reads the span the change under test governs: a landing's validation reads the delta the landing authors, never the standing bytes a surface already carries; a whole-file scan over a pre-residue surface tests history, not the landing).

**Trigger:** a landing whose em-dash validation runs the gate's file mode (`check-no-em-dash.sh file <paths>`) over an append-only corpus such as this lessons file, or over any tracked surface still carrying pre-gate residue (lines predating the policy's adoption or its gate) that the landing did not author.

**Rule:** scope that check to added-lines mode against the base (`check-no-em-dash.sh added-lines --base <ref>`), so only the lines the branch adds are read; never run the gate's whole-file mode over an append-only corpus or a surface with standing residue, where it false-positives on pre-gate residue the landing did not author. Whole-file mode stays available over a verified-clean, non-append-only surface; the scoping binds exactly when residue is present or the surface is append-only.

**Why:** witnessed 2026-11-24 (playbook repo, the em-dash policy residue operative sweep): the no-em-dash policy bound generation only (adopted 2026-06-05, commit 6f228dec0), and the gate at birth (added 2026-07-05, commit 380b46fc8) shipped whole-path `file`/`staged`/`touched` modes, with the added-lines mode landing later (2026-09-21, commit 61afbe9c0); no migration ran at adoption, so operative prose untouched since then still carried residue at the sweep's start and any whole-file check over it failed on lines the landing did not touch. The first two commits are the never-treated links: the adoption created the pre-gate residue class and the gate's whole-path birth modes confronted it without treating it, and neither treated the standing corpus.

**See also:** #515 (the scope-matches-the-governed-span genus for duty text; this lesson applies it to a validator's input span). No instruction-file citation: corpus-side discoverability only.

## 521. A For-Loop Whose Body Is Only A Failure-Path Guard Exits With The Last Failed Test's Status

**Principle:** Family A (verify the tool contract before reading an exit code: an exit status is a value the last executed command left, not a verdict the battery intended).

**Trigger:** compressing a canonical multi-gate validation block (for example a plan's Validation Commands) into a single `--test-cmd` string or one-liner, using for-loops whose bodies run only on the failure path (`[ -e X ] && exit 1`).

**Rule:** a loop guard of the form `cond && exit 1` does nothing on the success path, so the loop's exit status is the LAST failed test's status (1), which then poisons an enclosing `&&` chain even when every gate passed; an existence or grep guard inside an `&&`-chained loop carries `|| true` (or if-form) so the success path exits 0, and any compression of a certified battery is verified by running the exact string via `bash -c` before it gates a landing.

**Why:** witnessed 2026-11-24 (playbook repo, exec run): the plan's canonical if-form battery passed GREEN in the checkout, but the landing's first `land_squash` attempt stopped with `tests failed (before the lock)` and no diagnostic output; the compressed test-cmd's gate 3 loop (`[ -e ... ] && exit 1`) returned the failed existence test's status 1 on the success path, skipping the loop tail's echo. The canonical block was correct; the compression introduced the bug. Reproduced via `bash -c`, isolated segment-by-segment, and the corrected compression (`|| true`) re-landed. Second witness, same run (the loud sibling): a gate mis-invoked with a bare path exited 2 and its `&&`-joined echo correctly skipped, but the newline-joined commit after it ran anyway - the #84 class recurring on the same day in the same session; that witness rides #84.

**See also:** #84 (chain a guard to the action it gates with `&&` - the joining direction this lesson's success path must still satisfy), #90 (subcommand-taking gates refuse bare-path invocations loudly - the gate that fired correctly here).

## 531. Classify a Governing Verdict Before Deferring on It

**Principle:** Family A (a verdict's authority is what its own contract
names; when two governing texts conflict, resolve by dates and named
precedence, never by conservative default).

**Trigger:** a session stands down or defers work while a measured capacity
signal still reads usable, and the deferral cites a policy verdict instead
of a named stopping condition.

**Rule:** before deferring on a policy verdict, classify it from its own
contract as lane-stopping or advisory, and stop only on the named stopping
set. When two governing texts disagree at one decision point, surface the
conflict and resolve it by their dates and named precedence, not by
whichever surface is more conservative. When the operating doctrine changes,
re-audit older gating policies that still encode the opposite behavior, or
record the conflict for the change that owns the reconciliation.

**Why:** witnessed 2026-11-25 (playbook repo, a scheduler turn): the usage
probe read continue at 85 percent used, but the account governor's
`constrained` verdict (headroom below its 30-point floor) deferred both
lanes. The probe's own pause gate sits at 90 percent
(`DEFAULT_PERCENT_THRESHOLD`, `scripts/quota_window_probe.py`). The mode
carve-out names only `exhausted` as integrity-stopping. The governor's plan
(2026-09-28, load shaping) predates the standing indefinite-work doctrine
(2026-10-09 onward). That doctrine says work until the window is actually
low, and at the wall arm a successor anchored to the reset. The verdict was
telemetry read as a stop, and the doctrine conflict had never been
reconciled. Fix routed through the landed row and plan entry that retype
the verdicts
(`docs/history/prompts/plan/2026-11-25-governor-constrained-defer-doctrine-conflict.md`).

**Shape trigger:** a deferral whose stated reason is a threshold verdict
(pressure class, load class, risk score) while the direct capacity signal
still reads usable.

**General form:** a verdict is data; only the contract's named stop set
stops. Reaching for the more conservative of two conflicting signals is not
conflict resolution, it is precedence by pessimism.

**See also:** #16 (a stop order suspends the stage it names, not finished
stages' bookkeeping), #129 (re-derive repository state at each acting turn).
No instruction-file citation: the skill-text fix is owned by the landed
plan entry; corpus-side discoverability only.

## 537. Predict a Rebase's Conflicts From Both Sides' Merge-Base Path Sets

**Principle:** Family A (a conflict is a property of the pair of deltas, not of either side alone; predict it from both, never from one).

**Trigger:** refreshing a long-lived branch onto a moved base before a landing, with a pre-rebase check that the peer lane never touched the branch's files.

**Rule:** a pre-rebase conflict prediction diffs both sides against the merge-base and intersects the changed-path sets. Any check that reads the base's current tip content, or compares tip to tip, reports a path both sides independently added as untouched: the path is new on each side, and each side's copy matches its own expectations. When both lanes author new files, enumerate `git diff --name-status --diff-filter=A <merge-base>..main` against the branch's own added paths before rebasing.

**Why:** witnessed 2026-11-26 (playbook repo, an ad-hoc landing): the branch and a peer landing had both added the same backlog row and question files; the untouched check read main's tip and reported the paths clean, and the rebase stopped on add/add. Resolution followed #385 (base bytes taken at the conflict, the branch's own answer and evidence lines verified against main and kept); the detection gap, not the resolution, is this lesson.

**See also:** #385 (resolve the checkpoint-collision add/add with the replayed commit's bytes). No instruction-file citation: corpus-side discoverability only.

## 540. Search Open Plans Before Fixing or Asking About a Defect

**Principle:** Family A (state re-derivation at decision time: whether a remedy is already planned is read from the plans on disk when the decision is made, not from what the deciding lane happened to see).

**Trigger:** a lane is about to fix a defect outside the execution queue (a recovery completion, an ad-hoc change) or to ask the operator how to fix it, for a surface other lanes also run.

**Rule:**
1. Before writing the fix or the question, search the plans root for the surface's path and function names. An open plan's task that already prescribes the remedy is coverage.
2. Covered: cite that plan in the question or the row and link the row to it, or decline the direct fix in its favor.
3. When the direct fix lands anyway, amend the owning plan's task in the same change, or file a row naming the stale task.

**Why:** witnessed 2026-11-26 (playbook repo). One script's memory defect was treated by three lanes in 18 hours: an operator-approved plan task, a recurrence question, and a direct fix. The question was filed within minutes of the plan's landing, and nothing pointed from the defect to the plan. Hours later the operator approved the same remedy in the question's lane, and a recovery completion landed the fix with its own tests. The plan's task went stale: its fail-first step could no longer fail, its test count was wrong, and its implementation step was already done.

**See also:** #250 (re-derive a queued item's coverage at pick time from receipts and claims, where this lesson reads plan text), #424 (a paused run reports its standing resources by path). Instruction homes: `agents/skills/self-heal/SKILL.md` Recovery steps 2 and 3 and `agents/skills/investigate/SKILL.md` Stage 2 (2026-11-26, operator answer Option 1 on the routes question).

## 544. Evidence Prose Pins Measured Values Against Committed Bytes, Never Draft Editions

**Principle:** Family A (precision-critical values are re-derived at validation time: evidence prose that pins measured numbers must pin them against bytes a verifier can reach, or keep the invariant the numbers illustrate).

**Trigger:** a plan or record whose evidence prose pins measured values (digests, byte offsets, counts) that a probe took against the artifact's own then-current bytes while review folds were still expected before landing.

**Rule:** pin evidence values only against committed bytes (cite the commit), or keep the dated invariant the values illustrate instead of the numbers themselves; when folds land after the probe, re-run the probe against the final bytes in the same change and refresh or drop the numbers; a verifier re-deriving a prose-pinned number must reproduce it exactly, and a mismatch stops work per the precision rule.

**Why:** witnessed 2026-11-27 twice in one day (playbook repo): an authored plan's r1 folded its live-store figures to date-stamped form after the values drifted from the growing store, and a second authored plan's r1 caught three probe values (two digests and a span range) quoting a pre-fold draft edition that no committed revision reproduced; both reviews spent a finding class on numbers one fold had already made unre-derivable. The structural claim each probe demonstrated survived in both cases; only the pinned numbers went stale.

**See also:** #423 (re-derive every digest from disk before a precision-critical step), the plan-review record digest re-binding rule in the same family.
## 549. Derive Position Clauses From the Target File's Real Layout

**Principle:** Family A (state re-derivation: a sibling- or memory-derived view of an artifact is not the artifact's state). Shape trigger: an instruction pins an insertion point by named neighbor paragraphs in a file whose current order the drafter has not read.

**Rule:** when a task instruction places new text "between paragraph X and paragraph Y", read the target file and derive the clause from its actual paragraph order before writing it. A sibling file's layout never transfers, and "between" names a range rather than a slot whenever the named neighbors are not adjacent, so state the concrete neighbor and side instead ("immediately after paragraph X, at the block's tail") to make the position single-valued.

**Why:** witnessed 2026-11-28 (playbook repo, plan authoring): a task checkbox placed a new blueprint paragraph between the QUOTA-PAUSE RESUME-ARM DUTY paragraph and the FINAL STEP paragraph, an order taken from the execution blueprint, while the authoring blueprint runs FINAL STEP before QUOTA-PAUSE with two paragraphs between them, so the clause named a three-slot range; four of five review workers flagged it independently and the fold rewrote it to the tail position.

**See also:** #423 (a fold verifies each imported premise against the source), #101 (disk-verify adopted reviewer phrasing). No instruction-file citation: corpus-side discoverability only.

## 550. Plans Judge Green Against Their Recorded Pre-Existing Reds

**Principle:** Family A (state re-derivation: a suite's standing failure state must be re-derived and recorded, never absorbed into an unconditional promise). Shape trigger: a plan promises a validation suite green while known reds stand in it whose repair surface the plan does not own.

**Rule:** when a plan's validation suite carries standing reds whose repair surface the plan declares out of scope, the plan records each red as pre-existing with its owning lane, and its validation command excludes exactly those tests by id with the reason recorded, so GREEN is judgeable as "every other test green, the named reds unchanged" and a whole-suite run never decides it.

**Why:** witnessed 2026-11-28 (playbook repo, plan authoring): the plan's validation block ran the quota-wall doctrine suite whole and its task promised the suite green, but two D-18-drift witness tests were red on main with their repair surface (the directives record) declared out of scope, so execution could reach GREEN only by resolving an out-of-scope drift or by treating red as noise; the testing worker flagged it and the fold recorded the reds as pre-existing, named the owning lane's anchor repair, and deselected exactly those two tests.

**See also:** #473 (a landing that rewrites a byte-pinned witness target joins the constant). No instruction-file citation: corpus-side discoverability only.

## 563. Reducing a Corpus Lesson Retains Its Family Tag Line

**Principle:** Family A (state re-derivation: a mechanical index is re-derived after any transformation of its input bytes).

**Trigger:** reducing a project-corpus lesson to an incident witness while its normative rule moves to a canonical home.

**Rule:** keep the one-line `**Principle:** Family X` tag in the reduced entry, mirroring the existing reduced-lesson exemplar; the corpus validator's family index keys on that line, so a reduction that drops it lands as an `untagged` regression. The plan's validation commands usually index the other corpus, so this regression has no plan gate; catch it by baseline-comparing the corpus index against HEAD before the boundary commit, adjudicating pre-existing reds per #550.

**Why:** witnessed 2026-11-29 (playbook repo, the learn-captures promotion run's Task 1): the first reduction of lesson #161 dropped its Family H tag; the maintenance-corpus index grew 111 to 112 flagged rows with `untagged`, caught only by an out-of-plan baseline comparison, and the single tag line restored the flagged set to HEAD's.

**See also:** #348 (the reduced-lesson exemplar shape), #550 (pre-existing reds adjudication). No instruction-file citation: corpus-side discoverability only (the reduction workflow lives in the plans and learn skills' own steps).

## 564. Rewriting a Pointer-Bearing Line Re-Derives Each Carried Pointer From Disk

**Principle:** Family A (state re-derivation: a path a rewrite copies forward is a value like any other).

**Trigger:** rewriting, reducing, or re-glossing a line that carries file paths or cross-references, wherever the line's new text reuses the old line's pointers.

**Rule:** re-derive every carried pointer against the tree before landing the rewrite; a path valid when the source line was written may have been deleted or moved since (declines, sweeps, renames). Copy the existence check into the rewrite step itself, not a later review round.

**Why:** witnessed twice 2026-11-29 (playbook repo, the learn-captures promotion run): Task 1's rewritten #161 See-also and Task 2's rewritten #162 See-also each carried forward a pointer to a backlog row the 2026-11-23 meta-freeze sweep had moved to `rejected/`; both caught by review as in-diff carve-outs, one changed line each.

**See also:** #398 (describe a pointer's target by reading it), #524 (re-derive references against the run's own rider deletions), #563 (the same run's tag-retention lesson). No instruction-file citation: corpus-side discoverability only.

## 566. New Time Bounds Re-Derive Every Deadline Surface They Compose With and Prove Reachability Inside the Enclosing Ceiling

**Principle:** Family A (state re-derivation: a constant a new mechanism reuses is a value like any other; its consumers are part of the design).

**Trigger:** authoring a plan whose mechanism adds or moves a time bound (retry budget, silence stop, deadline re-basing) against plumbing that already feeds several surfaces from one constant.

**Rule:** before finalizing the tasks, enumerate every surface the existing bound feeds (kill, worker launch, post-hoc label, run-level cancel) and state in the plan how each re-bases; then prove each NEW bound fires inside the enclosing run ceiling (arithmetic against the cap the CLI or config enforces) and pin the cancellation shape for the window between them. A bound that cannot fire is dead code wearing a safety witness.

**Why:** witnessed 2026-11-29 (playbook repo, the flap-retry plan's r1): the plan owned only the shard kill while the 60-second constant fed three surfaces, so a slow green suite would still have rolled up as timeout; the pinned 10-minute retry budget exceeded the run ceiling the CLI caps below 300 seconds, and the pinned 5-minute silence bound was unreachable in every valid invocation. One High finding covered all three; the fold re-based the shared deadline variable and scaled the bound to three cadence intervals.

**See also:** #493 (classify a capped runner's timeout wave before attributing it), #563 (tag retention through reduction). No instruction-file citation: corpus-side discoverability only.

## 601. Derive a Witness's State Enumeration From Its Owning Table; Never Decay a State-Backed Witness by Stamp Age

**Principle:** Family A (state facts re-derive from the owning surface at the point of use; a hand-picked enumeration and a freshness bound laid over a state field are both narrowed copies that silently disagree with the table they summarize).

**Trigger:** authoring or reviewing a liveness witness (a claim-step held test, an adoption or takeover gate) whose predicate reads a runtime state field or a timestamp.

**Rule:** when a witness enumerates a state vocabulary, derive the enumeration from the owning state table in the same change, or defer to it by reference instead of restating values; a subset picked by hand silently excludes states added later or judged boring. And never let a state-backed witness decay by stamp age while any live state in that table can outlast the bound: budget pauses, review waits, and recovery holds routinely exceed fixed windows, so a decay leg frees exactly the live holders the witness exists to protect. Release keys on the state field reaching its terminal value. Reserve freshness bounds for witnesses whose surface carries no state field (an immutable commit or file timestamp), where age is the only signal and its decay is the release mechanism.

**Why:** witnessed 2026-12-03 (playbook repo, an exec run's round-1 contract-docs review): a plan's held-root witness spec enumerated two of the runtime's six states (the three omitted were all live) and decayed the manifest witness after two hours; a budget-paused run writes a live `paused` state, stops refreshing its stamp, and its placement root read free after the window, so a waiting successor could claim and check out over the paused run and the resume would flip the checkout back. The fix widened the predicate to not-terminal per the owning table and removed the decay leg, release keying on the terminal state; the sibling authoring-side witness kept its two-hour decay because a commit carries no state field and commit age is that witness's only release signal.

**See also:** #425 (a freshness decay decides who may adopt, never whether the prior owner died; stale is a timeout, not a liveness verdict), #303 (the reviewer-derived scenario class that caught this: every gate green, the excluded state never exercised). No instruction-file citation: corpus-side discoverability only.

## 602. Anchor a Ledger Append on the Preceding Block's Terminal Line, Never on Its Header

**Principle:** Family A (appends to a block-structured ledger are insertions after the previous record's last line; anchoring on the previous record's opening header lets the "new" block text replace that header and consume the record).

**Trigger:** appending a new record block to a structured ledger file (a manifest, an index, a registry) by string replacement or a block-splice edit.

**Rule:** anchor the insertion on the preceding block's terminal line (its last content line, not its header), and after every append-shaped edit re-grep the ledger for one distinctive line from EACH neighboring record plus the identity header: a header-replacing splice silently consumes the previous record's body or strands the file's identity block below the appended records while every locally-verified byte in the new block looks correct. When the consumption is discovered late, repair by full-file rewrite in canonical order with every digest and row restored verbatim, and record the repair in the ledger itself.

**Why:** witnessed twice in one session on 2026-12-03 (playbook repo, an exec run's session manifest): two successive scope-record appends replaced the previous record's header line, first consuming the Task 3 record body (discovered at the next review, repaired by reconstruction), then stranding the identity block below the scope records with a stale marking line inside the wrong block (found on a parent self-check, repaired by full-file rewrite); the appended blocks themselves were byte-perfect both times, which is why neither failure surfaced locally.

**See also:** #197 (stranded dirt on a ledger-class file: audit a foreign rewrite for dropped rows; this lesson is the same consumption class for an edit this session made itself), #361 (a scripted whole-file transform verifies its anchor matches before writing). No instruction-file citation: corpus-side discoverability only.
## 616. Verify Staged Bytes Before Each Commit on an Actor-Shared Landing Branch
**Principle:** Family A (state facts re-derive from the owning surface at the point of use; a commit's content is owned by the index at commit time, and a branch's exclusivity is owned by the fleet, never by the session that created it).

**Trigger:** chaining the steps of a landing (edit, stage, commit, gate, merge) on a branch or worktree another actor can reach, or reading a mid-sequence gate refusal or status surprise as noise instead of as new state.

**Rule:** two re-derivations, each at the point of use. Before every commit, verify the staged content (`git diff --cached`, then `git show HEAD:<path>` after the commit), never the working tree alone: concurrent staging on the same branch can leave the index holding pre-edit content while the working tree holds the edit, and the commit then records a divergence no working-tree check catches. Between a multi-step landing's steps, re-derive the branch's existence, tip, and cleanliness from disk: an actor sharing the landing can rebase, land, or remove the branch and its worktree mid-sequence. Treat a mid-sequence refusal (a dirty-worktree stop, mass deletions, a missing path) as that re-derivation firing, and reconcile with what already landed on main before replaying anything.

**Why:** witnessed 2026-12-06 (playbook repo, an answered-ask landing on a kept exec branch): while one session recorded a live operator answer, the operator's parallel session landed the identical flow from its own branch and consumed the kept branch and the session's worktrees mid-command; one commit recorded a pure rename carrying the pre-edit blob while the working tree held the edit, the landing gate then refused on the divergent tree, and a later status showed the worktree's files deleted under the running sequence. The race resolved with the parallel landing on main; the losing session verified those landed bytes and reconciled instead of replaying its steps.

**See also:** #468 (the same re-derive discipline one step earlier: before working a pick), #275 (re-pin from the on-disk union under parallel sessions), #564 (re-derive each carried pointer from disk). No instruction-file citation: corpus-side discoverability only.
## 636. No Claim Alone Makes an Entry Available for the Pick
**Principle:** Family A (state re-derivation at validation time: an entry-keyed claim check answers claim holders only; availability for the pick also needs the parallel-lane overlap read, fresh from disk).

**Trigger:** an unattended authoring walk reaches the availability step on an entry with no live claim of its own, while open plans and unmerged execution branches hold overlapping surfaces in flight.

**Rule:** before picking, re-derive overlap from disk with fresh commands: the open plans' declared surfaces and the unmerged execution branches' actual diffs against the default branch. An entry with no branch and no worktree of its own can still be held. An open plan already changes its surface by scope, and a live branch changes it by delta. A plan header can name a surface the branch diff has not reached yet; the declared surface still counts, because the plan is the change. The skip names the holding plan or branch, and the entry stays queued for a later walk.

**Why:** witnessed 2026-12-07 (playbook repo). An unattended authoring carrier's only queued entry had no claim branch and no authoring worktree, so the claim-keyed availability check passed. Two unmerged execution branches were live on the entry's own surfaces: one branch's diff already reached the shared file, and an open plan declared another of its surfaces. Reading the branch diffs and the open plans' headers fresh turned the pick into a named skip and left the walk dry at zero plans. Skipping the disk read would have authored into surfaces two landings were about to move.

**See also:** #250 (pick-time coverage re-derivation in the execution lane; the same family at the authoring pick).

No instruction-file citation: corpus-side discoverability only.

## 665. An Acceptance Bar Must Name the Load Band It Covers and Record the Load Per Run

**Principle:** Family A (equivalence-class coverage: a test pins one cell of an input class, so the bar must say which cell).

**Trigger:** writing an acceptance bar for a test whose result depends on host load or timing.

**Rule:** State the load band the bar covers. Record the load before each run. Count a run only when it starts inside the band, and reset the streak on a run outside it or on a red run. A bar measured in one band says nothing about another band.

**Why:** witnessed 2026-12-16. The same grace-2 code passed five consecutive runs at 1-minute load 8.6 to 32.3 and failed five of five runs at load 75 to 142. The 1-minute load average also lags, so wait for it to fall before the first counted run.
