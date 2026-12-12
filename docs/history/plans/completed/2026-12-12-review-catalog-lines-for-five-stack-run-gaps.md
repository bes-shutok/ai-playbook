# Plan: Add review catalog lines for four gaps found in one stacked run

Backlog origins (scope of record):
- docs/history/backlog/2026-12-12-closed-string-sets-and-dependent-config-unchecked.md
- docs/history/backlog/2026-12-12-fail-open-and-cleanup-catch-misses-error-types.md
- docs/history/backlog/2026-12-12-set-if-absent-reread-race-missing-from-matrix.md

Cluster: docs/history/backlog/2026-12-12-documentation-lens-never-asks-for-missing-rationale.md, docs/history/backlog/2026-12-12-third-party-text-and-behavior-claims-unverified.md
Design input: docs/history/prompts/plan/2026-12-12-review-catalog-lines-for-five-stack-run-gaps.md
Driving force: code-quality
Surface: agents/skills/review-agents/concurrency.md, agents/skills/review-agents/implementation.md, agents/skills/review-agents/simplification.md, agents/skills/review-agents/documentation.md, agents/skills/review-agents/review-panel-selection.md, agents/skills/doing-code-review/java-spring.md, agents/skills/doing-code-review/kotlin-spring.md
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Cause evidence: the three origin rows above and the two open rows on the Cluster line; the lens scoping lines named in the Why section; the catalog bullet that the completed plan `docs/history/plans/completed/2026-12-11-review-catalog-fail-open-callback-patterns.md` extended one day earlier (Task 2 folds into that wording).
Machinery admission: witness is the external-review findings and operator requests of one consumer-project stacked run, recorded in the origin rows (a project other than this repository). The standing default in the operator decision settles small priced net growth. Expected catch frequency: the rationale gate applies to every diff that adds a new script, a non-default setting, a lifecycle hook, or a sibling deviation, and the operator asked for a rationale four times in the witnessed run. The other lines apply once per diff that touches a fail-open or must-run cleanup path, a closed string set, a tuned limit, a pair of dependent properties, or a failed conditional write. False-positive cost: one Low finding on a diff whose rationale is already clear, or one Medium finding (the calibration default for a race) on a diff whose re-read is already safe. Review date: 2027-03-12.
Plan review record: the review series .ai-playbook/reviews/2026-12-12-plan-review-review-catalog-lines-for-five-stack-run-gaps-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 3h total, largest task 0.5h
Executed: yes (2830278a4)

## Terms

- Worker: one review sub-agent that loads one or more lenses from `agents/skills/review-agents/`.
- Lens: one catalog file in `agents/skills/review-agents/` that lists what a worker checks.
- Catalog line: one sentence or bullet in a lens file that names a defect class to flag.
- Overlay: a stack-specific review file in `agents/skills/doing-code-review/` (`java-spring.md`, `kotlin-spring.md`) that holds language and framework detail the lenses must not name.
- Fail-open path: code that must never change the result of the operation it observes, such as a logging hook.
- Must-run cleanup path: code that must always run, such as a release, an unlock, or a context reset.
- Closed string set: a small fixed group of string constants used as tags, operation names, or outcomes.
- Set-if-absent: a key-value write that succeeds only when the key does not exist.
- Re-read race: a read after a failed conditional write, when the key can change or expire between the two calls.
- Fatal error: a runtime error that signals a broken process, such as out of memory. No catch may swallow it.
- Recoverable error: a failure a fail-open path can contain and report, such as a linkage or not-implemented error.
- Phase 1 and phase 2: the two parts of the documentation lens. Phase 1 finds missing documentation; phase 2 judges existing prose and runs only when prose changed.
- Delete bias: the documentation lens rule (its Core mandate) that comments restating code are removed, not kept.
- Race matrix: the "Persistent state-machine race matrix" section of `concurrency.md`.
- Run condition: the one sentence on line 3 of `documentation.md` that states when phase 1 runs. All other statements of it are pointers.
- Startup gate: the earliest fail-fast check of configuration at boot, named in the `implementation.md` bullet that Task 3 extends.
- Gate delta: the plan line that declares net new machinery.
- Doors test: `scripts/test_review_agent_doors.py`, which pins phrases and windows in the lens files.
- Tier L, M, and H: the per-task review weight tiers of `review-panel-selection.md`.
- Guideline Pack: the language and project guidelines the review orchestrator attaches to a worker.
- Byte budget: the per-file ceiling in `scripts/skill_text_budget_caps.json`, checked by `scripts/skill_text_budget.py --check`.
- Sibling plans: `2026-12-12-narrow-drop-for-rule-backed-and-operator-facing-findings` (owns `severity-calibration.md`) and `2026-12-12-review-loop-ignores-panel-floor-and-unreviewed-head` (lands after this plan where both touch `review-panel-selection.md`).

## Why

Reviewers outside the internal panel, and the operator, found four defect classes in one stacked run that no internal worker raised. In each case a lens rule is scoped to a source or a trigger that the missed code lacked: the retry matrix is worded for SQL rows, the raw-literal bullet needs an existing enum, the fail-open sentence names a base exception type only, and the documentation lens never fires on a missing comment. The smallest fix is one sentence or clause in the owning lens.

## Gist & Examples

TLDR: add one short line per gap to the lens that owns it, so the panel catches what outside review caught, with no new gate and every file inside its byte budget; driving force is code-quality.

Before: after a failed set-if-absent write, an absent key on re-read passes review as a "state" and is not seen as a race. A cleanup that catches only the base exception type skips the runtime's recoverable error types. A new private set of string operation names, or a hardcoded timeout, passes the raw-literal rule because no enum exists yet. A script, a non-default setting, or a lifecycle hook arrives with no reason beside it and no worker asks for one.

After: each of those shapes has one line in its owning lens. Findings use the calibration defaults at review time: the race line stages Medium (High when the race loses data in an achievable window), and the other lines stage Low.

Edge cases: the re-read wording must not contradict the cache lens, which calls eviction of an expired key a defensive no-op; the rationale gate must stay silent when a comment states the reason or the names make it obvious; the closed-string-set line must stay silent on a one-off label and on a metric tag that an explicit mapping keeps frozen; the new duty must not weaken the delete bias for comments that restate code.

## Outcome

The review panel has a catalog line for each of the four witnessed gaps, with each line in the lens that already owns that class.

- A failed set-if-absent followed by an absent key is reviewed as a race.
- A fail-open or must-run cleanup path is checked for the runtime's recoverable error types, not only the base exception type, and a fatal error still propagates.
- A closed string set, an operator-tunable limit, and a pair of dependent properties each get one review question.
- A new script, non-default setting, lifecycle hook, or sibling deviation with no stated reason is a Low finding, on rounds where the documentation worker runs.

Gate delta: none. No gate, refusal class, hard gate, fence, protocol layer, schema field, or pause condition is added or removed. Each task adds one sentence or clause to an existing lens file, deletes only the text the new wording replaces, and keeps the file inside its byte budget. The one new section is the missing-rationale duty in the documentation lens (Task 4). It is an advisory catalog duty, not a gate: it stages Low only and blocks nothing.

Follow-up disposition: two origin rows stay open on the Cluster line and are not promoted. The third-party text and behavior row (`worth: later`, one stack is its only witness) keeps its own reason and is untouched. The missing-rationale row has its gate landed by Task 4; its class-documentation readability check is not in this plan, so the completion step rewrites that row to the readability check alone and keeps it as backlog. No other follow-up lead is anticipated.

## Assumptions

- The standing policy in the operator decision file settles small priced net growth when every admission test passes. The prompt's admission line (witness, catch frequency, false-positive cost, review date 2027-03-12) satisfies it, so no operator question is asked.
- The plan does not claim net-zero bytes. Each task deletes only the text its new wording replaces, and `scripts/skill_text_budget.py --check` is the one size check; the byte-budget cap stays the hard limit. The standing default in the operator decision file prices the small growth. Probe on the base commit: `scripts/skill_text_budget.py --check` reports zero ceiling breaches. Headroom differs: `concurrency.md`, `implementation.md`, `simplification.md`, and `testing.md` sit at about half to 70 percent of their caps; `documentation.md` and `review-panel-selection.md` sit near 85 percent, so growth there needs the matching deletion.
- The prompt says all five lines stage Low. The calibration table in `agents/skills/review-agents/severity-calibration.md` sets a race to Medium and a lost write to High, and this plan cannot edit that file (it is owned by a sibling plan). The origin acceptance is therefore rewritten to the calibration defaults: Task 1 stages at the race default, Tasks 2 and 3 stage Low unless the calibration table promotes them, and Task 4 stages Low. The sibling narrow-drop plan can change that table. The Low stagings here are therefore defaults at review time, and a Low line may stage Medium once that plan lands. The admission pricing above uses today's severities.
- The prompt places the Missing Error Handling item at line 96 and the startup-gate question at line 80 of `implementation.md`, the raw-literal bullet at line 105 of `simplification.md`, and the re-read step near line 100 of `concurrency.md`. All were probed at those lines on the base commit.
- The prompt asks to widen the documentation lens run condition on line 3 by one clause. That condition has more homes: `review-panel-selection.md` section "`documentation` lens: two-phase execution" states it in item 1 of the two-phase list and again in the focused-panel skip sentence, and `documentation.md` line 11 states it in the "Phase 1 only" boundary bullet. The statements already differ today: line 3 omits "plan-tracking", which item 1 has. Task 4 therefore defines the run condition once, on line 3, as the existing impact shapes plus four listed mechanism shapes (a new script, a non-default setting, a lifecycle hook, or a sibling deviation), and adds the missing word "plan-tracking". Item 1 and the line 11 bullet become pointers to that sentence. The focused-panel skip sentence is left unchanged: it skips `contract-docs` only for an internal refactor, which adds none of the listed shapes, so no focused panel changes which worker it launches. This is a recorded deviation from the prompt's file list, not new scope.
- Known limit: Tier L and Tier M rounds, and the common focused panels, do not launch the documentation worker on a code-only diff (`review-panel-selection.md` per-task selection table). Task 4 does not change which panels launch it, so the rationale duty runs on full-panel and Tier H rounds and on any panel that already includes the worker. Changing the tier table is a different decision and out of scope.
- The five lens files carry no language names today. Probe: `python3 scripts/check_review_agent_portability.py` exits 0 on the base commit. Neither overlay mentions the base-exception-versus-error-type point (grep for `Throwable` and `Error` returns no match), so the overlay clauses in Task 2 are needed. `python.md` (line 10) already says to use the `Exception` base at minimum and never a bare catch; it is read and left unchanged, because the neutral line is scoped to runtimes whose error types sit outside the base exception type. The closed-string-set rule (`jvm_guidelines.md` #27, a repeated finite string vocabulary gets one owning enum) is carried by `java-spring.md` only; `kotlin-spring.md` carries #18 and #20 and not #27. The Kotlin trigger table already lists `kotlin_guidelines.md` #16 (rethrow the cancellation exception in fail-open catch blocks), which the Task 2 Kotlin clause reuses. Task 3 adds no overlay text and leaves the Kotlin overlay unchanged, because the lens line is conditioned on the same test as #27 and the Guideline Pack supplies the rule for a Kotlin project.
- `agents/skills/review-agents/quality.md` "Cache and TTL Operations" (items 1 and 2, around lines 61 to 68) calls eviction of an expired key a defensive no-op. Task 1 resolves the apparent conflict in the `concurrency.md` wording only, so `quality.md` is read but not edited.
- The runtime copies of the skills (`~/.claude/skills`, `~/.agents/skills`) resolve into the primary checkout, so there is no separate twin to sync. The landing carries the bytes.
- Overlap with sibling plans authored at the same time, not edited here: `2026-12-12-narrow-drop-for-rule-backed-and-operator-facing-findings` (touches `review-agents/severity-calibration.md` and `receiving-review`) and `2026-12-12-review-loop-ignores-panel-floor-and-unreviewed-head` (edits `review-agents/review-panel-selection.md` at the risk-signal sentence and the Tier H row, and edits `scripts/test_review_agent_normative_example_selection.py`; it declares the rest of that file frozen for its own review scope). Task 4 edits only the two-phase execution section, a disjoint text span, so both landings rebase without conflict. A landing that finds that section changed by a sibling re-reads it and keeps both edits. No other shared file with either plan.
- Task 5 (third-party claims and stand-ins) and the class-documentation readability clause are not in this plan. Neither has its own witness, so a review round could not tell them apart from the rest, and the origin rows stay open (see Outcome).
- Coverage check against the open plans `2026-12-11-stack-run-gates-check-no-artifact` and `2026-12-11-plan-premise-probes-and-rule-deviation`: neither names any of the eight files this plan edits.

Decision points requiring a grill: none remain.

## Standing constraints

- Keep every added sentence language- and project-agnostic. Java and Kotlin type names go only in the two overlays. Run `python3 scripts/check_review_agent_portability.py` after any edit to `agents/skills/review-agents/`.
- Add no gate, validator, script, or test file. New findings use the calibration defaults (see Assumptions); no blocker is added.
- One sentence or one clause per addition, with one exception: Task 4 adds one short advisory section. Delete only the text a new wording replaces; never delete unrelated adjacent text to offset bytes. Keep each file under its byte budget (`skill_text_budget.py --check`).
- Every new line states its own exclusion in its sentence, and each task has witness greps that read the landed text, so a line that is too broad fails a command.
- Pinned text: before deleting adjacent text, check that the doors test and the other tests in Validation Commands do not pin it; run that battery after each task and before its commit.
- Landing check: each task's closing step quotes the landed line and the heading it sits under, and runs that task's witness greps, so a misplaced, empty, or too broad landing is visible.
- Public repository: use no company, ticket, repository, or service names in any added text.

## Design Invariants (CR Guard)

- Each defect class has exactly one owning lens line. No new shared catalog file is created (rejected: each class belongs to its owning lens per `agents/skills/review-agents/SKILL.md`).
- The delete bias for comments that restate code (`documentation.md` Core mandate, line 5) stays intact; the rationale gate only asks for a missing reason and stays silent when a reason or an obvious name exists.
- The re-read wording and `quality.md` Cache and TTL Operations must be readable together without contradiction: one covers a read after a failed conditional write, the other covers eviction of an expired key.
- The documentation run condition is defined once, on line 3 of `documentation.md`. The "Phase 1 only" boundary bullet (line 11) and item 1 of the two-phase list in `review-panel-selection.md` point to it and do not restate it. The focused-panel skip sentence stays as it is, for internal refactors.
- The new section states no trigger of its own. A second trigger would be a second statement of the same rule.
- A catch on a fail-open path contains recoverable failures only. A fatal error always propagates, so no remedy in the catalog suggests a root-throwable catch.
- Phase 1 of the documentation lens holds the rationale gate. Phase 2 runs only when prose changed, and a missing comment is the absence of prose, so neither phase 2 nor its trigger can own the gate.

## Evaluation Criteria

**Quality dimensions:**
- Coverage: each of the four witnessed shapes maps to one line in its owning lens, and Task 1 to Task 4 each pass their given/expects witnesses and their witness greps.
- Portability: the review-agent portability check passes with no exception added.
- Size: each touched file stays under its byte budget (`skill_text_budget.py --check`), and only replaced text is deleted.
- Precision: severities match the calibration defaults; the re-read wording does not contradict `quality.md`; the rationale duty is silent when the reason is present; the closed-string-set line is silent on one-off labels and mapped metric tags; the fail-open line never asks for a catch of fatal errors.

**Done when:**
- The witnesses in Tasks 1 to 4 hold.
- The validation commands below pass, and each task's landing check (quoted line, heading, and witness grep counts) is recorded.

**Ship when:** none; this is a repository-local catalog update.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/review-agents/concurrency.md` (Task 1)
- `agents/skills/review-agents/implementation.md` (Task 2, Task 3)
- `agents/skills/doing-code-review/java-spring.md` (Task 2)
- `agents/skills/doing-code-review/kotlin-spring.md` (Task 2)
- `agents/skills/review-agents/simplification.md` (Task 3)
- `agents/skills/review-agents/documentation.md` (Task 4)
- `agents/skills/review-agents/review-panel-selection.md` (Task 4)

**Tests:** none added. The existing checks under Validation Commands are the witnesses.

**Plan-related extension:** implementation and review may change files not listed above only when the finding implements the same catalog contract or fixes a regression caused by a task here; record why it is necessary.

**Out of scope; reject unless plan-related:**
- `agents/skills/review-agents/quality.md` (read-only input of Task 1; reason: the conflict is resolved in the `concurrency.md` wording)
- `agents/skills/doing-code-review/python.md` (read-only input of Task 2; reason: the neutral line is scoped so this overlay needs no change)
- `agents/skills/review-agents/severity-calibration.md` and `agents/skills/receiving-review/SKILL.md` (reason: owned by the sibling narrow-drop plan)
- The third-party claim and stand-in lines (`documentation.md`, `testing.md`) and the class-documentation readability clause (reason: removed from this plan; the origin rows stay open on the Cluster line)
- New validators, gates, lint scripts, or test files (reason: new machinery with one witnessed run)
- The consumer project's own guideline pack (reason: this repository does not own it)

## Validation Commands

```bash
python3 scripts/check_review_agent_portability.py
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/test_review_agent_doors.py
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/test_review_agent_normative_example_selection.py
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/test_plain_english_rule_lines.py
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/test_harness_policy_contract.py
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
bash scripts/check-no-em-dash.sh touched
git diff --check
# Advisory: report only. Over-limit sentences in untouched text are not findings; the added sentences stay at or under 25 words.
python3 scripts/check_sentence_length.py agents/skills/review-agents/{concurrency,implementation,simplification,documentation,review-panel-selection}.md agents/skills/doing-code-review/{java,kotlin}-spring.md
```

Witness greps (each task runs its own; every count is 0 on the base commit):

```bash
# Task 1
grep -c "absent key on re-read" agents/skills/review-agents/concurrency.md
grep -c "not eviction" agents/skills/review-agents/concurrency.md
grep -c "bounded retry" agents/skills/review-agents/concurrency.md
# Task 2
grep -c "must-run cleanup path" agents/skills/review-agents/implementation.md
grep -c "rethrow fatal" agents/skills/review-agents/implementation.md
grep -c "VirtualMachineError" agents/skills/doing-code-review/java-spring.md
grep -c "NotImplementedError" agents/skills/doing-code-review/kotlin-spring.md
# Task 3
grep -c "one-off label" agents/skills/review-agents/simplification.md
grep -c "frozen by an explicit mapping" agents/skills/review-agents/simplification.md
grep -c "already tuned per environment" agents/skills/review-agents/simplification.md
grep -c "dependent properties" agents/skills/review-agents/implementation.md
# Task 4
grep -c "a new script, a non-default setting, a lifecycle hook, or a sibling deviation" agents/skills/review-agents/documentation.md
grep -c "a new script, a non-default setting, a lifecycle hook, or a sibling deviation" agents/skills/review-agents/review-panel-selection.md
grep -c "silent when a comment states" agents/skills/review-agents/documentation.md
grep -c "documentation#missing-rationale" agents/skills/review-agents/documentation.md
```

Expected after the matching task: every Task 1 to Task 4 count is 1, except the `review-panel-selection.md` count (0, because that file holds only a pointer) and the `documentation#missing-rationale` count (at least 1).

### Task 1: Cover the key-value re-read race in the state-machine matrix

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/review-agents/concurrency.md`

Primary class anchors:
- `Persistent state-machine race matrix` in `agents/skills/review-agents/concurrency.md`

Evidence:
- Origin: `docs/history/backlog/2026-12-12-set-if-absent-reread-race-missing-from-matrix.md`. Item 2 of the matrix says "After a zero-row or conflict result, re-read the complete persisted identity tuple", which reads as a SQL-row rule.
- `agents/skills/review-agents/quality.md` "Cache and TTL Operations" items 1 to 4 call eviction of an expired key a defensive no-op and say a cache sharing its caller's lifecycle cannot be missing. Read these first; the new wording must not be readable against them.
- Doors-test windows read the text before the matrix's `Pattern:` lines; trimming next to items 5 to 8 can break a pinned phrase, so trim near item 2 only.

- [x] `Persistent state-machine race matrix` item 2 covers `key-value stores`: given a set-if-absent that failed and a re-read that finds the key absent, expects the wording to say that the `absent key on re-read` is a race and not a state, with one example and no new item or gate [class: IMPLEMENTATION_REQUIRED]
- [x] Remedy witness: given the line matches, expects the wording to name one atomic command or a `bounded retry` of the conditional write as the fix, and to apply the path's fail policy to an absence that persists, so the finding never suggests an unbounded retry loop [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the unchanged `quality.md` Cache and TTL Operations items 1 to 4, expects the new `concurrency.md` wording to say it covers a read after a failed conditional write on a key another caller can change or expire, `not eviction` of an expired key and not a cache that shares the method's own lifecycle, so the two files do not conflict [class: IMPLEMENTATION_REQUIRED]
- [x] Severity: given the line matches, expects the finding to stage at the calibration default for a race (Medium, High when data is lost in an achievable window); the plan edits no calibration text [class: IMPLEMENTATION_REQUIRED]
- [x] Delete only the text the new wording replaces; keep the file under its byte budget [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands battery (portability, doors, normative-example, plain-English, harness-policy, budget, sentence length); all pass except the advisory sentence-length report [class: REPOSITORY_TEST]
- [x] Witness greps: `grep -c "absent key on re-read" agents/skills/review-agents/concurrency.md`, `grep -c "not eviction" agents/skills/review-agents/concurrency.md`, and `grep -c "bounded retry" agents/skills/review-agents/concurrency.md` each print 1 (0 on the base commit); quote the landed wording and its heading [class: REPOSITORY_TEST]
- [x] Commit: `docs: cover the set-if-absent re-read race in the race matrix`

### Task 2: Extend fail-open error handling to must-run cleanup and error types

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/review-agents/implementation.md`
- `agents/skills/doing-code-review/java-spring.md`
- `agents/skills/doing-code-review/kotlin-spring.md`

Primary class anchors:
- `Missing Error Handling` in `agents/skills/review-agents/implementation.md`

Evidence:
- Origin: `docs/history/backlog/2026-12-12-fail-open-and-cleanup-catch-misses-error-types.md`. The origin proposes "a catch of the root throwable type" as an equal remedy. This plan rejects that: it swallows fatal errors such as out of memory and keeps a broken process alive.
- Same bullet, patched one day earlier: `docs/history/plans/completed/2026-12-11-review-catalog-fail-open-callback-patterns.md` (Task 1) wrote the current Missing Error Handling item 2 ("failures in a fail-open callback's diagnostic reporting and other failure classes delivered by the host ... contain every failure"). Task 2 edits that item in place: it changes "every failure" to "every recoverable failure", adds the fatal-error rethrow and the must-run cleanup sentence, and adds no new item.
- Neither overlay carries the point today (probe: no match for `Throwable` or `Error` type handling in `java-spring.md` or `kotlin-spring.md`).
- `agents/skills/doing-code-review/python.md` line 10 and `kotlin_guidelines.md` #16 (catch the base type, rethrow the cancellation exception) are read-only inputs; the neutral line must not be readable against either.

- [x] `Missing Error Handling` item 2 covers a `must-run cleanup path`: given a release, unlock, or context-reset path that catches only the base exception type in a runtime whose error types sit outside it, expects the worker to require `finally`; given a fail-open path, expects the worker to require containment of every recoverable failure and to `rethrow fatal` errors, with the overlay naming the types [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness (fatal errors): given a fail-open path or cleanup path that catches the root throwable type and so swallows a fatal error, expects a finding; given a path that contains recoverable failures and rethrows the fatal error, expects no finding. A fatal error still propagates in both shapes [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a runtime where the base exception type is already the root (or an overlay such as `python.md` that already forbids a bare catch), expects no finding from the new clause [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the lens text, expects no language, framework, or type name in `agents/skills/review-agents/` and a passing portability check [class: REPOSITORY_TEST]
- [x] Add one bullet to the "Java-Specific Concerns" section of `java-spring.md` and one to the "Kotlin-Specific Concerns" section of `kotlin-spring.md`, each only after confirming the file lacks the point. The Java bullet names `Exception`, the recoverable `Error` subtypes to add (for example `LinkageError`), and `VirtualMachineError` as the fatal type to rethrow. The Kotlin bullet adds `NotImplementedError`, rethrows `CancellationException` (`kotlin_guidelines.md` #16, already in the trigger table), and rethrows `VirtualMachineError` [class: IMPLEMENTATION_REQUIRED]
- [x] Severity: given the line matches, expects Low unless the calibration table promotes it [class: IMPLEMENTATION_REQUIRED]
- [x] Delete only the text the new wording replaces in each touched file; keep each under its byte budget [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands battery (portability, doors, normative-example, plain-English, harness-policy, budget, sentence length); all pass except the advisory sentence-length report [class: REPOSITORY_TEST]
- [x] Witness greps: `grep -c "must-run cleanup path" agents/skills/review-agents/implementation.md`, `grep -c "rethrow fatal" agents/skills/review-agents/implementation.md`, `grep -c "VirtualMachineError" agents/skills/doing-code-review/java-spring.md`, and `grep -c "NotImplementedError" agents/skills/doing-code-review/kotlin-spring.md` each print 1 (0 on the base commit); quote the landed lines and their headings [class: REPOSITORY_TEST]
- [x] Commit: `docs: cover error types on fail-open and must-run cleanup paths`

### Task 3: Flag closed string sets, operator-tunable limits, and dependent properties

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/review-agents/simplification.md`
- `agents/skills/review-agents/implementation.md`

Primary class anchors:
- `Raw string literals for field names, operation names, or error keys` bullet in `agents/skills/review-agents/simplification.md`
- `earliest startup gate` bullet in `agents/skills/review-agents/implementation.md`

Evidence:
- Origin: `docs/history/backlog/2026-12-12-closed-string-sets-and-dependent-config-unchecked.md`. The raw-literal bullet applies only when an enum already exists. The startup-gate bullet checks formats, not relations between two properties. The tunable-limit shape cites the same row (its retention TTL that stayed a private constant until the operator asked for a property); that row is the source of the limit bullet's scope.
- Framework detail stays in the overlays. `java-spring.md` carries `jvm_guidelines.md` #27 (its candidate test: a closed set with one natural owner, recurring at repeated call sites or across an API boundary; one-off labels and compatibility-bound strings stay strings, and an external spelling such as a metric tag stays frozen by explicit mapping). The lens line is conditioned on the same test. No overlay edit is made, and the Kotlin overlay's lack of #27 is recorded in Assumptions.
- The startup-gate bullet in `implementation.md` sits at line 80 after the enqueue-door items, an orphan bullet under that heading today. The clause goes into that bullet in place. Moving the bullet is churn and out of scope; the placement is accepted.

- [x] The raw-literal bullet covers a `closed string set`: given a new closed string set that recurs across call sites or an API boundary and is used as operation, tag, or outcome names, expects an enum finding even when the enum would be private and none exists yet; the clause names its exclusions, a `one-off label` and a spelling `frozen by an explicit mapping` [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a one-off label, or a metric tag whose external spelling an explicit mapping keeps frozen, expects no finding from the closed-string-set clause [class: IMPLEMENTATION_REQUIRED]
- [x] A separate bullet in `simplification.md`, directly after the raw-literal bullet, covers `operator-tunable limits`: given a duration, size, or limit that is hardcoded as a private constant and is `already tuned per environment` or named in a tuning scenario (a retention period, a batch size, a timeout), expects a finding to make it a property with a safe default [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a constant fixed by a protocol or an internal invariant, or a limit nobody tunes and no scenario names, expects no finding, so the bullet does not invite speculative configuration [class: IMPLEMENTATION_REQUIRED]
- [x] The startup-gate bullet in `implementation.md` covers `dependent properties`: given two properties that depend on each other, expects the worker to ask for a startup check of the relation, in one clause with no framework detail [class: IMPLEMENTATION_REQUIRED]
- [x] Severity: given either line matches, expects Low unless the calibration table promotes it [class: IMPLEMENTATION_REQUIRED]
- [x] Delete only the text the new wording replaces in each file; keep each under its byte budget [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands battery (portability, doors, normative-example, plain-English, harness-policy, budget, sentence length); all pass except the advisory sentence-length report [class: REPOSITORY_TEST]
- [x] Witness greps: `grep -c "one-off label" agents/skills/review-agents/simplification.md`, `grep -c "frozen by an explicit mapping" agents/skills/review-agents/simplification.md`, `grep -c "already tuned per environment" agents/skills/review-agents/simplification.md`, and `grep -c "dependent properties" agents/skills/review-agents/implementation.md` each print 1 (0 on the base commit); quote the landed lines and their headings [class: REPOSITORY_TEST]
- [x] Commit: `docs: flag closed string sets, tunable limits, and dependent properties`

### Task 4: Add a missing-rationale gate to documentation phase 1

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/review-agents/documentation.md`
- `agents/skills/review-agents/review-panel-selection.md`

Primary class anchors:
- `Phase 1: Missing documentation` in `agents/skills/review-agents/documentation.md`
- `` `documentation` lens: two-phase execution `` in `agents/skills/review-agents/review-panel-selection.md`

Evidence:
- Origin: `docs/history/backlog/2026-12-12-documentation-lens-never-asks-for-missing-rationale.md` (kept open on the Cluster line; see Outcome). The origin proposes a phase 2 gate. Phase 2 runs only when prose was added or changed, and a missing comment is the absence of prose, so the gate goes in phase 1.
- The run condition has three more statements: line 11 of `documentation.md`, list item 1 in `review-panel-selection.md`, and the focused-panel skip sentence under it. The run condition is defined once on line 3; line 11 and item 1 become pointers; the skip sentence stays for internal refactors. Line 3 also gains the word "plan-tracking" that item 1 already has.
- Placement: the new phase 1 section goes after "Contract-impact closure (phase 1)" and before "Plan / RFC prose (phase 1)" in `documentation.md`, so no doors-test or normative-example window is split. `scripts/test_review_agent_normative_example_selection.py` pins the "Normative example replay (phase 1)" window and the tier text of `review-panel-selection.md`; run it after the edit.
- Pattern tag family `documentation#missing-<slug>` is stated in both files; the new section uses `documentation#missing-rationale`.

- [x] Line 3 of `documentation.md` is the one run condition: it runs phase 1 for user-visible, architectural, or plan-tracking doc impact, or when the diff adds `a new script, a non-default setting, a lifecycle hook, or a sibling deviation`; given a diff with one of those shapes and no prose, expects `contract-docs` to run phase 1 whenever it runs at all [class: IMPLEMENTATION_REQUIRED]
- [x] The "Phase 1 only" bullet (line 11) and list item 1 in `review-panel-selection.md` point to the run condition and do not list the shapes again; the focused-panel skip sentence is unchanged, so no focused panel launches a different worker [class: IMPLEMENTATION_REQUIRED]
- [x] A new short phase 1 section named for missing rationale carries the gate: given one of the run-condition mechanism shapes with no nearby reason, expects a Low finding tagged `documentation#missing-rationale` (an advisory duty, not a gate); the section points to the run condition and does not list the shapes again [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a comment that states the reason, or names that make the mechanism obvious, expects no finding because the section says it stays `silent when a comment states` the reason; and the Core mandate delete bias (line 5) stays unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a pure internal refactor with no prose, expects the focused-panel skip to hold and no rationale finding [class: IMPLEMENTATION_REQUIRED]
- [x] Delete only the text the new wording replaces in each file; keep each under its byte budget [class: IMPLEMENTATION_REQUIRED]
- [x] Run the Validation Commands battery (portability, doors, normative-example, plain-English, harness-policy, budget, sentence length); all pass except the advisory sentence-length report [class: REPOSITORY_TEST]
- [x] Witness greps: `grep -c "a new script, a non-default setting, a lifecycle hook, or a sibling deviation" agents/skills/review-agents/documentation.md` prints 1 and the same grep on `agents/skills/review-agents/review-panel-selection.md` prints 0 (one definition, pointers elsewhere); `grep -c "silent when a comment states" agents/skills/review-agents/documentation.md` prints 1; `grep -c "documentation#missing-rationale" agents/skills/review-agents/documentation.md` prints at least 1; quote the landed section heading and the two pointers [class: REPOSITORY_TEST]
- [x] Commit: `docs: ask for a missing reason on non-obvious mechanisms`

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-12-set-if-absent-reread-race-missing-from-matrix.md`: fixed by Task 1 (the re-read after a failed set-if-absent is reviewed as a race). The row is deleted in the archive commit.
- `docs/history/backlog/2026-12-12-fail-open-and-cleanup-catch-misses-error-types.md`: fixed by Task 2. The row is deleted in the archive commit.
- `docs/history/backlog/2026-12-12-closed-string-sets-and-dependent-config-unchecked.md`: fixed by Task 3. The row is deleted in the archive commit.
- `docs/history/backlog/2026-12-12-documentation-lens-never-asks-for-missing-rationale.md`: Task 4 added the missing-rationale gate; the row stays open on the Cluster line for the class-documentation readability clause this plan does not cover.
- `docs/history/backlog/2026-12-12-third-party-text-and-behavior-claims-unverified.md`: not in this plan; stays open.

## Disposition of question file

- Question file: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing policy answer; this plan is not in its `for:` list, so nothing is removed and the file stays in `answered/`).
- Resolution: operator.
- Operator answer: the standing defaults in that file settle small priced net growth; no new question was asked.
- Deciding commit: none; the file is cited, not decided, by this plan.
