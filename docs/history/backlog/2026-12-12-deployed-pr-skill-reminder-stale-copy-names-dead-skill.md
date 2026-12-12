---
worth: yes
reason: the deployed prompt hook is a stale regular file that names a skill that no longer exists, and the wiring probe checks only the repository copy, so the drift is invisible
where: agents/hooks/pr-skill-reminder/ (README install step), scripts/hooks_probe.py (pr-skill-reminder row)
added: 2026-12-12
seen: 1
level: symptom
---
# Deployed pr-skill-reminder is a stale copy that names a dead skill

## Observed versus expected

Observed during the 2026-12-12 session: the user-level `~/.claude/scripts/pr-skill-reminder.sh` is a regular file dated 2026-05-21, not the symlink the hook README requires. Its reminder text tells the agent to invoke `receiving-code-review`, but the installed skill is `receiving-review`. The repository copy already has the correct name and a slash-command skip. The reminder also fired on several prompts that held no PR reference, so the agent had to ignore it each time.

Expected: the deployed script resolves through a symlink to the versioned copy, so `git pull` updates hook behavior. A rename of a skill cannot leave a live reminder that points at a dead name.

## Evidence

The README says the deployed path is a symlink to `agents/hooks/pr-skill-reminder/pr-skill-reminder.sh`. `ls -l ~/.claude/scripts/` shows a regular file. A text diff of the two files shows the old skill name and no slash-command skip in the deployed copy. The probe asserts skill names against the repository copy only.

## Candidate repair

Replace the deployed file with the symlink (an operator step, since it edits user-level config). Extend the probe row to fail when the deployed path is not a symlink to the versioned copy, or when its text differs. Keep the probe read-only.
