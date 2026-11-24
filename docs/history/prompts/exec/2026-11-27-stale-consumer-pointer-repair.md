## stale-consumer-pointer-repair

Added: 2026-11-27

Work-type verdict: ad-hoc-able. Under the Ad-hoc backlog arm's eligibility test in `agents/skills/maintenance/decisions.md`, each origin names a single-surface documentation correction with no open design choice: retarget the dangling quarantine pointer in the weekly audit procedure to the existing Machinery admission section, and update the retired skill name in the runtime layout. Both are tracked documentation surfaces, neither is guard-bearing, and the changes add no dependency, schema, guard, or machinery.

Origins: `docs/history/backlog/2026-11-24-skill-review-weekly-skill-review-quarantine-pointer-dangling.md`; `docs/history/backlog/2026-11-20-agent-runtime-layout-retired-receiving-code-review-consumer.md`

Roster and scope: one documentation-pointer group. The weekly procedure points to a removed quarantine section; the runtime map lists the retired `receiving-code-review` name. Their source changes differ, but both repairs are confined to the named consumer documents and point to existing policy or skill sources.

Cause check: Seen 2 across `docs/maintenance/recurring-tasks/weekly-skill-review.md` and `projects/.ai-playbook/agent-runtime-layout.md`; Why chain: a section or skill name changes while a consumer document keeps its old pointer; Level: mechanism, correct each pointer at its consumer; Self-made: yes, both are repository-authored documentation and the proposed edits add no machinery; Delete option: deleting the full weekly output discipline or the entire consumer map would remove useful audit boundaries or runtime lookup context. T1 no, T2 no, T3 no, T4 no.

Prompt: Run the Ad-hoc backlog arm in `agents/skills/maintenance/decisions.md` for the two origins. Recheck that neither origin is covered by a plan or live claim. In `docs/maintenance/recurring-tasks/weekly-skill-review.md`, retarget the parenthetical from the absent quarantine section to the Machinery admission protocol in `AGENTS.md`. In `projects/.ai-playbook/agent-runtime-layout.md`, replace the retired consumer name with the live `receiving-review` skill name. Keep the diff within these two named documentation surfaces, add no machinery, delete both completed backlog rows and this exec entry in the landing, and follow the arm's review, hygiene, pins, and receipt requirements.

Rejected alternatives:
- Leave both pointers untouched: rejected because one leads to a removed section and the other names a skill absent from the live catalog (evidence: `docs/history/backlog/2026-11-24-skill-review-weekly-skill-review-quarantine-pointer-dangling.md`)
- Delete the weekly audit boundary sentence and the runtime consumer list instead of correcting their pointers: rejected because both carry live operational context beyond the stale token (evidence: `docs/maintenance/recurring-tasks/weekly-skill-review.md`, `projects/.ai-playbook/agent-runtime-layout.md`)
- Add a cross-document stale-reference validator: rejected because it adds machinery without a witnessed incident outside this repository (evidence: `AGENTS.md`)
