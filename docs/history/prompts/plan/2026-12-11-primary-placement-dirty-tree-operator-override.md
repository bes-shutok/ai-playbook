## primary-placement-dirty-tree-operator-override

Added: 2026-12-11

Terms:

- Primary placement: the placement where a run works on a claimed branch in the main checkout, with no separate worktree.
- Held-root test: the claim-step test in `agents/skills/execute-plan/placement-primary.md`. It decides whether the main checkout is free for a run.
- Operator override: an informed choice by the operator, made in chat. The operator runs although the held-root test reads the root as held because of a dirty tree.
- Run base line: the `run_base` line of the run manifest, shown in `agents/skills/execute-plan/run-setup.md`.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) fails this item on its "no open design choice" clause. Where the override outcome lives, and which facts it records, are open choices. A fired trigger also forces the plan lane, since a fired trigger never produces an exec-lane entry.

Origins:

- `docs/history/backlog/2026-12-11-execute-plan-primary-placement-operator-override.md`

Roster note: single-origin group. The Stage 0 survey found no other open row on the held-root test or on `agents/skills/execute-plan/placement-primary.md`. The row `docs/history/backlog/2026-12-11-skill-gate-marker-write-blocked-in-sandbox.md` came from the same run. It has a different mechanism and surface (a hook README gap), so it has its own entry. The user-level hook rows from 2026-12-06 and 2026-12-07 sit outside this repository and share no surface.

Scope note: the origin row names two blockers, a missing `base_branch` fact and a dirty primary tree. The first blocker already has a rule. The Base-branch resolution rule in `agents/skills/execute-plan/worktree-first.md` stands the run down and routes the fact through the bootstrap interview. The run resumes after the fact exists. Only the dirty-tree stand-down lacks an operator path.

Cause check:

1. Seen: 18 on `agents/skills/execute-plan/run-setup.md` and 1 on `agents/skills/execute-plan/placement-primary.md`, so T1 is yes. This is the `cause_check.py seen` count with the origin row excluded. Most matches name the file only as a surface of an unrelated change. The earlier fix on the held-root test is `docs/history/plans/completed/2026-12-03-primary-resolution-landing-checkout.md`. It narrowed the hold to a dirty tree or a live-run witness. It did not hold for this case, because it gave no exit for a dirty tree that no run owns.
2. Why chain: symptom, a run stood down and needed hand-written manifest text to continue. Mechanism, the Held-root test reads any dirty tree as held, and the only outcomes are wait or stand down. Why this class recurs: the test cannot tell a tree held by another run from a tree with the operator's own files. Every user who keeps such files in the main checkout meets it.
3. Level: cause. The wording that has no operator exit is the cause. A better stand-down message would be a symptom fix.
4. Self-made: yes. The clean-tree clause is harness text in `agents/skills/execute-plan/placement-primary.md`. The fix rewords one existing sentence and reuses the existing run base line. It adds no gate, field, script, or record.
5. Delete option: drop the clean-tree clause from the test. Rejected below with its evidence.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no. The fix rewords the existing sentence "A held root waits or stands down at the claim step". It reuses the existing run base line. T4 is no because both surfaces are the origin row's own.

Resolution: lean

Cause evidence: `agents/skills/execute-plan/placement-primary.md` lines 5 to 9 (the free-root condition and the two outcomes) and `agents/skills/execute-plan/run-setup.md` line 54 (the run base line).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one small task. The task rewords the Held-root test of `agents/skills/execute-plan/placement-primary.md` in place. The new wording lets an informed operator override the dirty-tree half of the test, and only that half.

Rules for the wording:

- The override applies only when the operator answers in chat after seeing the blocking paths.
- An unattended run still stands down.
- A live-run witness is never overridable. That witness is a non-terminal manifest for the checked-out branch.
- On an override, the run keeps the current branch, skips the claim step, and commits by explicit path only.
- The run writes three facts into the existing run base line: the chosen branch, the skipped claim, and the paths excluded from commits.
- Add no manifest field, gate, script, or record.
- Hold net harness lines at zero or less by trimming a restated clause in the same file.

The plan must first probe two claims against disk. First, the Base-branch resolution rule already covers the missing `base_branch` case, so the plan does not touch it. Second, no other module of `agents/skills/execute-plan/` already names an override path for the held-root test.

Fallback when the plan cannot hold net zero or lean: bind the standing policy file `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` instead of asking. Carry the admission fields below if the wording counts as a duty sentence. Witness: one run of 2026-12-11 in the origin row, where the operator chose the override after one question. Expected catch frequency: each primary-placement run in a repository whose main checkout keeps unrelated uncommitted files. One run is witnessed so far. False-positive cost: one run continues on the current branch when the operator should have cleaned the tree. The operator's own answer and the explicit-path commits bound that cost. Review date: 2027-01-11.

Rejected alternatives:
- Delete the clean-tree clause from the Held-root test: rejected, because `docs/history/plans/completed/2026-12-03-primary-resolution-landing-checkout.md` records the clean tree as the free-root condition. Removing it lets a run check out a branch over uncommitted work that belongs to someone else. Evidence: docs/history/plans/completed/2026-12-03-primary-resolution-landing-checkout.md
- Add a new manifest field or state for operator overrides: rejected, because it is new machinery with one witnessed run. The Machinery admission protocol in AGENTS.md asks for a second witness. The existing run base line already carried the text in the witnessed run (`docs/history/backlog/2026-12-11-execute-plan-primary-placement-operator-override.md`)
- Switch the repository to the worktrees placement: rejected, because the placement is a per-repository policy choice outside this item. The origin row records that the operator chose the current-branch run on purpose. Evidence: agents/skills/execute-plan/worktree-first.md
- Rewrite the stand-down message only: rejected, because it is a symptom fix. The cause is that the test has no operator exit (`agents/skills/execute-plan/placement-primary.md`)
- Also add a bootstrap step for the missing `base_branch` fact: rejected, because the Base-branch resolution rule already routes it through the bootstrap interview. Evidence: agents/skills/execute-plan/worktree-first.md

Standing pre-authorization: accept all recommended options and suggestions throughout this entry's plan authoring without asking. Exception: an ask condition of the root-cause skill (A1 to A5) is never accepted by default.
