---
worth: no
reason: declined 2026-11-23 (stale): scripts/test_done_sweep_gates_lib.py deleted by e7abdec40
where: scripts/test_done_sweep_gates_lib.py:17952
added: 2026-11-02
---
# Backlog: drain r2 residual - report-only-witness-birth-mock

Severity: Low
Origin: code review r2 of plan `docs/history/plans/2026-11-01-docs-tmp-retention-redesign.md` (testing#platform-dependent-fixture).

## Direction

The report-only never-synced witness test (test_docs_tmp_never_synced_report_only_would_drain) omits the _entry_birth_epoch monkeypatch its siblings carry, passing on darwin only because os.utime clamps st_birthtime; on Linux the arm keeps fail-closed and the test fails. Add the same one-line monkeypatch the on-posture witness at scripts/test_done_sweep_gates_lib.py:17952 carries.
