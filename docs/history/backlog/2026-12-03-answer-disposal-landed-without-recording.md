---
worth: yes
reason: the answer flow can land a disposal while its recorded reply sits uncommitted, stranding an empty answer in answered/
where: agents/skills/answer/SKILL.md
added: 2026-12-03
seen: 11
level: cause
---

# Answer disposal landed while the recording sat uncommitted

## What is wrong

Stage 2 of the answer skill records the operator's reply into the question file's `answer:` field. That step names no placement or landing duty. Stage 4 routes disposal mechanics to the plan lifecycle by reference. Under the worktree placement a run edits on its own task branch. The landing composes committed bytes only via `scripts/land_squash.sh`. An answering session can fill the field in the primary checkout and land the disposal from a worktree branch. The landing then faithfully carries the stale empty field.

## Observed consequence

Witnessed 2026-12-03 (playbook repo, an interactive answer flow). Commit `372136ca4` moved `docs/history/questions/2026-12-03-panel-reviewed-landing-red-suite.md` to `answered/` and deleted its origin row. The landed blob holds `answer: ""`. The operator's reply, `answer: "ok"`, sits as an uncommitted edit in the primary checkout and never landed. `scripts/cause_check.py digest` lists the file as answered residue whose recorded answer is empty.

## Suggested fix

One lean plan, two arms. Arm one repairs the instance: carry the witnessed reply bytes onto the plan branch and land them. Then verify the primary checkout is clean after the merge. Arm two adds one placement sentence to Stage 2 of `agents/skills/answer/SKILL.md`. It says: record on the run's own task branch; land the recording before or with the disposal that serves it. Balance the addition under the skill text anti-growth rules.

## Why it is not fixed now

This capture comes from a session-tail learn run. The fix edits operative skill text, which routes through the plan lane with its review panel.

## Why it keeps happening

Symptom: a disposal lands while the recording it serves is still uncommitted. Mechanism: the two edits ran in different checkouts. A committed-bytes-only landing cannot see an edit that never became a commit. The recording step is the one direct-to-main write whose skill text names no placement duty. The flow is heavily exercised, so the unanchored step makes the split state a predictable output.

## Source reference and hygiene

Learn Step 1.9 capture, project family: answer-flow recording placement. Session sess_5e3e3cc1-412e-44e9-99fc-0d887866903f, 2026-12-03. Capture hygiene: the public hygiene scan and the em-dash scan over this row ran green before the capture commit.
