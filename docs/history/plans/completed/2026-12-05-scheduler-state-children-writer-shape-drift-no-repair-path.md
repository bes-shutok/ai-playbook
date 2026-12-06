# Plan: Repair scheduler-state child writer shape drift

Backlog origin: docs/history/backlog/2026-12-05-scheduler-state-children-writer-shape-drift-no-repair-path.md
Driving force: code-quality
Surface: agents/skills/maintenance/state-file.md, agents/skills/maintenance/scheduling.md, agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/template-execution.md, .ai-playbook/scheduler-state.json
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-05-scheduler-state-children-repair-admission.md
Operator decision (widen + round extend): docs/history/questions/answered/2026-12-06-scheduler-state-repair-widen-round-extend.md
Plan review record: the review series .ai-playbook/reviews/2026-12-05-plan-review-scheduler-state-children-writer-shape-drift-no-repair-path-r*.md
Execution budget: 3h total, largest task 1h
Executed: yes

## Terms

- **Child entry**: one `children[]` object that records one maintenance run.
- **Completed entry**: one of the operator-approved in-session entries with a documented current or legacy in-session target marker, null `automation_id`, a recorded terminal outcome (`done:` for the original six author entries; `done:` or `succeeded` for the widened five), and one allowlisted missing-key shape. A `progress` outcome without certification completion evidence is live; any progress row is outside this repair scope.
- **Required schema**: the 15 keys in the `state-file.md` example that the verifier requires.
- **Strict verifier**: the read-only `scripts/scheduler_state_verify.py` check that requires the full child-entry shape.
- **Repair permission**: one bounded scheduler-turn mode that fills safe missing keys on a completed entry.
- **Safe missing field**: an absent key whose value follows the documented schema default or direct recorded evidence.
- **Read-only preview**: a report of eligible entries and proposed values with no state write.
- **Targeted state edit**: a state change limited to selected fields on selected entries while preserving all other state.
- **Primary runtime state**: the gitignored `.ai-playbook/scheduler-state.json` file in the primary checkout.
- **Scheduler-state lock**: the `scheduler_state_write_lock` context manager that protects a state reread and replacement.
- **True catch**: a malformed record reported by the existing verifier.
- **T1**: a surface has at least three related backlog items or plans in the last 60 days.
- **T2**: the harness built the failing behavior and the fix adds machinery.
- **T3**: the selected fix stops above the deepest link in the cause chain.
- **T4**: fixing the cause needs work outside this item's scope.

## Why

The strict scheduler-state check stays red. A sanitized primary-state census found 21 child entries, 7 with missing keys: the six approved in-session author entries plus one pending execution entry outside scope. The 21-entry array also exceeds the verifier's cap of 20. The approved repair must wait until preflight clears those out-of-scope findings. This plan points the writers to the schema and preserves the strict checker while binding any repair to the operator-approved entries.

## Gist & Examples

TLDR: Point child writers to one schema and repair only the operator-approved entries after the strict preflight clears.

**Before:** the three append surfaces do not point writers to the full 15-key schema; six approved completed entries are malformed; one pending entry is malformed outside scope; and the state array is over its 20-entry cap.

**After:** each appender points to the one schema example. If preflight shows 20 or fewer entries and no verifier finding outside the approved scope, the bounded repair fills only approved absent values and the strict verifier passes; otherwise the state remains untouched and the plan stays open.

**Edge cases:** approved entries may change or age out before execution (an absent approved digest is already resolved, never an abort); new or changed rows never join the repair set. The repair binds to privacy-safe identity digests and exact missing-key shapes. An over-cap array or malformed out-of-scope row triggers a sanitized no-write hold until existing maintenance resolves it.

## Outcome

A maintenance turn can write complete child entries and restore the primary state file to a passing strict check without rewriting completed outcomes, when the read-only preflight confirms no over-cap or out-of-scope malformed row remains.

- Scheduled, idle, in-session, fallback, and successor child writers point to the same 15-key schema example.
- A bounded repair can fill safe missing keys on the operator-approved completed entries from documented defaults or direct evidence, after the no-write preflight clears.
- The verifier remains strict and read-only, so malformed or ambiguous state still produces findings.

**Outcome trace:**
- Writer references are produced at the scheduler, fallback, and successor append instructions in `scheduling.md` (`### Step 5: scheduling`), `zcode-dispatch-ladder.md` (`## Child dispatch ladder`), and `template-execution.md` (`## Execution child (execute-plan skill)`). Each validation check requires the marker and existing append instruction in the same paragraph.
- The repair permission is produced in `state-file.md` (`## State file`), and its one-run state effect is `.ai-playbook/scheduler-state.json`. The same unchanged verifier supplies the read-only preflight hold and the final pass check; the validation block also em-dash-scans the runtime JSON.
- The strict result is produced by `scripts/scheduler_state_verify.py`; its scoped verification pin is the final `OUTCOME: pass` line.

Follow-up disposition: the run executing this plan owns the read-only preflight and hold. If `children[]` exceeds 20 entries or the strict verifier reports a finding outside the approved scope, make no state write, report sanitized counts, row kind/status, identity digest when available, and missing keys, and keep this plan and backlog origin open. Resume only after normal existing maintenance leaves at most 20 entries and no out-of-scope finding; if broader repair is needed, obtain a separate operator decision. Close only when every operator-approved identity is repaired or already absent and the unchanged strict verifier returns `OUTCOME: pass` with no unrelated state change.

Gate delta: add one scheduler-turn permission to fill only absent safe fields on the operator-approved fingerprinted completed entries, witnessed by the answered 2026-12-05 approval question after a true catch and widened by the answered 2026-12-06 approval question when the approved set aged out and five drifted completed entries replaced it; begin with the existing strict verifier as a read-only preflight and preview, and make no state write on an over-cap array or malformed out-of-scope row; expected catch frequency is rare, limited to the approved malformed entries; false-positive cost is an incorrect derived state value affecting adjudication, contained by exact identity, in-session shape, and missing-key matches; review and sunset date is 2027-03-05, with removal if no further true catch or explicit operator renewal supports retention; replace partial child-shape and repeated lock-protocol prose in the same files to pay for operative-text growth; add no validator, script, schema field, or writer class; remove no machinery; keep the verifier strict and read-only.

## Assumptions

- The `state-file.md` example remains the one required-schema source; each writer points to it instead of copying the keys.
- The existing lock and targeted-edit pattern is sufficient; `scheduler_state_write_lock` and `_targeted_state_edit` already provide a locked reread, fresh-byte recheck, and atomic replacement path.
- Only the operator-approved identities listed by privacy-safe digest below are in scope (the original six plus the widened five). Re-derive each digest from live primary state during execution, never from a transcript. Require the approved kind and terminal outcome per set member, a documented current `(in-session)` or legacy `(authoring, in-session)` target marker, `automation_id: null`, schema-valid identity members, and the exact missing-key shape listed beside the digest. A `progress` entry without certification evidence is live; even with completion evidence, it is outside the approved-set authorization. A scheduled author or execute row or non-null `automation_id` is ineligible. The preview reports identity fields, outcome class, missing keys, and proposed values, never raw outcome text. Existing outcomes, other values, array order, array length, top-level fields, and `note` stay unchanged.

**Approved repair identities (privacy-safe):** Each SHA-256 is computed from the UTF-8 encoding of compact JSON with sorted keys for the exact identity object `{kind, target, created_at, outcome, automation_id}`. Re-derive the digest from the primary state and display only the digest and missing-key shape; never print raw outcome text.

| Missing keys | Identity SHA-256 |
| --- | --- |
| `requested_at`, `fire_at`, `outcome_checked_at`, `progress_mark`, `resume_count`, `outcome_reason` | `12fa78c89820b6a7dd29e355f924e29df48e41ef5f4e8f8f98a4b261f2273948` |
| `requested_at`, `fire_at`, `outcome_checked_at`, `progress_mark`, `resume_count`, `outcome_reason` | `3c3ee30a21a084e940b424f423368009e695bccf706628f7ca04444a0f226d36` |
| `requested_at`, `fire_at`, `outcome_checked_at`, `progress_mark`, `resume_count`, `outcome_reason` | `3d6d734442c99c7049091c1b10f41683be289e6f4f0a7ac21e507a7672ec0272` |
| `requested_at`, `fire_at`, `outcome_checked_at`, `progress_mark`, `resume_count`, `outcome_reason` | `8c03cbba768e7ad6989401902c1813136dc76adc54c6152fc7753877cf4b777e` |
| `requested_at`, `fire_at`, `outcome_checked_at`, `progress_mark`, `resume_count`, `outcome_reason` | `b6778e234b8e72e4d2b9b059c293a43749ba50aecaa6a462ec21627269ab5735` |
| `outcome_checked_at`, `progress_mark`, `outcome_reason` | `cddc991e378c9ae8e2f300ab96f0bfd21e31cd5b38d927f50b3ee5db4a892021` |
**Widened repair set (operator-approved 2026-12-06):** the answered question `docs/history/questions/answered/2026-12-06-scheduler-state-repair-widen-round-extend.md` approves five more completed in-session entries by the same digest discipline (kinds author or execute, terminal outcomes). Re-derive from live primary state; the same safe-fill rules apply, `worktree` null for in-session markers.

| Missing keys | Identity SHA-256 |
| --- | --- |
| `outcome_checked_at`, `outcome_reason` | `66eb1ff979d210edda5e7387ba9f94e946e5882af7d1c007b105336610e18363` |
| `outcome_checked_at` | `1a370ff482ae58a097255bb92586b2d831bd5bbc045776b185141f816874a612` |
| `outcome_reason` | `6c70d125ab94a4b57748c9062784511bc8012d166a3236ea555e8089d21801d8` |
| `worktree` | `20d9aae39fe7f8ad75a3a7ea2ae9f0049e6894c1490b8c22087af6d42f11d71b` |
| `worktree` | `c844c43bd32762ca0768b26999b454a9d3a2f107830c02d5e868db23104c91e5` |

- Apply null `requested_at` and `fire_at` only after confirming the in-session marker and null `automation_id`; set `outcome_checked_at` and `progress_mark` null only when exact evidence is absent; use `resume_count: 0` only when there is no resume evidence; set `outcome_reason` to an unambiguous recorded reason or the schema's null default.
- The primary runtime state may differ from the plan worktree. Runtime repair and verification use the primary checkout state file; it is never staged or committed.
- The operator approved one narrow repair permission and the strict-checker behavior by answer "1" in `docs/history/questions/answered/2026-12-05-scheduler-state-children-repair-admission.md` on 2026-12-05. The approval covers the writer permission, repair scope, and checker invariant.

Decision points requiring a grill: operator answer "1" in `docs/history/questions/answered/2026-12-05-scheduler-state-children-repair-admission.md` on 2026-12-05 resolves repair permission and strict-checker behavior.

## Standing constraints

- Keep `scripts/scheduler_state_verify.py` unchanged, strict, and read-only.
- Use the existing `scheduler_state_write_lock` and `_targeted_state_edit` path for the write. Reread under lock, recheck candidate identity and missing keys, and apply an atomic replacement.
- Change absent keys only. Never edit `pending` or `in_progress` entries. A `progress` entry without certification evidence is live; any progress entry is outside the approved set. Never change an existing value or outcome, trim or reorder `children[]`, or rewrite unrelated state.
- Use the primary checkout's runtime state only. The gitignored state file is never staged.
- Add no permanent repair script, validator, gate, schema field, or writer class.

## Evaluation Criteria

- **Correctness**: if preflight clears, every allowlisted completed entry has all 15 required keys and the unchanged strict verifier returns `OUTCOME: pass`; otherwise the no-write hold preserves state and keeps the plan open.
- **Data safety**: the write adds only absent safe fields to the operator-approved entries and preserves every existing field, outcome, array order, array length, top-level value, and every out-of-scope, pending, in-progress, or progress entry.
- **Writer durability**: each actual appender points to the single schema example; no second schema copy exists. The scheduler, fallback, and successor checks require the exact pointer sentence in the same paragraph as the actual append instruction.
- **Admission**: the permission cites the answered approval question, starts with a read-only preview, records the rare catch frequency and bounded false-positive cost, and has a 2027-03-05 review and sunset decision.

**Done when:** all three writer surfaces point to the schema; the narrow permission is documented; preflight shows at most 20 children and no finding outside the approved scope; every operator-approved fingerprint is repaired or already absent; the strict verifier passes; and no unrelated state changes occur. A no-write hold is not completion.

**Ship when:** none. This is a local maintenance-state correction with no deployment dependency.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- none changed.

**Documentation:**
- `agents/skills/maintenance/scheduling.md` (Task 1)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 1)
- `agents/skills/maintenance/template-execution.md` (Task 1)
- `agents/skills/maintenance/state-file.md` (Task 2)

**Runtime data:**
- `.ai-playbook/scheduler-state.json` (Task 2; primary checkout only, gitignored, never staged)

**Review-only contracts and tooling:**
- `scripts/scheduler_state_verify.py` (must stay strict and read-only)
- `scripts/scheduler_state_lock.py` (existing lock context)
- `scripts/maintenance_fire_outcomes.py` (existing `_targeted_state_edit` pattern)

**Tests:**
- none added.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-authoring.md`; it consumes an existing entry and does not append one.
- `scripts/scheduler_state_verify.py` behavior changes; the checker must remain strict and unchanged.

## Validation Commands

When Task 2 preflight clears and the doc edits and approved state repair are complete, run this block from the task worktree. Public-hygiene files mode covers the writer documentation. The gitignored runtime state receives the em-dash scan and strict verifier check.

```bash
REPO="$(git rev-parse --show-toplevel)" || { echo "cannot resolve task worktree" >&2; exit 1; }
assert_append_paragraph() {
  file="$1"
  heading="$2"
  anchor="$3"
  marker="$4"
  test -f "$REPO/$file" || { echo "missing writer surface: $file" >&2; return 1; }
  awk -v heading="$heading" -v anchor="$anchor" -v marker="$marker" '
    function heading_level(line, hashes) {
      hashes = line
      sub(/[^#].*$/, "", hashes)
      return length(hashes)
    }
    function inspect_paragraph() {
      if (index(paragraph, anchor) > 0 && index(paragraph, marker) > 0) found = 1
      paragraph = ""
    }
    $0 == heading { active = 1; wanted = heading_level($0); found_heading = 1; next }
    active && /^#+ / && heading_level($0) <= wanted { inspect_paragraph(); active = 0; next }
    active && /^[[:space:]]*$/ { inspect_paragraph(); next }
    active { paragraph = paragraph " " $0 }
    END { if (active) inspect_paragraph(); exit !(found_heading && found) }
  ' "$REPO/$file" || { echo "append instruction and schema pointer must share one paragraph: $file :: $heading" >&2; return 1; }
}
assert_append_paragraph agents/skills/maintenance/scheduling.md \
  '### Step 5: scheduling' \
  "Record the child's automation id, kind, target, and fire time in the state file (Step 6);" \
  'Use the canonical 15-key child-entry example in state-file.md before recording this child.' || exit 1
assert_append_paragraph agents/skills/maintenance/zcode-dispatch-ladder.md \
  '## Child dispatch ladder' \
  'Child dispatch: create the child per the ladder below' \
  'Use the canonical 15-key child-entry example in state-file.md before recording this fallback child.' || exit 1
assert_append_paragraph agents/skills/maintenance/template-execution.md \
  '## Execution child (execute-plan skill)' \
  'On success, record the successor in the state file children[] as kind execute' \
  'Use the canonical 15-key child-entry example in state-file.md before recording this successor child.' || exit 1
assert_append_paragraph agents/skills/maintenance/state-file.md \
  '## State file' \
  'Scheduler turns, whose write modes are' \
  'completed-entry repair mode' || exit 1
WORKTREE_LIST="$(git worktree list --porcelain)" || { echo "cannot list worktrees" >&2; exit 1; }
PRIMARY_ROOT="$(printf '%s\n' "$WORKTREE_LIST" | sed -n 's/^worktree //p' | sed -n '1p')"
test -n "$PRIMARY_ROOT" || { echo "cannot resolve primary checkout" >&2; exit 1; }
test -f "$PRIMARY_ROOT/.ai-playbook/scheduler-state.json" || { echo "primary runtime state is missing" >&2; exit 1; }
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file \
  "$REPO/agents/skills/maintenance/scheduling.md" \
  "$REPO/agents/skills/maintenance/zcode-dispatch-ladder.md" \
  "$REPO/agents/skills/maintenance/template-execution.md" \
  "$REPO/agents/skills/maintenance/state-file.md" \
  "$PRIMARY_ROOT/.ai-playbook/scheduler-state.json" || { echo "em-dash scan failed" >&2; exit 1; }
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files \
  agents/skills/maintenance/scheduling.md \
  agents/skills/maintenance/zcode-dispatch-ladder.md \
  agents/skills/maintenance/template-execution.md \
  agents/skills/maintenance/state-file.md || { echo "writer documentation hygiene scan failed" >&2; exit 1; }
scripts/py_guard.sh python3 "$REPO/scripts/scheduler_state_verify.py" "$PRIMARY_ROOT/.ai-playbook/scheduler-state.json" || { echo "strict scheduler-state verification failed" >&2; exit 1; }
scripts/py_guard.sh python3 "$REPO/scripts/skill_text_budget.py" --check || { echo "skill text budget check failed" >&2; exit 1; }
```

### Task 1: Point child appenders to the canonical schema

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/scheduling.md`
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/template-execution.md`

- [x] Replace the partial or generic child-shape wording at each actual append point with a concise pointer to the 15-key example in `state-file.md`. Put each exact sentence in the same paragraph as its existing append instruction and anchor: `scheduling.md`, anchor `Record the child's automation id, kind, target, and fire time in the state file (Step 6);`, sentence `Use the canonical 15-key child-entry example in state-file.md before recording this child.`; `zcode-dispatch-ladder.md`, anchor `Child dispatch: create the child per the ladder below`, sentence `Use the canonical 15-key child-entry example in state-file.md before recording this fallback child.`; `template-execution.md`, anchor `On success, record the successor in the state file children[] as kind execute`, sentence `Use the canonical 15-key child-entry example in state-file.md before recording this successor child.` Preserve the distinct scheduling, fallback, and successor duties, and delete at least as many operative bytes as the pointer adds in each edited writer file. Do not copy the schema or edit the consumer-only `template-authoring.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a scheduled, idle, in-session, fallback, or post-landing successor append, expects its writer instruction points to the canonical schema before it constructs the child entry. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: point child writers to scheduler state schema` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Document and apply the bounded repair permission

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/state-file.md`
- `.ai-playbook/scheduler-state.json` (primary checkout runtime data; gitignored, never staged)

- [x] In the existing `## State file` section, add a `completed-entry repair mode` to the Scheduler-turn writer class (landed wording cites the plan's allowlist and the questions corpus). The section owns sanctioned writer rules, but its existing in-session write pair covers append, completion, and progress refresh for the current session, not retroactive repair of another session's completed entry. Require the exact operator-approved identity digests and missing-key shapes in the plan's allowlist (the original six plus the widened five of the answered 2026-12-06 question; kinds `author` or `execute`, terminal outcomes), `kind=author` for the original six, a documented current or legacy in-session target marker, null `automation_id`, the recorded terminal outcome, and otherwise schema-valid identity members. A scheduled author or execute entry, non-null ID, changed outcome, or changed missing-key shape is out of scope. Treat `progress` without authoring certification evidence as live; even progress with evidence is outside the approved-set authorization. Add only absent keys whose values follow the schema defaults or direct evidence; do not normalize outcomes, add a writer class, or add a permanent script. [class: IMPLEMENTATION_REQUIRED]
- [x] Specify the values for the confirmed in-session authoring shape: null `requested_at` and `fire_at` only after the target marker and null `automation_id` are verified; null `outcome_checked_at` and `progress_mark` when exact evidence is absent; `resume_count: 0` only when there is no resume evidence; and an evidenced `outcome_reason` or the schema's null default. Preserve every existing outcome. [class: IMPLEMENTATION_REQUIRED]
- [x] Before preview or any state write, run the unchanged strict verifier on the primary state as a read-only preflight. If `children[]` exceeds 20 entries, or any verifier finding (top-level, schema, notes, or children) falls outside the operator-approved repair set's scope, make no state write; report sanitized counts and findings by class, the out-of-scope row kind/status, and missing keys without raw outcomes; keep this plan and its backlog origin open. The run executing this plan owns the hold and rechecks on resume. Resume only after existing maintenance leaves at most 20 entries and no malformed out-of-scope row; if broader repair is needed, obtain a separate operator decision. [class: IMPLEMENTATION_REQUIRED]
- [x] Given an allowlisted completed entry, expects a read-only preview to list its privacy-safe identity digest, `kind`, `target`, `created_at`, `automation_id`, outcome class, exact missing keys, and proposed values before any write; never print raw outcome text. [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: expects exactly the operator-approved completed entries with matching identity digests and missing-key shapes to appear in the preview under their outcome class, preserving each original outcome. Given any `pending` or `in_progress` entry, any `progress` entry, a scheduled author entry, non-null `automation_id`, a missing or schema-invalid identity member, a changed digest or missing-key set, or an ambiguous value, expects the repair skips it without mutation and reports why. [class: IMPLEMENTATION_REQUIRED]
- [x] Re-derive the operator-approved privacy-safe identity digests from the primary state and match each only to its listed missing-key shape; require the documented in-session target marker, the approved kind and terminal outcome per set member, null `automation_id`, and schema-valid identity members. Compare the exact identity and outcome internally under lock, never by array index, while reporting only digest and outcome class. An approved digest absent from the live array is already resolved: it neither blocks the write nor joins the preview. Repair proceeds on every still-present entry whose exact approved digest and missing-key shape match. A changed identity or missing-key shape, the verifier already clean, or a preflight finding outside the approved scope still aborts the write. Preserve each existing outcome verbatim. [class: IMPLEMENTATION_REQUIRED]
- [x] From the preview, use the existing `_targeted_state_edit` path under `scheduler_state_write_lock`; reread and recheck identity and missing keys under lock, then add only those absent values with atomic replacement. Compare the before and after records to confirm all existing values, array order and length, top-level values, and unrelated entries stayed the same. [class: IMPLEMENTATION_REQUIRED]
- [x] Replace duplicate lock-acquisition and reread/replace wording in the Task 6 and Human clear instructions with references to the general locked-write contract in this section. Preserve their unique mutation and timeout semantics; delete at least as many operative bytes as the repair mode adds in `state-file.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the unchanged strict verifier on the primary runtime state and expect `OUTCOME: pass`. [class: REPOSITORY_TEST]
- [x] Commit the tracked contract change only; keep `.ai-playbook/scheduler-state.json` unstaged. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `docs: allow bounded scheduler state repair` [class: IMPLEMENTATION_REQUIRED]

## Residual findings

Round r4 ended `ready=no`; the review cap permits no further round. Operator disposition (2026-12-06, the answered widen + round-extend question): the round cap is extended for one fold re-review (r5), the repair set widens to the five drifted entries, and all three findings fold into the plan text and Task 2 steps above:

- **Repair permission pin:** the validation command searches for `completed-entry repair mode` anywhere in `state-file.md`, so it can pass without confirming the Scheduler-turn writer-class paragraph. **Consequence:** Task 2 may appear validated while no sanctioned repair permission exists.
- **Partial fingerprint aging:** Task 2 aborts every repair when any approved fingerprint is absent, even if other exact allowlisted entries remain malformed. **Consequence:** the verifier can stay red until every remaining candidate ages out.
- **Incomplete preflight hold:** the no-write hold covers an over-cap child array and malformed child rows outside the allowlist, but omits other findings from the strict verifier. **Consequence:** the plan could write approved child repairs while a top-level or notes finding still makes final verification fail, with no stated closure path.
