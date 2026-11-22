# Plan: known-red baseline freshness rider and consumption evidence
Surface: scripts/machinery_inventory.py
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: e7abdec40
Lean claim: no machinery; harness non-test lines <= 0

Backlog origin: docs/history/backlog/2026-11-20-known-red-baseline-stales-under-landing-traffic.md
Driving force: efficiency
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-known-red-baseline-stales-under-landing-traffic-p2e41b4e7-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list; the p-token is the source-plan path identity token, r1's original untokened pair was renamed into this shape at the r1 round gates)
Execution budget: 2h total, largest task 1h
Executed: no

## Terms

- known-red gate baseline: the rendered JSON at the maintenance state home (`baseline-known-red-gates.json`) listing each producer section's captured red lines and controlling-input digests.
- producer section: one of `machinery_inventory`, `maintenance_pins`, `skill_text_budget`, as rendered by `scripts/machinery_inventory.py --render-baseline`.
- controlling inputs: the tracked files whose change justifies demoting a section, per the `RENDER_CONTROLLING_INPUTS` map, with the skill-corpus set (every `agents/skills/*/[A-Za-z]*.md` file) additionally covering the `skill_text_budget` section.
- section digest: the per-section sha256 over that section's file-digest map.
- landing-tail advisory rider: the post-reconcile warning-only leg added to `scripts/land_squash.sh` that refreshes the sections a landing staled.
- fail-open: an absent, unreadable, unavailable, or stale baseline leaves red lines actionable; no exit code changes.

## Why

The baseline rendered at survey time stales within hours under the loop's own landing traffic, so the loop pays hand re-derivation the baseline exists to remove, and nothing in the record shows whether a classification read the baseline at all.

## Gist & Examples

TLDR: Landings refresh the baseline sections they stale, and every baseline-citing classification names its section evidence, so the loop stops paying hand re-derivation, for efficiency.

**Before (today):** an evening lands several plans. One landing touches `agents/skills/` files; by the next run the `skill_text_budget` section's recorded digests no longer match the tree, the staleness rule demotes that section, and the run hand-classifies the known pin red from scratch. The closing deferral line says only that the failure is pre-existing; nothing names the baseline, so a reviewer cannot tell whether the run consulted it (witnessed five times in one night on the origin row).

**After (this plan):** the same landing's tail detects the intersection, refreshes only the staled section against the landed tree, and prints one advisory line naming it. The next run's deferral line reads, for example, "pre-existing per baseline section skill_text_budget digest <sha>", so non-consumption becomes review-visible and the fresh section classifies without hand re-derivation.

**Edge cases:** a landing that intersects no controlling input writes nothing; a producer that fails its re-capture leaves its section byte-unchanged and the rider warns without failing the landing; a missing baseline file skips the rider silently; a landing whose reconcile did not complete cleanly skips the refresh rather than computing digests over a stale tree.

## Outcome

Baseline sections stay fresh at consumption time under landing traffic, and baseline citations carry section evidence.

- A landing that touches a producer's controlling input re-renders that section against the landed tree before the next consumption reads it.
- A validation-battery or review-deferral classification of a baseline-listed red names the baseline section, making non-consumption review-visible.
- Fail-open semantics, producer exit codes, and the landing outcome contract are unchanged.

Gate delta: no gate, fence, refusal class, hard gate, or schema field is added or removed; one warning-only advisory landing-tail leg (no refusal surface, no exit-semantics change) and one prose-only evidence-form duty on existing report lines are added, priced by the origin row's witnessed five-pass re-derivation night (docs/history/backlog/2026-11-20-known-red-baseline-stales-under-landing-traffic.md), the advisory render paying for the evidence duty; no producer or landing path changes exit semantics.

## Assumptions

- assume the rider is advisory and post-reconcile: it runs after the landing-tail reconcile completes and before the helper's final `OUTCOME:` line, a placement that necessarily sits inside the `land-worktree` swap critical section (the merge lock spans the reconcile tail and releases only at process exit through the EXIT trap), and the rider never acquires, holds, or releases a lock of its own; basis: the helper's critical-section span in `scripts/land_squash.sh` (swap-lock acquire through the EXIT trap) makes post-reconcile pre-OUTCOME placement necessarily in-section, the machinery admission prices the leg warning-only, and the 2026-11-04 lock-span narrowing precedent (plan docs/history/plans/2026-11-04-parallel-execution-landing-serialization-blockers.md) bounds the lock-span class.
- assume no baseline JSON schema change: a section refresh updates the section's existing fields in place; basis: the payload shape in `render_baseline_payload` in scripts/machinery_inventory.py.
- assume the changed-path to section mapping single-homes in scripts/machinery_inventory.py beside `RENDER_CONTROLLING_INPUTS`; basis: that map is the existing controlling-input home.
- assume a failed producer re-capture leaves its section byte-unchanged in the file; basis: the consumers' fail-open posture treats unavailable sections as demoted, so destroying captured lines would only degrade data.
- assume the rider skips silently when the baseline file is absent; basis: the consumers' absent-file fail-open arm.

Decision points requiring a grill: freshness-arm choice: landing-rider section re-render selected over per-line narrowed inputs (maintenance-selected standing authorization receipt; simpler-design evidence: the rider keeps the existing digest model, consumer checks, and survey regeneration unchanged while per-line narrowing redesigns the producer schema and every consumer's staleness check and has no per-line provenance source for corpus-scan lines; source: origin row Suggested direction and Machinery admission, docs/history/backlog/2026-11-20-known-red-baseline-stales-under-landing-traffic.md; 2026-11-21; Tasks 1-2).

## Standing constraints

- Fail-open semantics on every baseline path are byte-unchanged: absent, unreadable, unavailable, and stale still demote to actionable with no exit-code change.
- No producer exit semantics change; the landing helper's final `OUTCOME:` line semantics are untouched (advisory lines print before it, never alter it).
- The plan is branch-agnostic: execution branching follows the executor's own run setup.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the changed-path to section intersection and the atomic in-place update are proven by tests; non-refreshed sections stay byte-identical after a partial refresh
- non-regression: the existing render and check modes stay green; the pins suite stays green over the touched skill prose
- observability: the rider prints per-section advisory lines and a warning-only failure line before the landing's final `OUTCOME:` line
- maintainability: the byte-budget gate over the touched skill files stays green

**Done when:**
- the section-refresh mode passes tests for mapping, no-op, partial refresh, unavailable-producer preservation, and tool-error refusal on an unreadable baseline
- the landing-tail rider refreshes a staled section after a controlling-input landing and warns without failing on a refresh error
- the rider's declared test surface passes: `scripts/test_land_squash.py` covers the post-reconcile refresh placement, the lock-witness arm (no lock acquire, hold, or release by the rider), the warning-only failure, the absent-baseline skip, and the unclean-reconcile skip
- the classification clause and both implementation-loop pointers carry the evidence form with fail-open bytes unchanged
- the machinery inventory suite, the pins suite, the em-dash gate, and the hygiene scan pass

**Ship when:** none; all acceptance is repository-verifiable in this repository.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/machinery_inventory.py` (Task 1)
- `scripts/machinery_inventory.py` (Task 2)
- `scripts/land_squash.sh` (Task 2)
- `scripts/machinery_registry.json` (Task 2)

**Tests:**
- `scripts/test_machinery_inventory.py` (Task 1)
- `scripts/test_land_squash.py` (Task 2)

**Skill prose:**
- `agents/skills/plans/plan-quality-gate.md` (Task 3)
- `agents/skills/execute-plan/implementation-loop.md` (Task 3)

**Partially-in-scope files:** in `scripts/machinery_inventory.py`, the render-mode region (controlling-input map, render helpers, command entry, argv wiring) is in scope; the `--check` and `--scaffold` classification modes are frozen except the argv wiring they share. In `scripts/land_squash.sh`, the landing tail after the reconcile gate through the outcome emission is in scope for both landing modes; the restore arms and the primary-`land` snapshot machinery are frozen. All other methods in every listed file are frozen; reject any review finding that touches them.

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/check_maintenance_pins.sh`; reason: the pins suite consumes the touched prose, it is not edited by this plan
- `agents/skills/maintenance/survey-arms.md`; reason: the survey regeneration duty stays unchanged (verify-only, Task 3)
- `agents/skills/review-agents/SKILL.md`; reason: its preamble cites the classification clause by reference, so the evidence form flows through the citation without an edit
- `docs/history/**`; reason: history records are immutable context

## Validation Commands

Validation preamble (authoring record): the em-dash `touched` scan, the public-hygiene scan, the pins suite, and the structural pre-round gate run over the plan bytes before round 1; their outcomes are recorded here after execution. The pins suite is the external pin suite over the touched skill prose (rule 41); touched-literal reconciliation is recorded beside the Task 3 pins bullet.

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO"
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_machinery_inventory.py -q
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" python3 -m pytest scripts/test_land_squash.py -q
bash scripts/check_maintenance_pins.sh
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
```

### Task 1: Section-refresh mode in the baseline producer

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/machinery_inventory.py`
- `scripts/test_machinery_inventory.py`

Primary class anchors:
- `RENDER_CONTROLLING_INPUTS` in `scripts/machinery_inventory.py`
- `render_controlling_inputs` in `scripts/machinery_inventory.py`

- [ ] `refresh-sections` mode delivers `partial section refresh`: given a baseline JSON and a diff range whose changed paths intersect only the `skill_text_budget` section's corpus set, expects that section's digest, file map, and captured lines re-rendered against the primary working tree while the other two sections stay byte-identical in the atomically rewritten file [class: IMPLEMENTATION_REQUIRED]
- [ ] `refresh-sections` mode delivers `no-op intersection`: given a diff range intersecting no controlling input, expects no file write (bytes byte-identical) and a pass outcome with a no-op line [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a missing or unreadable baseline path or an unresolvable diff ref, expects a tool-error outcome with the baseline bytes untouched [class: IMPLEMENTATION_REQUIRED]
- [ ] `refresh-sections` mode delivers `unavailable-producer preservation`: given a producer that fails its re-capture, expects that section byte-unchanged in the file, an unavailable line naming it, and an indeterminate outcome [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect RED: the section-refresh behaviors fail (tests, fixtures, and commands are selected at execution from repository evidence) [class: REPOSITORY_TEST]
- [ ] Write minimal implementation [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN [class: REPOSITORY_TEST]
- [ ] Commit: `feat: refresh staled baseline sections from a diff range` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Landing-tail advisory rider

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/land_squash.sh`
- `scripts/test_land_squash.py`
- `scripts/machinery_registry.json`

Primary class anchors:
- `prevent_landing_phantoms` in `scripts/land_squash.sh`
- `emit_outcome` in `scripts/land_squash.sh`

- [ ] The rider delivers `post-reconcile refresh`: given a completed landing whose diff intersects a controlling input and whose landing-tail reconcile succeeded, expects the rider to invoke the refresh mode over the landing's diff range after the landing-tail reconcile completes and before the final `OUTCOME:` line, print one advisory line naming each refreshed section, and leave the landing outcome unchanged [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: the rider never acquires, holds, or releases a lock: its placement is post-swap inside the helper (`land-worktree` releases the merge lock at process exit; `land`'s caller-held release stays the caller's) [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a refresh-mode failure, expects exactly one warning line naming the mode's outcome and the landing still completing with its original outcome [class: IMPLEMENTATION_REQUIRED]
- [ ] The rider delivers `absent-baseline skip`: given no baseline file at the resolved maintenance state home, expects a silent skip with no warning and no invocation [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given a landing whose reconcile did not complete cleanly, expects the rider to skip the refresh with one advisory skip line rather than compute digests over a stale tree [class: IMPLEMENTATION_REQUIRED]
- [ ] The baseline mechanism's registry row note gains the rider arm with its admission line (warning-only; incident: the origin row; expected catch every multi-landing evening; false-positive cost one partial render per touching landing; review date 2027-02-20) [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect RED: the rider behaviors fail at the task point (the mode from Task 1 exists; the rider wiring does not) [class: REPOSITORY_TEST]
- [ ] Write minimal implementation [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN [class: REPOSITORY_TEST]
- [ ] Commit: `feat: refresh staled baseline sections as a landing-tail advisory` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Consumption-evidence form in the classification surfaces

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/plans/plan-quality-gate.md`
- `agents/skills/execute-plan/implementation-loop.md`

Primary class anchors:
- `Known-red baseline classification` in `agents/skills/plans/plan-quality-gate.md`
- `Producer red-line reads` in `agents/skills/execute-plan/implementation-loop.md`

- [ ] The classification clause delivers `evidence form`: given a validation-battery or review-deferral classification of a baseline-listed red, expects the deferral line to name the baseline section identity (the section digest or the file's generated_at) the way receipts name digests [class: IMPLEMENTATION_REQUIRED]
- [ ] The two implementation-loop pointer passages carry the same evidence-form naming in their own wording [class: IMPLEMENTATION_REQUIRED]
- [ ] The fail-open sentences in the touched prose stay byte-identical (absent, unreadable, unavailable, and stale arms unchanged) [class: REPOSITORY_TEST]
- [ ] Pins reconciliation: every pins-suite literal overlapping a touched span is grepped beside its provenance comment and reconciled in the same edit; the pins suite passes [class: REPOSITORY_TEST]
- [ ] The byte-budget gate passes over the touched skill files, paying any cap pressure with an equivalent in-change deletion [class: REPOSITORY_TEST]
- [ ] Commit: `docs: name the baseline section in baseline-citing classifications` [class: IMPLEMENTATION_REQUIRED]

## Documentation Impact Assessment

No docs/ surface carries this mechanism's operator contract: the classification clause in the plans skill and the implementation-loop pointers are the operative homes and are edited by Task 3. No README or workflow-doc update applies.

## Disposition of migrated backlog items

- Former backlog item: docs/history/backlog/2026-11-20-known-red-baseline-stales-under-landing-traffic.md (deleted in this disposition commit; per-item files close by deletion)
- Resolution: superseded by the landed lean cause fix under plan docs/history/plans/2026-11-22-simple-concurrency-model.md (landed 2026-11-22; its Task 2 deleted machinery_inventory.py and the known-red baseline protocol, this plan's whole Surface and producer set). The freshness rider and consumption-evidence duty this plan prescribed have no remaining subject: the baseline machinery they extend no longer exists, and the plan's own cause resolution (the header's Cause evidence line, with Resolution: lean) names that deletion as the chosen lean option. Executing the tasks would resurrect deleted machinery, which the meta freeze forbids. The plan is archived as resolved-by-superseding-landing under that superseding plan, which remains at its living plans-root path with a stale `Executed: no` header pending its own closeout (noted 2026-11-23).
