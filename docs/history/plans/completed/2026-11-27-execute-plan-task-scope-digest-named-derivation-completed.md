# Plan: Name the task-scope digest derivation and move receipts to the boundary records

Design input: docs/history/prompts/plan/2026-11-27-execute-plan-task-scope-digest-named-derivation.md (this landing prunes it)

Backlog origin: docs/history/backlog/2026-11-24-execute-plan-task-scope-digest-helper-dangling.md
Driving force: code-quality
Surface: agents/skills/execute-plan/implementation-loop.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-27-plan-review-execute-plan-task-scope-digest-named-derivation-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (e816ebf2684a3d5d505e9408531839c8ac59115c)

## Terms

- Implementation loop: `agents/skills/execute-plan/implementation-loop.md`, the module whose Phase 1 steps govern each task's implement, tick, and boundary sequence.
- Span helper: `scripts/plan_task_span.py`, whose `--spans-only` mode prints one `task-span:` line carrying a task span's byte offsets and sha256 digest.
- Task span: the exact bytes from a `### Task N:` heading through the line before the next heading, hashed raw by the span helper.
- Launch digest: the task-scope sha256 the pre-prompt scope record derives with the span helper and records in the session manifest before dispatch.
- Receipt: the fresh verification output (command plus head) that proves a verification checkbox's claim.
- Boundary records: the durable run records the receipts live in: the implement log's commands and head, and the `task_boundary:` manifest row.
- Preserve-task mode: the parent's plan-edit mode that touches only the selected task's clauses.
- Skill-gate: the plan-file edit gate whose marker recipe the parent follows on every plan write.
- Lesson 486: `docs/maintenance/development_lessons.md` number 486, the completion-pass rule that checkbox receipts live in run records, not beside the tick.
- Corpus contract suites: `scripts/test_harness_policy_contract.py` and `scripts/test_quota_wall_doctrine.py`, which inventory the implementation loop file for whole-text absence sweeps.
- Task-scope digest: the raw sha256 of one task's span bytes; its value at launch is recorded as the launch digest, and the boundary re-derivation must equal it.
- Pre-prompt scope record: the Step 1.2 session-manifest record taken before dispatch, holding the plan digest, the task's `Files:` paths, and the launch digest.
- Light boundary: the Step 1.4 per-task boundary whose gate the digest equality precedes.
- Plan-directory shape: the plan storage shape of a charter file plus one task file per task, which supersedes the single-file span helper.

## Why

Step 1.3 of the implementation loop still cites a task-scope digest helper that a 2026-11-22 simplification deleted, and its receipt sentence orders plan-text receipts beside the tick that any raw-bytes digest then rejects. Every execution run that reaches the boundary improvises a mechanical equivalent or re-hashes a receipts-stripped, tick-normalized copy, as the 2026-11-25 and 2026-11-27 witnesses record. The shipped span helper already provides the derivation and lesson 486 already names the receipt homes; naming both removes the improvisation without adding anything.

## Gist & Examples

TLDR: The implementation loop's digest and receipt sentences name the shipped span helper and the boundary's durable records, so the launch-digest equality check runs on raw bytes with no per-run normalization, for code-quality.

**Before (today):** An executor reaching Step 1.3 reads "recomputes its task-scope digest with the helper", but no such helper ships (commit e7abdec40 deleted it without sweeping the citation). The same step's receipt sentence orders receipts "(command plus head) beside the tick", and the shipped span helper hashes raw span bytes, so a tick plus a receipt suffix breaks the launch-digest equality and the run normalizes by hand (the 2026-11-27 witness re-hashed a receipts-stripped, untick-normalized copy).

**After (this plan):** The Step 1.2 sentences name `scripts/plan_task_span.py --spans-only` as the derivation of record: the pre-prompt scope record derives and records the task's launch digest with it, and the forward reference names it as the re-derivation target. Step 1.3 recomputes the digest with the same helper before it changes any checkbox, requires equality with the recorded launch digest (mismatch still stops without accepting the task), and its receipt sentence sends receipts to the boundary's durable records, never into the plan text. On the probe plan the pre-tick raw span digest is stable across the launch-to-verification window, while a tick flip alone changes the digest and a receipt suffix additionally moves the span end (probe on this plan's Task 1 span, 2026-11-27), so the pre-tick order is the only order in which raw equality is attainable without normalization.

**Edge cases:**

- A worker that genuinely edited plan bytes still fails the equality check and stops: the check fires before the tick instead of after, and the mismatch stop is unchanged.
- A run that resumes mid-task recovers its plan through the existing recovery contract (the manifest's recorded launch digest and run base); this plan changes no recovery wording.
- The span helper refuses plan-directory operands by design; the plan-directory shape supersedes both the helper and this derivation sentence when its own plan lands.

## Outcome

The implementation loop's Step 1.2 and Step 1.3 digest and receipt instructions are executable as written: an executor names a shipped helper for the digest, records receipts outside the plan, and the equality check passes on raw bytes with no improvisation.

- The dangling helper citation is gone, and the named derivation ships and is probed green in Validation Commands.
- Receipts live in the implement log and the `task_boundary:` manifest row, matching lesson 486's convention of record; plan text carries no receipt suffixes.
- No machinery is added or removed: no gate, validator, receipt format, or file change; the mismatch stop, preserve-task mode, and the skill-gate plan-edit gate are untouched.

Gate delta: none; no refusal class, hard gate, fence, protocol layer, schema field, or dispatch-pausing condition changes; the existing mismatch stop keeps its trigger population (any byte change inside the task span that is not the parent's own later tick edits) and moves its check before those tick edits; net non-test harness lines on the surface are zero or less.

Follow-up disposition: this plan leaves no follow-up candidates. The span helper's docstring declares the plan-directory shape its supersessor; a future directory-shape plan retires the helper and this derivation sentence with it, which is that plan's work, not a residual of this one.

## Assumptions

- Assume the equality check runs before the parent's tick edits and covers only the launch-to-verification window: basis, the span helper hashes raw span bytes and the probe shows a tick flip alone changes the task-span digest while a receipt suffix additionally moves the span end (probe on this plan's Task 1 span, 2026-11-27), so post-tick raw equality is unattainable without normalization, and the parent owns all plan edits (orchestrator responsibility 6), so the window's only possible drift is the worker's.
- Assume the pre-tick order is the simplest design that delivers the resolution: keeping the post-tick recompute would require a documented tick-normalization recipe (per-run normalization, the improvisation this plan removes) or a marker-normalizing helper (new machinery with no admission witness); the pre-tick order delivers the same drift protection (any non-tick byte change inside the span fails equality) with neither; basis: the probe above and the origin row's 2026-11-27 witness.
- Assume naming the interim helper is deliberate: basis, the `scripts/plan_task_span.py` docstring declares the plan-directory shape its supersessor; until that shape lands, the steps must name the shipped derivation instead of a deleted one.
- Assume the receipts' boundary homes already exist and are written today: basis, Step 1.4's manifest-row clause (the appended `task_boundary:` row names the commit sha and the verification results) and the implement log duty in Step 1.2; the receipt sentence redirects to existing records and creates none.
- Assume the corpus contract suites stay green: basis, both suites inventory the file for whole-text absence sweeps and pin no Step 1.2 or Step 1.3 sentence text (read 2026-11-27); Validation Commands runs both.
- Assume one deployed copy serves every runtime: basis, `~/.agents/skills` is a symlink to this repository's `agents/skills` (read 2026-11-27).
- Cause check: Seen 8 (`scripts/cause_check.py seen` over `agents/skills/execute-plan/implementation-loop.md`, re-derived 2026-11-27); why chain: the dangling citation and the receipt rule fail every literal follow (symptom), the 2026-11-22 simplification deleted the helper without sweeping the citing sentences and the receipt sentence predates lesson 486 (mechanism), machinery was deleted without a citation sweep and nothing reads the step sentences, so nothing flagged the gap (cause); level cause; self-made, and the fix removes wording rather than adding it; delete option: deleting the equality requirement removes the per-task drift protection the 2026-11-27 run used to verify a ticks-only delta.
Decision points requiring a grill: none remain.

## Standing constraints

- Change only the three named changes: the Step 1.2 pre-prompt scope record sentence, the Step 1.2 forward-reference sentence, and the Step 1.3 paragraph's digest and receipt sentences; every other line in the file is frozen.
- Add no machinery: no gate, validator, receipt format, helper change, or new file; the file's net non-test line change is zero or less.
- Keep the mismatch stop: equality failure still stops without accepting the task.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the rewritten sentences name a helper that exists and whose probed output matches the derivation they describe; the receipt homes name records that Step 1.2 and Step 1.4 already write.
- Minimality: only the three sentences changed (git diff shows one file, net lines zero or less).
- Compatibility: both corpus contract suites pass unchanged, and the wording outside the three sentences is untouched.

**Done when:**
- No sentence in `agents/skills/execute-plan/implementation-loop.md` cites the deleted helper, orders beside-the-tick receipts, or carries the old receipt shape.
- The Step 1.2 and Step 1.3 sentences name `scripts/plan_task_span.py --spans-only` and its `task-span` sha256 line.
- The Step 1.3 receipt sentence names the implement log and the `task_boundary:` manifest row as the receipt homes.
- The Validation Commands block exits 0 with `BASE` exported.

**Ship when:** none; repository-local skill text with no external prerequisite or release gate.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/execute-plan/implementation-loop.md` (Task 1)

**Tests:**
- `scripts/test_harness_policy_contract.py` (review-only)
- `scripts/test_quota_wall_doctrine.py` (review-only)

**Plan-related extension:** implementation and review may change files not listed above only when the change is causally related to this plan, such as correcting a regression a rewrite introduced in the corpus contract suites. Otherwise reject the finding with a one-line reason.

**Out of scope; reject unless plan-related:**
- Every other section of `agents/skills/execute-plan/implementation-loop.md`; frozen, reject any finding that touches them (the design input's letter: no other step text changes).
- `scripts/plan_task_span.py`; the helper's behavior and docstring are out of scope (this plan names it, it does not change it).
- The plan-directory shape supersession; a separate future plan's work.
- `agents/skills/execute-plan/runtime-contract.md` recovery wording; untouched by this plan.

## Validation Commands

Run from any directory inside the repository checkout. The block starts its own Bash process so zsh callers use the same Bash semantics. `BASE` is the revision Task 1 records before its first commit; export it in the shell that runs the block.

```bash
bash <<'BASH'
set -euo pipefail
REPO="$(git rev-parse --show-toplevel)"
LOOP="$REPO/agents/skills/execute-plan/implementation-loop.md"
PLAN="$REPO/docs/history/plans/2026-11-27-execute-plan-task-scope-digest-named-derivation.md"
cd "$REPO"

# 1. The dangling citation, the beside-the-tick receipt order, and the old receipt shape are gone (Task 1).
if grep -nE "with the helper|command plus head|ticked only with its receipt" "$LOOP"; then
  echo "FAIL: old derivation or receipt wording remains" >&2
  exit 1
fi

# 2. The named derivation appears in both steps and the receipt homes are the boundary records (Task 1).
grep -qF 'scripts/plan_task_span.py --spans-only' "$LOOP"
test "$(grep -cF 'scripts/plan_task_span.py --spans-only' "$LOOP")" -ge 3
grep -qF "receipt recorded in the boundary's durable records" "$LOOP"
grep -qF 'launch digest derived with' "$LOOP"

# 3. The file did not grow in non-test lines against the base (the lean claim).
test -n "${BASE:-}" || { echo "FAIL: BASE not recorded (Task 1 first item)" >&2; exit 1; }
STATS="$(git diff --numstat "$BASE" -- agents/skills/execute-plan/implementation-loop.md | awk '{print $1 " " $2}')"
test -n "$STATS" || { echo "FAIL: the file is unchanged since BASE" >&2; exit 1; }
read -r ADDED REMOVED <<< "$STATS"
test "$((ADDED - REMOVED))" -le 0 || { echo "FAIL: the file grew by $((ADDED - REMOVED)) non-test lines" >&2; exit 1; }

# 4. The named derivation works on this plan (the derivation the sentences describe).
scripts/py_guard.sh python3 "$REPO/scripts/plan_task_span.py" --plan "$PLAN" --task 1 --spans-only | grep -E '^task-span: start=[0-9]+ end=[0-9]+ sha256=[0-9a-f]{64}$'

# 5. The corpus contract suites pass unchanged.
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_harness_policy_contract.py scripts/test_quota_wall_doctrine.py -q > /dev/null

# 6. Text policy over the scoped paths and the added lines.
bash scripts/check-no-em-dash.sh file "$PLAN"
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/execute-plan/implementation-loop.md
bash scripts/scan-public-hygiene.sh --files agents/skills/execute-plan/implementation-loop.md
BASH
```

Validation preamble (authoring-time, 2026-11-27):

- Derivation probe at authoring: the helper exited 0 on this plan's Task 1 span and printed the `task-span:` line matching check 4's grammar; a tick-flip simulation on a scratch copy changed the digest at constant span bounds, and a 24-byte receipt suffix moved the span end by exactly its own byte length; unchanged bytes reproduced the identical line, so the pre-tick order is the only raw-equality-attainable order.
- RED-today: on the unchanged loop file, check 1's grep lists the Step 1.2 forward reference and the Step 1.3 receipt sentence, and check 2's pinned literals are absent, so the block exits 1 before any edit.
- Corpus contract suites at authoring: 36 passed in 2.83s.
- No-em-dash scan (`file` over this plan): exit 0. `plan_readiness.py --pre-round`: `OUTCOME: pass` (after the Cause evidence line was made a bare resolving commit).
- Review round 1 (record r1): `ready=yes`, 0 blocking, 1 Medium and 4 Low after merging two duplicate returns; all five folded: the volatile probe numbers are dropped for the dated invariant, four Terms bullets were added, rewrite (a) was normalized to the Terms name and its comparison clause split, the Step 1.3 change unit is named as the paragraph, and check 4 wraps the helper in the memory guard. On the folded bytes the em-dash scan, the pre-round readiness check, and the derivation probe re-ran green.

### Task 1: Name the span helper and move receipts to the boundary records

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/execute-plan/implementation-loop.md`

Primary class anchors:
- `Pre-prompt scope record` in `agents/skills/execute-plan/implementation-loop.md`
- `Step 1.3: Mark plan progress` in `agents/skills/execute-plan/implementation-loop.md`

Evidence:

- The Step 1.2 forward reference orders the digest "recomputed ... with the helper" (the deleted helper) and the pre-prompt scope record records a plan digest with no named derivation.
- The Step 1.3 section orders a receipt "(command plus head) beside the tick" and a `task_scope_digest` recompute with no named derivation.
- The shipped helper exits 0 for a real task span and prints the `task-span:` line; the probe shows a tick flip alone changes the raw digest and a receipt suffix moves the span end (probe, 2026-11-27).
- The corpus contract suites inventory the file without pinning these sentences (read 2026-11-27).

Exact rewrites (byte-for-byte replacements; the only changes this task makes):

(a) Step 1.2 pre-prompt scope record sentence, currently "before dispatch, the parent records the plan digest and the task's `Files:` paths in the session manifest, so a later check can compare the changed paths with the declared scope.", becomes:

**Pre-prompt scope record:** before dispatch, the parent records the plan digest, the task's `Files:` paths, and the task's launch digest derived with `scripts/plan_task_span.py --spans-only` in the session manifest, so a later check can compare the changed paths with the declared scope and the recomputed task-scope digest with the recorded launch digest.

(b) Step 1.2 forward-reference sentence, currently "After any task launches, Step 1.3 changes only that task's checkboxes in the plan, then recomputes its task-scope digest with the helper and requires equality with the recorded launch digest before the light boundary; mismatch stops without accepting the task.", becomes:

After any task launches, Step 1.3 recomputes that task's task-scope digest with `scripts/plan_task_span.py --spans-only` (its `task-span` sha256 line is the re-derivation target the recorded launch digest is checked against) and requires equality with the recorded launch digest before the light boundary and before changing that task's checkboxes in the plan; mismatch stops without accepting the task.

(c) Step 1.3 paragraph, currently "After verification passes, apply **Plan-file edits (skill-gate)**, then use preserve-task mode before updating the plan file: change every completed `- [ ]` to `- [x]` for **that task's clauses only**. A verification checkbox is ticked only with its receipt recorded (command plus head) beside the tick, matching how stack evidence already binds task evidence to a commit SHA. Recompute and verify the recorded `task_scope_digest` before the light boundary. An admitted exception is complete only when its named `completion evidence` exists.", becomes:

After verification passes, apply **Plan-file edits (skill-gate)**, then use preserve-task mode before updating the plan file: first recompute the task's task-scope digest with `scripts/plan_task_span.py --spans-only` and require equality with the launch digest the pre-prompt scope record recorded (its `task-span` sha256 line is the derivation of record); mismatch stops without accepting the task. After the equality holds, change every completed `- [ ]` to `- [x]` for **that task's clauses only**. A verification checkbox is ticked with its receipt recorded in the boundary's durable records (the implement log's commands and head, the `task_boundary:` manifest row), never as plan-body text beside the tick, per lesson 486's convention of record. An admitted exception is complete only when its named `completion evidence` exists.

- [x] Record the base revision in the run notes before any task commit: `BASE="$(git rev-parse HEAD)"`. [class: REPOSITORY_TEST]
- [x] Derivation probe: given this plan file, expects `scripts/plan_task_span.py --spans-only` for Task 1 to exit 0 and print a `task-span:` line with start, end, and sha256 (Validation Commands check 4 carries the same probe). [class: REPOSITORY_TEST]
- [x] Apply rewrite (a) to the Step 1.2 pre-prompt scope record sentence. [class: IMPLEMENTATION_REQUIRED]
- [x] Apply rewrite (b) to the Step 1.2 forward-reference sentence. [class: IMPLEMENTATION_REQUIRED]
- [x] Apply rewrite (c) to the Step 1.3 paragraph. [class: IMPLEMENTATION_REQUIRED]
- [x] Sweep: `grep -nE "with the helper|command plus head|ticked only with its receipt" agents/skills/execute-plan/implementation-loop.md` finds nothing, and `git diff --name-only` against `BASE` lists exactly one file. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands block with `BASE` exported; expect every check to pass. [class: REPOSITORY_TEST]
- [x] Commit: `docs: name the span helper and move receipts to boundary records`. [class: IMPLEMENTATION_REQUIRED]

## Documentation Impact Assessment

The `docs/` tree was scanned. No document changes: the edited file is the skill text itself, the span helper's docstring already describes its output grammar, and lesson 486 already records the receipt convention; no README, registry entry, or recipe names the superseded wording. The landing prunes the design-input entry and the origin row gains this plan's path through the plan lifecycle.


## Disposition of question file

No question file named this plan (docs/history/questions/ contains no `for:` entry for it). Resolution: lean (plan header); deciding commit: the landing commit of docs/history/plans/2026-11-27-execute-plan-task-scope-digest-named-derivation.md.
