# Portable project decisions and setup questions

Backlog origin: docs/history/backlog/2026-12-16-portable-policy.md
Backlog origin: docs/history/backlog/2026-12-16-question-lifecycle.md
Surface: agents/skills/bootstrap-ai-playbook/SKILL.md, agents/skills/using-skills/SKILL.md, agents/skills/answer/SKILL.md, agents/skills/doc-hierarchy/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 yes
Resolution: operator
Operator decision: docs/history/questions/2026-12-16-portable-policy.md

Design input from the portable-policy investigation at 27a475aa4a. A combined confirmation hid separate choices. Local facts disappear in fresh clones. A committed runtime would expose local state. The answer authorizes optional policy and reuse of the question format. Expect one reuse per clone. A conflict costs a clarification. Review adoption on 2027-03-16. No new gate.

### Task 1. Share presentation and clarify storage
Files: agents/skills/answer/SKILL.md, agents/skills/doc-hierarchy/SKILL.md, agents/skills/bootstrap-ai-playbook/SKILL.md

Extract a shared presentation section. Ask individually before summary. Document optional history and local pending keys. Walk through no docs, unanswered, declined and answered cases. Preserve the formal question lifecycle.

### Task 2. Restore explicit portable choices
Files: agents/skills/bootstrap-ai-playbook/SKILL.md, agents/skills/using-skills/SKILL.md, agents/skills/bootstrap-ai-playbook/scripts/read_policy.py, scripts/test_portable_policy.py

Specify a flat tracked ai-playbook.toml allowlist for profile, priorities and portable documentation paths. Keep worktree roots, routing and runtime local. Read on session entry, check trust and paths, restore missing values and reconcile conflicts explicitly. Never silently publish local state. Test an isolated fresh clone, invalid input, stale cache, path escape and unchanged legacy projects. Verify the consumer with its own save rules. Roll back by removing the opt-in file and keeping ignored facts.

## Verification

- [x] Reviewed presentation, pending setup and formal closeout separately.
- [x] Tested legacy absence, clone, invalid input, changed working copy, symlink escape and case aliases with scripts/test_portable_policy.py.
- [x] Checked session routing against complete facts. The reader returns candidates only. The agent reconciles them.

## Disposition of migrated backlog items

- docs/history/backlog/2026-12-16-portable-policy.md resolved by the optional tracked input.
- docs/history/backlog/2026-12-16-question-lifecycle.md resolved by shared presentation and separate setup and formal storage.

## Disposition of question file

Resolution: operator
Operator answer: "sure do it both here and in the ai-playbook where all generic skills reside. For skill change start with backlogs and investigations to select either plan or exec root for the imlementation"
Deciding commit: 27a475aa4a
Retain docs/history/questions/answered/2026-12-16-portable-policy.md as approval for the reader.
