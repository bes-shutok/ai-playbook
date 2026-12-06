# Plan: domain-modeling ADR lifecycle fork adoption and file-per-ADR migration

Backlog origin: docs/history/backlog/2026-12-05-skill-review-domain-modeling-adr-lifecycle-upstream-hold.md
Driving force: correctness
Surface: agents/skills/domain-modeling/SKILL.md, agents/skills/domain-modeling/adr-format.md, docs/maintenance/project-decisions.md, docs/maintenance/adr/ (new tree), agents/skills/doc-hierarchy/SKILL.md, agents/skills/doc-hierarchy/migration-map.md, agents/skills/maintenance/template-execution.md, projects/.ai-playbook/agent_workflow_guidelines.md, projects/.ai-playbook/agent-runtime-layout.md, projects/.ai-playbook/skill-upstream-catalog.md, README.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-05-domain-modeling-adr-lifecycle-fork-adaptation.md
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-domain-modeling-adr-lifecycle-fork-adaptation-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.5h total, largest task 1h
Executed: yes (a3533e563; exec review r1 ready=yes 0 blocking across 4 workers, 1 minor folded 31189ff7c; upstream re-fetched and screened at c31e1691)

## Terms

- ADR: an architecture decision record. Locally these were inline `## ADR-NNNN` sections in `docs/maintenance/project-decisions.md`; after this plan each is one file under `docs/maintenance/adr/` named `adr-NNNN-short-slug.md`.
- Index: `docs/maintenance/project-decisions.md` after the migration: one line per active ADR (number, title, file path), no ADR bodies.
- Lifecycle section: the upstream `mattpocock/skills` `domain-modeling` `ADR-FORMAT.md` section "When a decision changes" (write a new ADR for the changed decision, list the old approach in its Considered Options, delete the old ADR, git keeps the history).
- Pin: the recorded upstream commit the vendored copy last synced from (`2b7ab8c`); the upstream main observed holding the delta is `f72828b1`.
- Fork notice: a section in the vendored skill naming its deliberate local deviations, which every upstream sync must re-apply or consciously drop.
- Supersession (local refinement): before deleting a superseded ADR, its still-binding content is folded into the successor ADR, then the file and its index line are removed.

## Why

Upstream added an ADR lifecycle section the local fork cannot follow: the fork inlines ADRs into one running log, so the upstream "delete the old ADR" step has no local operation, and adopting it verbatim would misdirect (delete a log entry as if it were a file). The operator settled the fork (answer of 2026-12-06, Design decisions 1-4): one file per ADR under `docs/maintenance/adr/` with `project-decisions.md` as the one-line index; fold-forward-then-delete supersession; near-verbatim adoption of the upstream lifecycle section with a Status enum trim recorded in a fork notice; ASD-STE100 prose with industry terms of art verbatim and glossary-linked on first use. This plan performs the migration and the vendored-skill adoption as one change. T1 fires: the readiness oracle's T1 computation over the Surface set counted 35 matching rows and plans at authoring (time-scoped; the corpus grows), so the fix runs at cause level.

## Gist & Examples

TLDR: ADRs move from inline sections in one running log to one file per ADR under `docs/maintenance/adr/` with a one-line index, the vendored skill adopts the upstream lifecycle section with the operator's four refinements, and every live consumer cite is updated (driving force: correctness).

Before: `docs/maintenance/project-decisions.md` holds seven inline `## ADR-NNNN` sections (57 lines); `adr-format.md` mandates the one-file shape and forbids numbered-file ADR directories; a superseded ADR (ADR-0002) survives as a partially-superseded section with a Status line; the upstream delta stays unadopted and the pin frozen.

After: the same decisions live as `adr-0001-*.md` ... `adr-0007-*.md` (ADR-0002 has no file: its still-binding two-class backlog default already lives in ADR-0006's body and the glossary entries exist); `project-decisions.md` is a one-line-per-ADR index; `adr-format.md` teaches the file-per-ADR home, the lifecycle section, and the trimmed Status enum, and carries a fork notice recording the local deviations; the catalog records the adoption and the advanced pin.

Edge cases:
- A consumer cite names an ADR by number without a path (receiving-review SKILL.md, rfc-design SKILL.md, doc-hierarchy SKILL.md lines without paths): resolves through the index and the `adr-NNNN` filename grep; no edit.
- A cite names an ADR number and the old inline home path (doc-hierarchy SKILL.md ADR-0003 cite, agent_workflow_guidelines ADR-0001 cite): the path must move to the new file.
- A cite names a removed ADR's content by number (template-execution.md "per ADR-0002"): retarget to the fold-forward successor (ADR-0006).
- Completed-history corpora (development_lessons.md entries, family-h1.md, skill-review-log.md) mention ADRs and the old home: immutable per ADR-0001; never edited by this plan.
- The doc-hierarchy verify script checks `project-decisions.md` existence: the file remains (as the index), so the script stays green and untouched.

## Outcome

An ADR is a file, supersession deletes files after folding still-binding content forward, and no consumer must analyze a running log to find the active ADR.

- `docs/maintenance/adr/` holds one file per active ADR; the index holds one line per active ADR.
- The vendored skill adopts the upstream lifecycle section (nearly verbatim) with the four recorded local deviations; the fork notice carries them; the pin advances.
- Live cites point at the new home; historical corpora stay untouched.
- No machinery lands: no gate, validator, script, or schema change.

Gate delta: removes the one-file ADR mandate and its "no numbered-file ADR directories" prohibition from operative skill text; adds the lifecycle guidance section and a fork notice; adds no refusal class, hard gate, fence, counter, or protocol layer. Byte budget: `python3 scripts/skill_text_budget.py --check` reports 0 blocking ceiling breaches before and after; the lifecycle and notice additions are paid for by deleting the one-file structure template block and the legacy location rows. The net text growth is approved by the operator's answer (Design decisions 1-4, the machinery admission protocol's approval path). Expected catch frequency: every upstream re-diff of `domain-modeling` (first substantive delta held the pin for a day; row `seen: 1`). False-positive cost: a fork-notice line to maintain per future upstream change. Review date: 2027-03-06.

Follow-up disposition: rejected alternatives are recorded in the answered question (verbatim adoption misdirects; keep-local-text leaves the delta re-surfacing at every sync). A legacy-repo ADR-tree migration path for service repos is not built here (this repo migrates; service repos adopt through the doc-hierarchy conventions); a lead found during execution is captured as a backlog row with a ready prompt.

## Assumptions

- The migration is mechanical: the seven inline sections carry their whole content to files verbatim except the index rewrite; the ADR-0006 fold provenance is verified, never rewritten; basis: `project-decisions.md` is 57 lines of seven self-contained sections, read at authoring.
- ADR-0002's still-binding content is already folded: ADR-0006's body carries "its two-class backlog default remains in force" and the glossary defines both classes (`Sibling-doc restatement` at glossary.md:51, `Duplicate unit witness` at glossary.md:55, read at authoring); Task 1 verifies both survive the move and adds nothing.
- The Status enum trim (`proposed | accepted` only) applies to in-flight decisions; a superseded ADR is expressed by deletion, not a Status line; basis: the answer's Design decision 3.
- The verify script (`agents/skills/doc-hierarchy-migrate/scripts/verify-doc-hierarchy.sh`) needs no change: it checks `project-decisions.md` existence (lines 71, 389) and legacy-path rg patterns (line 209); the index keeps the path; basis: grep at authoring.
- `agents/skills/learn/step-6-instruction-updates.md` line 121 cites the generic legacy path `docs/project-decisions.md` for other repos' deprecation flows: out of scope, untouched.
- The plan path was added to the answered question's `for:` list before review; the consumed prompt entry is deleted at landing; the origin row gains a `plan:` front-matter line at landing.

Decision points requiring a grill: none remain (the answer's Design decisions 1-4 settle home, supersession, sync shape, and language rule).

## Standing constraints

- Completed history is immutable: no edit to `docs/history/` bodies, the development-lessons corpus, family lesson files, or the skill-review log (ADR-0001).
- Plain edits to existing sentences: each edit lands in the paragraph, table row, or section that already owns the rule; the only new sections are the adr/ tree, the lifecycle section in `adr-format.md`, and its fork notice.
- Byte budget: `python3 scripts/skill_text_budget.py --check` reports 0 blocking ceiling breaches before and after; the deleted template block and location rows offset part of the additions, and any residual net growth is carried by the operator answer's recorded approval (Gate delta).
- Upstream sync safety: the adoption re-fetches upstream at execution, re-runs the supply-chain screen on the fetched diff (prose-only expected), and records both before the pin advances (vendored-asset sync rules).

## Evaluation Criteria

- `docs/maintenance/adr/` contains `adr-0001-*.md` and `adr-0003-*.md` through `adr-0007-*.md` (six files, no `adr-0002-*`), each holding its decision's full former inline content.
- `docs/maintenance/project-decisions.md` holds one line per active ADR and no `## ADR-` bodies (`rg -c '^## ADR-'` returns 0 matches).
- `rg -n 'ADR-0002' --glob '!docs/history/**' --glob '!docs/maintenance/development_lessons.md' --glob '!docs/maintenance/lessons/**' --glob '!docs/maintenance/skill-review-log.md' --glob '!docs/maintenance/adr/**'` returns no hits outside git history, allowed historical corpora, and the fold-provenance cross-reference inside adr-0006 (the excluded glob above; Design decision 2 keeps the supersession record beside the surviving content).
- `agents/skills/domain-modeling/adr-format.md` contains the lifecycle section, the trimmed Status enum, and a fork notice naming every local deviation; `SKILL.md` path-resolution and file-roles rows name the new home.
- `python3 scripts/skill_text_budget.py --check` exits 0; the em-dash gate exits 0 on every changed file; the public hygiene scan exits 0.
- `projects/.ai-playbook/skill-upstream-catalog.md` carries the adoption row with the advanced pin and the screen record.

## Review Scope

Must-fix: the Surface set mapped to tasks (Task 1: `docs/maintenance/project-decisions.md` plus the new `docs/maintenance/adr/` tree; Task 2: the six consumer cites; Task 3: the two skill files; Task 4: the catalog row; Task 5: validation sweep).
Out of scope, with reasons: completed-history corpora (development-lessons entries, family lesson files, skill-review-log.md, completed plans) are immutable per ADR-0001; number-without-path ADR cites (receiving-review SKILL.md, rfc-design SKILL.md, doc-hierarchy SKILL.md lines 109/111, doc-hierarchy-upkeep SKILL.md) resolve through the index unchanged; the doc-hierarchy verify script carries no ADR token and its existence checks keep passing with the index in place; `agents/skills/learn/step-6-instruction-updates.md` line 121 cites a generic other-repo path, not this home.
Conditional writes this plan sanctions: one stop-path backlog row under `docs/history/backlog/` (Task 1's missing-fold arm) and one learn-tail lesson in the development-lessons corpus (Task 5).

## Validation Commands

- `scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-06-domain-modeling-adr-lifecycle-fork-adaptation.md` (green; the final round re-runs the certified form at close)
- `python3 scripts/skill_text_budget.py --check` (0 blocking before and after the skill-text edits)
- `bash scripts/check-no-em-dash.sh file <changed-file>` (exit 0 per changed file)
- `bash scripts/scan-public-hygiene.sh` (exit 0 at the landing boundary)
- `rg -c '^## ADR-' docs/maintenance/project-decisions.md` (no output, exit 1: the index holds no inline bodies)
- `ls docs/maintenance/adr/` (six adr-NNNN files, no adr-0002)

The doc-hierarchy verify script is not run on this repo by design (ADR-0003: the instructions repo sits outside the migration-complete signal and the script fatals there); its green claim is verified by reading the existence-check loop (line 71), the legacy-path rg block (lines 207-211), and the self-test fixture section (line 389), done at r1 by both workers.

### Task 1: Local migration to the file-per-ADR home

- Create `docs/maintenance/adr/`. For ADR-0001 and ADR-0003 through ADR-0007: create `adr-NNNN-short-slug.md` (slug derived from the section title, kebab-case), moving the section's full body verbatim, with the heading `# ADR-NNNN: <title>` at file top.
- Do not create an `adr-0002` file. Verify the fold-forward instead: `adr-0006-*.md` keeps the sentence carrying the two-class backlog default, and the glossary entries `Sibling-doc restatement` and `Duplicate unit witness` exist unchanged; record both checks in the task log. adr-0006 deliberately keeps its ADR-0002 supersession-provenance sentence verbatim: it is the surviving record of the fold, and removing it would orphan the two-class default it carries. If either check is missing, stop and file a backlog row instead of patching here.
- Rewrite `docs/maintenance/project-decisions.md` as the index: a title, one sentence naming the adr/ home and the one-file-per-ADR rule, and a table with one line per active ADR (number, title, file link). No ADR bodies remain.
- Checkpoint: the migration commit contains only moves and the index rewrite.
- Files: `docs/maintenance/project-decisions.md`, `docs/maintenance/adr/adr-0001-*.md` through `adr-0007-*.md` (six files). Commit: one migration commit.

### Task 2: Consumer cite sweep

Update exactly these live cites; touch nothing else:

- `agents/skills/doc-hierarchy/SKILL.md` line 107: the ADR-0003 binding-decision cite gains the new file path (`docs/maintenance/adr/adr-0003-*.md`).
- `agents/skills/maintenance/template-execution.md` line 113: "per ADR-0002" becomes "per ADR-0006" (the fold-forward successor that carries the two-class default).
- `projects/.ai-playbook/agent_workflow_guidelines.md` line 1080: the ADR-0001 immutability cite moves from the inline home to the new file path.
- `agents/skills/doc-hierarchy/migration-map.md` line 60: the `project-decisions.md` mapping row gains the adr/ home and index roles.
- `projects/.ai-playbook/agent-runtime-layout.md` line 157: the domain-modeling path list names `docs/maintenance/adr/` and the index, and the legacy `docs/adr/` read-only fallback phrase is updated to the settled legacy rule.
- `README.md` line 85: the domain-modeling catalog row describes the file-per-ADR home and index.

Historical corpora (development-lessons entries, family lesson files, skill-review-log.md, completed plans) are never edited; ADR-number mentions without paths (receiving-review SKILL.md, rfc-design SKILL.md, doc-hierarchy SKILL.md lines 109/111, doc-hierarchy-upkeep SKILL.md) resolve through the index and stay untouched.
- Files: the six cited consumer files. Commit: one cite-sweep commit.

### Task 3: Vendored skill adoption

- `agents/skills/domain-modeling/adr-format.md`: update the vendored-from header's path parenthetical (line 3) to name the adr/ home and index; replace the Location and File-structure sections with the file-per-ADR home (`docs/maintenance/adr/`, `adr-NNNN-short-slug.md`, lazy creation of the directory and index), delete the one-file template block (byte payment), reverse the "do not create numbered-file ADR directories" prohibition, add the "When a decision changes" lifecycle section nearly verbatim from upstream with the local supersession refinement (fold still-binding content forward before deleting the file and its index line), trim the Status enum to `proposed | accepted` with the in-flight-only note, and restate Numbering as the highest `adr-NNNN` across the directory plus index.
- Add the post-adoption legacy rule to the rewritten Location section: a repo keeps its existing authoritative home until it migrates (an existing `docs/adr/` tree receives new ADR files there; an inline-only log keeps inline entries), and the lifecycle's fold-forward-then-delete supersession applies to whichever home is authoritative.
- Append a Local fork notice section to `adr-format.md` recording: the doc-hierarchy paths and one-line index, the Status enum trim, the fold-forward-before-delete refinement, the ASD-STE100 language rule with verbatim industry terms of art glossary-linked on first use, and the advanced pin.
- `agents/skills/domain-modeling/SKILL.md`: update the Step 0 doc-hierarchy decisions bullet, the legacy-layout decisions line, the File roles table row, the "Offer ADRs sparingly" pointer, and the doc-hierarchy Integration Points wording to the new home and index.
- Byte budget: the deleted template block and location rows offset part of the lifecycle-section and fork-notice additions; `python3 scripts/skill_text_budget.py --check` must exit 0 with 0 blocking breaches after the edits, and any residual net growth is carried by the operator answer's recorded approval (Gate delta).
- Files: `agents/skills/domain-modeling/SKILL.md`, `agents/skills/domain-modeling/adr-format.md`. Commit: one adoption commit (Task 4's catalog row may ride it).

### Task 4: Pin advance and catalog record

- Re-fetch upstream `mattpocock/skills` `skills/engineering/domain-modeling/ADR-FORMAT.md` at execution main; re-run the supply-chain screen on the fetched diff (expect prose-only); record the fetched commit in the task log. If the fetched section differs beyond the known delta (the lifecycle section and the Status-bullet removal), stop and record the new delta before adopting.
- Append the `projects/.ai-playbook/skill-upstream-catalog.md` adoption row: date, scope (domain-modeling at the new pin), outcome (lifecycle section adopted with the fork notice; pin advanced from `2b7ab8c` to the fetched commit), screen result.
- Files: `projects/.ai-playbook/skill-upstream-catalog.md`.

### Task 5: Validation sweep

- Run every Evaluation Criteria check; all green.
- `python3 scripts/skill_text_budget.py --check` exits 0 before and after the skill-text edits.
- Em-dash gate and public hygiene scan exit 0 over the changed file set.
- Learn tail: capture a lesson only if execution surfaced a non-obvious mechanical fact; otherwise record no-corpus-writes.
- Files: none (validation only); a learn-tail lesson would write the development-lessons corpus.
