## investigate-entry-seen-copied-from-command

Added: 2026-12-15

Terms: Seen is the number the `root-cause` skill defines. The command `scripts/cause_check.py seen` prints it as `seen: N`. A hand count is a Seen number that an entry's author typed from memory or from the run's own records.

Work-type verdict: plan-worthy. A trigger of the `root-cause` skill fires (T1), and a fired trigger never routes to the exec lane. The eligibility test in the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) is not reached for that reason.

Origins:
- `docs/history/backlog/2026-12-15-investigate-entry-seen-count-written-by-hand.md`

Cause check:
1. Seen: 21. The command was `python3 scripts/cause_check.py seen --repo . --exclude docs/history/backlog/2026-12-15-investigate-entry-seen-count-written-by-hand.md agents/skills/investigate/SKILL.md scripts/check_investigate_entries.py`. The matches are plans and rows that name the investigate skill for other work. The count is high because that file is a hub, so T1 is yes by the definition.
2. Why chain: three plan-lane entries stated `Seen: 1` from the run's own records, and each said T1 no. The command gave 41 for the claim slug entry and 36 for the lean claim entry. The investigate skill names the command in prose at Stage 2 (`agents/skills/investigate/SKILL.md:43`). The entry has no slot that shows where the number came from, and `scripts/check_investigate_entries.py` reads no Seen value. So the author types the number, and nothing before plan authoring compares it with the command.
3. Level: cause. The number is authored, not copied. One computed fact has two sources: the command and the author's text.
4. Self-made: yes. The skill states the duty in one sentence and the entry template states the answer in another, so the two can drift. The fix below adds no machinery.
5. Delete option: remove the Seen answer from the entry and leave T1 to the plan author. Rejected, see the first rejected alternative.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean
Cause evidence: `agents/skills/investigate/SKILL.md:43` (the Seen duty is one prose sentence with no output slot) and the claim slug entry's line 13, in the parent of commit `fd9b19149`.
Lean claim: no machinery; harness non-test lines <= 0

Scope: one file, `agents/skills/investigate/SKILL.md`. Two open plan entries carry hand counts (`docs/history/prompts/plan/2026-12-14-lean-claim-unmeasured-before-certification.md` and `docs/history/prompts/plan/2026-12-14-execution-child-closeout-and-unmerged-delete.md`). Their plan authors recompute Seen with the command, as the claim slug plan did. This entry does not edit them.

Prompt: Author a plan with a text-only change. In `agents/skills/investigate/SKILL.md`, edit the Stage 2 sentence that names the Seen command, inside its existing line. Add that the entry's `Cause check:` Seen answer opens with the command's own `seen: N` line, copied and not recounted, and that a count taken from the run's own records is not a Seen answer. Add no new line. Measure the edit with a dry patch first and record the net non-test harness line count, which must be zero or less. Do not change `scripts/check_investigate_entries.py` or `scripts/cause_check.py`. Verify with a grep that the new sentence occurs once in the file. Then run the suites `scripts/test_check_investigate_entries.py` and `scripts/test_cause_check.py` unchanged, and the skill text budget check. If a fourth hand count appears after the edit lands, the next step is a witness-backed checker arm, with its admission fields.

Rejected alternatives:
- Remove the Seen answer from the entry and let the plan author compute T1. Rejected because T1 decides at investigate time whether the entry may route to the exec lane. A fired trigger never routes there, and Stage 4 says so. Evidence: `agents/skills/investigate/SKILL.md`
- Add a checker arm that fails an entry whose Seen line lacks the `seen: N` shape. Rejected because a typed number passes a shape check, and a value check needs a git read in a script that has none today. The count is three entries on one day, and no witnessed incident shows a wrong plan from a late catch. Evidence: `scripts/check_investigate_entries.py` and `docs/history/backlog/2026-12-15-investigate-entry-seen-count-written-by-hand.md`.
- Keep the plan-side recompute as the only control. Rejected as the whole answer because three entries carried a wrong T1 into the queue. A plan author who trusts the entry skips the cause pass. The recompute stays as the backstop. Evidence: the claim slug plan recomputed Seen as 41 and ran the lean resolution, `docs/history/plans/2026-12-15-execution-brief-claim-slug-from-dated-plan.md`
