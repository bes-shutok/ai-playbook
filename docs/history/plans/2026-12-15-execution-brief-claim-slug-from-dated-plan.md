# Plan: Tie the execution claim slug to the one slug rule

Backlog origin: docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md
Design input: docs/history/prompts/plan/2026-12-14-execution-brief-claim-slug-from-dated-plan.md
Driving force: reliability
Surface: agents/skills/execute-plan/worktree-first.md, agents/skills/maintenance/template-execution.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md agents/skills/execute-plan/run-setup.md:33 agents/skills/execute-plan/worktree-first.md:14 agents/skills/maintenance/template-execution.md:24 scripts/execute_plan_runtime.py:780
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-15-plan-review-execution-brief-claim-slug-from-dated-plan-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1h total, largest task 0.5h
Executed: yes (8f456fc4c5f781284455c046ec45f57aff6ea85a)

## Terms

- Claim: the task branch itself. `git branch <name> <base>` creates it, and git refuses when the name exists (`agents/skills/execute-plan/worktree-first.md`).
- Claim name: the branch name of an execution claim, `exec/<plan-slug>-t<N>`.
- Plan slug (`<PLAN_SLUG>`): the name part that a plan file gives to its session directory. A dated file `YYYY-MM-DD-<name>.md` gives `<name>`. The rule is in `agents/skills/execute-plan/run-setup.md:33`.
- Lowercase placeholder: the spelling `<plan-slug>` in the claim lines. The uppercase `<PLAN_SLUG>` is the defined one. No line says that the two are the same name.
- Dated name: a claim name that keeps the date, for example `exec/2026-12-13-foo-t1`. No claim on disk has one.
- Net growth: non-test lines added to harness surfaces (paths under `agents/` or `scripts/`, and `AGENTS.md`) minus lines removed. A self-test file is not a harness surface.
- Dry patch: the planned text edit applied to a scratch copy, so the line and byte change is measured before the plan is certified.

## Why

Two execution runs took the same plan within one minute and wrote the same change on two branches. The first claimed `exec/racing-question-file-appends-corrupt-frontmatter-t1`. The second claimed the same name with the date kept: `exec/2026-12-13-racing-question-file-appends-corrupt-frontmatter-t1`. Git compares exact names, so the second claim passed, and the two runs did not see each other. One landing then stopped on a rebase conflict after the other run had landed the plan.

The slug rule already exists. `agents/skills/execute-plan/run-setup.md:33` defines `<PLAN_SLUG>` and says to strip the leading date. The code that reads claim branches strips it the same way (`scripts/execute_plan_runtime.py:780`). But the claim lines write the lowercase `<plan-slug>`, and nothing ties it to the defined name. The shared vocabulary entry for the task branch (`agents/skills/execute-plan/worktree-first.md:14`) and the claim sentence of the execution payload (`agents/skills/maintenance/template-execution.md:24`) both use the lowercase name with no definition. A run that fills the placeholder from the plan file name keeps the date. The rule was not missing. The claim lines never point to it.

## Gist & Examples

TLDR: tie `<plan-slug>` to the existing slug rule at the two places that a run reads when it claims, so every run builds the same claim name from the same plan. Driving force: reliability.

**Before:** the claim lines write `exec/<plan-slug>-t<N>` and define the placeholder nowhere. A run fills it from the plan file name and keeps the date, so its claim name differs from a peer's name for the same plan.

**After:** the task-branch entry in the vocabulary home says that `<plan-slug>` is `<PLAN_SLUG>` and gives the rule with one example. The claim sentence of the execution payload points to that entry at its first use of the placeholder. Both runs build the same name, so the second `git branch` refuses and the second run stands down.

Examples (Task 2 applies each one and records the result):

- Plan file `2026-12-13-racing-question-file-appends-corrupt-frontmatter.md` gives the claim name `exec/racing-question-file-appends-corrupt-frontmatter-t1`. A second run that follows the entry builds the same name, so git refuses its claim.
- A plan file with no date prefix, `foo.md`, gives `exec/foo-t1`. This is the third case of the existing rule.
- A dated plan directory `2026-12-13-foo/` gives `exec/foo-t1`. This is the second case of the existing rule.
- A takeover claim keeps its form: `exec/<plan-slug>-t<N+1>` where `<plan-slug>` is the same slug (`agents/skills/maintenance/template-execution.md:24`).

Rejected shapes, each with its evidence:

- Widen the claim check to match the slug across `exec/*` and `plan/*`, and run it again just before the claim. It adds a check on a guard path for a defect that the definition removes, and the survey reader already matches on the date-stripped stem (`scripts/execute_plan_runtime.py:780`). A regression guard in the Validation Commands lists any dated `exec/*` branch. If a dated claim shows up after this change, that is a new witness and the check is then a candidate (`agents/skills/maintenance/guards.md:13`).
- Rely on operator review of each brief. The defect recurred inside one run with two briefs (`docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md`).
- Define the slug a second time in the payload. It makes two homes for one rule, and the rule already has one (`agents/skills/execute-plan/run-setup.md:33`).
- Rename the lowercase placeholder to `<PLAN_SLUG>` on every line. It touches a dozen or more lines across six or more files for no change in meaning (`agents/skills/maintenance/guards.md:13`, `agents/skills/maintenance/template-unblock.md:32`, `agents/skills/execute-plan/archive-and-cleanup.md:100`, `agents/skills/execute-plan/run-setup.md:77`).

## Outcome

Aim: two runs that take the same plan build the same claim name, so git refuses the second claim.

- The task-branch entry in `agents/skills/execute-plan/worktree-first.md` ties `<plan-slug>` to `<PLAN_SLUG>`, states the rule, and gives one dated example.
- The claim sentence in `agents/skills/maintenance/template-execution.md` points to that entry at its first use of the placeholder.
- No script, gate, check, state field, or token is added. Each edit is in place, on one existing line.

Gate delta: none. The plan adds no refusal class, hard gate, fence, protocol layer, schema field, or pausing task condition, and removes none. It adds a definition to one entry and one pointer to one sentence.

## Assumptions

- assume the slug rule in `agents/skills/execute-plan/run-setup.md:33` is the right one to point to; basis: it is the canonical session-slug rule, and the claim-reading code strips the date the same way (`scripts/execute_plan_runtime.py:780`). Task 2 applies the rule to the plan names that have a claim branch on disk and checks each result against its branch name.
- assume the two witnessed runs read the claim lines and no other text when they built the name; basis: the origin row's observed text (`docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md`). The session transcripts are not in the repository, so this is the row's statement.
- assume the other claim lines need no edit; basis: they use the same placeholder, and the term entry is the vocabulary home for the task branch. Task 2 lists each line that uses the placeholder (`agents/skills/maintenance/guards.md:13`, `agents/skills/maintenance/template-unblock.md:32`, `agents/skills/execute-plan/run-setup.md:77`, `agents/skills/execute-plan/archive-and-cleanup.md:100`, and the other lines of the execution payload) and records that each one reads the same name.
- assume the pointer fits the lean claim; basis: the dry patch on a scratch copy on 2026-12-15 changed one line in each file and added no line. `worktree-first.md` grew from 6391 to 6628 bytes, far below its cap of 18158. `template-execution.md` is already above its advisory cap (44939 bytes against 42451). The pointer is fixed to the short form "(`<plan-slug>`: see `worktree-first.md`, Terms)", about 50 bytes. Replacing the stale-claim measurement parenthetical (about 150 bytes), which `agents/skills/maintenance/guards.md:13` already states, by "(measured per the Branch arm, `agents/skills/maintenance/guards.md`)" saves about 80 bytes, so the file shrinks by about 30. Review round 1 found that no suite under `scripts/` pins the trimmed words, so the trim is allowed. Task 1 repeats the measure on the real edit.
- assume `agents/skills/maintenance/template-unblock.md:37` is not a second slug rule; basis: it says which text names the target plan (the leading plan path before " (unblock"), and the slug is still built from that plan by the same rule.
- assume Seen is 41, not 1; basis: `python3 scripts/cause_check.py seen --repo . --exclude docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md agents/skills/maintenance/template-execution.md agents/skills/execute-plan/worktree-first.md` printed 41 on 2026-12-15. The design input counted only its own run. None of the 41 matches is about slug derivation, so T1 fires on the count, not on a repeat of this defect.
- assume a claim name with a task ordinal `-t<N>` and no date is the only claim form in use; basis: every `exec/*` branch on disk on 2026-12-15 has no date, and every one except `exec/runtime-specific-locators-closeout` ends in `-t<N>`. Task 2 pairs only the branches that end in `-t<N>`.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the entry and the pointer give a claim name that equals the claim branch of each plan that has one on disk, and every example above resolves as stated.
- simplicity: two existing lines are edited in place; no script, gate, check, field, or token is added; net harness lines are zero or less, and the bytes of `template-execution.md` do not grow.
- consistency: the entry says that the lowercase placeholder is the defined `<PLAN_SLUG>`, and no other line gives a second rule for the slug.

**Done when:**
- A grep shows the task-branch entry names `<PLAN_SLUG>`, the date-strip rule, and `run-setup.md`, and that line 24 of the payload points to the entry.
- Every example in the Gist is recorded with the claim name that the edited text gives.
- No file under `agents/` writes a claim name with a date (`exec/` followed by a date).
- The size-budget, duplication, and pinning suites pass.
- The origin row records the change and its commit.

**Ship when:**
- none: no deployed, cross-team, or human-owned condition applies.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/worktree-first.md` (Task 1, the task-branch entry)
- `agents/skills/maintenance/template-execution.md` (Task 1, the claim sentence)

**Tests:**
- none: the change adds or edits no test.

**Docs:**
- `docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md` (Task 2, one witness paragraph)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/guards.md`, `agents/skills/maintenance/template-unblock.md`, `agents/skills/execute-plan/run-setup.md`, and `agents/skills/execute-plan/archive-and-cleanup.md`; renaming the placeholder and a slug-matching claim check are rejected alternatives.
- The claim-reading code and its tests; they already strip the date.

## Validation Commands

```bash
sed -n '14p' agents/skills/execute-plan/worktree-first.md | grep -c -F '<PLAN_SLUG>'
sed -n '14p' agents/skills/execute-plan/worktree-first.md | grep -c -F 'YYYY-MM-DD-'
sed -n '14p' agents/skills/execute-plan/worktree-first.md | grep -c -F 'run-setup.md'
sed -n '24p' agents/skills/maintenance/template-execution.md | grep -c -F 'worktree-first.md'
git diff --numstat "$(git merge-base HEAD main)" -- agents/skills/execute-plan/worktree-first.md agents/skills/maintenance/template-execution.md
wc -c < agents/skills/maintenance/template-execution.md; git show "$(git merge-base HEAD main)":agents/skills/maintenance/template-execution.md | wc -c
grep -rn -E 'exec/[0-9]{4}-[0-9]{2}-[0-9]{2}-' agents/
git branch --list 'exec/[0-9][0-9][0-9][0-9]-*'
mise run test:required -- --suite scripts/test_skill_text_budget.py --suite scripts/test_skill_text_duplication.py --suite scripts/test_execute_plan_worktree_bootstrap.py --suite scripts/test_harness_policy_contract.py --suite scripts/test_linked_sync_instruction_contract.py --suite scripts/test_retry_claim_intent_preservation.py --workers 4
bash scripts/scan-public-hygiene.sh
bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base HEAD main)" -- agents/skills/execute-plan/worktree-first.md agents/skills/maintenance/template-execution.md
```

Expected: each of the first four commands prints 1 (one literal per command, so an entry that holds only one of the three literals fails); the numstat shows one line added and one removed in each file; the first `wc -c` result is at or below the second (the base size); the dated-name grep and the dated-branch listing print nothing. The last two are regression guards: they pass on the base today and fail if a dated claim name is written into `agents/` or created as a branch. The suites pass, and the hygiene and em-dash scans exit 0.

### Task 1: Tie the claim slug to the slug rule

Context surface: the plan's Terms, this task, and the Gist & Examples; referenced, never restated.

Files:
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/maintenance/template-execution.md`

- [ ] Before the edit, apply the planned wording to scratch copies of both files and record the line and byte change of each; given the copies, expects no line added, `worktree-first.md` far under its cap of 18158 bytes, and `template-execution.md` at or below its base size of 44939 bytes. [class: IMPLEMENTATION_REQUIRED]
- [ ] In the task-branch entry of `worktree-first.md` (line 14), after the execution claim name, state that `<plan-slug>` is `<PLAN_SLUG>`, the canonical session slug of `agents/skills/execute-plan/run-setup.md`, which is the plan file name without `.md` and without its leading `YYYY-MM-DD-`, with the example that `2026-12-13-foo.md` claims `exec/foo-t1`; given a grep of line 14 for `<PLAN_SLUG>`, `YYYY-MM-DD-`, and `run-setup.md`, expects each present and the rest of the line unchanged. [class: IMPLEMENTATION_REQUIRED]
- [ ] In the claim sentence of `template-execution.md` (line 24), after the first `git branch exec/<plan-slug>-t<N> main`, add the pointer "(`<plan-slug>`: see `worktree-first.md`, Terms)"; replace the stale-claim measurement parenthetical of the same line by "(measured per the Branch arm, `agents/skills/maintenance/guards.md`)", which points to the text that states the same measure, so the file does not grow; given a grep of line 24 for `worktree-first.md` and a byte count against the base, expects the pointer present and the size at or below the base. [class: IMPLEMENTATION_REQUIRED]
- [ ] Commit: `skills: tie the execution claim slug to the canonical slug rule` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Prove the claim names and record the result

Context surface: the plan's Terms, this task, and Validation Commands; referenced, never restated.

Files:
- `agents/skills/execute-plan/worktree-first.md`
- `agents/skills/maintenance/template-execution.md`
- `docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md`

- [ ] Apply the edited entry to each example in the Gist and to each plan file that has an `exec/*` claim branch ending in `-t<N>` on disk, and record per plan the claim name that the text gives and the branch name on disk; given the records, expects each pair to match, and a mismatch edits the entry in Task 1's one line. [class: REPOSITORY_TEST]
- [ ] List each line of `agents/skills/` that uses `<plan-slug>` (`agents/skills/maintenance/guards.md:13`, `agents/skills/maintenance/template-unblock.md:32`, `agents/skills/execute-plan/run-setup.md:77`, `agents/skills/execute-plan/archive-and-cleanup.md:100`, and the other lines of the execution payload) and record, per line, that it names the same claim name as the entry; given the list, expects each line to read `exec/<plan-slug>-t<N>` with no second slug rule, and reports any line that does not. [class: REPOSITORY_TEST]
- [ ] Run the Validation Commands; expects the results stated there. [class: REPOSITORY_TEST]
- [ ] Append one witness paragraph to the origin row (`docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md`) that names the change and its commit, records the claim name that the edited text gives for each Gist example and the result of the dated-branch listing, and states that a slug-matching claim check and a claim re-check before creation were not added; the residual gap is a child run that builds a dated name before any survey read, and a dated claim name that shows up after this change is the witness that makes the check the next step; given the row, expects the paragraph present and no other text changed. [class: IMPLEMENTATION_REQUIRED]
