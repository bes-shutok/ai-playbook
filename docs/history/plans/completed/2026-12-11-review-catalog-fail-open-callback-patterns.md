# Plan: Add fail-open callback patterns to review catalogs

Backlog origin: docs/history/backlog/2026-12-09-review-catalog-lacks-hook-fail-open-patterns.md
Driving force: code-quality
Surface: agents/skills/review-agents/implementation.md, agents/skills/review-agents/concurrency.md, agents/skills/review-agents/testing.md, agents/skills/review-agents/architecture.md
Fix level: mechanism
Triggers: T1 yes, T2 no, T3 yes, T4 no
Resolution: lean
Cause evidence: docs/history/backlog/2026-12-09-review-catalog-lacks-hook-fail-open-patterns.md:13-21, docs/history/prompts/plan/2026-12-09-review-catalog-fail-open-callback-patterns.md:27
Lean claim: no new machinery; extend existing catalog guidance and add one pattern line while keeping total non-test harness lines at or below zero
Plan review record: the review series .ai-playbook/reviews/2026-12-11-plan-review-review-catalog-fail-open-callback-patterns-r*.md
Execution budget: 2h total, largest task 0.5h
Executed: yes (437265403d7df3b8cf52fc5b5aac5fe82ad9b5a9)

## Terms

- Fail-open callback: a callback whose failure must not change the main operation's result.
- Shared mutable registry: a collection that one thread can change while another thread reads or iterates it.
- Test-only API widening: expanding production visibility only to let a test access an implementation detail.

## Why

A consumer-project review found four defects in a diagnostic hook without matching abstract catalog guidance. Three shapes fit existing catalog entries, while the public API exposure needs one new pattern line.

## Gist & Examples

TLDR: Extend existing review patterns and add one pattern line to cover four missed hook defects without growing the non-test catalog text.

Before: A callback's error reporting could fail, a shared registry could change during iteration, a test could start a real network client, and a public API could widen solely for tests without a direct catalog pattern.

After: The existing implementation, concurrency, and testing guidance covers the first three shapes, and one architecture pattern covers test-only API widening.

Edge cases: The callback's own error reporting fails; registry mutation overlaps another thread's iteration; the test starts its own client or server; an API widens with no production caller.

## Outcome

Reviewers have one language-agnostic home for each of the four observed defect shapes, with no net growth in non-test harness lines.

- Existing guidance recognizes fail-open callbacks, shared-registry mutation, and test-started network clients.
- Architecture guidance flags a public API widened only for tests.
- All catalogs remain within the existing portability boundary and severity calibration.

Gate delta: No gate, refusal class, field, fence, protocol layer, schema field, or pause behavior changes. Add one catalog pattern line and amend existing guidance; the total non-test harness-line count must not increase. Admission witness: the consumer-project hook review recorded in the origin row, outside this repository. Expected catch frequency: each change that adds a callback or hook. False-positive cost: one extra Medium or Low finding on callback code. Review date: 2027-03-09.

## Standing constraints

- Keep catalog wording language- and project-agnostic; overlays and the Guideline Pack own stack details.
- Preserve the existing tiered ownership between implementation, concurrency, testing, and architecture.
- Do not add a gate, validator, or test file. Keep total non-test harness lines at or below zero by trimming redundant text in the same files.

## Design Invariants (CR Guard)

- Each defect shape has one owning catalog location and one finding pattern ID where the catalog convention requires it.
- The new test-only API pattern reports production visibility without a production caller; it does not flag a private test seam.
- The shared catalog contains no language, framework, product, or stack-specific names.

## Evaluation Criteria

**Quality dimensions:**
- Coverage: all four observed shapes map to the intended catalog homes.
- Portability: the existing review-agent portability check passes without exceptions.
- Size: non-test harness lines do not grow, and the skill-text budget gate passes.
- Precision: default severities remain within the existing calibration and the catalog boundary adds no blocking workflow.

**Done when:**
- The four acceptance witnesses in Task 1 hold.
- The required review-agent checks, text-budget check, hygiene scan, em-dash check, and diff check pass.

**Ship when:** none; this is a repository-local catalog update.

## Review Scope

**Production code:**
- `agents/skills/review-agents/implementation.md` (Task 1)
- `agents/skills/review-agents/concurrency.md` (Task 1)
- `agents/skills/review-agents/testing.md` (Task 1)
- `agents/skills/review-agents/architecture.md` (Task 1)

**Tests:** none added. The existing required review-agent checks are listed below.

**Plan-related extension:** include a change outside these paths only when it implements the same catalog contract or fixes a regression caused by Task 1; record why it is necessary.

**Out of scope; reject unless plan-related:**
- Runtime-specific review overlays; reason: the catalog layer owns only abstract defect shapes.
- New validators, gates, or test files; reason: the witnessed fix is a language-agnostic catalog update.

## Validation Commands

```bash
python3 scripts/check_review_agent_portability.py
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/test_review_agent_doors.py
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
bash "$HOME/.ai-playbook/scripts/scan-public-hygiene.sh"
bash scripts/check-no-em-dash.sh touched
git diff --check
```

### Task 1: Add the four abstract catalog patterns

Context surface: Terms, this task, Standing constraints, and the `review-agents` Consumer contract; referenced, never restated.

Files:
- `agents/skills/review-agents/implementation.md`
- `agents/skills/review-agents/concurrency.md`
- `agents/skills/review-agents/testing.md`
- `agents/skills/review-agents/architecture.md`

Primary class anchors:
- `Missing Error Handling` in `agents/skills/review-agents/implementation.md`
- `Race Conditions` in `agents/skills/review-agents/concurrency.md`
- `Test Hermeticity` in `agents/skills/review-agents/testing.md`
- `Module Boundaries` in `agents/skills/review-agents/architecture.md`

Evidence:
- The consumer-project review and the four finding shapes are recorded in `docs/history/backlog/2026-12-09-review-catalog-lacks-hook-fail-open-patterns.md`.
- Existing homes already cover general failure handling, shared mutable state, and network clients behind collaborators; the gaps are the fail-open reporting path, mutation during iteration, and a client or server started by the test itself.
- The catalog Consumer contract assigns test-only production API exposure to an abstract catalog pattern and keeps stack details in overlays and the Guideline Pack.

- [x] Extend the existing Missing Error Handling guidance: given a fail-open callback whose diagnostic reporting also fails or whose host can deliver another failure class, expects the catalog to require containment of every failure without changing the main operation's result.
- [x] Extend Race Conditions item 2: given a shared registry changed after another thread begins iterating it, expects the finding to include an achievable overlap trace and a safe synchronization or snapshot boundary.
- [x] Extend Test Hermeticity item 1: given a test that starts its own client or server, expects the test-started network activity to count as an ambient input with one named control.
- [x] Add one architecture pattern line: given a public API widened only for test visibility and with no production caller, expects a finding for avoidable production exposure; a private test seam does not match.
- [x] Keep the wording abstract, preserve severity calibration, and add no new gate, validator, or test file.
- [x] Pay for the added pattern line in the same files so the total non-test harness-line count does not rise; keep every edited file within the skill-text byte budget.
- [x] Run the required review-agent portability and door checks, skill-text budget check, hygiene scan, em-dash check, and `git diff --check`; all must pass.
- [x] Commit: `docs: add fail-open callback catalog patterns`

## Assumptions

- The four-layer Consumer contract places the public-API pattern in `architecture.md` because it concerns the production API boundary; `quality.md` owns runtime behavior and structural clarity, while `architecture.md` owns module boundaries.
- The maintenance entry's approved `Resolution: lean` and the standing policy at `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md` govern the same-file text budget and the no-question path.

Decision points requiring a grill: none remain.

## Disposition of migrated backlog items

- Promoted and completed: `docs/history/backlog/2026-12-09-review-catalog-lacks-hook-fail-open-patterns.md`.

## Disposition of question file

- Resolution: lean.
- No question file `for:` list names this plan. The standing approval remains in `docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md`.
- Deciding commit: this archive commit (`docs: archive fail-open callback catalog plan`, 2026-12-11).
