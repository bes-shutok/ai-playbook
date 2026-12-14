---
worth: yes
reason: three investigate entries recorded a Seen count taken from its own run's records, so its trigger answer (T1 no) was wrong by a wide margin, and nothing before plan authoring reads that number
where: agents/skills/investigate/SKILL.md (Stage 2 Seen command), scripts/check_investigate_entries.py (no Seen check)
added: 2026-12-15
seen: 21
level: symptom
---

# An investigate entry can record a hand-made Seen count

## Observed versus expected

Observed: a plan-lane entry carried `Seen: 1` with the note "the count comes from this run's records only" and the answer `T1 no`. The plan author then ran the Seen command for the entry's surfaces and got 41, so T1 was yes and the plan needed a lean claim with cause evidence. The entry's number was never the command's output.

Expected: Stage 2 of the investigate skill names the Seen command for every entry. The entry carries that command's number, so T1 is read from the same count the plan author and the readiness check read.

## Why it keeps happening

The command is prose in Stage 2. The entry checker (`scripts/check_investigate_entries.py`) does not read a Seen value, so a hand count passes the structural minimum. Only the plan author's cause inputs step recomputes it. That backstop worked here: the plan was authored lean, with no harm. A cause pass that should have run at investigate time ran one stage later.

## Possible remedies (for investigate)

- Keep the plan-side recompute as the only check. It cost one command and caught the first witness. Reject any new gate unless a late catch costs a wrong plan; none has yet.
- Ask the entry for the command's own output line (`seen: N`) beside the answer, with no checker change. A reader then sees at once when a number was not computed.
- Price a checker arm that fails an entry whose Seen line lacks the command's shape. This adds machinery, so it needs the admission fields first.

## Witnesses (2026-12-15)

Three entries added on 2026-12-14 carry `Seen: 1` with the note that the count comes from the run's own records: the claim slug entry (deleted when its plan landed), `docs/history/prompts/plan/2026-12-14-lean-claim-unmeasured-before-certification.md`, and `docs/history/prompts/plan/2026-12-14-execution-child-closeout-and-unmerged-delete.md`. The claim slug plan recomputed Seen as 41. For the lean claim entry the command prints 36 over its three surfaces, so its T1 is also yes. Seven of the eight other open entries cite the command or its per-surface numbers, so the command works as written. The three hand counts came from one day of investigate runs, and each was a plan-lane entry that stated T1 no.
