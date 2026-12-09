---
asked: 2026-12-11
for:
  - docs/history/backlog/2026-12-11-slack-draft-headless-exec-cannot-approve.md
answer: ""
---
# Question: Where should the note that headless runs cannot create Slack drafts go, and should the draft tool be pre-approved there?

## Words used

- **Headless run**: an agent session started from a command, with no person present to approve tool calls.
- `codex exec`: the Codex command that starts a headless run.
- **Draft tool**: the Slack connector tool that saves a message as a draft. It does not send the message.
- **Send tool**: the Slack connector tool that posts a message. It stays off limits in every option below.
- **Approval setting**: a per-tool setting in the Codex configuration that lets a tool run without a prompt.
- **User-level instructions**: the instruction file in your home directory that the agent loads in every session. It sits outside this repository.
- **Shared Slack rule**: the "Slack outbound" bullet in `docs/AGENTS.md`. It says Slack is draft-only.
- `docs/AGENTS.md`: the shared instruction file that every agent loads.
- **Pinned**: a test checks the exact words of the rule. `scripts/test_harness_policy_contract.py` is that test.
- **Paste-ready text**: the message text, written so that you can paste it into Slack yourself.
- `git grep`: the Git command that searches the tracked files.
- `docs/history/backlog/2026-12-11-slack-draft-headless-exec-cannot-approve.md`: the backlog row that this question decides.

## Options

Recommended: Option 1, add one line to your own user-level instructions and leave the approval setting alone.
Why: it is the only edit that reaches the agent that read the wrong promise, and it loosens nothing.

1. **Note in your user-level instructions.** One line says that a headless run cannot create drafts. It returns paste-ready text, and drafts need an interactive session. The approval setting stays unchanged. Cost: you edit one file outside this repository. The agent cannot land it from here.
2. **Note in the shared Slack rule.** The same line goes into the shared Slack rule in `docs/AGENTS.md`. Cost: the rule is pinned and every agent loads it. The rule says it changes only when you ask. The line also describes one runtime, so it adds text for the others.
3. **Pre-approve the draft tool for headless runs.** You set the approval setting for the draft tool only, in your Codex configuration. Cost: it loosens a gate that you own, and a headless run then saves drafts with nobody watching. The send tool must stay unapproved.

## What happened

- On 2026-12-11 an agent was asked to create a Slack draft. Your user-level instructions say Codex may use the draft tool when asked.
- The agent ran a headless Codex session in read-only mode with that request. Codex answered that the tool call was cancelled because interactive approval is unavailable in exec mode.
- No draft was created and nothing was sent. The agent gave you paste-ready text instead.
- The promise sits in your user-level instructions. This repository holds no sentence about a headless draft route. The shared Slack rule says only "Create drafts only".

## Why it matters

A written route that fails wastes a run and one tool call each time. The failure is safe, because nothing is sent, but the agent learns it only after the attempt. Any tool that needs approval will fail the same way in a headless run.

## What I tried

- Seen is 15 for `docs/AGENTS.md`, so the recurrence trigger fires. The count only measures rows and plans that name the file, and none of them is about Slack drafts.
- Why chain: the symptom is a missing draft. The mechanism is that a headless run has no approval prompt, so every tool that needs approval is cancelled. The class recurs because the instruction was written for reading and never says this.
- The cause sits in your user-level instructions. A `git grep` of tracked files, outside history files, finds no sentence here that makes the promise. It searched for the draft tool name and for `codex exec`.
- Option 1 passes the lean test and would have prevented the failure, but it lies outside this repository.
- Option 2 fails the lean test. It edits a pinned rule that changes only when you ask. An agent that reads your user-level promise first would still try the route.
- Option 3 adds no text, but it loosens an operator-owned gate, so only you can decide it.
- I did not write a plan. Every arm either lies outside this repository or needs your decision.

## Examples

- Option 1, before: the agent reads "Codex may use the draft tool when asked" and runs a headless session that fails. After: the agent sees that headless runs return paste-ready text. It skips the attempt and hands you the text.
- Option 2, before: the shared rule says "Create drafts only" and nothing about headless runs. After: the rule adds the headless note for every agent, including those that never use Codex.
- Option 3, before: the headless run is cancelled at the draft tool. After: the headless run saves the draft, and you find it in Slack later.
