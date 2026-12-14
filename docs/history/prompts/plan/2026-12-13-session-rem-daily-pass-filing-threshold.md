## session-rem-daily-pass-filing-threshold

Added: 2026-12-13

Terms:

- Daily pass: the session-rem run over a 24 hour window that files digest patterns.
- Evidence bar: the rule that a monthly distill candidate needs 3 distinct sessions on 2 distinct days.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) admits the row on its single-surface clause, but the cause check below fires T1 (Seen 6 on the skill file), and a fired trigger never routes to the exec lane.

Origins:

- `docs/history/backlog/2026-12-13-session-rem-daily-pass-no-filing-threshold.md`

Roster: the origin row only. The backlog sweep found no sibling on the same mechanism; the py_guard row from the same run touches the same skill file but a different defect class and is worth `maybe`, so it is not grouped.

Cause check:

1. Seen: 6 on `agents/skills/session-rem/SKILL.md` with the origin row excluded (`python3 scripts/cause_check.py seen`). Every match is an earlier plan or row about other steps of the skill (window handling, record dedupe, weekly digest), so T1 fires on the count, not on a repeat of this defect.
2. Why chain: symptom, a daily run skipped a valid candidate as "below the evidence bar". Mechanism, the Terms list defines that bar beside the monthly candidate term, and the daily Consolidate step names no threshold of its own. Cause, one shared list serves two passes with different thresholds and only one pass states its rule where it is used.
3. Level: cause for the prose fix below.
4. Self-made: yes. The Terms list is skill text this repository wrote, and the run read a scoped definition as general (`agents/skills/session-rem/SKILL.md:35`).
5. Delete option: removing the evidence bar breaks the monthly pass (`agents/skills/session-rem/SKILL.md:35`), so the repair scopes it instead.

Triggers: T1 yes, T2 no, T3 no, T4 no.

Resolution: lean
Cause evidence: agents/skills/session-rem/SKILL.md:35 and agents/skills/session-rem/SKILL.md:80
Lean claim: no machinery; harness non-test lines <= 0

Prompt: author a plan with one small task on `agents/skills/session-rem/SKILL.md` only (read the Terms entry at line 35 and the Consolidate step at line 80 first). In the Consolidate step, state what the daily pass files. It files every digest pattern that no open row or lesson covers. It sets `seen:` to the count, even when one session shows the pattern. Then list the cases it may leave unfiled: already covered, owned by another project, or no classified cause in the digest. In the Terms entry, name the evidence bar as the monthly pass's rule. Keep the net non-test line change at zero or less. Tighten nearby wording; do not delete a duty. Add no test, script, gate, or receipt. Verify with `scripts/skill_text_budget.py --check`, the reader tests for the skill, and the em-dash and public-hygiene scans.

Rejected alternatives:
- Add a checker or a required "not filed" receipt to the daily summary: rejected, it is new machinery with one witness and no second witness under the Machinery admission protocol in AGENTS.md; no witnessed incident beyond docs/history/backlog/2026-12-13-session-rem-daily-pass-no-filing-threshold.md
- Remove the evidence bar from the Terms list so it cannot leak: rejected, the monthly distill needs it, as written at agents/skills/session-rem/SKILL.md
- Leave the threshold to the learn capture steps alone: rejected, that is the status quo and the run still applied a wrong threshold before those steps ran, as the origin row records in docs/history/backlog/2026-12-13-session-rem-daily-pass-no-filing-threshold.md
