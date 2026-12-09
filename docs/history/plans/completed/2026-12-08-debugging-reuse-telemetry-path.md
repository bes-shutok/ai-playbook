# Plan: Trace the Working Telemetry Route Before Adding a Second Path

Backlog origin: docs/history/backlog/2026-12-08-debugging-reuse-telemetry-path.md
Driving force: code-quality
Surface: agents/skills/systematic-debugging/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/systematic-debugging/SKILL.md:80, 6f228dec0, docs/history/backlog/2026-12-08-debugging-reuse-telemetry-path.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-12-08-plan-review-debugging-reuse-telemetry-path-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.25h total, largest task 0.25h
Executed: yes (8ef609e5334f8304ee5a7c026d806df846ec76cc)

## Terms

- `trace-first comparison`: inspecting the working telemetry route end to end before recommending a repair route.
- `add-first framing`: the replaced step 4 opener that directs adding diagnostic instrumentation before comparing repairs.
- `active route`: the telemetry path an integration already uses to reach the output and collection points.
- `separate route`: a new, parallel telemetry path added beside the active route.
- `bridge`: a component that forwards events from one logging interface to another.
- `active provider`: the logging provider the integration currently binds to.
- `end-to-end event`: one event followed from its emission through to the central log store.
- `local output`: what the process writes locally (its own file or stream).
- `collected output`: what the central log store actually receives.
- `reuse case`: a scenario where a working application logger exists and the bridge is viable.
- `isolation case`: a scenario where sensitive content or isolation needs justify a separate route.

## Why

The guidance tells the author to add instrumentation before comparing repair routes. Integrations gain a second telemetry path while the working path goes unexamined. The witnessed failure spent a deployment cycle on a route one traced event would have ruled out.

## Gist & Examples

TLDR: replace the add-first framing in Phase 1 step 4 with trace-first comparison (driving force: code-quality).

**Before (today):** Step 4 opens with "BEFORE proposing fixes, add diagnostic instrumentation". A split between client logs and the application logger gains a separate diagnostic file first. A local test writes DEBUG, but the deployed startup event never reaches the central log store.

**After (this plan):** The same step opens with trace-first comparison. The author traces the active dependency and provider, runs one end-to-end event through collection, and compares routes before recommending a repair. A bridge is permitted when it works with the active provider. A separate route needs compatibility, data handling, or isolation grounds.

## Outcome

Debugging guidance compares repair routes before recommending one, so a working telemetry route is reused unless isolation requires a separate path.

- Phase 1 step 4 directs tracing the active dependency and provider to the output and collection points before any fix.
- One end-to-end event through collection distinguishes local output from collected output inside the same step.
- The step states the bridge conditions and the separate-route grounds, and keeps the existing boundary checks.

Gate delta: none (no refusal class, gate, fence, schema field, or review-layer step added or removed).

## Assumptions

- assume the example block and the "This reveals" line stay byte-unchanged; basis: the entry says replace text within the existing step and keep boundary checks.
- assume the add-first framing predates this repository's history; basis: 6f228dec0 is the initial import that carried the framing.
- assume a net-zero line replacement satisfies the lean claim; basis: lean-check counts harness lines, and two merged checklist lines pay for two added comparison lines.
- assume the surface file passes the text gates at baseline; basis: the em-dash gate passes. The one over-25 sentence is pre-existing, so only the delta binds.
- assume deleting the run-once and analyze tail lines is part of replacing the add-first flow. The boundary checks survive in merged form, so the origin delete option is not violated.
- assume no consumer test pins the replaced wording; basis: no file under scripts/ greps "add diagnostic instrumentation".

Decision points requiring a grill: none remain.

## Standing constraints

- Wrap every agent-initiated Python command in `scripts/py_guard.sh` and run repo-local scripts with plain `python3`.
- Never edit aliased runtime twins before landing; verify them with `cmp` after landing.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the replaced step states the trace-first sequence, the end-to-end check, the bridge conditions, and the separate-route grounds once each (all five clauses count-pinned).
- Regression safety: the example block and the "This reveals" line are byte-unchanged; net line delta on the file is zero.
- Text hygiene: zero em-dashes and zero new sentences over 25 words (gated by validation commands 5 and 3c).

**Done when:**
- The stale add-first framing phrase is absent from the file.
- All positive-presence pins in `## Validation Commands` pass.
- `git diff --numstat` shows net zero lines on the file.
- All gates in `## Validation Commands` exit 0.

**Ship when:**
- None: the change is repository-local skill text with no deployed surface and no external release condition.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/systematic-debugging/SKILL.md` (Task 1); frozen: every section and step outside the step 4 replacement region named in the task; reject any review finding that touches them

**Tests:**
- none

**Plan-related extension:** implementation and review may change unlisted files when causally related to this plan. A finding is in scope when it completes a task, fixes a regression, or aligns a changed contract. Drop weak or speculative links as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/history/backlog/2026-12-08-debugging-reuse-telemetry-path.md`; deleted only in the archive commit per the plans lifecycle
- other skills' debugging or instrumentation guidance; separate surfaces with their own review history
- the Red Flags, Common Rationalizations, and Quick Reference sections; untouched by this plan

## Validation Commands

Validation preamble (authoring-time baselines at HEAD `941142ad5`, 2026-12-08):
- the em-dash gate on the surface file passes (0 hits).
- the sentence-length report shows 1 over-25 sentence, pre-existing; the delta rule binds, not the whole-file gate.
- the hygiene scan passes.
- the stale-phrase grep is RED at baseline; the framing and clause pins are RED at baseline. The boundary-check pins are also RED at baseline (the merged forms exist only after Task 1) and flip GREEN when Task 1 lands.
- `scripts/py_guard.sh python3 scripts/plan_readiness.py --pre-round <this plan>`: `ready`, `OUTCOME: pass` (recorded 2026-12-08 pre-round).

```bash
REPO="$(git rev-parse --show-toplevel)"
(
  cd "$REPO"

  # 1. Stale add-first framing is gone (expected RED until Task 1)
  grep -qF "add diagnostic instrumentation" agents/skills/systematic-debugging/SKILL.md \
    && { echo "stale add-first framing still present" >&2; exit 1; }

  # 2. Trace-first framing and comparison clauses present
  grep -qF "trace the active route, then compare repair routes" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing trace-first framing" >&2; exit 1; }
  grep -qF "Trace the active dependency and provider to the output and collection points" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing trace clause" >&2; exit 1; }
  grep -qF "local output is not collected output" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing end-to-end event clause" >&2; exit 1; }
  grep -qF "Compare an existing route with a separate route before recommending a repair" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing route comparison clause" >&2; exit 1; }
  grep -qF "Use a bridge only when its direction and dependencies work with the active provider" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing bridge condition clause" >&2; exit 1; }
  grep -qF "keep existing filtering and data controls" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing controls clause" >&2; exit 1; }
  grep -qF "justify a separate route" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing separate-route grounds clause" >&2; exit 1; }

  # 3. Existing boundary checks preserved (merged form; GREEN only after the edit)
  grep -qF "Log what data enters and exits component" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing boundary log check" >&2; exit 1; }
  grep -qF "Verify environment/config propagation and check state at each layer" agents/skills/systematic-debugging/SKILL.md \
    || { echo "missing propagation and state checks" >&2; exit 1; }

  # 3b. Core clauses appear exactly once each
  for PIN in \
    "Trace the active dependency and provider to the output and collection points" \
    "Compare an existing route with a separate route before recommending a repair" \
    "Use a bridge only when its direction and dependencies work with the active provider" \
    "local output is not collected output" \
    "justify a separate route"; do
    C="$(grep -cF "$PIN" agents/skills/systematic-debugging/SKILL.md)"
    [ "$C" -eq 1 ] || { echo "pin count for $PIN is $C, expected 1" >&2; exit 1; }
  done

  # 3c. Sentence-length delta: the file keeps exactly its one pre-existing over-25 sentence
  OVER25="$(scripts/py_guard.sh python3 scripts/check_sentence_length.py \
    agents/skills/systematic-debugging/SKILL.md 2>/dev/null | awk '/over 25 words/ {print $8}')"
  [ "$OVER25" = "1" ] || { echo "over-25 sentence count changed: $OVER25" >&2; exit 1; }

  # 4. Lean: net zero lines on the skill file
  ADDED="$(git diff --numstat HEAD -- agents/skills/systematic-debugging/SKILL.md | awk '{print $1}')"
  REMOVED="$(git diff --numstat HEAD -- agents/skills/systematic-debugging/SKILL.md | awk '{print $2}')"
  [ "$ADDED" = "$REMOVED" ] || { echo "net lines must be zero, got +$ADDED/-$REMOVED" >&2; exit 1; }

  # 5. Text gates
  CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file \
    agents/skills/systematic-debugging/SKILL.md \
    || { echo "em-dash check failed" >&2; exit 1; }
  bash scripts/scan-public-hygiene.sh \
    || { echo "public hygiene scan failed" >&2; exit 1; }

  # 6. Lean claim (merge-base matches land_squash.sh)
  BASE_SHA="$(git merge-base main HEAD)" \
    || { echo "merge-base main HEAD failed" >&2; exit 1; }
  scripts/py_guard.sh python3 scripts/cause_check.py lean-check \
    --repo . --base "$BASE_SHA" --head HEAD \
    --plan docs/history/plans/2026-12-08-debugging-reuse-telemetry-path.md \
    || { echo "lean-check failed" >&2; exit 1; }
)
```

### Task 1: Replace the add-first framing in Phase 1 step 4 with trace-first comparison

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/systematic-debugging/SKILL.md`

Primary class anchors:
- `Phase 1: Root Cause Investigation` in `agents/skills/systematic-debugging/SKILL.md` (step 4 region only; the fenced example and the "This reveals" line are byte-frozen)

Review tier: L

Apply the exact replacements in the fenced block below, inside the step 4 region only. `[class: IMPLEMENTATION_REQUIRED]`

```
REPLACE LINE:   **BEFORE proposing fixes, add diagnostic instrumentation:**
WITH:           **BEFORE proposing fixes, trace the active route, then compare repair routes:**

REPLACE LINES:     - Log what data enters component
                   - Log what data exits component
                   - Verify environment/config propagation
                   - Check state at each layer
WITH:              - Log what data enters and exits component
                   - Verify environment/config propagation and check state at each layer

REPLACE LINES:   Run once to gather evidence showing WHERE it breaks
                 THEN analyze evidence to identify failing component
                 THEN investigate that specific component
WITH:            Trace the active dependency and provider to the output and collection points
                 Run one end-to-end event that already reaches collection; local output is not collected output
                 Compare an existing route with a separate route before recommending a repair
                 Use a bridge only when its direction and dependencies work with the active provider, and keep existing filtering and data controls
                 Name the grounds that justify a separate route: compatibility, data handling, or isolation
```

- [x] Apply the three replacements exactly as the fenced block prescribes, and touch nothing else in the file. Each WITH line takes the leading indentation of the lines it replaces. The fenced labels pad to a shared column; the text after the indentation is the line content. `[class: IMPLEMENTATION_REQUIRED]`
- [x] Wording check, reuse case: a reader with a working application logger reads the step as permitting the bridge before any separate route is created. `[class: REPOSITORY_TEST]`
- [x] Wording check, isolation case: a reader whose events carry sensitive content reads the step as justifying the separate route through the named grounds. `[class: REPOSITORY_TEST]`
- [x] Run -> expect RED before the edit: validation command 1 fails on the stale framing. Expect GREEN after: every gate exits 0 with net zero lines. `[class: REPOSITORY_TEST]`
- [x] Commit: `docs: make Phase 1 step 4 compare telemetry routes before adding instrumentation` `[class: IMPLEMENTATION_REQUIRED]`

## Disposition

Executed 2026-12-09 by sess_3df84a60-8404-47c1-960a-cd57afbb502a (in-session Unit 5, worktrees placement, branch exec/debugging-reuse-telemetry-path-t1 off ed7b5c553). Task 1 landed 8ef609e5334f8304ee5a7c026d806df846ec76cc: the three fenced replacements applied exactly (numstat 9/9 net zero, frozen surfaces byte-identical, all validation gates green; the gate-6 lean-check ran binding post-commit over ed7b5c553..8ef609e53). Step 1.2b: 1 round, verdict backlogged-candidates, backlog none; F1 (gate-6 pre-commit vacuity) discharged by the binding post-commit re-run; F2 (coined terms undefined on the skill surface) adjudicated RELATED per backlog admission precedence, dropped as not important now, recorded in the review records only. Phase 3 r1: focused docs-only panel (contract-docs + correctness-completeness), 0 blocking, 1 Low related-dropped (the F2 subject), verdict ready; record 2026-12-08-debugging-reuse-telemetry-path-code-review-r1.md, exec note 2026-12-08-plan-review-debugging-reuse-telemetry-path-exec-r1.md. Learn: lesson #648 captured at the task boundary; corpus commit bc120a432 at the r1 review-iteration boundary. The run paused at the Phase 3 r1 worker-completion point on operator order and resumed 09:00 by automation-f23c93ec-3755-41a7-918a-c6d14e450421.
