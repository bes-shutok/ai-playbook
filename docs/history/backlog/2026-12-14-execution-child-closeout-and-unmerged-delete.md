---
worth: yes
reason: an execution child closed out without the done and learn duties, and an unmerged branch was force-deleted after its landing stopped, so the only copy of its commits was left without a ref
where: agents/skills/maintenance/template-execution.md
added: 2026-12-14
seen: 1
level: symptom
---

# Execution children skip the closeout duties and delete unmerged branches without preserving the tip

## Observed versus expected

Observed (1): a primary-placement child closed out with a plain commit and did not run the done skill or learn, although the execution template's clean-exit duty names both.

Observed (2): a racing child's landing stopped on a rebase conflict. Its branch was force-deleted as unmerged, so its two squash commits were left with no ref. The orchestrator relayed the outcome without first preserving the tip under a ref.

Expected (1): a clean exit runs done and learn before it reports.

Expected (2): an unmerged branch is deleted only after its tip is preserved under a durable ref, or the deletion is refused and reported.

## Why it keeps happening

Symptom: both duties are written as instructions in the template and in the done skill, and nothing mechanical checks them at child exit. The landing script keeps the branch on refusal, but a child or orchestrator can still delete it by hand.

## Possible remedies (for investigate)

- Add a closeout check to the child exit report that names the done and learn records, so a missing one is visible to the orchestrator.
- Route unmerged-branch deletion through the closeout script, which preserves the tip before it deletes.
- Leave the duties as written and rely on operator review (rejected: both defects happened in the same run).
