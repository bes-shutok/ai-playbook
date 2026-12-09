# Plan: Refuse incomplete task records at the scheduler ledger write boundary

Backlog origin: docs/history/backlog/2026-12-07-children-writer-shape-drift-recurred-post-remedy.md
Driving force: automation
Surface: scripts/scheduler_state_lock.py, agents/skills/maintenance/state-file.md, scripts/maintenance_fire_outcomes.py
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-08-children-writer-shape-drift-disposition.md
Plan review record: the review series .ai-playbook/reviews/2026-12-09-plan-review-children-writer-shape-drift-recurred-post-remedy-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.25h total, largest task 0.5h
Executed: yes (a931ed57b1861aa23bfad612e89d90dcbff79a8c)
Language guidelines: projects/.ai-playbook/python_guidelines.md

## Terms

- shared ledger: the untracked scheduler state file every session writes (.ai-playbook/scheduler-state.json).
- task record: one children[] entry.
- write boundary: the `scheduler_state_write_lock` context manager body every sanctioned ledger writer funnels through, ending in the caller's atomic replace.
- refuse: the replacement never reaches the atomic replace, and the state file stays byte-identical.
- park: the writer records its dispatch as parked with the refusal reason instead of writing the task record.
- required keys: the 15 keys named at agents/skills/maintenance/state-file.md line 65 and owned by `CHILDREN_REQUIRED_KEYS` in scripts/scheduler_state_verify.py.
- write-introduced entry: a children entry the write itself adds; baseline-carried entries already in the ledger are never gating input for validation.
- additive member: a task-record key beyond the required 15, such as runtime_id, session_id, or the optional note member.
- strict verifier: scripts/scheduler_state_verify.py, which checks ledger records and stays report-only.
- foreign-claim fence: the rule that bars repairing another session's records; untouched by this plan.

## Why

Every ledger writer composes task records by hand from skill text, and a live session wrote a record missing three required fields hours after the third text remedy landed. The strict verifier flagged the drift and could not act. The operator selected refuse-at-the-boundary with a recorded park, so the loop stops accumulating malformed records.

## Gist & Examples

TLDR: the shared ledger write boundary refuses incomplete task records and writers park with a recorded reason, so the automated loop keeps a trustworthy ledger.

Before: a session appends a children entry missing requested_at, quota_status, and resume_count. The atomic replace lands the malformed record. The verifier prints a report-only finding, and the foreign-claim fence bars repair. The ledger keeps the gap forever.

After: the entries a write introduces are checked inside the write boundary before the atomic replace. An incomplete introduced entry refuses the write, the state file bytes stay unchanged, and a session writer following the field contract records its dispatch as parked with the missing-key reason. Baseline-carried entries, complete writes, additive members, and a note land exactly as before.

## Outcome

No wired script writer and no writer following the current field contract accepts an incomplete write-introduced task record again.

- A write-introduced children entry missing any required key is refused before the atomic replace, and the state file stays byte-identical.
- A session writer following the field contract records its refused dispatch as parked with the missing-key reason, so the unit stays visible and recoverable; the wired script surfaces a classified refusal status instead, so no unit strands silently.
- Baseline-carried entries, complete writes, additive members, and the optional note member behave exactly as today.
- The strict verifier stays report-only, and the foreign-claim fence stays untouched.
- Known remainder: a writer running stale text or a stale module copy can still land an incomplete record; the report-only verifier flags that residual inflow.

Gate delta: one added refusal class (incomplete write-introduced children entries at the shared write boundary) plus two duty sentences in the field contract home; priced by the origin row and the answered operator question, which record the alternatives and why each is impossible or superseded, and the operator's Option 1 answer approves the net growth. Admission metadata: expected catch frequency is each incomplete write attempt by a wired writer; false-positive cost is one refused write that retries after the writer completes its record, bounded by the park disposition; review date 2027-03-08. The strict verifier keeps its report-only behavior and gains nothing. The foreign-claim fence is unchanged. No schema field, standalone script, or second park class is added; the park disposition reuses the existing pending_dispatch park mode. Nothing is removed.

Follow-up disposition: a lead the run's outputs name (a consumer that wants hard indexing of the three fields) routes to backlog capture with a ready-to-dispatch prompt. A rejected candidate is recorded as a rejected disposition with its ruling evidence. Closure never orphans still-viable follow-up work named by the run's own outputs.

## Assumptions

- assume the required-key list single-homes at `CHILDREN_REQUIRED_KEYS` in scripts/scheduler_state_verify.py and the lock module imports it; basis: state-file.md line 65 names the same 15 keys, the verifier owns the strict check, and verify imports neither the lock module nor its callers, so the one-way import adds no cycle.
- assume validation tolerates additive members and the optional note member; basis: state-file.md line 65 declares runtime_id and session_id additive, live entries carry note, and the operator's Option 1 refuses only missing required keys.
- assume validation refuses only dict-shaped write-introduced children entries; basis: live children entries are dicts and the report-only verifier still owns any other shape, so refusing non-dict entries would add an undocumented refusal class beyond Option 1; the baseline-adjudication rule at state-file.md line 23 keeps carried entries out of the gating input.
- assume scripts/maintenance_fire_outcomes.py is the script caller wired in this plan; basis: the origin row names the sanctioned funnel through the write boundary, and r2 source reads verified this script's three children-composing sites (the append helper, the permit-claim mutate, and the parked-retry-discharge composer), while scripts/rearm_on_touch.py composes none (its lock bodies splice parent bookkeeping fields), so it stays covered by the Task 3 duty sentence alone.

Decision points requiring a grill: none remain.

## Standing constraints

- Wrap every Python process, suite, or heredoc in scripts/py_guard.sh per the repository guidelines.
- Suite scope is focused-never-full per .ai-playbook/facts.md; run the named focused suites, never the full inventory.
- Keep plans branch-agnostic: execution branching follows the worktree-first run setup, and this plan names no branch.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every entry prompt test pin has a given/expects witness and a runnable focused check.
- single-homing: the required-key tuple is imported from its verifier home, never duplicated.
- non-regression: complete-write byte semantics, additive-member tolerance, and verifier behavior are unchanged.

**Done when:**
- The focused lock, verify, and writer suites pass with the new refusal pins green.
- A replacement carrying an incomplete task record refuses with the state file byte-identical, and the refusal names the missing keys.
- The skill-text byte-budget gate and the public hygiene scan pass on the touched skill file.

**Ship when:**
- No external or human-owned condition applies; the whole surface is repository-owned.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/scheduler_state_lock.py` (Task 1, Task 2)
- `scripts/maintenance_fire_outcomes.py` (Task 2)
- `agents/skills/maintenance/state-file.md` (Task 3)

**Tests:**
- `scripts/test_scheduler_state_lock.py` (Task 1)
- `scripts/test_maintenance_fire_outcomes.py` (Task 2)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/scheduler_state_verify.py`; reason: the verifier stays report-only and byte-untouched by design, per the operator's Option 1 scope.
- `scripts/rearm_on_touch.py` and `scripts/test_rearm_on_touch.py`; reason: the script composes no children entries (its lock bodies splice parent bookkeeping fields), so it has no meaningful validation witness; it stays covered by the Task 3 duty sentence alone.
- `agents/skills/maintenance/state-file.md` repair-path prose for foreign records; reason: the foreign-claim fence is explicitly out of scope.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_lock.py scripts/test_scheduler_state_verify.py scripts/test_maintenance_fire_outcomes.py -q
python3 scripts/skill_text_budget.py
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: Boundary validation helper with refusal pins

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/scheduler_state_lock.py`
- `scripts/test_scheduler_state_lock.py` (new pins ride the existing suite file)

Primary class anchors:
- `validate_children_required_keys` in `scripts/scheduler_state_lock.py` (new function; validates only the entries the caller's write introduces)
- `StateWriteValidationError` in `scripts/scheduler_state_lock.py` (new exception carrying the refusal reason)
- `CHILDREN_REQUIRED_KEYS` in `scripts/scheduler_state_verify.py` (imported single home of the key list, unchanged)

- [x] `validate_children_required_keys` delivers complete-write passthrough: given write-introduced entries that all carry the 15 required keys plus additive runtime_id, session_id, and note members, expects the call returns normally and the caller's atomic replace lands the bytes unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] `validate_children_required_keys` delivers boundary refusal: given a write-introduced entry missing requested_at, quota_status, and resume_count, expects the call raises `StateWriteValidationError` before any atomic replace, and the state file on disk stays byte-identical to its pre-write bytes [class: IMPLEMENTATION_REQUIRED]
- [x] `validate_children_required_keys` delivers the carried-entry witness: given a replacement whose children carry a pre-existing entry missing requested_at, quota_status, and resume_count plus a complete write-introduced entry, expects the write lands, because the carried entry is baseline drift and never gating input, matching the baseline-adjudication rule at state-file.md line 23 [class: IMPLEMENTATION_REQUIRED]
- [x] `validate_children_required_keys` delivers the park-not-gated witness: given a refused write followed by the writer's park write that introduces no children entry, expects the park write lands normally [class: IMPLEMENTATION_REQUIRED]
- [x] `StateWriteValidationError` delivers the recorded reason: given the refusal above, expects the error names the write-introduced entry's index and every missing key, so the writer can record that reason as its park reason [class: IMPLEMENTATION_REQUIRED]
- [x] Tolerance witness: given a write-introduced entry with extra non-required members or a non-dict write-introduced entry, expects no refusal, because only dict entries missing required keys refuse [class: REPOSITORY_TEST]
- [x] Run → expect RED: the passthrough, refusal, carried-entry, park-not-gated, reason, and tolerance witnesses fail against the unmodified lock module [class: REPOSITORY_TEST]
- [x] Write minimal implementation: import the key tuple from the verifier home, add the exception and the validation function examining only the entries the caller passes as write-introduced, and keep every other lock behavior byte-identical [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `feat: refuse incomplete task records at the ledger write boundary`

### Task 2: Wire the composing script writer to the boundary

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Scope note: `scripts/rearm_on_touch.py` is dropped from this task. It composes no children entries; its lock bodies splice parent bookkeeping fields. A wiring pin on it has no witness that can fail on real behavior. It stays covered by the Task 3 duty sentence alone.

Files:
- `scripts/maintenance_fire_outcomes.py`
- `scripts/test_maintenance_fire_outcomes.py` (new pins ride the existing suite file)

Primary class anchors:
- `validate_children_required_keys` in `scripts/scheduler_state_lock.py` (Task 1's step, called by the composing writer)
- `scheduler_state_write_lock` in `scripts/scheduler_state_lock.py` (the shared context manager whose body the writer extends)

- [x] `maintenance_fire_outcomes` delivers wired validation: given any of the script's three children-composing write paths (the append helper, the permit-claim mutate, and the parked-retry-discharge composer) flowing through the write boundary, expects the writer calls `validate_children_required_keys` on the entries that write introduces before the atomic replace [class: IMPLEMENTATION_REQUIRED]
- [x] `maintenance_fire_outcomes` delivers the classified refusal contract: given a write whose introduced entry is incomplete, expects the script catches `StateWriteValidationError` and returns the existing status-dict shape used for lock failures, with a reason field beginning the stable token `children-shape-refused` followed by the missing keys, so downstream consumers classify the refusal by that reason token instead of a crash [class: IMPLEMENTATION_REQUIRED]
- [x] `maintenance_fire_outcomes` delivers the writer-level carried-entry passthrough witness: given a composing write whose replacement carries a pre-existing incomplete entry unchanged plus a complete write-introduced entry, expects the write lands, because the wiring examines introduced entries only and never the whole carried list [class: REPOSITORY_TEST]
- [x] Writer refusal witness: given a composing write whose introduced entry is incomplete, expects the write refuses, the state file stays byte-identical, and the script surfaces the classified refusal status with the missing-key reason instead of stranding the unit silently [class: REPOSITORY_TEST]
- [x] Run → expect RED: the wiring and classified-refusal witnesses fail while the writer skips validation [class: REPOSITORY_TEST]
- [x] Write minimal implementation: one validation call per composing write path inside the context manager body before the atomic replace, plus the classified catch on the script's failure path [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN [class: REPOSITORY_TEST]
- [x] Commit: `feat: wire the composing script writer to the ledger boundary check`

### Task 3: Field-contract duty sentences and validation arms

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/state-file.md`

Primary class anchors:
- `validate_children_required_keys` in `scripts/scheduler_state_lock.py` (the step the duty sentences order)

- [x] state-file.md delivers the boundary duty: beside the Required child-entry keys line, a duty sentence orders every sanctioned ledger writer to run `validate_children_required_keys` on the entries its write introduces before the atomic replace, with baseline-carried entries never gating the write [class: IMPLEMENTATION_REQUIRED]
- [x] state-file.md delivers the park duty: a duty sentence orders a session writer whose write refused to record its dispatch as parked with the recorded reason, reusing the existing pending_dispatch park mode, and states the park write itself never carries a malformed task record [class: IMPLEMENTATION_REQUIRED]
- [x] state-file.md delivers the untouched-surfaces sentence: one line states the strict verifier stays report-only and the foreign-claim fence is untouched [class: IMPLEMENTATION_REQUIRED]
- [x] Run the skill-text byte-budget gate on the changed skill file → expect pass within the cap, deleting equivalent bytes in the same change on any breach [class: REPOSITORY_TEST]
- [x] Run the public hygiene scan → expect exit 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs: order boundary validation and park disposition in the field contract`
