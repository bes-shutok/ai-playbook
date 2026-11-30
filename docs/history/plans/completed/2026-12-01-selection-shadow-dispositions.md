# Plan: Stop Authoring Queue Stalls from Claim and File-Overlap Skips

Backlog origin: docs/history/backlog/2026-12-01-dead-draft-claim-shadows-queue-entry.md
Driving force: efficiency
Surface: agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/template-authoring.md, docs/maintenance/development_lessons.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40, 58b65c9be, 5a5e9bac3
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-01-plan-review-selection-shadow-dispositions-r*.md
Execution budget: 1h total, largest task 0.5h
Executed: yes (5bb18b89c)

## Terms

- Claim: the branch that reserves a backlog item, plan entry or plan for an authoring run.
- Detached draft: a claim with own commits, no registered worktree and an inactive owner confirmed through existing liveness evidence.

## Why

One run found a claim with draft commits and no worktree, then skipped the entry without a route for preserving and resuming it. Another run skipped distinct entries because an unrelated branch changed some of the same files.

## Gist & Examples

TLDR: Release distinct picks from file-overlap skips and route detached drafts to the operator so the authoring lane can keep working efficiently.

Before: a worktree-less draft has no reported adoption or clearing path, and a distinct entry can be skipped because two pieces of work mention the same file.
After: a confirmed-inactive draft after 36 hours is reported with its branch and tip for the existing operator disposition, and a shared file path alone leaves an entry eligible.
Edge cases: live or uncertain owners keep their claim, an empty orphan keeps its existing treatment, and a true same-target claim still blocks.

## Outcome

Make authoring availability depend on claim identity and give retained drafts a clear path to operator disposition.

- An operator can identify the exact draft to adopt or clear without losing its contents.
- A session can take another eligible entry while the draft remains held, subject to existing lane and fleet guards.
- The authoring payload and lane decision use the same claim identity.

Gate delta: replace the duplicate availability wording in the template. Hand-issued payloads inherit the actual claim rule, which excludes file-path overlap. Replace the claim-survey report wording with an earlier report for confirmed-inactive commit-bearing drafts. The report leaves branch holds, the seven-day general stale threshold, orphan checks and clearing authority in effect. No new gate, state field, review duty or automatic mutation.

## Assumptions

- The linked origins are the commit-bearing claim and the hand-issued payload overlap incident, as grouped in `docs/history/prompts/plan/2026-12-01-selection-shadow-dispositions.md`. The second origin is `docs/history/backlog/2026-12-01-surface-overlap-skip-shadows-entry.md`.
- Commit `5a5e9bac3` landed the urgency ordering and retained claim-based occupancy. The plan applies to the landed wording.
- General stale-claim reporting still uses seven days. The detached-draft report uses 36 hours since the later of branch creation and its last own commit. That bound covers the first reported stall, about 43 hours after the tip commit, and the second reported two-day shape.
- The witnessed hand-issued payload is evidence of drift. The checked-in blueprint can prevent recurrence by pointing at the authoritative occupancy rule.
- The report grants no mutation authority. For transfer or clear, use the operator-directed ownership and preservation checks in `agents/skills/self-heal/SKILL.md`, Recovery steps 4 and 5. The ordinary placement path cannot adopt a bare foreign claim.

Decision points requiring a grill: report detached drafts at 36 hours with positive inactivity evidence and keep the general stale threshold, maintenance-selected standing authorization 2026-12-01, Task 1; reuse the claim-keyed decision for all payloads and keep overlapping file changes as landing context, maintenance-selected standing authorization 2026-12-01, Task 2.

## Standing constraints

- Preserve the zero-commit orphan procedure and the protection of live and uncertain claims.
- Replace existing prose in place. Pay for every added operative byte with removal in the same file. Use the existing disposition report and avoid new state or tooling.
- At authoring landing, add this plan's path in the front matter of both origins and consume this plan's dispatch entry. At execution completion, archive the plan and close both origin rows under Plan Lifecycle.

## Evaluation Criteria

**Quality dimensions:**

- Ownership: every protected draft stays reachable and only the appropriate owner controls its disposition.
- Availability: a shared file path alone never takes a distinct entry out of the eligible set.

**Done when:**

- Both incident shapes can be replayed against the updated rule and the checks below pass.

**Ship when:**

- The changed maintenance instructions are installed for the authoring runtime through the existing deployment procedure.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope when they affect the described behavior.

**Production code:**

- `agents/skills/maintenance/template-authoring.md` (Tasks 1 and 2)
- `agents/skills/maintenance/survey-arms.md` (Task 1)
- `docs/maintenance/development_lessons.md` lesson 257 (Task 2)

**Tests:** none declared. Run the existing gates and scenario replay.

**Plan-related extension:** include regressions the proposed behavior introduces, missing wiring required by its existing consumers and contradictions in a changed contract.

**Out of scope; reject unless plan-related:** scheduling, fleet capacity, lock changes, ref cleanup and execution selection.

## Validation Commands

Capture the implementation start ref as `TASK_BASE` before editing. Run these commands before landing, including when both tasks have committed. For claim and disposition replay, use scratch refs and a fixed observation time. Read terminal owner evidence from the existing runtime and claim records. Missing evidence is unknown. Use a fresh ref and worktree snapshot per selection pass.

```bash
scripts/py_guard.sh python3 scripts/check_investigate_entries.py --log docs/history/prompts/plan/
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$TASK_BASE" -- agents/skills/maintenance/survey-arms.md agents/skills/maintenance/template-authoring.md docs/maintenance/development_lessons.md
bash scripts/scan-public-hygiene.sh
git diff --check "$TASK_BASE" -- agents/skills/maintenance/ docs/maintenance/development_lessons.md
```

### Task 1: Give a detached draft a disposition

Context surface: Terms, Standing constraints, the survey's branch-claim consult and the template's BRANCH CLAIM paragraph.

Files:

- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/template-authoring.md`

- [x] Given a four-day claim with six own commits, no worktree and positive evidence that its owner and workers are terminal, expects the pre-selection claim report to name the full ref, freshly resolved tip and inactivity evidence for operator disposition. The claim stays held and all six commits remain reachable. If existing lane and fleet admission permit work, a distinct eligible entry still takes the lane. The report leaves the fleet count and capacity hold as determined by the existing guards.
- [x] Given a claim one minute below 36 hours, an unbound or unreadable owner, a live worker, or a worktree registered after inspection, expects no detached-draft verdict and no reporter mutation. With only one held entry, expects the current held lane outcome with its report, without a dispatch.
- [x] Given separate operator direction to clear the named ref, expects the handoff to preserve and verify its exact tip under a durable ref and freshly recheck ref identity, worktree registration and ownership before clearing. A changed ref or active owner aborts that disposition. The first regular selection after a verified clear sees the unclaimed entry and can pick it. An assigned adoption keeps the claim held for the assignee. A zero-commit orphan retains its current clearing route.
- [x] Replay these cases through the survey and D2 entry filtering before and after the change, including the 36-hour boundary. Use reflog activity for branch creation and the newest own commit's committer timestamp. Restrict the earlier reporting to authoring claims so execution claims keep their current handling. Replace the stale/unknown report sentence in the survey's branch-claim consult. Move the template's duplicated age and report wording to that home, then replace the duplicate with a pointer. Keep the existing report channel and no-takeover fence. Record byte deltas against the branch base.
- [x] Commit: `maintenance: give retained authoring drafts a disposition`

### Task 2: Apply one occupancy rule in authoring payloads

Context surface: Terms, Standing constraints, the template's branch-claim paragraph, and the Step 3 entry occupancy rule.

Files:

- `agents/skills/maintenance/template-authoring.md`
- `docs/maintenance/development_lessons.md` (lesson 257)

- [x] Given distinct slugs, origins and plans with one overlapping file, expects the authoring payload to continue the eligibility scan without a file-overlap hold.
- [x] Given a matching slug, origin or plan claim on an entry, expects an occupancy hold with its existing reason. Given a scheduled backlog payload for an item with a matching `fix/*` claim, expects the D2 raw-item hold even if no `plan/*` ref exists. Landing retains its own lock and checks.
- [x] Replay the two observed skip shapes against the checked-in rule and the incident payload. Replace the template's 'Pick the target only when' restatement with a pointer to D2's branch-claim consult for scheduled raw backlog payloads. Keep that carrier entry-blind and retain the atomic branch claim. For entry picks, point hand-issued payloads to the Prompt entry duties' occupancy rule by amending the Rule in lesson 257. Replace its repeated gate-list advice to pay for the change.
- [x] Run the validation commands and verify the operative text did not grow.
- [x] Commit: `maintenance: use claim identity for payload availability`
