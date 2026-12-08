---
asked: 2026-12-08
for: []
answer: "1"
---

# Question: Should conflicting “main checkout” requests trigger a placement clarification?

## Words used

- `worktree_policy`: the project fact that selects where tracked work happens and how it lands.
- `worktrees`: the `worktree_policy` value that places each run in its own worktree.
- `primary`: the `worktree_policy` value that places a run in the primary checkout.
- `primary checkout`: the repository's root checkout, separate from linked worktrees.
- `base branch`: the branch that receives the landed change, such as `main`.
- `main`: this repository's configured base branch.
- `worktree`: a separate linked checkout on a task branch.
- `AGENTS.md`: repository instructions that state the placement rule for tracked writes.
- `.ai-playbook/facts.md`: the local configuration file the session read.
- `worktree-first.md`: the canonical placement rule named by `AGENTS.md`.
- `docs/history/plans/completed/2026-11-24-run-placement-must-honor-project-policy.md`: the completed plan that made the fact select placement.
- `reflog`: Git's local record of branch and checkout movements.
- `fix/runtime-manifest-scope-analysis`: the task branch created in the primary checkout for the backlog and question.
- `1d711d56e`: the commit that recorded those two files.
- `Family A–H`: the root-cause catalog's named groups of failure patterns.
- `machinery-admission witness`: the external incident or answered question required before adding a shared workflow duty.
- `scripts/land_squash.sh`: the landing helper that requires the primary checkout on the base branch.
- `Seen`: the root-cause count of recent backlog items and plans naming a surface.
- `T1`: the root-cause trigger for a surface with `Seen` of at least three.
- `T2`: the root-cause trigger when the harness enabled the failure and the fix adds a required duty.
- `T4`: the root-cause trigger when the fix changes behavior outside this item's scope.

## Options

Recommended: Option 1, clarify the placement conflict.
Why: It preserves the configured workflow while allowing the operator to specify a different placement deliberately.

1. Ask one short clarification when “main checkout” conflicts with `worktree_policy`. Default to the configured placement and explain that a worktree can still land on `main`. Cost: the conflicting request waits for one answer.
2. Treat “main checkout” as an override and write in the primary checkout. Cost: under the worktrees policy, the checkout can remain on the task branch and block later landings.
3. Always follow `worktree_policy` without clarification. Cost: an explicitly intended primary-checkout request can be ignored.

## What happened

- On 2026-12-07, the project facts selected `worktrees`.
- The operator asked for backlog work “in the main checkout.”
- The session switched the primary checkout to `main`, created `fix/runtime-manifest-scope-analysis` there, and committed `1d711d56e`.
- A later session landed that commit on `main` and removed the branch.

## Why it matters

Writing on the primary checkout under the worktrees policy leaves it on a task branch. The landing helper requires the primary checkout on the base branch. Later work can stop until that state is repaired.

## What I tried

**Frame:** Expected placement followed the project's `worktree_policy`. Observed placement put the primary checkout on `fix/runtime-manifest-scope-analysis`, despite facts selecting `worktrees`.

**History:** The 2026-11-24 placement plan made the persisted fact select placement. It did not define how to handle a user request naming another checkout. The 2026-12-03 primary-resolution plan keeps a branch checked out when the fact selects `primary`. It does not cover this conflict.

| Link or branch | Evidence and result |
|---|---|
| The facts were missing or selected `primary` | Disproved: the session read `.ai-playbook/facts.md` and recorded `worktree_policy = "worktrees"`. The session record and current facts confirm this. |
| The branch was left by a failed landing | Disproved as the cause of the initial switch: the session created `fix/runtime-manifest-scope-analysis` in the primary checkout. It committed there. Observed: reflog and commit `1d711d56e`. |
| The user phrase was treated as a placement override | The operator asked for the backlog “in the main checkout.” The session commentary says it chose a primary-checkout task branch. Recorded commands switch to `main`, create `fix/runtime-manifest-scope-analysis`, and move the files there. |
| The policy had no conflict-resolution rule | `AGENTS.md:76` and `worktree-first.md:3,22` define placement by the fact. They do not resolve conflicting “main checkout” wording. This is inferred from the rules and observed choice. |

The root cause is an instruction-priority conflict at placement time, not a missing worktree lifecycle. No Family A–H in the root-cause catalog describes this authority conflict. The harness had the relevant fact and policy; a prevention rule would add a shared duty sentence. This is self-made.

Follow-up direction, verbatim: “not just location, any deviation from rules and instruction that needs an override.”
Consent direction, verbatim: “1 always follow the consience and knowldegable (with full understanding of consequences) consents.”
This expands approval to any instruction the operator is authorized to waive. Resolve instruction priority and waiver authority first; explain the specific instruction, default, material consequences, and scope. A direct request alone is not consent unless the operator already acknowledged those same details. Honor informed consent only for that scope without asking again; ask for fresh consent when the instruction, deviation, consequences, or scope materially changes. This does not override higher-priority instructions, defeat a prohibition, or replace a required exception path.

The remove-or-keep choice is to keep the project placement policy and clarify conflicting wording. A write-time guard is an alternative from the mechanical-gate family. `scripts/land_squash.sh` already checks placement during landing, but it cannot prevent a primary-checkout write. A new guard would affect multiple writers and add machinery without an outside-project incident; reject it.

**Options and levels:** Option 1 is cause-level: ask a short placement clarification when direct location wording conflicts with the fact. It adds a shared duty sentence, so it is not lean and needs an answered question as its machinery-admission witness. Option 2 keeps the existing user-direction override at cause level but does not prevent this occurrence. Option 3 removes the policy override path; it is a broader behavior change and conflicts with the documented primary resolution.

The proposed duty catches requested deviations from any instruction the operator is authorized to waive. The false-positive cost is one concise explanation and clarification when the operator's intent or awareness of consequences is unclear. Review it by 2027-03-08. The operator answered “1” and then explicitly broadened the approved scope in the follow-up direction above.

**Backward check:** Option 1 would have stopped the 2026-12-07 primary-checkout branch creation until the intended placement was clear. It would not change runs whose user direction and `worktree_policy` agree, including the 2026-12-03 primary-resolution behavior. Option 2 would not prevent the incident. Option 3 would prevent it by disregarding the explicit location request, at the cost stated above.

`Seen` is 28 for `agents/skills/execute-plan/worktree-first.md`. T1, T2, and T4 fire. The narrow clarification changes shared behavior, so the operator's decision is required before that duty is added.

## Examples

- Option 1: Before, “in the main checkout” leaves placement unclear. After, the agent asks whether it means the `main` branch or primary checkout. Work stays in a worktree until answered.
- Option 2: Before and after, the phrase selects the primary checkout. The operator gets the requested placement, but a task branch can remain checked out and stop later landings.
- Option 3: Before and after, the worktree policy selects placement. The agent avoids checkout drift but can miss a deliberate request to edit the primary checkout.
