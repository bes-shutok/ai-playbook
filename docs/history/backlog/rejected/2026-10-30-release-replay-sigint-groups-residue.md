# Backlog: Signal-interrupted replay leaves release-groups.txt residue

Status: rejected (2026-11-22; low priority, no witness, no recurrence for 3+ weeks; 2026-11-22 triage sweep under the Machinery admission protocol)

Driving force: code-quality
Cluster: release privacy gate diagnostics

bash does not run EXIT traps on untrapped SIGINT, so Ctrl-C during a replay scan leaves the reconstructed $top/release-groups.txt behind; the next replay refuses on the occupied path with a removal instruction. Trap SIGINT/TERM to run the same cleanup.
