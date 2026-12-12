# Plan: Plan Premise Probes and Rule Deviation

Backlog origins (scope of record):
- `docs/history/backlog/2026-12-10-plan-premises-env-and-tracking-unprobed.md`
- `docs/history/backlog/2026-12-10-plan-review-accepts-sanctioned-repo-rule-deviation.md`
Driving force: code-quality
Surface: agents/skills/plans/validation-authoring-rules.md, agents/skills/review-plan/SKILL.md, docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`
Plan review record: `.ai-playbook/reviews/2026-12-11-plan-review-plan-premise-probes-and-rule-deviation-r*.md`
Execution budget: 1.5h total, largest task 1h
Executed: yes

## Terms

- Premise: a fact a plan relies on without proving it, such as a file being tracked or a service being available.
- Warning-only review question: a reviewer prompt that reports a possible gap without blocking readiness or execution.
- True catch: a warning-only check that identifies a real plan defect, confirmed against its source.

## Why

Plans can assume that a runner has a service or that a named file is tracked without checking either premise. A plan can also authorize a repository-rule violation that both plan and code review then accept. Add small authoring and review prompts so these gaps are visible before execution.

## Gist & Examples

TLDR: Ask plan authors and reviewers to probe runner and file premises, and flag unrecorded repository-rule deviations, to improve plan quality.

Before: A plan can name an untracked or excluded file, assume a container test skips when the runner lacks the service, and schedule the check after PR creation. Reviewers receive project rules but do not compare plan decisions with them.

After: Authors verify that named files are tracked and not ignored, record which runner can exercise service-dependent witnesses and whether missing services skip or fail, and schedule that check before PR creation. Reviewers raise these premise gaps and unrecorded rule deviations as warning-only findings.

## Outcome

Plan authors and reviewers identify unverified repository and runner premises, and reviewers surface plan decisions that conflict with repository rules before execution.

- Named files are checked for tracked and ignored state before a plan relies on them.
- Service or container witnesses record a usable runner and its missing-service behavior, with validation scheduled before PR creation.
- Plan decisions that conflict with a stated repository rule are reported unless the plan records an operator decision.

Gate delta: add two warning-only reviewer questions and one authoring reminder, all backed by the 2026-12-10 consumer-project incident; no readiness blocker or hard gate is added. Expected catch frequency: premise prompts apply to every plan with a named file or a service/container witness; repository-rule prompt applies once per plan that proposes a deviation, with one observed occurrence. False-positive cost is up to two reviewer questions per plan round, each answerable in one line. Review and remove or retain by 2027-01-31; promote only after a true catch from the landed warning-only prompts. No existing gate is removed or changed. The prompts remain advisory until a separate reviewed change records a true catch and its promotion decision.

## Assumptions

- `validation-authoring-rules.md` is the authoring home because it already owns tracked-state verification and validation evidence.
- `review-plan/SKILL.md` is the review home because it owns worker framing; `consistency.md` compares artifacts with themselves and their declared sources, not all repository rules.
- Warning-only prompts are the required first rollout for new machinery under `AGENTS.md`.
- The deviation prompt stays in scope because it is one line in the same worker framing and the standing defaults authorize small priced growth when admission tests pass.

Decision points requiring a grill: none remain.

## Evaluation Criteria

- Both origin incidents are distinguishable by the authoring reminder and reviewer prompts.
- No new blocking check, script, readiness rule, or record format is introduced.
- The new prompts state their warning-only status, admission witness, expected catch frequency, false-positive cost, review date, and promotion criterion.
- Operative additions fit within the existing file byte budgets through equivalent deletions in the same change.

## Standing constraints

- Keep the new review prompts warning-only until a true catch from the landed prompts is confirmed; review or remove them by 2027-01-31.
- Do not move the readiness check past PR creation when a service-dependent witness is part of the plan.

## Tasks

### Task 1: Probe file and runner premises

Files: `agents/skills/plans/validation-authoring-rules.md` (modify), `agents/skills/review-plan/SKILL.md` (modify)
Context surface: Terms, this task, Standing constraints.
Evidence:
- The authoring rule already verifies tracked state; the review framing already carries project instructions to workers.
- The origin row records both a missing-container CI failure and an untracked, locally excluded file.

- [ ] Extend the existing authoring rule with an advisory reminder: when a plan names a file, confirm it is tracked with `git ls-files --error-unmatch` and not excluded with `git check-ignore --no-index`; when a witness needs a service or container, name a runner that can run it, verify whether missing support skips or errors there, and place the check before PR creation. `[class: IMPLEMENTATION_REQUIRED]`
- [ ] Add this warning-only reviewer question to the existing worker framing, without making it a readiness blocker: "Are the plan's named files tracked and not ignored, and do its service or container witnesses name a runner with verified skip-or-error behavior before PR creation?" `[class: IMPLEMENTATION_REQUIRED]`
- [ ] Exercise the proposed wording against both origin cases and the tracked-ignore boundary: the path probe identifies an untracked or tracked-but-ignored file, and the runner probe rejects an assumed skip when the runner errors; confirm a valid tracked file and an available runner remain ordinary cases. `[class: REPOSITORY_TEST]`

Done when: both origin cases are surfaced as advisory findings, ordinary valid cases are not falsely flagged, and no readiness blocker is added.

### Task 2: Surface unrecorded repository-rule deviations

Files: `agents/skills/review-plan/SKILL.md` (modify)
Context surface: Terms, this task, Standing constraints.
Evidence:
- Worker framing supplies the repository rules to reviewers but contains no comparison question.
- `agents/skills/review-agents/consistency.md` limits its scope to internal contradictions and an artifact's declared sources of truth.

- [ ] Add this warning-only, nonblocking reviewer question: "Does any plan decision contradict a stated repository rule; if so, is an operator decision recorded?" `[class: IMPLEMENTATION_REQUIRED]`
- [ ] Exercise the question against the origin's sanctioned flag-default deviation and a plan decision that conforms to the stated rule; verify only the deviation without a recorded operator decision is flagged. `[class: REPOSITORY_TEST]`

Done when: the witnessed deviation is surfaced without blocking plan readiness, and a conforming decision is not flagged.

## Validation Commands

Run from the repository root:

```bash
set -u
for path in agents/skills/plans/validation-authoring-rules.md agents/skills/review-plan/SKILL.md agents/skills/review-agents/consistency.md agents/skills/review-agents/testing.md; do
  test -f "$path" || { echo "Missing review surface: $path" >&2; exit 1; }
done
rg -n 'git ls-files --error-unmatch' agents/skills/plans/validation-authoring-rules.md || { echo 'Missing tracked-file probe' >&2; exit 1; }
rg -n 'git check-ignore --no-index' agents/skills/plans/validation-authoring-rules.md || { echo 'Missing ignored-file probe' >&2; exit 1; }
rg -n 'service or container' agents/skills/plans/validation-authoring-rules.md || { echo 'Missing runner premise guidance' >&2; exit 1; }
rg -n 'runner that can run it' agents/skills/plans/validation-authoring-rules.md || { echo 'Missing runner identification' >&2; exit 1; }
rg -n 'skips or errors' agents/skills/plans/validation-authoring-rules.md || { echo 'Missing skip-or-error behavior' >&2; exit 1; }
rg -n 'before PR creation' agents/skills/plans/validation-authoring-rules.md || { echo 'Missing pre-PR timing guidance' >&2; exit 1; }
rg -n 'warning-only' agents/skills/review-plan/SKILL.md || { echo 'Missing advisory review status' >&2; exit 1; }
rg -F "Are the plan's named files tracked and not ignored, and do its service or container witnesses name a runner with verified skip-or-error behavior before PR creation?" agents/skills/review-plan/SKILL.md || { echo 'Missing premise reviewer question' >&2; exit 1; }
rg -F 'Does any plan decision contradict a stated repository rule; if so, is an operator decision recorded?' agents/skills/review-plan/SKILL.md || { echo 'Missing repository-rule reviewer question' >&2; exit 1; }
rg -n 'The consistency lens only compares|Scope: document-level contradictions only' agents/skills/review-agents/consistency.md || { echo 'Consistency boundary changed; reassess Task 2 ownership' >&2; exit 1; }
git ls-files --error-unmatch docs/history/backlog/2026-12-10-plan-premises-env-and-tracking-unprobed.md docs/history/backlog/2026-12-10-plan-review-accepts-sanctioned-repo-rule-deviation.md >/dev/null || { echo 'An origin row is not tracked' >&2; exit 1; }
check_not_ignored() {
  local path="$1" rc
  git check-ignore --no-index -q "$path"
  rc=$?
  case "$rc" in
    0) echo "Ignored path: $path" >&2; return 1 ;;
    1) return 0 ;;
    *) echo "git check-ignore failed for $path (exit $rc)" >&2; return 1 ;;
  esac
}
check_not_ignored docs/history/backlog/2026-12-10-plan-premises-env-and-tracking-unprobed.md || exit 1
check_not_ignored docs/history/backlog/2026-12-10-plan-review-accepts-sanctioned-repo-rule-deviation.md || exit 1
```

## Review Scope

Primary: `agents/skills/plans/validation-authoring-rules.md` (Task 1); `agents/skills/review-plan/SKILL.md` (Tasks 1 and 2). Review-only: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing authorization and cause input). Direct consumers: `agents/skills/review-agents/consistency.md` and `agents/skills/review-agents/testing.md`, read to establish adjacent ownership and non-overlap. Origin evidence: both listed backlog rows.

## Ship when

No external prerequisites. The warning-only prompts are eligible for a later promotion review only after a true catch from the landed wording is confirmed; otherwise remove them at the 2027-01-31 review.

## Disposition

Landed as authoring item 49 plus two review-plan warning-only questions. The gate delta line first said "three prompts"; the tasks specify two questions and one reminder, and the line now says two. The last validation grep needed `Scope:\*\*` to match the bold heading in consistency.md; the boundary itself was unchanged.

Review: the first pass was one ad-hoc subagent, not a panel. A focused three-worker panel (correctness-completeness, contract-docs, design-simplicity) then ran over the landed commits: 0 blocking, 1 Medium, 12 Low. Record: `.ai-playbook/reviews/2026-12-13-branch-review-main-plan-premise-probes-r1.md`.

Exercised after landing (2026-12-13), Task 1 and Task 2 test steps:

- File probe, run in a scratch repo with both commands from item 49: a tracked, not-ignored file gave `ls-files` exit 0 and `check-ignore --no-index` exit 1 (not flagged); an untracked, locally excluded file (the origin case) gave exit 1 and 0 (flagged); a tracked-but-ignored file gave exit 0 and 0 (flagged by the ignore probe alone, the boundary case).
- Runner probe, by reading the rule against the origin case: the origin plan assumed a container test would skip on a runner without containers. Item 49 asks for the runner and its skip-or-error behavior, so that plan fails the question; a plan naming an available runner with verified behavior passes. This is a wording read, not an automated test (no runner-behavior fixture exists).
- Rule-deviation question, by reading: the origin's sanctioned flag-default deviation with no recorded operator decision is reported as a non-blocking Low finding; the same decision with an operator decision recorded, and a decision that follows the rule, are not flagged.

Not done, by design: the origin row's code-review-side note (only the review-plan question landed; revisit on a second plan-sanctioned deviation).

## Disposition of question file

Resolution: operator. Operator decision: `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` (standing policy authorizing small priced net growth after the admission tests; the file stays in `answered/` as a standing approval, and this plan was removed from its `for:` list in a later backfill commit because the archive commit skipped the question-file closeout). Deciding commit: 2f64213dd.
