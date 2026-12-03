---
seen: 2026-12-04
level: Low
where: agents/skills/execute-plan/agent-logs.md (evidence envelope) and subagent-prompts.md (Implement Task return format)
driving_force: correctness
---

# Execute-plan evidence-envelope test citations are never verified to resolve

## Observed vs expected

An implement worker's execution log (the machine-verifiable evidence envelope) cited
test identities in its Plan-criterion coverage bullets that did not exist in the test
file: two invented test names and one off-by-one case name (the covered behavior lived
under different cell names). The parent verification duty checks the return against the
log, the declared commands, the task scope, and criterion coverage, but nothing in the
envelope contract asks the parent (or any gate) to resolve the cited test identities
against the test file, so unresolvable citations pass silently. Expected: citations in
the evidence envelope resolve by search, or the mismatch surfaces at the boundary.

## Witness

Witnessed 2026-12-04 (playbook repo, an execution run's Step 1.2b testing lens): the
lens's grep pass found zero definitions for two cited test names and a cited R8 case
number whose content lived under different cell names; the underlying behaviors were
covered, only the citations did not resolve. The parent corrected the log lines by hand.

## Suspected root area

The evidence envelope's "Selected test identities" and coverage fields are
free-text-verified. A one-line read-back duty (cited test names resolve in the named
files, same class as the plans read-back gates) at the parent verification step would
close it. No new machinery is proposed here; admission of any check needs its own
witness per the repository machinery admission protocol.

## Why it keeps happening

The envelope's consumers read citations as evidence without a resolution duty, and the
implement worker composes the coverage bullets from memory after the runs, so paraphrased
or aspirational test names enter the durable record unnoticed.
