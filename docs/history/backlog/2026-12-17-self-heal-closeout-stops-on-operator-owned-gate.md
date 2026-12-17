---
worth: yes
reason: a self-heal run to finish a plan stopped at a gate only the operator can clear, tried an escalation the gate forbids, and asked the user several times for steps the skill already settles
where: agents/skills/self-heal/SKILL.md (Recovery steps 2, 4, 5), agents/hooks/skill-gate/README.md (Marker WRITE RECIPE), docs/history/backlog/2026-12-13-claude-sandbox-blocks-skill-gate-marker-write.md
added: 2026-12-17
seen: 1
level: cause
---
# Self-heal closeout stops at an operator-owned gate and does not finish the skill steps

## Observed versus expected

Expected: a self-heal run to complete a plan follows Recovery in order. It records one disposition, runs the investigation step when the allowance permits, asks the user only for the decision that the stop turns on, and finishes every step that does not depend on the stuck gate.

Observed on 2026-12-17, plan `2026-12-14-maintenance-carrier-payload-left-on-delete.md`:
- The plans skill-gate marker write failed with `PermissionError` under `~/.ai-playbook/runtime/skill-invoked/` three times: once in the plan run, once in the first self-heal run, and once in the second.
- A one-off run of the same marker command outside the sandbox was denied by the auto-mode classifier. The gate's README says only the operator can change sandbox access and forbids widening it. That attempt was an escalation of the gate's own store, which Recovery step 4 forbids ("never edit or bypass a gate").
- The marker the operator first wrote had no session id, because the operator's shell lacked `CLAUDE_CODE_SESSION_ID`. The gate keys markers by a derived session key, so the first marker did not count for this session. The keyed marker worked afterwards.
- Recovery step 2 says to invoke `investigate` on an open item when the allowance permits. That step was skipped, and the skip was not recorded.
- Before the operator's "complete the plan" directive was applied to the commit, the run asked for the commit three times. The commit then landed as `9f87b133c` on `main` with no push.
- The run asked the operator to close the backlog row and to run the marker command again, though the skill's Step 5 asks only when a decision is required or authority is missing.

## Why it keeps happening

1. The only route past the marker gate is operator-owned. The skill has no non-escalation workaround, so every self-heal run on this plan class stops there. Recovery step 5 covers that stop, but the run tried an escalation first instead of classifying the refusal as operator-owned before acting.
2. The skill does not say who authorizes the closeout commit when the user says "complete". `CLAUDE.md` says commit only when asked. The done skill commits. Recovery step 4 does not name a commit rule. The run chose to ask instead of reading the user's directive as the authority.
3. Recovery step 2's investigate invocation has no recorded allowance check in the run, so it was skipped without evidence.
4. The shell environment of the operator's terminal lacks the session id, and no instruction tells the run to hand over the derived key instead of the raw id. This caused one wasted marker write.

## Scope and verification

- Checked: the four `PermissionError` lines, the classifier denial text, the marker listing (`plans.433a6a3482712b29.no-session.marker` and `plans.433a6a3482712b29.fcf0a34eaf1c1de2.marker`), and commit `9f87b133c`.
- Checked: skill-gate README lines on the Marker WRITE RECIPE and the sandbox rule.
- Not checked: whether the investigate allowance for this run was spent. The run did not record it.

Source: the self-heal runs of 2026-12-17 on the carrier plan, and the earlier sandbox row 2026-12-13.

## Investigation (2026-12-17)

Root cause: the marker store sits outside the sandbox write allowlist, so the sanctioned write needs the operator. Self-heal correctly cannot clear that, and the run's escalation attempt was the wrong first move. The stop itself was right. What failed was the surrounding handling: an unrecorded skipped step, repeated questions, and no rule for closeout commit authority.

Ruled out:
- A code defect in the gate: the marker logic works when the session key is right (the keyed marker exists and the plan edits passed).
- A missing workaround in the skill: the only sanctioned write path is operator-run, so no in-skill route exists without widening the sandbox or forging the marker. Forging the marker would bypass the gate and is ruled out.

Proposed correction (smallest owner-layer changes, not applied here):
- A. Operator: add the marker store to the sandbox write allowlist in the operator's own settings, which closes the root cause. This is already the open ask in `2026-12-13-claude-sandbox-blocks-skill-gate-marker-write.md`.
- B. Self-heal Recovery step 1: classify an operator-owned gate before any escalation; a refusal on a gate's own store is operator-owned, so the run stops and records it without trying an unsandboxed write.
- C. Self-heal Recovery step 5 or the done skill: state that a user directive to "complete" a plan authorizes the local commit on the authoring branch, with no push, so the run does not ask a second time.
- D. Self-heal Recovery step 2: record the investigate allowance check in the disposition, even when the step is skipped.

Recommendation: A first, since it removes the recurring stop. B, C, and D are small text changes to the self-heal and done skills and can land as one plan after A.

Applied: C, by operator answer 1 on the question file `2026-12-17-complete-directive-commit-authority.md` (answer recorded in f7c6ed56a). Self-heal Recovery step 5 now states that a "complete the plan" directive authorizes the local closeout commit, with no push. A, B, and D remain open.

Not run: the full `investigate` skill, which would produce prompt entries. This row is the investigation record; a full run can follow if the operator wants prompt entries.
