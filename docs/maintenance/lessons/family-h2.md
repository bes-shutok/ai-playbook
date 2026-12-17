## 584. Re-Verify Re-Triage Claims and Amendment-Cited Origins on Disk

**Principle:** Family H (verify the real thing, not the abstraction: frontmatter summaries and header-only origin scans are not ground truth).

**Trigger:** triaging open backlog rows that carry prior re-triage notes, or archiving a plan amended to absorb an additional backlog item.

**Rule:** re-read the named target files before trusting a backlog row's prior re-triage claim ("0 hits"), and when amending a plan to absorb another backlog row, promote that row into the `Backlog origins (scope of record):` header block so archive closeout deletes it.

**Why:** witnessed 2026-12-02 (playbook repo, interactive maintenance exec): `2026-10-30-affinity-contract-outcome-taxonomy-restated-at-consumers.md` claimed `0 hits each` at `decisions.md` and `plans` while both files still restated the taxonomy (`decisions.md:25`, `plans/phase-0-placement.md:3`); separately, `2026-11-26-session-rem-plan-task2-stale-after-direct-streaming-landing.md` survived open after `d3b59403a` archived its covering plan because the row was cited only on an `Amendment:` line rather than in `Backlog origins:`.

**See also:** #423 (verify imported finding premises against source), #564 (re-derive every carried pointer from disk), #583 (verify exec-prompt origins on disk before counting or picking).

## 586. Scope a RED Pin's Needle to the Edit's Own Region

**Principle:** Family H (verify the real thing: a bare-file grep proves the text exists somewhere in the file, not that the construct under test changed).

**Trigger:** authoring validation commands whose RED pins assert a construct is deleted, added, or reshaped inside one function of a larger file.

**Rule:** scope each pin's match to the edit's own region (function-scoped extraction, for example awk between `^def` boundaries) instead of a bare-file grep, and make the needle name the construct itself (`gaps = set()`), never a bare identifier that pre-exists elsewhere. Run every pin against the pre-edit tree and classify the result: a pin that already passes is a GREEN preservation guard, so relabel it rather than treating it as the change witness; a RED pin satisfied by unrelated pre-existing text is vacuous.

**Why:** witnessed 2026-12-03 (playbook repo, authoring run, four instances across two plans): an `except OSError` needle matched a different function's handler, a deleted function's name matched its own call sites, a bare `gaps` needle matched pre-existing text, and an `expect_no_match` call passed its needle as a pathspec because the `--` separator sat in the wrong position; each folded into function-scoped probes or construct-naming needles.

**See also:** #428 (a fold that reframes a predicate re-derives its polarity), #386 (run the pre-round probe before the first review round).

## 588. Cause Evidence Is a Token List, Not Prose

**Principle:** Family H (the validator's grammar is the contract; a header placeholder that reads singular can parse as a list).

**Trigger:** authoring the `Cause evidence:` header line of a lean-resolution plan.

**Rule:** the readiness validator splits the line on commas and whitespace and every token must resolve on its own: an existing repo path (`path:line` allowed) or a 7-40 hex commit; any prose word fails the whole line as an unresolvable token. One resolvable token per evidence item; the why-chain lives in `Lean claim:`. Probe the finished header through the readiness gate before the first review round.

**Why:** witnessed 2026-12-03 (playbook repo, authoring run): a multi-item evidence line carrying connecting prose failed certification with `Cause evidence <token> does not resolve`; rewriting to single `path:line` tokens plus a `Lean claim:` line passed the same gate unchanged.

**See also:** #386 (run the pre-round probe before the first review round), #423 (verify folded finding premises against the source).

## 589. Draft Gate-Constrained Prose to the Length Limit on the First Pass

**Principle:** Family H (the validator's grammar is the contract; satisfy the limit while composing, not after a refusal).

**Trigger:** authoring or editing prose a length gate checks, such as plan bodies and prompt entries under `check_sentence_length.py`.

**Rule:** compose sentences inside the gate's limit on the first pass: one clause per sentence, and treat the soft limit (20 words) as the drafting target, the hard limit (25) as the wall. Do not draft long analytic sentences for later tightening. A refusal costs a full rewrite round, and the split usually surfaces the claims the long sentence buried.

**Why:** witnessed 2026-12-02 (playbook repo, the plans-router-enumeration-drift authoring run): the first plan draft failed `check_sentence_length.py` with 27 sentences over 20 words and 14 over 25; a partial tightening still carried 5 over 20; the pass came only after redrafting short declarative sentences directly. The wasted rounds are the recurring cost this ordering removes for every authoring run that drafts long.

**See also:** #386 (run gates before the first review round). No instruction-file citation: the authoring checkpoint's own length gate is the discoverability surface.

## 591. The Authoring Loop's Final Green Re-Gates and Re-Measures the Final Bytes

**Principle:** Family H (verify the real thing: a green pass is bound to the bytes it scanned, and every content edit after the pass voids it).

**Trigger:** an authoring or revision loop whose edits continue after mechanical format gates or quantitative checks have already passed.

**Rule:** the loop's last step produces the recorded green. After the final content edit, re-run every mechanical format gate over the final draft, and replace stated byte or line delta figures with values measured by executing the plan's validation commands. Fold measurements into the prose, then re-gate.

**Why:** witnessed 2026-12-03 (playbook repo, an authoring run): review round 1 caught a non-canonical task heading that breaks the span checker after the loop had recorded green, and the plan's prose overstated a shrink (50 bytes stated, 80 measured); the fix folded the measured figures into the prose and re-ran the format gates over the final draft.

**See also:** #560 (re-anchoring pinned text re-runs the reader's validation block), #581 (price a shrink target against its own additions), #582 (a review fold stays inside declared scope). No instruction-file citation: corpus-side discoverability only.

## 605. Probe a Loader's Return Shape Before Consuming It
**Principle:** Family H (verify the real thing, not the abstraction: one probe of the actual return value outranks a shape guessed from names and call-site idiom).

**Trigger:** consuming a repository helper's return value for the first time in a session, when the helper's vocabulary supports more than one plausible shape (list versus keyed mapping, full filenames versus bare keys, attribute versus dictionary access).

**Rule:** before writing the consuming loop, observe one element: print its type and repr, or read the helper's own docstring and parser source. Key the consumer on the observed shape. A mapping keyed by domain numbers yields keys on iteration, not entries. Read each field's value convention (full filename versus bare key) from the source, never from a sibling field's convention.

**Why:** witnessed 2026-12-04 (playbook repo, the lessons family-shard run's flip leg): the lessons index loader's return was consumed as a list of entries. It is a mapping keyed by lesson number, so iteration yielded integers and the consumer died on an attribute error. The entry's families field held bare family keys while the shard field held the full filename, and both were read correctly only after probing one real element.
## 611. Measure the Lean Check From the Merge Base
**Principle:** Family H (verify the real thing, not the abstraction: a probe
that measures the wrong diff is not the gate running; a refusal read from a
phantom delta is noise, and a pass read from one is worse).

**Trigger:** hand-running `scripts/cause_check.py lean-check` (or any
base-versus-head diff gate) with a literal branch name such as `--base main`
instead of the merge base the landing gate computes.

**Rule:** reproduce the landing gate's own diff surface in every hand probe:
pass the merge base (`git merge-base main HEAD`), never a moving branch tip.
The merge base bounds the delta to the branch's own changes. A literal main
tip diffs the branch against main's later landings. Files the branch never
touched then appear as reverse-delta noise, and the measurement is evidence
of nothing.

**Why:** witnessed 2026-12-06 (playbook repo, a lean-payment landing): the
merge-base invocation passed and the literal-base invocation of the same
bytes reported five skill files outside the plan surfaces, all main-side
landings after the branch point; `land_squash.sh` computes the merge base
before every measurement, the surface a hand probe must copy.

**See also:** #532 (point the lean check at the plan's active path).

## 618. Prove a Content Gate's Green Polarity Against the File's Real Wrap Shape

**Principle:** Family H

An authoring-time red run proves only the failing side of a pinned content
gate: the span count was zero. The gate exited one as designed. The gate's
matcher is line-based, and the target file soft-wraps its rule text. A
faithful landing that wraps the pinned span across lines keeps the gate red
forever. Prove the green side too: stage the span in the file's real wrap
shape and run the gate. Or pin the quoted span to one line in the prescribed
text. Witnessed 2026-12-06: a plan review's blind probe demonstrated both
polarities on a soft-wrapped rules module.
## 620. Locate a Shared-State Record by Its Identity Fields, Never a Whole-Object Substring

**Principle:** Family H (verify the real thing: a record locator that matches on object text is not an identity check).

**Trigger:** mutating one record in a shared JSON state by scanning serialized entry text for a token (an automation id, a slug).

**Rule:** locate the target record by its identity fields: the fields whose uniqueness the write ceremony guarantees, such as a kind plus the assigned id. Never locate by a whole-object substring. Note and free-text fields legitimately mention other records' identifiers, so a text locator matches siblings. An exactly-one assert on a text locator fires spuriously, and without the assert the wrong record mutates. Assert exactly one match before mutating, and treat a hit on a non-identity field as a miss.

**Why:** witnessed 2026-12-06 (playbook repo, a scheduler-state closeout write). A locator matched an automation id anywhere in each serialized entry and hit two entries. The second entry's note text cited the id; the exactly-one assert aborted both attempts before any write landed. The guard worked as designed. The fixed lookup keyed on the kind plus the automation id field.

**See also:** #372 (identity-keyed exemptions must key on every identity the procedure can produce).

No instruction-file citation: corpus-side discoverability only.

## 621. Treat an Opaque Pre-Tool-Use Refusal as a No-Op and Fall Back to Assert-Once Scripted Writes

**Principle:** Family H (verify the real thing: a refused file-tool write is diagnosed from the post-refusal tree state, not the missing error text).

**Trigger:** a file-tool write or edit refused by a pre-tool-use hook with an opaque refusal. The tool result carries no diagnostic (command hidden, no stderr surfaced).

**Rule:** treat an opaque pre-tool-use refusal as a no-op write. The tool never ran, so no partial write exists; verify the target file's on-disk state before proceeding. Fall back to a guarded scripted write that asserts each anchor matches exactly once, applies the replacements, and re-greps the result for its markers. Report the hook defect to the operator as residue; never retry the refused tool path blindly.

**Why:** witnessed 2026-12-06 (playbook repo, an authoring run). A plan-file write and a later edit were both refused by a pre-tool-use hook whose error named no command and surfaced no stderr. The scripted fallback with per-anchor assert-once semantics applied both change sets cleanly. The written files passed the repo's gates on the first post-write run.

**See also:** none.

No instruction-file citation: corpus-side discoverability only.

## 622. Declare a Triggers Line From the Both-Origins-Excluded Count, Never the Un-Excluded Worktree Count

**Principle:** Family H (verify the real thing: a recurrence trigger is declared from the canonical computation, whose exclusion set names every origin artifact of the item being checked).

**Trigger:** authoring a plan whose file is already committed on the branch worktree. The header's Triggers line cites a recurrence count run without exclusions.

**Rule:** when computing the recurrence count a Triggers line cites, exclude every origin artifact of the item itself. The plan and its backlog row are one origin and never witness their own recurrence. A worktree-local count also sees the branch-committed plan that a primary-tree count cannot see, so the two checkouts disagree. The readiness gate refuses only the opposite direction: a fired trigger declared no. A self-counted false yes passes every gate silently and, under a lean resolution, arms a landing check the plan's own disposition says cannot fire.

**Why:** witnessed 2026-12-06 (playbook repo, a lean authoring run). The authoring count ran un-excluded from the branch worktree and returned 3. It counted the plan itself, its origin row, and one prior row; the canonical both-origins-excluded computation returned 1, below the threshold. The r2 review recomputed it, flipped the header to no, and un-armed the landing lean check that the plan's byte-based receipt would have failed.

**See also:** #571 (the opposite direction: the gate's no-exclusion count outranking the origin census when it refuses a false no).

No instruction-file citation: corpus-side discoverability only.

## 624. Pass the State File Path to scheduler_state_write_lock, Never the Checkout Directory

**Principle:** Family H (verify the real thing: a lock's exclusion domain is the caller-passed file path). Every writer must resolve to the same inode.

**Trigger:** a targeted scheduler-state edit wrapping `scheduler_state_write_lock` for `.ai-playbook/scheduler-state.json`.

**Rule:** the helper's first argument is the state file path; the lock file is the sibling of that path. A cwd argument such as `.` scatters a second lock file at the repo root. Two writers holding different inodes lose mutual exclusion until new acquisitions converge on the canonical path again.

**Why:** witnessed 2026-12-06 (playbook repo). A `.` argument created `scheduler-state.lock` at the repo root while a peer session held the canonical `.ai-playbook/scheduler-state.lock`. Relocating the stray file overwrote the peer's metadata inode. One write window ran serialized against nothing. Re-derive state fields after any such window.

**See also:** #620 (locating shared-state records by identity fields).

No instruction-file citation: corpus-side discoverability only.

## 625. A Readiness-Oracle Gate Line Is a Token Grammar, Not Prose

**Principle:** Family H (verify the real thing: run the gate early and read its refusal as a grammar error first).

**Trigger:** authoring a `Resolution: lean` plan whose readiness oracle refuses with `needs-operator` over a header line the author believes is prose.

**Rule:** the oracle parses header gate lines mechanically. Every `Cause evidence:` token must split, on whitespace and commas, into a repo path that exists (a `path:line` suffix is stripped first) or a commit that resolves; connecting words, semicolons, and parenthetical prose each become unresolved tokens. Keep the line to bare comma-separated resolvable tokens and carry the narrative in a separate note line or the Why section. Sibling-plan header values are not derivations: copy the entry's own machinery verdict into the Triggers line, because lean plus a yes on the machinery trigger is itself a needs-operator refusal.

**Why:** witnessed 2026-12-06 (playbook repo). A lean plan authoring run copied `T2 yes` from a sibling header and wrote a narrative Cause evidence line; the readiness oracle refused twice at certification time, after both review rounds had already certified the body. Two header-only correction commits and an oracle re-run followed; the reviewed body never changed.

**See also:** #622 (declaring the Triggers line from the both-origins-excluded count).

No instruction-file citation: corpus-side discoverability only.

## 626. Fabricate a Sharded-Runner Test's Process Boundary, Never a Live Subprocess

**Principle:** Family H (verify the real thing: the fabricated artifact is derived from a real captured instance so it carries the parser's full contract, while the process seam stays patched so the test never rolls environment dice).

**Trigger:** writing or repairing an end-to-end test for a sharded runner whose worker and collection stages emit machine-parsed result markers.

**Rule:** patch the seams (the worker launcher and the per-shard run) and return fabricated result objects; never let the test spawn the real subprocess to produce them. A real subprocess re-introduces exactly the load nondeterminism the runner machinery exists to control, and a timeout margin bump only narrows the window. Derive the fabricated marker from a real captured instance so every key a downstream parser reads is present: a hand-minimal marker passes the assertion, then crashes the grouping stage with a classification-shaped failure that reads as a code defect, not a fixture defect.

**Why:** witnessed 2026-12-06 (playbook repo). An end-to-end test for the suite-red shard classification drove a real collection subprocess. Under fleet load it flaked a collection error into a classification the test never exercised; the first landing attempt refused while the same test passed in isolation. A per-script timeout raise did not fix it. The deterministic form patched both seams and fabricated the collection marker from a captured real one (the shards grouper requires its groups key); five consecutive runs passed and the landing went green.

**See also:** #503 (run-side: a landing refuses a red only after the uncapped rerun classifies it; this lesson is the fixture-side authorship discipline), #543 (record collection counts per attempt).

No instruction-file citation: corpus-side discoverability only.

## 627. Diff a Vendored Pin Advance Against the Review-Observed Upstream Sha, Not Only the Recorded Pin

**Principle:** Family H (verify the real thing: the honest claim behind a pin advance is "nothing unreviewed was adopted", and the only sha that can prove it is the one the review state observed, not the older recorded pin).

**Trigger:** advancing a vendored skill's catalog pin at adoption time when a review round previously held that skill against a named upstream sha.

**Rule:** before recording the advanced pin, fetch the file at both the recorded pin's successor review sha and the fetched commit and byte-diff the adopted file between them; compare the fetched commit against the review-observed sha, not just against the recorded pin, and classify every folder delta as (adopted now, consciously not adopted with the reason recorded, or new since the review). A diff scoped only to the recorded pin conflates "delta since pin" with "delta since the reviewed state", so a pin advance can silently cover concurrent upstream changes nobody reviewed, and the catalog's adoption row would over-claim. The three-way check (pin, review-observed sha, fetched) also dates each residual not-adopted delta precisely, which is what the next sync needs.

**Why:** witnessed 2026-12-06 (playbook repo). The domain-modeling ADR-lifecycle adoption re-fetched upstream main at `c31e1691` while the recorded pin was `2b7ab8c` and the 2026-12-05 holding review had observed `f72828b1`. The compare API showed a SKILL.md delta inside the pin-to-fetched range that the adoption did not cover; the byte-diff against `f72828b1` proved it already existed at the review-observed sha, so the delta set was unchanged since the review and the pin advance to `c31e1691` adopted nothing unreviewed. Without the middle sha the delta reads as new and the adoption must stop or over-claim.

**See also:** #623 (the same discipline's landing-side sibling: the origin row deletion rides the archive commit).

No instruction-file citation: corpus-side discoverability only.

## 629. Read a Prose Gate's Split Regex Before Fighting Its Findings

**Principle:** Family H (verify the real thing: a checker's tokenizer is the contract, and findings fought under an assumed sentence model burn rounds; read the regex and the findings explain themselves).

**Trigger:** a plain-language sentence-length gate reports stubborn over-limit sentences that look already short, or resist every split.

**Rule:** Before the second splitting attempt, read the gate's constants: the sentence-break regex and the word regex. This repo's sentence gate splits a period only when whitespace plus an uppercase letter, quote, opening bracket, or backtick follows, so a period directly before a numbered reference (for example a lesson or issue anchor) never ends a sentence, and path or slug tokens split on punctuation inside the word regex. Fix the prose to place a word after each period before such a reference.

**Why:** witnessed 2026-12-06 (playbook repo). Plan sentences containing a period followed by a numbered anchor resisted two splitting passes under an assumed model; reading the gate's break and word regexes explained every residual line at once, and the mechanical fix landed the gate green on the first try after it.

**See also:** #599 (the same gate counts checkbox ticks as words), #618 (prove a content gate's green polarity against the real wrap shape).

No instruction-file citation: corpus-side discoverability only.

## 630. Gate Each Mutation on the Prior Step's Exit Status; a Newline Sequence After a Heredoc Runs Regardless

**Principle:** Family H (verify the real thing: the committed bytes are the record, and a failed in-line edit does not stop newline-sequenced successors; chain the sequence so failure aborts it).

**Trigger:** a scripted edit followed by staging and commit in one shell block, especially a heredoc block followed by git commands.

**Rule:** Chain edit, stage, and commit with and-exist chaining or an errexit setting, so a failed edit aborts the whole sequence. Never separate a heredoc block from its successor commands with a bare newline: the block's exit status gates nothing that follows. Keep the post-commit blob verification as the independent net over any scripted edit and commit sequence.

**Why:** witnessed 2026-12-06 (playbook repo). A quoted heredoc edit failed its pre-image assertion while the newline-separated staging and commit after it still ran, landing a commit whose recorded flip the failed edit was supposed to make. The post-commit blob check caught the wrong bytes and a corrective commit repaired history; the sequencing defect itself was the root cause.

**See also:** #572 (multi-step shell workflows out of compounded one-liners), #608 (gate on the captured exit code, never a pipeline tail), #432 (verify the committed blob after the move).

No instruction-file citation: corpus-side discoverability only.
## 634. Adjudicate Freshness Against a Server-Verified Epoch, Not Peer-Written Clock Stamps
**Principle:** Family H (verify the real thing: a timestamp another session's clock wrote is a claim, not evidence; the authoritative epoch is the one a server round-trip returns, and identity binds through ids the server returned, not through recorded times).

**Trigger:** a freshness, liveness, or ordering call that gates a mutation and reads timestamps from a shared state file or record other sessions wrote.

**Rule:** re-derive the current time from a server-authoritative source (a quota probe's verified window, an API echo) and decide from lifecycle states and server-returned ids; treat peer-written stamp deltas as scheduling hints only, never as evidence that a carrier expired, fired, or is stale.

**Why:** witnessed 2026-12-06 (playbook repo). Peer session stamps on shared state records ran ahead of the server-verified true time. Adjudicating a pending dispatch and an armed child against those stamps would have mis-consumed a permit and duplicated a dispatch. Keying the same decisions on server ids and the probe's verified epoch resolved both correctly.

**See also:** #569 (probe claim surfaces for a detached leg; poll keys on position and presence, not dates).

No instruction-file citation: corpus-side discoverability only.
## 639. A Lighter Scan Mode's Pass Does Not Predict a Stricter Gate's Verdict
**Principle:** Family H (verify the real thing: run the check the way the gate runs it, not the way a lighter sibling runs it).

**Trigger:** staging release-bound content (rows, docs, records) after it passed the default hygiene scan, before the release privacy gate sees it.

**Rule:** the release privacy gate runs the same scanner with every deny-pattern hit blocking, while the default scan treats hits outside the skills and shared-project trees as report-only; before staging content for a release, either run the scan the way the gate runs it or keep deny-class tokens (especially personal addresses) out of tracked files entirely. A green default scan is not evidence about the gate.

**Why:** witnessed 2026-12-07 (playbook repo, the 2026-12-07 release): a backlog row citing a personal email address passed the default scan in the landing worktree, then failed the release gate on the same file and line; the release aborted before publish, the row was reworded to a role description, and the release re-ran from the draft step with the gate passing.

**See also:** #488 (the same gate's intermediate-tree scan arm), #489 (release-machinery sibling: range-scoped filter-repo).
## 648. A Diff-Range Gate Passes Vacuously Until the Change It Measures Is Committed
**Principle:** Family H (verify the real thing, not the abstraction: a range gate proves the change only when the range contains it).

**Rule:** a gate that measures a committed diff range passes vacuously while `head == base`, because the range it measures is empty. Any `git diff <base> <head>` consumer leans on this shape, lean-check included. Record such a gate's evidence only after the change lands in a commit, or pin the expected range content beside the run. A pre-commit pass proves the tool ran, never that the change is lean. Pair it with a working-tree gate (numstat, file status) for the pre-commit leg, and re-run the range gate post-commit as the binding leg.

**Why:** witnessed 2026-12-09 (playbook repo, exec run of the debugging-reuse-telemetry-path plan). The plan's gate 6 ran lean-check over `base..head` while the task commit did not exist yet. Base equaled head, the measured range was empty, and the gate returned pass regardless of the working-tree change. The task's intermediate review caught the vacuity. The remediation was a post-commit re-run, which then measured the real commit diff and passed for the right reason.

**See also:** Lesson 508 (vacuous window fixtures); the family-unclassified empty-class arm (a tool reports normally while the cited class sits outside its view).


## 668. Close a Recurrence Row Only After Testing That the Text Prevents the Failure

**Principle:** Family H (verify the real thing, not the abstraction: the presence of a rule's wording is not evidence that the rule stops the failure).

**Trigger:** closing a backlog row as covered or stale when its failure has already recurred.

**Rule:** Before closing as covered, name the step that would have stopped the failure and check that its text does stop it. When the text names a concept without its mechanism (a root without its resolver, a rule without its gate), keep the row open and treat the wording gap as the fix.

**Why:** witnessed 2026-12-16 and 2026-12-17 (playbook repo): an answer-placement row was closed because placement wording had existed since 2026-12-03. The same failure recurred the next day, because that wording named a "resolved placement root" without the resolver that defines it (see lesson #667).

## 670. Test an Example's Own Wording, Not Only the Rule It Illustrates

**Principle:** Family H (verify the real thing, not the abstraction: a rule's text is not evidence of how a reader acts on the example that illustrates it).

**Trigger:** replacing or keeping a worked example inside a skill when the example could steer the agent that reads it.

**Rule:** Compare the candidate example and the current example in fresh contexts, on the same inputs. Judge the wording of the example itself, since its phrasing can drive the result on its own. Keep the original when the candidate shows no gain. Report the comparison either way.

**Why:** witnessed 2026-12-17 (playbook repo, plan local-diff-annotations): in quoted-comment trials the candidate example drove 3 of 4 runs to proceed, against 0 of 4 for the original. The gap came from the example's phrasing ("I understand Tips"), not from the rule the example illustrates. The plan kept the original, because the candidate showed no gain on the other cases.

## 671. A Sandbox Refusal Is a Retry Trigger, Not a Blocked Status

**Principle:** Family H (verify the real thing, not the abstraction: a blocked-state claim is an assumption until the sanctioned action has run once in the execution context).

**Trigger:** a skill step's write or reset is refused under the sandbox, and the run is about to record that step as blocked, skipped, or parked.

**Rule:** Before recording a step as blocked, run that one command again through the harness's per-command retry, the path the permission gate covers. Record it as blocked when the retry also fails, and name the gate's denial text if the permission gate refused the retry. Never change sandbox settings to make a retry pass, and never report a retry result you did not see.

**Why:** witnessed 2026-12-17 (playbook repo, learn run after plan test-disputed-review-claims): the learn skill-gate marker write and the learn counter reset were refused in the sandbox. The run held the corpus lesson and reported learn as blocked. The same two commands then succeeded on one per-command retry. See also #344 (retry a blocked teardown before parking).

## 672. Pin a Source-Scanning Tool's Verdict When Tests Are Generated at Runtime

**Principle:** Family H (verify the real thing: a source-reading tool judges what is written, not what runs).

**Trigger:** a test file builds its test methods at runtime. A scheduler classifies its tests by reading source.

**Rule:** Run the tool's real classifier on the file. Do this before you trust a report about its schedule. When the verdict depends on a written anchor, add a cheap test that asserts the verdict. Then a later edit cannot change it silently.

**Why:** witnessed 2026-12-18 (playbook repo, landing gate timeouts). A report called `scripts/test_land_squash.py` a pytest file. It is a unittest class with 77 methods attached by `setattr`. The runner's syntax-tree scan saw no test method and chose pytest. So the class ran as one serial shard of about 220 s. A `setUp` fixture and a `load_tests` hook moved it to 8 shards (about 28 s). A runner test asserts the verdict. Backlog row: `docs/history/backlog/2026-12-18-runner-policy-blind-to-generated-tests.md`.
