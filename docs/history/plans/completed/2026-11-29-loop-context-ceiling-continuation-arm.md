# Plan: Give Context-Wall Maintenance Exits a Fresh Successor
Backlog origin: docs/history/backlog/2026-11-29-context-ceiling-stop-and-fresh-successor-arm.md
Driving force: efficiency + automation
Surface: docs/maintenance/operator-directives.md, agents/skills/maintenance/SKILL.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/codex.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-25-indefinite-operation-emission-retention.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-loop-context-ceiling-continuation-arm-r*.md
Execution budget: 1.5h total, largest task 1.5h
Executed: yes (792b568d7 pre-squash branch tip)

## Terms

- **Context wall:** The active host context meter says the session cannot safely start another maintenance pick.
- **Fresh-context successor:** A new maintenance session that resumes eligible work from the existing scheduler state.
- **Boundary re-survey:** A fresh read of eligible work at the exit boundary, used to describe the remaining queue accurately.
- **Dispatch ladder:** The existing ordered ways to hand work to another session, including its fallbacks.
- **Reset-anchored successor:** A carrier scheduled from the quota probe's reset time.
- **Standing carrier:** The existing recurring maintenance carrier, when its liveness is verified.
- **D-17:** The standing direction to continue maintenance through eligible picks, subject to explicit stops, queue exhaustion, and the primary quota limit.
- **D-18:** The standing direction that each maintenance exit names its successor or records its exemption and liveness.
- **Operator park:** The existing D-18 terminal exemption, `loop-exit:operator-park`, used when no supported continuation remains.

## Why

The 2026-11-29 context-wall exits left eligible work idle while quota and the other continuation conditions still allowed work. The current exit rules do not classify a context wall, and their residual-work note can use the earlier survey.

## Gist & Examples

TLDR: Add a context-wall exit and successor order so maintenance uses remaining quota efficiently.

Before, a completed pick could reach a context limit while the quota still continued and other work remained. The run then ended on the generic standing-carrier path, and its exit note could miss work that had since landed or become available.

After, the completed-pick boundary checks the existing context meter. When context alone prevents another pick, the exit re-surveys the queue and tries the fresh-context dispatch ladder, followed by the reset-anchored successor and the verified standing carrier. If all three routes are unavailable or refused, it records D-18's existing operator-park exemption and reports the uncovered routes in the closing liveness line.

The rule applies only at a completed-pick boundary. It leaves intermediate checkpoint handling, explicit stops, queue-empty decisions, blocked-stop recovery, and quota pauses on their existing paths.

## Outcome

Maintenance classifies a context-only stop at a completed-pick boundary and hands remaining eligible work to the next supported fresh-context carrier.

- `agents/skills/maintenance/decisions.md` under **Step 3: decision** supplies the continue-loop condition; `agents/skills/maintenance/SKILL.md` under **Loop modes** supplies mode behavior; and `docs/maintenance/operator-directives.md` under **D-18** owns exit classification. Together they classify a context-only wall at a completed-pick boundary and emit `loop-exit:context-wall` before successor selection consumes that classification. Timing: before successor dispatch. Verification pin: Task 1 replays both origin cases and the quota, explicit-stop, empty-queue, blocked-guard, and absent-meter cases.
- `agents/skills/maintenance/decisions.md` under **Step 3: decision** and `agents/skills/maintenance/zcode-dispatch-ladder.md` under **Child dispatch ladder** re-survey eligible work at the exit boundary. The boundary survey replaces the exit's residual-work note before successor selection, and the closing report includes that boundary result plus the selected carrier and fire time. Timing: before successor selection. Verification pin: Task 1 checks that both origin-case closing reports contain their boundary residual set and ordered successor.
- `agents/skills/maintenance/codex.md` under **Continuation and context** routes a completed-pick context wall through that shared exit while retaining same-thread handling at intermediate checkpoints. Timing: before choosing the successor for the completed pick. Verification pin: Task 1 replays the origin cases and an intermediate-checkpoint case.
- `docs/maintenance/operator-directives.md` under **D-18** supplies the terminal exemption when all successor routes are unavailable or refused. The closing liveness line records `loop-exit:operator-park`, the failed routes, and the current residual set before the session closes; the work remains open in its existing source for later re-survey. Timing: before closure. Verification pin: Task 1's all-options-fail case.
- `docs/maintenance/operator-directives.md` under **D-18** and `agents/skills/maintenance/codex.md` under **Primary quota pause** preserve the existing quota, explicit-stop, queue-empty, blocked-stop, and lane-hold decisions. Timing: none beyond each existing path's boundary. Verification pin: Task 1 records those negative cases and their unchanged outcomes.

Gate delta: Adds one context-wall continuation condition and successor duty to the existing loop. It may end the current session at a safe boundary, but it does not refuse or suppress a lane. It adds no state field, validator, context meter, scheduler primitive, protocol layer, or review round. The standing-carrier fallback remains and moves behind the fresh-context dispatch and reset-anchored successor. It removes no existing refusal, check, or field. Witness: the two 2026-11-29 context-wall exits recorded by the origin row and the answered question below. Expected catch frequency: each context-wall boundary with eligible work and quota remaining. False-positive cost: one fresh successor where the standing cadence would have covered the work. Review date: 2027-02-28. The question's answer authorizes this continuation family. For every touched operative file, delete at least as many bytes of existing operative text as the new operative text adds, including when the result remains below its cap; keep the existing byte-budget gate for skill-file cap compliance.

The all-options-failed path reuses D-18's existing operator-park exemption and adds no exit token.

## Assumptions

- The context-wall arm runs only after a completed pick and only on an explicit context-meter block; an absent or unusable meter is not treated as a context wall. Basis: the origin's witnessed safe boundary and the existing host-specific context measurement instructions.
- At this boundary, the shared maintenance exit owns successor selection. Codex's same-thread queue remains available for intermediate checkpoints and other safe boundaries. Basis: the current Codex adapter sends context-only safe-boundary blocks to the same thread, which cannot provide the fresh context required by the witnessed exit.
- The current Step 1 survey is the source for the new exit's residual-work note; no second queue representation is needed. Basis: the maintenance survey already resolves eligible backlog, plans, prompt entries, and claims.
- The existing dispatch ladder owns successor selection, and the reset-anchored and standing-carrier paths remain its fallbacks. Basis: the accepted design in the plan-entry source and the current runtime overlay.
- If all three successor routes are unavailable or refused, use the existing D-18 operator-park exemption and leave the work open in its existing source for later re-survey. Basis: D-18's no-dark-exit contract and the Codex adapter's verified-capability rule.
- The shared condition, exit duties, dispatch ladder, D-18 directive, and Codex continuation paragraph are the required homes. The context leg cannot be absorbed by the existing continue-loop predicate because that predicate currently names quota, locks, guards, and a dispatchable target; the exit list has no context-wall class; and the Codex adapter's same-thread instruction conflicts with a fresh-context handoff at this completed-pick boundary.

Decision points requiring a grill: D-18 exit-class home = add the context-wall token to the existing exit-class rule; source: the answered maintenance-continuity question and the origin's witnessed exit; date: 2026-11-29; affected sections: D-18 and Outcome; Codex boundary routing = use the shared fresh-context exit only at completed-pick context walls while keeping same-thread queuing for other checkpoints; source: the Codex adapter and the answered maintenance-continuity question; date: 2026-11-29; affected sections: Assumptions and Task 1; all-options-failed terminal = reuse D-18's existing operator-park exemption; source: D-18's no-dark-exit duty; date: 2026-11-29; affected sections: Outcome and Task 1

## Standing constraints

- Keep the five-hour quota policy and its reset-anchored successor unchanged.
- Preserve the existing branch, peer, lane, and merge-lock guards at every successor dispatch.
- Use the existing scheduler state and liveness line; add no field or duplicate queue.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: a context-wall exit is selected only when context blocks another pick and quota, locks, guards, and eligible work still allow continuation.
- Continuity: the successor follows the existing dispatch order and its liveness record names the carrier and fire time, or records the existing operator-park exemption if every route fails.
- Evidence: the residual-work note is derived from a survey at the exit boundary.
- Simplicity: the change reuses the current meter, state, and dispatch tools, adds no validator or new dispatch path, and balances added operative text with equivalent deletions in each touched file.

**Done when:**
- The five scoped sources agree on the context-wall token, precedence, successor order, and residual-work re-survey.
- Replaying the two recorded 2026-11-29 boundary shapes produces the context-wall successor and a current residual set.
- When every successor route is unavailable or refused, the closing liveness line records the operator-park exemption, failed routes, and open residual work.
- Negative cases preserve the current behavior for quota pause, explicit stop, queue empty, blocked guards, and absent context measurement.
- Each touched operative file removes at least as many operative bytes as it adds.
- The existing skill-text byte-budget, no-em-dash, and public-hygiene checks pass.

**Ship when:** None for class (routine repository completion). Evidence owner: Task 1 implementer. Closure: the Done-when cases and five-file agreement are recorded. Evidence sources: the five named section edits and Task 1 case log.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid).

**Production code:** none; this plan changes operator and workflow instructions only.

**Tests:** no test file is prescribed; execution selects any existing repository checks from evidence.

**Documentation and operative instructions:**
- `docs/maintenance/operator-directives.md` (Task 1)
- `agents/skills/maintenance/SKILL.md` (Task 1)
- `agents/skills/maintenance/decisions.md` (Task 1)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
- `agents/skills/maintenance/codex.md` (Task 1)

**Plan-related extension:** A supporting file is in scope only when it is required to keep the context-wall rule consistent with these five homes or to preserve a guard the changed rule consumes.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-authoring.md`; its closeout already reports the D-18 token, exemption, and liveness by reference.
- `agents/skills/maintenance/zcode-context-audit.md`; host context measurement stays in its existing runtime-specific source.
- New context meters, validators, state fields, scheduler primitives, or a general change to same-thread continuation.

## Validation Commands

Validation scope: `docs/maintenance/operator-directives.md`, `agents/skills/maintenance/SKILL.md`, `agents/skills/maintenance/decisions.md`, `agents/skills/maintenance/zcode-dispatch-ladder.md`, and `agents/skills/maintenance/codex.md`.

```bash
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh --files docs/maintenance/operator-directives.md agents/skills/maintenance/SKILL.md agents/skills/maintenance/decisions.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/codex.md
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
```

### Task 1: Add the context-wall exit and its fresh-context successor

Context surface: the terms, this task, and Standing constraints.

Files:
- `docs/maintenance/operator-directives.md`
- `agents/skills/maintenance/SKILL.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/codex.md`

- [x] Run the two recorded 2026-11-29 boundary cases against the current rule and record the missing context-wall classification and stale residual-work set. Given the witnessed continue-quota boundary with eligible work, expect the current rules to select no context-specific successor. [class: REPOSITORY_TEST]
- [x] Extend the existing D-18 exit-class rule, continue-loop condition, exit duties, and dispatch ladder to classify a context wall only at a completed-pick boundary when context alone prevents another pick and the other continuation legs still hold; re-survey eligible work at the exit and replace the exit's residual-work note with that boundary result before successor selection; then try the existing fresh-context dispatch ladder, the reset-anchored successor, and the verified standing carrier in order. If a route failure is a non-user-only blocker, perform the existing one-time `self-heal` consultation before judging route exhaustion unrecoverable; record `loop-exit:operator-park` only if the consultation leaves every route unavailable or refused. Preserve the existing immediate treatment for user-only decisions and keep valid quota, ownership, safety, and authorization guards blocking; the consultation cannot bypass them. Record the failed routes and current residual set in the closing liveness line, and leave the work open in its existing source for later re-survey. Preserve every existing exit path and add no state field, validator, meter, or scheduler primitive. [class: IMPLEMENTATION_REQUIRED]
- [x] Align the Codex continuation paragraph so a completed-pick context wall uses the shared exit rule, while intermediate checkpoint handling retains the current same-thread behavior. Do not use an unverified queue, steer, or timer. [class: IMPLEMENTATION_REQUIRED]
- [x] For each recorded context-wall boundary, verify the closing exit report replaces the entry-time residual set with the boundary survey and names the ordered successor; a survey written only to the task log does not satisfy this check. When every route is unavailable or refused because of a non-user-only blocker, expect the one-time `self-heal` consultation before `loop-exit:operator-park`, and expect park only if the consultation leaves every route unavailable; the closing liveness line still names the failed routes and open residual set, with no claim that a successor is armed. Preserve the existing immediate path for user-only decisions and keep valid guards blocking. Given a quota pause, explicit stop, empty queue, blocked guard, lane hold, or unusable context meter, expect the original path and no context-wall token. Record the cases and outcomes in the task log without adding a validator. [class: REPOSITORY_TEST]
- [x] Extend only the named existing sections and record why their current predicates do not include this case. Remove at least equivalent bytes of existing operative text from every touched operative file for its new operative text, including below-cap growth in the directive document; keep the existing byte-budget gate for skill-file cap compliance. [class: IMPLEMENTATION_REQUIRED]
- [x] Run `bash scripts/check-no-em-dash.sh touched`, `bash scripts/scan-public-hygiene.sh --files docs/maintenance/operator-directives.md agents/skills/maintenance/SKILL.md agents/skills/maintenance/decisions.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/codex.md`, and `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`. These cover the five scoped paths and four skill files named above; pay any cap breach with equivalent deletion in the same touched file. Report each command's fresh output. [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

Former backlog path: `docs/history/backlog/2026-11-29-context-ceiling-stop-and-fresh-successor-arm.md` (covered by this plan's execution; deleted in the archive commit).

Rejected rulings (not pursued in this execution; evidence in the cited review records):

- Rejected ruling: binding the WORK-CONSERVATION CONTINUATION DUTY's stop-condition enumeration to the context meter (agents/skills/maintenance/template-authoring.md). Rejected here because that file is on this plan's explicit out-of-scope list; residual risk bounded (the witnessed hard-wall ending classifies under the new D-18 exit class, so the successor duty is not lost). Evidence: review r1 finding F4 (.ai-playbook/reviews/2026-11-30-loop-context-ceiling-continuation-arm-code-review-r1.md). A future plan extending the clause family to the authoring blueprint is the deliberate follow-up route.
- Rejected ruling: adding the completed-pick context-wall clause to the authoring blueprint's FINAL STEP (agents/skills/maintenance/template-authoring.md). Rejected here for the same out-of-scope exclusion with its recorded rationale (the closeout reports the D-18 token, exemption, and liveness by reference); residual risk assessed low (one-unit authoring runs rarely reach completed-pick walls). Evidence: review r2 finding F3 (.ai-playbook/reviews/2026-11-30-loop-context-ceiling-continuation-arm-code-review-r2.md).

## Disposition of question file

- Resolution: operator (docs/history/questions/2026-11-25-indefinite-operation-emission-retention.md).
- Operator answer (verbatim): "Continue maintenance until no tasks remain or the five-hour limit is reached, then schedule the next run after the limit; the operator approved the shared short state-write lock with go on."
- Deciding commit: cf39e8c4a (recorded the operator's answer in the question file).
- Question-file edit in this archive commit: removed this plan and its origin row from the `for:` list, plus two stale entries whose targets no longer exist on disk; the file keeps one live entry (an open backlog row) and stays in place.
