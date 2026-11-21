# Plan: resume-at asks join the schedule-at same-turn boundary

Backlog origin: docs/history/backlog/2026-11-21-resume-at-arming-escapes-schedule-at-contract.md
Authoring claim: 2026-11-21-resume-at-arming-escapes-schedule-at-contract.md (session sess_5a945d16-d8c7-4731-88ac-d23b28292fe8)
Driving force: efficiency
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-resume-at-arming-escapes-schedule-at-contract-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list; a series in which no round carries a source-plan identity resolves to its highest rN lexically)
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (c463d1508)

## Terms

- Deferred-resume ask: an ask naming a future fire time for a payload (a "resume at 17:38 WET" ask for a parked run included), whatever its verb.
- Same-turn boundary: the scheduling-asks contract rule that the deciding turn arms or patches one carrier, reports the automation id and its next fire time, and never executes the payload in the turn that receives the ask.
- Carrier: the armed automation record that fires the payload at the named future time.
- Parked run: a maintenance lane run paused with preserved state (a stop-threshold park, a budget pause, or a quota-wall park).
- Verb coverage: the set of ask verb forms the scheduling-asks contract's first bullet names.
- Stop-park resume arm: the Quota leg Step 4 arm in `agents/skills/maintenance/quota-policy.md` that parks at the stop threshold and carries the timed resume at window start.

## Why

The scheduling-asks contract names the same-turn boundary only for the "schedule at" verb form, so a "resume at TIME" ask for a parked run reads as an immediate resume and the session executes the payload in the same turn; the 2026-11-20 witness took the claim, provisioned the worktree, and began implementing before the operator corrected it nine minutes in. Named coverage at the contract plus one mirror sentence at the runtime resume-carrier home closes the misread with two prose edits and no machinery.

## Gist & Examples

TLDR: Any ask naming a future fire time for a payload joins the schedule-at never-executes-in-the-same-turn boundary, at the repository guidelines and one runtime mirror, so a deferred resume arms a carrier instead of executing now (efficiency).

Before: the operator types "resume at 17:38 WET" into the session holding a parked exec run; the session reads an immediate resume, runs the pick analysis, takes the claim, provisions the worktree, and starts Task 1 now; the operator corrects mid-implementation, the session parks with a preserved-state report, and arms the continuation carrier it should have armed at the ask.

After: the same ask routes through the boundary wherever the session reads it: the deciding turn arms or patches one carrier at the named time, reports the automation id and its next fire time, and stops; the fired carrier resumes the run from the parked state.

Edge cases: a bare "resume" with no future time stays an immediate-resume ask because it names no fire time; an ambiguous compact time token still takes lesson 220's concrete-clock-time confirmation before any carrier is armed; the section's satisfaction, deconfliction, cap-refusal, census, and pending-re-arm rules govern the armed carrier unchanged.

## Outcome

A deferred resume arms its carrier and reports instead of executing the payload in the asking turn.

- A session that reads only the maintenance runtime surfaces resolves the same boundary as one that reads the repository guidelines.
- The witnessed misexecution shape (implementing before the named fire time) can start only when the operator actually says "resume now", not from the ask's phrasing.
- No new gate, validator, or blocking surface exists; the change is two prose edits.

Gate delta: none (no gate, refusal class, fence, protocol layer, schema field, or prose-only dispatch-pausing duty added or removed; contract coverage prose only).

Follow-up disposition: none anticipated; a recurrence misread under the amended text files a new origin row under receiving-review Backlog capture instead of reopening this plan.

## Assumptions

- assume the single runtime mirror home is the Quota leg Step 4 stop-park resume arm in `agents/skills/maintenance/quota-policy.md`; basis: the arm owns arming and re-pointing the resume carrier for a parked mandate (the witnessed ask's predicate) and is the origin row's first-named candidate; `agents/skills/maintenance/scheduling.md` Step 5's dispatch slice owns scheduler-turn dispatch floors and window spacing, a different decision point a resume-ask handling session never consults.
- assume the repository guidelines `AGENTS.md` Scheduling asks section is the contract source of truth; basis: the section's canonical home in the repo guidelines and the boundary sentence's introduction commit 3b05b66a6 (2026-09-20), both cited by the origin row.
- assume no machinery arm: the boundary is a reading rule with no mechanical trigger surface; basis: the origin row's machinery admission (one witnessed instance with a clean recovery; a validator would need to parse ask intent).
- assume a bare "resume" ask with no named future time stays outside the boundary; basis: the dispatch entry's rejected alternative record (the PLAN-PROMPTS entry `resume-at-arming-escapes-schedule-at-contract` rejects removing the immediate-resume path because the immediate resume ask is the loop's own recorded rhythm).

Decision points requiring a grill: none remain.

## Standing constraints

- Skill-text anti-growth: the incident is cited in at most one line across the touched guideline and skill text; the byte-budget gate stays green (the Task 2 insertion lands `agents/skills/maintenance/quota-policy.md` near 15566 bytes, inside its 16566 blocking ceiling cap; the file additionally crosses its 15360 advisory pilot row, the growth-watch class the repository's anti-growth rules price as never a review-time blocking input, so this plan records the crossing here instead of paying a deletion arm).
- Add no gate, validator, hook, lock, ledger, or required ceremony (Machinery admission protocol; the origin row's admission is clarification-shaped).
- The Scheduling asks section's confirmation, satisfaction, and fallback semantics are frozen surfaces for this plan (Task 1's invariant items pin them).

## Evaluation Criteria

**Quality dimensions:**
- correctness: given any ask phrasing that names a future fire time for a payload, the amended contract text routes it through the same-turn boundary; validated by the fixed-string pins in Validation Commands.
- minimality: one clause and one sentence; the byte-budget gate stays green; no second blocking surface exists.
- alignment: no incident narrative beyond the single citation the touched operative text already carries or the one line this plan's scope arms allow.

**Done when:**
- the Scheduling asks first bullet carries the future-fire-time clause and keeps its original boundary sentence.
- `agents/skills/maintenance/quota-policy.md`'s stop-park arm carries the one-sentence mirror.
- `python3 scripts/skill_text_budget.py --check` exits 0.
- `bash scripts/check_maintenance_pins.sh` exits 0.
- the added-lines em-dash scan over the touched paths against the run's base exits 0.
- the pins suite's failure list equals its authoring-time baseline (one pre-existing red on main, `Step 1.2 pre-prompt task-scope digest record (region-scoped)`, witnessed 2026-11-21; this plan adds no new pin failure), with any pins tool error (rc at or above 2) aborting rather than reading as an empty delta.
- `bash scripts/scan-public-hygiene.sh --files agents/skills/maintenance/quota-policy.md` exits 0 (the hygiene gate's hard-scan scope; AGENTS.md is report-only there, its coverage pinned by the P1/P2/P4 fixed-string pins and the em-dash gate).

**Ship when:**
- none (private repository; no deploy surface).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `AGENTS.md` (Task 1)
- `agents/skills/maintenance/quota-policy.md` (Task 2)

**Tests:**
- `scripts/check_maintenance_pins.sh` (review-only; the pins read the touched bytes and must stay green)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/scheduling.md`; reason: the rejected alternative mirror home (Step 5's dispatch slice owns scheduler-turn spacing, not ask handling)
- `docs/maintenance/development_lessons.md`; reason: lesson 220's compact-time confirmation semantics are unchanged by this plan
- the recurrence-visibility, launcher-invocation, and fire-outcome backlog rows; reason: each owns a different surface per the origin row's dedup probe

## Validation Commands

Authoring-time execution record (pre-round duty, over the block as amended by the r1 fold batch): P0 captured the pins baseline with its rc guard (exactly one pre-existing red on main: `PIN FAIL: Step 1.2 pre-prompt task-scope digest record (region-scoped)`, untouched by this plan); P1 is RED today by design (flips at Task 1); P2, P4a, P4b green; P5a (byte budget), P5b (failure-delta form with the rc guard), P5c (added-lines em dash vs main), and P5d (hygiene over the skill file; AGENTS.md is report-only in that gate) green over the current tree; P3 sits last in the block and is RED today by design (flips at Task 2; at the Task 1 boundary its RED exits the block only after the P5 gates have reported).

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1

# P0 (before Task 1): capture the pins baseline the failure-delta check diffs against (exit-3 tool errors abort)
bash scripts/check_maintenance_pins.sh > /tmp/pins-baseline-run.txt 2>&1; PINS_RC=$?
test "$PINS_RC" -le 1 || { echo "FAIL P0: pins suite tool error rc=$PINS_RC"; exit 1; }
grep "^PIN FAIL" /tmp/pins-baseline-run.txt | sort > /tmp/pins-baseline.txt
test -f /tmp/pins-baseline.txt || { echo "FAIL P0: baseline capture failed"; exit 1; }
echo "pins baseline: $(wc -l < /tmp/pins-baseline.txt | tr -d ' ') pre-existing red pin(s)"

# P1: the verb-coverage clause is present exactly once in the guidelines (fixed-string pin over a distinctive span; authoring-time RED, GREEN after Task 1)
test "$(grep -cF 'names a future fire time for a payload' AGENTS.md)" = "1" || { echo "FAIL P1: verb-coverage clause missing or duplicated in AGENTS.md"; exit 1; }

# P2: the original boundary sentence survives in the same section
grep -qF 'it never executes the payload in the same turn' AGENTS.md || { echo "FAIL P2: original boundary sentence lost"; exit 1; }

# P4: the frozen sibling bullets keep their anchor phrases (confirmation and satisfaction semantics untouched)
grep -qF 'confirm by asking one question whose options each name the CONCRETE resolved clock time' AGENTS.md || { echo "FAIL P4a: compact-time confirmation rule changed"; exit 1; }
grep -qF 'Satisfaction is session-owned' AGENTS.md || { echo "FAIL P4b: satisfaction rule changed"; exit 1; }

# P5: the gates
python3 scripts/skill_text_budget.py --check || { echo "FAIL P5a: byte-budget gate"; exit 1; }
# P5b runs the failure-delta form: the pins suite carries one pre-existing red on main
# (witnessed at authoring 2026-11-21: "PIN FAIL: Step 1.2 pre-prompt task-scope digest
# record (region-scoped)", untouched by this plan's prose edits), so P0 captures the
# sorted PIN FAIL list and this check asserts the list is unchanged; a pins suite
# tool error (rc >= 2) aborts instead of reading as an empty delta:
bash scripts/check_maintenance_pins.sh > /tmp/pins-run.txt 2>&1; PINS_RC=$?
test "$PINS_RC" -le 1 || { echo "FAIL P5b: pins suite tool error rc=$PINS_RC"; exit 1; }
grep "^PIN FAIL" /tmp/pins-run.txt | sort > /tmp/pins-after.txt
diff /tmp/pins-baseline.txt /tmp/pins-after.txt > /dev/null || { echo "FAIL P5b: pins failure delta vs the recorded authoring-time baseline"; exit 1; }
bash scripts/check-no-em-dash.sh added-lines --base main -- AGENTS.md agents/skills/maintenance/quota-policy.md || { echo "FAIL P5c: em dash in added lines"; exit 1; }
# P5d scans the skill file the hygiene gate hard-scans; AGENTS.md sits outside the
# hygiene gate's hard-scan scope (tracked hits outside agents/skills and projects are
# report-only per the repository's hygiene mandate), so AGENTS.md's contract coverage
# is pinned by P1, P2, and P4 plus the em-dash gate instead:
bash scripts/scan-public-hygiene.sh --files agents/skills/maintenance/quota-policy.md || { echo "FAIL P5d: public hygiene scan"; exit 1; }

# P3 runs LAST by design: it is expected RED until Task 2 lands and its failure exits
# the block, so at the Task 1 boundary run the block through P5d (all GREEN) and read
# P3's RED as the designed interim state, never as a block failure:
test "$(grep -cF 'never resumes in the same turn' agents/skills/maintenance/quota-policy.md)" = "1" || { echo "P3 RED (designed interim state until Task 2; after Task 2 this line must be GREEN, else the mirror is missing or duplicated)"; exit 1; }

echo "ALL VALIDATION GREEN"
```

### Task 1: Scheduling asks verb-coverage clause

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `AGENTS.md`

Prescribed clause text (inserted verbatim at the position the first checklist item names; carried in task body so the item stays under the readiness gate's per-item byte cap):

`The contract governs any ask that names a future fire time for a payload, whatever its verb (a "resume at TIME" ask for a parked run included): the deciding turn arms or patches one carrier, reports the automation id and its next fire time, and never executes the payload in the same turn.`

- [x] Insert the prescribed clause text above as exactly one clause at the end of the `## Scheduling asks (verb contract)` section's first bullet, directly after its existing final sentence ending `it never executes the payload in the same turn.` [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the section's other seven bullets (compact-time confirmation, session-owned satisfaction, payload-borne deconfliction, cap-refusal fallback, retained-limit census, pending re-arm precedence, reduced-toolset satisfaction), expects their bytes byte-identical to the pre-change state [class: REPOSITORY_TEST]
- [x] Run → expect GREEN at this task point: P0 (baseline captured), P1, P2, P4, and the gates P5a, P5b (failure-delta form, empty delta), P5c, P5d; P3 runs last and is expected RED at this task point (its designed interim RED exits the block after the P5 gates have reported, never before them) [class: REPOSITORY_TEST]
- [x] Commit: `docs: cover any future-fire-time ask in the scheduling-asks same-turn boundary` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Runtime mirror at the stop-park resume arm

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/quota-policy.md`

- [x] Insert exactly one sentence in the stop-before-exhaustion arm, after the sentence ending `never a continuation.` and before the sentence beginning `The primary-only scoping is a recorded limitation`: `A deferred-resume ask (an ask naming a future fire time for resuming the parked mandate) arms or re-points the carrier and reports its id and next fire time, never resumes in the same turn (the repository guidelines' Scheduling asks contract owns the verb coverage).` [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the Quota leg's stop arm, mid-run wall arm, deferral recording, and the D-18 loop-exit tokens, expects their operative sentences byte-identical outside the one inserted sentence [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: the full Validation Commands block end to end, with P1 and P3 flipped from their authoring-time RED, P5b's failure-delta diff empty against the P0 baseline, and the byte-budget, em-dash, and hygiene gates green [class: REPOSITORY_TEST]
- [x] Commit: `docs: mirror the deferred-resume same-turn boundary at the stop-park resume arm` [class: IMPLEMENTATION_REQUIRED]


## Disposition of migrated backlog items

Origin row docs/history/backlog/2026-11-21-resume-at-arming-escapes-schedule-at-contract.md deleted 2026-11-22 with its disposition folded onto this archived plan (covered-row rule; the execution flip above is the witness). No other backlog items were migrated by this plan.
