# Plan: Align queued_execution writer wording and trim urgency-selection prose

Backlog origin: docs/history/backlog/2026-12-01-maintenance-urgency-selection-deferred-advisory-cleanups.md
Driving force: simplicity
Surface: agents/skills/maintenance/state-file.md, agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: 5a5e9bac3, agents/skills/maintenance/state-file.md:101, agents/skills/maintenance/survey-arms.md:10, agents/skills/maintenance/decisions.md:19
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-maintenance-urgency-selection-deferred-advisory-cleanups-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (60a5d83c9 pre-squash tip)

## Terms

- Preemption hold: a `queued_execution[].holds` entry (`reason: "preempted-by:<target>"`) recorded when the execution lane dispatches a higher-ranked candidate ahead of a waiting open plan so the aging bound does not fire falsely.
- Carry-forward clause: the rule in `agents/skills/maintenance/state-file.md` listing state-file fields whose external writes the Step 6 rewrite preserves.
- Aging bound: the rule in `agents/skills/maintenance/survey-arms.md` that raises `queued-execution-starved` after three consecutive unexplained no-dispatch surveys over a waiting plan.
- Byte-budget gate: `scripts/skill_text_budget.py --check`, which enforces the blocking single-read byte ceiling and reports advisory ratchet caps on operative skill files.

## Why

The urgency-first selection landing (`5a5e9bac3`) left three minor prose issues across three maintenance modules: `state-file.md` allowed Step 6 preemption-hold appends while its `Writers:` and carry-forward clauses still described Step 6 as carry-forward-only, `survey-arms.md` restated the preemption-hold JSON shape already owned by `state-file.md`, and `decisions.md` carried two redundant prose phrases. Fixing all three aligns single-source ownership and trims operative bytes without changing behavior.

## Gist & Examples

TLDR: Align `queued_execution` writer wording, deduplicate its restated holds shape to one owner, and trim redundant urgency-selection prose across three maintenance modules so each file shrinks with unchanged behavior, improving simplicity.

- Before: `state-file.md` lines 21 and 101 describe Step 6 as purely carrying `queued_execution` forward while line 101's `holds` clause says Step 6 may append preemption holds; `survey-arms.md` line 10 repeats the full `holds` JSON shape and write timing (~114 extra bytes); `decisions.md` repeats `Age breaks ties only.` after `never selecting by age ahead of higher urgency` and repeats `non-in-session carrier` / `hold reason` in the D2 fall-through.
- After: `state-file.md` owns the complete `holds` shape and write timing (including `from the prior turn's recorded execute decision`), notes Step 6 same-turn preemption holds consistently in `Writers:` and both carry-forward clauses, and condenses filler wording; `survey-arms.md` line 10 points to `state-file.md`; `decisions.md` drops the two redundant phrases. Every touched file strictly shrinks in bytes with zero net line growth.
- Edge cases: Preserves both Step 6 same-turn and next-Step-1 census write timings identically to `5a5e9bac3`. Leaves `survey-arms.md` line 18 (touched by open sibling plan `2026-12-01-selection-shadow-dispositions.md`) and all other maintenance rules untouched.

## Outcome

The three maintenance modules describe `queued_execution` preemption holds and urgency selection from one consistent owner with fewer operative bytes and unchanged runtime rules.

- `agents/skills/maintenance/state-file.md` carries one consistent description of `queued_execution` writers and carry-forward behavior (including same-turn preemption holds and `from the prior turn's recorded execute decision`) and shrinks net bytes.
- `agents/skills/maintenance/survey-arms.md` line 10 points to `state-file.md`'s `queued_execution` paragraph instead of restating the `holds` JSON shape and write timing.
- `agents/skills/maintenance/decisions.md` drops the duplicate `Age breaks ties only.` sentence and tightens the repeated D2 fall-through wording without changing any selection rule.

Gate delta: none. Pure wording alignment, single-owner deduplication, and prose shrinkage across three existing skill modules; adds no duty sentence, gate, validator, refusal, or state field.

## Assumptions

- Open sibling plan `docs/history/plans/2026-12-01-selection-shadow-dispositions.md` also touches `agents/skills/maintenance/survey-arms.md`, on a disjoint section (line 18 Branch-claim consult versus line 10 Landed-plan disposition fence); basis: direct inspection of both plans' scopes (no seam conflict or execution dependency needed).
- None of the replaced spans are pinned by any test suite under `scripts/`; basis: direct scan of all `scripts/test_*.py` files at base `5c340f9c2` returned zero hits.
- Measured byte baselines at base `5c340f9c2` (2026-12-01, via `scripts/skill_text_budget.py --check`): `agents/skills/maintenance/state-file.md` 63,689 bytes (advisory ratchet cap 63,252; blocking ceiling 100,000), `agents/skills/maintenance/survey-arms.md` 71,044 bytes (blocking ceiling 100,000), `agents/skills/maintenance/decisions.md` 75,301 bytes (blocking ceiling 100,000); every modified file strictly shrinks below its base byte count and keeps exact line-count parity (`0` net non-test lines).

Decision points requiring a grill: preserving both Step 6 and next-Step-1 census preemption-hold timing versus narrowing to next-Step-1 census only: keep both timings and align Writers and carry-forward wording selected (simpler-design comparison: narrowing timing alters landed 5a5e9bac3 semantics, whereas aligning wording preserves exact behavior equivalence while still shrinking both line 21 and line 101 in state-file.md), source docs/history/prompts/plan/2026-12-01-maintenance-urgency-selection-deferred-advisory-cleanups.md under standing maintenance authorization, date 2026-12-01, affected sections Assumptions and Task 1.

## Evaluation Criteria

**Quality dimensions:**

- Consistency and single ownership: `state-file.md` lines 21 and 101 agree on Step 6 same-turn preemption holds and own `from the prior turn's recorded execute decision`; `survey-arms.md` line 10 delegates the `holds` shape and write timing via pointer; `decisions.md` drops the two redundant phrases while preserving every urgency and D2 fall-through invariant.
- Contraction and gate compliance: every modified file has strictly fewer bytes than `$BASE` with zero net line growth (`lines_after == lines_before`); the byte-budget gate, em-dash gate, public hygiene scan, and focused maintenance suites all exit 0.

**Done when:**

- All three edits land cleanly inside the named lines only, with zero unrelated prose or behavioral changes.
- The full `## Validation Commands` block exits 0, confirming strictly negative byte delta on all three files, zero net line growth, presence of aligned wording, absence of retired duplicate/redundant spans, and passing focused maintenance tests.

**Ship when:**

- The patch lands on the local repository base. No external rollout is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/state-file.md` (Task 1): only line 21 (`queued_execution` carry-forward parenthetical) and line 101 (`queued_execution` field paragraph); all other lines are frozen, reject any review finding that touches them.
- `agents/skills/maintenance/survey-arms.md` (Task 1): only line 10 (fourth additive carve-out's `queued_execution[].holds` parenthetical); all other lines (including line 18) are frozen, reject any review finding that touches them.
- `agents/skills/maintenance/decisions.md` (Task 1): only line 19 (closing `Age breaks ties only.`) and line 35 (D2 fall-through `non-in-session carrier` phrasing); all other lines are frozen, reject any review finding that touches them.

**Plan-related extension:** none expected; include a test file only if a focused maintenance suite surfaces a regression on a touched phrase.

**Out of scope; reject unless plan-related:**
- Any new duty sentence, gate, or validator requiring deferred panel advisories to become backlog rows (rejected for want of an external-project admission witness).
- `agents/skills/maintenance/survey-arms.md` line 18 and any other maintenance modules outside the three files above.

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest \
  scripts/test_maintenance_fire_outcomes.py \
  scripts/test_maintenance_d17_continuation_scenarios.py \
  scripts/test_rearm_on_touch.py \
  scripts/test_scheduler_state_verify.py -q
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh python3 - "$BASE" <<'PY'
from pathlib import Path
import subprocess, sys

base = sys.argv[1]
failures = []
targets = [
    "agents/skills/maintenance/state-file.md",
    "agents/skills/maintenance/survey-arms.md",
    "agents/skills/maintenance/decisions.md",
]
for rel in targets:
    before = subprocess.check_output(["git", "show", f"{base}:{rel}"])
    after = Path(rel).read_bytes()
    if len(after) >= len(before):
        failures.append(f"{rel}: expected strictly fewer bytes than base ({len(after)} >= {len(before)})")
    if len(after.splitlines()) > len(before.splitlines()):
        failures.append(f"{rel}: line count grew ({len(after.splitlines())} > {len(before.splitlines())})")

checks = [
    ("agents/skills/maintenance/state-file.md",
     [
         "(the survey's census write and the dispatch/archive clearing edits occur outside Step 6, so the rewrite must carry the field)",
         "the Step 6 rewrite carries the field forward.",
     ],
     [
         "from the prior turn's recorded execute decision",
         "same-turn preemption holds",
     ]),
    ("agents/skills/maintenance/survey-arms.md",
     [
         'as `{"at": "<iso>", "reason": "preempted-by:<target>"}` at Step 6 or at the next Step 1 census from the prior turn\'s recorded execute decision',
     ],
     [
         "recorded in `queued_execution[].holds` per `state-file.md`'s `queued_execution` paragraph",
     ]),
    ("agents/skills/maintenance/decisions.md",
     [
         "Age breaks ties only.",
         "if no non-in-session carrier can dispatch immediately",
     ],
     [
         "never selecting by age ahead of higher urgency",
         "passes primitive precheck and dispatches immediately this turn",
     ]),
]
for rel, forbidden, required in checks:
    text = Path(rel).read_text(encoding="utf-8")
    for tok in forbidden:
        if tok in text:
            failures.append(f"{rel}: retired span still present: {tok}")
    for tok in required:
        if tok not in text:
            failures.append(f"{rel}: required span missing: {tok}")

diff_out = subprocess.check_output(["git", "diff", "--name-only", base], text=True)
changed = [p for p in diff_out.splitlines() if p.strip() and not p.startswith("docs/history/")]
unexpected = sorted(set(changed) - set(targets))
if unexpected:
    failures.append(f"out-of-scope paths changed: {unexpected}")

if failures:
    print("\n".join(failures), file=sys.stderr)
    sys.exit(1)
print("advisory-cleanup check: PASS")
PY
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- \
  agents/skills/maintenance/state-file.md \
  agents/skills/maintenance/survey-arms.md \
  agents/skills/maintenance/decisions.md
bash scripts/scan-public-hygiene.sh
git diff --check "$BASE"
```

### Task 1: Align `queued_execution` ownership wording and trim redundant urgency-selection prose

Context surface: Terms, `## Assumptions`, and the exact target lines across the three maintenance modules below.

Files:
- `agents/skills/maintenance/state-file.md`
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/decisions.md`

Primary class anchors:
- `queued_execution` in `agents/skills/maintenance/state-file.md`
- `Landed-plan disposition fence` in `agents/skills/maintenance/survey-arms.md`
- `Urgency ordering` in `agents/skills/maintenance/decisions.md`

- [x] `agents/skills/maintenance/state-file.md` (lines 21 and 101): given line 101's `holds` clause permitting Step 6 or next-Step-1 census preemption holds, move `from the prior turn's recorded execute decision` from `survey-arms.md` line 10 into line 101 beside `written at Step 6 or the next Step 1 census`, update `Writers:` and line 101's trailing carry-forward clause to note that Step 6 may append `same-turn preemption holds`, align line 21's `queued_execution` carry-forward parenthetical to `(census and dispatch/archive edits occur outside Step 6; carry forward, appending same-turn preemption holds)`, and condense filler parentheticals in line 101 (preserving schema-4 additive status, `{"plan", "since"}` + optional `holds` shape, earliest-`since` idempotency, writers, and readers) so `state-file.md` strictly shrinks in bytes with zero added lines [class: IMPLEMENTATION_REQUIRED]
- [x] `agents/skills/maintenance/survey-arms.md` (line 10): given the restated `holds` JSON shape and write-timing parenthetical in the fourth additive carve-out, replace `(recorded in \`queued_execution[].holds\` as \`{"at": "<iso>", "reason": "preempted-by:<target>"}\` at Step 6 or at the next Step 1 census from the prior turn's recorded execute decision)` with `(recorded in \`queued_execution[].holds\` per \`state-file.md\`'s \`queued_execution\` paragraph)` while preserving every word before and after the parenthetical verbatim [class: IMPLEMENTATION_REQUIRED]
- [x] `agents/skills/maintenance/decisions.md` (lines 19 and 35): given the duplicate closing sentence on line 19, remove ` Age breaks ties only.` while keeping `never selecting by age ahead of higher urgency` and the `Equal-urgency tie-breaks:` chain intact; given the repeated `non-in-session carrier` / `hold reason` wording on line 35, replace `whose non-in-session carrier (\`idle\` or \`clocked\`) passes primitive precheck and dispatches immediately this turn (if no non-in-session carrier can dispatch immediately, hold the authoring slot with the hold reason` with `whose \`idle\` or \`clocked\` carrier passes primitive precheck and dispatches immediately this turn (if none can dispatch immediately, hold the authoring slot with that reason` while keeping the trailing clause `instead of parking a lower-urgency fallback in \`pending_dispatch\` or emitting a precheck \`turn_error\`, so the next capable turn re-evaluates the retained plan entry first)` verbatim [class: IMPLEMENTATION_REQUIRED]
- [x] Run the full `## Validation Commands` block cleanly with exit `0` and confirm strictly fewer bytes than `$BASE` on all three files, zero net line growth, zero em-dashes, clean hygiene scan, `skill_text_budget.py --check` `OUTCOME: pass`, and all focused maintenance suites green [class: REPOSITORY_TEST]
- [x] Commit: `maintenance: align queued_execution writers and trim urgency-selection prose` [class: IMPLEMENTATION_REQUIRED]
