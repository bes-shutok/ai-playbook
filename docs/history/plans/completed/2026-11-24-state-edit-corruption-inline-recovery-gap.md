# Plan: state-edit corruption inline recovery gap

Backlog origin: docs/history/backlog/2026-11-24-state-edit-corruption-inline-recovery-gap.md
Driving force: code-quality
Surface: scripts/scheduler_state_verify.py, agents/skills/maintenance/state-file.md, agents/skills/maintenance/decisions.md, docs/maintenance/development_lessons.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-24-state-edit-corruption-fix-arms.md
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-state-edit-corruption-inline-recovery-gap-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.5h total, largest task 1h
Executed: yes (pre-squash tip 38d4bcf30, branch exec/state-edit-corruption-inline-recovery-gap-t1)

## Terms

- scheduler-state: `.ai-playbook/scheduler-state.json`, the maintenance loop's durable state file (schema 4, gitignored).
- targeted edit: the module-prescribed state mutation shape in `agents/skills/maintenance/state-file.md`: temp file, atomic replace, post-write verification.
- verifier: the new read-only script `scripts/scheduler_state_verify.py`; it asserts shape and caps and never writes.
- keep-caps: the recorded size caps: children[] last 20 per the state-file module, carrier-liveness notes last 30 per `agents/skills/maintenance/survey-arms.md`.
- in-line recovery: the session repairs a failed tool's damage mid-turn without reaching a stop path.
- outcome vocabulary: the four-outcome contract in `scripts/OUTCOME_CONTRACT.md` (pass, fail, indeterminate, tool_error).
- carrier-liveness notes: notes entries whose text begins with the `carrier-liveness|` prefix; their last-30 cap is recorded in `agents/skills/maintenance/survey-arms.md`.

## Why

A hand-composed per-turn state edit corrupted the scheduler-state file twice in one turn on 2026-11-24; the backup-and-verify net caught both, but the recovery left no sanctioned record and the composition traps stay unnamed. The loop's writes and recoveries should be standardized, recorded, and self-describing instead of improvised each turn.

## Gist & Examples

TLDR: adds a read-only scheduler-state verifier plus a recovery-record duty and names the two jq composition traps, so state-edit corruption is caught by a standard check and in-line recoveries stop being invisible; force: code-quality.

Before: each turn composes its own jq program and improvises its post-write checks; a corruption is caught only if that turn's improvised check is good, and an in-line recovery leaves no trace (witnessed 2026-11-24: two corruptions, ad-hoc backup restores, zero durable records until manual capture).

After: the turn runs `scripts/scheduler_state_verify.py` after every targeted edit (exit 0 clean, 1 findings, 3 tool error); a repaired in-line corruption records a recovery disposition and files the durable item; the lessons corpus names the stage-pipe and `not`-precedence traps.

Edge cases: malformed JSON reports tool_error (exit 3), not a schema finding (exit 1); the verifier never writes the file it checks; both edited skill files stay inside the byte-budget gate (same-change payment when breached).

## Outcome

The maintenance loop's scheduler-state edits become deterministically verifiable and their in-line recoveries self-recording.

- A corrupted state write is caught by a standard read-only check whose verdict does not depend on per-turn improvisation.
- An in-line recovered failed state mutation leaves a recovery disposition and a durable backlog item, so Seen accumulates on the sanctioned surfaces.
- The two witnessed jq composition traps are named in the lessons corpus, lowering recurrence.

Gate delta: adds one read-only check surface (the verifier) and one prose-only record duty sentence in the decisions module; both priced with the answered operator question (docs/history/questions/2026-11-24-state-edit-corruption-fix-arms.md, the net-growth approval) plus the witnessed incident row (the origin row); adds one lessons-corpus entry (docs, no machinery); removes none; refusal classes, hard gates, fences, protocol layers, and schema fields unchanged otherwise (explicit none); no blocking review-layer duty added.

Follow-up disposition: if a state-write corruption recurs after this lands, the rejected writer-script arm re-opens as a fresh backlog row citing the post-fix incidents; the rejected arm's evidence lives in the emitted investigate entry, so closure orphans nothing.

## Assumptions

- assume the schema-4 contract home for the verifier's checks is `agents/skills/maintenance/state-file.md`, with `agents/skills/maintenance/survey-arms.md` as the second contract home for the carrier-liveness cap; basis: the modules own the targeted-edit and field paragraphs (the origin row's `where:` path) and the carrier-liveness cap line respectively.
- assume the verifier reports in the outcome vocabulary; basis: `scripts/OUTCOME_CONTRACT.md` is the repo convention (land_squash and cause_check outputs observed 2026-11-24).
- assume the keep-caps numbers (children 20 per the state-file module, carrier-liveness notes 30 per survey-arms.md); basis: the two modules and the verified 2026-11-24 turn state edit.
- assume the lessons write executes under the learn skill's capture flow; basis: the learn-class skill gate owns that corpus (agents/hooks/skill-gate/README.md).
- Shared-seam adjudication: `docs/history/plans/2026-11-24-em-dash-policy-residue-operative-sweep.md` may touch the same operative files with character-level replacements in existing bytes; this plan only appends new sentences in new regions, so no header execution dependency is declared and add/add rebase risk is bounded to distinct regions.

Decision points requiring a grill: arm selection resolved by the answered operator question file, docs/history/questions/2026-11-24-state-edit-corruption-fix-arms.md, 2026-11-24, affecting the whole plan; verifier scope (read-only, no writer on the write path) resolved by the emitted investigate entry, docs/history/prompts/plan/2026-11-24-state-edit-corruption-inline-recovery-gap.md, 2026-11-24, affecting Tasks 1-2; record-duty scoping (damaging state mutations only, the consultation rule unchanged) resolved by the same entry, affecting Task 4.

## Standing constraints

- Every agent-launched Python process in this plan runs wrapped: `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 ...`.
- New or edited script output ends with a final `OUTCOME:` line per `scripts/OUTCOME_CONTRACT.md`.
- The repo-wide byte-budget gate (`scripts/skill_text_budget.py`) binds both edited skill files: a change that grows a file past its cap deletes equivalent bytes in the same change.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every verifier finding class carries a given/expects witness, and the suite proves both exit polarities (0 clean, 1 findings, 3 tool error).
- safety: the verifier never writes the checked file; the suite asserts bytes and mtime unchanged.
- maintainability: check inventory derives from the recorded module contract at execution, not a duplicated field list in the plan.
- growth control: both edited skill files pass the byte-budget gate in the same change.

**Done when:**
- `scripts/test_scheduler_state_verify.py` is green and covers every witness below.
- The verifier exits 0 on a valid fixture, 1 on each corruption-class fixture, 3 on unreadable input.
- Both skill files carry the new duties and the byte-budget gate passes.
- The lesson entry is filed through the learn flow.

**Ship when:**
- The first real maintenance turn after landing runs the verifier as its post-write check and reports the invocation in its turn output (operations follow-up, owner: the next scheduler turn; closure: the turn record names the verifier invocation).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/scheduler_state_verify.py` (Task 2) *(new)*
- `scripts/OUTCOME_CONTRACT.md` (Task 2)

**Tests:**
- `scripts/test_scheduler_state_verify.py` (Task 1) *(new)*

**Documentation (operative text):**
- `agents/skills/maintenance/state-file.md` (Task 3)
- `agents/skills/maintenance/decisions.md` (Task 4)
- `docs/maintenance/development_lessons.md` (Task 5)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `.ai-playbook/scheduler-state.json` itself; data file, gitignored, never edited by this plan.
- A writer script replacing hand-composed jq; rejected arm with recorded evidence (the investigate entry).

## Validation Commands

Preamble (authoring-time record, rule 29): em-dash `added-lines --base main` over this branch's added lines: pass, 0 hits (re-run before round 2 after the gate-4 mode fix; the round-1 `touched` scan also passed with 0 hits). Public-hygiene scan: pass (recorded before round 1). `plan_readiness.py --pre-round`: pass (recorded before round 1; re-verified before rounds 2 and 3 after folds). Gate 3 runs with `--check` (the bare invocation is a usage error, folded r1 F1). The battery's pytest and CLI gates are RED at authoring (the script files do not exist yet); the first actually-failing gate is recorded as gate 1 (pytest exits 4, file or directory not found, at authoring because the test file arrives with Task 1, whose own run gate then fails at collection naming the missing module), gates 3 to 5 pass at authoring against the plan bytes only.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
# gate 1: verifier family suite (RED until Task 2 lands; GREEN from Task 2 on)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_verify.py -q || { echo "gate 1 failed: verifier family suite"; exit 1; }
# gate 2: unreadable input reports tool_error through the canonical executable (exit 3, no traceback)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 scripts/scheduler_state_verify.py /nonexistent-state-edit-probe.json >/dev/null 2>&1
RC=$?
test "$RC" -eq 3 || { echo "gate 2 failed: expected exit 3 for unreadable input, got $RC"; exit 1; }
# gate 3: byte-budget gate (fleet-wide check; the edited skill files ride it; --check mode, bare invocation is a usage error)
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo "gate 3 failed: byte-budget gate"; exit 1; }
# gate 4: no em dash in this branch's added lines (added-lines mode covers the plan bytes at authoring and the task insertions at execution; whole-file sweeps would fire on legacy em dashes in frozen regions)
bash scripts/check-no-em-dash.sh added-lines --base main || { echo "gate 4 failed: em dash in added lines"; exit 1; }
# gate 5: public-hygiene scan from the repo root
bash scripts/scan-public-hygiene.sh || { echo "gate 5 failed: hygiene scan"; exit 1; }
```

### Task 1: verifier family tests (RED)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_scheduler_state_verify.py` *(new)*

Primary class anchors:
- `SchedulerStateVerify` in `scripts/scheduler_state_verify.py` (the behavior owner this task pins; created in Task 2)

- [x] Given a fixture built from the recorded schema-4 contract with one required top-level field removed, expects exit 1 and a finding naming that field `[class: REPOSITORY_TEST]` (receipt: test authored; gate-1 RED run exit 2 collection error 2026-11-24T14:25Z @e66943cb1)
- [x] Given a children array of 21 entries, expects exit 1 naming the children keep-cap `[class: REPOSITORY_TEST]` (receipt: gate-1 RED run 2026-11-24T14:25Z @e66943cb1)
- [x] Given a notes array whose carrier-liveness subset reaches 31 entries, expects exit 1 naming the carrier-liveness cap `[class: REPOSITORY_TEST]` (receipt: gate-1 RED run 2026-11-24T14:25Z @e66943cb1)
- [x] Given a notes array with more than 30 total entries whose carrier-liveness subset stays at or under 30, expects exit 0 (the cap counts the subset, not all notes; a total-counting misread exits 1 on the live file at the Ship-when run; the live file also exits 1 on legacy children keys regardless of counting correctness, per the Task 6 receipt, so the live file alone cannot discriminate this cap) `[class: REPOSITORY_TEST]` (receipt: authored; discrimination probe A fired under total-counting stub, review pass 1)
- [x] Given a notes entry that is neither object nor string (a bare boolean, the witnessed corruption shape), expects exit 1 naming the entry; given a notes entry that is a plain string (the witnessed legacy shape still present in the live file), expects no finding for it `[class: REPOSITORY_TEST]` (receipt: authored; discrimination probe B fired under strict stub; carve-out F2 index-naming alternative applied)
- [x] Given a fixture with an extra unknown top-level field, expects exit 0 (additive-field tolerance: the required-field check is presence-based, not an exhaustive shape match) `[class: REPOSITORY_TEST]` (receipt: gate-1 RED run 2026-11-24T14:25Z @e66943cb1)
- [x] Given a malformed JSON file, expects exit 3 (tool error), never an unhandled traceback `[class: REPOSITORY_TEST]` (receipt: authored; carve-out F1 read-only snapshot pair added)
- [x] Given any checked file, expects its bytes and mtime unchanged after the run (read-only safety witness) `[class: REPOSITORY_TEST]` (receipt: authored; both exit polarities witnessed; exit-3 polarity via F1 carve-out)
- [x] Given a fixture valid under the recorded contract, expects exit 0 and a final `OUTCOME: pass` line `[class: REPOSITORY_TEST]` (receipt: gate-1 RED run 2026-11-24T14:25Z @e66943cb1)
- [x] Run → expect RED: pytest collection names the missing `scheduler_state_verify` module (whole-suite state at this task point: only this new file exists, it fails at collection) `[class: REPOSITORY_TEST]` (receipt: exit 2, 1 collection error, ModuleNotFoundError at line 42, re-run post-carve-out 2026-11-24T14:25Z)
- [x] Commit: `test: pin scheduler-state verifier family (RED)` (receipt: boundary commit carries this tick)

### Task 2: implement the read-only verifier (GREEN)

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/scheduler_state_verify.py` *(new)*
- `scripts/OUTCOME_CONTRACT.md`

Primary class anchors:
- `SchedulerStateVerify` in `scripts/scheduler_state_verify.py`

- [x] The verifier reads one path argument (receipt: 14 tests green at this 2026-11-24T14:2xZ task boundary @exec branch, battery 33 after the r1 address pass and 35 after the r2 address pass; inventory derived from state-file.md + survey-arms.md at execution) (default `.ai-playbook/scheduler-state.json` relative to the repo anchor), loads JSON, and checks the recorded schema-4 shape: required top-level fields (presence check, additive unknown fields tolerated), children entry required keys, the keep-caps, and no note entry that is neither object nor string (plain-string entries tolerated); the check inventory is derived from `agents/skills/maintenance/state-file.md` and `agents/skills/maintenance/survey-arms.md` at execution, not duplicated here `[class: IMPLEMENTATION_REQUIRED]`
- [x] The verifier joins the outcome-contract register (receipt: register row 62 added, r2-recheck verified accurate): one table row in `scripts/OUTCOME_CONTRACT.md` naming its input contract, its outcome mapping (exit 0 pass, 1 fail, 3 tool error), and its born-conformant provenance `[class: IMPLEMENTATION_REQUIRED]`
- [x] Findings print one per line (receipt: fail-run output witness naming turn_error/children/notes; exactly one OUTCOME line per run) naming the violated contract term; a clean run ends with `OUTCOME: pass`, findings end with `OUTCOME: fail`, unreadable or malformed input ends with `OUTCOME: tool_error`; exit codes 0, 1, 3 respectively `[class: IMPLEMENTATION_REQUIRED]`
- [x] The script never writes (receipt: sole file I/O read_bytes; bytes+mtime+dir-entry snapshot witness green both polarities): no open-for-write call on the checked path (safety witness from Task 1 stays green) `[class: IMPLEMENTATION_REQUIRED]`
- [x] Run → expect GREEN: gate 1 passes; whole-suite state at this task point: gate 1 green, gates 2 to 5 unchanged (receipt: 14 passed exit 0 at the task boundary, re-run post r2-fixes; battery 33 after the r1 address pass, 35 after the r2 address pass) `[class: REPOSITORY_TEST]`
- [x] Run → expect GREEN: gate 2 passes (unreadable input exits 3 through the CLI) (receipt: exit 3, one OUTCOME: tool_error line, empty stderr) `[class: REPOSITORY_TEST]`
- [x] Commit: `feat: read-only scheduler-state verifier (schema shape, keep-caps, outcome vocabulary)` (receipt: boundary commit carries this tick)

### Task 3: wire the verifier into the targeted-edit duty

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/state-file.md`

Primary class anchors:
- `SchedulerStateVerify` in `scripts/scheduler_state_verify.py` (the invocation this task wires)

- [x] The targeted-edit paragraph gains a post-write verification sentence naming the verifier invocation (this task creates the leg: the module's existing text prescribes temp-file-plus-atomic-replace and a children-cap re-read assert, and the new sentence adds the general post-write check beside them; the inserted sentence carries no em dash and no forbidden-term-gate hit) `[class: IMPLEMENTATION_REQUIRED]` (receipt: bullet inserted at state-file.md after the children keep-cap line; gate 4 exit 0; gate 3 byte-budget pass 2026-11-24T14:2xZ)
- [x] Run the byte-budget gate; if the file breaches its cap, the same change deletes equivalent bytes elsewhere in the file `[class: IMPLEMENTATION_REQUIRED]` (receipt: gate 3 OUTCOME: pass; the file was already past its Part 4 advisory target and the fleet gate passes)
- [x] Run → expect GREEN: gate 3 passes; whole-suite state at this task point: gates 1 to 3 green, gates 4 to 5 unchanged `[class: REPOSITORY_TEST]` (receipt: gates 1 (14 passed at the task boundary; 35 at HEAD), 3 (pass), 4 (0 hits) re-run 2026-11-24T14:2xZ)
- [x] Commit: `docs: point the state-file post-write verification leg at the read-only verifier` (receipt: boundary commit carries this tick)

### Task 4: record in-line recoveries of failed state mutations

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/decisions.md`

Primary class anchors:
- `SchedulerStateVerify` in `scripts/scheduler_state_verify.py` (unchanged by this task; anchor listed because the duty complements the verifier arm)

- [x] The Blocker-recovery contract gains one scoped duty sentence, prescribed verbatim: "An in-line recovered failed-tool state mutation (a corrupted targeted edit repaired from the pre-edit backup, no stop path reached) records a recovery disposition in the turn record and creates one durable backlog item per the recovery skill's Recovery step 2; the one-consultation rule itself stays stop-path-scoped." `[class: IMPLEMENTATION_REQUIRED]` (receipt: sentence inserted before the paragraph's Witness line; byte-verified against the plan prescription; prescription superseded 2026-11-24 by the r1-F6 address-pass extension (non-turn-writer channel + Recovery-step-2 conditionality, commit c78603475 post-rebase); byte-verification claim applied to the original insertion, the extension is receipted by the r1 address record)
- [x] Run the byte-budget gate; if the file breaches its cap, the same change deletes equivalent bytes elsewhere in the file `[class: IMPLEMENTATION_REQUIRED]` (receipt: gate 3 OUTCOME: pass 2026-11-24T14:2xZ)
- [x] Run → expect GREEN: gate 3 passes; whole-suite state at this task point: gates 1 to 3 green, gates 4 to 5 unchanged `[class: REPOSITORY_TEST]` (receipt: gates 3-4 re-run green post-insert)
- [x] Commit: `docs: record in-line recovered state mutations (recovery disposition plus durable item)` (receipt: boundary commit carries this tick)

### Task 5: name the jq composition traps in the lessons corpus

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/maintenance/development_lessons.md`

Primary class anchors:
- `SchedulerStateVerify` in `scripts/scheduler_state_verify.py` (unchanged by this task; the lesson complements the verifier arm)

- [x] File one lesson through the learn skill's capture flow: a jq stage pipe forwards the inner stage's output, not the root document (`(.children[] | select(...) | mutate) | rest` pipes the matched child entry), and a `not` filter belongs inside its `select` parentheses (`map(select(X | not))`, not `map(select(X) | not)`); cross-reference the existing slice-versus-append cap lesson `[class: IMPLEMENTATION_REQUIRED]` (receipt: lesson 516 appended, learn marker refreshed, number re-derived fresh (peer 515 landed in-window), no em dash; renumbered to 517 at the pre-landing rebase after peer lesson 516 landed in-window (c46ab44fb), the add/add conflict resolved by renumbering with both lessons kept)
- [x] The learn-class marker recipe gates the corpus write; the learn flow owns placement and shape `[class: IMPLEMENTATION_REQUIRED]` (receipt: learn marker written via skill_gate --write-marker learn, worktree-keyed, session-scoped)
- [x] Run → expect GREEN: gates 1 to 5 all pass; whole-suite state at this task point: final battery green `[class: REPOSITORY_TEST]` (receipt: run in Task 6)
- [x] Commit: `lessons: name the jq stage-pipe and not-precedence composition traps` (receipt: boundary commit carries this tick)

### Task 6: final plan-specific validation

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/scheduler_state_verify.py`
- `scripts/test_scheduler_state_verify.py`

Primary class anchors:
- `SchedulerStateVerify` in `scripts/scheduler_state_verify.py`

- [x] Run the whole `## Validation Commands` block from the repo root; every gate exits 0 `[class: REPOSITORY_TEST]` (receipt: gates 1-5 green 2026-11-24T14:3xZ; live smoke exit 1 on legacy children keys recorded, carve-out fix applied to the Task 3 sentence)
- [x] Commit: `test: state-edit verifier battery green` (receipt: boundary commit carries this tick)

## Disposition of question file

- Question file: docs/history/questions/2026-11-24-state-edit-corruption-fix-arms.md (deleted in this archive commit; its `for:` list named this plan and the origin backlog row, both settled here)
- Resolution: executed as recommended (option 1, the read-only verifier plus the in-line recovery record duty); the operator's answer, verbatim: "analyze why you couldn't complete independently and didn't use $self-heal where in trouble. Create backlogs  in ai-playbook main checkout on how to make maintenance working indefinetely (untill no tasks or 5h limit, in later case just schedule right after 5h). Then investigate these, create plan using plans skill, then implement using execute plan skill"
- Deciding evidence: the plan's execution ran end to end in this commit (branch exec/state-edit-corruption-inline-recovery-gap-t1, Phase 3 exit head 38d4bcf30; review loop r1-r3 closed at cap with zero unresolved blocking, records under .ai-playbook/reviews/); the documentation-only and stand-down options were priced in the question file and declined by the answer.
