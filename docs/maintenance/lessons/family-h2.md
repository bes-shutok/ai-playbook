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
