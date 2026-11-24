# Plan: Archive the three executed plans lingering in the open plans root

Backlog origin: docs/history/backlog/2026-11-24-executed-plans-open-root-archive-debt.md
Driving force: efficiency
Surface: docs/history/plans/2026-11-13-machinery-cli-operand-self-description.md, docs/history/plans/2026-11-21-exec-pick-survey-under-vetting.md, docs/history/plans/2026-11-22-done-setup-transfer-reviews-classification-tax.md, docs/history/plans/completed/
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: 84b29bb66, 398d07080, caacd6403
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: the review series .ai-playbook/reviews/2026-11-24-plan-review-executed-plans-open-root-archive-debt-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (e526bf98b)

## Terms

- open plans root: the top level of docs/history/plans/, meaning plan files not under completed/, deferred/, or rejected/.
- completed twin: the archived copy of a plan under docs/history/plans/completed/, named after the original stem with -completed.md appended.
- executed flag: the Executed: metadata line in a plan's header block; the value yes records an execution whose landing landed.
- flip: a closeout write that sets the executed flag on a plan file without moving the file into the completed archive.
- archive leg: the closeout duty that renames an executed plan into docs/history/plans/completed/ (the Phase 4 archive flow).
- archive duty: the execution blueprint's name for the archive leg; this plan consumes the duty as it stands and changes nothing about it.
- disposition: the one-paragraph Disposition section appended to a twin recording that the plan was executed, the recorded tip or landing commit, and that no residual work remains.

## Why

Three plan files whose execution already landed sit in the open plans root with no completed twins, because their closeouts flipped the executed flag without running the archive leg (two flip-only commits and one batch landing with the flip baked in). Every nightly execution survey re-reads and re-excludes the trio, and the open-root census misstates the remaining work. A one-time sweep archives the trio under the existing archive duty; the underlying flip-and-archive binding gap is priced in the origin row and is deliberately not re-fixed here.

## Gist & Examples

TLDR: archive the three executed plans lingering in the open plans root into completed twins with short dispositions, clearing the nightly re-read cost, for efficiency.

Before (today): the nightly execution survey enumerates the open plans root and must read and exclude three files that carry the executed flag but no completed twin (docs/history/plans/2026-11-13-machinery-cli-operand-self-description.md, docs/history/plans/2026-11-21-exec-pick-survey-under-vetting.md, docs/history/plans/2026-11-22-done-setup-transfer-reviews-classification-tax.md, re-derived 2026-11-24). The 01:00Z, 02:00Z, and 03:00Z execution sessions of 2026-11-24 each repeated that vetting, and the open census counts the trio as if work remained.

After (this plan): the trio lives under docs/history/plans/completed/ as named twins with one-paragraph dispositions; the open plans root holds only genuinely pending work; the nightly survey's candidate enumeration no longer sees the trio at all.

Edge cases: a twin name colliding with an existing completed file cannot arise (re-derived at authoring: none of the three twin names exists under completed/); the executed flag lines inside the twins are kept exactly as recorded, since the archive preserves the original bytes apart from the appended Disposition section.

## Outcome

The open plans root holds only genuinely pending work again, and the nightly surveys stop re-reading executed plans.

- The three executed files are renamed into docs/history/plans/completed/ under the twin naming, each with a Disposition section recording execution, the recorded tip or landing commit, and no residual work.
- The open-root executed-flag census drops from three to zero (outside this plan file), so the nightly execution survey stops re-vetting the trio.
- No skill text, script, or state file changes; the existing archive duty is consumed, not edited.

Gate delta: none (the sweep adds no gate, refusal class, fence, protocol layer, or schema field and removes none; it consumes the existing archive duty as is).

## Assumptions

- assume the -completed.md twin naming; basis: the origin row plus the completed-corpus precedent docs/history/plans/completed/2026-11-21-machinery-registry-canonical-form-regrowth-completed.md (2026-11-23).
- assume git mv rename semantics for every archive move; basis: docs/history/plans/completed/README.md (an archive transition is a rename of the live path, never an add-plus-keep copy; the plans root must not retain an archived basename).
- assume each disposition rides its twin as a closing Disposition section; basis: the 2026-11-23 stand-down disposition precedent (machinery-registry-canonical-form-regrowth, archived with a disposition by an interactive session).
- assume the executed-state facts quoted in the dispositions: landing c313fcd18 for the 2026-11-13 plan, branch tip f84d4e6bea plus flip commit caacd6403 for the 2026-11-21 plan, and flip commit 398d07080 for the 2026-11-22 plan; basis: the three files' headers re-derived from disk on 2026-11-24 in the authoring worktree at main 5f3e3804b, matching the origin row.
- assume no archive date is written into the prescribed disposition text; the archive move's git history records the date; basis: keeps the prescribed text static, with no placeholders an executor could fill differently.

Decision points requiring a grill: none remain.

## Standing constraints

- Every archive transition is a git mv rename of the live path into docs/history/plans/completed/, never an add-plus-keep copy (docs/history/plans/completed/README.md); the plans root retains no archived basename.
- No skill text, script, validator, or state-schema byte changes in this plan (the lean claim): the sweep consumes the existing archive duty; the flip-archive binding gap stays priced in the origin row.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: after Tasks 1-3, the Validation Commands block passes in full: no open-root plan outside this file carries the executed flag, each twin exists with its Disposition section and recorded pin, and no archived basename remains at the open root.
- Diff hygiene: git status shows exactly three rename pairs into docs/history/plans/completed/ plus the appended Disposition sections; no other tracked path changes.
- Signal preservation: each twin's bytes equal its original except the appended Disposition section; the recorded header lines (including the executed flag values) move unchanged.

**Done when:**
- The full Validation Commands block exits 0 at the change tip.
- `git status --short` is clean at the change tip (all three archives committed).

**Ship when:**
- None; repository-maintenance correction with no external release dependency.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- docs/history/plans/2026-11-13-machinery-cli-operand-self-description.md (Task 1) *(deleted)*
- docs/history/plans/completed/2026-11-13-machinery-cli-operand-self-description-completed.md (Task 1) *(new)*
- docs/history/plans/2026-11-21-exec-pick-survey-under-vetting.md (Task 2) *(deleted)*
- docs/history/plans/completed/2026-11-21-exec-pick-survey-under-vetting-completed.md (Task 2) *(new)*
- docs/history/plans/2026-11-22-done-setup-transfer-reviews-classification-tax.md (Task 3) *(deleted)*
- docs/history/plans/completed/2026-11-22-done-setup-transfer-reviews-classification-tax-completed.md (Task 3) *(new)*

**Tests:**
- none; acceptance is the Validation Commands battery (Task 4).

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- agents/skills/execute-plan/ archive-duty text (SKILL.md archive rider, archive-and-cleanup.md Phase 4); reason: the sweep consumes the existing duty; the flip-archive binding gap is priced in the origin row and is not re-fixed by this plan.
- The two machinery arms the origin row rejected (an auto-archive sweep at done time, a survey flag naming stale executed files); reason: rejected with the missing admission witness named in the entry's rejected alternatives.
- docs/history/prompts/plan/2026-11-24-executed-plans-open-root-archive-debt.md (the routing entry); reason: pruned by the authoring closeout, not by this plan's execution.
- docs/history/backlog/2026-11-24-executed-plans-open-root-archive-debt.md (the origin row); reason: stays in place while this plan is open and is deleted by the execution closeout per the plans lifecycle, not by this plan's tasks.
- docs/history/plans/completed/README.md; reason: its mention of a pins script that no longer exists on disk is pre-existing text outside this plan's sweep scope.
- docs/history/plans/2026-11-24-authoring-dry-exit-backlog-selfserve.md; reason: an open sibling plan with its own in-flight execution branch; not part of this sweep.

## Documentation Impact Assessment

No doc update needed: the change is itself a docs-archive move, the archive mechanics are already defined by docs/history/plans/completed/README.md, and the dispositions record everything a later reader needs. No README or guideline text changes.

## Validation Commands

Validation preamble (rule 29 authoring record, 2026-11-24 over the plan bytes at authoring tip of the worktree branch): every gate below is RED-today and was executed in the authoring worktree against the pre-sweep tree: gate 1 exits 1 naming the trio (the executed-flag sweep finds docs/history/plans/2026-11-13-machinery-cli-operand-self-description.md first and aborts, exactly the defect this plan targets); gates 2 and 3 fail on the missing twins and the still-present originals; the per-pin greps fail on the missing twins; no gate passes vacuously (every swept path exists today). `bash -n` over the block passes. `bash scripts/check-no-em-dash.sh touched` over the plan file passes with zero findings. `bash scripts/scan-public-hygiene.sh` exits 0. `python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-24-executed-plans-open-root-archive-debt.md` passes. After Tasks 1-3 the whole block must flip GREEN (exit 0).

Run from the repository root:

```bash
REPO="$(git rev-parse --show-toplevel)"; cd "$REPO" || exit 1

# Gate 1: no plan at the open root carries the executed flag (post-state).
# The pattern escapes [s] so this plan's own tracked bytes can never match it,
# and this plan file is additionally excluded by name because its prose quotes
# the flag as evidence (validation authoring rule 15); the exclusion and the
# escape are intentional, not removable normalizations.
for f in docs/history/plans/*.md; do
  base="$(basename "$f")"
  if [ "$base" = "2026-11-24-executed-plans-open-root-archive-debt.md" ]; then continue; fi
  rc=0
  grep -E -q 'Executed: ye[s]' "$f" || rc=$?
  if [ "$rc" -eq 0 ]; then
    echo "FAIL: open-root plan still carries the executed flag: $f" >&2
    exit 1
  elif [ "$rc" -ge 2 ]; then
    echo "TOOL ERROR: grep failed on $f (rc $rc)" >&2
    exit 1
  fi
done
echo "gate 1: open-root executed-flag sweep clean"

# Gate 2: each archived twin exists and carries its Disposition section with
# the recorded tip or landing commit (per-file dedicated greps, rule 7).
for pair in \
  "2026-11-13-machinery-cli-operand-self-description:c313fcd18" \
  "2026-11-21-exec-pick-survey-under-vetting:f84d4e6bea" \
  "2026-11-22-done-setup-transfer-reviews-classification-tax:398d07080"; do
  stem="${pair%%:*}"; pin="${pair##*:}"
  twin="docs/history/plans/completed/${stem}-completed.md"
  if [ ! -f "$twin" ]; then
    echo "FAIL: archived twin missing: $twin" >&2
    exit 1
  fi
  grep -q '^## Disposition' "$twin" || { echo "FAIL: no Disposition section in $twin" >&2; exit 1; }
  grep -qF "$pin" "$twin" || { echo "FAIL: disposition pin $pin missing in $twin" >&2; exit 1; }
done
echo "gate 2: archived twins present with dispositions"

# Gate 3: the open root retains no archived basename (rename, not copy).
for stem in \
  2026-11-13-machinery-cli-operand-self-description \
  2026-11-21-exec-pick-survey-under-vetting \
  2026-11-22-done-setup-transfer-reviews-classification-tax; do
  if [ -e "docs/history/plans/${stem}.md" ]; then
    echo "FAIL: archived original still at the open root: docs/history/plans/${stem}.md" >&2
    exit 1
  fi
done
echo "gate 3: no archived basename retained at the open root"
```

### Task 1: Archive the machinery-cli-operand-self-description twin

Context surface: the plan's Terms, Standing constraints, and the origin row's per-file record; referenced, never restated.

Files:
- docs/history/plans/2026-11-13-machinery-cli-operand-self-description.md *(deleted)*
- docs/history/plans/completed/2026-11-13-machinery-cli-operand-self-description-completed.md *(new)*

Evidence:
- The file's header records the executed flag with `this landing c313fcd18` (re-derived 2026-11-24); it entered the open root 2026-11-20 through batch landing 84b29bb66 with the flip already baked in and no archive move (origin row, re-derived).
- No completed twin exists for the stem (re-derived 2026-11-24 by listing docs/history/plans/completed/).

- [x] Re-derive from disk that docs/history/plans/2026-11-13-machinery-cli-operand-self-description.md still exists at the open root and no twin exists under docs/history/plans/completed/. [class: REPOSITORY_TEST]
- [x] `git mv docs/history/plans/2026-11-13-machinery-cli-operand-self-description.md docs/history/plans/completed/2026-11-13-machinery-cli-operand-self-description-completed.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Append the following section verbatim as the last section of the twin:

```markdown
## Disposition

Executed 2026-11-17 (landing c313fcd18, Ad-hoc-panel-pass receipt in the
landing message); the file entered the open plans root 2026-11-20 through the
hardening-stream batch landing 84b29bb66 with the executed flip already baked
in and no archive move; no residual work remains.
```

- [x] Verify `git status --short` names exactly this rename pair and nothing else. [class: REPOSITORY_TEST]
- [x] Commit: `plans: archive machinery-cli-operand-self-description completed twin` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Archive the exec-pick-survey-under-vetting twin

Context surface: the plan's Terms, Standing constraints, and the origin row's per-file record; referenced, never restated.

Files:
- docs/history/plans/2026-11-21-exec-pick-survey-under-vetting.md *(deleted)*
- docs/history/plans/completed/2026-11-21-exec-pick-survey-under-vetting-completed.md *(new)*

Evidence:
- The file's header records the executed flag with `branch tip f84d4e6bea; squash-landed via land_squash`, and the flip-plus-origin-cover commit caacd6403 landed 2026-11-23 (re-derived 2026-11-24; origin row).
- No completed twin exists for the stem (re-derived 2026-11-24).

- [x] Re-derive from disk that docs/history/plans/2026-11-21-exec-pick-survey-under-vetting.md still exists at the open root and no twin exists under docs/history/plans/completed/. [class: REPOSITORY_TEST]
- [x] `git mv docs/history/plans/2026-11-21-exec-pick-survey-under-vetting.md docs/history/plans/completed/2026-11-21-exec-pick-survey-under-vetting-completed.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Append the following section verbatim as the last section of the twin:

```markdown
## Disposition

Work landed at branch tip f84d4e6bea (squash-landed via land_squash); the
flip-plus-origin-cover commit caacd6403 landed 2026-11-23 with no archive move;
no residual work remains.
```

- [x] Verify `git status --short` names exactly this rename pair and nothing else. [class: REPOSITORY_TEST]
- [x] Commit: `plans: archive exec-pick-survey-under-vetting completed twin` [class: IMPLEMENTATION_REQUIRED]

### Task 3: Archive the done-setup-transfer-reviews-classification-tax twin

Context surface: the plan's Terms, Standing constraints, and the origin row's per-file record; referenced, never restated.

Files:
- docs/history/plans/2026-11-22-done-setup-transfer-reviews-classification-tax.md *(deleted)*
- docs/history/plans/completed/2026-11-22-done-setup-transfer-reviews-classification-tax-completed.md *(new)*

Evidence:
- The file's header records the executed flag with `branch tip via land_squash` and no recorded tip hash, and the flip-only commit 398d07080 landed 2026-11-23 (re-derived 2026-11-24; origin row).
- No completed twin exists for the stem (re-derived 2026-11-24).

- [x] Re-derive from disk that docs/history/plans/2026-11-22-done-setup-transfer-reviews-classification-tax.md still exists at the open root and no twin exists under docs/history/plans/completed/. [class: REPOSITORY_TEST]
- [x] `git mv docs/history/plans/2026-11-22-done-setup-transfer-reviews-classification-tax.md docs/history/plans/completed/2026-11-22-done-setup-transfer-reviews-classification-tax-completed.md`. [class: IMPLEMENTATION_REQUIRED]
- [x] Append the following section verbatim as the last section of the twin:

```markdown
## Disposition

Executed via land_squash (branch tip not recorded in the header); the
flip-only commit 398d07080 landed 2026-11-23 with no archive move; no residual
work remains.
```

- [x] Verify `git status --short` names exactly this rename pair and nothing else. [class: REPOSITORY_TEST]
- [x] Commit: `plans: archive done-setup-transfer-reviews-classification-tax completed twin` [class: IMPLEMENTATION_REQUIRED]

### Task 4: Acceptance battery at the change tip

Context surface: the plan's Outcome, Evaluation Criteria Done-when, and Validation Commands; referenced, never restated.

Files:
- none (verification-only task)

Evidence:
- The plan's Outcome bullets and the three tasks' separate-commit requirements are the acceptance surface.

- [x] Run the full Validation Commands block from the repository root and confirm every gate passes (exit 0). [class: REPOSITORY_TEST]
- [x] Confirm `git status --short` is clean at the change tip. [class: REPOSITORY_TEST]
- [x] Verify the three archive commits are separate: `git log --oneline -4` shows the three archive commits as distinct commits. [class: REPOSITORY_TEST]

## Disposition of question file

No question file under `docs/history/questions/` names this plan (verified
2026-11-24 by repo grep over the questions directory), so there is no `for:`
list entry to remove and no file to delete. Resolution: lean. Deciding commit:
e526bf98b, the branch tip carrying the archive sweep and the Phase 3 review
fixes at archive time.
