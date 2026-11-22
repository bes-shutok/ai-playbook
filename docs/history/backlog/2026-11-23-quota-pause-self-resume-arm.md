---
worth: yes
reason: in-session quota pauses leave no carrier, so the operator resumes by hand; the consistent arm is a duty sentence and asks
where: agents/skills/maintenance/SKILL.md
added: 2026-11-23
seen: 33
level: cause
---
# Backlog: an in-session lane paused at a quota wall arms no resume carrier

## Observed versus expected

Observed (2026-11-23, one 24-hour window): four in-session lanes (two authoring runs, one execution
run, one author stand-down) stopped at provider quota walls. The operator typed bare "resume" more
than twenty times across them. Two pauses armed their own one-shot resume carrier and resumed
cleanly with the standard reload-and-re-derive preamble; the rest consumed only manual resumes.
The dispatch lanes already mandate the same continuity: the execution lane's park-with-carrier leg
pairs every parked queue with an armed resume carrier (agents/skills/maintenance/decisions.md), and
scheduled children carry compact-and-resume duties in their payloads. The `seen:` count reflects the
surface's full row history; the pause-continuity witnesses are the 2026-11-23 window.

Fresh witnesses (2026-11-24, next window): the maintenance loop's parent carrier has been dark since
2026-11-23T04:55Z, and payload-born sessions parked the parent restoration twice as standing
`pending_rearm` records with payload copies (`docs/tmp/future-plan-prompts-2026-11-23-rearm2.md`,
`docs/tmp/future-plan-prompts-2026-11-24-rearm.md`) because automation-born toolsets expose no
automation-create primitive. The twin 00:14 author carriers both dry-exited on the empty queue.
The gap therefore extends past quota walls: any automation-born lane that stops mid-mandate cannot
self-arm, so continuity depends on whichever later session happens to hold primitives.

Expected: a lane that pauses itself mid-authoring leaves the same durable continuation a parked
dispatch leaves, or records why it could not arm one.

## Suggested fix (operator decision recorded 2026-11-24)

The operator answered the routed question
(docs/history/questions/2026-11-23-quota-pause-self-resume.md, answer recorded verbatim in that
file): "Arm a resume always". The authorized arm is the duty sentence: at pause, arm a one-shot
resume carrier at the projected reset time with the standard reload-and-re-derive payload, or record
the reason no carrier was armed. The duty sentence is machinery under the admission protocol; the
operator's answer is the explicit net-growth approval, and the plan-lane entry
(docs/history/prompts/plan/2026-11-24-quota-pause-self-resume-arm.md) carries the admission fields
and the arming-actor design choice (a pausing session arms when its toolset holds the primitive;
a reduced-toolset session takes the documented park-with-payload rung instead). The note-only arm
and the no-change arm were priced in the question file and declined by the answer.

## Why it keeps happening

Why chain: quota walls stop lanes mid-turn (symptom); the carrier mandate was written for the
dispatch and park legs while in-session authoring predates it, so pause continuity stays
discretionary and depends on each session's initiative (mechanism); nothing in the authoring
blueprint names self-resume as part of standing down, so the gap reproduces on every wall (cause).
The reduced-toolset arm sharpens the cause: even a session willing to arm cannot, so the duty
sentence must pair every pause with either a carrier or a recorded park, never an assumption.
