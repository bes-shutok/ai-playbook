---
worth: no
reason: declined 2026-11-23 (meta freeze, machinery without a consumer-project witness): Adds a deletion marker to plan Files grammar; plan_readiness.py cut by e7abdec40, in-repo only
where: scripts/plan_readiness.py
added: 2026-10-30
---
# plan readiness: no vocabulary for Files paths a task deletes


Suggested remedy: a planned-deletion marker or disposition token in the plans template `Files:` grammar (for example `*(deleted)*`), recognized by the existence check and by the coverage warning leg, so a deletion task keeps its touched paths declared without a prose workaround.

Scope: scripts/plan_readiness.py existence/coverage checks and the plans template Files grammar; no runtime behavior change beyond the validator.

