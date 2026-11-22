---
worth: yes
reason: migrated, priority high
where: agents/skills/slack-message/SKILL.md
added: 2026-11-21
---
# slack-message: no stated path when the session has no Slack draft-save integration


## Skill and step
- `agents/skills/slack-message/SKILL.md`, Core workflow step 5 and "Saving the draft (required delivery method)".

## Observed
A user asked for a Slack draft in a named channel. The session had no Slack connector (the connector status listed only issue-tracker, mail, drive, calendar, and docs servers). The skill says to save through the draft-save integration only and gives no branch for its absence, so the agent improvised: it showed the preview fence, said the draft was not saved, and asked the user to paste it.

## Expected
The skill names the fallback: check connector status once, show the full preview fence, state plainly that no draft was saved and why, and tell the user how to connect the Slack integration if they want the draft saved. It never claims a saved draft.

## Evidence (trimmed)
- Connector status: no Slack server present; deferred tool search for "slack" returned no Slack tools.

## Environment
- Desktop agent session, 2026-11-21, runtime skill copy.

## Suspected root area
- slack-message SKILL.md delivery section assumes the integration is always present.
