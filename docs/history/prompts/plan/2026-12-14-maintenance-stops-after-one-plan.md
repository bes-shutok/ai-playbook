## maintenance-stops-after-one-plan

Added: 2026-12-14

Terms: An interactive exec turn is a session that an operator starts with an exec ask. A live continuation directive is an operator instruction. It keeps the session on the next plan until the operator withdraws it or the queue is empty. The one-plan default ends an interactive exec turn after one landed plan. It applies only when no such directive stands.

Work-type verdict: plan-worthy. The eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) excludes this item on two clauses. The fix edits lane decisions in a guard-bearing path. It also has an open design choice: which operator wording binds a live continuation directive. The entry routes to `docs/history/prompts/plan/`.

Origins:
- `docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md`

Roster: one origin. A neighbor item shares the decisions file but not the mechanism: `docs/history/backlog/2026-10-19-maintenance-occupied-target-fallthrough.md`. It is not grouped.

Cause check:
1. Seen: 50, the origin's recorded count. The seen command ran in this run over `agents/skills/maintenance`, with the origin excluded. It listed plan-history matches. It did not recount the 50.
2. Why chain: the Interactive continuation bullet in `agents/skills/maintenance/decisions.md` ends an interactive exec turn after one plan. The same bullet keeps the session going when a live continuation directive stands. The session's ask was "exec in order of urgency". The session did not read that wording as a directive, so the default applied. The rule was not missing. Its binding wording was never named.
3. Level: cause. The bullet does not say which operator wording binds a live continuation directive.
4. Self-made: the maintenance skill owns the bullet and its wording.
5. Delete option: removing the one-plan default. The default covers every interactive exec ask with no directive. Removal would change all such asks, not only this one.

Dating note: the bullet's annotation says 2026-09-28 and names an execution-lane continuation policy plan. The first commit with the phrase is `c4cac4594`, dated 2026-10-04. No completed plan with the named title exists. The nearest completed plan is `docs/history/plans/completed/2026-09-25-execution-lane-queue-drain-continuation.md`. This entry does not reconcile the annotation date.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean. Cause evidence: `agents/skills/maintenance/decisions.md` (the Interactive continuation bullet). Lean claim: the plan rewrites that one bullet in place. Its net non-test harness lines under `agents/` stay at or below zero. The lean-claim item requires a dry-patch measurement before certification: `docs/history/backlog/2026-12-14-lean-claim-unmeasured-before-certification.md`.

Prompt: Author a plan that names the operator wording which binds a live continuation directive in the Interactive continuation bullet of `agents/skills/maintenance/decisions.md`. The plan chooses the wording family, names it in the bullet, and ties it to the existing `mode:` token. Do not add a script, a gate, or a state field. Rewrite the bullet in place so its net non-test harness lines stay at or below zero. Dry-patch the rewrite and record the measured net before certification. Verify with a grep that the bullet names the family. Run the tests that the plan names for the maintenance decision text.

Rejected alternatives:
- Remove the one-plan default, so an interactive exec always continues. Rejected because it changes every interactive exec ask that has no directive, not only this one. Evidence: `agents/skills/maintenance/decisions.md`
- Add a closing-report gate that refuses to end while eligible plans remain. Rejected because no witnessed incident shows a gate-catchable stop apart from the directive-recognition case, and the session named the next plan in its own report. Evidence: `docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md`
- Add a script that classifies operator wording. Rejected because it adds a surface with no consumer. The mode binding is prose in the maintenance skill, and no script reads it. Evidence: `agents/skills/maintenance/SKILL.md`

Admission: the recommended resolution adds no gate, validator, lock, or ledger, so the admission fields do not apply.
