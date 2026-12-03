# Plan: Cover every creation site in the execute-plan teardown duty

Backlog origin: docs/history/backlog/2026-12-04-execute-plan-teardown-misses-temp-sandboxes.md
Driving force: code-quality
Surface: agents/skills/execute-plan/archive-and-cleanup.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-04-execute-plan-teardown-recurrence.md
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-execute-plan-teardown-misses-temp-sandboxes-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (ef94b64ac)

## Terms

- Creation site: a location class where a run created durable state. The classes are the worktree registration, the task branch, gitignored artifact copies, and scratch directories or scratch git repositories.
- Teardown clean: the closeout claim that every creation site is verified removed or deliberately kept.
- Fixed-list wording: the Phase 5 duty's enumeration that names specific surfaces (the plan archive, the review records, the worktree, and the task branch) instead of the creation-site classes, so a run-introduced location class has no owning step.

## Why

The Phase 5 closeout duty carries Fixed-list wording: it enumerates cleanup surfaces by a fixed list that predates fold sandboxes, and its exit-path audit is path-bounded to the session tmp directory. A run that creates a scratch directory or scratch git repository in a new location class leaves that state with no owning closeout step: the 2026-12-04 witness stranded a scratch git repository in the system temp directory because no checklist item or audit clause reached it. The surface carries seen: 8 over the trailing 60 days; every prior fix covered another duty (archive ordering, disposal, inventory parity), none extended cleanup scope to out-of-tree state. The operator answered the recurrence question: approve the wording change; no mechanical sweep.

## Gist & Examples

TLDR: the Phase 5 closeout verifies every location class the run created state in, each class held by an owning verification condition, because a fixed surface list and a session-tmp-bounded audit strand any state the list and the path anchor predate.

Before: the success checklist verifies the plan archive, the review records, the worktree, and the task branch, while tmp verification lives in the exit-path audit and post-removal checks; the audit scans only the session tmp for throwaway scripts; a landing fold running a corpus migration created a scratch git repository in the system temp directory, and it appeared in no item and no audit path, so a clean-exit run reports success with the repository still on disk.

After: the checklist, the worktree closeout paragraph, and the exit-path audit say: verify every place the run created state. The checklist holds each class with an owning condition (the placement closeout item owns worktree registration, task branch, gitignored artifact copies, scratch directories, and scratch git repositories); the worktree closeout paragraph names its owned classes beside its lifecycle steps; the audit's location set extends from the session directory to every place the run created state, with scratch directories and scratch git repositories as its new audit targets and the worktree, branch, and artifact-copy classes cross-referenced to their owners. No validator, script, or gate is added; no duty moves between owners.

## Outcome

A completed run's teardown-clean claim covers every location class where the run created durable state.

- The Phase 5 success checklist, the worktree closeout paragraph, and the exit-path throwaway audit carry creation-site wording, each named class held by an owning verification condition.
- The exit-path audit's scope clause reaches run-created state wherever created, not only the session tmp enumeration.
- No validator, script, gate, or check is added; gate behavior is unchanged; no duty moves between owners.

Gate delta: none; no refusal class, check, fence, protocol layer, or schema field is added, removed, or tightened.

Follow-up disposition: none; the declined mechanical-sweep option stays recorded in the answered question file and the authoring entry's Rejected alternatives block.

## Assumptions

- assume the fix is a wording change only (duty-sentence rewrites in one file), per the operator's answered decision Option 1 ("Approve the wording change (Recommended)"); basis: docs/history/questions/2026-12-04-execute-plan-teardown-recurrence.md, answer recorded 2026-12-04 in commit 577ed82b4.
- assume the lean payment evidence is the manual numstat sum over the touched file (working tree pre-commit, then the committed delta at Phase 2) at or below zero; basis: scripts/cause_check.py lean-check registers the skip arm first and returns "skipped (not Resolution: lean)" with exit 0 whenever the plan header is not `Resolution: lean`, so the tool produces no net number for this plan; the entry's lean claim is carried by the payment task instead.
- assume the runtime twin needs no separate sync: the skills home is a symlink to this repository's agents/skills/ (no vendored twin exists), so the reworded duty is live at the runtime through the link; basis: the standing vendored-sync rules and the agents-skills-home-is-symlink record.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the checklist, the worktree closeout paragraph, and the audit together name every creation-site class from Terms; each named class is verified removed or deliberately kept by an owning condition; no duty moves to a new owner.
- regression safety: every existing pass and refusal result for the file's gates stays identical; the numstat sum for the file sits at or below zero.

**Done when:**
- the public hygiene scan exits 0 and the added lines carry no em-dash.
- `git diff --numstat main -- agents/skills/execute-plan/archive-and-cleanup.md` (working tree, pre-commit) sums to net zero or fewer added lines, re-run fresh against the committed delta at Phase 2.
- the audit's scope clause names run-created state wherever created, not only the session tmp enumeration; the placement closeout item names all four creation-site classes, each verified removed or deliberately kept by an owning condition; the worktree closeout paragraph names its owned classes (worktree registration, task branch) beside its lifecycle steps; together the three surfaces cover every class.

**Ship when:**
- none: repository-local skill-text wording change with no external release condition.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 1)

**Tests:**
- none; the plan adds no test

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- a standalone teardown validator or sweep script; reason: the operator declined that class (question Option 2), and its admission needs an out-of-repo witness none carries.
- a landing-helper post-land sweep (folding the enumeration into scripts/land_squash.sh); reason: it moves the duty out of the owning closeout text and grows a harness script, with the same missing out-of-repo witness.
- corpus lesson 606 edits; reason: the lesson already carries recall and the entry names it as the declined documentation-only alternative.

## Validation Commands

Plan-specific validation only; the project-wide final-boundary obligation stays owned by the suite policy (`test_suite_policy` = focused-never-full), not this block (validation authoring rule 45).

Working directory: the repository root (the run worktree). Commands run under the runtime shell (zsh), not /bin/bash.

Pinned commands:
```bash
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
bash scripts/check-no-em-dash.sh added-lines --base main -- agents/skills/execute-plan/archive-and-cleanup.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-12-05-execute-plan-teardown-misses-temp-sandboxes.md
git diff --numstat main -- agents/skills/execute-plan/archive-and-cleanup.md
```
The lean-check command exits 0 with `lean-check: skipped (not Resolution: lean)` for this plan's header; the skip is the expected result and the numstat sum is the net evidence. The em-dash and numstat gates read the working tree against main so they are meaningful at the task boundary before the commit; Phase 2 re-runs them fresh against the committed delta.

### Task 1: Reword the Phase 5 cleanup duty to creation-site coverage

Context surface: the plan's Terms, this task.

Files:
- `agents/skills/execute-plan/archive-and-cleanup.md`

- [x] In the Phase 5 **Success checklist**, reword the placement closeout item and the records-preservation item so each named creation-site class is verified removed or deliberately kept by an owning condition: the placement closeout item owns worktree registration, task branch, gitignored artifact copies, scratch directories, and scratch git repositories; the records-preservation item keeps its records duty unchanged. No class is named without an owning condition. [class: IMPLEMENTATION_REQUIRED]
- [x] In the **Worktree closeout** paragraph, add creation-site wording so the paragraph's closeout sentence verifies its owned classes (worktree registration, task branch) beside its existing lifecycle steps, keeping the paragraph's owner, references, and step order unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] In the **Exit-path throwaway-script cleanup** paragraph, extend the audit so its location set reaches every place the run created state, not only `{tmp_dir}/execute-plan/<PLAN_SLUG>/`: the new audit targets are scratch directories and scratch git repositories wherever the run created them, audited beside the .py/.sh/.csv/.txt/__pycache__ classes the paragraph already names; worktree registration, task branch, and gitignored artifact copies appear only as cross-references to their owning owners (the checklist item and the Worktree-first standard's transfer-out-and-deletion), never as new audit duties. [class: IMPLEMENTATION_REQUIRED]
- [x] Pay the added lines in the same file by tightening the enumeration prose within the three touched paragraphs (net non-test harness lines for the file at or below zero), with no wording change outside them. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → the pinned Validation Commands pass: hygiene exits 0; check-no-em-dash added-lines exits 0; the lean-check returns the expected skip with exit 0; the working-tree numstat sum is at or below zero. [class: REPOSITORY_TEST]
- [x] Commit: `skills: cover every creation site in the execute-plan Phase 5 teardown duty` [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

- Question file: docs/history/questions/answered/2026-12-04-execute-plan-teardown-recurrence.md (moved to answered/ by this archive commit; the `for:` list emptied: the backlog origin row is deleted by the same commit and the active plan path moves to the completed destination)
- Resolution: operator
- Operator answer (verbatim): "Approve the wording change (Recommended)"
- Deciding commit: 577ed82b4
