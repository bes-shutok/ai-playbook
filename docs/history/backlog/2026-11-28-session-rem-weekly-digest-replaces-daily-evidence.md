---
worth: yes
reason: Different windows ending on the same UTC date can replace the files that a cited daily evidence folder refers to.
where: agents/skills/session-rem/SKILL.md
added: 2026-11-28
seen: 1
level: cause
plan: docs/history/plans/2026-11-28-session-rem-isolate-manual-windows.md
---

# Manual multi-day digests can replace daily evidence

**Skill and step.** Session-rem, Gather. The manual-window recipe uses the same output root as the daily pass.

**Observed.** With a temporary output root, a 24-hour digest and a seven-day digest ending at the same time returned the same path. The second call replaced the first digest. The production review used the seven-day window ending on 2026-11-28. Prior contents of that day's default folder were not established.

**Expected.** A manual multi-day review preserves the daily evidence folder used by tracked findings and monthly distill.

**Why it keeps happening.** The output key uses the end date, and Gather gives manual and daily runs the same default root. Atomic replacement protects against partial writes and cannot distinguish different windows with the same end date.

**Evidence.** Session-rem day folder 2026-11-28, seven-day run. A temporary fixture reproduced the collision without opening any store. capture hygiene: scan not applicable (private owning repository).

**Follow-up.** In Gather, direct manual windows that differ from the normal daily window to use the existing output-root override under an ignored path, with the companion friction report in that root. Keep the daily and monthly paths as documented.

## Additional witness (2026-11-30)

Observed (Codex session `01a22c5d-6538-72b3-aa7a-37d6fb962baa`, day folder `.ai-playbook/metrics/session-rem/2026-11-30/`): a second 24-hour run ended on the same UTC date but used a later window, 2026-11-29T15:26:56Z through 2026-11-30T15:26:56Z. The digest reader reused the date folder; `digest.md`, `records.jsonl`, and `coverage.json` replaced the earlier run's files while `summary.md` still described the earlier 12:13Z window. This confirms the collision in a production run, beyond the earlier fixture. The new files were preserved under `.ai-playbook/metrics/session-rem/manual/2026-11-30T152656Z/session-rem/2026-11-30/`; the prior summary was copied alongside them, but the prior digest files were not retained.

## Recurrence (2026-12-03): two concurrent daily passes raced the same date folder

Observed (day folder `.ai-playbook/metrics/session-rem/2026-12-03/`, agent zcode): two daily session-rem passes launched 48 seconds apart on 2026-12-03, the fired carrier session `sess_f599a448-b7b1-41f8-af43-fbb74b47f1da` at 02:00:08Z and a concurrent pass at 02:00:56Z. Each checked the day folder during orient before the other had written anything, so both proceeded to Gather. The concurrent pass wrote the day folder first (window ending 02:00:56Z) and mined the harvest friction checkpoint over the full 24-hour delta (9,186 tool rows). The carrier pass wrote second (window ending 02:02:21Z), replaced the day folder's `digest.md`, `records.jsonl`, and `coverage.json`, then re-ran the friction reader against the already-advanced checkpoint and replaced the real 24-hour friction digest with a 9-row tail delta. The folder was left holding the second pass's digest files (coverage oversize 51) beside the first pass's summary (oversize 50, describing the replaced window), and friction files describing only the tail delta; the replaced pass's friction aggregate (12 Edit and 1 Write read-precondition errors over 9,186 tool rows) survives only in its summary section.

This extends the 2026-11-30 additional witness: both writers here were ordinary daily-window passes minutes apart, not a manual multi-day review, so the Gather output-override remedy aimed at manual windows would not have separated them. The orient-time day-folder check both passes performed has a minutes-wide gap between the check and the write, so closing this class needs a write-time guard (a claim or lock file, or an end-timestamp-keyed folder), not an earlier check. The friction checkpoint half is lesson 539's harm shape realized in production: the second run consumed a window a peer had already mined and left a clean-looking near-empty delta in the shared digest.
