> Rejected 2026-11-23 before execution, operator decision: the answer on the question file docs/history/questions/2026-11-23-finalize-stale-ledger-tip-no-sanctioned-arm.md (closed with this archive, its for: list empty) is "Drop the plan"; both witnessed incidents ran under closeout checks deleted on 2026-11-22 (e7abdec40), so the failure cannot repeat in that form. The plan and its backlog row closed in the landing commit 304ba6247, whose message carries the same record. Revival is a new decision through the normal lifecycle.

# Plan: Sanctioned re-bind arm for mid-finalize base moves
Surface: agents/skills/done/SKILL.md
Fix level: mechanism
Triggers: T1 yes, T2 yes, T3 yes, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-23-finalize-stale-ledger-tip-no-sanctioned-arm.md

Backlog origin: docs/history/backlog/2026-11-22-finalize-stale-ledger-tip-no-sanctioned-arm.md
Driving force: code-quality
Plan review record: the review series .ai-playbook/reviews/2026-11-23-plan-review-finalize-stale-ledger-tip-no-sanctioned-arm-r*.md (the highest rN is authoritative, including any residual-findings list; `finalize-stale-ledger-tip-no-sanctioned-arm` is the plan file name without its date prefix, in lowercase).
Execution budget: 0.5h total, largest task 0.5h
Execution dependency: docs/history/plans/2026-11-22-root-cause-gate.md (open sibling whose task also modifies `agents/skills/done/SKILL.md`'s landing step; per the Seam rule both plans' executions are strictly sequenced, and whichever execution runs second re-anchors on the first landed form before touching the shared section and, in that ordering, re-derives its Machinery-admission pricing against the landed protocol before adding its sentence)
Executed: no

## Terms

- Finalize: the done skill's closeout tail around the landing step, where the session checks state it captured earlier against the landed outcome.
- Captured expectation: repository state a session reads and holds before the landing (a digest, a record-series tip, a checklist state) that a later finalize check compares against.
- Base move: a rebase inside the landing helper or a peer landing advancing the base, changing the landed bytes or base tip between the capture and the finalize check.
- Re-bind: the sanctioned arm: re-derive the expected value from the post-move landed bytes, record the substitution (captured value, re-derived value, cause) in the run record, then re-run the check.
- Proceed-on-gates: the witnessed unsanctioned fallback: skipping the failed capture check and finishing on the independent remaining gates with a named deviation.
- Sanctioned arm: the one documented response this plan lands, replacing per-session improvisation.
- Landing helper: `scripts/land_squash.sh`, the script the done skill's landing step invokes to squash, rebase, test, and fast-forward the branch.
- Run record: the session's own closeout records in the session tmp tree (the artifacts a run writes to document what it did), where the re-bind substitution is recorded.
- Named deviation: a recorded, explicit statement that a run skipped a documented check and why, the witnessed improvisation's only accountability.
- Review digest: the digest of a plan's reviewed bytes that session-side receipts and ceremony-cited records carry and re-derive from landed bytes (development_lessons #82).
- Ledger: the pre-simplification append-only closeout ledger the second witnessed session hand-appended to; that machinery was deleted by e7abdec40 and the term appears only when naming the witnessed improvisation.
- Requirements buffer: the Phase 1 notes file under the session tmp tree whose recorded decisions and assumptions this plan's Assumptions section carries.

## Why

Two closeouts on 2026-11-21 hit the same defect and improvised two different responses: a mid-finalize rebase moved the base under a captured expectation, the session's check refused, and one run proceeded as a named deviation while another hand-repaired by appending the moved tip. The done skill documents the landing helper's own moved-base retry but no session-side arm for a stale captured expectation, so every occurrence invents its own audit shape.

## Gist & Examples

TLDR: one documented re-bind arm beside the done skill's landing remedies, so a mid-finalize base move gets one uniform, auditable response, for the code-quality force.

Before: a closeout captures the plan's final review digest, then a peer landing or the helper's retry rebase moves the base. The closeout's check of the captured expectation refuses. One witnessed session searched for a sanctioned arm, found none, and proceeded on the independent remaining gates as a named deviation; a second hand-appended the post-move tip to its ledger. Two audit shapes for one defect class in one day.

After: the same closeout reads one sentence in the done skill's Step 3: when a base move invalidates a captured expectation between its capture and a finalize check, re-derive the expectation from the landed bytes, record the re-bind with captured value, re-derived value, and cause in the run record, then re-run the check. The witnessed improvisations are named as the deviation class the arm replaces, so the third occurrence has one documented answer.

Edge cases: the re-derivation itself fails (the landed bytes lack the expected source), the check stays failed and the run reports the mismatch instead of recording a re-bind; the capture is still current (no base move happened), the check's ordinary refusal path applies unchanged.

## Outcome

One documented response for a mid-finalize base move, ending the per-session improvisation the origin row witnessed.

- A session whose captured expectation goes stale mid-finalize follows the named arm: re-derive from the landed bytes, record the re-bind, re-run the check.
- The two witnessed improvisation shapes are named in the skill text as the deviation class the arm replaces.
- The landing helper's own retry behavior is unchanged; the arm covers session-side checks only.

Gate delta: none. The change is one prose duty sentence beside existing remedies; it adds no gate, refusal class, fence, protocol layer, or schema field, and prices its prose-only addition with the origin row's two witnessed divergent-response incidents.

## Assumptions

- assume the arm lands in `agents/skills/done/SKILL.md` Step 3 beside the existing moved-base remedy; basis: the origin row's `where` pointer names agents/skills/done/SKILL.md and its Suggested correction places the arm beside the existing remedies, whose current-surface counterpart is Step 3's failure remedies list.
- assume the origin's seal and ledger vocabulary is rewritten to the current surface; basis: the simplification landing e7abdec40 (2026-11-22) deleted the deferred-squash finalize machinery the row's witnesses ran under, and the current `agents/skills/done/SKILL.md` carries no ledger validation step (read 2026-11-23); the surviving defect class is the session-side captured-expectation check such as a review digest carried by session-side receipts or a ceremony-cited record that a closeout re-derives from landed bytes (development_lessons #82).
- assume re-bind recording is the sanctioned arm and proceed-on-gates stays unsanctioned; basis: simpler-design comparison recorded in the requirements buffer: re-bind preserves the check's integrity at the cost of one recorded line, proceed-on-gates waives the check permanently and its witnessed use produced the second improvisation; the row's Expected section accepts either.
- assume no tooling and no new gate; basis: the entry Prompt's no-tooling constraint, the row's Rejected alternatives (automatic ledger rewrite tooling rejected), and the prompt entry's Machinery admission line (none; duty text beside the existing lock-release and stale-ledger remedies).
- assume seam overlap with the open sibling plan `docs/history/plans/2026-11-22-root-cause-gate.md` (Executed: no), whose task also modifies the same file's landing step, is adjudicated by the sanctioned header-execution-dependency disposition: both plans are open, so the plan declares the execution dependency in its metadata block, the two executions run strictly sequentially, and whichever execution runs second re-anchors on the first landed form before touching the shared section; basis: the plans skill's shared-seam overlap rule's three sanctioned dispositions applied to both plans' Files lists, grepped 2026-11-23; the second execution's re-anchor duty extends to its authorization basis, its Machinery-admission pricing re-derived against the landed protocol before adding its sentence.

Decision points requiring a grill: sanctioned-arm choice: re-bind recording selected over proceed-on-gates fallback (source: origin row Expected and Rejected sections plus the requirements buffer's simpler-design comparison, 2026-11-23, affected plan section: Assumptions and Task 1).

## Standing constraints

- Duty text only: no tooling, no gate, no validator, no schema change; the repository guidelines' Machinery admission protocol bars a new blocker without a witnessed incident and the origin row admits none.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the landed sentence states the trigger (base move between capture and finalize check), the response (re-derive from landed bytes, record captured and re-derived values with the cause, re-run the check), and the boundary (failed re-derivation reports the mismatch), matching the origin row's Expected section.
- minimality: the changed set outside this plan file touches exactly `agents/skills/done/SKILL.md` in the production and test set, plus the record-lifecycle commits the Review Scope bullets record; no other production or test file changes.

**Done when:**
- `agents/skills/done/SKILL.md` Step 3 carries the re-bind arm beside the existing moved-base remedy, naming the two witnessed improvisation shapes as the deviation class it replaces.
- the em-dash gate over the run's changed bytes and the public hygiene scan pass.

**Ship when:**
- none; repository-internal prose change.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/done/SKILL.md` (Task 1)

**Tests:**
- none; duty-text change with no executable behavior

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/history/backlog/2026-11-22-finalize-stale-ledger-tip-no-sanctioned-arm.md`; stays in place at this landing (the landing's rider commit adds the `plan:` front-matter line pointing at this plan, so findings on the row at landing time are plan-related) and is deleted by the execution run's completion commit, never by a task of this plan
- `docs/history/prompts/plan/2026-11-22-finalize-stale-ledger-tip-no-sanctioned-arm.md`; deleted by this landing's rider commit, never edited by a task

## Validation Commands

```bash
bash scripts/check-no-em-dash.sh touched
bash scripts/scan-public-hygiene.sh
```

### Task 1: Land the re-bind arm beside the done skill's moved-base remedy

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/done/SKILL.md`

- [ ] The Step 3 failure remedies carry the re-bind arm: given a captured expectation a mid-finalize base move invalidates, expects the session to re-derive it from the landed bytes, record the re-bind (captured value, re-derived value, cause) in the run record, and re-run the check, with a failed re-derivation reporting the mismatch [class: IMPLEMENTATION_REQUIRED]
- [ ] The arm text names the two witnessed improvisation shapes (proceeding on independent gates as a named deviation; hand-appending the moved tip) as the deviation class it replaces [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: `bash scripts/check-no-em-dash.sh touched` and `bash scripts/scan-public-hygiene.sh` exit 0 over the changed bytes [class: REPOSITORY_TEST]
- [ ] Commit: `done: name the sanctioned re-bind arm beside the moved-base remedy`
