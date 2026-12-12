## deployed-prompt-hook-drift-probe

Added: 2026-12-12

Terms:

- Deployed hook: the script at the user-level path that the agent runtime runs on each prompt.
- Versioned copy: the same script kept under `agents/hooks/pr-skill-reminder/`.
- Probe: `scripts/hooks_probe.py`, which reports hook wiring.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) fails on two clauses: the fix spans a user-level file outside the repository (an operator step) and a probe change, and a new probe check is machinery, which the test excludes.

Origins:

- `docs/history/backlog/2026-12-12-deployed-pr-skill-reminder-stale-copy-names-dead-skill.md`

Roster note: `docs/history/backlog/rejected/2026-11-20-hooks-probe-skill-name-assertion-hardening.md` is related context only. It was rejected for no witnessed incident; this row is a witnessed drift.

Cause check:

1. Seen: 1 on `agents/hooks/pr-skill-reminder` and 2 rejected rows on `scripts/hooks_probe.py`. T1 is no.
2. Why chain: symptom, the deployed script names `receiving-code-review`, a skill that no longer exists. Mechanism, the install step is a manual `ln -sf` (`agents/hooks/pr-skill-reminder/README.md`), and the file on this machine was a regular copy made before the versioned copy existed. The probe reads the versioned copy only, so the stale file never shows. Why it can recur: every new machine or manual copy repeats the manual step.
3. Level: cause for the missing deployed-versus-versioned check; the stale file itself is a symptom.
4. Self-made: yes, the install is a documented manual step with no verification.
5. Delete option: delete the hook. Rejected below.

Triggers: T1 no, T2 no, T3 no, T4 no.

Lean claim: no machinery in the first task; the probe arm carries the admission line below.

Admission line (probe arm): witness, the stale regular file dated 2026-05-21 that the row records, one incident; expected catch frequency, once per machine setup or skill rename; false-positive cost, a FAIL row on a machine that has no deployed hook, so the arm must report a skip row for a missing file; review date 2027-03-12.

Open check: the reminder also fired on prompts that hold no PR reference, yet the deployed regex equals the versioned one. Before the plan fixes anything, replay the recorded prompts through the versioned script to see whether the firing comes from pasted summary text that carries an `owner/repo#N` token. Record the answer; do not assume it.

Prompt: author a plan with two tasks. Task one is an operator step, written as a checked instruction and not run by the plan: replace `~/.claude/scripts/pr-skill-reminder.sh` with the symlink from the README install pattern, then confirm with `ls -l`. Task two reads `scripts/hooks_probe.py` first, then adds one read-only probe row that reports FAIL when the deployed path exists but is not a symlink to the versioned copy, and a skip row when it does not exist, with one red-green test for each arm. If the probe already covers part of this, shrink the task. Carry the admission line above.

Rejected alternatives:
- Only replace the file by hand and add no probe row: rejected, the drift is invisible to the probe today and will recur on the next machine setup as the README records in agents/hooks/pr-skill-reminder/README.md
- Make a setup script that creates the symlink: rejected, it adds a new install surface for one witnessed copy and the README already documents the one-line command in agents/hooks/pr-skill-reminder/README.md
- Delete the hook: rejected, the versioned copy carries the slash-command skip landed in plan docs/history/plans/completed/2026-11-24-em-dash-policy-residue-operative-sweep.md
- Widen the probe to hash-compare every deployed hook: rejected, it is machinery ahead of any second witness, the reason the earlier hardening row was rejected in docs/history/backlog/rejected/2026-11-20-hooks-probe-skill-name-assertion-hardening.md
