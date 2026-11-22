---
worth: no
reason: declined 2026-11-23 (stale): worktree_closeout_migrate.py deleted by e7abdec40
where: scripts/worktree_closeout_migrate.py
added: 2026-10-27
---
# Closeout migration: replacement failures print under legacy copy-verification labels

- Skill-step: scripts/worktree_closeout_migrate.py failed-list printer and summary line

## Problem

Receipt-replacement failures (staging/install class) print as "verification failed for ..." and "N file(s) failed copy verification", misnaming the failure class during closeout error triage. The per-entry error text is accurate; only the wrapper labels misname.

## Suggested direction

Branch the failed-entry printer (or summary line) on replacement failures; keep the existing copy-verification wording for the plain copy class.

Driving force: operability (misleading stderr during failure triage).
