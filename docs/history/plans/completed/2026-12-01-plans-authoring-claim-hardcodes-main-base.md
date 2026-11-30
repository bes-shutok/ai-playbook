# Plan: Resolve the claim base from the Base-branch resolution rule

Backlog origin: docs/history/backlog/2026-11-26-plans-authoring-claim-hardcodes-main-base.md
Driving force: efficiency
Surface: agents/skills/plans/phase-0-placement.md, agents/skills/plans/integration-points.md, agents/skills/execute-plan/run-setup.md, agents/skills/execute-plan/archive-and-cleanup.md, agents/skills/maintenance/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/execute-plan/worktree-first.md:68, agents/skills/plans/phase-0-placement.md:9, docs/history/backlog/2026-11-26-plans-authoring-claim-hardcodes-main-base.md
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-01-plan-review-plans-authoring-claim-hardcodes-main-base-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (96d9ffdc4 pre-squash tip)

## Terms

- Claim: the `plan/<slug>`, `fix/<item-slug>`, or `exec/<plan-slug>-t<N>` branch a run creates before work; git refusing its create means another run holds the target.
- Base-branch resolution rule: the `## Base-branch resolution rule` section of `agents/skills/execute-plan/worktree-first.md` (line 68): the base is the confirmed `base_branch` fact or the owning skill configuration's equivalent, never a hardcoded repository name.
- Non-payload site: a skill file an executing session reads from the repository at run time (not an assembled maintenance payload template).
- Payload carve-out: the rule's closing sentence "The maintenance payloads pin the default branch", which exempts the assembled maintenance payload templates from base resolution.

## Why

The authoring and execution claim sentences hardcode `main` as the branch-create base while the same step cites the Base-branch resolution rule, so on a consumer project whose confirmed base is not `main` the claim branches off the wrong commit and the placement diverges from the recorded base fact - and under the primary resolution the claim alone carries the whole run. Deriving the claim's base from the rule the step already cites removes the contradiction at its cause; the refusal semantics are untouched.

## Gist & Examples

TLDR: Swap the hardcoded `main` base for a resolver reference in the five non-payload claim sentences so claims branch off the confirmed `base_branch` fact on any consumer project, improving efficiency.

- Before: five non-payload sentences create the claim with a hardcoded `main` base (`git branch plan/<slug> main`, `git branch exec/<plan-slug>-t<N> main`, `git branch <name> main`) across `agents/skills/plans/phase-0-placement.md:9`, `agents/skills/plans/integration-points.md:13`, `agents/skills/execute-plan/run-setup.md:75`, `agents/skills/execute-plan/archive-and-cleanup.md:100`, and `agents/skills/maintenance/SKILL.md:114`, while the Base-branch resolution rule those steps operate under says never to hardcode a repository name.
- After: the same five sentences create the claim with `git branch <claim-name> <resolved-base>` and name `<resolved-base>` as the branch the Base-branch resolution rule (`agents/skills/execute-plan/worktree-first.md`) resolves; the five maintenance payload-template sites keep their pin under the rule's own carve-out sentence.
- Edge cases: the refusal semantics (a refused create means the target is held), the stale-claim reporting, and the delete-only-own-branch duties are byte-identical; the done-checkbox read-back sentences that mention `main` in `run-setup.md` are outside this row's claim scope and stay untouched, and the executor files them at landing through the execute-plan Phase 4 follow-up conversion so the observation is tracked rather than dropped.

## Outcome

Every non-payload claim branches off the confirmed `base_branch` fact, whatever the consumer project's base is named.

- The five claim sentences resolve their base through the Base-branch resolution rule instead of the hardcoded `main` literal.
- The maintenance payload templates keep their explicit default-branch pin; no payload text changes.
- Zero test pins break; the refusal, stale-claim, and delete duties keep their bytes.

Gate delta: none. Rewords five existing sentences to name the resolver the steps already cite; adds no gate, refusal class, field, or caller duty.

## Assumptions

- The maintenance payload templates are exempt: the Base-branch resolution rule's own closing sentence is "The maintenance payloads pin the default branch"; basis: direct read of `agents/skills/execute-plan/worktree-first.md:68-77`, so the five payload sites (`template-authoring.md` lines 11 and 15, `template-execution.md` lines 24 and 86, `template-unblock.md` line 37) are out of scope and stay untouched.
- The five non-payload sites are the row's live scope; basis: `rg "git branch [^`]*main" agents/` finds exactly ten lines: these five non-payload sentences plus the five carve-out-exempt payload sites (template-authoring.md lines 11 and 15, template-execution.md lines 24 and 86, template-unblock.md line 37).
- No test pins the swapped literals; basis: `rg "plan/<slug> main|<plan-slug>-t<N> main|<name> main" scripts/` returns nothing.
- Measured baselines at base `cf9e05775` (2026-12-01): `agents/skills/plans/phase-0-placement.md` 8,706 bytes / 35 lines (cap 17,005); `agents/skills/plans/integration-points.md` 10,294 bytes / 44 lines (cap 16,350); `agents/skills/execute-plan/run-setup.md` 32,744 bytes / 160 lines (cap 40,936); `agents/skills/execute-plan/archive-and-cleanup.md` 18,030 bytes / 101 lines (cap 26,202); `agents/skills/maintenance/SKILL.md` 35,502 bytes / 120 lines (cap 44,178). Each Task edit is a mid-sentence swap with zero line-count change; the smallest post-edit headroom is integration-points at 5,936 bytes, and the byte-budget gate governs the caps.
- Root-cause pass: `cause_check.py seen` = 11 on `agents/skills/plans/phase-0-placement.md` (excluding this origin row and this plan file; T1 holds under every exclusion reading) -> T1 yes; why chain: a consumer claim lands on the wrong base commit (symptom); the claim sentences copy a literal base name instead of the resolver the same step cites (mechanism); literal base names predate the `base_branch` facts key and each new sentence that needs a base copies the literal (cause, the row's own why-chain). The swap is compliance restoration of five stale violations of the rule's standing "never hardcode" sentence, whose Reference contract already carries the update-consumers-by-reference duty, so it adds no machinery and needs no operator question. Delete option rejected: deleting the claim sentence removes the branch-is-the-claim contract.

Decision points requiring a grill: resolver-reference wording versus a `base_branch` variable the session resolves before the claim: resolver reference selected (simpler-design comparison: names the existing rule the steps already operate under without adding a resolution procedure, matches the rule's own "never hardcode" sentence, and keeps the refusal semantics byte-identical; a variable protocol would duplicate the rule's resolution steps in five files), source direct read of `agents/skills/execute-plan/worktree-first.md:68` and the five sites under standing maintenance authorization, date 2026-12-01, affected sections Gist, Assumptions, and Tasks 1-5.

## Evaluation Criteria

**Quality dimensions:**

- Resolver use: none of the five non-payload claim sentences contains a hardcoded `main` branch-create literal; each names the Base-branch resolution rule as the base's source.
- Semantics preserved: refusal-on-exists, stale-claim reporting, and delete-only-own-branch wording byte-identical at every site.

**Done when:**

- All five Task edits are applied; every command in `## Validation Commands` exits 0.

**Ship when:**

- The patch lands on the local repository base and the updated skill files are synced to runtime homes via the standard skill sync. No external rollout is required.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/phase-0-placement.md` (Task 1; line 9 sentence only; all other lines are frozen)
- `agents/skills/plans/integration-points.md` (Task 2; line 13 sentence only; all other lines are frozen)
- `agents/skills/execute-plan/run-setup.md` (Task 3; line 75 claim sentence only; all other lines are frozen)
- `agents/skills/execute-plan/archive-and-cleanup.md` (Task 4; line 100 claim clause only; all other lines are frozen)
- `agents/skills/maintenance/SKILL.md` (Task 5; line 114 clause only; all other lines are frozen)

**Tests:**
- None modified (skill-text-only literal swap; verified by the `## Validation Commands` assertions and `scripts/skill_text_budget.py --check`).

**Plan-related extension:** none; a done-checkbox sentence still reading `main` is a separate finding outside this row's claim scope.

**Out of scope; reject unless plan-related:**
- `agents/skills/maintenance/template-authoring.md`, `template-execution.md`, `template-unblock.md`; the Base-branch resolution rule's own carve-out sentence pins the payloads to the default branch.
- `agents/skills/execute-plan/worktree-first.md`; the rule is the source of truth, never a swap target.

## Validation Commands

```bash
BASE="$(git merge-base main HEAD)"
scripts/py_guard.sh python3 scripts/skill_text_budget.py --check
scripts/py_guard.sh python3 - "$BASE" <<'PY'
from pathlib import Path
import re, subprocess, sys

base = sys.argv[1]
targets = {
    "agents/skills/plans/phase-0-placement.md": "git branch plan/<slug> main",
    "agents/skills/plans/integration-points.md": "git branch plan/<slug> main",
    "agents/skills/execute-plan/run-setup.md": "git branch exec/<plan-slug>-t<N> main",
    "agents/skills/execute-plan/archive-and-cleanup.md": "git branch exec/<plan-slug>-t<N> main",
    "agents/skills/maintenance/SKILL.md": "git branch <name> main",
}
RESOLVER = "Base-branch resolution rule"
failures = []
for rel, literal in targets.items():
    text = Path(rel).read_text(encoding="utf-8")
    before = subprocess.check_output(["git", "show", f"{base}:{rel}"]).decode("utf-8")
    if literal in text:
        failures.append(f"{rel} still carries the hardcoded claim literal")
    if len(text.splitlines()) != len(before.splitlines()):
        failures.append(f"{rel} line count changed")
    if RESOLVER not in text:
        failures.append(f"{rel} missing resolver reference")
    if "worktree-first.md" not in text:
        failures.append(f"{rel} missing rule pointer")
# Replacement-span tails survive contiguously (Rule 40): each needle is the
# post-swap span plus its sentence tail as ONE fixed string.
TAIL_PINS = {
    "agents/skills/execute-plan/run-setup.md": "claim task N with `git branch exec/<plan-slug>-t<N> <resolved-base>` (`<resolved-base>` per the **Base-branch resolution rule** in `agents/skills/execute-plan/worktree-first.md`); git refuses when the branch exists, so two runs cannot both create it.",
    "agents/skills/execute-plan/archive-and-cleanup.md": "(`git branch exec/<plan-slug>-t<N> <resolved-base>`, the base per the **Base-branch resolution rule** (`agents/skills/execute-plan/worktree-first.md`); an existing branch means another run holds it, so stop)",
    "agents/skills/maintenance/SKILL.md": "with `git branch <name> <resolved-base>` (`<resolved-base>` per the **Base-branch resolution rule** (`agents/skills/execute-plan/worktree-first.md`); git refuses when it exists)",
}
for rel, needle in TAIL_PINS.items():
    if needle not in Path(rel).read_text(encoding="utf-8"):
        failures.append(f"{rel} span+tail pin missing or altered")

# Refusal semantics survive verbatim at the two plans sites.
p0 = Path("agents/skills/plans/phase-0-placement.md").read_text(encoding="utf-8")
if "Git refuses when the branch exists, so two runs cannot both author the same plan." not in p0:
    failures.append("phase-0-placement refusal sentence lost")
ip = Path("agents/skills/plans/integration-points.md").read_text(encoding="utf-8")
if "Git refuses when it exists." not in ip:
    failures.append("integration-points refusal sentence lost")
# Payload carve-out untouched.
ta = Path("agents/skills/maintenance/template-authoring.md").read_text(encoding="utf-8")
if "`git branch plan/<slug> main`" not in ta:
    failures.append("payload pin unexpectedly changed")
if failures:
    print("\n".join(failures), file=sys.stderr)
    sys.exit(1)
print("claim base resolver check: PASS")
PY
bash scripts/check-no-em-dash.sh added-lines --base "$BASE" -- agents/skills/plans/phase-0-placement.md agents/skills/plans/integration-points.md agents/skills/execute-plan/run-setup.md agents/skills/execute-plan/archive-and-cleanup.md agents/skills/maintenance/SKILL.md
bash scripts/scan-public-hygiene.sh
git diff --check "$BASE"
```

### Task 1: Resolve the authoring claim base in the plans placement module

Context surface: Terms, `## Assumptions`, `agents/skills/plans/phase-0-placement.md` (line 9).

Files:
- `agents/skills/plans/phase-0-placement.md`

Primary class anchors:
- `Phase 0: Authoring Placement Setup (Run at Every Authoring Session Start)` in `agents/skills/plans/phase-0-placement.md`, the Authoring claim paragraph on line 9

Evidence:
- Red baseline: the validation check fails with the hardcoded-literal finding on this file.
- Green target: the file passes with its line count unchanged.

Steps:
- [x] In `agents/skills/plans/phase-0-placement.md` line 9, replace `run \`git branch plan/<slug> main\`.` with `run \`git branch plan/<slug> <resolved-base>\`, with \`<resolved-base>\` the branch the **Base-branch resolution rule** (\`agents/skills/execute-plan/worktree-first.md\`) resolves from the confirmed \`base_branch\` fact.` keeping the refusal sentence and the rest of the paragraph byte-identical. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit the Task 1 edit with a clear `<area>: <summary>` commit message. [class: IMPLEMENTATION_REQUIRED]

### Task 2: Resolve the claim base in the plans integration pointer

Context surface: `agents/skills/plans/integration-points.md` (line 13).

Files:
- `agents/skills/plans/integration-points.md`

Primary class anchors:
- `Authoring claim` in `agents/skills/plans/integration-points.md`, line 13

Evidence:
- Red baseline: the validation check fails with the hardcoded-literal finding on this file.
- Green target: the file passes with its line count unchanged.

Steps:
- [x] In `agents/skills/plans/integration-points.md` line 13, replace `Phase 0 creates it with \`git branch plan/<slug> main\`.` with `Phase 0 creates it with \`git branch plan/<slug> <resolved-base>\` (\`<resolved-base>\` per the **Base-branch resolution rule** (\`agents/skills/execute-plan/worktree-first.md\`)).` keeping the refusal sentence and the rest of the entry byte-identical. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit the Task 2 edit with a clear `<area>: <summary>` commit message. [class: IMPLEMENTATION_REQUIRED]

### Task 3: Resolve the task branch claim base in the execution run setup

Context surface: `agents/skills/execute-plan/run-setup.md` (line 75).

Files:
- `agents/skills/execute-plan/run-setup.md`

Primary class anchors:
- `Task branch claim` in `agents/skills/execute-plan/run-setup.md`, line 75

Evidence:
- Red baseline: the validation check fails with the hardcoded-literal finding on this file.
- Green target: the file passes with its line count unchanged.

Steps:
- [x] In `agents/skills/execute-plan/run-setup.md` line 75, replace `claim task N with \`git branch exec/<plan-slug>-t<N> main\`;` with `claim task N with \`git branch exec/<plan-slug>-t<N> <resolved-base>\` (\`<resolved-base>\` per the **Base-branch resolution rule** in \`agents/skills/execute-plan/worktree-first.md\`);` keeping the rest of the paragraph (including the done-checkbox `main` read-back sentences, which stay out of this row's scope) byte-identical. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit the Task 3 edit with a clear `<area>: <summary>` commit message. [class: IMPLEMENTATION_REQUIRED]

### Task 4: Resolve the queue-drain claim base in the execution cleanup module

Context surface: `agents/skills/execute-plan/archive-and-cleanup.md` (line 100).

Files:
- `agents/skills/execute-plan/archive-and-cleanup.md`

Primary class anchors:
- `Queue-drain continuation (standing execution directive)` in `agents/skills/execute-plan/archive-and-cleanup.md`, line 100

Evidence:
- Red baseline: the validation check fails with the hardcoded-literal finding on this file.
- Green target: the file passes with its line count unchanged.

Steps:
- [x] In `agents/skills/execute-plan/archive-and-cleanup.md` line 100, replace `(\`git branch exec/<plan-slug>-t<N> main\`; an existing branch means another run holds it, so stop)` with `(\`git branch exec/<plan-slug>-t<N> <resolved-base>\`, the base per the **Base-branch resolution rule** (\`agents/skills/execute-plan/worktree-first.md\`); an existing branch means another run holds it, so stop)` keeping the rest of the paragraph byte-identical. [class: IMPLEMENTATION_REQUIRED]
- [x] Commit the Task 4 edit with a clear `<area>: <summary>` commit message. [class: IMPLEMENTATION_REQUIRED]

### Task 5: Resolve the claim base in the maintenance plans-contract summary

Context surface: `agents/skills/maintenance/SKILL.md` (line 114).

Files:
- `agents/skills/maintenance/SKILL.md`

Primary class anchors:
- `plans skill` in `agents/skills/maintenance/SKILL.md`, line 114

Evidence:
- Red baseline: the validation check fails with the hardcoded-literal finding on this file.
- Green target: the file passes with its line count unchanged.

Steps:
- [x] In `agents/skills/maintenance/SKILL.md` line 114, replace `with \`git branch <name> main\` (git refuses when it exists)` with `with \`git branch <name> <resolved-base>\` (\`<resolved-base>\` per the **Base-branch resolution rule** (\`agents/skills/execute-plan/worktree-first.md\`); git refuses when it exists)` keeping the rest of the bullet byte-identical. [class: IMPLEMENTATION_REQUIRED]
- [x] Run every command in `## Validation Commands` and confirm exit 0 on each. [class: REPOSITORY_TEST]
- [x] Commit the Task 5 edit with a clear `<area>: <summary>` commit message. [class: IMPLEMENTATION_REQUIRED]

## Disposition of question file

Resolution: lean. No question file names this plan or its origin backlog row (checked docs/history/questions/ at closeout 2026-12-01), so no for: entry is removed and no question file is disposed by this archive. The r1 advisory fold added the durable backlog row docs/history/backlog/2026-12-01-run-setup-done-checkbox-readback-names-main.md for the out-of-scope done-checkbox debt the plan named. Deciding commit: 96d9ffdc4 (exec/plans-authoring-claim-hardcodes-main-base-t1 pre-squash tip; this plan lands as its run squash commit on main).
