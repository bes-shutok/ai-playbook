---
worth: yes
reason: the authoring claim's hardcoded `main` base contradicts the Base-branch resolution rule the same step cites, and the new primary arm makes that claim the sole run carrier
where: agents/skills/plans/phase-0-placement.md:8, agents/skills/maintenance/template-authoring.md (BRANCH CLAIM), agents/skills/maintenance/template-execution.md (EXECUTION CLAIM), agents/skills/maintenance/template-unblock.md (step 1 claim), agents/skills/execute-plan/run-setup.md (Task branch claim)
added: 2026-11-26
seen: 6
level: cause
plan: docs/history/plans/2026-11-24-run-placement-must-honor-project-policy.md
---

The Authoring claim sentence runs `git branch plan/<slug> main` with the base hardcoded, while Step 0.1's own sentence creates the placement branch "off the base branch resolved by the canonical section's **Base-branch resolution rule**" (agents/skills/execute-plan/worktree-first.md:70: the confirmed `base_branch` fact governs worktree creation). On a consumer project whose base is not `main`, the claim branches off the wrong base. The tension is raised by the 2026-11-24 run-placement plan: under the primary resolution the `plan/<slug>` branch claim alone carries the run (no worktree), so a wrong-base claim is the whole placement. Consequence: a referred or authored session on a non-`main`-base project claims from the wrong commit and the placement diverges from the recorded base fact.

Suggested fix: derive the claim's base from the same Base-branch resolution rule the step cites (the confirmed `base_branch` fact), keeping the branch-is-the-claim refusal semantics unchanged; one literal swap plus a pointer to the rule.

Source reference: execute-plan Step 1.2b intermediate review, task 3 round 1 finding F2 (recorded in the run manifest's inter_review task 3 line); Low, non-blocking, plan-related no (pre-existing tension no Task 3 box covers; the change leans on the claim but does not introduce the literal). capture hygiene: scan not applicable (private owning repository).

Why not fixed now: not related to the plan's feature (the placement resolution), admission rule sends it to a durable item; fix is one line but outside every Task 3 box, and in-task fixes beyond the boxes are unauthorized work.

**Why it keeps happening**: literal base names predate the base_branch facts key; each new sentence that needs a base copies the literal instead of the resolver.
