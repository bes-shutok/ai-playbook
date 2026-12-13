## execution-brief-claim-slug-from-dated-plan

Added: 2026-12-14

Terms: Claim slug is the name part of a claim branch, such as `exec/<slug>-t<N>`. The plan basename is the file name without its folder.

Work-type verdict: plan-worthy. The fix has an open design choice between defining the placeholder in the template and widening the claim check to match on the slug. The second choice reads a guard-bearing path, so the item fails the eligibility test's no-open-design-choice and guard clauses in the Ad-hoc backlog arm.

Origins:
- `docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md`

Cause check:
1. Seen: 1. One run produced both collisions. The count comes from this run's records only.
2. Why chain: the template writes `exec/<plan-slug>-t<N>` and never defines `<plan-slug>`. The orchestrator used the full dated basename. The existing claims drop the date prefix, so the exact-name check cannot see them.
3. Level: cause. The missing definition is the source of the wrong name.
4. Self-made: the playbook owns the template and the brief. Reuse the existing branch convention without adding a check.
5. Delete option: removing the claim check would lose the one guard that stops a same-name collision. The definition alone keeps that guard.

Triggers: T1 no, T2 no, T3 no, T4 no.

Prompt: Author a plan that defines `<plan-slug>` in `agents/skills/maintenance/template-execution.md` as the plan basename without its leading `YYYY-MM-DD-`. Add one sentence that the orchestrator fills the placeholder this way when it writes a brief. Leave the claim check unchanged. Verify with a grep that the template defines the placeholder and that no brief text uses the dated basename. Report any other template line that uses `<plan-slug>` without a definition.

Rejected alternatives:
- Widen the claim check to match on the slug across `exec/*` and `plan/*`. Rejected because the only witness is this run, and the claim check is a guard path. Evidence: agents/skills/maintenance/decisions.md
- Rely on operator review of each brief. Rejected because the defect recurred in one run with two briefs. Evidence: docs/history/backlog/2026-12-14-execution-brief-claim-slug-from-dated-plan.md
