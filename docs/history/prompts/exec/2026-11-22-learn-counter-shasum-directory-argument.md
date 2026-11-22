## learn-counter-shasum-directory-argument
Added: 2026-11-22, investigate over the current session's findings (witnessed at the learn run's own final step)

Work-type verdict: ad-hoc-able under the Ad-hoc eligibility test (`agents/skills/maintenance/decisions.md`): the item carries a body-named single-surface fix with no open design choice (one formula line in one skill file), on a tracked skill surface (`agents/skills/learn/SKILL.md`), not a guard-bearing path; the clause admitting it is the single-surface body-named-fix clause.

Origins:
- docs/history/backlog/2026-11-22-learn-counter-shasum-directory-argument.md

Group roster: single origin.

Scope: correct the `<dir_hash>` derivation in the learn skill's Goal item 3 to the working form: the first 12 hex characters of the SHA-1 of the `$PWD` STRING (`printf '%s' "$PWD" | shasum`), noting bare `shasum "$PWD"` refuses a directory argument. No other learn text changes.

Rejected alternatives:
- Switch the counter key to a different hash or scope: rejected; the key works today via the string form and every existing counter file already uses it (evidence basis: counter files observed on disk keyed by 12-hex directory-hash suffixes; the row's Observed section; docs/history/backlog/2026-11-22-learn-counter-shasum-directory-argument.md)
- Delete the counter mechanism: rejected; the reminder-nudge duty it serves stands and no incident argues against it (evidence basis: the stated reminder duty in the skill's own text; agents/skills/learn/SKILL.md)

Prompt: Run the Ad-hoc backlog arm (`agents/skills/maintenance/decisions.md`) for docs/history/backlog/2026-11-22-learn-counter-shasum-directory-argument.md: apply the one-line formula fix in agents/skills/learn/SKILL.md, run the learn skill's own gates unchanged, and delete the origin row file in the same fix commit.
