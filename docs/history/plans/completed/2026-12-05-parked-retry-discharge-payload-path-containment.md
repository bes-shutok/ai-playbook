# Plan: parked-retry discharge payload path containment

Backlog origin: docs/history/backlog/2026-12-05-parked-retry-discharge-payload-path-containment.md
Driving force: code-quality
Surface: scripts/maintenance_fire_outcomes.py, scripts/test_maintenance_fire_outcomes.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: scripts/maintenance_fire_outcomes.py:3618
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-parked-retry-discharge-payload-path-containment-r*.md (the highest rN is authoritative, including any residual-findings list; `parked-retry-discharge-payload-path-containment` is the plan file name without its date prefix, in lowercase).
Execution budget: 1.5h total, largest task 0.75h
Executed: yes (9ca0920e511eb466315b7dad16455b33cfbbe675)

## Terms

- Discharge: the in-session claim that consumes a parked retry's paired payload and records the claim. It has two legs: the claim leg checks the payload pair, and the finalize leg deletes the payload file after the state edit survives.
- Payload root: the directory the discharge resolves the marker's relative payload token against.
- Payload token: the marker's `payload_path` string, read from a state note.
- Pair check: the existence test the claim leg runs on the payload file before claiming.
- Containment guard: the one helper that resolves a payload token against the resolved payload root and returns nothing when the result is outside that root.
- Marker scanner: the nested function in each discharge leg that finds the one retry marker for a key in the state notes.

## Why

The discharge builds the payload path with a plain root join and checks only that the file exists. An absolute token discards the root and a parent-relative token climbs out of it, so a stale or hand-edited marker makes the finalize leg delete a file outside the payload root.

## Gist & Examples

TLDR: one containment guard sits at both payload joins of the discharge so an out-of-root token is refused before any existence check or delete, paid for by merging the two duplicate marker scanners (driving force: code-quality).

Before (today): a parked marker carries `payload_path` equal to an absolute path such as `/some/dir/outside.md`, or `../outside.md`. The claim leg joins it to the payload root, the file exists, the pair check passes, the discharge is recorded as claimed, and the finalize leg later deletes `outside.md`. Probe on a scratch copy: the outside file is gone and no error is reported.

After (this plan): the claim leg resolves the token against the resolved payload root through the containment guard. The guard returns nothing for both shapes, so the claim leg returns the existing unknown result with reason `payload-pair-missing` and writes nothing. The finalize leg uses the same guard, so a marker edited after the claim cannot make it delete an outside file either. Relative tokens inside the root behave exactly as before.

Edge cases:
- A token that resolves to the root itself is contained by the guard but is a directory, so the existing file test still refuses it.
- A symlink inside the root that points outside resolves outside and is refused; no extra symlink logic is added.
- A token whose resolution raises (a NUL byte, a symlink loop, an OS error) is refused like an out-of-root token: the helper catches `OSError` and `ValueError` around the resolve and returns nothing, so neither leg raises where today's existence test would have returned false.
- The helper returns the resolved path, and the legs use it; this is intended, so an in-root token with `..` or a symlinked root still passes.
- A call with no payload root keeps skipping the payload check and the delete, as today.
- The two marker scanners differ only in the reason they return when no marker exists (`parked-marker-absent` in the claim leg, `retry-marker-absent` in the finalize leg); the merged helper takes that reason as an argument, so both reasons stay byte-identical.
- The discharge tests, the state verifier, and the survey-arms parked-discharge bullet are not touched.

## Outcome

A parked-retry discharge can only read and delete files that sit under its payload root.

- An absolute or parent-relative payload token is refused with `payload-pair-missing` before the discharge is claimed.
- The finalize leg never deletes a file outside the payload root, even when the marker changed after the claim.
- The code now matches what the module docstring and the survey-arms prose already promise about the paired payload.
- The harness file ends with fewer non-test lines than it started with.

Gate delta: none (no refusal class, hard gate, fence, protocol layer, schema field, or dispatch-pausing condition is added; the guard reuses the existing `payload-pair-missing` arm and the finalize leg gains a silent skip, not a refusal).

## Assumptions

- assume the discharge has two payload joins, not one; basis: the claim leg joins at the pair check (line 3618 at base 1a299a4e7) and the finalize leg joins again before the unlink (line 3784). The entry's "single join" wording is rewritten: one helper serves both joins, because the delete is the harmful leg and a marker can change between the legs.
- assume path resolution alone covers both witnessed shapes; basis: a probe of `Path` join semantics showed `root / "/etc/hosts"` is `/etc/hosts` and `root / "../o"` keeps the `..`; resolving then testing `is_relative_to(root)` rejects both. No separate absolute-token branch is needed.
- assume reusing the `payload-pair-missing` reason is enough; basis: the entry's design input allows it, the existing missing-pair test pins that reason, and a new reason would add a refusal class for no witnessed need.
- assume the scanner merge keeps behavior; basis: a prototype on a scratch copy of the harness and its test file (base 1a299a4e7) passed all 180 tests in the owning test file, and its two new pins failed on the unmodified harness. The prototype's net non-test change was minus 2 lines (37 added, 39 deleted by `git diff --numstat`, including the guard's error catch); the pins also fail when only the finalize guard is removed, so each guard site is witnessed.
- assume the origin-keyed naming scheme and write-time validation stay out of scope; basis: the entry's rejected alternatives record why (coupling to the writer's naming scheme; leaves recorded and hand-edited markers unguarded).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: an out-of-root token is refused on the claim leg and skipped on the finalize leg; an in-root token behaves as before.
- minimality: one helper, one merged scanner, two guard pin tests plus the reason pins that witness the merge, no new reason string, no new parameter on the public functions.
- verifiability: each pin fails on today's harness and passes after the guard; the net-line gate fires if the tightening is skipped.

**Done when:**
- Both pin tests (absolute token, parent-relative token) fail on the unmodified harness and pass after Task 2.
- The whole owning test file passes after each task, and the reason pins of Task 1 pass before and after the merge.
- The net non-test line change of `scripts/maintenance_fire_outcomes.py` against base 1a299a4e7 is zero or below.
- Neither payload join builds its path with a plain root join any more.
- The discharge tests, the state verifier, and the survey-arms parked-discharge bullet are unchanged.

**Ship when:**
- nothing; all criteria are repository-verifiable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/maintenance_fire_outcomes.py` (Task 1, Task 2). Partially in scope: only `claim_parked_retry_discharge`, `finalize_parked_retry_discharge`, and the new module-level helpers placed directly above them. All other functions in this file are frozen; reject any review finding that touches them.

**Tests:**
- `scripts/test_maintenance_fire_outcomes.py` (Task 1, Task 2). Only the new reason pins (Task 1) and the new guard pins (Task 2) are in scope; existing tests are frozen.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- The state verifier and the survey-arms parked-discharge bullet; reason: the prompt keeps them as they are, the prose already says the exact paired payload is validated before use.
- The marker writer and the origin-keyed payload naming; reason: rejected alternatives in the entry.
- Other functions that read or write `payload_path` tokens; reason: not witnessed as reaching a delete.

## Validation Commands

Pinned-command authoring outcomes, recorded 2026-12-05 against base 1a299a4e7 on a scratch prototype of both tasks: the presence pins and the nested-scanner sweep fail on the unmodified harness and pass on the prototype; the net-line gate reads zero on the unmodified harness and minus 2 on the prototype (it fires only on growth); the two new pin tests fail on the unmodified harness (2 failed) and the whole owning test file passes on the prototype (180 passed, venv `~/.agents/venvs/ai-playbook-test`).

```bash
REPO="$(git rev-parse --show-toplevel)"
fail() { echo "FAIL: $1" >&2; exit 1; }
PYV="$HOME/.agents/venvs/ai-playbook-test/bin/python"
SRC="scripts/maintenance_fire_outcomes.py"

# Task 2 presence pins: the helper exists and no payload join is a plain root join any more (three-way sweep).
grep -F -q "def _contained_payload(" "$REPO/$SRC" || fail "containment guard missing"
rc=0; grep -F -q "Path(payload_root) / payload_path" "$REPO/$SRC" || rc=$?
[ "$rc" -ge 2 ] && fail "tool error sweeping plain joins"
[ "$rc" -eq 0 ] && fail "plain root join still present"

# Task 1 pins: one module-level marker scanner exists and no nested scanner remains (three-way sweep).
grep -E -q "^def _find_marker\(" "$REPO/$SRC" || fail "merged marker scanner missing at module level"
rc=0; grep -E -q "^ +def _find_(armed|marker)\(" "$REPO/$SRC" || rc=$?
[ "$rc" -ge 2 ] && fail "tool error sweeping nested scanners"
[ "$rc" -eq 0 ] && fail "nested marker scanner still present"

# Net non-test line gate against base 1a299a4e7 (added minus deleted must be <= 0).
net="$(cd "$REPO" && git diff --numstat 1a299a4e7 -- "$SRC" | awk '{a+=$1; d+=$2} END {print a-d+0}')" || fail "tool error measuring net lines"
[ "$net" -le 0 ] || fail "net non-test lines grew by $net"

# Owning test file (focused; includes both pins and every discharge test).
( cd "$REPO/scripts" && "$PYV" -m pytest -q test_maintenance_fire_outcomes.py ) || fail "owning test file failed"

# Text-policy and structural gates.
( cd "$REPO" && bash scripts/check-no-em-dash.sh touched ) || fail "em dash in touched files"
( cd "$REPO" && bash scripts/scan-public-hygiene.sh ) || fail "public hygiene scan failed"
( cd "$REPO" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-05-parked-retry-discharge-payload-path-containment.md ) || fail "pre-round readiness failed"
```

### Task 1: Merge the two marker scanners into one helper

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/maintenance_fire_outcomes.py`
- `scripts/test_maintenance_fire_outcomes.py`

Primary class anchors:
- `claim_parked_retry_discharge` in `scripts/maintenance_fire_outcomes.py`
- `finalize_parked_retry_discharge` in `scripts/maintenance_fire_outcomes.py`

- [x] Add reason pins before the edit, GREEN on today's harness: one test per leg for the no-marker reason and one per leg for the duplicate-marker reason (four assertions on the exact reason strings the merge keeps: `parked-marker-absent`, `retry-marker-absent`, `duplicate-retry-marker`). [class: REPOSITORY_TEST]
- [x] Replace the nested marker scanner in each discharge leg with one module-level helper that takes the state, the key, and the reason to return when no marker exists, and returns the entry, the marker, and the error. The claim leg passes `parked-marker-absent`; the finalize leg passes `retry-marker-absent`. Two or more matches still return `duplicate-retry-marker`. [class: IMPLEMENTATION_REQUIRED]
- [x] Behavior witness: given a state with no marker for the key, expects the claim leg to return unknown with `parked-marker-absent` and the finalize leg to return unknown with `retry-marker-absent`; given two notes matching one key, expects both legs to return unknown with `duplicate-retry-marker`; given one matching marker, expects both legs to behave as before. [class: REPOSITORY_TEST]
- [x] Run the owning test file → expect GREEN before and after the edit (behavior-preserving; no RED step); a swapped or constant reason string, or duplicate detection dropped in one leg, turns a reason pin RED. [class: REPOSITORY_TEST]
- [x] Commit: `scripts: merge the duplicate parked-retry marker scanners`

### Task 2: Contain the payload token at both joins

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/maintenance_fire_outcomes.py`
- `scripts/test_maintenance_fire_outcomes.py`

Primary class anchors:
- `claim_parked_retry_discharge` in `scripts/maintenance_fire_outcomes.py`
- `finalize_parked_retry_discharge` in `scripts/maintenance_fire_outcomes.py`

- [x] Add one pin test for an absolute token and one for a parent-relative token. Each builds a payload root that is a subdirectory, a real file outside it in a sibling directory whose name starts with the root's name, and a marker whose token points at that file. The claim half writes a parked marker and asserts the unknown `payload-pair-missing` result. The finalize half writes a separate state directly with an armed marker carrying the same token, asserts the finalize result status is `finalized` (a held result would pass vacuously), and asserts the outside file still exists with its bytes. A positive control in the same tests: a nested in-root token (`sub/pair.md`) is still claimed and its file removed on finalize. [class: REPOSITORY_TEST]
- [x] Safety witness: given a parked marker whose token is absolute or climbs out of the payload root and names an existing outside file, expects the claim leg to return unknown with `payload-pair-missing` and no state write; given an armed marker with such a token, expects the finalize leg to leave the outside file in place. [class: REPOSITORY_TEST]
- [x] Run → expect RED: both pins fail on today's harness. [class: REPOSITORY_TEST]
- [x] Add one module-level helper that resolves the payload root, resolves the token against it, and returns the path only when it is relative to the root, else nothing. Use it in the claim leg before the existence test (nothing or a missing file returns the existing `payload-pair-missing` arm) and in the finalize leg before the unlink (nothing skips the delete). The helper catches `OSError` and `ValueError` around the resolve and returns nothing. Drop the claim leg's dead `payload_file = None` line. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the whole owning test file passes; confirm the net-line gate holds (zero or below); if the guard and Task 1 do not reach zero, pay the remainder with further tightening inside the two frozen-boundary functions only. [class: REPOSITORY_TEST]
- [x] Commit: `scripts: contain the parked-retry payload token to the payload root`
