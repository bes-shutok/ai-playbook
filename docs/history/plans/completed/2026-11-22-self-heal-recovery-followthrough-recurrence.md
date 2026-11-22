# Plan: Self-Heal Cleanup Reports Bind Exact Resource Identity

Backlog origins (scope of record):
- `docs/history/backlog/2026-11-22-self-heal-cleanup-inventory-mismatch.md`

Cluster: `docs/history/backlog/2026-11-22-self-heal-recovery-followthrough-recurrence.md` (review-only; deliberately open for separate independent-blocker continuation work)

Driving force: code-quality
Plan review record: .ai-playbook/reviews/2026-11-22-plan-review-self-heal-recovery-followthrough-recurrence[-p<identity-token>]-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (22e5b9b5cf053b2fc0a533cabf2a48fb3f6c0234)
Authoring claim: 2026-11-22-self-heal-recovery-followthrough-recurrence (session 01a1ff29-4a64-7653-85ba-1695ce83f746)

## Terms

- **Cleanup resource:** one worktree registration or local branch ref included in a cleanup request.
- **Owner record:** the run or claim record that identifies the workflow responsible for a cleanup resource.
- **Branch ref:** the full local reference naming a branch.
- **Current OID:** the commit object identifier that the branch ref points to when the report is prepared.
- **Disposition:** verified removal, named retention, or continuation through the owning closeout.

## Why

A cleanup response conflated a removed recovery branch with a separate execution branch and linked worktree that remained. The shared cleanup contract already requires separate dispositions, but it does not explicitly say how to bind similarly named resources to their records before reporting completion.

## Gist & Examples

TLDR: Identify each cleanup resource by its exact path or ref, current OID, and owner so code-quality depends on the live inventory.

Before (today), an operator asks whether session-created branches and worktrees are gone. A recovery branch has been removed, while a similarly named execution branch and worktree still hold unmerged work. A broad cleanup answer can treat the first removal as evidence for both resources.

After (this plan), the report lists the worktree by its exact path and the branch by its full ref and freshly read OID, binds each to its own run or claim record, and states a separate disposition for each. The retained execution resource is named with its owner and unmerged work, so the report does not claim full cleanup.

Edge cases: the branch ref can remain after its linked worktree is removed; a moved ref must be re-read before the report; similar names and shared session history do not establish shared resource identity.

## Outcome

Cleanup reports identify and disposition every requested worktree and branch ref against its own current owner record.

- A removed worktree does not stand in for a branch ref with a similar name.
- A retained branch report names its full ref, current OID, owner, unmerged work, and next closeout action.
- Existing ownership and deletion gates remain unchanged.

Gate delta: none; no refusal class, hard gate, fence, protocol layer, schema field, validator, or blocking review duty is added or removed. The skill clarifies identity evidence within its existing resource accounting rule.

Follow-up disposition: a distinct gap found during the scenario walkthrough is recorded through the existing backlog and prompt-log workflow; it is not absorbed as new machinery here.

## Assumptions

- assume the shared cleanup wording is the owning change surface; basis: `agents/skills/self-heal/SKILL.md` defines the shared resource disposition contract, and the done and execute-plan closeout instructions already route to it.
- assume this change is about truthful reporting only; basis: the incident evidence shows a live resource mismatch, while existing closeout rules govern whether removal is allowed.
- assume this plan leaves the independent-blocker continuation concern open for separate work; the prior plans do not establish coverage for continuing other authorized work after an artifact-specific refusal, and this plan does not change recovery-continuation wording.
Decision points requiring a grill: add only the resource-identity clarification and leave recovery-continuation wording unchanged; source: user decision in conversation, 2026-11-22; affected sections: Scope, Outcome, and Task 1.

## Standing constraints

- Keep the existing verified-removal, named-retention, and owning-closeout dispositions.
- Do not authorize removal, weaken a gate, or claim a failed landing passed.
- Add no inventory, gate, validator, state field, or required ceremony.
- Balance any operative text growth with equivalent deletion in this skill file.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: similar branch names resolve to separate resource entries when their paths, refs, OIDs, or owner records differ.
- Safety: an active or unmerged resource stays retained unless its owning closeout permits removal.
- Maintainability: the clarification uses the existing inventory and disposition vocabulary without duplicating closeout mechanics.
- Concision: skill-text growth is balanced within the same file and its byte-budget check passes.

**Done when:**
- The skill names each worktree by exact path and each branch by full ref and freshly read OID, and binds both to their own owner records.
- A realistic walkthrough reports a removed recovery branch separately from a retained execution branch and worktree, with no false completion claim.
- The skill-text byte-budget and public-hygiene checks pass; the cleanup-inventory mismatch origin receives its disposition, while the recurrence origin remains open for independent continuation work.

**Ship when:** none.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope:

**Operative documentation:**
- `agents/skills/self-heal/SKILL.md` (Task 1)

**Backlog origin and evidence (review-only):**
- `docs/history/backlog/2026-11-22-self-heal-cleanup-inventory-mismatch.md` (review-only)

**Cluster context:**
- `docs/history/backlog/2026-11-22-self-heal-recovery-followthrough-recurrence.md` (deliberately open; continuation work is outside this plan)

**Plan-related extension:** Review may include other wording in the self-heal cleanup disposition paragraph when needed to keep the identity rule consistent.

**Out of scope; reject unless plan-related:**
- Recovery-continuation wording; the current rule already directs continuation and the original first-pass decision log is unavailable.
- Done and execute-plan closeout instructions; this plan does not change removal authority or closeout mechanics.
- New inventories, validators, gates, ledgers, or state fields.

## Validation Commands

```bash
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
```

### Task 1: Bind cleanup reports to exact resources

Context surface: the plan's Terms and this task; Standing constraints apply.

Files:
- `agents/skills/self-heal/SKILL.md`


- [x] The cleanup rule identifies every worktree by exact path and every branch by full ref and freshly read OID, then binds each resource to its own run or claim record. [class: IMPLEMENTATION_REQUIRED]
- [x] Similar names do not merge resources; a removed recovery branch cannot stand in for a retained execution branch or worktree. [class: IMPLEMENTATION_REQUIRED]
- [x] Given a removed recovery branch and a separate live execution branch and worktree, expects separate dispositions, the retained owner's exact unmerged work, and no cleanup-complete claim. [class: REPOSITORY_TEST] (receipt: walkthrough in Gist & Examples/Outcome verified; HEAD `643fba5f9d1d5de807cb4daa1aeee086bff56875`)
- [x] Pay for any operative text growth by deleting equivalent bytes from the same skill file; retain its existing gates and pass the skill-text byte-budget check. [class: IMPLEMENTATION_REQUIRED]
- [x] Run the realistic cleanup walkthrough and the listed validation commands. [class: REPOSITORY_TEST] (receipt: skill-text budget check passed; public hygiene scan passed; HEAD `643fba5f9d1d5de807cb4daa1aeee086bff56875`)
- [x] Commit: `docs: bind self-heal cleanup resource identity` [class: IMPLEMENTATION_REQUIRED] (receipt: commit `088191f0a0d62eba7695e794ff879e329a8a2d62`)

## Disposition of migrated backlog items

- `docs/history/backlog/2026-11-22-self-heal-cleanup-inventory-mismatch.md` — covered by this plan's completed cleanup-identity execution on 2026-11-22; disposition folded here and origin deleted in this completion pass.
