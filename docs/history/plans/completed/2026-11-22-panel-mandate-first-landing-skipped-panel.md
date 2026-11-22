# Plan: Panel mandate's first skipped landing: post-hoc panel and receipt visibility

Backlog origin: docs/history/backlog/2026-11-22-panel-mandate-first-landing-skipped-panel.md
Driving force: code-quality + automation
Plan review record: the review series .ai-playbook/reviews/2026-11-22-plan-review-panel-mandate-first-landing-skipped-panel-r*.md (the highest rN is authoritative, including any residual-findings list; the slug is the plan file name without its date prefix, in lowercase).
Execution budget: 2.5h total, largest task 1h
Executed: yes (branch tip recorded at landing; see landing commit)

## Terms

- witness landing: commit `6e40d42a3` (2026-11-22 11:26:34Z, "skills: admit only findings unrelated to the current feature to the backlog"), the first landing the panel mandate governed, which carried no panel record and no receipt line.
- delta base: `da40ca455`, the witness landing's parent commit, verified from disk (`git log --format=%P -1 6e40d42a3`); the panel reviews exactly `git diff da40ca455..6e40d42a3`.
- delta surfaces: the nine files the witness landing amended (AGENTS.md; agents/skills/receiving-review/SKILL.md; agents/skills/review-loop/SKILL.md; agents/skills/review-plan/SKILL.md; agents/skills/review-staging/SKILL.md; the four execute-plan modules archive-and-cleanup.md, phase-3-review.md, recovery-and-integration.md, subagent-prompts.md), read from `git show --stat 6e40d42a3`.
- post-hoc panel: the focused doing-code-review panel run after a landing, in staged mode, writing its staging record under `.ai-playbook/reviews/` per review-staging.
- prior partial panel: commit `e5fde74f6` (2026-11-22 11:57:02Z, "skills: close backlog-admission gaps found by the focused review panel"), a peer's earlier focused panel run over the same witness delta with a partial lens (contract-docs and correctness-completeness only) whose fixes are already folded into four of the nine delta surfaces on main and whose 577-byte stub record at `.ai-playbook/reviews/review-6e40d42a3-backlog-admission.md` carries no delta range and no verdict.
- rider: a follow-up edit on the execution branch that folds one panel blocking finding into a delta surface, committed before the landing so the panel's final run reviews the exact landed bytes.
- receipt line: the machine-checkable landing-commit line `Ad-hoc-panel-pass: <review record path> <Source digest>` the mandate orders for interactive operator-directed ad-hoc landings (AGENTS.md, Machinery admission protocol, the interactive operator-directed ad-hoc bullet).
- receipt-less landing: a commit touching operative-text paths whose message carries none of the covered shapes: the receipt line, a body reference to `docs/history/plans/`, or a citation naming a `.ai-playbook/reviews/` record path, so the mandate's evidence guarantee cannot be verified for it.
- operative-text paths: the mandate's governed set read as paths: `AGENTS.md`, `agents/skills/**`, `agents/hooks/**`, `scripts/**`, `docs/maintenance/**`, `projects/.ai-playbook/**` (the second guidelines home AGENTS.md cites normatively).
- warning-only audit: the new standalone checker `scripts/check_adhoc_panel_receipts.py`, which prints one advisory warning line per receipt-less landing it finds and never exits nonzero for findings.

## Why

The mandate's first governed landing skipped both the focused panel and the receipt line, so its nine amended operative surfaces carry no complete review record and no machine-checkable evidence; a peer's later partial-lens panel (commit e5fde74f6) folded four surfaces' fixes but left no delta range, no verdict, and no fixes folded on five of the nine surfaces. Unremediated, the review guarantee stays broken for landed text and every later interactive landing inherits the same unverifiable prose shape.

## Gist & Examples

TLDR: run the skipped panel post-hoc over the witness landing's delta with riders, and add a warning-only audit that names receipt-less landings, restoring the mandate's review guarantee (code-quality) and making future skips visible without a new blocker (automation).

Before: commit 6e40d42a3 claims "Focused review run" in prose; no staging record exists for it; nothing in the repository notices a receipt-less operative-text landing. After: a staging record with the verdict and any rider folds exists for that delta, and running `python3 scripts/check_adhoc_panel_receipts.py` prints one warning line naming 6e40d42a3 (and any later landing of the same shape), so the next interactive landing that skips the panel is visible the same day. Edge cases: history commits are immutable, so the audit keeps warning for the witnessed landing even after remediation; the warning is advisory and never blocks a lane, a landing, or a test run.

## Outcome

Restore the review evidence for the mandate's first skipped landing and make receipt-less landings visible.

- The witness landing's delta carries a post-hoc panel verdict with zero unresolved blocking findings, with valid findings folded on the delta surfaces and any finding whose fix exceeds them routed per the disposition arm Task 1 records.
- A runnable warning-only audit names every receipt-less operative-text landing since the mandate's own landing, today and on later runs, at a cost of one advisory line per finding.
- The mandate text itself stays byte-unchanged; the repository grows no new blocker.

Gate delta: adds one warning-only read-only audit script (findings are advisory stdout warnings; no refusal path, no gate, no validator, no schema field) and one advisory survey-arm citation line pointing at it; removes nothing; the remediation arm adds no machinery (a panel run under the existing doing-code-review arm semantics). The addition is priced by the witnessed incident this plan originates from (one receipt-less landing on mandate day one) and records its sunset and promotion criteria here: the audit stays warning-only; promotion to a blocking landing-time check happens only on a second true catch with the operator's explicit net-growth approval, review date 2027-02-21 aligned with the mandate's own review.

## Assumptions

- assume the delta base is `da40ca455`; basis: `git log --format=%P -1 6e40d42a3` re-derived from disk 2026-11-22 (twice, pre- and post-rebase).
- assume the delta surfaces list above is complete; basis: `git show --stat 6e40d42a3` read from disk 2026-11-22 (nine files, 33 insertions, 21 deletions).
- assume the enforcement arm is the warning-only audit; basis: the Machinery admission protocol's "new machinery lands warning-only or read-only" and "default to fewer blockers" rules - no operator net-growth approval exists for a new blocker, and the entry's own rejected alternative warns against pricing a blocking gate before the post-hoc panel; explicit none was rejected because the day-one witnessed catch shows the recurrence risk the audit prices at one advisory line. Simpler-design comparison: explicit none is simpler but leaves recurrence invisible, which is the exact urgency the entry records; the blocking checker's false-positive cost (one blocked landing) exceeds the audit's (one advisory line). Promotion path recorded in the Gate delta line.
- assume the verdict homes are the panel staging record plus a completion-pass disposition line; basis: origin acceptance rewrite - the entry's "recording the verdict on the origin row" encodes the superseded row-flip process (the no-shared-files model closes backlog items by deleting the row file at the authoring landing, so the row is not a durable verdict home); rewritten to the current SOT per the plans skill's origin-acceptance rewrite rule.
- assume the mandate text stays byte-unchanged; basis: the entry's scope arm orders it.
- assume the prior partial panel's state: commit e5fde74f6 (2026-11-22 11:57:02Z) folded fixes into four of the nine delta surfaces on main and left a 577-byte stub record without delta range or verdict; basis: git log/show and the stub read from disk during review round 1 premise verification.
Decision points requiring a grill: none remain.

## Standing constraints

- The mandate text (AGENTS.md, Machinery admission protocol, the interactive operator-directed ad-hoc bullet) is not edited by any task; findings about its wording route to the operator, never to an in-plan edit.
- The incident is cited in at most one line in operative text (skill text anti-growth rules); the dossier detail lives in this plan and the origin entry, never in skill files.
- The repository's suite policy is `focused-never-full` (`.ai-playbook/facts.md`): no task prescribes the full required inventory; final validation runs the focused suites over the changed files.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the audit's classification is deterministic - a commit is warned about exactly when it touches an operative-text path after, and excluding, the mandate landing and carries none of the three covered shapes (the receipt line, a body reference to `docs/history/plans/`, a `.ai-playbook/reviews/` record citation); the test suite pins each side of that boundary.
- coverage: the post-hoc panel reviews the full nine-file delta, not a subset, and its staging record names the delta base and head commits.
- non-blocking posture: the audit exits 0 when findings exist (warnings on stdout) and exits nonzero only on tool errors; no lane, landing, or test run consults it as a gate.

**Done when:**
- The post-hoc panel staging record exists under `.ai-playbook/reviews/`, names `da40ca455..6e40d42a3`, and reads zero unresolved blocking findings; valid findings land as riders on their delta surfaces, with the outside-surface disposition arm applied where a fix exceeds them.
- `python3 scripts/check_adhoc_panel_receipts.py` runs against repository history, prints a warning line naming 6e40d42a3, and exits 0.
- The new test suite passes and the focused suites over the changed files (per the repository's `focused-never-full` suite policy) are green.
- `python3 scripts/plan_readiness.py docs/history/plans/2026-11-22-panel-mandate-first-landing-skipped-panel.md` exits 0 with `OUTCOME: pass`.

**Ship when:**
- none stated; all work is repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/check_adhoc_panel_receipts.py` (Task 2) *(new)*
- `agents/skills/maintenance/survey-arms.md` (Task 3)

**Panel review surface (Task 1 riders land here; findings on these paths are in scope for the post-hoc panel):**
- `AGENTS.md` (Task 1)
- `agents/skills/receiving-review/SKILL.md` (Task 1)
- `agents/skills/review-loop/SKILL.md` (Task 1)
- `agents/skills/review-plan/SKILL.md` (Task 1)
- `agents/skills/review-staging/SKILL.md` (Task 1)
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 1)
- `agents/skills/execute-plan/phase-3-review.md` (Task 1)
- `agents/skills/execute-plan/recovery-and-integration.md` (Task 1)
- `agents/skills/execute-plan/subagent-prompts.md` (Task 1)

**Tests:**
- `scripts/test_check_adhoc_panel_receipts.py` (Task 2) *(new)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- the mandate text inside `AGENTS.md` (the interactive operator-directed ad-hoc bullet): frozen unchanged by standing constraint; wording findings route to the operator.
- `docs/history/**`: history surfaces are immutable context; the witness landing's bytes are never rewritten.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_check_adhoc_panel_receipts.py -q
python3 scripts/check_adhoc_panel_receipts.py
bash scripts/check-no-em-dash.sh added-lines --base <branch point>
bash scripts/scan-public-hygiene.sh
# final validation: the focused suites over the changed files per the repository's
# focused-never-full suite policy (.ai-playbook/facts.md), execution-selected; never
# the full required inventory.
```

### Task 1: Post-hoc focused panel over the witness landing delta

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `AGENTS.md`
- `agents/skills/receiving-review/SKILL.md`
- `agents/skills/review-loop/SKILL.md`
- `agents/skills/review-plan/SKILL.md`
- `agents/skills/review-staging/SKILL.md`
- `agents/skills/execute-plan/archive-and-cleanup.md`
- `agents/skills/execute-plan/phase-3-review.md`
- `agents/skills/execute-plan/recovery-and-integration.md`
- `agents/skills/execute-plan/subagent-prompts.md`

- [x] Verify the delta base from disk before any panel work: given `git log --format=%P -1 6e40d42a3`, expects the parent `da40ca455`; a mismatch stops the task before the panel with the observed value recorded [class: REPOSITORY_TEST]
- [x] Run the focused doing-code-review panel (staged mode) over `git diff da40ca455..6e40d42a3`, all nine delta surfaces, writing the staging record under `.ai-playbook/reviews/` that names the delta base and head: given the record, expects findings each carrying Comment and Analysis and the reviewed commit range stated [class: IMPLEMENTATION_REQUIRED]
- [x] Dedupe each finding against current main bytes before folding: given a finding whose fix is already present on main (the prior partial panel's folds, commit e5fde74f6 included), expects it recorded as already-mitigated with the fixing commit named, never re-folded; and expects the new staging record to state that it supersedes the stub record `.ai-playbook/reviews/review-6e40d42a3-backlog-admission.md` (which lives only in the primary checkout's gitignored audit home and carries no delta range and no verdict) [class: IMPLEMENTATION_REQUIRED]
- [x] Fold every valid blocking finding as a rider edit on its delta surface, committed on the execution branch before the landing, so the panel's final run reviews the exact bytes to be landed: given a folded finding, expects a rider commit touching only that finding's delta surface and a re-run of the panel at the post-fold head showing zero unresolved blocking findings; a valid finding whose fix exceeds the delta surfaces folds what its surface carries and routes the remainder through the backlog admission rule (fixed in the same run on the in-scope path, or dropped with the reason recorded in the staging record), the Review Scope extension paragraph being the surface authority [class: IMPLEMENTATION_REQUIRED]
- [x] Record the verdict: the staging record carries the final verdict line, and the completion pass folds a one-line disposition naming the record path into the archived plan's disposition section: given the completed run, expects the archived plan to cite the record path [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: `bash scripts/check-no-em-dash.sh added-lines --base <branch point>` and `bash scripts/scan-public-hygiene.sh` both exit 0 over the rider edits [class: REPOSITORY_TEST]
- [x] Commit: `plan: fold post-hoc panel riders for the witness landing delta`

### Task 2: Warning-only receipt audit script

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/check_adhoc_panel_receipts.py` *(new)*

Primary class anchors:
- `main` in `scripts/check_adhoc_panel_receipts.py`

- [x] `main` delivers receipt-less landing detection: given the repository's git history over commits after, and excluding, the mandate's own landing commit (a8250f245, 2026-11-22 02:33:04Z; the mandate cannot govern its own landing turn), expects one advisory warning line per commit that touches an operative-text path and carries none of the covered shapes (the receipt line, a body reference to `docs/history/plans/`, a citation naming a `.ai-playbook/reviews/` record path), and expects commit 6e40d42a3 among the warned set [class: IMPLEMENTATION_REQUIRED]
- [x] `main` delivers the covered-shape exemption: given a post-mandate operative-text commit whose message carries any covered shape (the receipt line, a body reference to `docs/history/plans/` such as the plan-execution landing grammar, or a `.ai-playbook/reviews/` record citation such as a receipt or review-record line), expects no warning for that commit, and the suite pins the start boundary (a8250f245 itself never warned) alongside both exempt shapes [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a git failure while reading history, expects a nonzero tool-error exit naming the failure and no findings output, so a broken read is never reported as a clean scan [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the behavior's failing check (tests, fixtures, and commands are selected at execution from repository evidence) [class: REPOSITORY_TEST]
- [x] Write minimal implementation
- [x] Run → expect GREEN: the task's test suite passes with the witnessed landing named [class: REPOSITORY_TEST]
- [x] Commit: `plan: add warning-only receipt audit for ad-hoc landings`

### Task 3: Survey visibility line and gates

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/survey-arms.md`

- [x] Add one advisory line to the survey arms naming the audit invocation (`python3 scripts/check_adhoc_panel_receipts.py`) and its warning-only posture, cited in at most one line: given the survey arms text, expects the line present and the skill-text byte-budget gate still passing; a breach pays with equivalent bytes in the same change [class: IMPLEMENTATION_REQUIRED]
- [x] Run the pre-landing gates: given the branch's full delta, expects `bash scripts/check-no-em-dash.sh added-lines --base <branch point>`, `bash scripts/scan-public-hygiene.sh`, and the focused test battery over the changed files' suites (per the repository's `focused-never-full` suite policy in `.ai-playbook/facts.md`; suites are execution-selected) all green [class: REPOSITORY_TEST]
- [x] Commit: `plan: cite receipt audit in survey arms`
