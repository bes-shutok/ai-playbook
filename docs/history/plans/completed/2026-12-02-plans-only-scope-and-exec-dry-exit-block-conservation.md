# Plan: Reconcile legacy Plans-only scope clauses and exec dry-exit prohibition with work conservation

Backlog origin: docs/history/backlog/2026-12-02-plans-only-scope-and-exec-dry-exit-block-conservation.md
Driving force: automation + efficiency
Surface: agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/template-execution.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/zcode-dispatch-ladder.md:11, agents/skills/maintenance/template-execution.md:24, agents/skills/maintenance/template-execution.md:154-156
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-02-plan-review-plans-only-scope-and-exec-dry-exit-block-conservation-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.75h total, largest task 0.5h
Executed: yes (1d7adfa0a)

## Terms

- arming-time composition duty: the paragraph in `agents/skills/maintenance/zcode-dispatch-ladder.md` (line 11) that composes schedule-ask payloads with the conservation default and classifies stated stop clauses into hard boundaries, report-only clauses, or plans-first preference clauses.
- conservation default: the indefinite-operation rule (`docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md`) where a session keeps taking eligible work until all reachable work is done or the five-hour quota wall binds, unless an explicit hard cap or payload-marked hard boundary stops it.
- exec-plans-segment-first: the ordering token in `agents/skills/maintenance/decisions.md` (line 27) where a plans-scoped execution run tries open plans first and falls through when open plans are empty.
- exec-plans-segment-exhausted: the fall-through token in `agents/skills/maintenance/decisions.md` (line 27) recorded when the open plans segment is empty and execution continues to ready exec prompt entries and ad-hoc-eligible backlog items.
- execution blueprint: `agents/skills/maintenance/template-execution.md`, the template payload for scheduled execution sessions.
- hard-cap wording: explicit unit ceiling or ordinal wording in an operator ask (`"at most N"`, `"max N"`, `"maximum N"`, `"no more than N"`, `"stop after the first"`, `"stop after the Nth pick"`) that remains a hard boundary for that run.
- mode-starved-bypass:author: the starvation-switch token (`agents/skills/maintenance/SKILL.md`, line 32) recorded when an execution session's candidate set is empty and it lifts mode exclusion to run D2 authoring.
- payload-marked hard boundary: a hard stop boundary carried in an armed payload's normalization marking per `agents/skills/maintenance/zcode-dispatch-ladder.md` (line 11), covering both explicit ceiling/ordinal caps and unlisted residual stop clauses outside the ceiling, ordinal, report-only, and plans-first classes.
- plans-first preference class: legacy scope-stop phrases (`"Plans only"`, `"Do not run prompt entries or ad-hoc backlog items"`) classified at arming time to try open plans first and then fall through under `exec-plans-segment-first` instead of acting as hard stops.
- report-only clause: a stated stop phrase classified at arming time so the fired session reports the boundary and outcome without stopping work.
- scoped dry exit: an execution session ending with zero work done because its plans segment is empty while prompt entries or backlog items remain open.
- starvation switch: the loop-mode rule (`agents/skills/maintenance/SKILL.md`, line 32) that switches an empty execution lane to D2 authoring (which selects across unclaimed eligible plan prompt entries and plan-uncovered open backlog items per `agents/skills/maintenance/decisions.md`, line 35, and falls through to `agents/skills/maintenance/template-authoring.md` `DRY-EXIT SELF-SERVE DUTY` investigate conversion when D2 authoring inputs are exhausted).
- work-conservation continuation duty: the `WORK-CONSERVATION CONTINUATION DUTY` paragraph (`agents/skills/maintenance/template-authoring.md` home, deferred to by `agents/skills/maintenance/template-execution.md` line 154) that keeps taking eligible work until the queue drains or the quota wall binds.

## Why

Scheduled execution sessions still exit with zero work done and nearly five hours of fresh quota unused whenever top-level `docs/history/plans/` is empty, even though ready prompt entries and uncovered backlog rows wait on disk. Two maintenance text surfaces directly contradict the landed fall-through and starvation-switch rules: the arming-time composition duty in `agents/skills/maintenance/zcode-dispatch-ladder.md` (line 11) leaves legacy `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"` clauses in its hard-boundary residual arm, and the execution blueprint in `agents/skills/maintenance/template-execution.md` (lines 24, 154, and 156) restricts both raced-claim continuation and post-task continuation to the plans segment and explicitly forbids switched-lane authoring and investigate conversion at dry exit. Reconciling both surfaces with `agents/skills/maintenance/decisions.md` and `agents/skills/maintenance/SKILL.md` lets work conservation run end to end without adding any new gate, script, or state field.

## Gist & Examples

TLDR: classify legacy Plans-only scope phrases as plans-first fall-through and remove the execution blueprint's plans-segment-only and no-authoring dry-exit restrictions, closing the contradiction that idles fresh quota windows (automation + efficiency).

Before: a hand-armed execution ask carrying `"Plans only: if no plan is dispatchable, stop with a report"` or `"Do not run prompt entries or ad-hoc backlog items"` stamps those phrases as hard boundaries at arming time, and the execution blueprint restricts raced-claim and post-task continuation to the plans segment while forbidding switched-lane authoring and investigate conversion at dry exit. On 2026-12-02 at 02:40 WET (0 open plans, 1 unclaimed plan prompt, 6 exec prompts, 21 uncited backlog rows, 1% primary quota used), two carriers stood down 0/1 and idled 298 minutes of fresh quota.

After: arming-time composition classifies `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"` into the plans-first preference class (`exec-plans-segment-first` fall-through) while keeping explicit ceiling/ordinal caps (`"at most N"`, `"stop after the first"`) and unlisted residual stop clauses hard. The execution blueprint defers directly to `decisions.md` (intra-lane fall-through on `exec-plans-segment-exhausted` to exec prompts and ad-hoc backlog items) and `SKILL.md` (starvation switch `mode-starved-bypass:author` to D2 authoring and `template-authoring.md` dry-exit investigate conversion when D2 inputs are exhausted) at both raced-claim and dry-exit boundaries, while keeping the depth census report at the plans-dry boundary.

Edge cases: explicit ceiling or ordinal caps (`"at most 2 plans"`, `"stop after the first"`) still stop the run at the stated cap; unknown non-listed stop clauses outside the ceiling, ordinal, report-only, and plans-first classes still keep their hard reading beside the normalization marking; an explicit current operator stop, a binding payload-marked hard boundary (such as an unlisted residual hard stop clause or a reached hard cap), or a low five-hour quota reading at the dry boundary still wins and carries the depth census in the stand-down report; the scheduler turn's own backbone prompt stays verbatim.

## Outcome

Execution sessions running on an empty top-level plans directory (or after a raced claim exhausts open plans) fall through to ready exec prompts, ad-hoc backlog items, and switched-lane authoring instead of exiting early with unused quota.

- Legacy `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"` schedule-ask clauses normalize to plans-first preference (`exec-plans-segment-first` fall-through) while explicit ceiling/ordinal caps and unlisted residual stop clauses stay hard boundaries.
- The execution blueprint's raced-claim continuation, work-conservation continuation, and dry-exit paragraphs align with `decisions.md` and `SKILL.md`, deleting the conflicting plans-segment-only and no-authoring/no-investigate restrictions while preserving the depth census report and binding hard-boundary overrides.
- Net non-test harness line delta and net operative byte delta across both touched files stay at or below zero, with no new script, validator, gate, or state field.

Gate delta: none added; deletes the conflicting report-only no-authoring and no-investigate prohibition sentence in `agents/skills/maintenance/template-execution.md:156`, removes the plans-segment-only restrictions in `agents/skills/maintenance/template-execution.md:24` and `:154`, and narrows the residual hard-boundary arm in `agents/skills/maintenance/zcode-dispatch-ladder.md:11` by moving two legacy scope-stop phrases into the plans-first preference class. No new refusal class, hard gate, fence, protocol layer, schema field, or blocking review-layer step is introduced.

## Assumptions

- `agents/skills/maintenance/decisions.md` (lines 27 and 35, `Exec-mode selection rule` and D2 authoring candidate set) and `agents/skills/maintenance/SKILL.md` (line 32, `Starvation switch`) are the authoritative live contracts that the two target surfaces must defer to; basis: verified directly on disk at `HEAD` (`5840c70a6`) and confirmed by `docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md` and `docs/history/questions/answered/2026-11-29-carrier-payload-cap-wording.md`.
- No script or pytest suite currently pins the exact wording of `zcode-dispatch-ladder.md:11` or `template-execution.md:24,154-156`; basis: repo-wide `rg` over `scripts/` returned zero matches for those spans, while `scripts/test_quota_wall_doctrine.py` pins `template-authoring.md`'s `WORK-CONSERVATION CONTINUATION DUTY` and `zcode-dispatch-ladder.md`'s `Dispatch discipline and loop stand-down` bullet.
- Shared-seam adjudication: zero open plans exist under `docs/history/plans/` at authoring time, and no live peer branch or worktree claims `zcode-dispatch-ladder.md` or `template-execution.md` (verified via `ls docs/history/plans/*.md` and `git worktree list`), so no shared-seam overlap exists.
- `agents/skills/maintenance/templates-CHANGELOG.md` is an append-only historical changelog of the 2026-11-27 landing and is intentionally left untouched.

Decision points requiring a grill: none remain.

## Standing constraints

- Net non-test harness line delta (`scripts/cause_check.py lean-check`) and net operative byte delta across `agents/skills/maintenance/zcode-dispatch-ladder.md` and `agents/skills/maintenance/template-execution.md` must each be `<= 0`, and `scripts/skill_text_budget.py --check` must exit 0.
- Zero em-dashes (U+2014) in added lines (`bash scripts/check-no-em-dash.sh added-lines --base main`) and `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh` must exit 0.
- Edit only the declared spans inside `agents/skills/maintenance/zcode-dispatch-ladder.md` (line 11) and `agents/skills/maintenance/template-execution.md` (lines 24, 154, and 156); leave all other sections and files untouched.
- Existing `scripts/test_quota_wall_doctrine.py` assertions must stay green under `scripts/py_guard.sh`.

## Evaluation Criteria

**Quality dimensions:**
- Contract alignment: `zcode-dispatch-ladder.md:11` and `template-execution.md:24,154-156` contain zero contradictions with `decisions.md:27,35` (`exec-plans-segment-first`, `exec-plans-segment-exhausted`, D2 authoring inputs) and `SKILL.md:32` (`mode-starved-bypass:author`), and zero internal contradictions between `EXECUTION CLAIM` (line 24) and `WORK-CONSERVATION CONTINUATION DUTY` / `SCOPED DRY-EXIT REPORT DUTY` (lines 154 and 156).
- Safety preservation: explicit ceiling/ordinal caps (`"at most N"`, `"stop after the first"`), unknown residual stop clauses, explicit current operator stops, payload-marked hard boundaries, and low five-hour quota readings remain hard boundaries.
- Lean budget: net non-test line delta `<= 0`, net operative byte delta `<= 0` across touched files, and zero blocking breaches from `scripts/skill_text_budget.py --check`.

**Done when:**
- `zcode-dispatch-ladder.md:11` classifies `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"` in the plans-first preference class (`exec-plans-segment-first` fall-through per `decisions.md`), updates all three sibling two-way-partition clauses inside line 11 (opening partition sentence, residual arm, and 2026-11-29 08:05Z witness sentence), and preserves ceiling/ordinal caps and unmatched residual stop clauses as hard boundaries.
- `template-execution.md:24,154-156` removes the plans-segment-only continuation restriction from both line 24 (`EXECUTION CLAIM`) and line 154 (`WORK-CONSERVATION CONTINUATION DUTY`), deletes the `"adds no investigate conversion and no in-session authoring"` prohibition from line 156 (`SCOPED DRY-EXIT REPORT DUTY`), defers by reference to `decisions.md` fall-through and `SKILL.md` starvation switch (including `template-authoring.md` `DRY-EXIT SELF-SERVE DUTY` when D2 authoring inputs are exhausted), preserves the plans-dry depth census report, and keeps authoritative an explicit current operator stop, a payload-marked hard boundary (per `zcode-dispatch-ladder.md`), or a low five-hour quota reading.
- All commands in `## Validation Commands` pass with exit 0, and a documented replay of the witnessed 2026-12-02 02:40 WET scenario traces cleanly through fall-through and starvation switch.

**Ship when:**
- Routine repository-only merge completion (class: `none`); owner: executing agent; closure condition: squash-landed on `main` via `scripts/land_squash.sh` with archived plan and deleted origin backlog row; evidence source: Task 1 and Task 2 validation outputs and landed commit hash.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
- `agents/skills/maintenance/template-execution.md` (Task 2)

**Tests:**
- `scripts/test_quota_wall_doctrine.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/decisions.md`; authoritative target contract already landed at lines 27 and 35
- `agents/skills/maintenance/SKILL.md`; authoritative starvation-switch contract already landed at line 32
- `agents/skills/maintenance/template-authoring.md`; authoritative definition home for `WORK-CONSERVATION CONTINUATION DUTY` and `DRY-EXIT SELF-SERVE DUTY`
- `agents/skills/maintenance/templates-CHANGELOG.md`; append-only historical record of the 2026-11-27 landing

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh added-lines --base main
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q
scripts/py_guard.sh python3 scripts/cause_check.py lean-check --repo . --base main --head HEAD --plan docs/history/plans/2026-12-02-plans-only-scope-and-exec-dry-exit-block-conservation.md
scripts/py_guard.sh python3 -c '
import pathlib, subprocess
files = [
    "agents/skills/maintenance/zcode-dispatch-ladder.md",
    "agents/skills/maintenance/template-execution.md",
]
base = subprocess.check_output(["git", "merge-base", "main", "HEAD"], text=True).strip()
byte_delta = 0
for rel in files:
    old_bytes = subprocess.check_output(["git", "show", f"{base}:{rel}"])
    new_bytes = pathlib.Path(rel).read_bytes()
    byte_delta += len(new_bytes) - len(old_bytes)
assert byte_delta <= 0, f"net operative byte delta {byte_delta} > 0"
ladder_lines = pathlib.Path(files[0]).read_text(encoding="utf-8").splitlines()
duty = next(l for l in ladder_lines if l.startswith("**The arming-time composition duty"))
assert "Plans only" in duty and "Do not run prompt entries or ad-hoc backlog items" in duty
assert "exec-plans-segment-first" in duty
assert "never silently lands report-only or plans-first" in duty
assert "2026-11-29 08:05Z payload\x27s clauses are report-only under this vocabulary" not in duty
tmpl = pathlib.Path(files[1]).read_text(encoding="utf-8")
assert "plans-segment selection pass" not in tmpl
assert "for its plans segment" not in tmpl
assert "adds no investigate conversion and no in-session authoring" not in tmpl
assert "exec-plans-segment-exhausted" in tmpl and "mode-starved-bypass:author" in tmpl
assert "payload-marked hard boundary" in tmpl
print("VERIFIED: byte_delta=", byte_delta)
'
```

### Task 1: Classify legacy Plans-only scope clauses into plans-first fall-through in zcode-dispatch-ladder.md

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/zcode-dispatch-ladder.md`

- [x] Re-verify line 11 (`The arming-time composition duty`) in `agents/skills/maintenance/zcode-dispatch-ladder.md` omits `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"` (leaving them in the residual hard-boundary arm) and still carries the three two-way-partition clauses [class: REPOSITORY_TEST]
- [x] Update line 11 in place (zero net line growth; trim redundant parentheticals inside line 11 so net operative byte delta is `<= 0` while preserving every normative rule) to: (a) update the opening partition sentence to name the three classes (hard-cap stays a hard boundary; report-only clauses report without stopping; plans-first preference clauses try open plans first and fall through under `exec-plans-segment-first`); (b) add the plans-first preference class containing `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"`, mapped by reference to `agents/skills/maintenance/decisions.md` (`Exec-mode selection rule`); (c) update the residual arm to `"never silently lands report-only or plans-first"`; (d) update the 2026-11-29 08:05Z sentence so its clauses read as `"report-only or plans-first"` rather than all `"report-only"`; and (e) include plans-first preference clauses in the normalization marking beside the operator's original wording [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given a schedule ask stating `"execute 1 plan ... Plans only: if no plan is dispatchable, stop with a report. Do not run prompt entries or ad-hoc backlog items."`, expects arming-time composition to classify `"1 plan"`, `"if no plan is dispatchable, stop"`, and `"stop with a report"` as report-only, classify `"Plans only"` and `"Do not run prompt entries or ad-hoc backlog items"` as plans-first preference (`exec-plans-segment-first` fall-through), and preserve the operator's original text beside the normalization marking [class: REPOSITORY_TEST]
- [x] Safety witness: given a schedule ask stating explicit ceiling or ordinal caps (`"at most 2 plans"`, `"stop after the first"`) or an unlisted stop clause outside the ceiling, ordinal, report-only, and plans-first classes (for example, `"Strict plans-only: never switch to authoring"`), expects arming-time composition to preserve it as a hard boundary beside the normalization marking and never silently downgrade it to report-only or plans-first [class: REPOSITORY_TEST]
- [x] Run `bash scripts/check-no-em-dash.sh added-lines --base main`, `scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`, and `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_quota_wall_doctrine.py -q`, confirming exit 0 with line delta `<= 0` and byte delta `<= 0` on `zcode-dispatch-ladder.md` [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: classify legacy Plans-only ask clauses into plans-first fall-through` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Align execution-blueprint raced-claim, work-conservation, and dry-exit duties with decisions.md fall-through and SKILL.md starvation switch

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/maintenance/template-execution.md`

- [x] Re-verify `agents/skills/maintenance/template-execution.md` lines 24, 154, and 156 still carry `"plans-segment selection pass"` (line 24), `"for its plans segment"` (line 154), and `"this duty is report-only: it adds no investigate conversion and no in-session authoring to the execution lane"` (line 156) [class: REPOSITORY_TEST]
- [x] Update line 24 (`EXECUTION CLAIM`) in place so a raced-claim select-next pass no longer describes line 154 as `"the work-conservation continuation duty's plans-segment selection pass"` over only `"the open plans root plus the state file"`; instead, concisely defer by reference to `WORK-CONSERVATION CONTINUATION DUTY` below (running the full `Exec-mode selection rule` and standing down only when that selection returns empty or a hard boundary binds), shrinking the replaced phrase so net bytes drop [class: IMPLEMENTATION_REQUIRED]
- [x] Update line 154 (`WORK-CONSERVATION CONTINUATION DUTY`) in place to remove `"for its plans segment"` and map execution-lane continuation concisely by reference to `agents/skills/maintenance/decisions.md` (`Exec-mode selection rule`, including `exec-plans-segment-exhausted` fall-through) and `agents/skills/maintenance/SKILL.md` (`Starvation switch`, `mode-starved-bypass:author`), while keeping `ZCODE SUCCESSOR DISPATCH` composing unchanged beside it [class: IMPLEMENTATION_REQUIRED]
- [x] Update line 156 (`SCOPED DRY-EXIT REPORT DUTY`) in place to delete `"this duty is report-only: it adds no investigate conversion and no in-session authoring to the execution lane"`, defer concisely by reference to `WORK-CONSERVATION CONTINUATION DUTY` above and `agents/skills/maintenance/template-authoring.md` (`DRY-EXIT SELF-SERVE DUTY` when D2 authoring inputs are exhausted, without duplicating line 154's full token chain or narrowing D2's candidate set from `decisions.md:35`), preserve the plans-dry depth census report (`docs/history/prompts/plan/` beside `docs/history/prompts/exec/`), and keep authoritative an explicit current operator stop, a payload-marked hard boundary (per `agents/skills/maintenance/zcode-dispatch-ladder.md`), or a low five-hour quota reading, keeping net operative byte delta `<= 0` [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness (2026-12-02 02:40 WET scenario replay): given 0 open plans (or a raced claim exhausting the sole open plan), 1 unclaimed plan prompt, 6 exec prompts, 21 uncited backlog rows, 1% primary quota used (`pause_decision: continue`), and a legacy `"Plans only"` ask payload, trace and document in the task log that the carrier logs the plans-dry depth census, records `exec-plans-segment-exhausted`, falls through to ready exec prompts or ad-hoc-eligible backlog items, and when D1 candidates are empty switches via `mode-starved-bypass:author` to D2 authoring (and `DRY-EXIT SELF-SERVE DUTY` investigate conversion when D2 authoring inputs are also exhausted) until work drains or the 95% five-hour wall triggers `QUOTA-PAUSE RESUME-ARM DUTY` [class: REPOSITORY_TEST]
- [x] Safety witness: given an explicit current operator stop, a binding payload-marked hard boundary (an unlisted residual hard stop clause such as `"Strict plans-only: never switch to authoring"`, or a reached hard cap), or a low five-hour quota reading (`pause_decision: pause` or `>= 95%` used) at the plans-dry boundary, expects the execution blueprint to honor the stop or wall resume-arm while still including the depth census in the stand-down report [class: REPOSITORY_TEST]
- [x] Run every command in `## Validation Commands` and confirm exit 0 with net non-test line delta `<= 0` (`cause_check.py lean-check`) and net operative byte delta `<= 0` across both touched files [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: align execution blueprint continuation and dry-exit with fall-through and starvation switch` [class: IMPLEMENTATION_REQUIRED]
