# Plan: Settle the Claude overlay context-meter verdict and narrow the row to what is true

Backlog origin: docs/history/backlog/2026-12-06-claude-overlay-context-meter-equivalence-unverified.md
Driving force: correctness
Surface: agents/skills/maintenance/claude.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/claude.md:42
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-claude-overlay-context-meter-equivalence-unverified-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 1.0h total, largest task 0.5h
Executed: yes 5fe50baa5

## Terms

- Context meter: a reading of how many tokens one session holds.
- The get_usage context block: the `context` field of the `get_usage` tool (`tokensUsed`, `contextWindow`, `percentUsed`).
- Checkpoint: a boundary record a child writes to its run telemetry file, then applies a threshold ladder to.
- Turn: one model reply cycle, from a prompt to the next stop.
- Probe-twice check: two readings separated by real work; equal readings mean the reading did not move.
- Turn-start reading: a value that changes only at turn boundaries, so it is fresh at each turn's start and static within a turn.
- Sanctioned skip: the row wording that stops using the `get_usage` context block for checkpoints, with the reason, and routes the ladder to the char-count proxy (`no-primitive` only when the proxy cannot run).
- Default session: the calling session a tool reads when no explicit session id is passed.
- list_sessions: the tool that enumerates running sessions and their ids; a linked session is one started by `start_session`.
- no-primitive: the checkpoint record `action: no-primitive`, written when no usable measurement exists; the run-setup Threshold ladder text owns it.
- Threshold ladder: the 70 and 85 percent context rungs in `agents/skills/execute-plan/run-setup.md`, which also names the char-count proxy (about 4 chars per token, labeled an estimate) as the fallback meter.
- Agent-tool child: a Claude maintenance child started through the agent tool from a parent session; it is not a listed session.
- Parent-ceiling work: the first priority of the indefinite-operation entry (shape (a)), which needs a current-context meter for the parent carrier.
- Pins suite: a test under scripts/ or tests/ that pins the row text.
- Execution record: the executing session's task log, mirrored in the commit body.
- Executor: Task 1 runs only in a live multi-turn interactive Claude session (the operator, or a Claude parent session); the executing parent runs it itself and never dispatches it to a one-turn worker.

## Why

The overlay's equivalence table names the `get_usage` context block as the meter for `CONTEXT CHECKPOINTS` and `TASK-BOUNDARY CHECKPOINT` (agents/skills/maintenance/claude.md:42). The mapping was authored from the tool description plus one live call when the 2026-12-05 coverage plan (commit 9eb1caace) added the row, and no later probe moved the number. Two Claude-runtime maintenance children then saw identical readings at every probe on 2026-12-05 (130481 twice, 137702 at every probe, per the origin row), so per-task records and the threshold ladder ran on a number that does not move. The row's only recorded degrade is `no-primitive` for an absent tool or a non-ok status; a present but non-moving reading has no outcome. Family H (verify the real thing, not the abstraction) names the class. This plan settles the verdict with a recorded multi-probe witness and narrows the row to exactly the true statement; the change narrows an existing duty and adds no machinery (trigger T2 no, per the prompt entry's cause check), so it needs no admission fields; this supersedes the origin row's closing line that any fix to maintenance skill text needs the admission witness, for all three outcomes. The delete option (make the row a sanctioned skip now, with no probe) is smaller but gives up the answer the parent-ceiling work needs and could turn off a working meter. The other `equivalent` rows (quota probe, resume-arm) came from the same authoring but are out of scope here.

## Gist & Examples

TLDR: probe the `get_usage` context block across real work and a turn boundary (plus once with an explicit child session id), then rewrite the overlay's context row in place to the one outcome the readings support, and record the parent-ceiling finding (driving force: correctness).

Before: the row tells every Claude child to read `get_usage`'s context block for each checkpoint, though two children watched the value stay identical across probes, so boundary records carried no per-task signal and the threshold ladder acted on a static number.

After: the row states only the verified behavior (moving meter with a probe-twice clause, turn-start reading, or a sanctioned skip with the reason), and the parent-ceiling work learns whether a turn-start reading is a usable current-context meter.

Edge cases: the reading moves within a turn (row stays and gains the probe-twice check); it moves only at turn boundaries (row says turn-start reading, later same-turn boundaries use the char-count proxy labeled an estimate); it never moves for children, or an agent-tool child reads the parent's window (row becomes a sanctioned skip with the reason); an executing runtime without `get_usage` records `no-primitive` per the row's own degrade and routes the probe to the runtime the overlay names; a pins suite that names the row text extends in the same change.

## Outcome

The overlay's context row states only what recorded readings support.

- A Claude child's checkpoint records carry a real per-task signal, or the row records the sanctioned skip instead of pointing the ladder at a static number.
- The parent-ceiling work (docs/history/prompts/plan/2026-12-06-indefinite-operation-idle-causes.md, shape (a)) receives a dated, recorded answer on whether a turn-start reading is a usable current-context meter.
- No gate, validator, or refusal class is added; the row is narrowed in place and the file does not grow.

Gate delta: none unchanged; the change narrows one table row at the existing surface and adds no machinery; the lean claim is the whole record.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The overlay's equivalence table row for `CONTEXT CHECKPOINTS` and `TASK-BOUNDARY CHECKPOINT` sits at agents/skills/maintenance/claude.md:42 and names the `get_usage` context block (basis: read 2026-12-06 on the claimed tree).
- Two Claude-runtime children recorded identical readings at every probe on 2026-12-05 (basis: the origin row, read 2026-12-06).
- `get_usage` takes one optional `session_id` (a `list_sessions` sessionId, or the default literal `self`); its `context` block is read from that session's own process, and an idle, starting, or archived session reports `unavailable` (basis: the tool schema, read 2026-12-06 in a Claude agent-tool child). `mcp__ccd_session_mgmt__list_sessions` exists, omits the calling session, and takes `linked: true` to list only sessions started by `start_session`; a Claude maintenance child started through the agent tool is not a listed session (basis: both schemas and one live call, 2026-12-06).
- One in-turn reading exists: an agent-tool child read `tokensUsed` 161877 (40 percent of 400000), ran a call that added several thousand tokens of transcript, and read 161877 again (basis: live calls by this authoring child, a Claude agent-tool child, 2026-12-06; values in the r2 review record). It does not show whether `self` inside an agent-tool child is the child's own window or the parent session's; Task 1 decides that.
- The executed probes require a runtime that exposes `get_usage`; the row's own degrade clause governs an absent or non-ok tool (basis: the row text, read 2026-12-06).
- The executing runtime is Claude: the plan was authored in a ZCode session that owned neither `get_usage` nor `list_sessions`, so Task 1 binds to a live interactive Claude session (see the Executor term). A session that cannot span turns or lacks `get_usage` stops after recording why, makes no Task 2 edit, and leaves the plan open; it never defaults to the skip outcome.
- The explicit `session_id` leg replaces the origin direction's own-id probe, because an agent-tool child has no listed id; it is a control that shows an explicit id reads another session's own window, and the child-versus-parent comparison is the deciding leg.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the row's final text matches exactly one of the three outcomes, decided by recorded readings with their paths, never by assumption; the wording is the narrowest true statement.
- simplicity: replace-in-place on one row; the file's line count (64) does not grow and the row's bytes change only as the outcome needs, trimming the row's old wording to make room; the lean claim honored (the measured metric is net non-test harness lines via the landing lean check).

**Done when:**
- The probe witness is recorded in one live multi-turn interactive Claude session (the Executor term): readings of the `get_usage` context block taken with the default session before and after real work inside one turn and again in the next turn, plus an agent-tool child's two readings compared with the parent's, and one reading with an explicit `session_id` of a live linked session from `list_sessions` (or its recorded `no-primitive` when none exists or the tool is absent), each value recorded with its path in the task log or commit body. [class: REPOSITORY_TEST]
- The context row in agents/skills/maintenance/claude.md is rewritten in place to the one outcome the readings support (probe-twice clause, turn-start reading, or sanctioned skip with the reason), the file does not grow, and the row names the recorded readings as its basis. [class: IMPLEMENTATION_REQUIRED]
- The parent-ceiling finding is recorded: a dated line in the origin row's Candidate directions section stating whether a turn-start reading is the usable current-context meter for shape (a), mirrored in the execution record, and the other entry is not edited. [class: IMPLEMENTATION_REQUIRED]
- The pins search runs before the row edit (`grep -rIn -e 'CONTEXT CHECKPOINTS' -e 'maintenance/claude.md' scripts tests`); a pins suite that names the row text is extended in the same commit as the row, and an empty result is recorded as "no pins surface matched". [class: IMPLEMENTATION_REQUIRED]
- Run -> expect GREEN: the Validation Commands block exits 0 on the executed tree; the landing lean check (`scripts/cause_check.py lean-check`, fired by `scripts/land_squash.sh`) measures net non-test harness lines <= 0. [class: REPOSITORY_TEST]
- Commits: `fix: narrow the claude overlay context row to its verified reading`, then `docs: record the claude context-meter finding on the origin row`.

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/claude.md` (Task 2)
- `docs/history/backlog/2026-12-06-claude-overlay-context-meter-equivalence-unverified.md` (Task 3; the dated Candidate directions line only)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/history/prompts/plan/2026-12-06-indefinite-operation-idle-causes.md` and its five origin rows; the entry is cross-linked only and never edited by this plan.
- The `get_usage` tool itself and the Claude runtime's caching behavior; the probes record facts, they change no runtime code.
- `agents/skills/maintenance/zcode-context-audit.md`; the ZCode char-count proxy is named as context, never edited.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-06-claude-overlay-context-meter-equivalence-unverified.md
bash scripts/check-no-em-dash.sh added-lines --base main agents/skills/maintenance/claude.md docs/history/backlog/2026-12-06-claude-overlay-context-meter-equivalence-unverified.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Record the probe witness

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Primary class anchors:
- The `CONTEXT CHECKPOINTS` row of `agents/skills/maintenance/claude.md:42` and its degrade clause

- [x] Baseline demonstration: the row today names the `get_usage` context block as the checkpoint meter with `no-primitive` reserved for an absent tool or a non-ok status only, and no recorded witness across a turn boundary or with a child-versus-parent comparison exists in the corpus (`grep -n 'get_usage' agents/skills/maintenance/claude.md` and the same grep on the completed 2026-12-05 coverage plan, before any probe). [class: REPOSITORY_TEST]
- [x] Executor and stop rule: Task 1 runs in a live multi-turn interactive Claude session. When the executing session cannot span a turn or lacks `get_usage`, it records why, makes no Task 2 or Task 3 edit, leaves the plan open, and reports the gap to the operator; it never takes the skip outcome by default. [class: IMPLEMENTATION_REQUIRED]
- [x] The probe witness is recorded in that session, with a "moves" test of any change in `tokensUsed` above 0: with the default session, read the `get_usage` context block; do a large work step (tens of thousands of tokens, such as reading large files, and record the size added); read it again in the same turn; end the turn and read it a third time in the next turn; record all three `tokensUsed` values with their path in the task log or commit body. Then run the case the row governs: from the interactive session, after it has itself added tokens, read `get_usage` once (parent reading A), start a child through the agent tool that reads `get_usage` twice around real work and reports both values, and read once more in the interactive session (parent reading B); child values equal to parent reading A, or to A and B when both agree, mean `self` inside an agent-tool child reads the parent's window. Repeat once with an explicit `session_id` taken from `list_sessions` (`linked: true`, a `live` session); when no live linked session exists or that tool is absent, record "leg not run" for this leg beside the readings. If the executing runtime lacks `get_usage`, record `no-primitive` per the row's degrade clause and route the probe to the runtime the overlay names before any row edit. [class: REPOSITORY_TEST]

### Task 2: Narrow the context row in place

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/claude.md`

- [x] Pins search first: run `grep -rIn -e 'CONTEXT CHECKPOINTS' -e 'maintenance/claude.md' scripts tests`, record the result, and extend any suite that names the row text in this task's commit. [class: IMPLEMENTATION_REQUIRED]
- [x] Only the context row is edited, in place, with no added line (trim the row's old wording to make room; the basis is a short date and value reference). The outcome is chosen by this order over the recorded readings: (1) child readings equal to the parent's (Task 1 comparison) give a sanctioned skip with the reason "an agent-tool child's `self` reads the parent window", whatever the other legs show; (2) otherwise child readings moving within a turn keep the row and add the probe-twice check as a clause; (3) otherwise readings moving only at turn boundaries restate the row as a turn-start reading (one reading at the child's start; later same-turn boundaries use the char-count proxy labeled an estimate, or `no-primitive` when it cannot run); (4) otherwise a sanctioned skip with the reason. Every skip wording says that the ladder uses the run-setup char-count proxy labeled an estimate, and `no-primitive` only when it cannot run. The row names the recorded readings as its basis. The execution record carries the no-admission justification for whichever outcome is chosen (a clause inside the existing row; no gate, validator, or refusal class). [class: IMPLEMENTATION_REQUIRED]
- [x] Run -> expect GREEN: the Validation Commands block exits 0 on the executed tree. [class: REPOSITORY_TEST]
- [x] Commit: `fix: narrow the claude overlay context row to its verified reading`

### Task 3: Record the parent-ceiling finding

Files:
- `docs/history/backlog/2026-12-06-claude-overlay-context-meter-equivalence-unverified.md`

- [x] The parent-ceiling answer is recorded: if the readings are fresh at the start of each turn, a dated line in the origin row's Candidate directions section states that the parent carrier (a new turn at every fire) can use the turn-start reading as the current-context meter for shape (a) of the indefinite-operation entry, scoped to an interactive next turn (a scheduled fire that starts a fresh session is unverified and the line says so); if the readings move within a turn, the dated line states the in-turn meter is usable for shape (a) with the same scope; if the readings never move or the child reads the parent window, the dated line states the opposite and shape (a) needs a different meter. The line is mirrored in the execution record, and the other entry (docs/history/prompts/plan/2026-12-06-indefinite-operation-idle-causes.md) is not edited. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: record the claude context-meter finding on the origin row`

## Execution record

Probe witness (live interactive Claude session, `get_usage` context block `tokensUsed`, 2026-12-06): parent 185658; parent after a ~29k-token file read in the same turn 209182; child (agent tool) before and after ~20k tokens of reads 210994 and 211438 (`self`, Messages 128812 and 129256); parent after the child 212351; parent next turn 215573. The `session_id` control leg was not run: no live linked session. Outcome by the Task 2 order: rule (1), a sanctioned skip, because the child readings sit inside the parent's window. Pins search: only `scripts/skill_text_budget_caps.json` names the file (a byte cap, claude.md 7643 bytes, no row text); no pins suite extended. No-admission justification: the row is narrowed in place (one row, 0 net lines), no gate, validator or refusal class added. Commits `d4329e212` and `5fe50baa5` landed on main.

Parent-ceiling finding (mirrored from the origin row's Candidate directions, which this archive deletes): the parent's own reading moves inside a turn and across a turn boundary, so the in-turn meter is usable for shape (a) of the indefinite-operation entry only where the reader is the interactive parent itself; a child cannot meter its own window, and a scheduled fire that starts a fresh session is unverified.

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-06-claude-overlay-context-meter-equivalence-unverified.md`: resolved by this plan (row narrowed to a sanctioned skip); the row is deleted in this archive commit.
