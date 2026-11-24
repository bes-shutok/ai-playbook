---
worth: yes
reason: plan-related review finding (em-dash sweep Task 1 Step 1.2b testing lens, 2026-11-24; Phase 3 r1 corrected this label from the filing-time off-plan classification per the backlog-admission contract, the finding tracing to this run's own reference-windows.md:47 edit); single-surface doc-fidelity row; same-run fold into the sweep's corpus note was declined because the plan mandates that note's exact content, so the row stands as the tracked home with triage to decide
where: agents/skills/agterm/reference-windows.md
added: 2026-11-24
seen: 1
level: cause
---
# Backlog: quoted external app messages in reference docs lack an em-dash exemption class

## Skill/step

`agents/skills/agterm/reference-windows.md` (agterm reference docs; the §39.1 no-em-dash policy and its `scripts/check-no-em-dash.sh` gate).

## Observed versus expected

Observed: the 2026-11-24 em-dash residue sweep (plan `docs/history/plans/2026-11-24-em-dash-policy-residue-operative-sweep.md`, Task 1) replaced the em dash inside the backtick-quoted error message at reference-windows.md:47 (`cannot minimize a full-screen window; window.fullscreen it first`, previously em-dash-joined). The message is emitted by the external agterm app, which is not built from this repository, so if the app still emits the em-dash form the doc no longer byte-matches live output. Expected: a recorded convention saying how the policy treats quoted external output (literal data) so sweep passes and doc maintainers do not have to re-decide per case. Precedent context (citation corrected at Phase 3 r1): a literal-data exemption for one such quote was once recorded for `agents/skills/agterm/reference.md:868` (row now at `docs/history/backlog/rejected/2026-10-27-emdash-residuals-open-rows-and-literal.md`, rejected 2026-11-22); the annotated literal itself migrated to reference-windows.md:47 in 84b29bb66 (2026-11-20) without carrying the annotation and was replaced by this sweep, and the known-residual clause's live carrier is `docs/maintenance/recurring-tasks/weekly-skill-review.md:39` (its pointer still names the swept reference.md location).

## Mechanism

The policy family has carried a literal-data residual mechanism (the 2026-10-27 row, now rejected, recorded one instance; the weekly-skill-review known-residual clause carries the class), but no durable convention tells an executor whether backtick-quoted messages from external tools count as prose (must be swept) or literal data (exempt, residual-recorded). The sweep's classification arm had no rule to cite, so it swept the quote as prose.

## Expected

One recorded decision surface naming the quoted-external-output class: default swept like prose unless a fidelity need is recorded, with the residual-row mechanism as the exemption vehicle.

## Suggested correction

File a fresh residual row (the 2026-10-27 row is rejected) or extend the weekly-skill-review known-residual clause with the quoted-external-output rule: quoted literal messages stay sweepable by default; a doc whose fidelity depends on the emitter's exact bytes records a residual row instead of editing the quote.

## Why it keeps happening

why chain: sweep passes derive hit lists mechanically and classify per hit without a quoted-literal rule, so every future sweep re-faces the same classification on new quoted messages; none recorded.

## Evidence

- Source: Task 1 Step 1.2b testing-lens review (2026-11-24, finding F2, Low, blocking no, plan-related no at filing time; reclassified plan-related at Phase 3 r1): repo-wide grep confirms the message appears only at reference-windows.md:47, the agterm suite never reads the file, no assertion pins the string; emitter unverified from this repo (hypothesis confidence).
- Citation verification (Phase 3 r1): the 2026-10-27 row lives at `docs/history/backlog/rejected/` (rejected 2026-11-22), reference.md carries zero U+2014 since 84b29bb66 (2026-11-20) moved the annotated literal to reference-windows.md:47, and the known-residual clause's live carrier is `docs/maintenance/recurring-tasks/weekly-skill-review.md:39`.
- Why not fixed now: the plan's operative set mandates zero U+2014 over the file, so reverting the quote would breach the plan's own gate; folding the convention clause into the sweep's corpus note was declined because the plan mandates that note's exact content; this row is the tracked home and triage owns the disposition.
