---
worth: yes
reason: interactive peer sessions write scheduler-state children[] entries missing the required keys, so the post-write state verify has failed on every turn since 2026-12-05T17:41Z; the missing adjudication keys also degrade the child-outcome check, and the foreign-claim fence leaves the standing failure with no remediation path
plan: docs/history/plans/2026-12-05-scheduler-state-children-writer-shape-drift-no-repair-path.md
where: agents/skills/maintenance/state-file.md (the children[] entry example is the only shape surface) and scripts/scheduler_state_verify.py (CHILDREN_REQUIRED_KEYS fails correctly but has no bounded repair route)
added: 2026-12-05
seen: 7
level: cause
---

# Put the children[] entry shape at the write-time surface and give the verify fail a repair path

## Observed versus expected

The scheduler-state verify gate (`scripts/scheduler_state_verify.py`, required-key list landed
2026-11-24 in 17b23f492) expects every `children[]` entry to carry 15 keys, per the example in
`agents/skills/maintenance/state-file.md`. Since 2026-12-05T17:41Z the gate has failed on every
scheduler turn and writer pass with the same finding class: entries written by interactive peer
sessions carry roughly 13 keys and miss up to six required ones (`requested_at`, `fire_at`,
`outcome_checked_at`, `progress_mark`, `resume_count`, `outcome_reason`).

Witnessed sequence (all timestamps 2026-12-05Z, read from `.ai-playbook/scheduler-state.json`):

- 17:20Z session sess_346ca056 (interactive authoring) wrote a complete 19-key entry. The shape
  is satisfiable and was satisfied.
- 17:41Z session sess_5ebaaaba (interactive authoring, same operator direction) wrote its first
  incomplete entry; by 18:21Z it had written four incomplete entries (plus one by another peer
  exec session). Each of the next seven turn passes (17:41Z through 19:41Z) recorded
  `OUTCOME: fail` on the same finding class; the failing index set moved only as the keep-20
  trim re-indexed the array.

Expected: writers conform because the shape is reachable at write time, and when an entry
still lands incomplete, some sanctioned actor can repair it so the gate returns to a passing
baseline instead of failing forever.

## Why it keeps happening

Three compounding causes, each necessary:

1. **Single-shape-surface.** The 15-key example exists in exactly one module
   (`state-file.md`; keys present since 867f8ed7e, 2026-10-18). The lane templates carry the
   write duty but never the shape: `template-authoring.md` defers the in-session `children[]`
   append to state-file.md wording without showing the example, and state-file.md's
   sanctioned-writer paragraph names the "in-session authoring write pair" (children append,
   completion outcome update, `progress_mark` refresh) as authoring-owned writes, so the
   authoring lane owns writes whose shape it is never shown. A writer that does not open
   state-file.md improvises; one that does (sess_346ca056) conforms. Conformance is
   writer-dependent, not lane-dependent.
2. **Post-hoc-only enforcement.** Nothing at the write boundary checks the shape before the
   locked write lands. The only check is the post-write verify, which is read-only: it
   reports per-key findings correctly but cannot fix anything.
3. **No repair actor.** The foreign-claim fence (other sessions' claims are report-only)
   forbids any live session from completing another session's entries, and the writers that
   could repair their own entries have ended their runs. The gate therefore fails
   permanently until the entries age out of the keep-20 window, and every writer in between
   inherits a failing verify.

## What it costs

- **Alarm fatigue.** The turn protocol requires a post-write verify pass
  (`OUTCOME: pass`). With the gate permanently red, every compliant writer trains itself to
  dismiss verify failures, so a future genuine schema break hides in standing noise.
- **Adjudication degradation.** The missing keys are exactly the child-outcome check's
  inputs: no `outcome_checked_at` (no adjudication timestamp for the 6-hour horizon), no
  `progress_mark` (the boundary-stamp refresh duty has no field to refresh), no
  `resume_count`/`outcome_reason` (retry arming and failure-cap credit lose their evidence),
  no `requested_at`/`fire_at` (take-record matching and quota pairing degrade).

## Candidate directions

1. **Write-time shape delivery (root cause).** State the 15-key requirement, or inline the
   example, at the surfaces that instruct the write: the in-session children-write recipe in
   `agents/skills/maintenance/zcode.md` and the lane template payloads' write-pair clauses
   (`template-authoring.md`, `template-execution.md`). Byte-budget priced per the skill
   anti-growth rules; prefer one requirement line pointing at state-file.md's example over
   duplicating the example.
2. **Sanctioned repair class (remediation path).** Extend state-file.md's writer classes
   with a narrow one: a scheduler turn may complete only the adjudication keys
   (`outcome_checked_at`, `progress_mark`, `resume_count`, `outcome_reason`) on a foreign
   entry whose `outcome` already reads terminal, deriving values from the entry's own fields
   and git evidence, never touching its claim semantics. This gives the bounded-repair rule
   a route for the exact case it currently cannot close.
3. **Keep the gate strict.** The verify script's findings are correct and correctly
   attributed; no tolerance weakening. The fix is upstream of the gate.

Machinery admission note: directions 1 and 2 edit operative text and a writer class, so they
need the cause pass and the admission witness review when their authoring/execution turn
picks this row; this row is the witness bundle (incident evidence above, catch frequency:
every interactive session writing children entries without opening state-file.md, seen twice
in one evening; false-positive cost: one doc line at the write surface; review 2027-03-05).
