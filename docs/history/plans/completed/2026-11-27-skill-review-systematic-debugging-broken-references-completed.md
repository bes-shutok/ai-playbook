# Plan: Fix systematic-debugging skill references

Backlog origin: docs/history/backlog/2026-11-01-skill-review-systematic-debugging-broken-references.md
Driving force: code-quality
Surface: agents/skills/systematic-debugging/SKILL.md
Fix level: cause
Triggers: T1 no, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: none: no trigger
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-11-27-plan-review-skill-review-systematic-debugging-broken-references-r*.md
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (1ba3842b334d5ae63dc426e070cf6354b7c6ac8e)

## Terms

- **Companion guide:** a separate Markdown file linked from the systematic-debugging skill.
- **Skill catalog:** the tracked skills under `agents/skills/` and their registered names.

## Why

The systematic-debugging skill points to three absent companion guides, a skill name that is not in the catalog, and a phase that does not exist. Those references send readers to unavailable guidance.

## Gist & Examples

TLDR: Correct the stale pointers, improving the skill's correctness and usability.

Today, a reader following “see Phase 4.5” cannot find that phase, and the companion-guide links lead to files absent from the skill directory. After the change, the guide points to its real Phase 4 step 5, links the existing `tdd-guide`, and makes no promise that missing companion guides are available.

## Outcome

The systematic-debugging guide contains only resolvable skill and phase references for the reviewed spans.

- Its data-flow section no longer points to a missing tracing file.
- It no longer lists missing companion guides as available files.
- Its TDD pointers resolve to `tdd-guide`, and the architecture-stop pointer names Phase 4, step 5.
- The existing `unit-test-runner` reference remains.

Follow-up disposition: no candidate leads are expected; the task covers all dangling-reference categories recorded in the backlog item, and source inspection found no missing companion file to restore.

Gate delta: none; this plan adds or removes no machinery, refusal, check, schema field, or blocking review duty.

## Assumptions

- Assume the missing companion guides should not be recreated; basis: neither tracked source nor managed registry contains them, and repository history has no versions to restore. The simpler alternative is to remove unsupported pointers rather than add three new documents without source material.
- Assume `tdd-guide` is the intended replacement for `/test-driven-development`; basis: the existing link concerns writing a failing test for a defect, and the cataloged `tdd-guide` explicitly covers defect fixes and the Red-Green-Refactor cycle. `tdd-design` is not a suitable replacement because it covers design documents.
- Assume “Phase 4, step 5” is the intended phase pointer; basis: the preceding sentence says “step 5 below” and Phase 4 contains the “Question Architecture” step 5.
- Sources inspected: not a tracker-linked request. Scope extensions: none proposed.

Decision points requiring a grill: maintenance-selected receipt: remove unsupported companion-guide pointers instead of restoring or authoring guides; source: absent from tracked and managed skill directories and no repository history; date 2026-11-27; affected section: Task 1.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: every reviewed cross-file, cross-skill, and phase pointer resolves.
- Maintainability: the edit stays within the existing skill and adds no unsupported companion material.

**Done when:**
- All source-recorded stale references are resolved, the existing `unit-test-runner` reference remains, and the Validation Commands pass.

**Ship when:**
- None; no external release gate or operations follow-up. Evidence owner: none. Closure condition: none.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Operative skill text:**
- `agents/skills/systematic-debugging/SKILL.md` (Task 1)

**Tests:** none; this task changes skill text only.

**Plan-related extension:** implementation and review may change files not listed above when causally required to complete this plan or fix a regression it introduces.

**Out of scope; reject unless plan-related:** all other files; they are not needed to resolve the five references recorded by the backlog item.

## Validation Commands

Authoring validation record (2026-11-27): before review r1, the added-lines em-dash scan exited 0, the public-hygiene scan returned OUTCOME: pass, and the pre-round readiness check returned OUTCOME: pass. After the r1 fold, the target-file em-dash scan exited 0 and passed vacuously because the task has not added target lines; public hygiene returned OUTCOME: pass and pre-round readiness returned OUTCOME: pass again. Baseline gate probe before review r2: the stale-reference scan returned exit 1 with the expected matches (RED); later commands were not reached because the block stops at that failure. The target and tdd-guide paths exist, so no path check passed vacuously.

```bash
set -euo pipefail
TARGET=agents/skills/systematic-debugging/SKILL.md
scripts/py_guard.sh bash scripts/check-no-em-dash.sh added-lines --base HEAD -- "$TARGET"
if rg -n -e 'root-cause-tracing\.md' -e 'defense-in-depth\.md' -e 'condition-based-waiting\.md' -e 'test-driven-development' -e 'Phase 4\.5' "$TARGET"; then
  echo "stale reference remains in $TARGET" >&2
  exit 1
else
  status=$?
  if [[ "$status" -ne 1 ]]; then exit "$status"; fi
fi
test -f agents/skills/tdd-guide/SKILL.md || { echo "tdd-guide target is missing" >&2; exit 1; }
if tdd_link_count_line=$(rg -F --count-matches '[tdd-guide](../tdd-guide/SKILL.md)' "$TARGET"); then
  tdd_link_count=${tdd_link_count_line##*:}
else
  rg_status=$?
  if [[ "$rg_status" -ne 1 ]]; then exit "$rg_status"; fi
  tdd_link_count=0
fi
test "$tdd_link_count" -eq 2 || { echo 'expected exactly two tdd-guide links' >&2; exit 1; }
rg -Fq 'Phase 4, step 5' "$TARGET" || { echo 'Phase 4 step 5 pointer is missing' >&2; exit 1; }
rg -Fq 'unit-test-runner' "$TARGET" || { echo 'unit-test-runner reference is missing' >&2; exit 1; }
```

### Task 1: Resolve dangling pointers in the skill

Context surface: the plan's Terms and this task.

Files:
- `agents/skills/systematic-debugging/SKILL.md`

- [x] The data-flow section no longer names the absent `root-cause-tracing.md` file, and the “Supporting Techniques” section no longer promises the absent `root-cause-tracing.md`, `defense-in-depth.md`, or `condition-based-waiting.md` files.
- [x] Both `/test-driven-development` pointers link to the sibling `tdd-guide` skill at `../tdd-guide/SKILL.md`.
- [x] The “Phase 4.5” pointer names “Phase 4, step 5”, matching the architecture-question step.
- [x] The `unit-test-runner` reference remains, and the Validation Commands prove the stale references are gone and replacements resolve.
