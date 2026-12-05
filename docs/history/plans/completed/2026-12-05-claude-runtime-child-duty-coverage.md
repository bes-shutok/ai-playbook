# Plan: Claude overlay child dispatch section

Backlog origin: docs/history/backlog/2026-12-05-claude-runtime-children-skip-blueprint-carriers.md
Driving force: code-quality
Surface: agents/skills/maintenance/claude.md, agents/skills/maintenance/CHANGELOG.md
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 yes, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-05-claude-runtime-child-duty-coverage.md
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-claude-runtime-child-duty-coverage-r*.md (the highest rN is authoritative, including any residual-findings list; `claude-runtime-child-duty-coverage` is the plan file name without its date prefix, in lowercase).
Execution budget: 1h total, largest task 0.5h
Executed: yes (501746a8b)

## Terms

- Child: a session that does one unit of maintenance work (write one plan, or run one plan) from a blueprint.
- Blueprint: the written instruction block a child follows (`agents/skills/maintenance/template-authoring.md`, `agents/skills/maintenance/template-execution.md`), with the shared duties in `agents/skills/maintenance/duties-core.md`.
- Overlay: the file that adapts the maintenance skill to one agent program; `agents/skills/maintenance/claude.md` is the Claude Code overlay.
- Duty: one required step of a blueprint, such as a receipt, a telemetry record, a quota probe or a re-arm.
- Child dispatch section: the new short section of the Claude overlay that lists each duty with its Claude verdict.
- Verdict: one of three words per duty: `applies` (run it as written), `equivalent` (run the Claude form the overlay names), `sanctioned skip` (not run on Claude, with the reason written in the row).
- Sanctioned skip: a duty that cannot run on Claude, recorded with its reason, so a reader can tell it from a forgotten duty.
- Manifest row: a line the execute-plan parent appends to the run's `manifest.md` (for example `task_boundary:`); a plain file write, not a script output.
- Context record: one JSON line a child appends to its telemetry file at a step boundary.
- Quota probe: `python3 scripts/quota_window_probe.py --runtime claude` run on the overlay's usage file.

## Why

Children started through the Claude agent tool on 2026-12-05 reported skipping the receipts and manifest rows, the context records, the quota probe, the closing carrier re-check and the re-arm, because nothing says which of these can run on Claude. The operator chose to add the verdicts to the overlay and said skipping the metrics is not a good idea.

## Gist & Examples

TLDR: one short Child dispatch section in the Claude overlay gives every blueprint duty a verdict, so a Claude child runs the duties that can run and records only the genuinely unavailable ones as sanctioned skips, paid for by no new script or gate (driving force: code-quality).

Before (today): `claude.md` names only the quota source and the carrier. A child that loads it reads nothing about receipts, context records or re-arm, and reports them "not run". A reader of the report cannot tell a forgotten duty from an impossible one.

After (this plan): `claude.md` has a `## Child dispatch` section with one table row per duty. Examples of the rows:
- Execute-plan manifest rows and the Step 1.4 boundary verification, the continuity probe `scripts/check_run_continuity.py`, and the terminal receipt: `applies` (plain file writes and Python scripts; nothing is Claude specific).
- Context records at each step boundary: `equivalent`. The child calls `get_usage` (deferred: load it with ToolSearch first) and reads its `context` block for `tokensUsed`, `contextWindow` and `percentUsed`, then appends the record with the `est_` fields filled from `tokensUsed` and the threshold ladder applied to `percentUsed`. `no-primitive` is recorded only when `get_usage` is absent or its `context.status` is not `ok`.
- Quota probe: `equivalent`, the overlay's own recipe (usage file, `CLAUDE_USAGE_JSON`, probe and governor). The harness-none budget skip does not apply on Claude.
- Quota-pause resume arm: `equivalent`, the overlay's Carrier section (one-shot scheduled task).
- Branch claim, pre-work gates and the stand-down marker, closeout baseline (the blueprints order the execute-plan Phase 0 capture as the first owned action of every chained entry), worktree duty, effort directive, gist report, pre-review text-policy sweep, review rounds, closing park discharge, dry-exit duties, the directives-home read of `duties-core.md`, closing record and loop-liveness line: `applies`.
- Re-arm first action (the `duties-core.md` FIRST ACTION paragraph, which also covers the re-arm verification the authoring closeout repeats) and the ZCode successor dispatch: `sanctioned skip`; they need the ZCode automation primitives or the ZCode recurring recipe, and the overlay already says the recurring parent is absent on Claude.

Probe evidence for the rows (run 2026-12-05 in this authoring session):
- `python3 scripts/execute_plan_runtime.py --help` lists the operations `precondition`, `carrier-liveness` and `strand-liveness` only, and says the module no longer owns manifests, claims or launch lifecycle. So the "receipts" of execute-plan are manifest rows and `runtime_state.json` that the parent writes itself, not script output. The question file's "receipts optional" is settled as false: the Step 1.4 boundary gate in `agents/skills/execute-plan/implementation-loop.md` requires the `task_boundary:` row, and the Phase 4 closeout gate in `agents/skills/execute-plan/archive-and-cleanup.md` requires the state file and terminal receipt.
- The `get_usage` tool loaded through ToolSearch and returned both `plan.windows` and a `context` block (`tokensUsed` 211744 of `contextWindow` 400000, `percentUsed` 53). The quota probe run on that usage file returned `pause_decision: continue`, `source: claude-code-get-usage`. A context record appended to `docs/tmp/authoring/<slug>/context.jsonl` landed and the path is gitignored.

Edge cases:
- `get_usage` fails or the child lacks it: the context record carries `action: no-primitive` and the quota leg is unknown and fail-open, exactly as the overlay already states; neither blocks the run.
- A duty not in the table (a future blueprint addition) has no verdict: the table's lead line says an unlisted duty applies as written unless its text names a ZCode-only primitive.
- The interactive parent that dispatches the child is not a child; the section covers children only and does not change the parent's survey behavior.
- The section edits no blueprint, no script, no test and no state file field; the blueprints stay byte-identical.

## Outcome

A Claude child can read one table and know which duties to run, how to run each on Claude, and which few it may skip with a stated reason.

- Execute-plan manifest rows, context records and the quota probe run on Claude children instead of being skipped as unavailable.
- Only the ZCode-only duties are recorded as sanctioned skips, each with its reason in the row.
- A later reader can tell a sanctioned skip from a forgotten duty by comparing the child's report with the table.

Gate delta: none (no refusal class, hard gate, fence, protocol layer, schema field or dispatch-pausing condition is added; the section is prose that points at duties the blueprints and the overlay already define). Net harness text: about 22 added lines in `agents/skills/maintenance/claude.md` and 1 ledger line in `agents/skills/maintenance/CHANGELOG.md`; no script, test or blueprint line changes.

Machinery admission (the section is a duty-sentence addition, so it carries the protocol's fields):
- Witness: the answered question file `docs/history/questions/2026-12-05-claude-runtime-child-duty-coverage.md` (the operator chose option 2 and approved the net growth), backed by the two skipped-duty child reports of 2026-12-05 cited by commits `304e592e3` (authoring) and `254d3ab6a` (execution).
- Expected catch frequency: every Claude-dispatched child (two witnessed in one night).
- False-positive cost: one table row that goes stale when a blueprint adds a duty; a stale row misleads one child until the next maintenance edit.
- Sunset or review date: 2027-03-05; review whether the rows still match the blueprints, and delete any row for a duty a blueprint no longer carries.
- Form: warning-only prose; no blocker is added, so no existing blocker is retired.

## Assumptions

- assume the section belongs in `claude.md`, not in the blueprints; basis: the operator answer names `agents/skills/maintenance/claude.md`, and `agents/skills/maintenance/duties-core.md` already tells every child to load the matching `<runtime-id>.md` adapter, so the table reaches children without a blueprint edit.
- assume `get_usage` `context` is the Claude context meter; basis: the live call in this authoring session returned `tokensUsed`, `contextWindow` and `percentUsed` for `session_id` self (default), and the tool description says it reports that session's window. The telemetry record shape (`est_tokens_before`, `action`) is unchanged; only the measurement source is named.
- assume the receipts question is settled by the probe above and not by an absence grep; basis: the script help text and the two gate texts in execute-plan were read, not grepped for an error string.
- assume the closeout baseline duty stays `applies`; basis: the blueprint orders it and `scripts/check_run_continuity.py` reads `closeout-baseline.json` or its skip sibling; no live capture script was found by grep in `agents/skills` and `scripts`, so the row says to record the baseline skip file when no capture surface is exposed, as the probe already accepts.
- assume the ZCode-only list is exactly two table rows (re-arm first action with its closeout verification, ZCode successor dispatch); basis: `claude.md` states the recurring-parent re-arm is absent on Claude, and `template-execution.md` marks the successor dispatch as recycling a ZCode workload record. The quota-pause resume arm has a Claude carrier in the overlay, so it is `equivalent`, not a skip.
- assume option 3 (always pass the overlay in the brief) stays out of scope; basis: the operator chose option 2.
- assume the budget cap file has room; basis: `scripts/skill_text_budget_caps.json` caps `agents/skills/maintenance/claude.md` at 13692 bytes and the file is 5500 bytes now.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every duty family named in `duties-core.md`, `template-authoring.md` and `template-execution.md` has exactly one row and one verdict, and each `sanctioned skip` row states its reason.
- minimality: one section, one table, no new script, gate or state field; the net added lines match the Gate delta line.
- verifiability: presence pins for the section heading and the duty tokens fail on today's overlay and pass after Task 1.

**Done when:**
- `claude.md` has a `## Child dispatch` section whose table covers the duty tokens pinned in Validation Commands.
- The two ZCode-only rows (re-arm, ZCode successor dispatch) are the only `sanctioned skip` rows, each with its reason.
- The context row names `get_usage` `context` as the Claude source and `no-primitive` as the only degrade.
- The ledger line exists in `agents/skills/maintenance/CHANGELOG.md`.
- The blueprints, `duties-core.md` and every script are unchanged against the base.
- The file stays under its size cap and the text-policy gates pass.

**Ship when:**
- nothing; all criteria are repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/claude.md` (Task 1)
- `agents/skills/maintenance/CHANGELOG.md` (Task 2)

**Tests:**
- none; the presence pins live in Validation Commands.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-authoring.md`, `agents/skills/maintenance/template-execution.md`, `agents/skills/maintenance/duties-core.md`; reason: the operator chose the overlay section, not a blueprint edit.
- Scripts under `scripts/`; reason: no script change is needed, the receipts and meters already run on Claude.
- The interactive parent's brief habits (option 3); reason: not chosen.

## Validation Commands

Pinned-command authoring outcomes, recorded 2026-12-05 against base 72a9f8c89 on the unmodified overlay: the section pin and every token pin fail (the section does not exist yet); the net-line gate reads 0; the size read is 5500 bytes against the 13692 cap.

```bash
REPO="$(git rev-parse --show-toplevel)"
fail() { echo "FAIL: $1" >&2; exit 1; }
SRC="agents/skills/maintenance/claude.md"
LOG="agents/skills/maintenance/CHANGELOG.md"

# Task 1 presence pins: the section and one token per duty family.
grep -F -q "## Child dispatch" "$REPO/$SRC" || fail "Child dispatch section missing"
for tok in "RE-ARM" "ZCODE SUCCESSOR DISPATCH" "CONTEXT CHECKPOINTS" "TASK-BOUNDARY CHECKPOINT" "QUOTA-PAUSE RESUME-ARM" "CLOSING PARK DISCHARGE" "BRANCH CLAIM" "EXECUTION CLAIM" "SUCCESSOR CARRIER CLOSEOUT VERIFICATION" "get_usage" "task_boundary" "no-primitive" "sanctioned skip"; do
  grep -F -q "$tok" "$REPO/$SRC" || fail "token missing from overlay: $tok"
done

# Row pins: each token sits in a table row with its verdict, and exactly two rows skip.
rowpin() { grep -E "^\| .*$1.*\| *$2 *\|" "$REPO/$SRC" > /dev/null || fail "row pin: $1 -> $2"; }
rowpin "RE-ARM" "sanctioned skip"; rowpin "ZCODE SUCCESSOR DISPATCH" "sanctioned skip"
rowpin "BRANCH CLAIM" "applies"; rowpin "EXECUTION CLAIM" "applies"
rowpin "CONTEXT CHECKPOINTS" "equivalent"; rowpin "TASK-BOUNDARY CHECKPOINT" "equivalent"
rowpin "QUOTA-PAUSE RESUME-ARM" "equivalent"; rowpin "CLOSING PARK DISCHARGE" "applies"
[ "$(grep -cE '^\|.*\| *sanctioned skip *\|' "$REPO/$SRC")" = 2 ] || fail "sanctioned skip rows are not exactly two"

# Task 2 pin: the ledger names this plan.
grep -F -q "2026-12-05-claude-runtime-child-duty-coverage" "$REPO/$LOG" || fail "ledger line missing"

# Net added lines in the overlay (added minus deleted must be <= 30).
net="$(cd "$REPO" && git diff --numstat 72a9f8c89 -- "$SRC" | awk '{a+=$1; d+=$2} END {print a-d+0}')" || fail "tool error measuring net lines"
[ "$net" -le 30 ] || fail "overlay grew by $net lines"

# Untouched surfaces (blueprints, duties core, scripts).
changed="$(cd "$REPO" && git diff --name-only 72a9f8c89 -- agents/skills/maintenance/template-authoring.md agents/skills/maintenance/template-execution.md agents/skills/maintenance/duties-core.md scripts)" || fail "tool error listing changes"
[ -z "$changed" ] || fail "frozen surface changed: $changed"

# Size cap.
[ "$(wc -c < "$REPO/$SRC")" -le 13692 ] || fail "overlay over its size cap"

# Text-policy and structural gates.
( cd "$REPO" && bash scripts/check-no-em-dash.sh touched ) || fail "em dash in touched files"
( cd "$REPO" && bash scripts/scan-public-hygiene.sh ) || fail "public hygiene scan failed"
( cd "$REPO" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-05-claude-runtime-child-duty-coverage.md ) || fail "pre-round readiness failed"
```

### Task 1: Add the Child dispatch section to the Claude overlay

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/claude.md`

Primary class anchors:
- the `## Child dispatch` section, placed after `## Carrier` and `## One successor` and before `## Exit and residuals`, in `agents/skills/maintenance/claude.md`

- [x] Add the presence pins from Validation Commands first, RED on today's overlay (section and tokens absent). [class: REPOSITORY_TEST]
- [x] Write the section: a lead line (children started through the agent tool load this overlay per `duties-core.md`; an unlisted duty applies as written unless its text names a ZCode-only primitive; a skipped duty is reported with its row's reason), then one table with columns Duty, Verdict, Claude form or reason. Rows, one per duty family, each token spelled as in the blueprints: `BRANCH CLAIM`, pre-work gates (merge or rebase, done lock, covered or gone, the stand-down marker), effort directive, dry-exit duties, the directives-home read, closeout baseline (record the baseline skip file when no capture surface is exposed), worktree duty (the existing Worktree notes), gist report and pre-review text-policy sweep, review rounds, execute-plan manifest rows with the Step 1.4 gate and `task_boundary` rows and the continuity probe and terminal receipt (`applies`; the script `execute_plan_runtime.py` owns only precondition and liveness reads, not receipts), `CONTEXT CHECKPOINTS` and `TASK-BOUNDARY CHECKPOINT` (`equivalent`: `get_usage` `context`, `no-primitive` only when absent or not `ok`), quota probe (`equivalent`: the Identity and quota source recipe; the harness-none skip does not apply), `QUOTA-PAUSE RESUME-ARM` (`equivalent`: Carrier section), `CLOSING PARK DISCHARGE` and the closing `carrier-exit|` note with the loop-liveness line (`applies`), work-conservation continuation and final step (`applies`, carrier arms per the Carrier section), `RE-ARM` first action with its closeout verification (`sanctioned skip`: ZCode automation primitives and recurring recipe, recurring parent absent on Claude), `ZCODE SUCCESSOR DISPATCH` (`sanctioned skip`: recycles a ZCode workload record). [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given the finished overlay, expects every pinned token to be present, exactly two rows to read `sanctioned skip` (the `RE-ARM` row and the `ZCODE SUCCESSOR DISPATCH` row, each checked by name), the context row to name `get_usage` and `no-primitive`, the file to stay under 13692 bytes, and the net added lines against the base to be at most 30. [class: REPOSITORY_TEST]
- [x] Run the em dash check, the public hygiene scan and the plan readiness pre-round check from Validation Commands; expect exit 0 from each. [class: REPOSITORY_TEST]

### Task 2: Record the revision in the maintenance ledger

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/CHANGELOG.md`

Primary class anchors:
- the `## Revisions` list in `agents/skills/maintenance/CHANGELOG.md`

- [x] Add one ledger line at the top of the Revisions list in the file's existing line shape: date, the plan path `docs/history/plans/2026-12-05-claude-runtime-child-duty-coverage.md` Task 1, the origin row path, and one sentence saying the Claude overlay gained the Child dispatch section (duty verdicts for children started with the agent tool). [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given the edited ledger, expects the ledger pin from Validation Commands to pass and the ledger to change by exactly one added line. [class: REPOSITORY_TEST]
- [x] Run the whole Validation Commands block; expect exit 0. [class: REPOSITORY_TEST]

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-05-claude-runtime-children-skip-blueprint-carriers.md`: promoted into this plan (Task 1 and Task 2) and deleted in the archive commit.
- Rejected rulings: none.

## Disposition of question file

- Resolution: `Resolution: operator`
- Operator answer (verbatim): `"Option 2: add a short Child dispatch section to the Claude overlay. Operator, in chat: 'I don't think skipping the metrics is a good idea'."`
- Deciding commit: `72a9f8c89`
- Disposal: pruned `for:` to `[]` and moved `docs/history/questions/2026-12-05-claude-runtime-child-duty-coverage.md` to `docs/history/questions/answered/2026-12-05-claude-runtime-child-duty-coverage.md` in the archive commit (keep arm: the answer approves net harness text growth, so the file stays as a standing approval).
