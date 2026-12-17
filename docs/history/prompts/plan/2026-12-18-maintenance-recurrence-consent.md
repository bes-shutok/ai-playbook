## maintenance-recurrence-consent

Added: 2026-12-18

Terms: Re-arm means to restore a missing schedule. A parent is the recurring job that starts maintenance turns.

Work-type verdict: plan-worthy. The Ad-hoc backlog arm excludes this change to scheduling authority. T1 also applies.

Origins:
- `docs/history/backlog/2026-12-18-maintenance-recurrence-consent.md`

Roster: One origin. The other scheduler findings concern visibility and continuation of existing jobs.

Cause check:
1. seen: 40
2. Why chain: An authoring request reached Step 0 before work selection. That step calls for restoration when the parent is missing. Both deletion and failure can leave the same gap.
3. Level: cause. The request supplied work scope. The skill supplied ongoing scheduling authority.
4. Self-made: yes. The skill requires recovery before interactive work. The runtime recorded the create request in that turn.
5. Delete option: Remove implicit permission to schedule from interactive maintenance requests. Keep recovery within explicitly authorized schedules.

Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/maintenance/SKILL.md:66
Lean claim: no machinery; harness non-test lines <= 0

History: Commit 61e868979 linked user-directed work to restoration. The later plan `docs/history/plans/completed/2026-11-24-loop-parent-indefinite-backbone.md` addressed sessions that could not create follow-up jobs. It distinguishes a paused job from an absent job.

Prompt: Author a plan to change the maintenance skill, Step 0 and all scheduling paths. Replace conflicting standing permissions in AGENTS.md, operator directives, runtime instructions and child templates. A manual task permits current work only. A one-time request permits only that run. Require a live request for recurrence and its frequency, then disclose the scope, frequency, unattended operation, possible quota use, follow-up jobs, any automatic recovery, duration and how to stop them. Obtain a separate explicit confirmation after disclosure. For indefinite operation, ask in plain words:

> Run [work] every [interval] indefinitely until you explicitly stop it? It can run while you are away, use your quota and schedule follow-up jobs. Automatic recovery is [off or describe the proposed limits]. You can stop it by cancelling the schedule. Do you approve this ongoing schedule?

Apply the approved scope and duration before every scheduling action, including restores, pending requests, replacements, children, successors, fallback timers and quota retries. Never extend a bounded run through a chain of jobs. Require fresh informed consent for expansion or restart after cancellation. Operator cancellation or deletion of the recurring schedule revokes the entire chain. Routine retirement of a completed one-time job does not revoke the parent schedule. Cancel outstanding follow-ups on revocation. Recheck approval before queued work starts and before it schedules anything. Respect pauses. Restore a missing schedule only for a verified failure covered by current, explicit recovery consent. Leave scheduling off when the cause or consent is uncertain. Unattended sessions cannot grant consent. Continue authorized current work.

Use a simulated scheduler only. Replay the December 13 request. Verify zero new jobs for manual work, an unexplained absence or operator deletion, a stale restore, a refusal, silence or a recurring request without confirmation. Test each indirect path after revocation. Fire a previously queued child after cancellation and verify zero payload work and zero successors. Test cancellation during replacement, pauses, routine retirement and verified failure with and without recovery consent. Verify one-time and bounded work ends as approved. Check disclosure precedes confirmation and only confirmed recurrence can start or sustain an indefinite schedule. Use no live schedules.

Rejected alternatives:
- Keep automatic restoration on absence. The December 18 deletion request in the origin shows why absence alone cannot establish consent. See `docs/history/backlog/2026-12-18-maintenance-recurrence-consent.md`.
- Remove all recovery. The November 24 plan above documents how an authorized loop can lose its next run. See `docs/history/plans/completed/2026-11-24-loop-parent-indefinite-backbone.md`.
- Rely on local settings alone. The origin records a local mitigation. Other installations still read `agents/skills/maintenance/SKILL.md`.
