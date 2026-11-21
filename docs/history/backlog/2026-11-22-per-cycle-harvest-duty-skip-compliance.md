# Backlog: the per-cycle harvest duty is skipped by most one-shot carriers and the closing report carries no harvest-state line

- **Filed:** 2026-11-22, 24h session-pattern harvest (window 2026-11-21T02:00Z - 2026-11-22T02:00Z)
- **Status:** open
- **Workflow:** backlog
- **Priority:** high
- **Class:** fix-class
- **Origin class:** duty-in-force compliance gap (duty landed 84b29bb66 on 2026-11-20 20:50Z, before every in-window fire; 6 of 9 carrier runs skipped it)
- **Skill/step:** `agents/skills/maintenance/SKILL.md` Step 3 per-cycle harvest duty; `docs/maintenance/operator-directives.md` D-18 closing-report harvest-state line

Cluster: docs/history/plans/completed/2026-11-19-maintenance-dry-exit-conversion-fall-through.md
Cluster: docs/history/plans/completed/2026-11-19-scheduler-dark-converter-prune-dependency.md

## Observed versus expected

Observed: across the window's carrier runs, the learn harvest tail ran in 3 of 9 cases (the interactive authoring walk session, the 01:00 authoring run inside its done closeout, and one 04:00 exec carrier that explicitly announced "Running the loop's learn tail"); two midday authoring runs ran learn only inside their done flows or after an operator prompt; the remaining six carrier runs (the 00:00 author, the 22:39 author on both legs, the 03:40 exec twins, the 06:00 exec, the 05:00 exec, plus the evening authoring pair and the exec resume run) made no learn invocation at all - a memory record substituted silently. The skill content including the duty loads at every fire, so this is not an awareness gap; and none of the skipping carriers' closing reports carried the D-18 harvest-state line ("ran, or owed"). Expected: a completed carrier cycle closes with its harvest state stated and the harvest either run or explicitly recorded as owed, so the loop's lessons pipeline stays fed without depending on which carrier shape happened to comply.

## Mechanism

The duty is text-contract only: nothing in the closeout sequence reads back the harvest-state line, and writing a session memory record feels like closure, so the substitute passes unnoticed. The cost is real: the skipped exec twins re-derived the same landing-gate mechanics from source three times in one morning, and each skip delays lesson placement until a later harvest happens to cover the same session.

## Expected

One of two priced arms lands (the plan chooses with the witnesses): (keep) the closing-report harvest-state line becomes the pinned compliance surface - the duty text points at the line as its record, and a closing report without it is itself the reportable defect; or (amend) the duty text is amended to accept a recorded session memory harvest as compliant for one-shot carriers, making the practiced behavior official and the tally honest. Both arms are text-only.

## Suggested correction

Amend the maintenance SKILL.md harvest-duty paragraph and the D-18 line wording in the chosen direction; place the line in the closing report's required vocabulary where the loop-liveness line already lives.

## Evidence

- Compliance tally with witnesses: 00:00 author (skipped, memory only), 22:39 author both legs (skipped, feedback memory only), 03:40 exec twins (both skipped), 06:00 exec (skipped), 05:00 exec (skipped), midday authoring pair (one skipped entirely, one operator-prompted), exec resume run (skipped); compliant: the interactive authoring walk (full learn + investigate tail), the 01:00 author (learn in done closeout), the 04:00 exec (learn tail run).
- The duty's landing commit predates every fire: 84b29bb66 (2026-11-20 20:50Z).
- D-18 already asks the closing report to carry the harvest state; no skipper's report in the window carried it.

## Rejected alternatives

- Enforce by gate (refuse the done finalize without a learn receipt): rejected under the machinery admission protocol - the window shows no harmful skip (the skipped knowledge reached the corpus via later harvests and memory records), so the gate would mostly punish honest-empty harvests and add a blocking failure to every closeout (evidence basis: the repository guidelines' Machinery admission protocol section; this row's tally).
- Remove the per-cycle harvest duty: rejected - the harvest pipeline is how session lessons reach the corpus, and the window's own rows (slug-trap witnesses, cross-runtime visibility) show skipped harvests cost peer sessions repeat derivation (evidence basis: `agents/skills/maintenance/SKILL.md` Step 3; this row's Mechanism).
- Bind the harvest to the recurring parent carrier only: rejected - the parent went dark mid-window (absent since 2026-11-21T19:45Z per the scheduler state) and the one-shot fleet is the loop of record; duties must live on the exits that actually run (evidence basis: `.ai-playbook/scheduler-state.json` parent-absence record; the maintenance-loop-intake-continuity entry's rejected-alternative reasoning).
