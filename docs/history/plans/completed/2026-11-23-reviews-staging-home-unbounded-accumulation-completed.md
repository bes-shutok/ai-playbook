# Plan: Sweep the reviews staging home under an age bound

Backlog origin: docs/history/backlog/2026-11-22-reviews-staging-home-unbounded-accumulation.md (the row was deleted by the recurrence decline 1f9261b65; its scope of record is preserved in the answered operator question file docs/history/questions/2026-11-23-reviews-staging-home-sweep.md and in this plan's Terms and Assumptions)
Driving force: efficiency
Surface: .ai-playbook/reviews/, docs/history/
Fix level: symptom
Triggers: T1 yes, T2 no, T3 yes, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-23-reviews-staging-home-sweep.md
Plan review record: the review series .ai-playbook/reviews/2026-11-23-plan-review-reviews-staging-home-unbounded-accumulation-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.25h
Executed: yes (3b19b7cb8)

## Terms

- staging home: the gitignored directory `.ai-playbook/reviews/` in the primary checkout where review staging records accumulate.
- age bound: 7 days of no activity; a record whose modification time is older than 7 days at sweep time is stale. This is the repository's stale-claim horizon used as the precedent.
- residue trees: `reviews/reviews/` (a double-nested mirror) and `quarantined-peer-2026-11-04/` under the staging home, both left behind by retired layouts.
- sweep record: the one dated report this plan writes, stating the bound, counts, and what left.
- transfer-in: the recipe that copies gitignored inputs, including the staging home, into a fresh run worktree.
- bulk-declare: a closeout pass that declares many staging records foreign in one run.
- live peer: a run still in flight whose staging records its closeout may still consume.

## Why

The staging home only ever accumulates: every run writes records into the gitignored `.ai-playbook/reviews/` directory and nothing deletes them. It held 228 MB across 24,658 files on 2026-11-23, and transfer-in copies it into every fresh worktree, so every run pays a growing copy and classification tax. The operator chose a one-time age-bounded sweep with a written record over a staging-home redesign.

## Gist & Examples

TLDR: one age-bounded sweep deletes stale staging records and the two retired-layout residue trees and records what left, because the unbounded corpus taxes every run through transfer-in and closeout classification (efficiency).

Before: 24,658 files spanning months, including the `reviews/reviews/` and `quarantined-peer-2026-11-04/` residue trees; one closeout bulk-declared 24,516 records foreign and sat through multi-hundred-KB tool-output walls.
After: the staging home holds only records with activity inside the last 7 days outside the deleted residue trees and the excluded standing-plan series; the residue trees are gone, and a dated tracked report states the bound and the counts. Transfer-in is byte-unchanged.

## Outcome

Empty the accumulated stale review-staging records under a stated age bound and record the sweep.

- The staging home holds only records whose activity falls inside the 7-day bound, outside the deleted residue trees and outside the excluded standing-plan series; a live peer's fresh records are untouched.
- The two residue trees are deleted wholesale.
- A dated sweep record under `docs/history/` states the bound, the pre and post counts, and what left, so the operator sees what the sweep removed.
- No script, gate, or recurring duty is added; transfer-in stays byte-unchanged.

Gate delta: none (removal-only; no gate, check, refusal class, schema field, or dispatch pause is added or removed; the sweep record is one-time run output, not standing machinery).

Follow-up disposition: if the staging home again grows past its pre-sweep size, or a closeout bulk-declare again witnesses an output wall, re-file through backlog capture citing the sweep record as the prior disposition; the declined entry's rejected recurring-duty arm stays rejected unless that re-filing witnesses recurrence.

## Assumptions

- assume the activity bound is 7 days of no activity; basis: the declined entry names the repository's 7-day stale-claim horizon as the activity precedent, and the answered question file records "Sweep now" with the concrete bound left to this plan.
- assume the sweep record is one dated tracked markdown file under `docs/history/`; basis: the entry's operator-visible sweep record arm; a single tracked dated file is the smallest operator-visible form and adds no ledger.
- assume the sweep targets the primary checkout's staging home only; basis: the corpus lives in the primary checkout, and worktree copies are transient fan-out removed at teardown.
- assume records with activity inside the bound stay regardless of type except inside the two residue trees, which are deleted wholesale regardless of age, including their inside-bound members; basis: the entry's scope arms and the answered question file.
- assume review-record files outside the two residue trees whose series a standing plan cites are excluded from deletion: a standing plan is any plan file still at the top level of `docs/history/plans/`, whether its header reads Executed yes or no (archived plans' series stay deletable); a cited series glob matches every file its expansion reaches, including optional run-id infix variants, and an excluded round's same-round `.stats.json` sidecar is excluded with it; inside the residue trees the wholesale deletion wins even for a cited series, the trees' files being retired-layout mirror copies; basis: a future landing's cited-receipt existence check reads the series, and the primary reviews home is their only durable home.
Decision points requiring a grill: none remain.

## Standing constraints

- Touch nothing tracked by git except the new sweep record file under `docs/history/`.
- Add no script, gate, validator, recurring duty, or ledger; the sweep is one-time shell work recorded in the report.
- Do not edit the transfer-in recipe (`agents/skills/execute-plan/worktree-first.md`); it stays byte-unchanged.
- Outside the two residue trees, the modification-time bound is the only staleness test; a record inside the bound is never deleted, even if its name looks stale. The residue trees are deleted wholesale regardless of age.
- Deletion skips every review-record file outside the two residue trees whose series a standing plan cites: a standing plan is any plan file still at the top level of `docs/history/plans/`, whether its header reads Executed yes or no; the series glob matches every file its expansion reaches, including optional run-id infix variants, and an excluded round's same-round `.stats.json` sidecar is excluded with it. The exclusion is location-scoped: inside the two residue trees the wholesale deletion wins even for a cited series, because the trees' files are retired-layout mirror copies. The primary reviews home is those records' only durable home.
- Run the deletions against the primary checkout's staging home; never sweep another checkout's copy.

## Evaluation Criteria

**Quality dimensions:**
- correctness: every deleted record either sits inside a residue tree (wholesale, regardless of age) or sits outside the residue trees with a modification time older than the bound and outside the excluded standing-plan series; zero records inside the bound outside the residue trees and the excluded series are deleted (the deletion list reconciles against the captured pre-state).
- completeness: both residue trees are absent afterward; the sweep record states pre and post file counts and byte totals that reconcile with the captured evidence.
- restraint: git status after the sweep shows only the new sweep record; no skill, script, or hook file changed.

**Done when:**
- `find .ai-playbook/reviews -type f -mtime +7` returns nothing outside the excluded standing-plan series (the residue trees are gone entirely).
- `reviews/reviews/` and `quarantined-peer-2026-11-04/` no longer exist under the staging home.
- the dated sweep record exists under `docs/history/`, carrying the bound, pre and post counts and byte totals, and the residue-tree deletions.
- `agents/skills/execute-plan/worktree-first.md` is byte-unchanged against the base branch.

**Ship when:**
- nothing; the change is local to this machine's checkout. No deploy, cross-team, or release step exists for this plan.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `.ai-playbook/reviews/` (Task 1) (gitignored staging home; the swept target, not a tracked path)

**Tests:**
- none; verification lives in the task checklists and Validation Commands

**Documentation:**
- `docs/history/2026-11-23-reviews-staging-home-sweep.md` (Task 2) *(new)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, or contradicts a contract the plan changed. Otherwise drop with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/execute-plan/worktree-first.md`; the transfer-in recipe is frozen by this plan (the adjacent executed plan owns it)
- any staging-home redesign (rotation, home relocation, per-run isolation); the operator declined it in the answered question file

## Validation Commands

Run these after the sweep, from the primary checkout; they are filesystem and git probes that read green only once the sweep has run:

```bash
find .ai-playbook/reviews -type f -mtime +7 | wc -l        # expect 0 outside the excluded standing-plan series
test ! -e .ai-playbook/reviews/reviews && test ! -e .ai-playbook/reviews/quarantined-peer-2026-11-04 && echo "residue gone"
git diff --stat main -- agents/skills/execute-plan/worktree-first.md   # expect empty
```

The sweep record's own gates (the em-dash file gate and the public hygiene scan) run inside the executing run against the record file per Task 2's checklist; they are not primary-checkout probes here. Record each pinned command's observed outcome in the run log; a pinned command reports what it returned, never an assumed result. Authoring-time outcomes observed 2026-11-23: the em-dash gate and the public hygiene scan returned pass over the current plan bytes, and the pre-round readiness check returned OUTCOME: pass.

### Task 1: Sweep the staging home under the bound

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `.ai-playbook/reviews/` (gitignored; swept in place)

- [x] Capture pre-state evidence for the report: total file count, total bytes, the count of records older than the bound, the file listing of both residue trees, and the review-record series lines of every standing plan file at the top level of `docs/history/plans/` [class: IMPLEMENTATION_REQUIRED]
- [x] Delete the two residue trees wholesale regardless of age: given `reviews/reviews/` and `quarantined-peer-2026-11-04/` exist under the staging home, expects both trees absent afterward with their file counts recorded, including their inside-bound members [class: IMPLEMENTATION_REQUIRED]
- [x] Exclude standing plans' cited review-record series outside the two residue trees from deletion: given the captured series lines from every top-level plan under `docs/history/plans/`, expects every file matching a cited series glob outside the residue trees, including optional run-id infix variants and each excluded round's same-round `.stats.json` sidecar, still present after the sweep, while inside the residue trees the wholesale deletion wins [deviation: the applied exclusion glob matched bare dated rounds only and missed this series' run-id infix variants; 11 pd14a5b90 infix files of the machinery-cli series were deleted contrary to this expectation; see the sweep record's Deviation and recovery attempts section] [class: IMPLEMENTATION_REQUIRED]
- [x] Delete every record outside the two residue trees and outside the excluded standing-plan series with modification time older than the bound: given the captured pre-state, expects zero files older than 7 days remain outside the residue trees and the excluded series, and no file with modification time inside the bound outside the residue trees and the excluded series was deleted, reconciled against the pre-state capture [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given a record outside the residue trees and the excluded series with modification time inside the bound whose name looks stale, expects it still present after the sweep [class: REPOSITORY_TEST]
- [x] Verify: the find command in Validation Commands returns 0 outside the excluded series and both residue paths are absent; the sweep writes nothing tracked, so Task 1 has no commit [class: REPOSITORY_TEST]

### Task 2: Write the dated sweep record

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/history/2026-11-23-reviews-staging-home-sweep.md` *(new)*

- [x] Write the sweep record: given the captured evidence from Task 1, expects the record to state the bound, the pre and post file counts and byte totals, the residue-tree deletions with their counts, the actual sweep date, and the follow-up re-filing route [class: IMPLEMENTATION_REQUIRED]
- [x] Run the repository text gates over the record: given the record file, expects the em-dash file gate and the public hygiene scan to pass [class: REPOSITORY_TEST]
- [x] Commit: `docs: record the reviews staging home sweep` [class: IMPLEMENTATION_REQUIRED]

## Disposition of execution (2026-11-24)

Executed in full by the maintenance execution lane (claim exec/reviews-staging-home-unbounded-accumulation-t1 from main at e74c7a2fb). Task 1 swept the primary checkout's gitignored staging home under the 7-day bound: pre-state 24,667 files / 189,123,856 bytes; residue trees `reviews/` (11,715 files) and `quarantined-peer-2026-11-04/` (8 files) deleted wholesale; 11,756 age-bound deletions; post-sweep 1,188 files / 6,878,118 bytes; nothing tracked written by the sweep. Task 2 wrote docs/history/2026-11-23-reviews-staging-home-sweep.md (the dated sweep record, gates green) and committed it with the plan's checkbox ticks.

Deviation, disclosed: the applied exclusion glob matched bare dated rounds of the machinery-cli-operand-self-description standing series but missed its run-id infix variants, so 11 protected series files (pd14a5b90 rounds r2-r6, their same-round .stats.json sidecars, and -pd14a5b90-reconciliation-r4.md) were deleted contrary to the Standing constraint; the gitignored staging home was their only durable home and no copy exists elsewhere on the machine. In-session recovery was refused by the host (local-snapshot mount requires root, no sudo; Time Machine destination mounts refuse reads), so the sweep record carries the full deviation disclosure, the evidence pointers, and the operator-side recovery route. Plan checkbox 3's tick carries a bracketed deviation note instead of an unqualified conformance claim.

Review: focused 3-worker panel r1 caught the gap (2 High blocking verified true before folding, plus 1 Low); the fold commit amended the record honestly. Round 2 (fresh, blind correctness-completeness plus contract-docs) re-derived every claim from disk and returned 0 blocking; its 2 Low precision findings folded comment-only. Exit verdict ready=yes at round 2 of cap 3. All 9 checkboxes ticked.

## Disposition of question file

Retroactive record dated 2026-11-24: the question-file closeout duty (agents/skills/plans/plan-lifecycle.md, "Question-file closeout") landed after this plan's archive, so the section is appended now; every pre-existing byte above is unchanged.

- Question file: docs/history/questions/2026-11-23-reviews-staging-home-sweep.md
- Resolution: operator (header)
- Operator's answer, verbatim: "Author the cleanup plan (Recommended)."
- Deciding evidence: the operator answered 2026-11-23 (the question file's asked date) by directing the cleanup plan; the plan was archived 2026-11-24; the question's `for:` list named this plan among paths that no longer exist on disk, so the settled file is deleted in the same commit as this section, with the deciding commit digests carried by that commit's message.
