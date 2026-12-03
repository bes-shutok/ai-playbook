## parked-retry-discharge-payload-path-containment

Added: 2026-12-05

Urgency: normal. The parked-retry discharge deletes a file at a path it takes verbatim from a state note, and nothing constrains that path to the payload root before the delete runs.

Terms: Discharge = the in-session claim that consumes a parked retry's paired payload and records the claim. Payload root = the directory the discharge resolves the marker's relative payload token against. Pair check = the existence test the discharge runs on that path before claiming.

Work-type verdict: plan-worthy. A fired trigger never routes an exec-lane entry (the root-cause skill's routing rule): T1 fires with seen: 10 over the module surface. The verdict rests on that instrument.

Origins: docs/history/backlog/2026-12-05-parked-retry-discharge-payload-path-containment.md

Roster: single origin. The Stage 0 sweep found no other open row on the discharge or payload-path surfaces.

Cause check: Expected: the discharge validates the marker's paired payload as the exact origin-keyed relative file under the payload root before any consume, per the plan's marker grammar and the module's fail-closed docstring. Observed: the payload join discards the root on an absolute token and traverses on a parent-relative token. The only guard is existence. A token pointing outside the root passed the pair check, the discharge recorded claimed, and the consume leg unlinked the outside file (probe on a scratch copy). History: the discharge mutator and its join landed 2026-12-05 with the arming-leg task of the completed plan under docs/history/plans/completed/. An early security-lens review flagged the shape; its triage dropped it on reachability. A late correctness-lens pass re-found it and probe-verified the outside-file unlink. The final-round triage dropped it again because the fix is production code past the review cap. Seen: 10 over the module surface with this row excluded. Why table: (1) the join builds the path with a plain root join and guards only existence, observed at the single join site in the discharge mutator. (2) The state note is a keyed free-form string and the state file is the mutator's input, so a stale or hand-edited marker reaches the join as data, observed in the state-file note-class contract. (3) No validation anchors the token to the root or the origin key, observed by the probe above. Level: cause. Self-made: yes, the new mutator shipped with the unchecked join. Delete option: none, the discharge itself is witnessed machinery.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean

Cause evidence: scripts/maintenance_fire_outcomes.py (claim_parked_retry_discharge)

Lean claim: no machinery; harness non-test lines <= 0

Prompt: Author a plan from this entry. The plan adds one location guard at the single payload join in the discharge mutator. The guard resolves the marker's token against the resolved payload root. It rejects an absolute token or a resolved path outside the root through the existing payload-pair-missing arm or a dedicated unknown reason. The guard runs before the existence check. One pin test covers the absolute token and one covers the parent-relative token. The plan pays the added guard lines with tightening in the same file, so the net non-test line change stays at zero or below. The discharge tests, the state verifier, and the survey-arms parked-discharge bullet stay as they are; the prose already says the exact paired payload is validated before use, and the guard makes the code match it. The plan cites this entry as design input, never as a backlog origin.

Rejected alternatives:
- Derive the expected payload name from the marker's origin key and reject every other path. Stronger, but it couples the discharge to the writer's naming scheme for the session-scoped payload directory. Containment already removes the witnessed cost. Evidence: docs/history/plans/completed/2026-12-03-silent-carrier-exits-successor-and-record-gaps.md
- Validate the token at marker-write time so an out-of-root path is never recorded. It leaves every already-recorded marker and every hand edit unguarded, and the state file stays the discharge's input. Evidence: agents/skills/maintenance/state-file.md
- Keep the existence-only check and document the residual in prose. Two review lenses probed the outside-file unlink in this class, and prose does not stop it. Evidence: docs/history/backlog/2026-12-05-parked-retry-discharge-payload-path-containment.md
