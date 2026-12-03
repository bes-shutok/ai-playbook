## worktree-keyed-skill-gate-marker-refuses-worktree-write

Added: 2026-12-05

Urgency: normal. On this host the skill gate refused a corpus write that the learn pass was authorized to make. The refusal lasted until the marker was keyed by hand to the session workspace.

Terms: Skill gate = the hook that refuses an edit to the lessons corpus or to a plan file. It allows the edit only after the owning skill ran in the session. Marker = the short-lived file that records that invocation, keyed by project and session. Gate directory = the directory the hook passes to the gate. The marker lookup uses its key.

Work-type verdict: plan-worthy. The Ad-hoc backlog arm eligibility test (agents/skills/maintenance/decisions.md) excludes this item. A fired trigger never routes an exec-lane entry, and the fix edits two tracked text surfaces. The verdict rests on those two named instruments.

Origins: docs/history/backlog/2026-12-05-worktree-keyed-skill-gate-marker-refuses-worktree-write.md

Roster: single origin. The Stage 0 sweep found no other open row on the skill gate.

Cause check: Expected: a marker written for the worktree, as the recipe instructs, unlocks a gated write inside that worktree. Observed: the hook refused the edit with an empty error until the marker was keyed to the session workspace. History: seen: 15 over the item's two `where:` paths, 5 for the README alone. The one-runtime exception in the README's worktree rule landed on 2026-11-20. The ZCode host adapter landed on 2026-12-05 and passes the session workspace as the gate directory. The recipe did not follow the new runtime, and the refusal recurred on 2026-12-05. Why table: (1) The adapter passes the payload's workspace directory. Observed in agents/hooks/skill-gate/zcode.sh, which builds the gate's `--cwd` from it. (2) The core keys the marker lookup to that directory. Observed in two consult outputs in this session. The consult refused while only the worktree-keyed marker existed. It allowed the write after a marker keyed to the session workspace was added. (3) The README grants the session-key exception to one named runtime only. Observed in the README worktree rule at line 145. Level: cause. Self-made: yes, the harness's own adapter and recipe text disagree. Delete option: none. The text needs a clause.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean

Cause evidence: agents/hooks/skill-gate/README.md:145

Lean claim: no machinery; harness non-test lines <= 0

Prompt: Author a plan from this entry. The plan makes one change in the skill-gate recipe and aligns one sentence in the plans skill. The README's exception clause names every runtime with two traits. Its adapter passes the session workspace, and its shell `cd` does not persist between tool calls. For those runtimes a worktree session writes its own marker keyed to the session workspace. Step 0.3 of agents/skills/plans/phase-0-placement.md then says the same and drops its ban on a marker keyed away from the worktree. The gate stays as it is. The README describes it as a consent reminder, and its marker is keyed per project and session. The narrower recovery path is the recipe text: the session keys its marker to the directory the consult uses. The plan pays every added line per the byte-budget gate with tightening in the same files. The net line change then stays at zero or below.

Rejected alternatives:
- Remove the project key from the marker name, so one marker per session serves every project. It deletes the per-project keying the README documents for every gated class, to fix one stale clause. Evidence: agents/hooks/skill-gate/README.md
- Change the adapter to key the consult from the write target. It changes the gate's code and tests for a text misalignment. The README already sanctions the session-key shape for the same behavior. Evidence: agents/hooks/skill-gate/zcode.sh
- Leave the recipe as written and let each session find the key by trial. The first gated write of every worktree session then fails with an empty error, as this session's learn pass did. Evidence: agents/hooks/skill-gate/zcode.sh
