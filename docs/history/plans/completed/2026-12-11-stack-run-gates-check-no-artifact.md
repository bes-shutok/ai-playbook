# Plan: Stack Run Gates Check for Missing Records

Backlog origins (scope of record):
- `docs/history/backlog/2026-12-10-stack-final-review-no-panel-receipt.md`
- `docs/history/backlog/2026-12-10-stack-run-task-path-skip-unobservable.md`
Driving force: code-quality
Surface: agents/skills/execute-plan-stack/SKILL.md, docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`
Plan review record: `.ai-playbook/reviews/2026-12-11-plan-review-stack-run-gates-check-no-artifact-r*.md`
Execution budget: 1.5h total, largest task 1h
Executed: yes (a20cae14c)

## Terms

- Stack run: an `execute-plan-stack` run that creates one draft pull request for each plan task.
- Stack-task path: the per-task route that switches branches, runs the continuity check, invokes `execute-plan --stack-task`, and records its results.
- Stack-final review: the existing review of the full diff from the first stack base to the final stack tip before closeout.
- Warning-only record check: a new lookup that reports missing or mismatched evidence without blocking advancement or closeout.

## Why

A stack can skip the per-task workflow or use a limited final review, while later steps pass because they read evidence only when it exists. Add record lookups so these gaps become visible during the run.

## Gist & Examples

TLDR: Check existing stack-workflow records at task and closeout boundaries, and report missing records while the new checks remain warning-only.

Before: A stack can reach draft pull requests with only task-scoped tests, no manifest transition receipt, or a correctness-only review that has no panel record for the full stack diff.

After: The parent checks the existing transition and task records at each boundary, checks the final review record against the full stack range and selected worker set, and reports a warning when a record is absent or mismatched. Existing blockers for missing or failing validation evidence remain in force.

## Outcome

Stack runs make skipped workflow steps and limited final reviews visible through their existing records.

- The final review record is checked for the exact base-to-tip range and the selected panel worker set.
- Each stack boundary checks its task records; the final boundary also checks the configured complete-suite evidence.
- New record-discovery warnings do not block the run until a separate reviewed promotion follows a true catch.

Gate delta: add two warning-only record checks to existing stack sentences; add no readiness or closeout blocker, script, field, or record format. The witness is the consumer-project stack run in the two origin rows. Expected catch frequency: one final-review check on every stack run, with one witnessed miss; one task-path check at each stack task boundary, with one witnessed skip. False-positive cost: one warning for each present record the parent cannot locate, cleared by naming its exact path and range; this does not hold a boundary. Review date: 2027-01-09. Promote only after a true catch from the landed warning-only checks and a separate reviewed change that names any blocker it retires or demotes; otherwise remove the prompts at review. Existing validation evidence blockers remain unchanged.

## Assumptions

- Keep record discovery warning-only under `AGENTS.md` Machinery admission. The origin prompt requests blocking checks, but the repository requires new machinery to start warning-only or read-only and permits promotion only after a true catch.
- `stack_branch_transition:` is stack-specific; `inter_review` and commit-bound validation records may be written by general `execute-plan` calls. Require the transition receipt as stack-path evidence, and check the other records for completeness without claiming they prove stack-task invocation.
- `phase-3-review.md` and `review-staging` remain the sources for panel-record shape; this plan points to them rather than duplicating their schema.
- Bind the standing small-growth authorization because T2 is yes and the new warning-only duties add operative text.

Decision points requiring a grill: none remain.

## Evaluation Criteria

- The final-review lookup distinguishes a full selected panel over the stack range from a single-agent or lens-limited review.
- Task-path lookups check each required record at the correct boundary; full-suite evidence is checked only where `full-before-final` applies.
- Existing missing, failing, unavailable, incomplete, or stale validation evidence still blocks advancement or closeout as it does today.
- Missing or mismatched records added by this plan produce only nonblocking warnings.
- Operative additions fit within the existing file byte budget and net harness lines do not grow.
- The warning-only admission fields state the external witness, expected catch frequency, false-positive cost, review date, and promotion criterion.

## Standing constraints

- New record-discovery checks are warning-only; do not make a new hard gate in this plan.
- Preserve the existing blockers for missing, failing, unavailable, incomplete, or stale validation evidence.
- Do not treat `inter_review` or validation records alone as proof that the stack-task path ran.
- Do not treat a transition row as proof that the continuity probe passed.

## Tasks

### Task 1: Verify the stack-final review record

Files: `agents/skills/execute-plan-stack/SKILL.md` (modify)
Context surface: Terms, this task, Standing constraints.
Evidence:
- Step 8 already requires one fresh final review over the stack base-to-tip range and makes unresolved blocking findings a closeout blocker.
- The origin row records that a correctness-only review was accepted despite gaps found later in the same range.
- `phase-3-review.md` and `review-staging` define the review record fields.

- [x] Reword the existing step 8 review sentence by adding this exact sentence: "Stack-final record warning: compare the full stack base-to-tip range and selected panel with the record's Metadata base/head range and worker set; a single-agent or lens-limited review does not satisfy this review. A missing or mismatched record remains warning-only." Point to `agents/skills/execute-plan/phase-3-review.md` and `agents/skills/review-staging/SKILL.md` for the record shape; do not add a closeout blocker. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Exercise four cases separately: no final-review record; a range mismatch with the correct workers; a matching range with a limited worker set; and an exact range and worker-set match. Expect one nonblocking warning for each of the first three cases and no warning for the exact match. `[class: REPOSITORY_TEST]`

Done when: the full-range record match is distinguishable from a limited review, with the warning-only boundary explicit.

### Task 2: Check existing task records at each boundary

Files: `agents/skills/execute-plan-stack/SKILL.md` (modify)
Context surface: Terms, this task, Standing constraints.
Evidence:
- Step 4 writes `stack_branch_transition:` before the post-switch continuity probe; the row records a transition but not the probe outcome.
- `implementation-loop.md` requires the transition receipt for stack-task adoption and writes generic `inter_review` and validation records; their presence alone does not prove the stack-task path ran.
- The origin row records a skipped stack-task path and missing full-suite evidence that CI later caught.

- [x] Reword the existing step 5 and step 8 sentences with these exact additions. At step 5: "Task-path record warning at the draft PR boundary: before each draft pull request, locate that task's stack_branch_transition row, inter_review line or Intermediate reviews: off setting, and commit-bound validation record. Missing records warn without blocking; existing validation evidence blockers remain unchanged." At step 8: "Task-path record warning at closeout: before run closeout, locate each task's stack_branch_transition row, inter_review line or Intermediate reviews: off setting, and commit-bound validation record; under full-before-final, also locate the final complete-suite command results. Missing records warn without blocking; existing validation evidence blockers remain unchanged." The transition row proves that a branch switch was recorded, not that the continuity probe passed; do not claim it proves the probe outcome. Preserve the existing blockers for missing, failing, unavailable, incomplete, or stale validation evidence. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Exercise a complete stack-task record set; sets missing, separately, the transition row, the `inter_review` line, and the commit-bound validation record; a valid `Intermediate reviews: off` case; a `full-before-final` final boundary without complete-suite results; and a present failing validation result. Expect the complete set and explicit opt-out to pass without warning, each missing required record to produce a nonblocking warning, and the present failing validation result to remain blocking. A transition row without probe-result data proves only that the branch switch was recorded. `[class: REPOSITORY_TEST]`

Done when: each boundary checks its existing records, a missing transition row surfaces the witnessed skipped-path case, the final suite-policy condition is limited to `full-before-final`, and the plan does not claim the transition row proves continuity-probe success.

## Validation Commands

Run from the repository root:

```bash
set -u
FILE=agents/skills/execute-plan-stack/SKILL.md
test -f "$FILE" || { echo "Missing stack workflow: $FILE" >&2; exit 1; }
rg -F "Stack-final record warning: compare the full stack base-to-tip range and selected panel with the record's Metadata base/head range and worker set; a single-agent or lens-limited review does not satisfy this review. A missing or mismatched record remains warning-only." "$FILE" || { echo 'Missing prescribed stack-final record check' >&2; exit 1; }
rg -F "Task-path record warning at the draft PR boundary: before each draft pull request, locate that task's stack_branch_transition row, inter_review line or Intermediate reviews: off setting, and commit-bound validation record. Missing records warn without blocking; existing validation evidence blockers remain unchanged." "$FILE" || { echo 'Missing prescribed task-boundary record check' >&2; exit 1; }
rg -F "Task-path record warning at closeout: before run closeout, locate each task's stack_branch_transition row, inter_review line or Intermediate reviews: off setting, and commit-bound validation record; under full-before-final, also locate the final complete-suite command results. Missing records warn without blocking; existing validation evidence blockers remain unchanged." "$FILE" || { echo 'Missing prescribed closeout record check' >&2; exit 1; }
numstat="$(git diff HEAD --numstat -- "$FILE")"
numstat_rc=$?
if (( numstat_rc != 0 )); then echo "git diff --numstat failed (exit $numstat_rc)" >&2; exit "$numstat_rc"; fi
read adds deletes < <(printf '%s\n' "$numstat" | awk 'NF == 3 && $1 ~ /^[0-9]+$/ && $2 ~ /^[0-9]+$/ { a += $1; d += $2 } END { print a + 0, d + 0 }')
if (( adds > deletes )); then echo "Net harness growth: $adds additions, $deletes deletions" >&2; exit 1; fi
```

## Review Scope

Primary: `agents/skills/execute-plan-stack/SKILL.md` (Tasks 1 and 2). Review-only: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing authorization); `agents/skills/execute-plan/implementation-loop.md` (record producers and stack adoption); `agents/skills/execute-plan/phase-3-review.md` and `agents/skills/review-staging/SKILL.md` (panel-record shape). Origin evidence: both backlog rows listed in the header.

## Ship when

No external prerequisites. The warning-only checks are eligible for promotion only after a true catch from the landed wording; otherwise remove them at the 2027-01-09 review.

## Disposition

Executed as written, with clarifying clauses added beside the pinned sentences (the validation grep pins the sentences, not their neighbors): missing validation evidence and missing complete-suite results still block; a record that names no range warns; the review date sits in the skill text. The pinned stack-final sentence names "Metadata base/head range"; review-staging defines a `Panel` line and optional reviewed base and head identity lines instead, so the record-shape clause names those.

Deferred, revisit at the 2027-01-09 review: the near-duplicate step 5 and step 8 warnings, a checker script in place of prose, and the compaction re-read duty from the 2026-12-10 task-path row (a manifest re-read after context compaction; not added because the checks stay warning-only first). Review record: `.ai-playbook/reviews/2026-12-13-stack-run-gates-check-no-artifact-code-review-r1.md`.

## Disposition of question file

Resolution: operator. Operator decision: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing policy authorizing small priced net growth after the admission tests; the file stays in `answered/` as a standing approval, and this plan was removed from its `for:` list in a later backfill commit because the archive commit skipped the question-file closeout). Deciding commit: ecec375f2.
