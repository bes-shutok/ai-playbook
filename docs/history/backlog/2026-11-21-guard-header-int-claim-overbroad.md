# Backlog: py_guard.sh's header over-claims the INT trap for backgrounded wrappers

- **Filed:** 2026-11-21, learn Step 1.9 capture (project issue)
- **Status:** covered-pending-execution (docs/history/plans/2026-11-21-guard-header-int-claim-overbroad.md)
- **Workflow:** backlog
- **Priority:** medium
- **Class:** fix-class (documentation-in-code; the wrapper's bytes, so plan-shaped by the ad-hoc eligibility test's guard-bearing-path exclusion)
- **Origin class:** witnessed defect (the 2026-11-21 guard-suite panel session's direct probe: a SIGINT sent to the backgrounded wrapper left it and its process group alive; the same probe showed the SIGTERM trap firing clean)
- **Skill/step:** `scripts/py_guard.sh` header, the Mechanics paragraph's signal sentence ("INT/TERM/HUP reaching the wrapper kill the group as well")
- **Cluster:** docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md (the guard's dossier; this row owns its header's INT claim, not the guard's behavior)

## Observed versus expected

Observed: the header says INT/TERM/HUP reaching the wrapper kill the group. For a backgrounded wrapper - the common deployment shape (agent shell calls, subprocess with pipes) - bash inherits SIG_IGN for SIGINT and cannot trap it, so the INT arm is foreground-effective only and the backgrounded wrapper survives an INT entirely (no orphan: the hazard needs the wrapper dead). The truthful residual is currently documented only in the suite docstring and the R1 panel receipt; the header, the first surface a reader checks, still over-claims. Expected: the header's signal sentence scopes the INT arm to foreground wrappers and names the backgrounded-INT no-op beside the existing untrappable-SIGKILL residual.

## Suggested direction

One header clause: "INT is foreground-effective only - a backgrounded wrapper inherits SIGINT ignored (bash cannot trap it) and survives an INT entirely; SIGTERM/HUP carry the group kill in every launch context; SIGKILL stays untrappable." Comment-only change, no behavior change, no suite edit needed (the pins already match the real semantics). Guard-bearing path: routes plan-shaped per the eligibility test's letter, not ad-hoc.
