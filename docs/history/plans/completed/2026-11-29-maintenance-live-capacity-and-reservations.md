# Plan: maintenance fleet admission separation (live capacity, retained claims, reservations)

Backlog origins (scope of record):
- docs/history/backlog/2026-11-28-maintenance-idle-capacity-misclassified.md

Driving force: efficiency + automation
Surface: agents/skills/maintenance/guards.md, agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-11-28-fleet-admission-separation-recurrence.md
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-maintenance-live-capacity-and-reservations-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 3h total, largest task 1h
Executed: yes (ba3687950 pre-squash tip)

## Terms

- fleet: the small set of concurrent maintenance children (execution, authoring, audit, re-triage) the operator approves, three at most.
- live worker: a child session of the agent runtime the deciding turn itself runs under, corroborated by in-flight evidence (a pending children[] entry with terminal-evidence absent, or a claim worktree with fresh committed activity bound to an active session of that same runtime).
- runtime: one agent family (zcode, codex, claude) running its own independent fleet; admission evidence binds a counted worker to an active session of the current runtime, so a head count of registered worktrees never establishes runtime ownership.
- retained claim: a claim branch or worktree protecting unlanded cargo (a finished or stalled run's kept branch); it protects work and occupies its own target, but is not a live worker.
- future reservation: an automation armed to start later (an armed clocked child); it holds its own target and its spacing window, and occupies no child slot now.
- confirmed inactive: a claim surface whose inactivity is confirmed by reads (no fresh commit over the staleness bar, no pending entry naming it, no live manifest), so it leaves live capacity while its claim protection stands.
- uncertain ownership: a claim surface that reads neither confirmed inactive nor corroborated live; it keeps an evidence-backed capacity hold until a read resolves it.
- same-target hold: the existing collision hold that keeps a second dispatch off a target another child, claim, or armed carrier already owns; unchanged by this plan.
- Armed-arm spacing: the existing spacing bind for clocked launches; unchanged by this plan.

## Why

The fleet-cap admission reads a retained worktree and a future armed carrier as current-worker evidence, so certified unclaimed work idles while the turn reports a full fleet, witnessed twice on 2026-11-28 at 20:03 and 20:15.

## Gist & Examples

TLDR: fleet admission counts only corroborated live workers of the current runtime, so retained claims keep their protection and future launches keep their spacing without idling present picks, because efficiency wants the approved allowance actually used.

Before: one child finishes; a retained worktree from a landed run and an armed future carrier still count as busy; the turn reports the fleet full; a queued certified plan waits for a night that never picks it (the 20:03 record counted four registered worktrees with no third live peer; the 20:15 record held a pick on a future-carrier hold beside a spare slot).

After: the same turn recounts admission from live workers only: a pending child with no terminal evidence counts once; a worktree counts only when its fresh activity is bound to an active session of the deciding turn's own runtime; a confirmed-inactive retained claim leaves capacity while keeping its target hold; an armed future carrier holds only its own target plus spacing; an uncertain surface keeps a recorded hold. A distinct present pick proceeds when live capacity, distinct ownership, and quota fit allow, even with a generic future carrier armed.

## Outcome

The maintenance lanes use the operator-approved concurrency when live workers allow it, without weakening target protection or launch spacing.

- Live fleet admission counts corroborated live workers of the current runtime only, deduplicated, with confirmed-inactive retained claims excluded and uncertain surfaces held with recorded evidence.
- Retained claims keep their target protection; future reservations keep their spacing and their same-target holds; both stop blocking distinct present picks by capacity alone.
- Replaying the 20:03 and 20:15 records exposes each lane's actual blocker independently, so a future idle read names its true hold.
- Unit caps, stops, mode binding, audit exclusivity, and landing serialization stay intact.

Gate delta: net rewording of the existing fleet-cap admission input and the widened occupancy classification in the named guard and decision clauses; -0 refusals (the same-target hold, the Armed-arm spacing bind, and every existing refusal class stay; the change is to what feeds the capacity count, not to any refusal's existence); +0 fields and +0 machinery (no new guard, state field, liveness database, or cleanup action; the admission reads only existing surfaces: pending children[] entries, git worktree list, branch activity, manifests, and the runtime the turn already knows); the lean claim: net non-test harness lines at or below zero, every added admission sentence paid by the deletion or narrowing of the conflated counting sentence it replaces.

## Assumptions

- assume the three runtime families (zcode, codex, claude) run independent fleets and the deciding turn scopes admission to its own runtime; basis: the operator answer's verbatim direction ("only workers for the current agent shall be considered... all 3 should be considered independent so only head count by worktrees won't do").
- assume fail-closed treatment for uncertain ownership (an unresolvable surface keeps its capacity hold) while only confirmed-inactive surfaces leave capacity; basis: the entry's "keep an evidence-backed hold on uncertain ownership" and the misread witnesses being confirmed-inactive retained claims, not uncertain ones.
- assume an armed future carrier keeps every existing hold it owns today except the generic lane-wide occupancy reading: its same-target hold and its spacing bind stay byte-intact; basis: the rejected alternative "treat every armed one-shot as harmless" and the witnessed same-slot collisions.
- assume the campaign and child-dispatch machinery reads the same admission clause; basis: the rework is a rewording of the shared counting sentence, not a per-caller special case.

Decision points requiring a grill: none remain.

## Standing constraints

- Clear technical English per docs/AGENTS.md; no em dashes in task-prescribed text.
- The rework adds no machinery and no net non-test harness lines: every insertion into a guard or decision file is paid inside the same file by deleting or narrowing the conflated wording it replaces.
- The skill text anti-growth rules apply: land the rule, name the home, pay for growth (the repo byte-budget gate is the enforcing instrument).

## Evaluation Criteria

**Quality dimensions:**
- correctness: after the rework, a recorded replay of the 20:03 decision admits the queued plan (the retained worktrees read confirmed inactive) and a replay of the 20:15 decision dispatches the distinct present pick past the future-carrier reservation, each replay naming the true blocker per lane and runtime.
- safety: every unchanged protection still holds: same-target collisions refuse, Armed-arm spacing binds clocked dispatches, audit exclusivity and landing serialization stand, and an uncertain surface never silently frees capacity.
- simplicity: the admission wording states the three concepts (live worker, retained claim, future reservation) once in guards.md and decisions.md references it, with no duplicated counting sentence.
- durability: the byte-budget gate reports no blocking breach and the rework's net non-test harness lines are at or below zero.

**Done when:**
- The reworked clauses pass the repository's required suites and the replay verification records both witnessed decisions' new dispositions.
- The byte-budget gate reports zero blocking breaches for both edited files.

**Ship when:**
- The next evening fleet reads capacity from live workers only and a queued certified plan dispatches into a genuinely free slot (operational observation; no checklist item).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- agents/skills/maintenance/guards.md (Tasks 1, 2)
- agents/skills/maintenance/decisions.md (Task 3)

**Tests:**
- The repository suites that pin the maintenance guard and decision text (execution-selected; review-only here)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- The fleet cap's numeric value and the audit/re-triage exclusivity sentences; reason: the operator-approved cap and exclusivity bounds are deliberate and this plan rewords admission inputs only.
- The merge landing lock and done-lock clauses; reason: landing serialization is explicitly out of the rework's scope.

## Validation Commands

Preamble (authoring-time record): the pinned pre-round checks ran before round 1: the no-em-dash gate over the plan bytes (bash scripts/check-no-em-dash.sh added-lines --base main, exit 0), the public-hygiene scan (bash scripts/scan-public-hygiene.sh, exit 0), and the structural pre-round check (python3 scripts/plan_readiness.py --pre-round, exit 0). The pins suite is not run: its script was deleted repository-side by commit e7abdec40 (known drift, recorded, not a gate).

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1
if grep -q "count of live children reaches" agents/skills/maintenance/guards.md; then echo "stale conflated counting sentence survives"; exit 1; fi
grep -q "live worker" agents/skills/maintenance/guards.md || { echo "admission rework missing"; exit 1; }
grep -q "retained claim" agents/skills/maintenance/guards.md || { echo "retained-claim separation missing"; exit 1; }
grep -q "future reservation" agents/skills/maintenance/guards.md || { echo "reservation separation missing"; exit 1; }
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check || exit 1
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 scripts/run_required_test_suite.py --workers 8 --suite-timeout 285 || exit 1
```

### Task 1: Rework the Fleet cap arm's admission input

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- agents/skills/maintenance/guards.md

Primary class anchors:
- `Fleet cap` arm in agents/skills/maintenance/guards.md

- [x] The Fleet cap arm counts live workers only: given the fixed-order guard pass over a fresh listing and state read, expects the capacity count to include a pending children[] entry whose completion evidence is absent and a claim worktree whose fresh activity binds to an active session of the deciding turn's own runtime, deduplicated to one count per worker [class: IMPLEMENTATION_REQUIRED]
- [x] Confirmed-inactive retained claims leave capacity: given a claim worktree with no fresh commit over the staleness bar, no pending entry, and no live manifest, expects it excluded from the count while its branch-claim target hold stands [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a claim surface that reads neither confirmed inactive nor corroborated live, expects the arm to keep a capacity hold with the unresolved evidence recorded [class: IMPLEMENTATION_REQUIRED]
- [x] Runtime scoping is stated: given a worktree or session produced by a different runtime family than the deciding turn's, expects it excluded from this turn's live count unless its runtime records corroborate it as live [class: IMPLEMENTATION_REQUIRED]
- [x] The insertion is paid: given the reworked arm, expects the conflated counting sentence it replaces deleted or narrowed so the file's net non-test harness lines stay at or below zero [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `feat: count fleet admission from corroborated live workers only`

### Task 2: Rework the widened occupancy semantics for future reservations

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- agents/skills/maintenance/guards.md

Primary class anchors:
- `Widened arm` in agents/skills/maintenance/guards.md

- [x] An armed future carrier holds its own target and spacing only: given an armed one-shot with an underivable or distinct target inside the spacing window, expects the widened classification to stop reading it as generic lane-wide occupancy, while the same-target hold and the Armed-arm spacing bind stay byte-intact [class: IMPLEMENTATION_REQUIRED]
- [x] The not-visible fail-safe keeps its strength: given an armed record whose prompt is not visible in full or carries no repository containment, expects the existing busy reading unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] The scenarios table stays truthful: given the reworked arms, expects each recorded scenario (retained inactive claim, ambiguous peer, real full fleet, distinct pick finishing before a generic carrier, pick overlapping its fire, same-target collision) to resolve to its stated disposition [class: REPOSITORY_TEST]
- [x] Commit: `feat: hold future reservations to their own target and spacing`

### Task 3: Consolidate the decisions-side carrier wording to reference the admission home

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- agents/skills/maintenance/decisions.md

Primary class anchors:
- `Quota-state-aware carrier-selection rule` in agents/skills/maintenance/decisions.md

- [x] The carrier-selection and D2 preamble wording references the reworked admission instead of restating a count: given the decisions-side clauses that read fleet capacity, expects them to reference guards.md's live-worker admission (the single home) and to decide a presently available in-session unit on distinct ownership and quota fit before a future carrier's fire time [class: IMPLEMENTATION_REQUIRED]
- [x] The insertion is paid in decisions.md: given the reworked clauses, expects the restated counting wording deleted or narrowed so the file's net non-test harness lines stay at or below zero [class: IMPLEMENTATION_REQUIRED]
- [x] Commit: `refactor: reference the fleet admission home from the decision clauses`

### Task 4: Replay verification over the witnessed records

Context surface: the plan's Terms, this task, and ## Standing constraints; referenced, never restated.

Files:
- agents/skills/maintenance/guards.md
- agents/skills/maintenance/decisions.md

Primary class anchors:
- `Fleet cap` arm in agents/skills/maintenance/guards.md

- [x] The replay verification records both witnessed decisions under the reworked rules: given the 20:03 record's inputs (four registered worktrees, no third live peer, a queued certified plan) and the 20:15 record's inputs (two live peers, a spare slot, a future-carrier hold, a quota-fit defer), expects a written replay (session record or validation transcript) showing per lane and runtime the actual blocker the reworked admission now names [class: REPOSITORY_TEST]
- [x] Run the Validation Commands block green: the stale-sentence sweep passes, the budget gate reports zero blocking breaches, and the required suite passes [class: REPOSITORY_TEST]
- [x] Commit: `test: replay the witnessed idle-capacity decisions under the separated admission`
