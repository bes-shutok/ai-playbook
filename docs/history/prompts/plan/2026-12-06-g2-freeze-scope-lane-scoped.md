## g2-freeze-scope-lane-scoped

Added: 2026-12-06
Source: docs/history/questions/answered/2026-12-05-g2-freeze-scope-when-quota-is-abundant.md
Origins: docs/history/backlog/2026-12-05-g2-alert-freezes-loop-dispatch-fleet-wide.md

Work-type verdict: plan-worthy. The answer picks the lane-scoped freeze for the G2 alert when quota is abundant. That changes operative guard machinery and needs a plan with design input.

Cause check: the mechanism is the G2 guard freezing loop dispatch fleet-wide when its alert trips. The origin row witnesses the fleet-wide stall cost. The answer scopes the freeze to the affected lane instead.

Prompt: Author a lean plan that scopes the G2 freeze to the lane that tripped it. Other lanes keep dispatching when quota is abundant. Cite the origin row as the incident witness and the answered question as the scope decision. Keep the guard machinery strict; promote only per the admission rules.

Rejected alternatives:
- Rejected: keep the fleet-wide freeze; the origin row witnesses the fleet stall and the answer rejects it.
- Rejected: bypass G2 when quota is abundant; that drops the guard instead of scoping it.
- Rejected: make the freeze advisory only; the alert needs a real hold to prevent repeat stalls.
