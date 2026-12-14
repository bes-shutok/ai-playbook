---
worth: yes
reason: the ad-hoc landing gate needs a focused review panel receipt, and an in-session run cannot start that panel without a user-authorized agent spawn; the finished change stays unlanded and its in-session record holds the exec lane
where: agents/skills/maintenance/decisions.md (Ad-hoc backlog arm), agents/skills/maintenance/claude.md (Child dispatch)
added: 2026-12-14
seen: 80
level: cause
---
# Ad-hoc landing needs a review panel that an in-session run cannot start

## Observed versus expected

Observed: On 2026-12-14, an exec turn selected prompt entry `maintenance-carrier-payload-left-on-delete`. It committed the change on `work/maintenance-carrier-payload-left-on-delete` (commit 17fb6ffec), ran the em-dash check and the public hygiene scan, and stopped before landing. The landing needs a doing-code-review panel over the full branch delta, zero blocking findings, and a review record whose source digest matches the landing receipt. The session could not start that panel without an explicit user request to spawn review agents, so the change stayed unlanded. The turn also wrote an in-session `children[]` entry with outcome `progress`. That entry holds the exec lane for its six-hour horizon, and no step in the arm releases it earlier.

Expected: An in-session ad-hoc run either lands, or stops in a state that frees the lane and names the one decision the operator must make, such as spawning the panel or accepting a named alternative review.

## Why it keeps happening

The Ad-hoc backlog arm in `decisions.md` requires the panel before any landing, and it names no review path for an in-session run. The Claude overlay's Child dispatch table covers execution and authoring children but not the in-session ad-hoc landing. The in-session `progress` entry releases only on an outcome write or on completion evidence, and the arm names no outcome for a landing stopped at the panel gate.

Inference, not yet checked against the runtime rules: the arm assumed a child with spawn rights, while the ad-hoc path runs in-session.

## Scope and related rows

Decide the lane-release path and the in-session review route in an investigate entry. Do not weaken the panel gate for guard-bearing paths.

Related rows: `2026-12-11-maintenance-stops-after-one-plan` (the turn stop) and `2026-12-09-no-focused-panel-before-reporting-direct-implementation` (the panel trigger). Witness: commit 17fb6ffec and the in-session `children[]` entry written at 2026-12-14T14:57Z.

## Second witness: improvised panel workers (2026-12-14)

After the operator approved running the panel for `fix/skill-selection-examples`, the run spawned six general-purpose agents with prompts written in-session. It did not use the doing-code-review worker catalog or its lens assignments. The staging record calls them the panel. The same step is affected: the ad-hoc arm names no way to run the catalog's lens workers from an in-session run, so the run improvised the closest available shape.
