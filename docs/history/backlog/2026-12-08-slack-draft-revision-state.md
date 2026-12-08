---
worth: yes
reason: conflicting draft revision rules can leave stale text queued for review or make the agent claim a revision was saved when it was only shown in chat
where: agents/skills/slack-message/SKILL.md
added: 2026-12-08
seen: 2
level: cause
---

# Backlog: clarify Slack draft revision state

## Observed versus expected

A thread draft was saved. Later revisions appeared only in chat and the operator had to replace the saved text manually. The skill tells the agent both to wait for deletion of an existing draft and to create a revised draft while leaving the original behind. Expected behavior is one clear rule based on the connector's abilities and the known draft state.

## Witness and cause

In a 2026-12-08 Slack MCP session, the connector exposed draft creation with a thread timestamp. It exposed no draft update or delete method. The tool documented a conflict for an existing attached draft. The agent could prepare revised text, but could not verify or replace the old draft through the connector. The previous missing-connector fix covers a different case.

Why chain: stale saved text remains available after a revision because the draft workflow gives conflicting instructions for create-only tools.
Self-made: yes. Both instructions are in the same skill section.
Delete option: removing draft-state guidance leaves the agent to guess what was saved.

## Candidate fix

Replace the conflicting bullets in the draft-save section with a single capability-based rule. Verify it against an initial save, a known existing draft, a connector conflict, and a requested text-only revision. Keep the saved status distinct from the preview status.
