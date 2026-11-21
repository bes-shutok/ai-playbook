# Backlog: primary log-write sweep attributes peer record debt through an ambient stale manifest span, refusing foreign lanes

- **Filed:** 2026-11-21, interactive operator direction after the 13:41-13:48Z authoring stand-down
- **Status:** covered-pending-execution (docs/history/plans/2026-11-21-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md)
- **Workflow:** backlog
- **Priority:** high
- **Origin class:** self-serving
- **Class:** fix-class

Cluster: docs/history/backlog/2026-11-19-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md (the debt family; this row owns the false attribution that made the debt foreign-blocking); docs/history/backlog/2026-11-21-maintenance-resume-carrier-after-time-bounded-lane-blocks.md (the availability hole the refusal exposed).

## Problem

The primary rolling-log write transaction's landing sweep derives its range provenance from the ambient run manifest of the done-session, not from the transaction's own declared delta. A session that acquires the done lock for a Phase 0 entry freeze inherits whatever manifest is ambient - including a stale one from a finished peer run a day old - and the sweep gates then attribute record state landed by OTHER sessions inside that stale span to the foreign transaction.

Witnessed: 2026-11-21 13:44-13:46Z, two freeze attempts by sess_b42cfbcf-19fe-498a-b943-925bfca6c16b were refused `[archive-ceremony] rc=1: archived plan docs/history/plans/completed/2026-11-21-rolling-log-prune-receipt-accumulation-completed.md carries 1 unchecked task box(es); range provenance: this run's manifest span` - the manifest being 20261120T225508Z (~15 h old, a finished peer run), the archived plan landed at 13:24:08Z by a different session (b39a0f5e2). The refusing session owned none of those bytes; the gate output gave it no signal distinguishing own-debt from peer-debt.

## Observed vs expected

Observed: a foreign log-write is refused over record state it does not own, attributed through a stale ambient manifest span; the refusal class reads as an integrity stop and stands the lane down.
Expected: the log-write transaction's sweep span is derived from the transaction's own declared paths and its own commit range, never an ambient stale manifest; record state outside the transaction's own span is either excluded from the gates' provenance or reported as informational peer-state context without refusing the transaction.

## Scope arms (fix)

1. Derive the landing sweep's range provenance for primary log-write transactions from the transaction's own inputs (declared owned paths, the captured ref pair) rather than an ambient manifest span.
2. Keep the archive-ceremony check's own logic and refusal wording unchanged for genuinely-owned record debt; only the span attribution changes.
3. Guard-bearing surface: the change prices under the machinery admission protocol with the witnessed incident (two refusals 2026-11-21), expected catch every foreign log-write while a stale ambient manifest stands, false-positive cost none for own-span debt (still refused), review date 2027-02-21.
