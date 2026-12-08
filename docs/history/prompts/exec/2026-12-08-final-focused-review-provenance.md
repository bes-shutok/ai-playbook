## final-focused-review-provenance
Added: 2026-12-08

Work-type verdict: ad-hoc-able. The maintenance Ad-hoc backlog arm eligibility test admits one wording replacement in the skill authoring review section. The proposal keeps the existing review and source-identity conventions. It adds no guard, schema, or state.

Origins:
- `docs/history/backlog/2026-12-08-final-focused-review-provenance.md`

Roster: One origin. The archived skill review timing plan addressed when to run the panel. This follow-up concerns edits after that panel.

Cause check: Seen 6, T1 fires. Level: cause. Self-made: the local diff copy was treated as panel evidence. Delete option: removing the comparison loses protection against drift. Resolution: lean. Replace existing wording within one surface with no new machinery or net harness lines.

Cause evidence:
- Existing rule branch: the authoring skill already requires review of changes after feedback. That rules out a missing trigger. The prior timing plan would have covered an initial review, which did occur, so repeating it would not catch this case.
- Review handoff branch: the witnessed check compared two copies made after edits. It did not reference a panel verdict for those bytes. The exact landed diff was only reviewed later. A proof tied to the initial diff would have exposed the change before completion. This is a source-of-truth gap between panel evidence and the author's local copy.

Prompt:
Follow the Ad-hoc backlog arm in `agents/skills/maintenance/decisions.md`. Update only the existing Finish with Review section in `agents/skills/how-to-write-skills/SKILL.md`. Make the source compared at closeout the exact diff that received the final focused verdict, identified in the review record with the existing source identity convention. After changes, return the revised diff to the relevant panel lenses before recording the verdict. Distinguish parent verification from panel approval. Verify three paths with examples: unchanged diff, edit after review, and a review that cannot be completed. For the last case, report which exact changes remain unreviewed. Preserve the existing review scope and add no enforcement tooling.

Rejected alternatives:
- Repeat the general precommit instruction. The earlier plan already established timing, and this failure occurred after an initial review; `docs/history/plans/completed/2026-10-23-skill-edit-focused-review-timing.md`.
- Remove the comparison. That loses the evidence that the final files still match what the panel saw; `agents/skills/how-to-write-skills/SKILL.md`.
- Build a new validator or receipt. The existing source digest already identifies the reviewed bytes, so try using it correctly before increasing machinery; `agents/skills/review-staging/SKILL.md`.
