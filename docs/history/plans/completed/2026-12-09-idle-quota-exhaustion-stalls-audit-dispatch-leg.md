# Plan: Overdue-default carrier for the audit dispatch leg

Backlog origin: docs/history/backlog/2026-12-06-idle-quota-exhaustion-stalls-audit-dispatch-leg.md
Driving force: efficiency
Surface: agents/skills/maintenance/survey-arms.md, docs/maintenance/recurring-tasks/friction-audit.md
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Plan review record: the review series .ai-playbook/reviews/2026-12-09-plan-review-idle-quota-exhaustion-stalls-audit-dispatch-leg-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2h total, largest task 1h
Executed: yes (b47a860432bc9b0fb64f34ef1eb435a9e11337d6)

## Terms

- Registry consult: the maintenance survey arm that reads the recurring-task registry and dispatches overdue audit tasks.
- Idle leg: the OffPeakCreate idle-time dispatch leg.
- In-session leg: the deciding session runs the task body itself.
- Overdue: the task state record's next_due has passed.
- Cadence step: one cadence_days period of the task.
- Refusal evidence: the idle-leg refusal recorded on the target's entry note member.
- Overdue default: the arm treating the in-session leg as the default carrier when both conditions hold.
- Carry re-derivation: each deciding session's own judgment that it can carry the task body.
- Byte payment: deleting equivalent bytes in the same change that grows a capped skill file, per the repository guidelines' Skill text anti-growth rules.

## Why

The audit lane idled three extra days in December. Every deciding session declined the in-session leg at its own context ceiling. The idle leg kept refusing, and the leg order had no overdue fallback. The lane waited on leg preference while quota was exhausted. A small bounded task body should run in-session by default once its idle carrier is gone and the task is overdue.

## Gist & Examples

TLDR: adds an overdue default to the registry consult's fallback legs. An overdue audit then runs in-session by default when its idle carrier is persistently refused, in the name of efficiency.

Before: friction-audit came due 2026-12-03. OffPeakCreate refused 29 of 41 calls that week. Each session re-derived its own carry decline. The audit sat overdue until an in-session leg served it on 2026-12-06.

After: the same refusal plus an overdue past one cadence step flips the consult to the in-session leg by default. The start-floor admission still binds. The idle leg stays preferred whenever it is available.

## Outcome

The registry consult dispatches an overdue audit in-session by default once its idle leg is persistently refused.

- The audit lane no longer stalls past one cadence step while its idle carrier stays refused and quota is exhausted.
- The consult text names the overdue default explicitly, so no session re-derives the decline.
- The idle preference, the start-floor admission, the same-task in-flight guard, and the audit-hold rule stay unchanged.

Gate delta: +1 dispatch default arm in the registry consult's ordered fallback legs (dispatch-path growth). Priced by the answered operator question docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md. The machinery admission fields are the origin row's. Expected catch: each overdue audit whose idle leg stays refused past one cadence step. False-positive cost: one in-session run that could have waited for the idle leg. Review 2027-03-08. The per-session carry re-derivation no longer gates the overdue-plus-refused class (one conditional gate narrowed, no machinery removed). No other refusal, check, or field changes; explicit none beside those named.

## Assumptions

- assume the arm reads exactly the two predicates the origin names. The predicates: refusal evidence recorded on the target's entry note, and the task overdue by more than one cadence step. Basis: the origin row's expected behavior and the origin entry prompt.
- assume the arm lives in the consult's shared fallback-leg text and covers the audit kind. The retriage class inherits the shape through the consult's own mirroring sentence. Basis: the leg order is shared text, and a per-class duplicate has no observed failure to justify it.
- assume "the per-session carry re-derivation does not gate this arm" scopes exactly the overdue-plus-refused class; basis: the origin entry prompt wording.

Decision points requiring a grill: none remain.

## Standing constraints

- Byte payment: this change must not grow agents/skills/maintenance/survey-arms.md. Every added byte is paid by deleting equivalent bytes in the same change (Task 2). The budget gate verifies the cap class; the byte-count command in Validation Commands measures the net-zero delta.
- Clear technical English; no em dash in any added line.

## Evaluation Criteria

**Quality dimensions:**
- correctness: the contract test pins the arm firing when both predicates hold and not firing when either is missing.
- anti-growth: the budget gate passes and the survey-arms.md byte count shows no net growth against the branch point.
- doc parity: the friction-audit caps section names the overdue default beside the idle/off-peak preference.

**Done when:**
- scripts/test_registry_consult_overdue_default.py passes.
- python3 scripts/skill_text_budget.py --check reports pass.
- bash scripts/scan-public-hygiene.sh exits 0.
- the em-dash check passes in file mode with CHECK_NO_EM_DASH_ALL=1 on the four touched files.
- the survey-arms.md byte count after the change is at or below its count at the branch point.

**Ship when:**
- none; this is repository-internal work.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/maintenance/survey-arms.md` (Task 2)
- `docs/maintenance/recurring-tasks/friction-audit.md` (Task 3)

**Tests:**
- `scripts/test_registry_consult_overdue_default.py` (Task 1) *(new)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan. In-scope links: it implements or completes a plan task, fixes a regression introduced by plan work, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `docs/maintenance/operator-directives.md`; directive home, read-only for this plan.
- `.ai-playbook/scheduler-state.json`; gitignored runtime state, never a plan surface.

## Validation Commands

```bash
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_registry_consult_overdue_default.py -q
python3 scripts/skill_text_budget.py --check
bash scripts/scan-public-hygiene.sh
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file agents/skills/maintenance/survey-arms.md docs/maintenance/recurring-tasks/friction-audit.md scripts/test_registry_consult_overdue_default.py docs/history/plans/2026-12-09-idle-quota-exhaustion-stalls-audit-dispatch-leg.md
test "$(git show "$(git merge-base HEAD main):agents/skills/maintenance/survey-arms.md" | wc -c)" -ge "$(wc -c < agents/skills/maintenance/survey-arms.md)" && echo "byte payment: no net growth"
```

### Task 1: Contract test for the overdue-default arm

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `scripts/test_registry_consult_overdue_default.py` *(new)*

Primary class anchors:
- `Recurring-task registry consult:` in `agents/skills/maintenance/survey-arms.md`

- [ ] The test pins the arm text in the consult bullet. Given the pre-plan text with no overdue-default arm, expects RED on the arm, conditions, and default-carrier pins. Given the Task 2 text, expects GREEN. [class: REPOSITORY_TEST]
- [ ] The test pins the two predicates verbatim: refusal evidence recorded on the target's entry note, and overdue by more than one cadence step. [class: REPOSITORY_TEST]
- [ ] The test pins the joint firing condition: the arm text states the two predicates as required together. A text listing either predicate alone fails the pin. [class: REPOSITORY_TEST]
- [ ] The test pins the invariants beside the arm. The invariants: the idle leg preferred when available, the start-floor admission, the same-task in-flight guard, and the audit-hold rule. [class: REPOSITORY_TEST]
- [ ] The test pins the caps note: the friction-audit caps section names the overdue default beside the idle/off-peak preference [class: REPOSITORY_TEST]
- [ ] Run → expect RED: the pins fail against the pre-plan text [class: REPOSITORY_TEST]

### Task 2: Add the overdue-default arm and pay the byte cost

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `agents/skills/maintenance/survey-arms.md`

Primary class anchors:
- `Recurring-task registry consult:` in `agents/skills/maintenance/survey-arms.md`

- [ ] The consult bullet gains the overdue-default arm. The predicates: a task overdue by more than one cadence step, and refusal evidence recorded on the target's entry note. Given both, expects the consult to treat the in-session leg as the default carrier for the bounded, self-contained body. The idle leg stays preferred when available. [class: IMPLEMENTATION_REQUIRED]
- [ ] The arm text states that the per-session carry re-derivation does not gate the arm and that the start-floor admission still holds. The text treats bounded, self-contained as the standing description of the registry audit task class, not a per-fire predicate. [class: IMPLEMENTATION_REQUIRED]
- [ ] The arm text leaves the same-task in-flight guard and the audit-hold-never-blocks-work-lanes rule unchanged [class: IMPLEMENTATION_REQUIRED]
- [ ] Byte payment: the same edit deletes equivalent bytes of witnessed-narrative or provenance clauses inside the same consult region. The file's net byte delta for this change is zero or negative. The commit body names each deleted clause with a one-line operative-status note. The legacy-field mapping clause for last_run_completed_at and the consult mirroring reference stay untouched: they are operative, not provenance. [class: IMPLEMENTATION_REQUIRED]
- [ ] Safety witness: given the file above its cap before this change, expects the budget gate to still pass with the payment applied [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the consult pins pass, the arm text, the two predicates, the joint condition, the invariants. The caps-note pin stays RED until Task 3 lands its edit. [class: REPOSITORY_TEST]
- [ ] Commit: `feat: overdue-default carrier for the audit dispatch leg`

### Task 3: Name the overdue default in the friction-audit caps section

Context surface: the plan's Terms, this task, and `## Standing constraints`.

Files:
- `docs/maintenance/recurring-tasks/friction-audit.md`

Primary class anchors:
- `Caps` in `docs/maintenance/recurring-tasks/friction-audit.md`

- [ ] The caps section names the overdue default beside the idle/off-peak preference. Given the consult text, expects the caps record to state the overdue default and its two predicates in one or two lines. The note also states the default is consult-wide for audit-kind tasks, covering the sibling task files. [class: IMPLEMENTATION_REQUIRED]
- [ ] Run → expect GREEN: the caps-note pin passes with the Task 3 edit applied. [class: REPOSITORY_TEST]
- [ ] Commit: `docs: name the audit overdue default in the friction-audit caps`
