# Backlog: Replay executes digest-verified sources live (TOCTOU)

Status: rejected (2026-11-22; low priority, no witness, no recurrence for 3+ weeks; 2026-11-22 triage sweep under the Machinery admission protocol)

Driving force: code-quality
Cluster: release privacy gate diagnostics

release-diagnostic-replay.sh digests the scanner and patterns at their live paths and then executes those same paths, leaving a concurrent-modification window after verification. Copy both into the replay temp dir after digesting, as the release rewrite does.
