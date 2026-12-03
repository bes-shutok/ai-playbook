# Plan: Isolate session-rem manual windows from the daily evidence

Backlog origin: docs/history/backlog/2026-11-28-session-rem-weekly-digest-replaces-daily-evidence.md
Driving force: code-quality
Surface: agents/skills/session-rem/SKILL.md
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-11-28-session-rem-weekly-digest-replaces-daily-evidence.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-session-rem-isolate-manual-windows-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (cb5ae42f)

## Terms

- **Gather recipe:** the `### Gather` step of the daily remember pass in `agents/skills/session-rem/SKILL.md`, the prose this plan rewrites.
- **daily window:** the pinned window the remember pass fixes by default: end now, start now minus the configured hours.
- **manual window:** an operator ask whose named window differs from the default daily window (for example a seven-day review).
- **manual window run:** a remember-pass run for a manual window; shortened to "manual run" after first use.
- **manual root:** the root a manual window run resolves for both readers, the digest reader receiving it as `--out-root` and the friction reader receiving its `session-rem/friction-audit` subfolder as `--out-dir`: `<output root>/session-rem/manual/<start-date>_to_<end-date>/` (UTC dates, matching the day folder's date basis); when that folder already exists, any manual run resolves a fresh folder by suffixing the run's own UTC wall-clock start (not the window start) in ISO 8601 form onto the span name.
- **output root:** the folder digests are written under, resolved as the skill's Configuration section states; already covered by the repository ignore rules.
- **day folder:** `<output root>/session-rem/<date>/`, holding one day's digest; the date is the window end's UTC date.
- **digest reader:** `scripts/session_digest.py`, bundled with the session-rem skill; it takes the per-run `--out-root` override.
- **harvest-owned output directory:** `<output root>/session-rem/friction-audit`, the friction-reader output folder the daily pass uses so its checkpoints advance from run to run.
- **friction checkpoints:** the watermark state the friction reader keeps inside its output folder, so each run reads only rows newer than the last.
- **friction reader:** `agents/skills/maintenance/scripts/friction_audit_quant.py`, owned by the maintenance skill; invoked, never changed here.
- **monthly distill:** the session-rem monthly pass that reads the saved daily day folders under the main output root.
- **memory guard:** `scripts/py_guard.sh`, the wrapper that gives a Python process a hard memory ceiling.
- **reader tests:** the session-rem reader's unittest suite under `agents/skills/session-rem/tests/`, run from the skill folder.
- **span-keyed:** the manual folder name carries both window dates, so two distinct manual windows sharing an end date still get different folders.
- **synthetic store:** a fixture session store built for the isolation exercise, read through the readers' existing store-path overrides.

## Why

A manual run's digest whose window shares an end date with the daily pass writes into the same date-keyed day folder and atomically replaces the daily evidence, as the origin row reproduced with a seven-day run ending 2026-11-28. The digest reader already accepts an output-root override; the recipe simply never routes manual windows through it, so the fix is to teach the recipe the routing instead of changing the reader's layout.

## Gist & Examples

TLDR: manual session-rem windows write under their own span-keyed root, so a same-date review stops replacing the daily evidence, preserving code-quality in the evidence record.

Before: a 24-hour digest lands in `<output root>/session-rem/2026-11-28/`; a later seven-day manual window run ending the same day rewrites that same folder, and the daily evidence a filed row cites no longer exists in the cited form.

After: the seven-day manual window run writes to `<output root>/session-rem/manual/2026-11-21_to_2026-11-28/session-rem/2026-11-28/`, its friction output lands under that manual root, and the daily day folder and its friction checkpoints keep their bytes. A run whose window matches the default daily window keeps today's paths exactly.

## Outcome

Manual window runs preserve the daily day folder they share an end date with.

- A manual run's digest and friction output land under the manual root, named by the window span.
- The daily day folder and the harvest-owned friction checkpoints stay byte-identical across a same-date manual run.
- The daily and monthly folder formats and the reader code stay unchanged, so the monthly distill reads exactly what it read before.

Gate delta: none; no new refusal class, hard gate, fence, schema field, or dispatch-pausing condition, and none removed.

## Assumptions

- assume both readers need no code change; basis: the digest reader resolves `--out-root` per run today (`resolve_out_root` in `scripts/session_digest.py`), the friction reader takes `--out-dir` today, and the manual root stays under the already-ignored output root so the reader's ignore-rule refusal passes unchanged.
- assume manual runs never feed the monthly distill; basis: the distill due rule reads only `<output root>/session-rem/monthly/` and the saved daily day folders, and the manual root is a separate subtree.
- assume no tracked file quotes digest content; basis: the session-rem hard gate keeps digest output outside the tracked tree, and this plan edits recipe prose only.
- assume this routing does not cover the origin row's concurrent-daily sub-class; basis: the row's 2026-12-03 recurrence records two ordinary daily-window passes racing the same date folder seconds apart, both daily-rooted writers the manual routing never touches, and the row routes that sub-class to a write-time guard (a claim or lock file, or an end-timestamp-keyed folder) whose machinery admission would be refused by default on in-repository witnesses alone; this plan's scope stays the manual-vs-daily and distinct-manual-window collisions its own evidence names.

Decision points requiring a grill: manual-root placement: same-output-root span-keyed subtree selected over a separate top-level ignored home (receipt 2026-11-28, origin row Follow-up section, Gist and Task 1); manual-window routing: recipe-side output-root override selected over changing the reader's output key (receipt 2026-11-28, origin row Follow-up section, Why and Assumptions)

## Evaluation Criteria

**Quality dimensions:**

- correctness: with a synthetic store, a daily run and a manual run sharing an end date leave the daily day folder and its friction checkpoints byte-identical, verified with byte comparison.
- maintainability: the recipe states both routings inside the existing Gather prose; `git diff --numstat` over `agents/skills/session-rem/SKILL.md` shows lines added no greater than lines deleted.
- scope: the reader code and the daily and monthly folder formats stay unchanged, and the reader tests pass without modification.

**Done when:**

- the Gather recipe routes a manual window to the manual root for both readers and keeps the daily path for a daily-window run.
- the synthetic same-date exercise shows the daily evidence byte-identical and the manual run's digest present under the manual root.
- the reader tests pass under the memory guard, and the file's net line change is zero or negative.

**Ship when:**

- none; the change is repository-local with no external release condition.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/session-rem/SKILL.md` (Task 1)

**Tests:**
- `agents/skills/session-rem/tests/` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/session-rem/scripts/session_digest.py`; the reader's output-key layout is the priced alternative this plan declined, and a script edit belongs to that separate decision
- `agents/skills/maintenance/scripts/friction_audit_quant.py`; the friction reader is owned by the maintenance skill and only invoked here
- `docs/maintenance/recurring-tasks/friction-audit.md`; the data map is unchanged by a recipe-side routing fix

## Validation Commands

The tasks define the behavior checks; execution selects the focused commands from repository evidence. Expected checks: the reader's unittest suite under the memory guard, a same-date daily and manual run over a synthetic store with byte comparison of the daily day folder and friction checkpoints, and the numstat line bound on the recipe file.

### Task 1: Route manual windows through the manual root in the Gather recipe

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Rewrite strategy: fold the manual branch into the existing Gather lines in place; offset the Terms additions by merging adjacent definitions; never trim the memory-guard or coverage-lines-first guidance to pay the numstat witness; if the line budget cannot hold without cutting load-bearing guidance, stop and report rather than cut.

Files:
- `agents/skills/session-rem/SKILL.md`

- [x] The Gather recipe routes a manual window by operator intent: given an operator ask that names a window other than the default daily window, the recipe directs the digest reader to `--out-root <manual root>` and the friction reader to `--out-dir <manual root>/session-rem/friction-audit`, and the daily and monthly paths stand untouched; given the default ask (or a rerun of the default window), the recipe keeps today's paths exactly, preserving the reader's intentional same-window rerun replacement. [class: IMPLEMENTATION_REQUIRED]
- [x] The manual root is span-keyed with its mechanical rerun trigger and reuse semantic stated: given two distinct manual windows sharing an end date, the folder name carries both dates so the second run cannot replace the first; the recipe states that when the span folder for the window already exists, any manual run resolves a fresh folder by suffixing the run's own UTC wall-clock start (not the window start) in ISO 8601 form onto the span name (the original span folder stays untouched), and that a span folder reused by an operator override holds rows since that folder's own reader state. [class: IMPLEMENTATION_REQUIRED]
- [x] The closing summary names the manual evidence: given a manual run, the closing summary in the skill's Prune and index step names the manual root and the window, every evidence citation names them too, and both state the friction coverage the folder's reader state carries per source: the reader's store sources cover rows since the window start in a recipe-fresh folder and rows after the folder's last run in a reused folder, while the reader's log source follows the folder's day watermark (a fresh folder mines the complete log days the directory holds; a reused folder re-mines the current day), so a filed row never cites the daily day folder for manual evidence. [class: IMPLEMENTATION_REQUIRED]
- [x] The skill's Terms stay true under the new routing: given the rewritten recipe, the SKILL.md Terms entry for the harvest-owned output directory reads that the daily pass uses it and a manual run uses its own root's friction folder, and the Configuration table's metrics_dir purpose row names the manual subtree, so no skill text pins manual friction output to the harvest folder or enumerates the root's contents without it. [class: IMPLEMENTATION_REQUIRED]
- [x] Witness: the rewritten Gather prose holds both routings with no net line growth; expects `git diff --numstat` over the file to show lines added no greater than lines deleted. [class: REPOSITORY_TEST]
- [x] Commit: `session-rem: route manual windows under their own root`. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Prove the same-date daily and manual runs stay isolated

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/session-rem/SKILL.md` (verification target from Task 1, unchanged by this task)

- [x] Same-date isolation exercise: given a synthetic store and a daily window run followed by a manual run sharing the end date, both following the rewritten recipe with execution selecting the readers' existing store-path overrides so both readers read only the synthetic stores and never the real ones, and with the exercise's output root resolved to a temporary ignored root (the origin row's reproduction shape), never the live output root, expects the daily day folder and its friction checkpoints byte-identical before and after the manual run, and the manual run's digest present under the manual root. [class: REPOSITORY_TEST]
- [x] Reader tests stay green with the readers untouched: given the reader suite under the memory guard, expects every test passing with no test file and neither reader script modified by this plan. [class: REPOSITORY_TEST]
- [x] Rerun isolation: given a manual run followed by a second manual run of the same window, the second resolves the suffixed span folder and the first span folder's files stay byte-identical. [class: REPOSITORY_TEST]
- [x] Commit: `session-rem: verify manual-window isolation on a same-date pair`. [class: IMPLEMENTATION_REQUIRED]

## Residual findings (cap closure)

The review loop reached its round cap with the r4 final pass (commit ee6c3276d under review) reporting one blocking finding: the friction coverage statement was source-blind for the reader's log source (`_scan_logs` is day-watermark bounded and takes no since bound, so a fresh folder mines every complete log day the directory holds). The finding's premise was verified against the reader source and the fix is folded into this plan post-cap (the per-source coverage wording in Task 1, the wall-clock suffix pin, and the rerun-isolation witness) without a further panel round, so the folded wording is unreviewed by a panel. The r4 record at `.ai-playbook/reviews/2026-11-28-plan-review-session-rem-isolate-manual-windows-r4.md` stands `ready=no`; accepting this residual (or ordering one more verification round) is the operator's call before the plan executes.

Supersession (2026-12-04, execution): the coverage wording this section folded post-cap was corrected by the execution review rounds; commits a42dab366, 63ae88084, and cb5ae42f carry the authoritative form in agents/skills/session-rem/SKILL.md (the fresh-folder log leg mines every log day the directory holds, the current partial day included; the reused-folder leg states the watermark mechanism cadence-free; the store-source reuse bound is inclusive at the window start and exclusive at the folder's reader state). The Task 1 checkbox text above stays as frozen history; the r4 gloss's completeness half (every complete log day) is corrected by this note.

## Disposition of question file

- Resolution: lean (header); no operator answer was required for execution (the lean-check admission is witnessed by the net-line-zero witness: the branch's skill-file delta is 11 added / 11 deleted).
- Deciding commit: cb5ae42f (2026-12-04, the run branch's final content commit) executed this plan; the archive transition commit moves this file.
- The question file docs/history/questions/2026-11-30-session-rem-digest-reader-recurrence.md answered "Proceed with draft (Recommended)" for the authoring entry this plan came from; its for list names the backlog origin row and that (since-pruned) prompt entry only, both absent from disk after this archive, so this same change moves the answered file to docs/history/questions/answered/ (keep arm: the answer is the standing approval for the draft-proceed route this plan executed).
