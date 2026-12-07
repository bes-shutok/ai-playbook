# Plan: Widen the review panel's design, configuration, and readability coverage with sentence edits

Backlog origin: docs/history/backlog/2026-12-07-review-convention-checks-miss-config-and-flag-rules.md
Other backlog origins: docs/history/backlog/2026-12-07-review-panel-no-design-shape-check.md, docs/history/backlog/2026-12-07-review-low-design-signals-dropped-without-operator-view.md, docs/history/backlog/2026-12-07-review-focused-panels-skip-design-lens-on-new-mechanism.md, docs/history/backlog/2026-12-07-review-skills-ignore-readability-priority-and-ambiguous-names.md
Driving force: automation
Surface: agents/skills/doing-code-review/SKILL.md, agents/skills/review-agents/review-panel-selection.md, agents/skills/review-agents/architecture.md, agents/skills/review-agents/quality.md, docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Cause evidence: docs/history/backlog/2026-12-07-review-convention-checks-miss-config-and-flag-rules.md, docs/history/backlog/2026-12-07-review-panel-no-design-shape-check.md, docs/history/backlog/2026-12-07-review-low-design-signals-dropped-without-operator-view.md, docs/history/backlog/2026-12-07-review-focused-panels-skip-design-lens-on-new-mechanism.md, docs/history/backlog/2026-12-07-review-skills-ignore-readability-priority-and-ambiguous-names.md
Growth accounting: the fix adds machinery, exactly the two warning-only catalog duty sentences named under Machinery admission; every other edit widens an existing sentence or numbered check and adds no gate, validator, ledger, pin, or new section; the merge of the three per-overlay Guideline Pack paragraphs in doing-code-review Step 2.5 into one overlay-neutral paragraph pays the growth; under the operator resolution the landing lean check reports skipped, so Task 6 computes the net non-test harness line measure explicitly and records it in the landing record, and the standing operator answer sanctions a positive net covered by the admission
Plan review record: the review series .ai-playbook/reviews/2026-12-07-plan-review-review-panel-misses-design-config-readability-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2h total, largest task 0.5h
Executed: yes (da36b71c2)

## Terms

- Drop rule: the Step 4.4 paragraph in `agents/skills/doing-code-review/SKILL.md` that discards findings whose impact is negligible even when technically correct.
- Guideline Pack: the list of guideline files and rule hints that doing-code-review Step 2.5 assembles for each worker.
- Priority order: the `priority_order` list in a repository's facts file (personal profile: default).
- Fact owner: the one artifact that states a setting, default, or switch.
- Overflow manifest: the compact list the Finding budget section of `review-agents/severity-calibration.md` defines for credible non-blocking findings beyond the worker budget.

## Why

On 2026-12-07 an operator raised, by hand after seven review rounds, five misses in one defect class on a consumer branch: the design lens arrived late or never, a repository convention rule was missed, credible design signals were dropped, a setting was stated in two artifacts, and local names stayed ambiguous. The mechanism is closed lists keyed to behavior risk and diff size: a new shape (a new switch, a new mechanism, a copy between stores) trips nothing, and no sentence says the need depends on what the diff introduces. Seen counts 9 (doing-code-review/SKILL.md), 4 (review-panel-selection.md), 1 (architecture.md), 3 (quality.md): the canonical root-cause derivation over rows and plans naming the surface in the 60-day window, five origins excluded, run 2026-12-07, the count excluding this plan once committed; T1 fires. Two earlier plans fixed one readability cell each with warning-only checks and never touched the drop rule, the trigger sentence, or the facts priority order, so the class returned with local names. The repair widens the existing sentences that own each miss; it adds no gate, validator, ledger, pin, or new section, and the two new catalog duty sentences make T2 yes, so the plan runs the Machinery admission protocol below and proceeds under the standing operator answer it binds.

## Machinery admission

Two catalog edits are duty sentences and need a witness: the `architecture#fact-owner-split` warning-only check (Task 4) and the `quality#ambiguous-local-name` clause (Task 5). Witness: the five 2026-12-07 consumer-branch backlog origins named in Cause evidence, where the operator raised both questions by hand after seven review rounds. Expected catch frequency: low, about one Low finding per review of a diff that adds a setting or copies values between stores. False-positive cost: one Low, non-blocking finding. Sunset and review date: 2027-03-07. Both land warning-only (`blocking: false`); promotion above warning-only requires a true catch in a separate reviewed change. Task 3 is not a third duty sentence: it widens the existing warning-only changed-code readability-signal paragraph in review-panel-selection.md, keeping its regime, and needs no admission of its own. The standing answered file `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` binds this plan (its Option 1: small priced net growth proceeds when every admission test passes); the landing appends this plan's path to that file's `for:` list and the landing report names the policy file. Under the operator resolution the landing lean check reports skipped, so Task 6 computes the net non-test harness line measure explicitly.

## Gist & Examples

TLDR: the review panel stages, instead of dropping or missing, the design, configuration-rule, and readability signals the operator had to raise by hand (driving force: automation).

Before: a diff introducing a new configuration property, toggle, or opt-in switch, a new production mechanism, or a copy between stores trips no trigger; the Step 4.4 drop rule discards structure, ownership, and readability observations as negligible; a repository whose facts put `readability` first gets no lens adjustment.

After: the Step 2.5 trigger sentence covers new or changed configuration properties, feature toggles, and opt-in switches; the facts table names the reviewed repository's own instruction files; Step 4.4 keeps structure, ownership, and readability alternatives as Low non-blocking findings in three recorded cases; the Focused panels readability-signal check gains a new-mechanism, configuration-key, or production-artifact-type first-review signal whose existing warning-only recommendation extends to add the `design-simplicity` worker; the architecture and quality catalogs carry the two admitted warning-only checks.

Edge cases: the merged overlay-neutral Guideline Pack paragraph must keep the per-overlay file lists and hint-duty references worded overlay-neutrally (a guideline trigger table, or the overlay's Review-wide checks list where the overlay carries one; `java-spring.md` has no trigger table); only the literal `readability` value of `priority_order` changes behavior, other values keep today's handling; the Step 4.4 carve-out never resurrects preference-level findings (the scalability exception's shape is the model); no script pins the edited text (a grep over `scripts/` on 2026-12-07 found none; re-check before the edit).

## Outcome

The five witnessed misses are covered by widened sentences; the panel stages what the operator used to raise by hand.

- `agents/skills/doing-code-review/SKILL.md`: the facts table gains one row for the reviewed repository's own instruction files; the shared trigger sentence covers new or changed configuration properties, feature toggles, and opt-in switches; the three per-overlay Guideline Pack paragraphs merge into one overlay-neutral paragraph (the growth offset); Step 4.4 narrows the drop to behavior impact with the three-case structure/ownership/readability carve-out; Step 3 passes the priority-order first entry to workers with one clause.
- `agents/skills/review-agents/review-panel-selection.md`: the Focused panels changed-code readability-signal paragraph widens with a new-mechanism, configuration-key, or production-artifact-type first-review signal, and its existing warning-only recommendation extends to include the `design-simplicity` worker when the signal fires and the panel does not already load it.
- `agents/skills/review-agents/architecture.md`: the Cohesion and Coupling list gains the warning-only `architecture#fact-owner-split` check, declared in the catalog's existing `Pattern: \`architecture#<slug>\`` convention.
- `agents/skills/review-agents/quality.md`: the method-readability check (item 6 of Naming and Structural Clarity) widens with `quality#ambiguous-local-name`, warning-only, `blocking: false`.

Gate delta: none; no gate, validator, ledger, pin, or refusal class is added, and the two catalog checks are warning-only.

Follow-up disposition rule: one pre-existing drift outside this plan's surfaces becomes a backlog row at landing: severity-calibration.md's Finding budget section points its overflow manifest at `review-staging`, which defines no such manifest (the section named in this plan's Terms is the true home). The five origin rows' disposal rides the landing change itself, not a follow-up.

## Assumptions

- No script pins the edited sentences (basis: the grep over `scripts/` recorded in the origin entry, 2026-12-07; re-derive at execution).
- The merged overlay-neutral paragraph can replace all three per-overlay paragraphs. The Java/Spring paragraph's only overlay-unique clauses beyond its file list are an inline diff-shape enumeration and its pointer at `java-spring.md`'s Review-wide Java checks list; the merged wording says "trigger table, or Review-wide checks list where the overlay carries one" because `java-spring.md` has no trigger table while `kotlin-spring.md` and `python.md` do. Dropping the inline enumeration loses no duty: the Review-wide Java checks section applies its checks to every Java/Spring review unconditionally (basis: the Step 2.5 paragraphs read at SKILL.md lines 161-174 and `java-spring.md` lines 84-88, 2026-12-07; re-verify at execution before deleting the enumeration).
- `priority_order` values are repository-chosen and only `readability` has a defined effect in this harness (basis: the facts profile and the Focused Reviews priority-lens paragraph, 2026-12-07).
- The byte-budget gate's caps tolerate the net-negative-or-zero delta the merge produces in `agents/skills/doing-code-review/SKILL.md` (basis: `skill_text_budget.py --check` green pre-authoring, 2026-12-07; re-run at execution).

Decision points requiring a grill: none remain (the origin entry prices twelve rejected alternatives, including deleting the drop rule, dropping focused panels, new report fields, and blocking variants).

## Evaluation Criteria

- All six tasks complete; the review-agent pin suites, the portability suite, the byte-budget gate, and the em-dash and hygiene scans pass fresh.
- Task 6 computes the net non-test harness line measure over the surfaces explicitly and records it beside the merge-paid offset in the landing record; the landing lean check is expected to report skipped under the operator resolution, and the standing operator answer sanctions any positive net the Machinery admission covers.

## Review Scope

- The plan file and the sentence edits it prescribes in the four named skill files.
- Out of scope: the review-staging schema, new report fields, new worker roles, any blocking effect, the overlay files themselves (`java-spring.md`, `kotlin-spring.md`, `python.md`), the script pins suites' contents, and every other section of the four files.

## Validation Commands

```bash
# Run from the repository root.
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_review_agent_doors.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_review_agent_portability.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/check_review_agent_portability.py
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh file agents/skills/doing-code-review/SKILL.md agents/skills/review-agents/review-panel-selection.md agents/skills/review-agents/architecture.md agents/skills/review-agents/quality.md
bash scripts/scan-public-hygiene.sh
# Lean gate (run against the branch tip; expected to report skipped, not Resolution: lean,
# under the operator resolution; Task 6 computes the net measure explicitly):
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-12-07-review-panel-misses-design-config-readability.md
```

### Task 1: widen Step 2.5 of doing-code-review with the facts row, the trigger widening, and the paragraph merge

- [x] In `agents/skills/doing-code-review/SKILL.md` Step 2.5's facts table, add one row for the reviewed repository's own instruction files (`CLAUDE.md`, `AGENTS.md` at the repo root): workers read them for rule lines that match the diff, and posted comments never cite them (Step 4.9.1 already requires this; the row does not change that section).
- [x] In the shared changed-scope trigger sentence (the single canonical enumeration paragraph), widen the flag and configuration entry so it also covers a new or changed configuration property, feature toggle, or opt-in switch, not only readiness-gating changes.
- [x] Merge the three per-overlay Guideline Pack paragraphs (Java/Spring, Kotlin/Spring, Python) into one overlay-neutral paragraph that keeps, in shared wording: the incomplete-unless rule over the overlay map's file lists, the rule-hint duty worded overlay-neutrally (the shared trigger surfaces plus the overlay-specific signals the overlay names: its guideline trigger table, or its Review-wide checks list where the overlay carries one), the workers-open-hinted-sections duty, the staging-metadata recording duty, and the path-only-listing disclaimer. Preserve the paragraph's position after the canonical-enumeration paragraph.
- [x] Record in the task evidence why the Java/Spring paragraph's inline diff-shape enumeration is droppable: the `java-spring.md` Review-wide Java checks section applies its checks to every Java/Spring review unconditionally, so no diff-shape gate is lost; verify that claim against `java-spring.md` at execution before deleting the enumeration.
- [x] Before editing, re-run the grep for script pins over the target sentences and confirm none exists; record the grep in the task evidence.

### Task 2: narrow the Step 4.4 drop rule to behavior impact with the three-case carve-out

- [x] In `agents/skills/doing-code-review/SKILL.md` Step 4.4, reword the negligible-impact drop so it drops on behavior impact (users, correctness, operability), in the style of the scalability exception above it; add the carve-out: a structure, ownership, or readability alternative is staged as a Low, non-blocking finding and never dropped in three cases: (1) a repository rule makes it relevant; (2) the worker notes a new pattern that the repository rules say needs discussion; (3) the repository's `priority_order` facts key has `readability` as its first entry. When the Low budget is full, stage further credible non-blocking candidates in the compact overflow manifest per the Finding budget section of `review-agents/severity-calibration.md`, instead of dropping.
- [x] Only the literal `readability` first entry changes behavior; other values keep today's handling.
- [x] In Step 3's worker prompt assembly, extend the lens-catalog item (item 2 of the worker prompt list) with one clause passing the repository's `priority_order` first entry, reusing the Focused Reviews priority-lens wording (a priority lens, not a scope filter).

### Task 3: widen the Focused panels readability-signal check with the new-mechanism first-review signal

- [x] In `agents/skills/review-agents/review-panel-selection.md`, widen the Focused panels changed-code readability-signal paragraph (the warning-only check before launch): add to its signal check a first-review signal, a branch whose first staged review round adds a new production mechanism, a new configuration key, or a new production artifact type (docs-only and test-only branches are out of scope); extend the paragraph's existing warning-only recommendation so the recommended set includes the `design-simplicity` worker when the signal fires and the panel does not already load it. Keep the paragraph's warning-only regime (omitting the recommendation never blocks launch or readiness) and its no-new-role, no-new-round sentence intact.

### Task 4: add the fact-owner-split check to the architecture catalog

- [x] In `agents/skills/review-agents/architecture.md`, extend the Cohesion and Coupling list with one warning-only check, `architecture#fact-owner-split`, declared in the catalog's existing `Pattern: \`architecture#<slug>\`` convention: stage a Low finding when a setting, default, or switch is stated or derived in more than one artifact (no single fact owner), or when an artifact only copies values between stores; raise to Medium when the change adds the second copy and the copies can drift. The Medium variant keeps `blocking: false`; severity and blocking are independent, so the check never affects readiness.

### Task 5: widen the method-readability check with ambiguous-local-name

- [x] In `agents/skills/review-agents/quality.md`, widen the method-readability check (item 6 of Naming and Structural Clarity) with `quality#ambiguous-local-name`: two or more locals in one function whose generic names stand for different stores or domains, and a copy between stores with no rationale line. Keep the check warning-only with `blocking: false`.

### Task 6: run the pins, the byte-budget gate, and the explicit net-line measure

- [x] Run the validation commands above; all pass fresh.
- [x] Compute the net non-test harness line measure explicitly (added minus removed over the four skill files on the branch diff, the same count the landing lean check performs; the landing lean check itself reports skipped under the operator resolution). Record the measure beside the merge-paid offset in the landing record. The standing operator answer sanctions a positive net the Machinery admission covers; do not add machinery beyond what the tasks already name.
- [x] Land the change as commits naming the five origin rows; the same change deletes the five origin rows from `docs/history/backlog/`, their witness citation surviving in this plan under `docs/history/plans/completed/`, and appends this plan's path to the standing answered file's `for:` list.

## Disposition of question file

Resolution: operator. Operator answer: the standing answered file `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (Option 1, recorded 2026-12-04: small priced net growth proceeds when every admission test passes); its `for:` list carried this plan's path from before execution (pre-branch rider, landed in the authoring landing f0c084646) and is updated at this archive transition to name this plan's archived path under `docs/history/plans/completed/`. Deciding commit: this archive transition on branch exec/review-panel-misses-design-config-readability-t1 (recorded execution tip da36b71c2; the landing squashes the branch, so these plan bytes and the origin-row deletions land inside the archive commit). The landing report names that policy file.
