# Plan: Resolve the directed interactive maintenance target before queue ranking

Backlog origin: docs/history/backlog/2026-12-05-maintenance-directed-target-before-queue.md
Driving force: reliability
Surface: agents/skills/maintenance/decisions.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-05-maintenance-directed-target-before-queue.md
Lean claim: no machinery added; decisions.md net operative-text delta paid by tightening in the same file; the directed-target arm composes the existing trigger-verb bindings and the Step 3 Urgency ordering at their existing boundaries
Plan review record: the review series .ai-playbook/reviews/2026-12-06-plan-review-maintenance-directed-target-before-queue-r*.md (the highest rN is authoritative, including any residual-findings list).
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (20d92f08b)

## Terms

- Directed target: the plan, prompt entry, or backlog item an interactive ask names by explicit repository path or by a clear reference to the immediately preceding plan or prompt of the same chat.
- Held target: a directed target whose branch or worktree a live peer claim holds, or which the Step 1 held filter names.
- Queue ranking: the Step 3 Urgency ordering over the candidate set that survives the lane's skips.

## Why

The Trigger verbs section binds the work type of an interactive ask, and the Step 3 Urgency ordering then ranks the eligible set; neither says when a target named in the chat limits that set, so a lane choice can launch a different subject than the requested one. The origin witnessed exactly that: an interactive authoring ask referred to the preceding investigation's plan, the turn ranked the queue and launched a different eligible prompt, and the parent retargeted the child before a wrong branch was claimed. The urgency rule from commit `5a5e9bac3` fixed untargeted ranking, and the execution continuation policy governs post-landing sequencing; neither supplies the missing directed-target resolution before the first launch.

## Gist & Examples

TLDR: the Trigger verbs section resolves the chat's directed target before any queue ranking, so an interactive ask works the named subject or, when the target is held or missing, reports its status by default (a deferral-class hold resolves per the User-directed override rule to a non-colliding target) instead of launching a different item ahead of the directed-target resolution (driving force: reliability).

Before: an interactive ask refers to the preceding investigation's plan; the turn ranks the queue by urgency and launches a different eligible prompt; the parent catches the mismatch and retargets the child mid-flight.

After: the same ask resolves the directed target first and works it through the existing claim and readiness checks; when the target is held or missing, the turn reports its status and authorizes nothing else by default (a deferral-class hold proceeds per the override rule to a non-colliding target); a bare open request still ranks all eligible work by urgency.

Edge cases: a target named by explicit path and a target named by a clear reference to the immediately preceding plan or prompt both resolve; a held target reports its status and does not authorize another item by default, while a deferral-class hold proceeds per the User-directed override rule to a non-colliding target, never onto the held target; a missing target reports the same way; open queue requests keep the full urgency ranking; a directed exec ask leaves a different untouched queue head retained for later turns; an unattended scheduler turn stays outside the arm (the section's own first line), so unattended selection and multi-plan continuation keep today's behavior; the existing readiness and branch-claim checks are unchanged.

## Outcome

An interactive ask with a directed target works that target first; an ask without one keeps today's urgency ranking.

- The Trigger verbs section carries the directed-target arm: an explicit path or a clear chat reference resolves before queue ranking, through the existing claim and readiness checks.
- A held or missing directed target reports its status and authorizes no other item by default; a deferral-class hold still resolves per the User-directed override rule (agents/skills/maintenance/guards.md), never proceeding onto the held target itself.
- The arm resolves ahead of the execution lane's queue-head read and held-candidate fall-through (an untouched queue head stays retained), bounds the candidate set the Step 3 Urgency ordering ranks with the ordering staying the ranking's single home, and composes with D1's ask-scope sentence (entry resolution beside the lane's stand-down scoping).
- No new state, gate, or tool is created; the arm narrows the existing selection rule's entry.

Gate delta: none unchanged; the arm composes existing surfaces (the trigger-verb bindings, the Urgency ordering, the branch-claim checks); no gate, validator, or refusal class is added, and the amended section stays the admission record.

Follow-up disposition rule: none; the change is self-contained and leaves no candidate leads.

## Assumptions

- The Trigger verbs section is the entry binding for interactive asks (basis: the section's own first line, read 2026-12-06).
- The Step 3 Urgency ordering ranks whatever candidate set survives the lane's skips (basis: decisions.md Step 3, read 2026-12-06).
- The witnessed retargeting corrected before any wrong branch was claimed, so no stale claim needs recovery (basis: the origin row's narrative, read 2026-12-06).

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the arm fires before queue ranking on every interactive ask, resolves both reference forms, and the held/missing report launches no substitute by default while a deferral-class hold resolves per the User-directed override rule to a non-colliding target, never onto the held target.
- simplicity: net operative-text growth is paid by tightening in the same file; no new surface is created.

**Done when:**
- The Trigger verbs section carries the directed-target arm: an interactive ask naming an explicit path or clearly referencing the immediately preceding plan or prompt of the same chat resolves that target before queue ranking, through the existing claim and readiness checks. [class: IMPLEMENTATION_REQUIRED]
- The arm states the held/missing disposition: the turn reports the target's status and authorizes no other item by default, while a deferral-class hold on the directed target still resolves per the User-directed override rule (agents/skills/maintenance/guards.md), never proceeding onto the held target itself. [class: IMPLEMENTATION_REQUIRED]
- The arm states the open-request rule: an ask with no directed target keeps the Step 3 Urgency ranking unchanged. [class: IMPLEMENTATION_REQUIRED]
- Payment lands in the same file: the net operative-text delta stays at or below zero bytes. [class: IMPLEMENTATION_REQUIRED]
- Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the budget gate. [class: REPOSITORY_TEST]
- Commit: `feat: resolve the directed interactive target before queue ranking`

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/decisions.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- The Step 3 Urgency ordering's ranking body; the arm composes it at its entry, never rewrites it.
- The Scheduling asks verb contract (AGENTS.md); timed asks already route there at entry.
- The execution continuation policy (Interactive continuation); post-landing sequencing is a different contract.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-06-maintenance-directed-target-before-queue.md
bash scripts/check-no-em-dash.sh added-lines --base main
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
```

### Task 1: Add the directed-target arm to the Trigger verbs section

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/maintenance/decisions.md`

Primary class anchors:
- The Trigger verbs section of `agents/skills/maintenance/decisions.md`

- [x] The section carries the directed-target arm before any queue ranking: an interactive ask naming an explicit path or clearly referencing the immediately preceding plan or prompt of the same chat resolves that target first, through the existing claim and readiness checks. [class: IMPLEMENTATION_REQUIRED]
- [x] The arm states the held/missing disposition: the turn reports the target's status and authorizes no other item by default, while a deferral-class hold on the directed target still resolves per the User-directed override rule (agents/skills/maintenance/guards.md), never proceeding onto the held target itself. [class: IMPLEMENTATION_REQUIRED]
- [x] The arm states the open-request rule: an ask with no directed target keeps the Step 3 Urgency ranking unchanged. [class: IMPLEMENTATION_REQUIRED]
- [x] The arm states its composition: it resolves ahead of the execution lane's queue-head read and held-candidate fall-through (an untouched queue head stays retained), it bounds the candidate set the Step 3 Urgency ordering ranks with the ordering staying the ranking's single home, and it composes with D1's ask-scope sentence (entry resolution beside the lane's stand-down scoping). [class: IMPLEMENTATION_REQUIRED]
- [x] Payment lands in the same file: the net operative-text delta stays at or below zero bytes. [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the Validation Commands block exits 0 on the executed tree, including the budget gate. [class: REPOSITORY_TEST]
- [x] Commit: `feat: resolve the directed interactive target before queue ranking`
