---
worth: yes
reason: plan_readiness.py certifies a plan whose header Execution dependency is unlanded, so dispatch admission misses the plan's own land-first gate and only the executor's plan reading catches it
where: scripts/plan_readiness.py (certification oracle), agents/skills/maintenance/decisions.md (D1 dependency-blocked skip reads the memory index, not the header line)
added: 2026-12-05
seen: 1
level: cause
---
# Backlog: the readiness oracle misses a plan header's unlanded execution dependency

## Observed versus expected

Expected: a plan whose header carries `Execution dependency: <plan> (land first)` is not dispatchable while the named producer plan is still open at the plans root; admission or certification refuses it.

Observed 2026-12-05: `docs/history/plans/2026-12-04-retry-claim-execution-recovery.md` passed `scripts/plan_readiness.py` (exit 0, ready) while its declared dependency `docs/history/plans/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md` was still open and unlanded (branch tip not an ancestor of main; the producer marker `carrier-retry-arm` absent from HEAD). The executing session caught the dependency only by reading the plan's own ship gate before implementation, and skipped it as dependency-blocked. A session that trusted the oracle alone would have implemented against an unlanded producer contract.

## Why it keeps happening

The certification oracle checks digest and review readiness, not the header's dependency line; the D1 skip class for dependency-blocked plans reads the persistent memory index marks, so a header-declared dependency with no memory mark reaches selection as eligible. Two contract homes, no cross-check.

## Candidate directions

Teach the oracle (or the D1 skip read) to evaluate the header `Execution dependency:` line against the fresh plans survey, refusing while the named producer is open. That is a change to a certification gate and needs the admission witness per the Machinery admission protocol; this row's single in-repo incident does not qualify alone.

## Source and capture

- Source: the 09:00 WET 2026-12-05 fired `exec or auth` carrier session (automation-a7c18de3), exec-lane selection; the skip was recorded in that turn's decision record.
- Driving force: automation.
- capture hygiene: scan-public-hygiene --files pass
