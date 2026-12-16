## 22. Hold the Merge Lock Across a Landing Commit; a Free-Lock Check Is Not a Hold

**Principle:** Family E (temporal and ordering invariants: the serialization of a
shared-checkout critical section comes from holding the lock across it, not from
checking it beforehand).

**Trigger:** any landing commit that touches a shared-checkout surface (the docs
orphan branch, directives homes, completed-history paths) whose workflow prescribes a
lock acquire before the commit.

**Rule:** acquire the merge lock before the landing commit, in the same ordered span,
even when a status check immediately beforehand shows the lock free. The check answers
a question about the past; only the hold serializes the section against a peer landing
that starts between the check and the commit. A release attempted after an
unserialized landing refuses with no hold to release: the tool error is the witness
that the section ran exposed.

**Why:** witnessed 2026-10-10: a directives-home landing committed first, then
acquired the merge lock; the release refused (no hold), and the free-lock check before
the commit had been treated as satisfying the ordering. No contention occurred, but
the ordering miss was recorded in the run record as the thing to not repeat.

**See also:** Lesson 14 (capture every acquire export; release inside the freshness
window); Lesson 15 (the peer-landing twin of this rule).

## 47. A Structured-Line Transform Replaces Tokens, Never Whole Lines

**Principle:** Family E (make the mechanical check run: a targeted text
transform on structured lines preserves every field of the line it edits).

**Trigger:** flipping task checkboxes (or any status marker) in a structured
record such as a plan file before an archive gate.

**Rule:** flipping a structured line's marker is a substring replace of the
marker token (`- [ ]` to `- [x]`), never a replacement of the whole line with
a bare marker: line-level replacement silently destroys the line's text, and
a checkbox-counting gate passes on the wreckage because the count is
unchanged. Verify the transform with a diff that shows only the marker token
changing per line.

**Why:** witnessed 2026-10-14 (playbook repo): a scripted tick replaced whole
checkbox lines with bare `- [x]`, destroying 8 of 9 checkbox texts in a plan
record; the egress gate passed on box count alone and the destruction was
caught only by the Phase 3 review round, costing a fold round to restore the
texts from the certified bytes.

**See also:** Lesson 42 (a scratch worktree checks out a commit, not your
working tree); Lesson 38 (a gate's refusal cannot ride a pipeline tail).

## 51. Anchor a Scoped Range Edit on a Boundary Proven Unique

**Principle:** Family E (make the mechanical check run: a scripted range
transform is only as safe as its anchor; verify the anchor's uniqueness and
the transform's size signature before committing).

**Trigger:** a script that splices or rewrites a byte range of a structured
document by locating two anchor strings (for example, marking task checkboxes
in a section located via a heading string).

**Rule:** before a scripted range edit, prove each anchor matches exactly one
location (count occurrences first) and prefer task-item boundaries over
section headings, which recur across front matter and body. Then check the
transform's size signature before committing: a splice whose output is much
larger than its input (or whose commit stat reads as pure insertion on an
existing file) is duplication corruption, not an edit; rebuild from the last
good bytes and re-apply with bounded per-task ranges.

**Why:** witnessed 2026-10-15 (playbook repo): a checkbox-mark script took
`index` of `## Evaluation Criteria`, which occurs twice in the plan (criteria
section and a later occurrence), so the computed range was empty and the
script duplicated the file's tail (140 to 210 lines); the corruption was
committed and caught only by the implausible commit stat, then repaired by
rebuilding from the pre-edit commit and flipping boxes in per-task ranges.
Sibling: #47 (line-replacement destroys text; this one is its range-splice
analogue).

## 56. Assert a Span Edit's Internal Inventory, Not Only Its Anchors

**Principle:** Family E (make the mechanical check run: a scripted range
transform is only as safe as its knowledge of what lies between the
anchors; enumerate and assert that interior, not just the boundary
matches).

**Trigger:** a script that deletes or replaces a byte range of a fenced
index document between two heading anchors (for example, pruning one
entry from an instruction-queue file by slicing from its heading to the
next entry's heading).

**Rule:** before replacing the span, derive the expected interior from
the live bytes (list the headings or entries the region should contain)
and assert the extracted span matches that expectation exactly. Unique
anchors (#51) do not bound the interior: an unexpected sibling between
two proven boundaries dies with the span, and on a large file the
few-hundred-byte overshoot hides from any size-signature check.

**Why:** witnessed 2026-10-16 (playbook repo): a prune rider anchored on
the target entry's heading and the next heading, but an intervening
entry sat between them and was deleted with the span; the landing
sweep's prune audit caught the unwitnessed removal and refused the
landing.

**Why (second witness):** witnessed 2026-11-20 (playbook repo, an authoring run's landing prune): the interior expectation was derived from an earlier read of the log and a peer inserted a new entry between that read and the edit, so the span swallowed the peer's entry and the audit refused the unwitnessed removal. The interior must be re-derived from the live bytes at edit time, never carried from an earlier read; the swallowed entry was restored byte-identically from the base commit, and the branch still needed the #57 recomposition (reset plus re-commit) to clear the per-commit flag.

**See also:** #51 (anchor uniqueness plus the size signature), #57 (the
audit that caught it and its history-level remedy).


## 70. Hold a Count-Exact Text Pin's Anchored Phrase to One Line

**Rule:** a text pin that counts exact occurrences of a phrase (a
fixed-string grep piped to a hit counter) breaks silently when the source
reflows the phrase across a line wrap; when a pin requires a sentence or
clause to survive, hold the phrase to one line in the source (or make the
pin line-join-insensitive), and treat a pin that drops from one hit to
zero after an unrelated wording edit as a wrap, not as a removal.

**Principle:** Family E (make the mechanical check run: a check that
cannot see a legal formatting state is a false-alarm generator).

**Trigger:** writing or repairing an occurrence-exact pin whose anchored
phrase can be re-wrapped by documentation formatting.

**Why:** witnessed 2026-10-17 (playbook repo): a docstring sentence was
reflowed during an edit and its pinned phrase wrapped across two lines;
the count-exact pin found zero hits and failed the validation battery
although the sentence itself survived intact, and reflowing to keep the
phrase on one line restored the expected single hit.

**See also:** #67 (sweep every text-assertion layer when retiring
operative text); #64 (never probe pin mutations with an in-place sed).

## 72. An Authoring Landing's Commit Message Can Read Like an Execution Landing

**Rule:** a landing commit whose subject says it "lands" a plan may be the
authoring landing (plan file, origin-row dispositions, prompt-log prune) with
none of the plan's operative files; before inferring executed status from the
subject, check the commit's diffstat for the plan's operative paths. Memory
notes saying "certified-unexecuted" stay true across such a landing.

**Principle:** Family E (make the mechanical check run: re-derive status from
the diff, never from a summary phrase).

**Trigger:** deciding whether a certified plan still needs an execution
dispatch, from history or memory alone.

**Why:** witnessed 2026-10-17 (playbook repo): a commit subject read
"skills: land <plan> (r3-certified ...)" while the diff added the plan file
and six origin-row updates and zero files under the skills tree; the plan's
operative edits were absent from the default branch, and the survey first
misread the plan as already executed before the diffstat corrected it.

**See also:** #43 (a per-call shell resets cwd to the primary checkout, with
the persisted-cwd runtime variant - re-derive from git before judging
drift).


## 76. Prove Past-a-Checkpoint Suite Sections in a Sandbox with a Negative Control

**Rule:** a validation suite that hard-exits at an early failing checkpoint
never executes sections ordered after the blocker, so a newly added section
cannot prove green in-place while a known pre-existing failure stands. Prove
the new section in a throwaway clone of the tree with only the blocker
neutralized, run the suite there for the green outcome, and run a negative
control in the same sandbox (delete the pinned spans, expect exactly the new
pins' failure lines). Record that the in-repo green becomes observable only
after the blocker's sanctioned resolution, and never neutralize the blocker
in the real tree to get the pass.

**Principle:** Family E (make the mechanical check run: a checkpointed suite
is ordered evidence, and proof for a later section needs an isolated run,
not an edit to the failing earlier section).

**Trigger:** a suite exits at checkpoint N and your additions live after N.

**Why:** witnessed 2026-10-17 (playbook repo): a pins-suite addition sat
after a hard-exit checkpoint whose failure was a stale prompt-log entry due
to be pruned at landing; the pins passed via a /tmp sandbox clone with the
stale checker no-op'd, and the negative control failed with exactly the
three new pin names, proving both directions without touching the blocker.

**See also:** #70 (hold a count-exact pin's anchored phrase to one line),
#64 (never probe pin mutations in place).

## 232. Capture Fixture Priors Before Any Test Poisons the Ambient Environment

**Principle:** Family E (temporal/ordering invariants: a state snapshot taken after a mutation is not a prior; capture order and cleanup-registration order decide who restores last).

**Trigger:** a combined multi-suite run fails with one fixed failure set while solo and order-flipped runs are clean; or writing a test that mutates ambient process state (environment variables, cwd) under a snapshot-and-restore fixture harness.

**Rule:** classify first, then order the restore. (1) The alone re-run (#218) separates contention only when the failure set drifts between runs; an identical failure set across repeated combined runs is deterministic, so the next probe is the order-flipped combination. Order-sensitivity plus clean solo runs is in-process state leakage, and the locator is a grep of the preceding suite for ambient-state mutation, not triage of the failing fixtures. (2) A harness that snapshots-and-restores ambient state must capture priors before any test body in the same process mutates that state. A test that must mutate earlier captures the real priors itself and registers its restore before the harness registers its own, so the LIFO cleanup order still leaves the harness's restore as the last write; alternatively the mutation moves after the capture point.

**Why:** witnessed 2026-10-25 (playbook repo, exec run, Task 2): a run-added environment-isolation test set a sentinel GIT_DIR in its setUp before the shared fixture mixin captured priors, so the mixin's teardown restored the poisoned value into the process and every later fixture's git subprocess failed, in wrapper-first combined runs only. Two combined runs produced identical failure sets; solo and reverse-order runs were clean, which ruled out contention and sent the grep to the poisoning setUp.

**See also:** #218 (the alone re-run as contention classifier; this is its deterministic-set sibling), #159 (hermetic fixture env is the inbound direction, host state leaking into fixtures; this is the outbound one, a test's mutation leaking to sibling tests).

## 445. Seeding Accumulation Into an Early-Exit Gate Requires Sweeping Every Pass Arm Below the Seed

**Principle:** Family E (fail-closed conversions: an early-return control-flow shape survives partially under an accumulation rewrite).

**Trigger:** converting a gate whose checks each `return` their own failure into an aggregated-reporting shape by seeding an accumulated problem list, or any edit that makes previously-terminal findings flow past their original return site.

**Rule:** after seeding an accumulator in place of an early return, sweep every remaining exit between the seed and the final return for accumulated-state discards - especially the silent pass arms (`return ok/pass`) that the old early return never allowed the later checks' inputs to reach. Each such arm must report the accumulated problems before its pass (or prove the accumulator is provably empty at that point), and each converted shape gets a regression cell pinning refusal at the combined fixture, not just the isolated ones. The seeded families are the ones the sweep protects; the pass arms that predate the seed were never exercised with them present.

**Why:** witnessed 2026-11-13 (playbook repo, ad-hoc exec run): the plan-readiness gate's sidecar-gate early return was converted to seeding the accumulated problem list, but the extraction-rule step's undecodable-plan pass arm (`except UnicodeDecodeError: return True, None`) silently discarded the seeded stale-digest findings for a date-exempt round - a fail-open window the conversion newly extended to sidecar families, caught only by the focused review panel and folded with a fail-many guard plus a date-exempt regression cell (landing 0376b8135, panel record in the primary reviews home).

**See also:** #441 (an evidence guard needs its counter-arm test - the same coverage asymmetry on the test side), #136 (a fail-open default for the unknown case becomes the common path).
## 500. Keep Landing Subjects Distinct From Payload-Commit Subjects (Historical Grammar Check)

**Principle:** Family E (a landing commit's subject is its landing claim; keep it intentional and distinct from internal payload-commit subjects).

**Trigger:** preparing a landing through `scripts/land_squash.sh land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]` when the branch tip still carries an internal payload-commit subject rather than the intended landing subject.

**Rule:** `scripts/land_squash.sh` no longer checks landing-claim prefixes or accepts a message flag (retired on 2026-11-22 in `e7abdec40`; see Why for the historical prefix contract). Keep internal payload-commit summaries separate from the landing claim by authoring the intended landing subject on the branch tip before invoking `land`, following #574 (the single current reference for tip-subject composition, committed-bytes-only behavior, and stopped-landing consolidation recovery).

**Why:** historical witness 2026-11-22 (playbook repo, execute-plan dead-authoring-carrier-residue-undecayed, recorded before `e7abdec40` later the same day removed `land-worktree --message`, the landing-claim grammar check, and the prune-audit and archive-egress legs): the first landing attempt passed `execution: apply dead-authoring-carrier-residue-undecayed (...)`, the then-active checker warned that the subject matched none of the retired landing-claim prefixes (`plans: file `, `plans: land `, `done: execute `, `execute-plan: land `, `author: land `, `adhoc: land `), and the retry rephrased to `execute-plan: land ...`, after which the landing and the retired pre-compose checks all passed.

**See also:** #85-class (release-summary claims), #50 (compose the landing subject from the live landing contract), #574 (current `land` tip-subject, committed-bytes, and stopped-landing consolidation behavior).

## 507. A File Age Found By Following Renames Is Wrong For A New File That Resembles An Old One

**Principle:** Family E (temporal invariant: a date derived from history must come from identity, not from similarity).

**Trigger:** code derives "first committed on or after X" with `git log --follow` or any rename or copy detection, to decide scope (grandfathering, a time window, an enable date).

**Rule:** rename following matches by content similarity, so a new file whose text resembles an older file takes the older file's date and escapes a date gate. Look the file up by name across the known move targets (the folders a plan moves between), and pin the rule with a test where a new file has the same text as an older one and must keep its own date.

**Why:** witnessed 2026-11-23 (playbook repo, a plan readiness rule): `--follow` was added so a plan moved out of a deferred folder kept its grandfathering; a test whose second plan had the same boilerplate text as the first showed the second plan dated from the first. The fix was a by-name lookup across the archive folders.

**See also:** #508 (the test method that found it). No instruction-file citation: the rule is local to date-derived scope gates; corpus-side discoverability only.

## 560. Re-anchoring Pinned Text Re-runs the Reader's Own Validation Block

**Principle:** Family E (make the mechanical check run).

**Trigger:** a rewrite or re-anchor changes operative text that a durable record validates through substring pins, while the rewrite's own review passes on meaning.

**Rule:** enumerate the pinned text's readers over the whole tree before rewording it; landed records with grep-based check blocks count as readers beside test files. Re-run each reader's block against the new bytes in the same change. A semantic-parity review does not substitute: case normalization, punctuation moves, and spacing changes preserve meaning while silently breaking a substring pin.

**Why:** witnessed 2026-11-28 (playbook repo, execution run): a run re-anchored a rewritten module on another plan's landed text, verified semantic parity, and grepped only the two test suites for pins; the landing plan's archived record pinned five substrings of the same module in its own validation block. The final-pass review ran the record's pins: four passed, one failed on a case flip. Embedding the pinned bytes in a counter-visible sentence restored every pin. Re-witnessed 2026-12-02 (playbook repo, execution run): a review round reworded a protocol step that the run's own plan pinned as an occurrence-exact substring; the fold validated through the generic gates only, and the exit-hybrid round re-ran the plan's check and found it exiting 1 at the fold commit. The repair reverted to the pinned wording, which also resolved the round's redundancy complaint.

**See also:** #70 (a pinned phrase reflowed across lines fails an occurrence-exact pin), #71 (identify the pinned gate invocation before repairing a validator refusal).
## 604. Fold a Migration Branch by Re-Running the Migration, Never by Side-Taking
**Principle:** Family E (earlier events cannot consume later state; recompute preconditions after each input change)

**Rule:** when a landing must fold a branch that rewrote a derived artifact whole-file (a data migration, a generated index) over a base that moved past the merge-base, do not resolve the conflict by side-taking and do not replay the branch's pre-fold derivations: re-run the generating machinery against the base's current bytes in a clean sandbox (a temp git repo, so dirty-tree write-scope gates stay satisfiable), re-derive every value the machinery derives (assigned numbers, violation sets, counts), and verify the fold by re-running the artifact's own equivalence checks; skip replayed commits whose content the fold already carries.

**Why:** witnessed 2026-12-04 (playbook repo, lessons-corpus-family-shard landing): the flipped corpus branch met main's four new legacy lessons; the fold re-ran the migration on main's corpus in a temp repo, and the branch's appended lesson #599 collided with main's own #599 - the re-derived number was #603, invisible without the re-derivation step; the post-fold gate set (129) and equivalence checks re-ran stable before the landing.

**Trigger:** a rebase conflict on a whole-file generated artifact, or a derived identifier that was valid under the old base.
## 606. Enumerate Every Creation Site Before Claiming Teardown Clean
**Principle:** Family E (recompute at the moment of use: a teardown claim is derived from a fresh enumeration of what this run created, never recalled from the two canonical surfaces).

**Trigger:** a run closeout or session tail that must report teardown status after creating state in more than one location class: the worktree registration, the task branch, and temporary sandboxes (scratch directories and scratch git repositories) created mid-run for migrations, folds, or probes.

**Rule:** before reporting teardown clean, enumerate every location class the run created state in and verify each from disk: the worktree list and the branch list for the git surfaces, and the temp parent directory for sandbox residue. Include the sandboxes in the enumeration by name, because they are the easiest class to forget: they never appear in the worktree list, and nothing else sweeps them.

**Why:** witnessed 2026-12-04 (playbook repo, the family-shard run's landing fold): the fold ran a corpus migration inside a scratch git repository created in the system temp directory. The closeout verified the worktree and branch were gone and reported teardown clean, but the scratch repo survived. The residue surfaced only when the operator asked whether all ad-hoc worktrees and branches were removed; answering required sweeping the temp directory to find and delete it.

**See also:** #424 (the report-side twin: a closeout report carries cleanup status and standing state as separate lines, each by path).

## 666. Finish Independent Work Before Stopping for a Decision

**Principle:** Family E (temporal ordering: a stop placed before independent work leaves measurable progress undone).

**Trigger:** a plan's stop rule fires while a decision is pending.

**Rule:** Before stopping, finish every step that does not depend on the pending decision. Then report the stop with the exact blocker, the sources checked, and the next action the decision unlocks.

**Why:** witnessed 2026-12-16. The grace-plan run stopped after the saturated runs stayed red. It waited on the acceptance bar without first classifying the failures or measuring the load-gated runs the bar could use. The operator had to ask why the run had stopped.

## 669. Tick a Check Step Only After the Proof It Names Exists

**Principle:** Family E (temporal and ordering invariants: a record written before the check it claims has run is stale the moment the check changes the state).

**Trigger:** ticking a plan step whose text names a specific check, such as a fresh-context replay, a second reviewer, or a clean-room run.

**Rule:** Tick the step only after the named check's output is in the run log. A same-context run does not satisfy a fresh-context step, and a summary of the check does not stand in for its output. When the check cannot run in the required form, leave the step open and name the gap.

**Why:** witnessed 2026-12-17 (playbook repo, plan test-disputed-review-claims, Task 1): the parent ticked the fresh-context replay step after a same-context replay. The tick was reopened when the review found the gap, and a fresh replay agent was then run.
