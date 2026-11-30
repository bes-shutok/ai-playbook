---
worth: yes
reason: an invocation with no backlog item to anchor (a request to investigate the current session) has no defined behavior, and the nearest reading is a corpus-wide sweep with commits
where: agents/skills/investigate/SKILL.md
added: 2026-11-27
seen: 1
level: mechanism
---
# Backlog: investigate has no defined behavior for an invocation with no anchor

## Problem

`agents/skills/investigate/SKILL.md` Stage 0 says the backlog-wide survey "runs on every anchored invocation", and the Integration Points section describes learn's Step 1.9 invoking it anchored on rows learn just created. Nothing covers an invocation that names no backlog item, such as an operator asking to investigate the current session when the session created no rows. The only reading the text supports is the corpus-level invocation: sweep every eligible backlog item, group, emit entries, and commit each. That is broad, writes unrelated prompt entries, and is not what a session-scoped request means.

## Evidence

- Observed 2026-11-27: after a learn run that created no backlog rows, the operator asked for investigate on the current session. The run stopped and reported that nothing could be anchored, because running would have swept unrelated items. The stop was a judgment call, not a documented branch.
- Skill text: Stage 0 heading says "runs on every anchored invocation"; the Corpus-level invocation paragraph is the only unanchored form and it is framed as a full-corpus run.

## Suggested fix

Add one clause to the Boundary or Stage 0 section: an invocation that names no item and has no rows created by the same run reports a no-op ("nothing to anchor") instead of starting the corpus sweep, unless the operator explicitly asks for the corpus-level run. The clause also tells the invoker to capture the session's out-of-scope findings as backlog rows first (learn Step 1.9) when they exist.

## Why not fixed now

Found during a different task; the edit touches skill text that has its own review gate.

## Why it keeps happening

The skill defines anchored and corpus-level forms but not the empty-anchor case, so an operator phrase like "investigate the session" maps to neither.

## Recurrence (2026-12-02)

After a maintenance authoring session, the operator asked for learn and investigation of that session, conditional on its own worktrees and branches being gone. The inventory satisfied the condition. The request named no backlog item and authorized a session review. The current skill still offered only anchored work and a full backlog sweep. The run matched the request to this existing invocation gap, limited capture to a new witness on this row, and used it as the investigation anchor. No unrelated backlog was routed.

The observed fork is scope, separate from whether capture produces a new file. A current-session investigation may use an existing item when the same capture run adds material evidence to it. When capture has no eligible item, the session can report that outcome directly. An explicit backlog-wide request still uses the corpus workflow.
