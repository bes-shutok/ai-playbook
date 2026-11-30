```toml
id = "weekly-skill-review"
cadence_days = 7
kind = "audit"
```

# Recurring task: weekly skill-review lane

You are running the `recurring task weekly-skill-review lane` in the repository at <REPO_ROOT> (the resolved repository root; this body runs verbatim in a fresh session with only that root). The registry consult owns this task's due-read and dispatch; this file is the run's procedure of record. The state record's additive `rotation_cursor` field carries the next batch start (cold start: cursor 0).

## Corpus and batch

The review units are one ordered list built from three segments, derived from the tracked tree at run time:

1. Skill segment: the top-level skill directories under `agents/skills/`, in lexicographic order of skill directory name (the stable recorded rotation order). Vendored `synced/` copies stay outside the rotation.
2. Maintenance segment: the Markdown files under `docs/maintenance/` (recursively), in path order.
3. Backlog segment: the top-level backlog item files (`docs/history/backlog/*.md`; the `completed/`, `deferred/`, and `rejected/` subdirectories are frozen history and stay outside), in basename order. Every top-level file is an open item, because a closed item has no file. The prompt entry files under `docs/history/prompts/` are not review units; the maintenance router processes them separately.

The tracked skill Markdown (excluding `synced/`), the maintenance segment, and the open backlog segment together form the run's live prose corpus; the same file set feeds the per-run em-dash diagnostic below.

Per run, the batch is the next `ceil(total_units / 6)` units of the combined ordered list, starting at `rotation_cursor` and wrapping to the list start, so every review unit is covered at least every six successful runs (about every six weeks at cadence 7). `total_units` is the combined list size counted at run time. The cursor is a plain index into the combined list: because the skill segment is the list's first segment and keeps its current size and order, an existing cursor value that points into the skill list names the same next skill unit as before the corpus expansion. A start index at or beyond the current `total_units` (the corpus shrank between runs) wraps modulo `total_units` before the batch is read.

## Defect classes

Review each batched unit (a skill directory, a maintenance Markdown file, or an open backlog item) for the five defect classes:

- Overcomplication: rules and guard ladders for problems never observed again, always-one-way branches, speculative generality.
- Repetition: the same rule or contract stated in multiple homes, including vendored-copy drift against the canonical files.
- Internal controversy: contradictory instructions within or across files, including superseded-but-undeleted text.
- Source-of-truth placement: content restating a topic owned by a canonical file, checked against `agents/skills/doc-hierarchy/content-ownership.md` (by reference; do not restate its table).
- Standing prose rules: section 39 of the repository's configured agent workflow guidelines (`projects/.ai-playbook/agent_workflow_guidelines.md`), expressly including the globish rule (39.2) beside the no-em-dash rule (39.1).

Per finding, record the evidence shape: file, line-precise span, defect class, and proposed remediation. The semantic review is bounded to the selected rotation batch and stays read-only and advisory: findings are review suggestions only; the semantic review never edits source files, moves, or reclassifies documents.

## Per-run read-only diagnostics

Each run additionally executes three read-only diagnostics and records their summaries in the run's aggregates record (Output discipline). None of them changes the audit outcome, the lane dispatch, or the state advance; a diagnostic that cannot execute is recorded in `last_result` and does not by itself constitute a failed run; the failure advance stays bound to the run's own end-to-end completion condition, and a nonzero exit carrying findings is an executed diagnostic (findings are classified, not a failure advance).

- Em dash scan over the full live prose corpus: build the corpus file list (one path per line) and run `bash scripts/check-no-em-dash.sh stdin` with that list on stdin. Known residual: an em dash inside the backticked quoted app refusal message in `agents/skills/agterm/reference.md` (line 868 as of 2026-10-27) is a KNOWN literal-data residual, deliberately kept because the dash is part of the documented output, not prose punctuation; the residual row `docs/history/backlog/2026-10-27-emdash-residuals-open-rows-and-literal.md` owns the live location, and the classification matches on the quoted string, never on the line number. Every other hit reports as new with its `path:line` evidence.
- Duplication report over the skills and the live maintenance docs: `python3 scripts/skill_text_duplication.py agents/skills/ docs/maintenance/`. The script excludes `docs/history/` and `synced/` subtrees itself, always reports `OUTCOME: pass`, and its per-file repeated-span percentages, duplicated sentences, and cross-file intersections are data, never failures.
- Byte-budget report over the skill corpus: `python3 scripts/skill_text_budget.py --check`. Promoted blocking 2026-11-10: CEILING BREACH rows (a skill file over the 100000-byte single-read ceiling) fail standalone `--check` with `OUTCOME: fail` (exit 1); advisory BREACH, CAPS GAP, STALE CAP, and PILOT rows stay report-only; rolling-log rows are informational against the 262144-byte tool hard cap; `--check --suite` prints all classes and always exits 0.

## Upstream change check and adoption

This arm sits outside `## Per-run read-only diagnostics` because clean upstream updates write adopted files and baseline updates (`AGENTS.md` Skill text anti-growth rules). Each run checks every tracked skill in `projects/.ai-playbook/skill-upstream-catalog.md` whose row carries a published upstream source (read-only network fetch; a fetch failure reports that skill as unavailable and never fails the run):

- **Eligibility and baseline diff:** only `Vendored` and `Partially vendored` rows whose tracked skill has a pinned `Upstream baseline` commit SHA and no compatibility-review hold are eligible for automatic adoption. For each eligible skill, compare every file in the upstream skill directory (including supporting files) between that skill's recorded `Upstream baseline` commit and upstream's current default-branch revision by file identity. `Adapted` rows, compatibility-held rows, and unpinned rows stay report-only (never auto-adopted): report detected changes or `unpinned` status in the aggregates record.
- **Assessment and automatic adoption:** before integrating any detected upstream delta, apply the supply-chain risk assessment and sync steps in `AGENTS.md` `Vendored Asset Sync Rules` (external-source threat screening outside section 64, diff, hygiene scan). On a clean assessment, apply the upstream delta automatically while preserving deliberate local deviations named in each file's `Local fork notice`, the catalog's `Local overlap / notes`, and git history for tracked files lacking a `Local fork notice`, advance only that adopted skill's `Upstream baseline` commit SHA (never advancing a held or unavailable sibling skill's baseline in a multi-skill row) and add a `Last upstream check` row in `projects/.ai-playbook/skill-upstream-catalog.md`, and land under `## Output discipline`.
- **Genuine uncertainties (per-skill hold):** skip automatic adoption for that skill only and route to the operator on an unresolvable fork conflict, an upstream change adding repository gates, hooks, or scripts or requiring new local-fork rules outside the skill's existing notice or catalog notes, an upstream deletion or rename, or a flagged supply-chain assessment. In an unattended run, file one per-skill backlog origin (under the dedupe-and-fold check) and a linked question file under `docs/history/questions/` whose `for:` lists only that origin (per `root-cause` `How to ask`, never filling `answer:`), log the skill as held, and finish the audit and `rotation_cursor` advance normally.
- **Trial sunset:** review after Run 5 in `docs/maintenance/skill-review-log.md` (three weekly runs from 2026-12-01), and retire this section if those runs produce zero useful adoptions (witness: `docs/history/questions/answered/2026-12-01-weekly-upstream-skill-check.md`).

## Output discipline

One aggregates-only record is appended to `docs/maintenance/skill-review-log.md` (create-if-absent); no per-unit rows beyond batch membership. The aggregates record additionally carries, compactly: the combined corpus size (the three segment counts and their total), the selected batch (the cursor range and its unit names), the three diagnostic summaries (em dash hits split into known and new with `path:line` evidence, the duplication report's headline numbers, the byte-budget report's breach and gap counts), the upstream-arm summary (checked, adopted, unavailable, held or unpinned skills, and trial run count toward the Run 5 review boundary), and path-and-line evidence for every surfaced semantic finding. One backlog origin per actionable finding, or one batched origin per cluster, each origin passing the audit lane's dedupe-and-fold exists-check (the existing top-level item files) before filing, shaped per receiving-review's Backlog capture item shape. The run record, filed origins (with any per-skill question files), and any clean upstream adoptions with their catalog baseline updates commit under the tracked-artifact commit discipline: merge landing lock with bounded wait, default-branch re-verification at commit time, the em-dash gate over the changed paths, commit-before-stamp ordering, and the timeout's pending-artifact stranding record. Outside clean upstream adoptions under `## Upstream change check and adoption`, the audit never edits source files.

## Caps

At most 2 sub-agents and the recorded token budget; idle/off-peak preferred; the consult's one-day failure advance applies on a failed run (the recorded supersession of the origin's no-advance fail-open wording).

## State advance

State advance: advance `rotation_cursor` by the batch size modulo `total_units` only when the batch completed end to end; stamp `next_due` at completion plus the task's `cadence_days`, set `last_run_at` and a one-line `last_result`, and reset `consecutive_failures`, through the record's atomic-replace rules.
