---
worth: yes
reason: the skill-gate consult on this host keys its marker lookup to the session workspace, so a marker written for an ad-hoc worktree as the README and the plans skill instruct never unlocks a worktree-resident gated write
where: agents/hooks/skill-gate/README.md (worktree project-key rule and its single-runtime exception), agents/skills/plans/phase-0-placement.md (Step 0.3)
added: 2026-12-05
seen: 16
level: cause
---
# A worktree-keyed skill-gate marker does not unlock a gated write on this host

## Observed versus expected

Expected: a session that invoked the learn skill, refreshed the marker keyed to its
ad-hoc worktree, and edits the lessons corpus inside that worktree passes the
skill-gate hook. Observed: on 2026-12-05 the hook refused that edit with an empty
error. The consult reproduced the refusal. With the session workspace as the gate
directory the core answered "Invoke the learn skill before editing the project
lessons corpus". With the worktree as the gate directory it allowed the write.

The hook passes the session workspace as the gate directory, and a shell `cd` into
the worktree does not persist between tool calls. After the marker was written keyed
to the session workspace, the same consult allowed the write.

Source: interactive session 2026-12-05, learn pass in an ad-hoc worktree on the
ZCode runtime; consult outputs captured with the core's command line.

Second facet (witnessed 2026-12-05, an execution session on the same host, same
README family): a marker written WITH --session-id also never matches. The
adapter's hook environment carries no session variable (its documented steady
state), so the adapter omits --session-id and the core consults the no-session
key; only a --write-marker WITHOUT --session-id lands where the hook looks.
Working recipe: write the no-session marker under both keyings (session workspace
and worktree as --cwd), then replay the core invocation directly (skill_gate.py
--target <gated path> --cwd <workspace>) and require allow_tool true; the hook's
own refusal surfaces only as an opaque empty error.

## Why it keeps happening

Symptom: a sanctioned corpus or plan write in a worktree is refused. Mechanism: the
marker and the consult are keyed to different directories. Cause: the README
requires the worktree's key for an ad-hoc-worktree session and sanctions the
session's own key for one named runtime only. This runtime's adapter behaves like
that runtime and is not named.

## Cause check

1. **Seen:** 15 over the item's two `where:` paths (5 for the README alone),
   computed with `scripts/cause_check.py seen`. Trigger T1 fires.
2. **Level:** cause. The fix names this runtime in the exception clause and aligns
   the plans skill's marker sentence.
3. **Why chain:** the adapter passes the payload's workspace directory (observed:
   the adapter script builds the gate's `--cwd` from it). The core keys the marker
   lookup to that directory (observed: the two consult outputs). The README's rule
   and its exception do not cover the combination (observed: README text).
4. **Self-made:** yes. The harness's own host adapter and its own recipe text
   disagree.
5. **Delete option:** none. The text needs a clause, not a deletion.

## Candidate directions

Suggested fix: extend the README's exception clause to name every runtime whose
adapter passes the session workspace and whose shell `cd` does not persist, and
align the plans skill's Step 0.3 sentence with it.

Rejected direction: change the adapter to key the consult from the write target. It
changes the gate's code for a text misalignment, and the README already sanctions
the session-key shape for the same behavior.

Not fixed now: the fix edits a tracked README and a skill sentence, so it needs a
review panel.
