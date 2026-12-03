---
worth: yes
reason: the execute-plan Step 1.3 task-span digest equality check stops the task on any digest mismatch with no path for a sanctioned mid-task plan amendment, so a certified amendment forces either a false stop or an instruction-text exception
where: agents/skills/execute-plan/implementation-loop.md (Step 1.3 Plan-file edits, digest equality requirement)
added: 2026-12-03
seen: 1
level: cause
---
# Backlog: task-span digest equality check has no recorded-amendment path

## Observed versus expected

Observed: during the primary-resolution-landing-checkout execution (2026-12-03), a round-1 blocking review finding forced a sanctioned plan amendment (recorded in the plan's Amendments section, reviewer-certified in round 2). The amendment changed the Task 1 task-span digest, so the Step 1.3 equality check against the pre-prompt launch digest could not hold. The rule as written says mismatch stops without accepting the task; the run proceeded by recording both digests (the pre-amendment launch digest and the post-amendment marking digest) in the manifest scope record, with the amendment block and the round-2 certification as the delta's witness.

Expected: the check states how a recorded mid-task amendment reconciles, for example recompute the span digest after the amendment, require the delta to be exactly the amendment's recorded span change, and require the intermediate review to have certified the amended text, instead of a bare stop that either aborts certified work or invites silent exceptions.

## Why it keeps happening

The digest check was written for the drift-detection case (an outside actor changed the plan between launch and marking); a sanctioned amendment produces the same mismatch signature with the opposite meaning, and no instruction distinguishes the two.

## Suspected root area

agents/skills/execute-plan/implementation-loop.md, Step 1.3 digest-equality paragraph: add the recorded-amendment reconciliation arm or name the amend-then-recompute procedure as the sanctioned path.
