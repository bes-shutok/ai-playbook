---
worth: later
reason: the headless Codex route named for Slack drafts cannot approve the draft tool, so the instruction promises a path that fails; the safe fix depends on whether the operator accepts a per-tool approval setting
where: docs/AGENTS.md
added: 2026-12-11
seen: 15
level: mechanism
---

# The documented headless route for Slack drafts cannot approve the draft tool

## Observed versus expected

Observed: the global instructions say Codex may use the draft tool when asked. The agent ran `codex exec` in read-only mode with that request. Codex answered "MCP tool call cancelled: interactive approval is unavailable in exec mode". No draft was made, nothing was sent, and the agent gave the operator paste-ready text.

Expected: the instruction names a route that works, or says plainly that no headless route exists and the fallback is paste-ready text.

## Why it keeps happening

Symptom: a drafted-but-not-created Slack message.

Mechanism: the instruction was written for reading. Exec mode has no approval prompt, so any tool that needs approval is cancelled. The instruction does not mention this.

Why this class recurs: a write-class tool in an approval-gated connector will always fail headless unless a setting pre-approves it.

## Candidate fix

Investigate (a) a one-line note in the Slack section: draft creation needs an interactive Codex session; headless runs return paste-ready text; (b) a per-tool approval setting for the draft tool only. Option (b) loosens a gate that belongs to the operator, so it needs an explicit decision. Do not widen to the send tool.

Source: generalized account of one session. Not fixed now: (b) needs the operator. capture hygiene: scan-public-hygiene --files pass.
