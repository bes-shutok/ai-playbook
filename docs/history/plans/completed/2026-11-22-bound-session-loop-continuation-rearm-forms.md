# Plan: bound-session loop continuation re-arm forms

Backlog origins (scope of record):
- docs/history/backlog/2026-11-22-automation-born-rearm-deadlock-no-delete-primitive.md
- docs/history/backlog/2026-11-18-clocked-order-launcher-bare-zcode-path.md
- docs/history/backlog/2026-11-20-clocked-order-launcher-bare-zcode-launchd-path.md

Driving force: automation (primary; the loop re-arms itself instead of waiting for an operator or a fresh chat), efficiency (secondary; ends the per-walk re-derivation and refused-discharge cost)
Plan review record: the staging series .ai-playbook/reviews/2026-11-22-plan-review-bound-session-loop-continuation-rearm-forms-r*.md
Execution budget: 1.5h total, largest task 1.0h
Executed: yes (5d96ec5faee0251fca1278d5bc608e33d618ff0a)
Authoring claim: 2026-11-22-automation-born-rearm-deadlock-no-delete-primitive.md (session sess_05c99b26-cc29-42bd-8c84-507738375c53)

## Terms

- bound-session cap: the runtime refusal of automation creation inside a session that already belongs to a scheduled task.
- lingered record: an automation record already fired or disabled (enabled false, lifecycle completed).
- delete primitive: the automation-record deletion operation; absent from this runtime's interactive toolset.
- update primitive: the automation-record patch operation (title, prompt, cron, recurrence).
- recognition rule: the parent-carrier match rule - recipe title, scheduler prompt template opening, resolved repository root in the prompt.
- composer: the resume-watcher function that composes a clocked order's launchd fire command string.
- clocked-order chain: the launchd clocked-order re-arm form used by sessions bound to an automation record.
- reactivation arm: the sanctioned recipe path that patches the session's own lingered spawner record into the recognition-rule recurring form via the update primitive.
- cadence rule: the quota-aligned successor rule (chained one-shot at the probe reset plus the arming margin; recurring fallback at the fallback cadence).

## Why

Both sanctioned re-arm forms of the maintenance loop are unusable for an automation-born session: the create is cap-refused and the toolset has no delete primitive to lift the cap, while the launchd chain dies at fire time because the composer embeds a bare `zcode` that launchd's PATH cannot resolve. The loop therefore goes dark whenever the parent dies while every carrier it can arm is bound, as witnessed across 2026-11-22.

## Gist & Examples

TLDR: resolve the clocked-order fire binary at compose time and sanction reactivating a bound session's own lingered spawner via the update primitive, so the loop re-arms itself; driving force automation.

Before: a cap-bound session with a lingered own spawner records the delete primitive proven absent and parks; a fired clocked order touches its sentinel and dies with `/bin/sh: zcode: command not found`; the parent stays dark through a fresh quota window.

After: the same session patches its own record into the recognition-rule recurring form and the loop continues (witnessed live 2026-11-22); a scheduled clocked order embeds the resolved absolute binary path, and the schedule operation refuses with a named error when the binary is unresolvable.

## Outcome

Aim: make both re-arm forms of the maintenance loop executable by the sessions that actually run its carriers.

- The clocked-order composer resolves the harness binary at compose time and refuses with a named error when it cannot, so scheduled orders stop failing silently at launch.
- The zcode recipe carries the reactivation arm: a bound session restores the parent from its own lingered spawner and clears the standing park; a failed patch keeps the park and records the bound.
- The scheduling-primitives inventory documents the lingered-record reactivation behavior beside its live-child rescheduling note.
- Gate delta: one refusal-path addition (the composer's unresolved-binary refusal; fix-class, priced by Rule 42's origin-cited no-exit justification: the origin-recorded rejected alternatives with their reasons are per-order plist hand-patching with reload (rejected: repairs generated state per order, not the composer, and every future order re-introduces the defect) and swapping the chain default back to automation-primitive creates (rejected: the create path is unavailable to exactly the cap-bound sessions the chain exists to serve), both recorded in the 2026-11-20 row's Rejected alternatives section, while the 2026-11-18 row corroborates the hand-patch only as the recorded successful workaround; the origins' exported-PATH remedy shape is not taken - this plan pins the origins' primary shape, absolute-path resolution with a named unresolved refusal, which subsumes the exported-PATH variant by refusing to arm when the binary is unresolved), one prose-only duty addition (the recipe's reactivation arm; priced by the witnessed 2026-11-22 triple discharge refusal and the live probe, and it deletes the park-and-wait dead end as the sole remaining remedy); no gates, fences, protocol layers, or schema fields added or removed; blocking review-layer duties unchanged.
- Follow-up disposition: the schedule-time binary probe named in the 2026-11-18 row (gating template-generated from template-runnable) is deliberately omitted as beyond the witnessed need; recorded here as a rejected disposition with the 2026-11-20 row's acceptance as the ruling bar, not promoted to a backlog origin.

## Assumptions

- assume the update primitive's reactivation of a lingered completed record is reproducible runtime behavior, not a one-off; basis: the live probe re-arming automation-630dbf07 on 2026-11-22 (the deadlock row's Probe result) beside the inventory's verified live-child rescheduling precedent.
- assume the session that composes a clocked order resolves the harness binary through its PATH, so `shutil.which` resolution succeeds in the scheduling environment; basis: both launcher rows' environment context (interactive-shell resolution, user-local bin directory).
- assume existing callers that pass an explicit executable keep that precedence; basis: the parameter is the function's existing first-choice input and the test helpers pass it explicitly.
Decision points requiring a grill: none remain.

## Standing constraints

- Skill-text growth is paid in the same change per the repository's skill-text anti-growth rules; the byte-budget gate is blocking.
- Repository files carry repo-relative paths only; never commit machine-specific absolute filesystem paths.
- The maintenance loop never pushes to origin.
- Agent-initiated Python runs under `scripts/py_guard.sh`.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the composer's resolved-path template, the named unresolved-binary refusal, and the explicit-parameter precedence are pinned by the resume-watcher suite; the recipe arm names the recognition-rule verification, the state recording, and the park-retention failure path.
- maintainability: skill growth paid in-file; no new pins failure introduced and the byte-budget gate green.

**Done when:**
- the resume-watcher suite passes with the new pins;
- the pins suite obligation this plan owns holds: the literals this plan touches introduce no new pins failure (`bash scripts/check_maintenance_pins.sh`; the suite's pre-existing actionable red on the codex quota-wake pin is owned by docs/history/backlog/2026-11-22-quota-wake-pin-red-unrecorded.md and classified in the Validation preamble);
- `scripts/skill_text_budget.py` passes;
- the recipe carries the reactivation arm and the inventory documents the lingered-record behavior.

**Ship when:**
- a freshly armed clocked order fires and actually starts its payload session (no exit 127), observed on the host's next natural fire; owner: host operator. [class: OPERATIONS_FOLLOW_UP]

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/execute_plan_resume_watcher.py` (Task 1)

**Tests:**
- `scripts/test_execute_plan_resume_watcher.py` (Task 1)

**Skill text (operative for this repository):**
- `agents/skills/maintenance/zcode-recurring-recipe.md` (Task 2)
- `agents/skills/maintenance/zcode-scheduling-primitives.md` (Task 2)

Partially-in-scope freeze note: in `scripts/execute_plan_resume_watcher.py`, only `build_clocked_order_fire_command`, its immediate helpers, and the schedule-operation error surface the named refusal propagates through are open; every other function is frozen; reject any review finding that touches them and track it as a separate note instead.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/execute_plan_runtime.py`; the CLI layer is not touched by the resolution default or the refusal surface.
- `agents/skills/maintenance/zcode.md` and `agents/skills/maintenance/zcode-dispatch-ladder.md`; other runtime-overlay homes whose re-arm text this plan does not own.

## Validation Commands

Validation preamble (rule 29 preflight, run 2026-11-22 over the authored bytes at base 2e3a09a4): the resume-watcher suite passed (291 passed, 94 subtests); the em-dash added-lines sweep and the public-hygiene scan passed; the pins suite is RED on main with `PIN FAIL: Codex quota wake replaces same-reset pause safely`, classified actionable-pre-existing (no baseline row, no ledger entry; the red was introduced by landing 706d12295's codex.md rewrite, not by this plan's surfaces) and filed as docs/history/backlog/2026-11-22-quota-wake-pin-red-unrecorded.md - this plan's own pins obligation stays green for the literals it touches; the budget gate passed at HEAD and re-runs over the post-Task-2 bytes with the correct invocation below. Fold-time re-runs (rules 29 and 22, recorded per fold boundary): after each fold batch (r1 folds digest c15ad413..., r2/r3 folds) the pre-round readiness gate re-ran over the post-fold bytes and the final re-run records OUTCOME: pass (readiness PRE-ROUND OK: structural checks clean) with the violations it surfaced fixed in the same folds (Task 1 class tags, the Task 2 Recipe-arm criterion split into independently verifiable criteria preserving acceptance coverage, the pins guard's vacuous-pass arm for a rc 1 run with no PIN FAIL line); the rule 22 authoring audit ran at the same boundaries (bash -n over the Validation block clean; the guard arms probed in both directions: an unclassified PIN FAIL line, a pins tool error, and an rc 1 run without a PIN FAIL line each abort, the classified-only red and rc 0 pass (after the r4 fold the classified-red tolerance arm is the dialect-robust emptiness test, re-verified under both the runtime session's ugrep-backed grep resolution and the system BSD grep across the five probe cases); the plan pins no repo-file literal spans, so the exactly-once span audit is vacuous under rule 36's mirror carve-out).

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_execute_plan_resume_watcher.py -q || { echo "FAIL: resume-watcher suite"; exit 1; }
pins_out=$(bash scripts/check_maintenance_pins.sh 2>&1); pins_rc=$?
if [ "$pins_rc" -ge 2 ]; then echo "FAIL: pins suite tool error rc=$pins_rc"; exit 1; fi
if [ "$pins_rc" -eq 1 ] && ! printf '%s\n' "$pins_out" | grep -q 'PIN FAIL'; then echo "FAIL: pins suite failed without a PIN FAIL line (missing-file or other non-pin arm)"; exit 1; fi
if [ -n "$(printf '%s\n' "$pins_out" | grep 'PIN FAIL' | grep -v 'Codex quota wake replaces same-reset pause safely')" ]; then echo "FAIL: pins failure outside the classified quota-wake red (docs/history/backlog/2026-11-22-quota-wake-pin-red-unrecorded.md)"; exit 1; fi
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || { echo "FAIL: byte-budget gate"; exit 1; }
```

### Task 1: Resolve the clocked-order fire binary at compose time

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/execute_plan_resume_watcher.py`
- `scripts/test_execute_plan_resume_watcher.py`

Primary class anchors:
- `build_clocked_order_fire_command` in `scripts/execute_plan_resume_watcher.py`

- [x] Composer default resolution: given a composed fire command with no explicit executable argument, expects the composed template to embed the absolute binary path resolved via `shutil.which` [class: IMPLEMENTATION_REQUIRED]
- [x] Unresolved-binary refusal: given a resolution environment where the binary cannot be resolved and no explicit argument, expects the composition to fail with a named refusal naming the binary and the resolution attempt [class: IMPLEMENTATION_REQUIRED]
- [x] Explicit-argument precedence: given an explicit executable argument (the existing test helpers' shape), expects the composed template to embed that argument unchanged [class: REPOSITORY_TEST]
- [x] Safety witness: given any composed command template, expects no bare `zcode` token left in the launchd shell string (the launchd-PATH defect class) [class: REPOSITORY_TEST]
- [x] Run → expect RED: the new pins fail against current source (tests, fixtures, and commands are selected at execution from repository evidence) [class: REPOSITORY_TEST]
- [x] Write minimal implementation [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `scripts: resolve clocked-order fire binary at compose time with named refusal` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Sanction the lingered-spawner reactivation re-arm form

Context surface: the plan's Terms, this task, the `## Validation Commands` preamble, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-recurring-recipe.md`
- `agents/skills/maintenance/zcode-scheduling-primitives.md`

- [x] Recipe arm: given an automation-born session whose own spawner record lingers completed, whose create is cap-refused, and whose toolset lacks the delete primitive, expects the recipe's re-arm forms to include patching the own record into the recognition-rule recurring form via the update primitive, recording the parent id and form, and clearing a standing park per the actor-clears-its-re-arm rule [class: IMPLEMENTATION_REQUIRED]
- [x] Reactivation verification: given a patch that returns a reactivated record, expects the recipe arm to verify the returned record is enabled with a future fire time before treating the arm as landed [class: IMPLEMENTATION_REQUIRED]
- [x] Failure path: given a patch that errors or returns a record that is not reactivated (not enabled or no future fire time), expects the recipe arm to keep the standing park and record the structured bound, never claiming the parent restored [class: IMPLEMENTATION_REQUIRED]
- [x] Inventory documentation: given the scheduling-primitives inventory's rescheduling note, expects a documented lingered-record reactivation behavior line citing the 2026-11-22 live witness [class: IMPLEMENTATION_REQUIRED]
- [x] Budget payment: given the recipe file's byte budget, expects the same change to delete equivalent bytes per the anti-growth rules with the budget gate green [class: REPOSITORY_TEST]
- [x] Land the wording changes in both files and pay the budget in the same change [class: IMPLEMENTATION_REQUIRED]
- [x] Run the pins suite and the byte-budget gate → expect the byte-budget gate GREEN and no new pins failure from this change (the pre-existing quota-wake red stands; see the Validation preamble) [class: REPOSITORY_TEST]
- [x] Commit: `skills: sanction lingered-spawner reactivation re-arm in the zcode recipe` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-22-automation-born-rearm-deadlock-no-delete-primitive.md` - covered by this plan's Task 2: the lingered-spawner reactivation re-arm sanctioned in `agents/skills/maintenance/zcode-recurring-recipe.md`, re-expressed onto main's post-model bytes at rebase with the 2026-11-22 live verification witness (automation-630dbf07) recorded in `agents/skills/maintenance/zcode-primitive-verification.md`. Deleted in the archive commit per the per-item backlog model.
- `docs/history/backlog/2026-11-18-clocked-order-launcher-bare-zcode-path.md` - covered by this plan's Task 1 as reviewed; superseded at rebase by the simple-concurrency model change (main e7abdec40 deleted `scripts/execute_plan_resume_watcher.py` and the clocked-order chain): the bare-zcode fire-template defect surface no longer exists, and Task 1's reviewed implementation is deliberately not landed (edits to deleted files drop per the operator's rebase directive). Deleted in the archive commit.
- `docs/history/backlog/2026-11-20-clocked-order-launcher-bare-zcode-launchd-path.md` - same disposition as the 2026-11-18 row: the launchd launcher compose surface was deleted with the clocked-order chain. Deleted in the archive commit.
- `docs/history/backlog/2026-11-22-clocked-order-refusal-unstructured-frozen-callers.md` (filed by this run at the Task 1 boundary, never landed on main) - superseded-by-surface-deletion together with the watcher; disposition recorded in the Phase 3 r2 review record's F10 note. Never entered main's history.
- Run-filed open item retained: `docs/history/backlog/2026-11-22-agents-md-schedule-surface-citation-drift.md` (re-filed in the per-item front-matter shape at closeout; the drift re-verified live against main's post-model AGENTS.md:110, where the schedule-surface paragraph lives in `agents/skills/maintenance/zcode-dispatch-ladder.md`).
- Rejected rulings: none.
