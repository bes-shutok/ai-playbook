# Plan: Enumerate standing worktrees and ad-hoc claims in the survey censuses

Backlog origins (scope of record):
- docs/history/backlog/2026-12-04-stuck-worktree-census-gaps.md

Driving force: automation
Surface: agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/decisions.md, and agents/skills/maintenance/SKILL.md.
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Cause evidence: the origin row above and the 2026-12-04 operator worktree census it records.
Machinery admission: witness docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md. The standing default settles the small priced net growth ask. Expected catch frequency: each stranded branch-resident item or in-worktree record, the witnessed class being three items in four days. False-positive cost: one report-only census line per survey, never a block. Review date 2027-03-08.
Gate delta: the Branch-claim consult's branch read and the dispatch gate's claim vocabulary gain the two contracted ad-hoc prefixes. Matching and skip semantics stay unchanged. No new gate, validator posture change, receipt, seal, pin, or ledger is added, and both census arms are report-only.
Plan review record: the review series .ai-playbook/reviews/2026-12-09-plan-review-stuck-worktree-census-gaps-r*.md. The highest rN is authoritative, including any residual-findings list.
Execution budget: 1h total, largest task 0.5h
Executed: yes (227cefda80a6ac2b0ddecd90aec96a2da245298a)
Growth payment: the survey-arms change adds about 0.95 kB and deletes about 0.25 kB. The decisions.md change adds about 0.55 kB and deletes about 0.2 kB. Both edits land in the same change. Both files sit over their advisory caps pre-change (survey-arms.md 94563 over 85706), so the residuals deepen existing advisory breaches. The gate's breach report is the record, per the anti-growth rules.

## Terms

- Standing worktree: a registered worktree other than the primary checkout and the surveying checkout.
- Work inventory: branches and worktrees read as work to report, not only as occupancy to skip.
- Records-at-risk: untracked non-ignored files inside a standing worktree that a teardown would destroy.
- Report-only: the signal reports and never blocks.
- Practiced ad-hoc prefixes: the branch prefixes `work/*` and `adhoc/*`, long used by ad-hoc runs with no contract home.

## Why

The 2026-12-04 operator census found three stranded work items no fleet lane had reported. One plan sat only on its branch, so the main-tree censuses never saw it. One intake record sat untracked inside a standing worktree, one teardown away from silent loss. The claim machinery models branches as occupancy, never as work inventory, and the work censuses read the main tree only.

## Gist & Examples

TLDR: the survey gains a worktree work-inventory census, a records-at-risk probe extension, and a contract home for the practiced ad-hoc claim prefixes (driving force: automation). Dead-session residue then surfaces within one survey cadence.

Before: a branch-resident plan or an untracked record inside a standing worktree appears in no census. The consult and the dispatch gate read only the three claim prefixes, so `work/*` and `adhoc/*` residue is invisible to every lane.

After: every survey lists standing worktrees with tip subject, idle age, and linkage, and enumerates their untracked non-ignored files as records-at-risk. The consult's branch read and the dispatch gate's vocabulary also read `work/*` and `adhoc/*`. Every new signal is report-only and the occupancy skip behavior for the existing prefixes is unchanged.

Edge cases: an unattributed worktree reports with linkage unknown, never blocks. A worktree inside the surveying checkout is the surveying session's own and is excluded. Teardown still requires the existing evidence gates; the records-at-risk listing only makes the stakes visible first.

## Outcome

Dead-session residue surfaces to the operator within one survey cadence, and a routine teardown can no longer destroy records silently.

## Assumptions

- Every old replacement literal in this plan is byte-exact and unique in its file at the authoring base c40c1b973. The r1 fold corrected Replacement 5's connector and re-verified the full set.
- The presence probe bullet and the Branch-claim consult bullet are single bullets in survey-arms.md, so each replacement is one in-line edit.
- The dispatch-gate vocabulary sentence is one bullet in SKILL.md, and the Ad-hoc backlog arm is one bullet in decisions.md.

Decision points requiring a grill: none remain.

## Standing constraints

- The occupancy skip behavior for `exec/*`, `plan/*`, and `fix/*` stays unchanged.
- Both census arms stay report-only and never block a lane or a landing.
- The probe's existing live-classifier set stays unchanged; only the records-at-risk sentence is added.
- Known residual: the strand-liveness operation enumerates claim-level candidates from its own narrower branch reads. The widened prefixes reach the consult's report but not claim-level strand detection; the same drift pre-exists for `fix/*`.
- Never push to origin.

## Evaluation Criteria

**Quality dimensions:** exact line replacements. Every new signal is report-only. The Validation Commands' grep pins cover the census row shape, the records-at-risk enumeration, and the widened vocabulary reads.

**Done when:**

- The survey carries the worktree work-inventory census arm with tip subject, idle age, and linkage, report-only.
- The presence probe enumerates standing worktrees' untracked non-ignored files as records-at-risk before any teardown.
- The consult's branch read and the dispatch gate's claim vocabulary read the two contracted ad-hoc prefixes.
- The Ad-hoc backlog arm names the prefixes as the vocabulary's contract home.
- The byte-budget gate, the hygiene scan, and the text gates pass.

**Ship when:** none; every condition above is repository-verifiable at landing.

## Review Scope

- agents/skills/maintenance/survey-arms.md
- agents/skills/maintenance/decisions.md
- agents/skills/maintenance/SKILL.md

## Tasks

### Task 1: survey-arms.md census arms, consult vocabulary, and payment trims (0.5h)

Replacement 1, `agents/skills/maintenance/survey-arms.md:19`, the consult's branch read:

- old: ``Read `git branch --list 'exec/*' 'plan/*' 'fix/*'` and `git worktree list` once per survey.``
- new: ``Read `git branch --list 'exec/*' 'plan/*' 'fix/*' 'work/*' 'adhoc/*'` and `git worktree list` once per survey.``

Replacement 2, a new census bullet inserted between the Branch-claim consult bullet and the Queue-depth token bullet:

- new bullet:

```markdown
- Worktree work-inventory census (witness: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md): every survey lists standing worktrees (the `git worktree list` entries other than the primary checkout and the surveying checkout) with the tip subject (`git log -1 --format=%s <tip>`), the idle age (the Branch-claim consult's activity rule), and the linkage (the scheduler-state `children[]` entry, prompt entry, or plan file naming the branch or slug), report-only beside the queue-depth token's record home; linkage unknown is reported as unknown; the census never blocks selection, never mutates, and never reclassifies the consult's occupancy reads.
```

Replacement 3, `agents/skills/maintenance/survey-arms.md:17`, the probe tail:

- old: `the probe is report-only and never removes or moves anything itself.`
- new: `the probe is report-only and never removes or moves anything itself. The probe also enumerates each standing worktree's untracked non-ignored files as records-at-risk before any teardown: the same porcelain command run inside the worktree, untracked non-ignored entries at every depth, the probe's top-level-entry filter not applied, reported beside the worktree work-inventory census rows.`

Replacement 4, `agents/skills/maintenance/survey-arms.md`, the certification bullet's no-line tail (payment trim):

- old: `and a run with no final `OUTCOME:` line is tool error per the contract's no-line rule (stop, re-derive from disk).`
- new: `and a run with no final `OUTCOME:` line is tool error per the contract's no-line rule.`

Replacement 5, `agents/skills/maintenance/survey-arms.md`, the dirty-primary bullet's no-line tail (payment trim):

- old: `; a run that ends with no final `OUTCOME:` line is tool error per the contract's no-line rule: stop and re-derive the tree state from disk.`
- new: `; a run with no final `OUTCOME:` line is tool error per the contract's no-line rule.`

Replacement 6, `agents/skills/maintenance/survey-arms.md`, the stray-close narrative (payment trim):

- old: `(six unexecuted archives restored for execution; the full record at docs/history/plans/completed/2026-10-03-stray-close-incident-dossier.md)`
- new: `(full record: docs/history/plans/completed/2026-10-03-stray-close-incident-dossier.md)`

Replacement 7, `agents/skills/maintenance/survey-arms.md`, the carrier-liveness staleness clause (payment trim):

- old: `; no liveness pass runs between survey turns yet, so the notes entry is the trace of record; `
- new: `; the notes entry is the trace of record; `

Replacement 8, `agents/skills/maintenance/survey-arms.md`, the carrier-liveness meta pointer (payment trim):

- old: ` (the one-shot-fire-outcome pattern's shape and safeguard)`
- new: (deleted)

### Task 2: decisions.md ad-hoc prefix contract home and payment trim (0.25h)

Replacement 1, `agents/skills/maintenance/decisions.md`, the Ad-hoc backlog arm bullet, one sentence inserted after its first sentence:

- new sentence: `The arm's practiced claim prefixes are `work/*` and `adhoc/*`, named here as the vocabulary's contract home, so the Branch-claim consult's branch read and the dispatch gate's claim vocabulary read them beside `exec/*`, `plan/*`, and `fix/*`; these two are this row's only widened readers, and the landed-plan disposition fence, D2's selection-time consult, and the Ad-hoc candidate consults bullet keep their existing prefix sets until a later row widens them.`

Replacement 2, `agents/skills/maintenance/decisions.md`, the Ad-hoc candidate consults bullet (payment trim):

- old: `(D2's branch-claim consult mirrored, its stalled-takeover carve-out included: a candidate whose only claim is a survey-recorded stalled claim admits under D1's carve-out and claims the takeover name per the generic claim refusal's stalled routing, `agents/skills/execute-plan/worktree-first.md` Claim)`
- new: `(D2's branch-claim consult mirrored, its stalled-takeover carve-out included, `agents/skills/execute-plan/worktree-first.md` Claim)`

### Task 3: SKILL.md dispatch-gate vocabulary (0.25h)

Replacement 1, `agents/skills/maintenance/SKILL.md`, the child-dispatch claim check:

- old: `- A new child dispatch of either lane requires that its target has no `exec/*`, `plan/*`, or `fix/*` branch or worktree (the branch is the claim; see the Step 2 branch arms).`
- new: `- A new child dispatch of either lane requires that its target has no `exec/*`, `plan/*`, `fix/*`, `work/*`, or `adhoc/*` branch or worktree (the branch is the claim; see the Step 2 branch arms).`

No other file changes. The occupancy skip semantics for the existing three prefixes stay byte-identical, because the widened reads only add recognition for the two contracted prefixes.

## Validation Commands

- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`
- `grep -c "Worktree work-inventory census" agents/skills/maintenance/survey-arms.md  # expect 1`
- `grep -c "records-at-risk" agents/skills/maintenance/survey-arms.md  # expect 1`
- `grep -c "'work/\*' 'adhoc/\*'" agents/skills/maintenance/survey-arms.md  # expect 1`
- `grep -c '`work/\*`, or `adhoc/\*` branch or worktree' agents/skills/maintenance/SKILL.md  # expect 1`
- `CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file docs/history/plans/2026-12-09-stuck-worktree-census-gaps.md`
- `python3 scripts/check_sentence_length.py docs/history/plans/2026-12-09-stuck-worktree-census-gaps.md`
- `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh`

## Execution note (2026-12-09)

Executed in worktree exec/stuck-worktree-census-gaps-t1 on branch exec/stuck-worktree-census-gaps, base `5b724c828`. Implementation commit `227cefda80a6ac2b0ddecd90aec96a2da245298a` carries the three-file delta (+10/-9): all 11 literal replacements applied with zero deviations.

Panels: focused r1 doing-code-review over the full delta, verdict ready=yes, counts 0 critical, 0 high, 0 medium, 0 Low. The panel verified all 11 replacements byte-exact against the plan fences by mechanical extraction. It proved only the two contracted readers plus the contract-home sentence carry the widened prefixes. It confirmed the records-at-risk append preserves the probe's live-classifier set. Plan review of record: the r1 series in the reviews directory.

Measured growth: survey-arms +1033/-246 bytes and decisions +461/-170 bytes, matching the disclosure. Both files deepen pre-existing advisory breaches, the gate's breach report being the record. Validation: budget gate 0 blocking, all four grep pins at 1, sentence gate 0 over 25, em-dash clean on the plan and all three changed files, hygiene scan PASS. Zero new lessons. Budget OUTCOME: pass.

This archive commit deletes the origin row `docs/history/backlog/2026-12-04-stuck-worktree-census-gaps.md` in the same commit.
