## maintenance-carrier-payload-left-on-delete

Added: 2026-12-14

Terms: Carrier is the scheduled task that re-enters a maintenance run. Payload is the prompt file the create call writes beside it.

Work-type verdict: ad-hoc-able. The maintenance Ad-hoc backlog arm admits this single overlay text edit with a verification step. It adds no guard, lock, state field or dispatch policy.

Origins:
- `docs/history/backlog/2026-12-14-maintenance-carrier-payload-left-on-delete.md`

Cause check:
1. Seen: 0. The Carrier section of the Claude overlay names no payload path and no cleanup step.
2. Why chain: the carrier retirement record covers the state file only. Nothing ties the deleted task id to its disk payload.
3. Level: symptom. The listing shows a leftover directory after one delete.
4. Self-made: the playbook owns the overlay text. The gap is in the text, not in a tool.
5. Delete option: leaving the payload in place is safe only while no later turn reads that directory; that is not guaranteed.

Prompt: In `agents/skills/maintenance/CLAUDE.md`, Carrier section, add one bullet. After a carrier delete succeeds, remove the payload directory under the scheduled-tasks home only when its name matches the carrier this lineage created. Before the first run, confirm the id-to-directory mapping on disk and name the payload path the create recipe writes. Skip the removal and report the directory when the mapping is unclear. Apply the Ad-hoc backlog arm in `agents/skills/maintenance/decisions.md`.

Verification: create a throwaway one-shot carrier in a test lineage, delete it, and confirm the directory is gone. Confirm a foreign directory with a different name is untouched. Run the public hygiene scan and the em-dash check over the edited bullet.

Rejected alternatives:
- Leave the payload in place and rely on the carrier being gone. A later turn that lists the directory could read the stale payload as work. Evidence: agents/skills/maintenance/CLAUDE.md
- Move the create recipe's payload to a repository path. This changes every create call and the recognition rule. No witnessed incident justifies it. Evidence: agents/skills/maintenance/CLAUDE.md
- Delete every directory under the scheduled-tasks home that the loop does not recognize. Foreign carriers belong to other lineages. Evidence: docs/history/backlog/2026-12-14-maintenance-carrier-payload-left-on-delete.md
