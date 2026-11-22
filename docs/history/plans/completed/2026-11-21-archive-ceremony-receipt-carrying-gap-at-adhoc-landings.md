# Plan: Maintenance Lane Block Continuity

Authoring claim: 2026-11-19-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md (session sess_b42cfbcf-19fe-498a-b943-925bfca6c16b)

Backlog origins (scope of record):
- docs/history/backlog/2026-11-21-maintenance-resume-carrier-after-time-bounded-lane-blocks.md
- docs/history/backlog/2026-11-21-log-write-sweep-span-ambient-manifest-misattribution.md
- docs/history/backlog/2026-11-21-archive-lands-unchecked-task-boxes-silent-ceremony-debt.md
- docs/history/backlog/2026-11-19-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md

Driving force: automation
Plan review record: the staging series .ai-playbook/reviews/2026-11-21-plan-review-archive-ceremony-receipt-carrying-gap-at-adhoc-landings-r*.md (the highest rN for this source-plan path is authoritative, including any deferred-residual list)
Execution budget: 2.25h total, largest task 1.5h
Executed: yes (pre-squash branch tip fdb831c1d; Phase 3 rounds r1+r2, 0 blocking)

## Terms

- ad-hoc landing: a worktree landing performed by the land-worktree helper outside a done-skill closeout run.
- archive-ceremony gate: the landing-sweep check in `scripts/done_sweep_gates_lib.py` that refuses when an archived plan in the evaluated span carries missing completion receipts or unchecked task boxes.
- ambient run manifest: the newest confirmed run-start marker's manifest under the shared done-session directory, inherited by a transaction that bound none of its own.
- D-20: the operator directive `docs/maintenance/operator-directives.md` "D-20: decayed checkout record state" whose five decay conditions gate self-repair of refused record state, including the 2-hour age floor.
- pinned span base: the `archive_ceremony_pinned_span_base` context field that replaces manifest-derived span derivation inside the archive-ceremony arm.
- landing rider: a commit landing on the authoring branch before the squash so the landing commit carries it.
- resume carrier: a one-shot scheduled automation that re-enters a parked run at a future minute.
- standing arming margin: the 10-minute margin the quota-policy mid-run wall arm adds past a window boundary.
- archive-ceremony debt: the missing completion receipt or unchecked task box state on an archived plan that the archive-ceremony gate refuses on.
- completion receipt: the `*-plan-review-<slug>-exec-r<N>` execution-review record proving an executed plan's completion.
- primary log-write transaction: a ref-bound commit through `scripts/done_run.sh commit` that stages a rolling prompt log or its sibling receipt ledger.
- captured base: the `--expected-oid` starting ref the transaction verifies against primary HEAD before staging.
- time-bounded stand-down: a stand-down whose blocking condition carries a known future resolution time, such as the D-20 age floor.
- parked-state path: the explicit-rooted file recording a parked run's resume notes, named by the authoring claim's `parked-state:` line.
- shape (a) / shape (b) / shape (c): the archive-surfacing shapes of `_derive_archived_plans` - staged or worktree archives, committed archives in the evaluated span, and stale plan-deliverables twins (span-independent).
- stale-deliverables twin: an archived plan surfaced by shape (c) because a stale plan-deliverables line names its pre-archive path.
- pending_dispatch park-with-payload fallback: parking the dispatch intent record plus its payload copy as one paired write when the carrier create is refused.
- one-listing coverage consult: the arming-time single listing that matches an existing carrier by repository root, lane marker, and fire-time window before creating a new one.
- pin transport: the new landing CLI flag channel delivering the captured base to the sweep invocation.
- commit-shard helper seam: the doctored-helper pattern (TEMP_RUNNER_HELPERS) of the wrapper commit shard's tests, capturing the sweep subprocess invocation.

## Why

A foreign maintenance lane stood down with abundant quota because an archive-ceremony refusal attributed a peer landing's record debt to its transaction through an ambient stale manifest span, and the time-bounded block left no carrier to resume the loop. Landings should verify their own ceremony debt, log-writes should be gated only by their own span, and time-bounded stand-downs should arm their own resumption.

## Gist & Examples

TLDR: landings front-run their own archive-ceremony debt, log-write sweeps pin their span to the transaction's own captured base, and time-bounded stand-downs arm a resume carrier past the bound, so a foreign lane never stands down on peer debt and a decay-window block never leaves the loop dark.

Before: the 2026-11-21 13:44Z and 13:46Z freeze attempts were refused `archive-ceremony` over an archived plan whose single unchecked box a peer landing had deposited 20 minutes earlier; the refusing session owned none of those bytes, the span came from a manifest started 15 hours earlier by another run, and the session ended with no carrier armed although the block self-cleared at a known minute.
After: the same transaction passes (its own span holds no archives), the depositing landing would have verified and repaired the box itself at closeout, and a stand-down on a bound with a known future resolution arms one one-shot resume carrier just past it.

## Outcome

One plain sentence: the maintenance loop keeps moving through foreign landing debt and time-bounded integrity blocks without human re-triggering.

- A pair-carrying primary log-write transaction is refused by the archive-ceremony gate only for archive debt in its staged or committed-own-span shapes; peer-span misattribution refusals of the witnessed class stop firing, and the shape (c) stale-deliverables residual stays span-independent by design.
- An ad-hoc landing that archives an executed plan verifies at closeout that the completion receipt exists and no task box is left unchecked, repairing either as a landing rider, so the debt never outlives the landing.
- A stand-down whose blocking condition carries a known future resolution time arms exactly one one-shot resume carrier past the bound carrying the parked-state path; non-time-bounded stops arm nothing.

Gate delta: removes one false refusal class on foreign log-writes (the ambient-span peer-debt misattribution of the archive-ceremony gate, witnessed twice 2026-11-21; false-positive cost none for own-span debt, which stays refused; review date 2027-02-21); adds two fail-closed guards scoped to the new pin transport only (an unresolvable or malformed pin delivery refuses; a moved HEAD at the sweep boundary refuses with the caller's reselect-and-rerun retry), neither opening a new refusing state on pre-existing flows, and adds no gate, validator, lock, or ledger - the landing front-run duties are prose duties front-running the existing archive-ceremony check, and the resume-carrier arm is a duty sentence reusing the existing one-shot dispatch primitive; blocking review-layer duties: none.

## Assumptions

- The commit-path sweep inherits its span from the ambient newest confirmed run-start marker when its transaction binds no manifest; observed 2026-11-21 13:44Z (`run-manifest-20261120T225508Z-888f01aac937.json` selected, span covering the peer archive landed 13:24:08Z).
- The existing pinned-span channel (`archive_ceremony_pinned_span_base`) is honored by the shape (b) derivation, so setting it from the transaction replaces ambient attribution without touching the gate's check logic; read at `scripts/done_sweep_gates_lib.py` `_archive_ceremony_span_base` and `_derive_archived_plans`.
- Staged or worktree archives owned by the transaction still gate through shape (a), which the pin does not affect; the witnessed repair class (a marked backfill completion record) is the sanctioned box remedy.
- All three 2026-11-21 origin rows declare `Class: fix-class`; each arm removes a block or false positive or adds a sanctioned exit, so no origin-cited no-exit justification is needed.
- The pin applies to every commit-path sweep (done-run closeout and per-task commits included): for every pair-carrying transaction shape (b) evaluates an empty own range, with no true-catch loss because each depositing commit's own sweep still gates its staged archive via shape (a) and the finalize/post-landing report stays manifest-bound.
- Plain-commit flows whose invocation binds no ref pair keep the ambient span; that residual misattribution class is accepted scope for this plan (the witnessed incident was a pair-carrying rolling-log transaction).
- Finalize asymmetry residual: when a run bound no manifest, the finalize's warning-only report arm falls back to the same ambient derivation and may still name peer debt; the commit-path refusal class is removed, the report-side labeling is a named future remedy, and the asymmetry is accepted as warning-only.
- Task 3 cites the quota-policy mid-run wall arm by reference one-directionally; adding the consumer pointer on the quota-policy side is excluded (the Review Scope out-of-scope note covers its stop-arm semantics, and the recorded decision is reference-only).
- Concurrency residual: the coverage consult deconflicts sequentially only (read-then-create, no lock); concurrent same-bound peers may each arm exactly one carrier per its own stand-down, and re-entry contention is bounded by the existing done lock wait-acquire plus the claim fence, where the losing carrier refuses and re-parks.
Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- correctness: for the staged- and committed-archive shapes (a)/(b) of pair-carrying transactions, the commit-path sweep attributes only the transaction's own archives; a suite case with a stale ambient manifest plus a foreign staged log-write passes under the pin, and the same case with the archive staged by the transaction still refuses; shape (c) stale-deliverables twins are span-independent by design and stay an accepted unchanged residual.
- minimalism: the archive-ceremony check logic, its refusal wording, and the finalize/post-landing manifest-bound semantics are byte-unchanged; the pin rides the existing channel.
- skill-text economy: each duty addition is one bounded insertion in its existing home; the byte-budget gate stays blocking-green.

**Done when:**
- `scripts/test_done_sweep_gates_lib.py` carries the misattribution case green and the own-staged-archive case unchanged green.
- `scripts/done_run.sh` commit path passes the captured base to the sweep invocation; finalize paths unchanged.
- The plans lifecycle duty names both debt classes and both remedy producers; the Phase 0 arm names the carrier duty and the non-time-bounded exclusion.

**Ship when:**
- none (repository-internal change; no external release condition).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `scripts/done_run.sh` (Task 1)
- `scripts/done_sweep_gates_lib.py` (Task 1)

**Documentation/rules and data files:**
- `agents/skills/plans/plan-lifecycle.md` (Task 2)
- `agents/skills/plans/phase-0-placement.md` (Task 3)

**Tests:**
- `scripts/test_done_sweep_gates_lib.py` (Task 1)
- `scripts/test_done_run_wrapper.py` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `scripts/done_sweep_gates.sh` wrapper routing for non-commit lanes; reason: finalize and post-landing semantics stay manifest-bound by design, and the wrapper's other callers are unchanged surfaces this plan does not touch.
- Quota-policy stop-arm semantics (`agents/skills/maintenance/quota-policy.md`); reason: the mid-run wall arm is the mirrored precedent, cited read-only.

## Validation Commands

Validation preamble (authoring-time record, per the plans skill's rule 29): em-dash touched scan over the plan bytes: pass (0 hits). Public hygiene scan: `OUTCOME: pass`. `plan_readiness.py --pre-round`: `OUTCOME: pass` after three iterations (untagged items tagged; Task 2 over-cap item split; commit items tagged). Lib suite baseline: 515 collected, green at authoring (measured). Wrapper commit shard (unittest discovery): 38 tests OK at authoring (measured). `skill_text_budget.py --check`: blocking-green. Rule 19 RED-today evidence: all four duty-presence greps executed at authoring against the target files and fired red (absent text), recorded in the session transcript. Rule 22 mechanical audit: executed after the r1 fold and re-executed after the r2 fold (pin/text byte-identity over each duty pin, shell syntax check over this block).

```bash
REPO="$(git rev-parse --show-toplevel)"
(cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m pytest scripts/test_done_sweep_gates_lib.py -q)
(cd "$REPO" && PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" bash scripts/py_guard.sh python3 -m unittest discover -s scripts -p "test_done_run_wrapper_commit.py")
(cd "$REPO" && bash scripts/check-no-em-dash.sh added-lines --base "$(git merge-base refs/heads/main HEAD)")
(cd "$REPO" && bash scripts/scan-public-hygiene.sh)
(cd "$REPO" && python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-21-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md)
(cd "$REPO" && python3 scripts/skill_text_budget.py --check)
# Duty-presence probes (fail closed on absence; span-scoped to the owning file):
grep -qF "verify that the completion receipt exists for the archived executed slug" "$REPO/agents/skills/plans/plan-lifecycle.md" || { echo "receipt duty missing"; exit 1; }
grep -qF "no task box is left unchecked" "$REPO/agents/skills/plans/plan-lifecycle.md" || { echo "box duty missing"; exit 1; }
grep -qF "arms exactly one one-shot resume carrier past the bound" "$REPO/agents/skills/plans/phase-0-placement.md" || { echo "carrier duty missing"; exit 1; }
grep -qF "arm nothing" "$REPO/agents/skills/plans/phase-0-placement.md" || { echo "non-time-bounded exclusion missing"; exit 1; }
```

### Task 1: Pin the commit-path sweep span to the transaction's captured base

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `scripts/done_run.sh` (Task 1)
- `scripts/done_sweep_gates_lib.py` (Task 1)
- `scripts/test_done_sweep_gates_lib.py` (Task 1)
- `scripts/test_done_run_wrapper.py` (Task 1)

Primary class anchors:
- `_archive_ceremony_span_base` in `scripts/done_sweep_gates_lib.py`
- `archive_ceremony_pinned_span_base` in `scripts/done_sweep_gates_lib.py`

- [x] RED witness: a suite case builds a session dir whose newest confirmed manifest's start commit predates a committed completed/ archive carrying an unchecked box, staging only a rolling-log delta, and delivers the captured base through the landing invocation's argv (today's parser silently skips the unknown flag, so the ambient span refuses); the sweep refuses today naming the peer archive (the witnessed misattribution) [class: REPOSITORY_TEST]
- [x] The new transport case is red before the fix and green after it; the own-staged-archive sibling stays green throughout; the ambient-only arm stays a refusal after the fix by design, covered by the existing committed-archive sibling test [class: REPOSITORY_TEST]
- [x] The commit path delivers its captured base to the sweep through a new landing CLI flag parsed beside `--boundary-class`; unknown arguments are a usage error, never a silent skip; the landing path verifies the delivered base resolves as a commit and refuses on an unresolvable or empty delivery instead of silently disabling the committed-archive shape [class: IMPLEMENTATION_REQUIRED]
- [x] The trailing-arg loop parsing the flag is shared across sweep phases; the usage-error tightening keeps every other phase's existing suite cases green under the full-suite gate [class: IMPLEMENTATION_REQUIRED]
- [x] The sweep entry surface (outside the gate arm) re-verifies HEAD equals the captured base once at the sweep boundary: a moved HEAD is one single-shot refusal naming both oids, and the retry is the caller's reselect-and-rerun under the done lock, never an in-sweep loop; peer rows are never surfaced as this-run [class: IMPLEMENTATION_REQUIRED]
- [x] Finalize and post-landing report paths keep manifest-bound span semantics unchanged; the gate arm's row verification and verdict text stay byte-unchanged; the pinned-field comment and the derivation docstring are updated to name the two setters (the post-landing report entry and the commit-path transport) [class: IMPLEMENTATION_REQUIRED]
- [x] Surface ownership: the moved-HEAD and pin-delivery refusals live in the wrapper and sweep entry surface, never inside the gate arm; the only permitted lib behavior delta is the pinned-current-HEAD derivation exemption, and the new flag's usage and help lines in the lib usage text and the wrapper heredoc are permitted prose [class: IMPLEMENTATION_REQUIRED]
- [x] The rebase-adjustment arm exempts a pinned base equal to sweep-time HEAD from the feature-only correction (note hygiene plus defense for future pin callers: with HEAD-equality enforced the correction routes over an empty diff either way, so the observable effect is suppressing the misleading derivation note), and the suite covers a pinned current-HEAD base so the semantics stay visible [class: IMPLEMENTATION_REQUIRED]
- [x] Safety witness: given the transaction stages its own archive rename with an unchecked box, expects the sweep still refuses (shape (a) gating survives the pin); given no archive is staged or committed in the transaction's own span, expects the sweep passes regardless of peer debt in ambient-span history; given a malformed or empty pin delivery, expects refusal, never a silent pass [class: IMPLEMENTATION_REQUIRED]
- [x] A wrapper-suite case in the commit shard asserts the sweep subprocess receives the pinned base when the ref pair is given and none when absent, via the commit-shard helper seam, never the setup-mode driver [class: REPOSITORY_TEST]
- [x] Run → expect RED: the new transport case fails while the 515 pre-existing lib suite cases stay green (tests and commands are selected at execution from repository evidence) [class: REPOSITORY_TEST]
- [x] Write minimal implementation [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the full lib suite and the wrapper commit shard pass including the new transport case, the malformed-pin refusal case, and the own-staged-archive safety sibling [class: REPOSITORY_TEST]
- [x] Commit: `feat: pin commit-path archive-ceremony span to the transaction's captured base` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Landing closeout front-runs archive-ceremony debt verification

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/plans/plan-lifecycle.md` (Task 2)

- [x] Insert the duty as one new list bullet immediately after the landing-closeout bullet whose text ends "so the archive move relocates or rewrites no review record", so the rendering shape is byte-deterministic; the bullet carries exactly the two legs the next two items prescribe and states that this front-run precedes the archive move while the Archive-egress check-archive run remains the post-commit backstop [class: IMPLEMENTATION_REQUIRED]
- [x] Receipt leg: the bullet states the ad-hoc landing closeout must verify that the completion receipt exists for the archived executed slug and either carries an existing completion receipt into the landing or repairs an absent receipt as a landing rider via the repository's existing completion-receipt producer in its exec-completion kind (the marked reconstruction) [class: IMPLEMENTATION_REQUIRED]
- [x] Box leg: the bullet states the same closeout verifies no task box is left unchecked per archived executed slug, ticking a box as a landing rider only when the box's named work verifies on the committed state the landing carries (the placement branch tip) per the existing archive-egress check's verification discipline, or landing the explicitly marked backfill completion record licensed by that same bullet, so the debt never outlives the landing [class: IMPLEMENTATION_REQUIRED]
- [x] Probe: the Validation Commands duty-presence greps for both debt classes flip from red-at-authoring to green over the inserted bytes; the em-dash scan over the touched file stays clean [class: REPOSITORY_TEST]
- [x] Commit: `feat: front-run archive-ceremony receipt and box verification at ad-hoc landing closeout` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Time-bounded stand-downs arm a resume carrier past the bound

Context surface: the plan's Terms, this task, and `## Standing constraints` when present; referenced, never restated.

Files:
- `agents/skills/plans/phase-0-placement.md` (Task 3)

- [x] Insert one sentence into the Entry freeze paragraph immediately after the sentence ending "never to the lock-refusal arm's claim delete": a stand-down whose blocking condition carries a known future resolution time (the D-20 age floor) arms exactly one one-shot resume carrier past the bound (the floor plus the standing arming margin), while refusals without a known resolution time arm nothing; the sentence's remaining content is the next two items [class: IMPLEMENTATION_REQUIRED]
- [x] The inserted sentence carries the parked-state path and the re-verified gate order, mirroring the quota-policy mid-run wall arm's shape [class: IMPLEMENTATION_REQUIRED]
- [x] The inserted sentence's arming runs the one-listing coverage consult before the create so no second carrier stacks over an existing quota-wall carrier re-entering the same parked state, and a refused create parks through the pending_dispatch park-with-payload fallback instead of leaving the loop dark; the carrier prompt carries the lane marker (the runtime overlay's Child classification markers section) and the walling session's id so later consults recognize it as coverage [class: IMPLEMENTATION_REQUIRED]
- [x] Probe: the Validation Commands duty-presence greps for the carrier duty and the non-time-bounded exclusion flip from red-at-authoring to green over the inserted bytes; the byte-budget gate stays green [class: REPOSITORY_TEST]
- [x] Commit: `feat: arm a resume carrier past a time-bounded stand-down bound` [class: IMPLEMENTATION_REQUIRED]

## Disposition of migrated backlog items

- docs/history/backlog/2026-11-19-archive-ceremony-receipt-carrying-gap-at-adhoc-landings.md (the original receipt-carrying gap row): covered by this plan's Tasks 1-2; the archive-ceremony span pin and the front-run debt verification are pinned in `scripts/done_sweep_gates_lib.py` and `agents/skills/plans/plan-lifecycle.md`. Origin row deleted in this closeout per the completion pass.
- docs/history/backlog/2026-11-21-archive-lands-unchecked-task-boxes-silent-ceremony-debt.md (unchecked-boxes silent ceremony-debt row): covered by this plan's Task 2 (the landing closeout front-run duty bullet in `agents/skills/plans/plan-lifecycle.md`). Origin row deleted in this closeout per the completion pass.
- docs/history/backlog/2026-11-21-log-write-sweep-span-ambient-manifest-misattribution.md (ambient-span misattribution row): covered by this plan's Task 1 (the commit-path `--archive-span-base` pin transport pinning the sweep span to the transaction's captured base). Origin row deleted in this closeout per the completion pass.
- docs/history/backlog/2026-11-21-maintenance-resume-carrier-after-time-bounded-lane-blocks.md (resume-carrier row): covered by this plan's Task 3 (the stand-down resume-carrier duty sentence in `agents/skills/plans/phase-0-placement.md`; this run's own 2026-11-22 wall pause is the duty's second witness). Origin row deleted in this closeout per the completion pass.
