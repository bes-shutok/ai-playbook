## ad-hoc-landing-panel-gate-unreachable-in-session

Added: 2026-12-14

Terms: An ad-hoc landing is the final step of an in-session ad-hoc run: the change lands on main only after the review panel passes. The panel is the focused doing-code-review pass over the full branch delta. An in-session record is the `children[]` entry an in-session run writes. It holds the exec lane while its outcome is pending or in progress.

Work-type verdict: plan-worthy. The Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) excludes this item on its guard-bearing clause. The fix edits the arm's landing rule and the lane-release rule for in-session records, and both decide lane occupancy. It also has an open choice about who may spawn the panel. The entry routes to `docs/history/prompts/plan/`.

Origins:
- `docs/history/backlog/2026-12-14-ad-hoc-landing-panel-gate-unreachable-in-session.md`

Roster: one origin. Related rows, not grouped: `docs/history/backlog/2026-12-11-maintenance-stops-after-one-plan.md` (the turn stop) and `docs/history/backlog/2026-12-09-no-focused-panel-before-reporting-direct-implementation.md` (the panel trigger). Their mechanisms differ from this landing gap.

Cause check:
1. Seen: 80. The seen command (`python3 scripts/cause_check.py seen --repo . --exclude <origin> agents/skills/maintenance/decisions.md agents/skills/maintenance/claude.md`) counted 80 matches over both surfaces. Most matches name maintenance plans and backlog rows, not the landing gap itself. The count is a recurrence signal, not a witness of this exact gap.
2. Why chain: the Ad-hoc arm requires a panel receipt before landing. The in-session run cannot start the panel without an explicit user request, so the landing stops. The stop leaves an in-session record with outcome `progress`. The lane guard releases that record only on an outcome write or on completion evidence, and the arm names no outcome for this stop.
3. Level: cause. The arm and the release rule do not cover a landing stopped at the panel gate.
4. Self-made: the maintenance skill owns both the arm and the release rule, so the gap is in the playbook's text, not in a tool.
5. Delete option: remove the panel requirement for in-session ad-hoc landings. Rejected below, because it removes a review gate that a missed defect shows is needed.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean. Cause evidence: `agents/skills/maintenance/decisions.md` (the Ad-hoc backlog arm, which names the panel before landing) and `agents/skills/maintenance/guards.md` (the in-session clause of the `G1e` state-file arm, which releases only on an outcome write or completion evidence). Lean claim: the plan adds one outcome for an ad-hoc landing stopped at the panel gate, and one sentence in the Ad-hoc arm that says a panel spawn needs an explicit user request. The plan does not change the panel gate itself. Its net non-test harness lines under `agents/` stay at or below zero. This lean claim needs a dry-patch measurement before certification, as `docs/history/backlog/2026-12-14-lean-claim-unmeasured-before-certification.md` requires.

Prompt: Author a plan so that an in-session ad-hoc landing stopped at the panel gate releases its lane. In `agents/skills/maintenance/decisions.md`, the Ad-hoc backlog arm gains one named outcome for that stop. The same arm states that the panel runs through an agent spawn only on an explicit user request. In `agents/skills/maintenance/guards.md`, the in-session clause of the `G1e` state-file arm names that outcome as a release condition. The panel gate, the receipt rule, and the zero-blocking-findings check stay unchanged. Do not add a script, a gate, a timer, or a state field. Keep the net non-test harness lines under `agents/` at or below zero. Verify by reading both edited sections and by confirming that the scheduler survey treats the outcome as a release.

Rejected alternatives:
- Remove the panel requirement for doc-only ad-hoc changes. Rejected because the 2026-12-09 backlog row records a missed defect that a focused panel found in a direct implementation. Evidence: `docs/history/backlog/2026-12-09-no-focused-panel-before-reporting-direct-implementation.md`.
- Let the in-session run spawn the panel without asking. Rejected because this turn had no user request to spawn agents, and the spawn is a user-owned decision. Evidence: `docs/history/backlog/2026-12-14-ad-hoc-landing-panel-gate-unreachable-in-session.md`.
- Expire in-session records after a fixed time. Rejected because it adds a clock rule and a state policy, and no witnessed incident beyond this one needs it. Evidence: `agents/skills/maintenance/guards.md` (the `G1e` six-hour horizon already bounds the hold).
- Stop counting in-session records toward the lane. Rejected because the in-session clause exists to block a second dispatch on the same lane while the first run is pending. Evidence: the in-session clause of the `G1e` state-file arm, `agents/skills/maintenance/guards.md`.
