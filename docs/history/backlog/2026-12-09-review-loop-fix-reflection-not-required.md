---
worth: yes
reason: the user had to ask whether the proposed fixes introduced risk or addressed a design problem, because review-loop only calls for that check after findings recur
where: agents/skills/review-loop/SKILL.md (one iteration, step 3) and agents/skills/receiving-review/SKILL.md
added: 2026-12-09
seen: 1
level: cause
---
# review-loop has no required reflection on fix harm or design root cause

## Observed versus expected

Observed: the instruction came from the user in the request text. The loop's own steps are review, fix, commit, repeat. Rule 3 reflects only after consecutive rounds regenerate findings.

Expected: each fix step records, per finding, whether the fix adds risk and whether the finding is a symptom of a design problem, and a "not fixed, by design" outcome is allowed.

## Why it keeps happening

The harm and design check exists only as a reaction to regeneration, not as a standing step. Possible cause: the skill optimizes for loop termination, not for fix quality.
