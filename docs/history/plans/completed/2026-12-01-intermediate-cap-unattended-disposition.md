# Plan: Connect Unattended Task Review Caps to the Existing Disposition

Backlog origin: docs/history/backlog/2026-11-28-execute-plan-intermediate-round-cap-unattended-arm.md
Driving force: efficiency
Surface: agents/skills/execute-plan/implementation-loop.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/maintenance/development_lessons.md:7848
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-01-plan-review-intermediate-cap-unattended-disposition-r*.md
Execution budget: 0.25h total, largest task 0.25h
Executed: yes (65988cf43 pre-squash tip)

## Terms

- Intermediate review: the review of one execution task before its completion boundary.
- Mechanical fix: a correction whose expected behavior is already decided and can be verified across all implicated input shapes.

## Why

An unattended execution run reached a blocking result in its second task review. Its payload allowed it to decide and proceed, but the skill said to stop for user direction. The repository already records the verified resolution for that mechanical case.

## Gist & Examples

TLDR: Point the existing two-round stop at the checkout's authorized unattended disposition so a verified mechanical correction can reach the normal completion checks.

Before: a blocking second round tells the unattended run to wait for an operator who is absent.
After: a checkout with the established disposition and an authorized payload can apply and prove a mechanical correction, then use the normal task boundary.
Edge cases: an interactive run takes its existing stop, and an ambiguous or non-mechanical blocker keeps the task held.

## Outcome

Make the existing local decision visible at the intermediate review cap.

- An authorized unattended run can prove a mechanical fix without a third worker round.
- Unresolved blockers stay in the review record and prevent task completion.
- Final review remains independent of the intermediate disposition.

Gate delta: replace the unconditional stop text with the existing local decision and default stop. Use the existing pass record, manifest and task validation. Add no worker round, required gate or record type.

## Assumptions

- Lessons 558 and 559 in `docs/maintenance/development_lessons.md` own the verified local disposition and its observed correction. The pointer applies only to a target checkout that owns an equivalent rule and a payload carrying the required authorization.
- A mechanical fix at the cap is distinct from the existing round-level carve-out. It still needs evidence for every blocking input shape and current task validation. It cannot resolve a question of design, scope or authority.
- Other checkout and runtime combinations keep the existing cap. No real execution branch should be changed to replay this wording.

Decision points requiring a grill: reuse the existing local two-round disposition instead of adding another round or a new test gate, maintenance-selected standing authorization 2026-12-01, Task 1.

## Standing constraints

- Keep the existing worker-round limit, supported worker reviews, and final review.
- Use the existing task checkpoints and records. Preserve the active hold when proof is incomplete.

## Evaluation Criteria

**Quality dimensions:**

- Correctness: only a fully verified mechanical case reaches the task validation boundary.
- Continuity: the execution record identifies the cap and how its result was resolved.

**Done when:**

- The original ordering-fix witness reaches task validation, and an unresolved design or verification blocker remains held.

**Ship when:**

- The revised review instructions reach the existing skill deployment path.

## Review Scope

**Explicit must-fix:** the following module owns the stop.

**Production code:**

- `agents/skills/execute-plan/implementation-loop.md` (Task 1)

**Tests:** none declared. Run existing checks and replay the recorded branches.

**Plan-related extension:** include regressions directly caused by replacing the stop prose.

**Out of scope; reject unless plan-related:** changing round limits, Phase 3, task manifests or scheduler state.

## Validation Commands

Capture `TASK_BASE` before editing the task-owned file.

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/check-no-em-dash.sh added-lines --base "$TASK_BASE" -- agents/skills/execute-plan/implementation-loop.md
bash scripts/scan-public-hygiene.sh
git diff --check "$TASK_BASE" -- agents/skills/execute-plan/implementation-loop.md
```

### Task 1: Resolve only the locally authorized mechanical case

Context surface: Terms, Standing constraints, Rounds and Record in Step 1.2b, and the repository's existing cap lessons.

Files:

- `agents/skills/execute-plan/implementation-loop.md`

- [x] Given a blocking second round with the witnessed mechanical ordering issue, a matching local rule and an authorized unattended payload, expects the parent to apply and probe the correction on each affected shape, rerun current task validation, and record the original worker verdict and the cap proof in the existing pass record. Record the final inter_review verdict as clean or backlogged-candidates only after every blocker is resolved, any required backlog has been captured, and all existing runtime evidence is carried forward. The normal Hard Gate 25 and completion boundary still decide whether the task can advance.
- [x] Given uncertainty about the expected result, an unreproduced blocking case, failed validation, absent authorization or no local rule, expects the existing failed-relaunch-exhausted verdict, unresolved record, and Hard Gate 25 hold without a third worker round.
- [x] Given successful intermediate disposition, expects the independent Phase 3 check to remain on its current path. Replay the before-and-after cap cases from Step 1.2b through the existing manifest gate and task validation, including a nonblocking backlog item still awaiting capture.
- [x] Replace the unconditional stop in the Rounds paragraph with a scoped reference to the existing locally owned disposition, with the current stop and its wording as the default. Verify the existing cap wording check recorded in the completed intermediate task reviews plan. Compress the duplicate blocking-hold explanation in that paragraph without changing the existing first-round carve-out. In the Record paragraph, distinguish caps that end in a hold from fully verified local resolutions. Keep the existing verdict vocabulary, evidence fields and Hard Gate 25 consumer unchanged.
- [x] Run the validation commands and verify the edited file has a net byte reduction.
- [x] Commit: `execute-plan: apply the existing local unattended cap disposition`

## Disposition of question file

Resolution: lean. No question file names this plan or its origin backlog row (checked docs/history/questions/ at closeout), so no for: entry is removed and no question file is disposed by this archive. Deciding commit: 65988cf43 (exec/intermediate-cap-unattended-disposition-t1 pre-squash tip; this plan lands as its run squash commit on main).
