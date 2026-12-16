# Plan: Test competing predictions in a disputed review

Backlog origin: docs/history/backlog/2026-12-14-test-disputed-review-claims.md
Driving force: code-quality
Surface: agents/skills/review-reconciliation/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/review-reconciliation/SKILL.md:53, 4a680b79e
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-15-plan-review-test-disputed-review-claims-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes (c876aa890)

## Terms

A witness is evidence that settles a claim. Reconciliation resolves disputes that persist across reviews.

## Why

The Witness row lists kinds of proof but has no worked example. Reviewers can agree on a successful update even when both explanations predict success. Three records name the file. They do not establish three failures. The branch movement in the completed ref-move-integrity-fences plan motivates the scenario. It does not show that reviewers made this mistake.

## Gist & Examples

TLDR: Show how a branch change can distinguish two explanations in the existing Witness row.

Before: An update succeeds on an unchanged branch. Both explanations fit.
After: A newer commit arrives after the check. A guarded update refuses the stale write. An unconditional update overwrites the newer commit.
Edge cases: A different revision, unknown timing or unrelated failure leaves the dispute open.

## Outcome

Gate delta: Replace generic examples in one row. Add no steps. Pause for a cause check if the change requires new duties, more instruction lines or a weaker evidence standard.

## Assumptions

Decision points requiring a grill: none remain. This is an illustration of the existing proof question. It does not require competing predictions for every issue.

## Evaluation Criteria

**Quality dimensions**

- Evidence. Identify the reviewed version, update order and final branch value.
- Cost. Compare evidence reads, actions and worker counts on identical inputs.

**Done when**

- The example separates a remaining defect from insufficient proof without changing ordinary reviews.
- The edit adds no lines or bytes and retains the general proof question.

## Review Scope

**Explicit must-fix**

- Task 1 covers only `agents/skills/review-reconciliation/SKILL.md`.

**Plan-related extension**

Check the recurrence map, dispositions, output headings and caller handoff for consistency.

**Out of scope**

Changing Git behavior, review triggers, callers or records. No extra workers, new skill or mandatory experiment.

## Validation Commands

```bash
git diff --check HEAD -- agents/skills/review-reconciliation/SKILL.md
git diff --numstat HEAD -- agents/skills/review-reconciliation/SKILL.md
git show HEAD:agents/skills/review-reconciliation/SKILL.md | wc -c
wc -c agents/skills/review-reconciliation/SKILL.md
```

### Task 1: Illustrate the existing proof question

Context surface: Read scripts/release-rewrite.sh at f55ce4ca1 around line 721 as a real local update that supplies the expected old value. Never run the release script. The comparison below models only that operation.

Files:
- `agents/skills/review-reconciliation/SKILL.md`

- [x] Read how-to-write-skills. Prepare two conflicting review notes on the same revision. One claims an early branch check prevents a stale write. The other says a later change can be lost. For every replay trace the original value at line 346 to the expected old argument at line 721 in the pinned source. Only credit evidence for that revision and argument form. The other form is a control. Replay the cases below first with the original text. Record evidence chosen, outcome and effort in the execution notes. [class: IMPLEMENTATION_REQUIRED]
- [x] In a disposable local repository with a clean environment, no inherited Git selectors, config, templates or hooks, verify its root before writes. Then create sibling commits B and C from A. For each trial start a scratch branch at A and confirm A. Compare git update-ref on that branch targeting B with expected old A versus the same operation without an expected value. Both succeed without interference. In separate trials move the branch to C after confirmation and before the update. Check exit, reason and final value. Remove the fixture. [class: IMPLEMENTATION_REQUIRED]
- [x] Replace the Witness row's list of proof types with a short illustrative question. For example, “What proves closure? On the reviewed revision, if the branch moves after the check and stays there, does the write fail on mismatch and preserve the new tip or overwrite it? Success on an unchanged branch fits both predictions.” Shorten nearby prose in the same recurrence section for byte balance while retaining actual bytes, execution evidence, rechecking assertions and all staged record rules. Keep the example optional and the question general. [class: IMPLEMENTATION_REQUIRED]
- [x] Replay in fresh context with identical notes and traces. A mismatch refusal preserving C proves only the narrow stale-write protection. Overwriting C demonstrates a defect in the unconditional variant only. Offer that trace alone against the guarded source and reject the mismatch. A no-move success alone leaves the claim open. Use existing dispositions. Withhold timing, substitute another revision and supply an unrelated failure separately. None proves closure. Check a single ordinary finding still bypasses reconciliation and an unrelated documentation dispute still accepts a decision receipt. Preserve all output sections and fresh caller review. [class: IMPLEMENTATION_REQUIRED]
- [x] Compare before and after decisions and effort per case. Report ties honestly. Count explicit identification of the deciding observation where the original leaves it implicit as a clarity gain. Keep the original if the example gives no clearer evidence or increases ordinary review work. Run validation before committing. Resolve runtime ownership per plans/task-design.md Twin sync tasks. For an alias into primary avoid a second write and verify discovery and equality after landing. [class: IMPLEMENTATION_REQUIRED]
