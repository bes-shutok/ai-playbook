---
worth: yes
reason: Different windows ending on the same UTC date can replace the files that a cited daily evidence folder refers to.
where: agents/skills/session-rem/SKILL.md
added: 2026-11-28
seen: 0
level: cause
---

# Manual multi-day digests can replace daily evidence

**Skill and step.** Session-rem, Gather. The manual-window recipe uses the same output root as the daily pass.

**Observed.** With a temporary output root, a 24-hour digest and a seven-day digest ending at the same time returned the same path. The second call replaced the first digest. The production review used the seven-day window ending on 2026-11-28. Prior contents of that day's default folder were not established.

**Expected.** A manual multi-day review preserves the daily evidence folder used by tracked findings and monthly distill.

**Why it keeps happening.** The output key uses the end date, and Gather gives manual and daily runs the same default root. Atomic replacement protects against partial writes and cannot distinguish different windows with the same end date.

**Evidence.** Session-rem day folder 2026-11-28, seven-day run. A temporary fixture reproduced the collision without opening any store. capture hygiene: scan not applicable (private owning repository).

**Follow-up.** In Gather, direct manual windows that differ from the normal daily window to use the existing output-root override under an ignored path, with the companion friction report in that root. Keep the daily and monthly paths as documented.
