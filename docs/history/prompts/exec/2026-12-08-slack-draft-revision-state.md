## slack-draft-revision-state
Added: 2026-12-08

Work-type verdict: ad-hoc-able. The maintenance Ad-hoc backlog arm eligibility test admits the body-named single-surface skill wording fix. It adds no dependency, state, or guard.

Origins:
- `docs/history/backlog/2026-12-08-slack-draft-revision-state.md`

Roster: One origin. The archived no-connector fallback covers a missing tool, while this witness concerns revision with a create-only tool. No open sibling shares that mechanism.

Cause check: Seen 2. Why chain: an existing draft stays stale because the skill gives conflicting create-only revision instructions. Level: cause. Self-made: the conflict is within the existing skill. Delete option: losing revision guidance would leave saved state ambiguous.

Prompt:
Follow the Ad-hoc backlog arm in `agents/skills/maintenance/decisions.md`. In the Slack skill's draft-save section, replace the conflicting revision bullets with one rule keyed to actual connector abilities and known draft state. Initial creation can use the authorized draft connector. If a revision targets a known existing draft and the tool only creates drafts, provide complete replacement text and state that the saved draft was not changed. Handle an attached-draft conflict the same way. If the connector supports editing and the revision was requested for Slack, verify the edit result before reporting it. Preserve thread targeting, previews and draft-only authority. Review these examples plus a chat-only rewrite and a missing connector.

Rejected alternatives:
- Removing revision guidance leaves both older draft text and the user's expected delivery status unresolved; `docs/history/backlog/2026-12-08-slack-draft-revision-state.md`.
- Always creating another draft cannot replace the original and may hit an attached-draft conflict; `agents/skills/slack-message/SKILL.md`.
- Reopening the missing-connector fix would change a fallback for another state; `docs/history/plans/completed/2026-11-29-slack-message-no-draft-integration-fallback.md`.
- Adding a draft registry or a browser fallback expands state and scope without addressing the conflicting rule; `docs/history/backlog/2026-12-08-slack-draft-revision-state.md`.
