## retrospective-missing-diagnostics-evidence
Added: 2026-12-08

Work-type verdict: ad-hoc-able. The maintenance Ad-hoc backlog arm eligibility test admits one conditional clarification in the existing retrospective skill. No new guard, dependency, or state is required.

Origins:
- `docs/history/backlog/2026-12-08-retrospective-missing-diagnostics-evidence.md`

Roster: One origin. No open sibling shares the gap between a logging configuration record and proof of telemetry collection.

Cause check: Seen 0. Why chain: the report can leave missing evidence unexplained because a configured logger is mistaken for a working collection path. Level: cause. Self-made: existing report guidance leaves the distinction implicit. Delete option: removing general evidence-gap guidance loses its attribution safeguards.

Prompt:
Follow the Ad-hoc backlog arm in `agents/skills/maintenance/decisions.md`. Add one conditional instruction to the existing retrospective evidence section and let the existing causal review check cover it. When missing telemetry materially limits a conclusion, distinguish the active producer and logger, output routing, and collection. Distinguish the code commit, deployment, and last observed event. State the smallest end-to-end verification for the proposed fix and preserve unknowns. Keep that evidence gap distinct from the mechanism that caused customer impact. Review a sanitized case with an unchanged config file, a changed client implementation, and an unknown rollout date. Verify that a case with no material telemetry gap needs no additional section.

Rejected alternatives:
- Relying on generic evidence-gap wording leaves the witnessed distinction implicit; `agents/skills/rootly-retrospective/SKILL.md`.
- Writing broker-specific instructions would constrain a report rule that also applies to other telemetry sources; `docs/history/backlog/2026-12-08-retrospective-missing-diagnostics-evidence.md`.
- Adding a reviewer role or parser is disproportionate because the existing report review already checks causal claims, and runtime collection cannot be verified from report syntax; `agents/skills/rootly-retrospective/SKILL.md`.
