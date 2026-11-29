# Plan: slack-message fallback when no Slack draft-save integration

Backlog origin: docs/history/backlog/2026-11-21-slack-message-no-draft-integration-fallback.md
Driving force: code-quality
Surface: agents/skills/slack-message/SKILL.md
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/slack-message/SKILL.md:16
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-29-plan-review-slack-message-no-draft-integration-fallback-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (a1b12afd6 pre-squash tip)

## Terms

- draft-save integration: the environment's Slack tool that saves a message to Slack Drafts without sending it.
- Connector status: the session's list of available integrations (tool or MCP servers) it can query.

## Why

The delivery steps assume the draft-save Slack integration is always present. In a session without it the agent improvises: it shows a preview, says the draft was not saved, and asks the user to paste the text. The skill never says what to do, so every such session invents its own answer, and the answer can imply a saved draft that does not exist.

## Gist & Examples

TLDR: slack-message names the no-integration fallback, so a session without the draft-save integration answers correctly instead of improvising; the driving force is code-quality.

Before (witnessed 2026-11-21): a user asked for a Slack draft in a named channel. Connector status listed no Slack server. The agent showed the preview fence, said the draft was not saved, and asked the user to paste the text, following no rule because the skill has none for this case.

After: the same session checks connector status once, shows the full preview fence, states plainly that no draft was saved and why, and tells the user how to connect the Slack integration if they want the draft saved. It never claims a saved draft.

## Outcome

A session asked for a Slack draft in an environment without the draft-save integration answers with the standard fallback instead of improvising.

- Every session answers the same way, because the fallback text is named in the skill.
- The skill never claims a saved draft when none was saved.
- The user learns how to connect the integration if they want the draft saved.

Gate delta: none

## Assumptions

- assume the fallback lives in the two delivery anchors (core workflow step 5 and Saving the draft); basis: the backlog row names exactly these anchors, and both state the save as unconditional
- assume "check connector status once" means one status check per request, not per retry; basis: the backlog row's Expected wording "check connector status once"
- assume the fallback covers the absent-integration branch only; basis: the row's Observed and Expected scope; the draft-only rule stays as is

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: a session with no Slack integration produces the fallback answer and never claims a saved draft
- clarity: the fallback is stated once per anchor in plain English with no em dashes
- maintainability: the two anchors stay consistent with each other

**Done when:**
- `agents/skills/slack-message/SKILL.md` carries the no-integration branch in core workflow step 5 and in Saving the draft (required delivery method)
- `bash scripts/check-no-em-dash.sh touched` exits 0
- the public hygiene scan exits 0

**Ship when:**
- none (repository-only change)

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/slack-message/SKILL.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** production code and tests use the explicit list. Docs may also be in scope under plan-related extension when a change is substantively required to keep docs aligned with the feature; not every path needs listing upfront. A doc-closure task should include search/grep for stale references, not only pre-listed paths.

**Out of scope; reject unless plan-related:**
- `docs/AGENTS.md`; reason: the canonical writing contract is referenced by the skill, not edited by this plan
- any other skill file; reason: single-surface fix per the backlog row

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh touched
bash ~/.ai-playbook/scripts/scan-public-hygiene.sh
```

### Task 1: Name the no-integration fallback in the delivery anchors

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/slack-message/SKILL.md`

Primary class anchors:
- `Core workflow` in `agents/skills/slack-message/SKILL.md`
- `Saving the draft (required delivery method)` in `agents/skills/slack-message/SKILL.md`

- [x] `Core workflow` step 5 states the fallback: given a Slack draft request in a session whose connector status lists no Slack server, expects one connector-status check, the full preview fence in one fenced block, a plain statement that no draft was saved and why, and the instruction telling the user how to connect the Slack integration if they want the draft saved; never a claim that a draft was saved [class: IMPLEMENTATION_REQUIRED]
- [x] `Saving the draft (required delivery method)` carries the same branch as its lead rule: given the draft-save step reached with no Slack integration available, expects the fallback answer above and no draft-save call [class: IMPLEMENTATION_REQUIRED]
- [x] Run the validation commands above → expect exit 0 on both [class: REPOSITORY_TEST]
- [x] Commit: `fix: name the no-draft-integration fallback in slack-message delivery`
