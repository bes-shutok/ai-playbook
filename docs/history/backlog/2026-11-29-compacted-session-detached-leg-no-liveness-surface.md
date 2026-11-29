---
worth: yes
reason: A compacted session's detached background leg kept executing the claimed run with no state-side liveness signal, so the resuming thread could only discover it by polling the filesystem.
where: agents/skills/maintenance/zcode-dispatch-ladder.md (in-session dispatch leg), .ai-playbook/scheduler-state.json children[] entry lifecycle
added: 2026-11-29
seen: 1
level: symptom
---

# A resumed run has no state-side surface distinguishing a live detached leg from a stalled one

**Skill and step.** Maintenance dispatch ladder, in-session dispatch mode; scheduler state `children[]` entry lifecycle.

**Observed.** An authoring run converted to in-session dispatch recorded its children entry with a nonterminal outcome and a progress mark. The owning session compacted; the run's detached review leg kept working (a review record, a fold commit, rider commits, a verification section on the shared verdict record, the landing, and the teardown) while a resuming thread, acting on the operator's resume directive, could not tell leg-live from stalled from the state file alone and had to poll the branch head and the review-record directory over a bounded window before holding single-writer discipline.

**Expected.** The state entry (or a sibling surface the resuming turn already reads) carries enough signal to price the leg's liveness: a boundary stamp or terminal marker the detached leg writes at its own work boundaries, so the resuming turn's read decides ownership without filesystem polling.

**Why it keeps happening.** The in-session dispatch entry's outcome vocabulary marks run state but not writer liveness; nothing obliges a detached leg to stamp the entry at its boundaries, and the survey's stalled-claim detectors read claim branches, not detached legs on a claimed run.

**Evidence.** The children entry created 2026-11-29T16:37:33Z (outcome progress) versus the detached leg's observed writes 16:56-17:39Z; the resuming thread's reconciliation held single-writer discipline over four bounded observation windows and no double write occurred.

**Follow-up.** Price the smallest liveness surface: either a boundary-stamp duty on detached legs (a progress-mark refresh under the state lock at each work boundary) or an explicit detector arm in the resume path; the stamp is state-side and adds no new file. Any blocking detector follows the machinery admission protocol (an incident from another project or an answered question) before it lands.
