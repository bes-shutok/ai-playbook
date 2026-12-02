---
worth: yes
reason: the question standard names only the structural lint, so its files meet an unnamed sentence gate at landing
where: agents/skills/root-cause/question-standard.md
added: 2026-12-03
seen: 9
level: cause
plan: docs/history/plans/2026-12-03-question-standard-sentence-length-gate.md
---

# Question standard omits the sentence-length gate its files meet at landing

## What is wrong

The question standard's closing instruction names one check: run `python3 scripts/cause_check.py lint-question <file>` before leaving the file. That command lints structure only: section names and order, question length, option count, identifiers, and `Words used` entries. It does not run `scripts/check_sentence_length.py`, the prose gate the repo runs over authored Markdown at landing. Three sibling authoring surfaces name that runner in their own pre-commit step: `agents/skills/investigate/SKILL.md`, `agents/skills/receiving-review/SKILL.md`, and `agents/skills/how-to-write-skills/SKILL.md`. The roles are, in order: Stage 4 entry wording, Backlog capture draft wording, and the how-to-write-skills done-check. The question standard is the authoring surface for question files, and it names neither the runner nor the gate.

## Observed consequence

Witnessed 2026-12-03 (playbook repo, a maintenance session's question authoring). The question file `docs/history/questions/2026-12-03-panel-reviewed-landing-red-suite.md` passed the structural lint. It then failed the sentence-length check with 6 sentences over 25 words when the landing gate ran, and it needed a full rewrite pass.

## Suggested fix

Add one line to the question standard's before-you-leave paragraph, in the shape its siblings already use. Shape: when `scripts/check_sentence_length.py` is present, run it on the question file and tighten flagged prose. No machinery changes: the gate exists and is grandfathered, and this change only names it at the authoring surface.

## Why it is not fixed now

This capture comes from a learn tail, not the plan lane. The fix edits operative skill text, which routes through the normal plan lane with its review panel.

## Why it keeps happening

Symptom: question files fail the landing sentence gate after passing every check the standard names. Mechanism: the standard's named check list is a strict subset of the gates the landing runs. Each prose gate reached the authoring surfaces one plan at a time, so surfaces outside a gate's own plan never learned it. No rule forces a gate addition to sweep every authoring surface its file class covers. Each new prose gate therefore starts unnamed on the surfaces its landing plan did not touch.

## Source reference and hygiene

Learn Step 1.8 capture, skills-corpus family: root-cause question authoring. Session sess_cdf9f2a6-7acd-4a9c-bbd9-bb1848f58198, 2026-12-03. capture hygiene: scan not applicable (private owning repository). The learn commit-rule scans (public hygiene scan over this file, em-dash scan over the touched files) ran green before the capture commit.
