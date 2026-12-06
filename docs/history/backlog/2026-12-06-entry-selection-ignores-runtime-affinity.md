---
worth: yes
reason: the entry and plan selection rules order work by urgency and claim state only and never ask whether the claiming session's runtime owns the primitives the work binds to, so a ZCode session authored the claude-overlay get_usage probe plan whose witness work only a Claude-runtime session can execute, and the normal execution flow would hand that plan to the next picking session with the same blindness
where: agents/skills/maintenance/decisions.md (Step 3 selection ordering), agents/skills/maintenance/template-authoring.md, agents/skills/maintenance/template-execution.md, docs/history/prompts/plan/ entry format
added: 2026-12-06
seen: 1
level: cause
---
# Entry and plan selection ignore runtime affinity

## Observed versus expected

On 2026-12-06 the dual-mode maintenance carrier session (ZCode runtime,
sess_61073790) walked docs/history/prompts/plan/, selected the
claude-overlay-context-meter-equivalence-unverified entry by the standing
urgency order with the oldest-basename tie-break, authored the full plan
(c90770cfb plus fold batch d3e2e32e0), and carried it through review rounds
r1 and r2 (all four worker verdicts ready=yes, zero blocking). The entry's
witness task binds to `get_usage` (the claude.md overlay names
`mcp__ccd_session_mgmt__get_usage`, a Claude-side tool) and to a
`list_sessions`-enumerated running child; the witnessed readings the entry
records (130481 and 137702 tokens) were produced by Claude-runtime children.
This ZCode session owns neither primitive: it authored the probe plan
secondhand from the entry's records, and its plan could only compensate in
text (no-primitive fallbacks and a route-to-the-named-runtime clause).

Expected: at selection time a session asks whether its own runtime matches
the runtime surface the entry's work binds to (the overlay file the entry
cites names it: claude.md is Claude, codex.md is Codex), and on mismatch it
records an affinity-held skip naming the runtime, leaving the unit for a
session that owns the named primitives.

## Why it keeps happening

The Step 3 Urgency ordering (broken gates, urgency markers, origin class,
recurrence, oldest-basename tie-break) and the claim and held filters never
consult runtime capability. The state file's children[] entries already
carry a runtime_id field, so the data half exists unwired. The prompt-entry
format has no affinity line; an emitting run records runtime bindings only
as prose tool names. And the authoring lane feels primitive-free (writing a
plan is text work), which hides that firsthand-primitive units degrade to
secondhand authorship when the author's runtime differs, while the execution
flow later hands the plan to whichever session picks it, with the same
blindness.

## Candidate directions

- Selection-rule sentence (lean, no new machinery): in decisions.md Step 3
  and the authoring and executing blueprints, an entry or plan whose work
  names runtime-specific primitives is affinity-held for a session whose
  runtime does not match the named surface; the skip is recorded like a
  claim-held skip with the named runtime attached.
- Entry-format field: the prompt-entry format gains an optional Affinity
  line (runtime: claude, zcode, codex, or any) that the emitting run writes
  when the work binds to runtime-specific primitives; selection reads the
  field first and prose tool names second.
- Authoring-side corollary: when a plan's execution binds to another
  runtime's primitives, its Assumptions block names the intended executing
  runtime explicitly (the stopped plan carried this only as fallback
  clauses).
- Machinery option (needs an admission witness per the protocol): an
  affinity guard in guards.md beside the existing G-guards; price it only
  if the lean sentence proves insufficient.

Related, not the same: the 2026-12-05 worktree-keyed skill-gate marker row
(wrong KEYING of a session-scoped marker, not wrong runtime selection) and
the quota-governor lane rules (quota affinity, not primitive affinity).

## Witness

This session's unit-6 walk on 2026-12-06: the authored plan, the four
ready=yes review verdicts, and the operator's stop directive naming the
dedication (the plan is for the specific agent that can get all needed
details, in this time Claude); the probe work binds to
`mcp__ccd_session_mgmt__get_usage` per the claude.md overlay header.

2026-12-06 the operator answered the selection question ok (accepting the
recommended option 1): the selection sentence package is approved as small
priced net growth; the approving record with the admission fields is
docs/history/questions/2026-12-06-entry-selection-runtime-affinity-duty.md,
and the authoring plan cites it with `Resolution: operator`.
