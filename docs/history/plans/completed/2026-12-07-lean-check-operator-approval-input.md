# Plan: lean-check operator ack input

Backlog origin: docs/history/backlog/2026-12-06-lean-check-no-operator-ack-surface.md
Driving force: automation
Surface: scripts/cause_check.py, scripts/land_squash.sh, scripts/OUTCOME_CONTRACT.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-07-lean-check-growth-approval.md
Plan review record: the review series .ai-playbook/reviews/2026-12-07-plan-review-lean-check-operator-approval-input-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 1h
Executed: yes (c5e385317)

## Terms

- lean-check: the landing gate in `scripts/cause_check.py` that refuses positive net growth in non-test harness lines for a plan under `Resolution: lean`.
- operator ack: an explicit operator approval input the gate can read: the `--operator-ack` flag plus the operator-owned ack file.
- ack file: a JSON file the operator maintains outside the repository. The gate reads it and never writes it. Default path `~/.ai-playbook/lean-check-acks.json`; the environment variable `AI_PLAYBOOK_LEAN_CHECK_ACK_FILE` overrides the path for tests.
- repository root of record: the repository's stable common root (the primary checkout path, the root `land_squash.sh` itself resolves as PRIMARY), resolved by the gate from the repository it inspects; never the transient branch-worktree or temporary-worktree path the gate was handed as `--repo`.
- ack entry: one record in the ack file keyed by the repository root of record joined with the plan path, shaped `{"max_net_lines": <int>}`. The key binds the approval to one plan in one repository; the same relative plan path in another repository, or a worktree or temporary-path key, never matches it.
- consumed measure: the one failure measure an ack consumes: `net non-test harness lines +N`. No other measure is ever consumable.
- consumption line: the single output line a passing acked check prints, shaped `lean-check: ack consumed: <plan> net +<N> of <M>`; the `lean-check: ` prefix follows the file's existing line-shape convention and is what lets the landing forward it.
- hard ceiling: the largest net growth an ack can ever grant, refused even with a valid ack. Set to 10 net non-test harness lines.
- net non-test harness lines: added minus removed lines over `agents/`, `scripts/`, and `AGENTS.md`, excluding test files, counted exactly as lean-check counts them today.
- passthrough: `scripts/land_squash.sh` forwards `--operator-ack` to its lean-check call, and forwards only `lean-check: ...` output lines, never the contract `OUTCOME:` line.
- Gate scope: the plan class the `root-cause` skill defines; lean-check judges plans in Gate scope only.
- byte payment: the current rule that a positive net growth needs an equal number of removed lines; it stays the only path without an ack.

## Why

The operator approved a small net growth in chat, and the landing still parked because lean-check has no input an approval can reach. The bounded-repair rule rightly forbids editing the gate mid-lane, so the lane waits. The operator answered the recorded question with Option 1: add an operator-controlled approval input.

## Gist & Examples

TLDR: lean-check accepts an operator-approved small net growth through a flag plus an operator-owned ack file, so sanctioned landings stop parking, per the operator's Option 1 answer.

**Before (today).** A plan under `Resolution: lean` carries a diff with net +1 non-test harness lines. The operator approves the growth in chat. `land_squash.sh` runs lean-check, the counter sums added minus removed lines, finds +1, prints `lean-check: fail: net non-test harness lines +1`, and stops the landing with `needs-operator: lean-check`. The approval has no mechanical input, so the landing parks until byte payment or a new mechanism.

**After (this plan).** The same landing runs with `--operator-ack`. The ack file holds an entry keyed by the repository root of record joined with this plan's path with `max_net_lines` at or above 1, the growth sits under the hard ceiling, and no other measure fires. lean-check prints the consumption line, and the landing forwards it. The same diff without the flag, without a matching entry, with no ack file at the resolved path, with a malformed file, above the entry bound, or above the hard ceiling still refuses with today's message and exit code. A qualifying ack never consumes another measure: if the diff also trips `outside the plan surfaces` or `adds non-test file`, the gate still fails with that measure and no consumption line prints.

Edge cases named: a malformed ack file refuses fail-closed; the flag with no ack file at the resolved path reads as no qualifying entry and refuses with today's message; an entry for a different plan, another repository, or a worktree-path key never applies; a plan with net at or below zero and any skipped plan ignore ack inputs completely; an ack can never grant more than the hard ceiling even when its entry asks for more.

## Outcome

An operator-approved small net growth passes the landing gate mechanically, and the default refusal is unchanged when no approval applies.

- A sanctioned landing proceeds with `--operator-ack` and a matching ack entry instead of parking, and the consumption line reaches the landing output.
- Every refusal shape keeps today's message text and exit codes when the ack input is absent or does not qualify.
- The ack file stays operator-owned: the gate reads it, never writes or prunes it.
- The ack consumes exactly one measure, the net-growth counter; the surfaces and new-file guards stay unconditionally in force.

Follow-up disposition: no candidate leads are anticipated. A consumed ack entry stays in the operator's file as inert history for the operator to prune; no tooling is added for that.

Gate delta: adds one operator-ack consumption input to the existing lean-check refusal class: one flag on `scripts/cause_check.py lean-check`, one opt-in passthrough flag on `scripts/land_squash.sh`, and one read-only operator-owned ack file keyed to the repository root of record joined with the named plan path, with a per-entry bound and a fixed hard ceiling. Removals: none. Priced by the answered operator question `docs/history/questions/answered/2026-12-07-lean-check-growth-approval.md`, whose Option 1 answer approves this machinery growth as the admission witness (expected catch: rare, one witnessed case; false-positive cost: a stale or misapplied approval could allow unintended growth, bounded by the repository-root and plan-path binding, the per-entry bound, and the ceiling; review 2027-03-07).

## Assumptions

- The ack file is one JSON object keyed by the repository root of record joined with each plan path, each value shaped `{"max_net_lines": <int>}`; basis: the narrowest shape that binds approval to one plan in one repository, mirroring the memory guard's JSON ack file in `scripts/py_guard.sh`.
- The repository root of record resolves from the repository the gate inspects through git's common-dir derivation (the primary checkout), matching the root `land_squash.sh` itself resolves as PRIMARY at `scripts/land_squash.sh:49`; basis: `land_squash.sh` hands lean-check a branch worktree or a temporary `mktemp -d` path as `--repo` (`scripts/land_squash.sh:144`, `:55-58`), so keying on the handed path can never match a pre-written ack.
- The hard ceiling is 10 net non-test harness lines; basis: the answered question and the origin row say small net growth, and the memory guard keeps a fixed hard cap that no ack grants beyond.
- Tests extend the existing `scripts/test_cause_check.py` and `scripts/test_land_squash.py`; basis: those files own the cause_check and land_squash coverage today.
- Entry matching accepts the `--plan` path or its rename-resolved head path, joined with the repository root of record; basis: `lean_check()` already resolves renames at `scripts/cause_check.py:699`, and `land_squash.sh` passes repo-relative paths.
- The flag with no ack file at the resolved path reads as no qualifying entry and keeps today's refusal; basis: mapping the missing file to the script's tool-error exit would turn the landing park into a usage error instead of the pinned `needs-operator` refusal.
- Usage text updates ride the same tasks: Task 1 extends the `lean-check` docstring line, Task 2 the land_squash usage block, and both tasks update their `scripts/OUTCOME_CONTRACT.md` rows in the same change.
- An ack that is present but not applied (stale, mismatched, over-bound, or malformed) keeps today's generic refusal message with no added hint; basis: the Outcome pins unchanged refusal messages, and the narrowest input adds no diagnosis surface. Recorded as a deliberate trade-off; revisit only if acked lanes re-park on it.

Decision points requiring a grill: flag and file shape: mirror the memory guard flag plus operator-owned JSON ack file, source `scripts/py_guard.sh:38`, operator answer Option 1, 2026-12-07, Task 1 design; binding identity: bind by the repository root of record joined with the plan path plus per-entry line ceiling, never by diff digest, because `land_squash.sh` rebases before lean-check so head shas move, 2026-12-07, Task 1; ack-key root: the gate resolves the repository's stable common root from the repository it inspects, never the handed worktree or temporary path, r2 finding F1, 2026-12-07, Task 1; consumption-line shape: the pinned `lean-check: ack consumed:` prefixed form, so the landing filter forwards it, r2 finding F2, 2026-12-07, Tasks 1 and 2; hard ceiling: fixed ceiling of 10 even with a valid ack, mirroring `scripts/py_guard.sh:40`, 2026-12-07, Task 1; measure scope: the ack consumes only the net-growth measure, the surfaces and new-file measures stay unconditional, r1 finding F1, 2026-12-07, Task 1 witnesses; missing ack file: the flag with no file at the resolved path reads as no qualifying entry, not a tool error, r2 finding F4, 2026-12-07, Task 1; passthrough reachability: `land_squash.sh` gains an opt-in flag forwarded to lean-check because the witnessed refusal fires inside its `lean_check()` function, 2026-12-07, Task 2.

## Standing constraints

- Follow `projects/.ai-playbook/python_guidelines.md` for the Task 1 Python code and tests.
- The ack file is operator-owned: no task writes, moves, or prunes it; tests use the environment override only.

## Evaluation Criteria

**Quality dimensions:**

- correctness: the ack path passes only a flag-backed, matching, in-bounds approval that leaves no other measure standing; every other shape refuses with today's message; verified by the new cases in `scripts/test_cause_check.py`.
- safety: the gate never writes the ack file; a malformed file refuses fail-closed; the surfaces and new-file guards never yield to an ack.
- maintainability: the mirror of the memory guard pattern stays inside the existing lean-check code with a small module-level bound-lookup helper; no new module.
- observability: a consumed ack prints the pinned consumption line, only when the gate passes, and the landing forwards it.

**Done when:**

- `scripts/test_cause_check.py` passes with the new ack cases, and the functional probe with an environment-overridden ack file exits 0 for a qualifying diff and exits 1 with the unchanged message without the flag.

**Ship when:**

- Nothing beyond Done when: both surfaces are repository-local landing machinery with no deploy or external release condition.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/cause_check.py` (Task 1)
- `scripts/land_squash.sh` (Task 2)
- `scripts/OUTCOME_CONTRACT.md` (Task 1, Task 2)

**Tests:**
- `scripts/test_cause_check.py` (Task 1)
- `scripts/test_land_squash.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/py_guard.sh`; reason: read-only reference for the mirrored pattern, no change planned.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_cause_check.py scripts/test_land_squash.py -q
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
```

### Task 1: lean-check operator ack input in cause_check.py

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/cause_check.py`
- `scripts/test_cause_check.py`
- `scripts/OUTCOME_CONTRACT.md`

Primary class anchors:
- `lean_check` in `scripts/cause_check.py`
- `cmd_lean_check` in `scripts/cause_check.py`

- [x] `lean_check` accepts `--operator-ack` on the `lean-check` subcommand: given a lean plan whose diff carries net +2 non-test harness lines, an ack entry keyed by the repository root of record joined with the plan path with `max_net_lines` at or above 2, and the flag set, expects exit 0, the pinned consumption line, and no fail measure [class: IMPLEMENTATION_REQUIRED]
- [x] Repository root of record: the ack lookup resolves the repository's stable common root from the repository it inspects: given an ack keyed by the primary checkout's joined path and a lookup whose `--repo` is a branch worktree of that repository, expects the match to apply; the same holds when `--repo` is a temporary worktree path [class: IMPLEMENTATION_REQUIRED]
- [x] Measure scope pinned: the ack consumes only the `net non-test harness lines +N` measure: given an ack that applies and a diff that also touches a harness path outside the plan surfaces, expects exit 1 with the surfaces measure, no net measure, and no consumption line [class: IMPLEMENTATION_REQUIRED]
- [x] Default refusal preserved: given the same diff without the flag, or without a matching entry, or with the flag set and no ack file at the resolved path, or with a malformed ack file, or with net above `max_net_lines`, or with net above the hard ceiling, expects today's message `net non-test harness lines +N` and exit 1 unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Non-qualifying plans ignore ack inputs: given net at or below zero, or a plan lean-check skips (not `Resolution: lean` or out of Gate scope), expects today's output and exit code with no ack read [class: IMPLEMENTATION_REQUIRED]
- [x] Entry matching binds to one plan in one repository: given an ack entry keyed by a different plan's joined path, or by the same relative path under another repository root, or by a worktree path, and a net-positive diff for this plan, expects the refusal unchanged; given an ack keyed by the pre-move joined path and the plan renamed in the diff, expects the rename-resolved match to apply [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the new ack cases fail against today's code (fixtures selected at execution from repository evidence) [class: REPOSITORY_TEST]
- [x] Write minimal implementation: parser flags, ack file read through the environment override, common-root resolution from the inspected repository, joined absolute-path entry match with rename resolution, per-entry bound and hard ceiling via a small module-level bound-lookup helper, the pinned consumption line printed only when the gate passes; extend the `lean-check` docstring usage line with `[--operator-ack]` and the ack-file default path plus environment override [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] Functional probe with the environment override: a scratch lean plan with net +1 exits 0 with the flag and a matching entry, and exits 1 with the unchanged message without the flag [class: REPOSITORY_TEST]
- [x] Update the `scripts/OUTCOME_CONTRACT.md` cause_check row: exit 0 gains the ack-consumed shape (the consumption line) beside the skipped shape, and the row records the ack-input failure classification: a malformed or unreadable ack file with the flag set refuses fail-closed as today's net-growth measure, exit 1, not the tool-error exit 3 [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: lean-check consumes an operator ack for approved small net growth`

### Task 2: land_squash.sh operator-ack passthrough

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/land_squash.sh`
- `scripts/test_land_squash.py`
- `scripts/OUTCOME_CONTRACT.md`

Primary class anchors:
- `lean_check` in `scripts/land_squash.sh`

- [x] `land_squash.sh land` accepts an opt-in `--operator-ack` flag: given the flag, expects its lean-check call receives `--operator-ack`; given no flag, expects today's invocation and output unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Acked landing forwards the consumption line: given the flag and a matching entry, expects the landing output to contain the pinned `lean-check: ack consumed:` line; only `lean-check: ...` lines forward, never the contract `OUTCOME:` line, and the forwarding never drops the consumption line [class: IMPLEMENTATION_REQUIRED]
- [x] Usage text names the flag and the operator-owned ack file it requires [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect RED: the passthrough cases fail against today's script (fixtures in `scripts/test_land_squash.py`, which owns land_squash coverage today) [class: REPOSITORY_TEST]
- [x] Write minimal implementation: flag parse, forward to the lean-check call, forward `lean-check: ...` lines on the passing path, usage line [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] Update the `scripts/OUTCOME_CONTRACT.md` land_squash row: the usage line names `--operator-ack` [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: land_squash forwards operator ack to lean-check`

## Disposition of migrated backlog items

- `docs/history/backlog/2026-12-06-lean-check-no-operator-ack-surface.md`: deleted in this archive commit (2026-12-08); implemented and witnessed by this archived plan.

## Disposition of question file

Resolution: operator. Operator answer: "1" (Option 1: add an operator-controlled approval input), recorded 2026-12-07 in `docs/history/questions/answered/2026-12-07-lean-check-growth-approval.md`. Deciding commit: `f33773661` (file disposed to `answered/` in `24c21616a`). Both former `for:` entries (the deleted backlog origin `docs/history/backlog/2026-12-06-lean-check-no-operator-ack-surface.md` and this archived plan) are removed in this archive commit, leaving `for: []`; the answered question file stays in `docs/history/questions/answered/` as the standing machinery-admission witness.
