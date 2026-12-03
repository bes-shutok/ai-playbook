# Plan: Runtime and session identity on scheduler child records

Backlog origin: docs/history/backlog/2026-12-03-fleet-cap-active-session-attribution.md
Driving force: code-quality
Surface: agents/skills/maintenance/state-file.md, agents/skills/maintenance/scheduling.md, agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/template-execution.md, agents/skills/maintenance/zcode-scheduling-primitives.md, agents/skills/maintenance/template-unblock.md, agents/skills/maintenance/zcode-dispatch-ladder.md, agents/skills/maintenance/failure-cap.md, agents/skills/maintenance/quota-policy.md, agents/skills/maintenance/decisions.md, agents/skills/maintenance/zcode-quota-effort.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 yes
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-03-fleet-cap-active-session-attribution.md agents/skills/maintenance/state-file.md 284f89a72 e7abdec40 d7f0c47e6 docs/history/questions/answered/2026-11-28-fleet-admission-separation-recurrence.md
Lean claim: no machinery; net non-test harness lines across the landing <= 0 (every skill-file edit extends existing lines in place); the schema example block and scripts/scheduler_state_verify.py stay byte-unchanged
Plan review record: the review series .ai-playbook/reviews/2026-12-04-plan-review-fleet-cap-active-session-attribution-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 1.5h total, largest task 0.5h
Executed: yes (8ebe17d1e)

## Terms

- runtime_id: the canonical identifier of the writing session's runtime, read from the machine-readable runtime inventory the runtime overlay maintains (the source the completed runtime-scoped-capacity plan's execution claims bind with `--runtime`).
- session_id: the identifier of the session owning or performing the child work, read from the session's own claim or run-manifest binding (the authoring claim frontmatter `session:` and the execution manifest session precedent).
- Matching key: exact string equality between an entry's stored value and the manifest or claim binding it is read against; any other comparison is an inference and is forbidden.
- Sanctioned writer: a writer class the state-file field paragraphs enumerate for a field.
- Unknown-identity fallback: the conservative admission that counts a live record with null identity toward the cap.
- In-line extension: an edit that lengthens an existing line without adding or removing a line, holding the net-line measure at zero.

## Why

The fleet-cap admission in guards.md binds a live worker to the deciding runtime by reading pending entries "carrying session identifiers plus manifest freshness". The children[] records name neither a runtime nor a session, so the consumer contract reads identity the producer never writes. Commit 284f89a72 added runtime_id; commit e7abdec40 removed it while the runtime-scoped guard stayed; commit d7f0c47e6 reconciled only the outcome and worktree fields. A worker from another runtime can consume this runtime's capacity, and an inactive record can hold a slot, because no record names its session.

## Gist & Examples

TLDR: child records gain additive runtime_id and session_id members documented beside the worktree and quota_signal precedents, and every sanctioned writer records and preserves them, so the per-runtime live-worker count is derivable from records, for code-quality.

Before: a children[] entry carries no runtime or session identity. The fleet admission cannot tell whether a pending entry belongs to the deciding runtime or to a live session at all, so unknown records consume capacity conservatively and cross-runtime workers are indistinguishable.

After: a registration entry carries runtime_id and session_id filled by the writing session from the canonical sources. Closeout edits preserve them. Null stays conservative: an unknown live record still counts, and identity is never inferred from branch names, worktree names, or paths.

## Outcome

The fleet admission's binding read becomes satisfiable from the records it already reads.

- children[] entries gain additive runtime_id and session_id members; schema version 4 is unchanged and the schema example block stays byte-unchanged.
- Every sanctioned writer records its runtime and session identity at registration and preserves it on later entry edits.
- Unknown identity stays conservative: a null-identity live record counts toward the cap; no inference is added.
- No guard text changes: the admission's existing binding read becomes satisfiable; the guard keeps its wording.

Gate delta: documentation-only additive members and in-line writer-duty extensions; the change adds no gate, validator, fence, protocol layer, lock, ledger, quota rule, or state field, and removes none; the net non-test harness line delta is zero; priced by the answered decision docs/history/questions/answered/2026-11-28-fleet-admission-separation-recurrence.md and the Seen 16 recurrence in the origin row (witnessed producer-contract drift reopening a decided cause).

Follow-up disposition rule: no follow-up leads are anticipated. A recurrence of the witnessed shape after this fix routes through the normal investigate flow as new evidence, never as a revival of this plan.

## Disposition of question file

Resolution: lean (net non-test harness lines zero across the landing; no operator question was filed for this plan; the decision points were resolved in-session under the maintenance-selected arm's standing pre-authorization, receipts recorded in the plan's Assumptions). No question file under `docs/history/questions/` carries this plan in its `for:` list; nothing to remove or dispose. Deciding commit: the archive commit carrying this move (lean-check OUTCOME: pass across the eight executed branch commits, pre-squash tip 8ebe17d1e).

## Assumptions

- assume the members are documented in the children[] field paragraph family and not in the schema example block, basis: the additive-member precedents on this file document optional members in paragraphs (queued_execution `holds`, pending_dispatch `note`, quota_at_decision `pressure_class`), the example block is the verifier's mirrored contract term per state-file.md's ride clause, so leaving it byte-unchanged discharges the ride with no verifier edit, and legacy entries stay valid (decided in-session 2026-12-04 under the maintenance-selected arm's standing pre-authorization after the r1 mirrored-terms finding, receipt in this bullet).
- assume the canonical sources are the existing ones rather than new definitions, basis: the origin row directs "use the existing runtime inventory and session binding rules", the completed runtime-scoped-capacity plan binds execution claims by `--runtime`, the frozen-authoring-claim plan binds authoring claims by `runtime_id:`/`session:` frontmatter, and both precedents already name comparable identifier namespaces (decided in-session 2026-12-04 after the r1 canonical-source finding, receipt in this bullet).
- assume this plan touches no guard text, basis: the completed progress-evidence plan (landing adabc26f4) changes how worker activity ages and leaves runtime scoping unchanged, guards.md already names the binding read, and the origin row describes that split descriptively (assumption reworded after the r1 citation finding).
- assume enforcement lives in the duty text and the focused test suite, basis: the lean claim forbids net new lines in non-test harness files, so the verifier gains nothing; test-only additions are exempt from the measure.

Decision points requiring a grill: identity-member-placement: resolved in-session 2026-12-04 under the maintenance-selected arm's standing pre-authorization, the members live in the field paragraph family with the example block byte-unchanged, receipt in Assumptions bullet 1

## Standing constraints

- agents/skills/maintenance/guards.md stays byte-unchanged.
- scripts/scheduler_state_verify.py stays byte-unchanged in this landing.
- The schema example block in agents/skills/maintenance/state-file.md stays byte-unchanged.
- Every skill-file edit in this landing is an in-line extension: the net non-test harness line delta across agents/ and scripts/ stays at zero or less, measured by the pinned lean-check command.
- The cap of three per runtime, audit and re-triage exclusivity, and the unknown-identity fallback stay unchanged; no identity inference from labels or paths is added.

## Evaluation Criteria

**Quality dimensions:**
- correctness: a live record binds to its runtime and session from the record alone; the per-runtime count is derivable without new inference.
- simplicity: two additive documented members and in-line duty extensions; no machinery; the budget gate exits 0.
- maintainability: the members mirror the worktree and quota_signal precedent family on the same entry.

**Done when:**
- The children[] field paragraph family defines runtime_id and session_id with semantics, canonical sources, matching key, writer set, additivity, and the conservative null reading.
- Every surface carrying a children[] writer duty names the recording duty at registration or the preservation duty at closeout, per that surface's own role; a targeted entry edit whose passage names only outcome fields (the stand-down outcome edit) satisfies this through the Task 1 writer-enumeration ownership, which governs every targeted entry edit.
- `git diff` over scripts/scheduler_state_verify.py and over the schema example block is empty.
- The pinned validation commands below exit as their preamble records, including the lean-check measure at zero.

**Ship when:**
- none (repository-local work).

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/state-file.md` (Task 1)
- `agents/skills/maintenance/scheduling.md` (Task 2)
- `agents/skills/maintenance/survey-arms.md` (Task 3)
- `agents/skills/maintenance/template-execution.md` (Task 3)
- `agents/skills/maintenance/zcode-scheduling-primitives.md` (Task 4)
- `agents/skills/maintenance/template-unblock.md` (Task 4)
- `agents/skills/maintenance/zcode-dispatch-ladder.md` (Task 4)
- `agents/skills/maintenance/failure-cap.md` (Task 4)
- `agents/skills/maintenance/quota-policy.md` (Task 4)
- `agents/skills/maintenance/decisions.md` (Task 4)
- `agents/skills/maintenance/zcode-quota-effort.md` (Task 4)

**Tests:**
- `scripts/test_scheduler_state_verify.py` (Task 5)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Documentation:** the must-fix paths are documentation and duty surfaces; the plan changes no production code.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/guards.md`; reason: the standing constraint fixes it byte-unchanged.
- `scripts/scheduler_state_verify.py`; reason: the standing constraint fixes it byte-unchanged; the ride is discharged by leaving the mirrored example block untouched.
- `agents/skills/maintenance/template-authoring.md`; reason: the r1 fold A finding verified it carries no children[] state-edit duty passage and the authoring child is not a sanctioned children[] writer; its dispatched entry is the dispatching turn's Step 6 write, covered by Task 2.
- the schema example block; reason: Assumption 1 fixes it byte-unchanged.
- other state-file fields and their paragraphs; reason: the plan scopes the children[] identity members only.

## Validation Commands

```bash
python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-12-04-fleet-cap-active-session-attribution.md
python3 scripts/plan_readiness.py docs/history/plans/2026-12-04-fleet-cap-active-session-attribution.md
python3 scripts/cause_check.py lean-check --repo . --base "$(git merge-base main HEAD)" --head HEAD --plan docs/history/plans/2026-12-04-fleet-cap-active-session-attribution.md
bash scripts/check-no-em-dash.sh file agents/skills/maintenance/state-file.md agents/skills/maintenance/scheduling.md agents/skills/maintenance/survey-arms.md agents/skills/maintenance/template-execution.md agents/skills/maintenance/zcode-scheduling-primitives.md agents/skills/maintenance/template-unblock.md agents/skills/maintenance/zcode-dispatch-ladder.md agents/skills/maintenance/failure-cap.md agents/skills/maintenance/quota-policy.md agents/skills/maintenance/decisions.md agents/skills/maintenance/zcode-quota-effort.md docs/history/plans/2026-12-04-fleet-cap-active-session-attribution.md
bash scripts/scan-public-hygiene.sh
python3 scripts/skill_text_budget.py --check
python3 scripts/check_sentence_length.py agents/skills/maintenance/state-file.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/scheduling.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/survey-arms.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/template-execution.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/zcode-scheduling-primitives.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/template-unblock.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/zcode-dispatch-ladder.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/failure-cap.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/quota-policy.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/decisions.md
python3 scripts/check_sentence_length.py agents/skills/maintenance/zcode-quota-effort.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_verify.py -q
test -z "$(git diff main --stat -- agents/skills/maintenance/guards.md scripts/scheduler_state_verify.py)"
test -z "$(git diff main -- agents/skills/maintenance/state-file.md | grep -F '"worktree": null' | grep -E '^[+-]')"
diff <(git show main:agents/skills/maintenance/state-file.md | sed -n '25,65p') <(sed -n '25,65p' agents/skills/maintenance/state-file.md)
```

### Validation preamble

Working directory for every command above: the repository root. Outcomes recorded at authoring time, branch point 2dd5e0f0f (merge-base with main; the pre-round commit touches the plan file only, so the lean-check diff carries zero harness bytes), worktree plan/fleet-cap-active-session-attribution:

- `python3 scripts/cause_check.py lean-check --repo . --base <merge-base with main> --head HEAD --plan <plan>`: exit 0 at the branch point (net non-test harness lines 0); post-edit expectation: exit 0 again, because every skill-file edit is an in-line extension and the net stays at zero. The base is the merge-base with main, not the main tip: main moved past the branch point mid-review (2bcb3ae7f, b4d6a12ac, the raced peer's indefinite-operation landing touching AGENTS.md and template-authoring.md), and a main-tip base would misread those main-side changes as branch lines. The landing gate runs the same measure inside land_squash.sh after its own rebase onto main, where the main-tip base measures exactly the squashed commit.
- `bash scripts/check-no-em-dash.sh file <each must-fix file>`: exit 0 at the branch point per file; re-run post-edit with the expectation of exit 0.
- `bash scripts/scan-public-hygiene.sh`: run at the pre-review sweep; expectation exit 0.
- `python3 scripts/skill_text_budget.py --check`: exit 0 at the branch point (0 blocking breaches, 1 advisory ratchet line); re-run post-edit with the expectation of exit 0.
- `python3 scripts/check_sentence_length.py <each must-fix file>`: exit 1 at the branch point on pre-existing out-of-span sentences; branch-point baselines (over-25-word counts): state-file.md 99, scheduling.md 30, survey-arms.md 110, template-execution.md 2, zcode-scheduling-primitives.md 38, template-unblock.md 1, zcode-dispatch-ladder.md 95, failure-cap.md 41, quota-policy.md 27, decisions.md 122, zcode-quota-effort.md 30. Disposition per the rule 29 read-only-reporter arm: this exit indicts the repository baseline, not this plan's edit. Post-edit expectation: each file's over-cap count equals its branch-point baseline exactly, because every added sentence uses within-cap wording. Reconciliation with any upstream pass demand: the mechanical editors' whole-file pass demand is met by the no-new-violations reading; the count, not exit 0, is the recorded gate result for this reporter.
- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_verify.py -q`: exit 0 at the branch point (37 passed, no additions yet); re-run post-edit with the expectation of exit 0.
- `python3 scripts/plan_readiness.py --pre-round <plan>`: exit 0 with the `ready:` line and `OUTCOME: pass`, recorded at the pre-review sweep.
- `python3 scripts/plan_readiness.py <plan>` (positional): exit 1 at the authoring-time bytes with `not ready: latest review ... does not say ready=yes`, because the round records sitting in the home at authoring time predate the final verdict; the run provisions `.ai-playbook/reviews/` in this worktree by copying the round records from the primary checkout (the home is untracked and per-checkout); the command becomes exit 0 with `OUTCOME: pass` exactly when the home's latest record carries the final `ready=yes` verdict, which is the execution-time state this pin consumes.
- `test -z "$(git diff main --stat -- agents/skills/maintenance/guards.md scripts/scheduler_state_verify.py)"`: exit 0 at the branch point (both files untouched); post-edit expectation: exit 0, enforcing the byte-unchanged standing constraints.
- `test -z "$(git diff main -- agents/skills/maintenance/state-file.md | grep -F '"worktree": null' | grep -E '^[+-]')"`: exit 0 at the branch point; post-edit expectation: exit 0, proving no changed line falls inside the schema example block (its worktree member line is the probe line).
- `diff <(git show main:agents/skills/maintenance/state-file.md | sed -n '25,65p') <(sed -n '25,65p' agents/skills/maintenance/state-file.md)`: no output at the branch point; post-edit expectation: still no output, proving the whole schema example block (fixed line range, stable under in-line extensions) is byte-identical to the branch point.

### Task 1: Document the identity members in the children[] field paragraphs

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/state-file.md`

- [x] Extend the children[] writer-enumeration passage in place: the registration writer duty gains "records runtime_id and session_id" beside its existing field enumerations, and the closeout-edit duty phrasing gains "preserving runtime_id and session_id". No new line; lengthen the existing line or lines only [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the additive-member field paragraphs for `worktree` and `quota_signal` in place, or extend the nearest existing children[] paragraph line, using within-cap sentences: define runtime_id (canonical runtime identifier from the machine-readable runtime inventory, the completed runtime-scoped-capacity plan's `--runtime` binding source) and session_id (the session identifier from its claim or run-manifest binding, the authoring claim `session:` precedent), both additive under schema 4 with no version bump, matched by exact string equality against the manifest or claim namespace, null only when the writer cannot read them, null read conservatively as unknown by the fleet admission, never inferred from branch names, worktree names, or paths. No new line [class: IMPLEMENTATION_REQUIRED]
- [x] Span probes after the edit: `git diff` against the base over the file shows zero changed lines inside the fenced schema example block, and the strings "runtime_id" and "session_id" appear only outside it [class: REPOSITORY_TEST]
- [x] Run → expect GREEN: `python3 scripts/skill_text_budget.py --check` exits 0, the sentence-length over-25 count over `agents/skills/maintenance/state-file.md` equals its baseline of 99, and the pinned lean-check exits 0 with net harness lines 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs(maintenance): runtime and session identity members on child records` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Record identity in the dispatch conventions

Context surface: the plan's Terms, Task 1's member definitions, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/scheduling.md`

- [x] Extend the Step 5 conventions line that names `dispatch_plan_sha` in place with the recording duty, using within-cap sentences; this line is the conventions home other registration passages reference, so the duty is written at conventions level: "A registration children[] entry records runtime_id and session_id from the dispatching session's canonical sources. Later edits preserve them unchanged." No new line [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the sentence-length over-25 count over `agents/skills/maintenance/scheduling.md` equals its baseline of 30, and the pinned lean-check exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs(maintenance): dispatch conventions record child identity` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Record identity on the survey-arm registration surfaces and the successor dispatch

Context surface: the plan's Terms, Task 1's member definitions, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/survey-arms.md`
- `agents/skills/maintenance/template-execution.md`

- [x] Extend in place the park-discharge registration passage that describes appending the `(in-session)` children[] entry: the appended entry records runtime_id and session_id under the Task 1 definitions. No new line [class: IMPLEMENTATION_REQUIRED]
- [x] Extend in place the registry-consult registration passage that records the `children[]` entry with the `(in-session)` marker, null id and fire times, and `quota_signal`: that entry also records runtime_id and session_id under the Task 1 definitions. No new line [class: IMPLEMENTATION_REQUIRED]
- [x] Extend in place the execution template's successor-dispatch passage that records the successor in the state file children[]: the recorded entry carries runtime_id and session_id under the Task 1 definitions. No new line [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the sentence-length over-25 counts over both files equal their baselines of 110 and 2, and the pinned lean-check exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs(maintenance): registration appends and successor dispatch carry identity` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Record and preserve identity on the remaining dispatch and entry-edit surfaces

Context surface: the plan's Terms, Task 1's member definitions, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/zcode-scheduling-primitives.md`
- `agents/skills/maintenance/template-unblock.md`
- `agents/skills/maintenance/zcode-dispatch-ladder.md`
- `agents/skills/maintenance/failure-cap.md`
- `agents/skills/maintenance/quota-policy.md`
- `agents/skills/maintenance/decisions.md`
- `agents/skills/maintenance/zcode-quota-effort.md`

- [x] Extend in place the dispatch-leg registration passages: the fallback-legs passages naming the `(in-session)` entry with `dispatch_plan_sha` and `quota_signal` and the `(idle)` entry with `dispatch_plan_sha`, the authoring in-session primitive passage naming `quota_signal` beside the null automation id, the occupied-lane retry registration naming the armed automation id, and the in-session execution-leg passage naming the `(in-session)` marker with `dispatch_plan_sha` and `quota_signal`: those dispatch surfaces record runtime_id and session_id under the Task 1 definitions. No new line [class: IMPLEMENTATION_REQUIRED]
- [x] Extend in place each entry-edit passage that names the fields a deferral, progress-mark, ad-hoc, quota-status, or quota-deferral write carries: the edit preserves recorded runtime_id and session_id unchanged. No new line [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: the sentence-length over-25 counts over the seven files equal their baselines of 38, 1, 95, 41, 27, 122, and 30, and the pinned lean-check exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `docs(maintenance): dispatch and entry-edit surfaces carry child identity` [class: IMPLEMENTATION_REQUIRED]

### Task 5: Extend the focused verifier tests for key tolerance

Context surface: the plan's Terms, `## Standing constraints`, and the existing test file's idioms.

Files:
- `scripts/test_scheduler_state_verify.py`

- [x] Add tests: an entry carrying runtime_id and session_id passes the children[] shape check, an entry without them still passes, and no check requires the keys (the additive tolerance the lean claim binds) [class: IMPLEMENTATION_REQUIRED]
- [x] Run → expect GREEN: `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_verify.py -q` exits 0 [class: REPOSITORY_TEST]
- [x] Commit: `test(maintenance): child identity keys are additive tolerated` [class: IMPLEMENTATION_REQUIRED]

### Rollout

Land each task's commit on the authoring branch; the landing squashes with `bash scripts/land_squash.sh land plan/fleet-cap-active-session-attribution --test-cmd "PATH=\"$HOME/.agents/venvs/ai-playbook-test/bin:$PATH\" scripts/py_guard.sh python3 -m pytest scripts/test_scheduler_state_verify.py -q" --base main`. The landing's lean-check runs the same measure the Validation block pins; a zero net harness line delta keeps it green.
