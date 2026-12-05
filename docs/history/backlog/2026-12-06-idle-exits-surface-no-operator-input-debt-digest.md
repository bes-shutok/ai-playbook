---
worth: yes
reason: two consecutive idle nights were surfaced only because the operator asked why; dry and stand-down sessions report into their own chats and leave no consolidated view of the operator-input debt that idles the loop
where: agents/skills/maintenance/SKILL.md (closing report duties); agents/skills/maintenance/template-execution.md and agents/skills/maintenance/template-authoring.md (closing report contracts)
added: 2026-12-06
seen: 2
level: cause
plan: docs/history/plans/2026-12-06-indefinite-operation-idle-causes.md
---
# A dry or standing-down exit leaves one consolidated operator-input digest

## Observed versus expected

The operator's morning question (why did nothing execute with hours of 5h allowance left) is answerable only by re-deriving hours of state across the state file, the question files, the plans, and the carrier notes. Each exit wrote its own local record: context-ceiling stand-down notes, dry-stop censuses, a pending children entry. Nothing consolidated the debt: which question files have empty answers, which plans and rows each one blocks, which recorded approvals await consumption. The landed operator-question-frequency plan (docs/history/plans/completed/2026-12-04-operator-question-frequency-standing-defaults.md) reduces ask frequency; it does not surface accumulated debt, and the two idle nights (2026-12-05 triple-carrier night, 2026-12-06 night) were both discovered by the operator asking.

Expected: any session exiting dry, standing down, or recording an operator-held census appends or refreshes one consolidated digest - a state note line at minimum, a docs/tmp digest file at most - naming the open question files with empty answers, the plans and rows each one blocks, and the recorded-but-unconsumed approvals, so the operator reads one place instead of reconstructing the night.
