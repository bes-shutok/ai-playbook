## 144. A Conditionally Refused Flag's Help States the Exact Trigger Condition

**Principle:** Family C (shared-artifact coordination: the flag's help text is the operator-facing contract and must co-evolve with the refusal condition the same change wires).

**Trigger:** rewiring a CLI flag or source selector so it refuses only when a specific state is in play (for example, when the chain declares an operator-acked row), while it stays legal and inert otherwise.

**Rule:** the help text states the exact condition under which the refusal fires and that the flag is inert otherwise; scope any "absent keeps the default" sentence to the behavior family where it holds, and check the drafted help against the same diff's new pass paths so it cannot contradict them. An unconditional-refusal claim over a conditional refusal reads as a broken flag, not a scoped one.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 2 review): the rewritten flag help claimed an unconditional refusal beside the plan-source selector, and its trailing default sentence contradicted the pass path the same diff added; three of the four review workers flagged the same over-claim, and the fix scoped the refusal sentence and family-scoped the default sentence.

**See also:** #142 (the fail-closed refusal family the help describes), #18 (a gate's refusal message as the authoritative enumeration).

## 149. Check Paren Balance at an Insertion Point Before Adding a Clause

**Principle:** Family C (shared-artifact coordination: an enumeration's paren nesting is part of the operative contract, and an inserted clause inherits the structure at its insertion point, not the level its author intends).

**Trigger:** appending a clause or list item to an existing enumeration in operative prose (skill text, contract docs), where an earlier edit may have left a parenthetical unclosed.

**Rule:** before inserting, walk the target enumeration and verify paren (and bracket) balance up to the insertion line; a pre-existing unclosed parenthetical re-levels the inserted clause into a nested position and mis-attributes it to the wrong enumeration member. Verify end-of-line paren depth is zero at the insertion point, and close a pre-existing imbalance as its own minimal edit in the same change.

**Why:** witnessed 2026-10-20 (playbook repo, corrections-chain Task 3 review): a new write-mode clause landed inside a parenthetical an earlier change had left unclosed at HEAD, nesting the clause one level deep in the write-mode enumeration; one byte closed the imbalance and the clause moved to the enumeration's top level.

**See also:** #144 (the same family's co-evolution rule for a refusal's help text).

## 153. A Shared Kind's Definition Scopes Its Route Requirements Per Family

**Principle:** Family C (shared-artifact coordination: a multi-family kind's definition is the operator-facing contract and must co-evolve with the per-family routing the executable wires; one family's route requirements stated as the kind's requirements strand the sibling route).

**Trigger:** adding a family to a shared kind or mode whose executable resolves each family through a different route (a primary state resolution for one, a turn record or witness flag for the other), and writing the definition paragraph with the new family's requirements stated family-blind.

**Rule:** a definition paragraph over a multi-family kind scopes each requirement to the family whose route carries it, or enumerates every family's route and defers each to its owning contract; when a family is added, re-read the definition against the executable's per-family branches so a requirement only the new family's route holds is not left reading as the kind's requirement. A family-blind definition makes the sibling route undiscoverable: following the text for the sibling family walks into a fail-closed refusal the text never mentions.

**Why:** witnessed 2026-10-21 (playbook repo, corrections-chain operator-ack r1 review): the `operator-acked` row kind's definition in the review-staging contract gained the plan family's state-route requirements (a fixed state selector, a nonempty author session, primary-state resolution) stated family-blind, while the verifier routes only plan-family acked rows to the state route and keeps the code family's turn-record resolution, so following the text for a code-family row walks into a fail-closed refusal with the route undiscoverable, even though the executable gates stayed self-consistent. The family-scoping fix is tracked in `docs/history/backlog/2026-10-21-corrections-contract-doc-residues.md`.

**See also:** #144 (the same family's conditional-refusal help rule), #151 (the sibling-surface sweep this complements), #146 (the refusal wording a stranded route ends in).

## 199. Check a Scope Arm's Reachability Through the Gate's Enumeration Universe Before Writing Its Fixture

**Principle:** Family C (a fixture for an unreachable input shape is dead weight and a false coverage claim; derive fixtures from the enumeration, not the prose).

**Trigger:** writing refusal-arm fixtures from an entry's scope-arm wording (for example "candidates outside the reviews home still refuse") without first reading the gate's candidate enumeration.

**Rule:** before writing a refuse-arm fixture, re-derive from the gate's enumeration code which on-disk shapes can actually enter the uncovered set; when the prose names a shape the universe cannot produce (a candidate class the enumerator filters out), write the nearest reachable refuse arm instead (the same refusal firing from a different qualifying condition) and record the unreachable shape as such, never as covered.

**Why:** witnessed 2026-10-23 (playbook repo): the foreign-by-default entry's "candidates outside the reviews home" refuse arm was unwritable because the claim-or-foreign universe enumerates only the reviews home; the reachable refuse arms proved to be the non-ignored candidate, the owned-arm parity, and the linked-worktree shape, and the worktree cell was written in the outside-home cell's place.

**See also:** #182 (probe the predicate with the real shape), #74 (treat a zero-count success as unverified until the consulted tree is confirmed).

## 202. Grep the Pins and Frozen-Span Suites Before Condensing Skill Prose

**Principle:** Family C (shared-artifact coordination: operative prose and the mechanical pins that quote it must co-evolve).

**Trigger:** paying the anti-growth byte budget, or any condensation, by deleting or rewording sentences in a skill file that a pins suite or a byte-exact frozen-span test quotes.

**Rule:** before removing or rewording a sentence, grep the `scripts/test_*.py` frozen-span and contract fixtures for distinctive substrings of that sentence; take the byte payment from unpinned prose only; run the frozen-span and contract suites on the condensed file before the review round, not after a blocking finding. A pinned carrier that must change is a pin update in the same change, never a silent reword.

**Why:** witnessed 2026-10-23 (playbook repo, semantic-naming plan execution): two consecutive blocking rounds on one file. Round 1 found the condensation had deleted the sentence the pins suite quotes; the round-1 fix restored it and paid the bytes by rewrapping the Boundary rule paragraph, which the frozen-span test pins byte-exact, so round 2 blocked again. Each grep takes seconds; each round cost a fold plus the digest re-bind (#165). Witnessed again 2026-12-05 (playbook repo, twin-sync retirement execution): the plan deleted the dirt-classification sentences from two execute-plan files without sweeping `scripts/test_*.py`; the required-suite contract test pinned the retired sentences as must-exist, three methods went red, and the bite surfaced only at the intermediate review's testing lens (one fix worker plus a focused re-review round). The same grep of the frozen-span fixtures at task validation time would have named the retarget in the task's own change.

**See also:** #140 (a pin quotes the prescribed bytes, so a reword is a pin break), #151 (a contract edit sweeps the sibling surfaces that restate it), and the Skill text anti-growth rules in `AGENTS.md`.

## 206. The Delta Round's Blind Probe Is the Only Instrument Over the Fold's Own Coverage Claims

**Principle:** Family C (verify by execution: a focused review's scope excludes the very claims the fold added).

**Trigger:** closing a focused delta round over a fold diff whose text makes coverage claims (fixture modes, pinned assertions, reachability wording), with the mandatory blind correctness-completeness probe looking like ceremony on an already-clean diff.

**Rule:** run the blind probe on a delta round with full-panel rigor and aim it at the fold's own coverage claims first. The focused panel judges the diff's internal consistency, not whether the coverage the diff promises would actually hold, so a hole the fold itself introduced (a fixture pinned to one landing mode where the sibling mode is the operative one, an assertion that cannot fire in the mode its motivating witnesses used) is invisible to the panel and reachable only by tracing or executing the promised coverage. A non-blocking gap the probe surfaces defers under the minimal-fold doctrine with an execution-time fix note; it is a residual, never a reason to re-fold a diff whose findings are already zero blocking.

**Why:** witnessed 2026-10-23 (playbook repo, authoring run r2): the fold pinned the warning-line fixtures to one landing mode while the plan's own motivating witnesses landed through the sibling mode, leaving that mode's warning arm uncovered; the focused panel rated the gap Low and would have passed it, and the mandatory blind probe surfaced it as its own Medium risk. The probe is the round's only instrument whose scope covers the promise rather than the prose.

**See also:** #74 (treat a zero-count success as unverified until the consulted tree is confirmed; #198 is its collection-count arm), #30 (read the check families before authoring; the same read-the-contract instinct applied to the round's own probe duty).

## 238. A Record Contract Masks Every Field, Not One Named Path

**Principle:** Family C (shared-artifact coordination: a tracked record's content contract is the producer's whole output surface, and a clause binding one field leaves every other field to the writer's habit).

**Trigger:** a tracked ledger or receipt whose header contract says one field is repo-relative (a plan path) while other fields carry command strings, captured stdout, or paths copied from the environment.

**Rule:** write the contract over the whole record: every embedded path, command string, and captured output uses the ledger's placeholder tokens (`<primary-checkout>`, `<source-worktree>`) or a repo-relative form, and the producer step says so. When some receipts already mask and others do not, fix the contract sentence, not only the receipts; the next writer reads the header, not the history.

**Why:** witnessed 2026-10-26 (playbook repo): the certification-seal landing diagnostic ledger's contract named only `plan_path` as repo-relative. Receipts written from the procedure's placeholder commands resolved `git -C <primary-checkout>` to real sibling-worktree paths in six of eleven receipts while five kept the token, and the release privacy gate refused the whole publish until the six were masked. Second witness 2026-11-01 (playbook repo, release of 656 commits): receipts minted after the masking contract landed still carried resolved sibling-worktree paths in seven entries; the header-contract fix bound writers who read the header, not the producer steps minting later legs, so the contract sentence alone did not stop recurrence and the publish gate remained the only working detector.

**See also:** #237 (the commit-time scan that never read the ledger), #148 (a stated shape contract binds the scan to the type level).

## 255. A Requested Clause Landed Inside an Existing Enumeration Must Clear That Enumeration's Governing Conditional

**Principle:** Family C (reachability: a rule is landed only where the surrounding structure lets its operative case reach it; verbatim fidelity to the request is not reachability).

**Trigger:** landing a sentence or clause "beside" or "inside" an existing list, enumeration, or parenthetical whose lead-in carries a `where`, `when`, or `for` conditional, especially when the wording came verbatim from a backlog row scoped to one named span.

**Rule:** before placing the clause, read the enumeration's lead-in conditional and ask whether the clause's operative case (the class of run or landing it governs) satisfies it; when it does not, widen the conditional in the same change (naming the new class and keeping per-item applicability explicit) or scope the clause to its class in its own words. A pre-existing item under the same misfit is evidence that the conditional, not the clause, is the thing to fix.

**Why:** witnessed 2026-10-26 (playbook repo): a receipt-paired-removal clause for the ad-hoc rolling log landed verbatim inside the worktree-first closeout-rider enumeration, whose lead-in named only plan and plan-execution landings; ad-hoc landings, the only class that appends the receipt, could never reach it. Both focused-panel workers staged it blocking; the fold widened the conditional to ad-hoc maintenance landings with a per-class qualifier, which also made the pre-existing origin-row-deletion rider coherent.

**See also:** #199 (a fixture for a shape the enumeration universe cannot produce is dead weight: the same reachability test applied to test fixtures).

## 257. A Dispatch Payload That Restates a Subset of a Standing Contract's Gates Silently De-Scope the Contract

**Principle:** Family C (reachability: a standing contract's machinery binds a run only where the payload the session actually follows lets it reach; an instruction that names fewer gates than the owning contract is read as the complete gate list, not as a subset).

**Trigger:** authoring or executing a dispatch payload (a log entry's prompt field, a task brief, a carrier instruction) for work whose surface already carries a standing contract (a mandatory panel, an isolation standard, a landing route), especially when the payload's gate list was written to be "helpfully concrete" for the specific pick.

**Rule:** a payload inherits its surface's standing contract by reference and may add specificity, never subtract from or shadow it; read any discrepancy as a defect, not permission, and re-derive full duties from the owning contract before starting so omitted steps are never skipped. For entry picks, hand-issued payloads follow the `Prompt entry duties` occupancy rule in `agents/skills/maintenance/decisions.md` (claim-keyed, never file overlap; keep scanning distinct entries and leave shared files to landing's lock and checks).

**Why:** witnessed 2026-10-26 (playbook repo, interactive exec mandate): the picked ad-hoc entry's prompt named exactly three gates (pins suite, em-dash gate, hygiene scan) while the owning ad-hoc arm mandated the focused review panel, the panel receipt, the ad-hoc worktree, and the squash-landing route; the run followed the prompt verbatim and landed with the arm's machinery absent, and the operator corrected it in-session. The fix is emission-side (the investigate contract forbidding shadowing gate lists in ad-hoc payloads) plus a mandate-wording clause; row and plan entry landed the same day.

**See also:** #255 (a landed clause is only operative where its governing conditional lets its class reach it: the same reachability test applied to payload text instead of placed clauses), #199.

## 302. Byte-Payment Deletions in Skill Text Can Trip Count-Pins

**Principle:** Family C (mechanical safety: a text edit that reads as a clean dedupe can be a guarded span's only witness). **Shape trigger:** paying for added skill-text bytes by deleting "equivalent" same-file text, with the hygiene and anchor greps passing.

**Rule:** before paying for skill-text growth with same-file deletions, sweep the deleting target against the `scripts/test_*.py` frozen-span and contract fixtures and run the affected suites at the task boundary, beside the hygiene scan; a span those fixtures pin cannot be a byte-payment source, and the fix is restoring the pinned bytes verbatim and taking the payment from unpinned duplicate text, never editing the pin.

**Why:** witnessed 2026-10-29 (playbook repo, exec run plan-new-plan-seal-anchor): the implement worker paid its +bytes by deleting a rule-6 sentence the pins gate count-gates to exactly 1; the intermediate review caught the red pins gate the implement validation never ran, and the fix restored the span and paid from the Budget-gate stub tail duplication instead.


## 403. A Tracked Durable Row Filed Mid-Review-Loop Forces a Fresh Round

**Principle:** Family C (a loop's freshness gate and its backlog-capture duty interact; file deferrals only at a pre-registered exit boundary).

**Trigger:** an execute-plan Phase 3 (or review-loop) round ends with valid non-blocking findings to defer, and the loop wants both the durable rows and the exit.

**Rule:** before staging the round's record, pre-register the exit policy in the manifest (which residual classes defer, which round is the exit round), and file deferred-findings backlog rows ONLY when no further digest change is needed - because a tracked row changes the branch diff, the code-family digest, and the just-written round record binds the pre-filing digest; the record selector's re-bind grading accepts only comment-only script hunks, so a docs-only additive delta still forces a fresh adversarial round. Fix-in-round beats defer when the finding is cheap text, and a mechanically closed enumeration (an exhaustive call-site sweep) is the closure evidence that stops an inventory-widening oscillation across rounds.

**Why:** witnessed 2026-11-05 (playbook repo, the closeout-clobber-guard-review-residual-trio execution run): the r5 address pass deferred six findings into two tracked rows (commit 479f6b86b), which moved the digest and forced r6; r6's three row-text findings were fixed in 08ead2fe4, moving the digest again and forcing r7 - two extra four-lens waves spent on the interplay. The r7 exit was clean only because the manifest pre-registered "no further tracked changes after the workers launch" and the r7 enumeration was mechanically closed.

**See also:** #397 (same-run witness-strength family: the worker probes that made the deferrals honest).

## 423. A Fold Verifies Each Imported Finding Premise Against the Source

**Principle:** Family C adjacent (evidence and restatement: a staged finding is a claim about the source, and a fold that restates the claim without re-deriving it imports the claim's errors into the reviewed artifact).

**Trigger:** a plan or review fold batch writes a mechanism claim (a function's inputs, a caller's behavior, a field's presence, a call-site contract) that originates from a review worker's report rather than from the folder's own read of the source, or through a session-run probe whose parse path was never checked against the artifact's actual structure.

**Rule:** before writing each folded finding into the artifact, re-derive the finding's load-bearing factual premises from the on-disk source in the same bounded pass: the named function's actual signature and inputs, the cited call sites' actual shapes, and any cross-family claim the fix's wording leans on. A premise the folder cannot verify in one read is either verified with one more targeted read or reworded to the verified subset before it enters the artifact. A hand-built probe is verified as an instrument first: a lookup at the wrong node returns null and presents as absence; a mis-keyed miss is absence in the wrong node, not absence in the artifact. The fold batch also runs the accounting-surface re-derivation (its pinned duty) in the same change; skipping it is the propagation half of the same defect.

**Why:** the dated witness narratives (2026-11-07 through 2026-11-23, three witnesses) moved to docs/history/lessons-narratives.md Lesson #423 (unverified-premise witnesses).

**See also:** #421 (a fold that moves a contract re-derives the far side: this lesson owns the fold's input side, that one the output side), #26 (re-sweep every scope-declaring surface), #418 (check a proposed record shape against its validator before offering it).

## 464. Verify a Demanded Artifact Form Against Its Enforcing Tool, Not the Row's Example

**Principle:** Family C (validation re-derivation: the requirement source's illustrative example is not the acceptance grammar).

**Trigger:** landing a fix whose origin row's Fix shape shows an example form of the artifact it demands (a citation marker, a receipt line, a config snippet) instead of naming the enforcing tool's grammar.

**Rule:** before landing, run the enforcing tool over the authored artifact and treat its exit as the acceptance criterion; when the row's example and the tool disagree, the tool's grammar governs and the deviation is folded with a stated-deviation note in the landing receipt.

**Why:** witnessed 2026-11-16 (exec carrier, the wrong-location disposition-marker landing): the origin row's Fix shape example closed the disposition with a parenthesized path plus a trailing sentence period, but the checker's path-marker grammar requires the line's last non-space character to end the marker, so the example's own form reported one violation; the focused panel ran the checker, simulated its matcher, and caught it pre-landing. The same panel found the row's second demanded surface stale (the cited sibling path had been deleted covered by a landing commit), so the landed form cited the disk-verifiable landing digest instead; the row's operative criterion ("the violation count returns to zero") was met, the example never was.

**See also:** #457 (re-derive every digest, path, flag, or identifier from disk at precision-critical steps), #335 (author validator-valid review pairs, never from memory).

## 466. The Review Seal's artifact Line Carries the Plan Path, Not the Slug

**Principle:** Family C (validation re-derivation: the anchor leg compares the record's identity field against the gate's own operand, so the value shape is the validator's, not the convention's).

**Trigger:** writing a round-close certification seal entry (`.ai-playbook/review-certs/<artifact-slug>.md`) whose file name derives from the artifact slug; the file name suggests the `artifact:` key inside carries the same slug.

**Rule:** the seal entry's `artifact:` value is the repo-relative PLAN PATH (`docs/history/plans/<date>-<slug>.md`), the exact string the staging validator passes as `--source-plan`; `round_start_commit` and `round_close_commit` take full 40-hex ids resolving the plan blob whose bytes hash `round_start_digest`. After writing the seal, re-run the staging validator's `--hard` mode once: its anchor-leg refusal ("the seal entry names artifact X, not Y") names both shapes and is the cheap detector.

**Why:** witnessed 2026-11-16 (playbook repo, authoring certification close): the first seal draft carried the slug, the hard validation failed with the anchor-leg refusal naming both the written and expected forms, and one sed fix resolved the entry (the corrections grading degraded warning from the pre-seal run also cleared). The slug-shaped file name plus the grammar doc's field list made the slug value the natural wrong guess.

**See also:** #465's neighbor evidence (#32's abbreviated-sha degradation is the same family: seal anchors parse strictly), #335 (author validator-valid review pairs, never from memory).

## 467. A Usage-Path Fixture Pins the Enforcement Point's Distinct Error Text, Not Just an Exit Code

**Principle:** Family C (validation re-derivation: the pin must bind to the mechanism it names, and the mechanism is identified by its own message, not by any refusal that happens to satisfy the assertions).

**Trigger:** writing or reviewing a test for a guard that sits behind an argparse mutually-exclusive group (or any earlier failing surface) whose refusal also satisfies the fixture's assertions, or folding a review finding into one.

**Rule:** a fixture for a code-level guard reached through a CLI must assert the target guard's DISTINCT error text (a phrase only that guard emits), and the fixture's inputs must not trip an earlier surface first. An exit code plus a generic fragment (for example "not allowed with argument") is satisfied equally by argparse's group conflict, so deleting the guard under test leaves the suite green - the guard is unpinned while the test reads as coverage. When the earlier surface is unavoidable through the shared argv builder, build that one invocation's argv by hand. The cheap detector during review: run the fixture's stderr through the question "which component printed this line?" - if the answer is not the code under test, the fixture pins the wrong mechanism.

**Why:** witnessed 2026-11-16 (playbook repo, ad-hoc landing's r1 panel): a fixture for a new certified-range/range exclusion passed `--plan` through the shared argv builder alongside `--range`, so argparse's pre-existing plan-vs-range group fired first and its message satisfied the assertions; the new guard was deletable with zero red. Verified by probe: the guard refused correctly when reached, so the defect was purely the fixture's. Folded with the fixture rebuilt to omit `--plan` and assert the guard's own phrase.

**See also:** #464 (verify a demanded artifact form against its enforcing tool - the same misbind one layer earlier, at artifact form instead of enforcement point), #175 (a landing-time gate as the mechanical catcher for a silently skipped invariant; here the panel is the catcher because the guard has no landing-time audit).

## 469. A Companion Pin Needles Each Operative Duty Clause, Not One Distinctive Tail

**Principle:** Family C (validation re-derivation: a drift guard covers the span's obligations, not a memorable fragment; one needle per duty clause, not one per span).

**Trigger:** writing or reviewing a companion pin for a multi-clause prescribed span (a duty clause plus an advisory-posture tail, or a routing clause plus a filed-form template); the drafted needle picks the most quotable phrase.

**Rule:** when a span carries several independent obligations, the companion pin aims one needle at each obligation-bearing clause, not only a distinctive tail: a single tail needle catches total removal but passes a silent edit that drops or inverts a duty clause while preserving the quotable phrase. Cheap review probe: for each clause of the span ask "if this clause were deleted, would any pin go red?" - a no is a coverage gap. Count-shape (`grep -oF | wc -l -eq 1`) per clause keeps duplication tripping as drift too.

**Why:** witnessed 2026-11-16 (playbook repo, shared-seam re-land's focused design panel): both landed pins needled only the posture tail and the filed form; the panel priced the adjudication-duty clause and the routing clause as deletable with the suite green, and the fold added the two duty needles. Sibling: #467 pins the enforcement point's distinct error text - the same misbind class one layer up, at span coverage instead of mechanism identity.

**See also:** #467, #175 (a landing-time gate as the mechanical catcher when no panel runs).

## 519. A Design-Input Record's Mechanism Wording Is Not The Cited Machinery's Contract; Author From The Cited Bytes

**Principle:** Family C (evidence and restatement: a design-input record's mechanism paragraph is a claim about the cited machinery, and verbatim-pinning that claim into operative plan text without re-deriving it from the cited surface's bytes imports the claim's errors into the artifact the approval instrument covers only in scope).

**Trigger:** authoring a plan from a prompt entry, origin row, or answered question whose design content names a machinery surface (a ladder rung, a state-file field, a recipe bullet) with its own operative wording, especially when an operator approval or admission witness makes the entry read as settled and the plan prescribes verbatim-pinned duty text.

**Rule:** before pinning verbatim text, read the cited surface's own bytes and key the prescription to the machinery's actual contract (its gate wording, its decision-type keying, its field name, its rung name); the approval instrument approves the scope, never the mechanism citation; when the entry's wording and the cited bytes disagree, the bytes win, the plan records the deviation beside its assumptions with the true basis, and review findings converging on the same mismatch from independent workers are a signal the drift entered through the design input, not through any one worker's misreading.

**Why:** witnessed 2026-11-24 (playbook repo, the quota-pause-self-resume-arm plan's first review round): the design-input entry and the origin row both prescribed the reduced-toolset park as the re-arm-intent park, while the dispatch ladder's Reduced-toolset terminal rung keys the parked intent by decision type (a dispatch decision parks the dispatch intent; a re-arm decision parks the re-arm intent), and three independent review workers converged on the mismatch as blocking; the fold re-keyed the duty to the rung's own rule, corrected the Terms and assumption bases, and left the history records untouched. The witnessed parks behind the entry were re-arm decisions, which is why the entry's wording had been right for its own witnesses and wrong for the plan's scenario.

**See also:** #423 (the review-fold species of the same family: a fold verifies each imported finding premise against the source; this lesson is the authoring-side species, where the imported claim is the design input itself).

## 526. Sweeping A Retired Model's Retained Sentences: An Edited Bullet's Untouched Clauses Still Carry The Old Shape

**Principle:** Family C (shared-artifact coordination: retiring a model in duty text invalidates the old model's retained sentences elsewhere in the same bullet, its governing sibling bullet, and the same file's discipline clauses, even where every clause the plan names was rewritten; the duty text co-evolves as a whole or the file contradicts itself).

**Trigger:** executing a plan task that restructures duty text (a re-arm ordering, a delete-first shape, a dispatch model) by editing the clauses the task names, especially skill-text plans whose validation is grep pins on the new phrases, which cannot see a retained old-model sentence the pins do not quote.

**Rule:** after the named clauses are edited, sweep the whole edited file's retained text for the retired shape's vocabulary (its ordering claims, its target enumerations, its warrant clauses) and reconcile every hit in the same task; a retained sentence contradicting the new model is a blocking review finding whose fix lands post-hoc and costs a focused re-review round; the review's own interim-state list (surfaces later tasks own) is the exemption set, not a general pass.

**Why:** witnessed 2026-11-24 (playbook repo, the loop-parent-indefinite-backbone plan Task 1): the implement worker rewrote every clause the task named, yet the intermediate review returned two blocking findings of the retained-old-shape class (a retained listing-discipline sentence contradicting the new unconditional verify listing; the governing hygiene bullet still ordering delete-first targeting of the verified standing parent) and the focused re-review returned two more of the same class (a retained deferred-delete ordering sentence; an old-model warrant clause), all four inside the two bullets the task edited; the grep pins stayed 5/5 green throughout, so the task's validation set saw none of them.

**See also:** #519 (the authoring-side species: a design input's mechanism wording is not the cited machinery's contract; this lesson is the execution-side species, where the machinery's new contract strands the file's own retained sentences).

## 528. Backfill the Backing Question File at Authoring Time

**Principle:** Family C (shared-artifact coordination: the readiness gate binds a plan to its backing question file at authoring time, so the plan and the file must co-evolve inside the authoring phase, not across phases).

**Trigger:** authoring a plan whose Resolution names an operator decision (a question file under `docs/history/questions/` backs it) while the file's `for:` list update is scheduled as an execution task of that same plan.

**Rule:** stage the backfill (the authored plan path joining the question file's `for:` list) in the authoring phase, before the first pre-round: the readiness gate's decision check exact-matches the authored plan path against that list at authoring time, so a backfill scheduled as an execution task refuses the run before any execution session exists. When the plan lands under a different date than the emitting entry anticipated, replace the stale `for:` entry with the landed path in the same authoring session, before the first pre-round.

**Why:** witnessed 2026-11-25 (playbook repo, the emission-alignment plan authoring run): the backfill was originally execution Task 3, but the pre-round's decision check could not pass until the authoring session applied the backfill itself, and the tasks were restructured mid-run; the two 2026-11-24 runs in the same family show the same fix-up applied post-hoc, which is the cost this ordering removes. Re-witnessed 2026-11-29 (the finished-run-residue-disposition authoring run): the same needs-operator pre-round refusal on the unbackfilled answered question; the authored plan path joined the `for:` list on the authoring branch before the re-run. Re-witnessed 2026-12-02 (the plans-router-enumeration-drift authoring run): the first pre-round refused with the same needs-operator message naming the unlisted plan; the authored plan path joined the question file's `for:` list on the authoring branch before the wip commit.

**See also:** #386 (the pre-round probe belongs before round one; this lesson names one dependency the probe exposes that only an authoring-time edit can satisfy). No instruction-file citation: corpus-side discoverability only.

## 567. Ad-Hoc State Readers Mirror the Canonical Shape Guards

**Principle:** Family C (shared-artifact coordination: the scheduler state file is written by several sanctioned writer classes, so every reader tolerates the shapes all of them emit, not the shape the current task emits).

**Trigger:** writing ad-hoc one-shot Python that reads a scheduler-state collection (`notes[]`, `children[]`) while surveying or mutating the shared state file.

**Rule:** before the first read of a shared-state collection in ad-hoc code, copy the collection-entry guard from a canonical reader (`isinstance(entry, dict)` plus continue, as the collection readers in `scripts/rearm_on_touch.py` carry) instead of assuming the homogeneous shape the current write emits. The file legitimately carries heterogeneous entry shapes across writer classes (structured dict entries beside pipe-format one-line strings), so a bare `entry.get(...)` loop crashes with AttributeError on the first foreign shape a peer wrote.

**Why:** witnessed 2026-11-29 (playbook repo, an interactive authoring turn's in-session state append): the ad-hoc read-mutate script assumed dict entries in `notes[]`, a peer-written pipe-format string entry raised AttributeError, and the write was re-derived from disk under the lock with the isinstance guard added. Re-witnessed 2026-12-06 (playbook repo, an interactive dual-mode run's in-session state rewrite): a notes[] rewrite crashed the same way on a legacy plain-string entry (attribute access on str) before the atomic replace, the lock released cleanly with no partial write, and the retried write isinstance-guarded the mixed entries; the closeout verify then adjudicated per-identity against the pre-edit baseline.

**See also:** #265 (lift every literal from the live artifact; this lesson is the reader-side runtime species of that family), #517 (the jq stage-pipe species on the same file). No instruction-file citation: corpus-side discoverability only.

## 568. Re-Verify the In-Flight children Entry Before the Outcome Write

**Principle:** Family C (shared-artifact coordination: between the two writes of an in-session write pair, peer writers run their own trims, so the first write's entry is not guaranteed to survive until the second).

**Trigger:** completing the second write of an in-session pair against `children[]` (the outcome or completion entry) when the first write appended the in-flight entry earlier in the session.

**Rule:** under the write lock, re-read `children[]` and locate the session's own in-flight entry before writing the outcome; when the entry is gone (a peer's keep-last-20 trim evicted it), append the terminal entry fresh instead of mutating a ghost, and report the outcome write as an honest degradation of the pair. The post-write count assert (#216) checks the cap, not cross-writer survival.

**Why:** witnessed 2026-11-29 (playbook repo, the same authoring turn): the in-session children entry appended at authoring start was evicted by a peer append's keep-last-20 trim before the closeout outcome write; the outcome write re-appended a fresh terminal completion entry under the lock.

**See also:** #216 (slice the trim list, not the appended element; the cap assert this lesson extends). No instruction-file citation: corpus-side discoverability only.

## 569. Probe the Claim Surfaces for a Detached Leg Before Resuming a Compacted Run

**Principle:** Family C (shared-artifact coordination: a session's detached background leg keeps mutating the run's claim surfaces after the interactive thread compacted, so two actors can hold one run at once).

**Trigger:** resuming, reporting on, or disposing a run whose dispatch entry is nonterminal after a compaction or session boundary; any first write on that run's branch, worktree, review records, or state entry.

**Rule:** before the first write on any of the run's surfaces, probe for live peer progress (branch head movement, new files in the run's review or staging directories, lock state) over a bounded window instead of trusting the last recorded state; while a peer leg shows writes, hold single-writer discipline: observe, never write on the claim surfaces, and converge on shared record surfaces (one verdict record both actors append to) rather than parallel ones; take over the tail only when the peer's inter-write silence exceeds its own observed rhythm. Poll keys on head position and file presence, not commit dates: an amend preserves the author date, so timestamps lag wall clock.

**Why:** witnessed 2026-11-29 (playbook repo, the resumed in-session authoring run): the compacted session's detached review leg kept executing the run (a review record, a fold commit, three rider commits, a verification section appended to the shared verdict record, the landing, and the teardown) while the resuming thread ran its own review panel; the thread detected the leg by polling the branch head and the reviews directory, held off all claim-surface writes, landed its merged-findings record into the same round file the leg then verified, and the run completed with no double writes.

**See also:** #568 (the write-side sibling: re-verify the in-flight children entry under the lock), #570 (the report-side sibling this reconciliation fed). No instruction-file citation: corpus-side discoverability only.

## 570. A Closing Disposition Reads the Live children Entry, Not Earlier Decision Strings

**Principle:** Family C (shared-artifact coordination: the state file's decision strings and an in-flight dispatch entry describe the same lane at different instants, and only the entry's outcome field is live).

**Trigger:** reporting, deferring, or re-deciding a lane while any `children[]` entry for that lane's target is nonterminal; quoting a recorded decision string in a report, a directive reply, or the next turn's reasoning.

**Rule:** before reporting a lane as deferred, parked, or landed, re-read the `children[]` tail and derive the disposition from the matching entry's outcome and progress fields; when a recorded decision string contradicts a live in-flight entry, the entry wins, and the report names the contradiction instead of repeating the stale string. A turn that converts a recorded deferral into an in-session run updates the decision string in the same write pair, so no surface carries the stale wording after the turn ends.

**Why:** witnessed 2026-11-29 (playbook repo, the same resumed authoring run): a turn deferred the lane on a quota pause, a later directive converted it to an in-session run, and the decision string kept the deferred wording; the operator's next directive quoted that stale string, and the resuming turn had to reconcile the contradiction against the in-flight entry (the surface the skill's reader arms match on) before acting.

**See also:** #568 (the write-pair sibling), #569 (the detached-leg probe this reconciliation fed). No instruction-file citation: corpus-side discoverability only.
## 587. Repair a Peer's Schema-Invalid State Entry Inside the Same Locked Write

**Principle:** Family C (concurrency: a post-write verify refusal under the fleet can be a peer's malformed entry, not your own edit).

**Trigger:** a locked scheduler-state write whose verify fails because a concurrent peer's `children[]` entry lacks the schema-required keys.

**Rule:** treat the refusal as bounded repair, not a stop: re-run the locked write from a fresh under-lock read, backfilling the peer entry's missing required keys with timestamp fallbacks, never deleting or reordering the peer's entry; re-verify and record `repaired=N` so the next writer knows the file's repair history.

**Why:** witnessed 2026-12-03 (playbook repo, authoring run): a completion write's verify failed on ten findings because a concurrent peer session had appended a `children[]` entry without the schema-required keys; the same locked write backfilled them (`repaired=1`), the re-verify passed, and the run's three later writes reused the backfill path cleanly (`repaired=0`).

**See also:** #371 (a shared JSON state file's element shapes are the last writer's), #517 (jq stage-pipe and `not`-precedence traps corrupting targeted state edits).

## 590. Derive a Shared-State Entry's Key Template From the Same-Kind Exemplar

**Principle:** Family C (shared-artifact coordination: the scheduler state file carries several sanctioned entry kinds, so an appender's template comes from the newest entry of its own kind, not from the collection tail).

**Trigger:** appending a typed entry to a shared-state collection (`children[]`, `notes[]`) when the collection's last element was written by a different writer class.

**Rule:** under the write lock, locate the most recent entry of the same kind and copy its key set and value forms as the template; never clone the collection's last element. Before releasing the lock, diff the appended entry's keys against that same-kind exemplar.

**Why:** witnessed 2026-12-03 (playbook repo, an authoring run's in-session state append): the append script cloned `children[-1]`, a peer exec entry, so the new author entry carried exec keys (an exec-shaped `progress_mark`, the peer's `outcome_reason`, a stale `requested_at`); the run's post-append verify caught the shape, and a second locked targeted edit replaced the entry with one matching the prev-author key set. The consumer side of the same entry is #587's witness. Witnessed again 2026-12-09 (playbook repo, a context-wall closeout write): a successor entry composed by hand from a truncated exemplar dump missed a required key. The write lock's pre-write key validator refused before the atomic replace, so the state bytes stayed untouched. The retry copied the exemplar's full key set and passed. The pre-write refusal is the cheap failure direction: a post-write verify miss costs a second locked edit, a pre-write refusal costs only the retry.

**See also:** #567 (the reader-side sibling: tolerate every sanctioned shape), #587 (the consumer-side repair sibling: backfill a peer's schema-invalid entry), #568 (re-verify the in-flight entry before the outcome write). No instruction-file citation: corpus-side discoverability only.

## 612. Resolve a Lean-Check Question Through Its Payment Option
**Principle:** Family C (a question file carries its own resolution paths;
the answer field records operator words verbatim, never an interpretation).

**Trigger:** a landing refused by the lean check parks on an A5 question, and
the operator later directs completion interactively without naming an option
("can you complete these?" pointing at the kept worktree).

**Rule:** read a bare completion direction as authorization for the
question's own payment option, not as the approval answer. Pay the measured
excess through same-file tightening, rerun the refused gate, run the
question's required review round, and land with the original claim restored.
Record the operator's verbatim words in the answer field plus a Resolution
section for the disposition. Never flip the plan header to `Resolution:
operator` on a payment path: that flip asserts approved growth, and a
payment authorizes none. A question's post-answer mechanics bind the option
that needs them.

**Why:** witnessed 2026-12-06 (playbook repo, a quota-governor landing parked
on its lean-check question): the payment option closed the +15-line refusal
at net -2 harness lines with a two-worker review round at zero blocking, and
the landing passed the lean check on its own; the approval arm would have
authorized growth the payment made unnecessary.

**See also:** #242 (size a byte payment before drafting), #528 (backfill the
backing question file), #532 (lean-check active path).

## 631. A Pipe Inside a Code Span Still Splits a GFM Table Cell

**Principle:** Family C (contract coherence between the writer and the reader of a shared artifact: the table grammar is the reader's contract, and cell content must honor the delimiter rules even inside markup spans).

**Trigger:** writing or reviewing a markdown table row whose cell text quotes an enumeration, a set, or any pipe-shaped token inside backticks.

**Rule:** Never leave an unescaped pipe inside a table cell, even within a code span: the table parser splits cells on every pipe and code spans do not shield it. Reword the enumeration with slashes or words, or escape the pipe. Verify after writing that every row of the table parses to the header's column count.

**Why:** witnessed 2026-12-06 (playbook repo). An upstream-catalog adoption row quoted a status enumeration inside a code span; the row rendered as four cells against a three-column table, caught by review and repaired by rewording the enumeration with a slash.

No instruction-file citation: corpus-side discoverability only.
## 632. An In-Chat Sanction Routes to Payment or an Ack-Surface Plan
**Principle:** Family C (payment coherence: a growth gate's verdict consumes only what its counter reads; an approval no flag, file, or record carries leaves the verdict unchanged, so the sanction must route into a form the gate already accepts or into a plan that adds the input).

**Trigger:** an operator approves net growth in chat for a lane whose lean or byte gate has no operator-ack surface, while the lane is blocked on that gate.

**Rule:** treat the in-chat approval as routing, not payment. Land only by paying the growth in the same commit in the units the gate counts, or park the landing and open a small plan that adds an explicit ack surface mirroring an existing operator-ack pattern. Never edit the gate mid-lane. Record the approval verbatim on the run's durable state surfaces so the consuming carrier can act on it.

**Why:** witnessed 2026-12-06 (playbook repo). The operator approved a one-line net growth for a parked landing, but the lean-check counter reads only diff lines and carries no ack flag or ack file, so no mechanical input path existed; the gate stayed unedited under bounded repair, the approval was recorded verbatim on the state surfaces, and the landing routed to the next carrier pending byte payment or the ack mechanism.

**See also:** #242 (size a byte payment before drafting), #532 (lean-check active path).

No instruction-file citation: corpus-side discoverability only.
## 633. Measure a Payment Locus's Removable Budget Before Pinning the Wording
**Principle:** Family C (payment coherence: a byte-payment clause binds the wording to a locus only if that locus's meaning-preserving removal budget covers the addition; the budget is measured from the bytes, never assumed from the region's apparent size).

**Trigger:** drafting or folding an anti-growth payment clause that names where the payment comes from (a region, an example block, a file), especially when the addition lands inside semantic JSON or a worked example.

**Rule:** before pinning a locus into the payment wording, measure the locus's meaning-preserving removable bytes against the addition's cost; a semantic JSON or example region carries near-zero slack. Split the locus when the region is semantic: pay the line half by an in-region meaning-preserving physical-line merge, and the byte half by meaning-preserving deletion anywhere in the same file, or widen the locus to file-wide. Verify the folded wording with fixtures in both directions: a payment that removes nothing must fail the net counter, and a conforming payment must pass it.

**Why:** witnessed 2026-12-06 (playbook repo). A plan's payment clause pinned both halves to a canonical-example JSON region whose removable budget sat far below the added key line's cost; the focused review round refused it, and the fold split the locus into an in-region line merge plus a file-wide byte clause, which direction probes then verified payable with margin.

**See also:** #242 (size a byte payment before drafting), #532 (lean-check active path).

No instruction-file citation: corpus-side discoverability only.
## 637. A Fold Runs the Verification It Adds
**Principle:** Family C adjacent (evidence and restatement: a fold that adds a verification command writes a runtime-behavior claim, and a claim about how a command behaves is verified by executing it, never by reading it).

**Trigger:** a review fold or plan edit adds or reshapes a validation command, gate line, or probe, and the folder certifies the change by static reasoning (source reads, predicted pass and fail counts) instead of running the command in the environment the certification describes.

**Rule:** before certifying such a fold, execute the added command once and record the observed exit status and counts; a source read verifies static structure only and is never evidence for a runtime-behavior premise. When the command can fail for reasons outside the change's scope, the same edit scopes the invocation to the surfaces the change binds, or names the expected-red state and its parked repair, so the consumer's run is not the first execution.

**Why:** witnessed 2026-12-07 (playbook repo, a plan-review fold): a fold added a focused-suite leg to a plan's validation block and certified it by reading the suite's source; the next round's blind probe executed it and found the suite red at base on an out-of-scope directives record, so the closeout gate could not exit 0. The repair scoped the invocation to the two tests that read the touched surface and named the base-red cause beside it.

**See also:** #423 (a fold verifies each imported finding premise against the source; that lesson owns premise re-derivation by read, this one owns added-verification execution), #421 (a fold that moves a contract re-derives the far side), #633 (measure a payment locus before pinning the wording).

No instruction-file citation: corpus-side discoverability only.

## 651. Adjudicate a Structurally Exhausted Byte-Payment Reservoir in the Landing Record

**Principle:** Family C (payment coherence: a byte-payment duty binds a change to measured bytes; when parity is unreachable, the shortfall itself needs a record, never silence).

**Trigger:** editing capped operative text whose deletion reservoir is structurally exhausted (pinned spans, contract fixtures, and already-trimmed provenance leave no unpinned bytes), so the change cannot delete equivalent bytes in the same edit.

**Rule:** when parity is unreachable, carry the shortfall openly: record the per-file arithmetic (added bytes, deleted bytes, ceiling, residual) in the landing commit message. Route the residual through the focused review panel as an adjudicated non-blocking finding. Treat the budget gate's advisory ratchet rows as growth-watch, never a review-time blocking input. Never leave the shortfall implicit, overstate the figures, or edit the gate to admit the change.

**Why:** witnessed 2026-12-09 (playbook repo, a three-file maintenance-module change): every touched file held only pinned or load-bearing prose, and the honest net residual exceeded what further trimming could pay. The panel accepted the residual as gate-green growth-watch with the arithmetic carried in the commit messages. One landing subject overstated its payment figure and the corrected number went into the review record instead of the rounded one.

**See also:** #633 (measure a payment locus before pinning the wording), #242 (size a byte payment before drafting), #575 (char-level measurement for bytes-priced duties).

No instruction-file citation: corpus-side discoverability only.
## 654. A Batch of Exact-String Deletions Re-Validates Each Anchor Against the Text Its Own Batch Has Mutated

**Principle:** Family C (payment coherence: a byte payment's deletion anchors are load-bearing edits, and an anchor validated before earlier deletions in the same batch fired is validated against bytes that no longer exist at edit time).

**Trigger:** paying a byte debt with a script or edit sequence that applies several exact-string deletions to one file in order (the commit-body inventory pattern), especially when one deletion's disambiguating punctuation or clause is another deletion's target.

**Rule:** apply each deletion with its occurrence count asserted against the text as mutated by the batch so far (assert-then-replace, never a blind replace-all), anchor each deletion with enough neighborhood context to survive earlier deletions in the same batch, and close the batch with a seam sweep over the junctions the deletions created (`,;`, `;;`, `;)`, a dangling colon before a closer) plus a re-read of each edited region before the write; the net-byte measure then lands on text that actually reads.

**Why:** witnessed 2026-12-09 (playbook repo, a plan-execution byte payment over the registry consult bullet): a 13-deletion payment script asserted each anchor's count against the pre-batch text; an earlier deletion removed the trailing comma that disambiguated a later anchor, so that anchor (a payload spec) matched the only remaining occurrence, the authoritative child-payload definition, and would have destroyed it. The assert-before-write ordering stopped the bad write and the repair restored the clause. Two deletion seams (`,;`) from the same batch survived into review and folded as a Low finding. See also #651 (reservoir adjudication) and #596 (run a pinned text gate on current bytes before pinning).

No instruction-file citation: corpus-side discoverability only (See also lines to #651 and #596).

## 656. A Shared-Selector Membership Widening Pins Every Pre-Existing Arm, Not Only the Added One

**Principle:** Family C (shared-artifact coordination: a shared dispatch line serves every member in its set, so widening the set is a change to each existing member's guarantee surface, and their pins must co-evolve with the line).

**Trigger:** a plan replacement rewrites one shared line that selects or configures several members (an agent tuple, a feature set, a routing membership) to add a new member, and the plan prescribes fixtures or pins only for the added member's path.

**Rule:** when the replacement widens the membership, prescribe (or the reviewer demands) a witness for every pre-existing arm the same line already carries, proving each old member's outcome still flows after the rewrite; the cheapest form is one runner-level or entry-level test per old arm, or an explicit mutation check that reverting each old member's membership fails a named assertion. A pin set that covers only the new arm leaves every old arm one careless edit away from silent loss, and no gate notices. Enumerate the line's distinct outcome properties beside its arms (per-arm delivery, cross-member attribution, ordering): each property the line decides needs its own witness, because pinning every arm still leaves a shared-state refactor (one list hoisted out of the loop) green.

**Why:** witnessed 2026-12-09 (playbook repo, session-rem notes-channel plan): Replacement 4 rewrote the shared runner line from a zcode-only membership to zcode+codex and prescribed five codex-arm pins, but the zcode arm's degradation-note outcome had no witness at any layer; the r1 review panel's testing lens reverted the membership to codex-only on a scratch copy and the entire focused battery stayed green, proving a silent loss of the zcode degradation note would ship unnoticed; the fix added one runner-level witness for the zcode arm. Second witness, same run's r2 round: with both arms pinned, a hoisted shared-list mutation still left the battery green while a zcode note bled onto the codex coverage line; the property witness (both stores note-bearing, exact-line assertions, RED under the hoist) closed the class.

**See also:** #638 (derive an exact site inventory by exhaustive sweep, not targeted greps), #654 (a batch of exact-string deletions re-validates each anchor).

No instruction-file citation: corpus-side discoverability only.
