---
worth: yes
reason: Different windows ending on the same UTC date can replace the files that a cited daily evidence folder refers to.
where: agents/skills/session-rem/SKILL.md
added: 2026-11-28
seen: 1
level: cause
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
