# Plan: Interleave authoring service into exec-lane wait windows

Backlog origin: docs/history/backlog/2026-12-06-dual-session-wait-windows-idle-authoring-lane.md
Design input: docs/history/prompts/plan/2026-12-06-dual-wait-window-authoring-interleave.md
Driving force: efficiency
Surface: agents/skills/maintenance/decisions.md (Step 3, one duty bullet beside the in-session authoring chaining bullet)
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-12-07-dual-wait-lean-net-growth.md
Cause evidence: docs/history/backlog/2026-12-06-dual-session-wait-windows-idle-authoring-lane.md, docs/history/plans/completed/2026-09-24-p57-per-execution-worktree-isolation.md, agents/skills/maintenance/decisions.md:15
Lean claim: no machinery. The duty clause reorders existing duties (it re-runs the existing authoring lane decision at wait-window boundaries) and adds no gate, validator, lock, ledger, carrier primitive, or scheduler surface; the interleaved unit is the existing in-session authoring child entry shape and passes the full authoring guard set unchanged.
Execution budget: 1h total, largest task 30m
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-dual-wait-window-authoring-interleave-r*.md
Executed: yes (24ee9bdf9; plan review r2 ready=yes 0 blocking at acf1b2b4c; exec review r1 ready=yes 0 blocking at aa6c690aa; the landing lean-check net +1 sanctioned by the operator answer of 2026-12-07, question docs/history/questions/2026-12-07-dual-wait-lean-net-growth.md)

## Terms

- **Wait window**: an exec-lane background validation span (load runs, reproduction attempts, full-file suite runs) inside an in-session execution serving unit; the session waits on its completion while its own wall-clock spends.
- **Interleave**: serving authoring work inside such a span instead of waiting: at the window's start, re-run the authoring lane decision and, when it resolves an eligible entry, serve that entry in-session before the execution unit's landing phase.
- **In-session authoring child entry shape**: the existing scheduler-state recording shape for authoring served in-session (a `children[]` entry with kind `author` and `mode: in_session`), unchanged by this plan.

## Why

An in-session dual unit serializes its lanes at unit boundaries: an exec-lane validation window blocks the authoring lane for its whole wall-clock span. Witnessed 2026-12-06: a required-suite execution ran eight induced-load full-file runs across roughly nine minutes plus a proof window while six unclaimed eligible plan-lane entries waited and the primary window read 67-83 percent used (the origin row, whose reason field carries the run's numbers; the reproduction log docs/tmp/grouping-flake-repro-20261206.log is an untracked docs/tmp run artifact). The serialization shape predates the ceilings: the in-session dispatch legs landed with the per-execution worktree isolation plan (docs/history/plans/completed/2026-09-24-p57-per-execution-worktree-isolation.md) and the carrier-selection ordering plan (docs/history/plans/completed/2026-09-26-p64-execution-lane-liveness-long-session-continuity.md), both written for one-lane sessions, and the dual-mode text selects lanes per decision, never mid-unit, so nothing licenses interleaving (the lane-decision text, agents/skills/maintenance/decisions.md Step 3). T1 fired (146 matching cause_check rows over the touched surfaces, threshold 3); the cause pass resolves lean: the smallest arm is a wait-window duty clause reusing the existing authoring lane decision, not a new lane or scheduler surface.

## Gist & Examples

TLDR: one duty bullet in the Step 3 lane-decision text makes an exec-lane background validation wait window an authoring-lane decision point: re-run the authoring decision there and serve the most urgent eligible entry in-session, completing it before the exec unit's landing phase.

**Before:** an in-session execution serving unit treats its own background validation waits as unit-internal dead time; the authoring lane's eligible entries wait out the exec lane's wall-clock validation time on a session with quota and context headroom.

**After:** at each wait window's start the serving session re-runs the full authoring lane decision (urgency ordering, D2, guards) and serves the most urgent eligible entry in-session under the existing in-session authoring child entry shape; a deferring decision records its reason and waits.

**Edge cases:** the merge landing lock, the done lock, and audit-lane exclusivity hold unchanged; the picked entry's own guard set applies in full; an interleaved entry completes before the execution unit's landing phase; no pause conditions and no removals or simplifications are carried (the duty reorders existing duties and adds no gate, validator, lock, ledger, or required ceremony, so the machinery admission fields are not required and are not carried).

## Outcome

A dual-mode session executing a plan no longer idles the authoring lane during exec-lane background validation windows: eligible authoring work is served inside the waits, under the same guards and recording shape as any in-session authoring unit.

## Assumptions

- The lane-decision text (decisions.md Step 3) is the operative home both lanes read for in-session decisions; a duty clause there governs the serving session without a second copy in the execution or authoring templates.
- The existing authoring guard set (Step 2 guards, G1/G2/G3 family, fleet cap, audit exclusivity) is already sufficient for mid-unit service; no new guard is needed.
- The wait-window boundary is decidable in-session (a launched background validation span's start), so the duty needs no timer, carrier, or scheduler primitive.

## Standing constraints

- Single home: the duty clause lives only in agents/skills/maintenance/decisions.md Step 3; no copy in template-execution.md or template-authoring.md.
- No machinery: no gate, validator, lock, ledger, carrier, timer, or scheduler surface; the clause binds by reference to the existing urgency ordering, D2, and the guards.
- The integrity boundaries are restated as unchanged holds, never weakened: the merge landing lock, the done lock, audit-lane exclusivity, the picked entry's own guard set, and the landing-phase completion order.
- Test posture: focused suites only; the validation block uses targeted greps and the budget gate, never the full inventory.
- Payment: the growth is one bullet (~900 bytes) into decisions.md, which the budget gate reports under its ceiling (blocking class 100000 bytes; the 71680 figure is the advisory pilot target); the gate run stays in the validation block as posture evidence.

## Evaluation Criteria

- **Presence and single-homing**: the duty bullet exists exactly once in decisions.md Step 3 and nowhere else in the maintenance modules; it names the wait-window trigger, the full-decision re-run, the in-session child entry shape, the unchanged integrity holds, and the landing-phase completion order.
- **No machinery**: the clause adds no gate, validator, lock, ledger, or carrier primitive; its only references bind to existing text.
- **Posture**: em-dash, hygiene, and budget gates pass; every other Step 3 bullet and the Step 3 heading are byte-identical to base.

**Done when:** the duty clause landed with its single home; the validation block passes; `git diff` names only agents/skills/maintenance/decisions.md (plus this plan's own artifacts).

**Ship when:** none. Repository-internal operative-text reorder only.

## Review Scope

**Explicit must-fix:** findings on the edited duty clause are always in scope.

**Production code:** none changed.

**Documentation:**
- `agents/skills/maintenance/decisions.md` (Step 3, one duty bullet)

**Review-only contracts and tooling:**
- `docs/history/prompts/plan/2026-12-06-dual-wait-window-authoring-interleave.md` (design input, read-only)
- The maintenance module dir minus decisions.md (single-home witnesses, read-only)
- The Step 2 guards module (read-only context: the guard set the clause binds by reference)

**Tests:** none added.

**Plan-related extension:** a finding is in scope when it is causally related to the duty clause (a missing integrity hold, a weakened guard, a duplicated home, a machinery addition smuggled in); weak or speculative links drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- Editing the execution or authoring templates, the guards module, or any scheduler surface.
- Any gate, timer, carrier, or automation primitive for wait-window detection.

## Validation Commands

Run from the execution worktree before the first review round and at closeout.

```bash
REPO="$(git rev-parse --show-toplevel)" || exit 1
F="$REPO/agents/skills/maintenance/decisions.md"
test "$(rg -c -F 'Wait-window authoring interleave' "$F")" = "1" || { echo "duty bullet missing or duplicated" >&2; exit 1; }
BULLET="$(rg -F 'Wait-window authoring interleave' "$F")"
for token in 'wait window' 'authoring lane decision' 'urgency ordering' 'in-session authoring child entry shape' 'merge landing lock' 'done lock' 'audit-lane exclusivity' 'landing phase'; do
  rg -q -F "$token" <<<"$BULLET" || { echo "duty missing: $token" >&2; exit 1; }
done
test -z "$(rg -l -F 'Wait-window authoring interleave' "$REPO/agents/skills/maintenance" --glob '!decisions.md')" || { echo "duty duplicated outside its home" >&2; exit 1; }
BASE="$(git merge-base main HEAD)" || exit 1
test "$(git diff "$BASE"..HEAD -- agents/skills/maintenance/decisions.md | grep -cE '^\+[^+]')" -le 1 || { echo "more than one bullet line inserted" >&2; exit 1; }
CHECK_NO_EM_DASH_ALL=1 bash "$REPO/scripts/check-no-em-dash.sh" file "$F" || exit 1
PUBLIC_HYGIENE_REPO_ROOT="$REPO" bash "$REPO/scripts/scan-public-hygiene.sh" --files agents/skills/maintenance/decisions.md || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash "$REPO/scripts/py_guard.sh" python3 "$REPO/scripts/skill_text_budget.py" --check || exit 1
```

### Task 1: Add the wait-window authoring interleave duty to Step 3

Context surface: the plan Terms and Standing constraints; referenced, never restated.

Files:
- `agents/skills/maintenance/decisions.md`

Pre-edit byte census (run log): agents/skills/maintenance/decisions.md 46 lines, 76169 bytes, md5 082259e87703c06b429959a993a2febc; post-edit 46 lines +1 bullet (77124 bytes, measured), insertion at line 38 immediately after the In-session authoring chaining bullet.

- [x] Before the first edit, record the pre-edit byte census of agents/skills/maintenance/decisions.md in the run log. [class: REPOSITORY_TEST]
- [x] Insert one bullet in Step 3, immediately after the In-session authoring chaining bullet, named `Wait-window authoring interleave`, carrying: the wait-window trigger (an exec-lane background validation span inside an in-session execution serving unit), the full authoring lane decision re-run at the window's start (urgency ordering, D2, guards, never a shortcut), the in-session service of the most urgent eligible entry under the existing in-session authoring child entry shape, completion before the execution unit's landing phase, the unchanged holds (merge landing lock, done lock, audit-lane exclusivity, the picked entry's own guard set), and the deferral recording for a window whose decision defers. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation block; all gates pass. [class: REPOSITORY_TEST]
- [x] Commit: `docs: interleave authoring service into exec-lane wait windows (Step 3 duty)` [class: IMPLEMENTATION_REQUIRED]

## Rejected alternatives

- Rejected: a blocking gate that forbids an exec unit from starting while eligible authoring entries wait. Its witnesses are inside this repository only, which the admission protocol refuses (docs/history/plans/completed/2026-10-10-machinery-admission-protocol.md).
- Rejected: dispatching a clocked authoring child per wait window instead of interleaving in-session. Each dispatch costs an armed automation and an authoring child cannot serve prompt entries, which the entry duties bind in-session: agents/skills/maintenance/decisions.md
- Rejected: shortening exec-lane validations so waits disappear. The plan under execution prescribes the run counts as flake evidence; thinner proofs weaken the landing gate the rows witnessed failing (docs/history/backlog/2026-12-04-required-suite-grouping-test-flake-under-load.md).

## Disposition of question file

- Question file: docs/history/questions/answered/2026-12-07-dual-wait-lean-net-growth.md (asked and answered 2026-12-07; disposed to answered/ in this commit with its for: list pruned).
- Resolution: operator (header flipped from lean at the operator's answer of 2026-12-07); the operator's answer, verbatim: "Option 1 is fine, but we also have plans to reduce the file by extracting adr decisions to different files, yes?"
- Why the question existed: the landing lean check refuses any net non-test harness growth for a plan declared lean, and this plan's entire payload is one operative bullet in agents/skills/maintenance/decisions.md, so the refusal was by construction. The operator sanctioned the +1 growth (option 1); the header carries Resolution: operator with the question file as the Operator decision record, and the gate itself is untouched.
- Deciding commits: 86d9d237b (question recorded, header flipped) and this archive commit.
- Operator's aside, answered: the landed file-per-ADR extraction covers docs/maintenance/project-decisions.md (now a 12-line index over the docs/maintenance/adr/ tree), not agents/skills/maintenance/decisions.md, so it does not offset the +1 this plan adds; an extraction plan for decisions.md itself would be a separate authoring decision.
