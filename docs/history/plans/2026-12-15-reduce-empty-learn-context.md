# Plan: Reduce placement reading on empty learn runs

Backlog origin: docs/history/backlog/2026-12-14-reduce-empty-learn-context.md
Driving force: code-quality
Surface: agents/skills/learn/SKILL.md
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/learn/SKILL.md:47, 867f8ed7e
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-15-plan-review-reduce-empty-learn-context-r*.md
Execution budget: 1h total, largest task 1h
Executed: yes

## Terms

Placement means choosing where to record a lesson and applying Steps 2 through 5. Empty means complete extraction with no candidates, unresolved signals or placement work of any kind.

## Why

Splitting the instructions reduced how much had to be open at once. The dispatch list still loads all four modules on a clean pass. At 8ab5e6f39 they total 85,882 bytes. The placement file alone is 20,402 bytes. Extraction already supplies the evidence. A cache could hide fresh work. Ending the run after extraction would lose independent checks.

## Gist & Examples

TLDR: On empty runs, omit only three sections that require a placement action.

Before: A routine successful run reads placement even with nothing to file.
After: The same run still checks paths, documentation and layout, reading 6,410 fewer source bytes.
Edge cases: Corrections, repeated incidents, unfinished work and doubt keep the full route. A failed required check still blocks.

## Outcome

Gate delta: Shorten the dispatch text. Add no checks. Pause for a cause review if any duty would be lost, new machinery is needed or instruction lines grow.

## Assumptions

Decision points requiring a grill: none remain. The separate retire-boundary-learn plan owns when learn runs and whether the reminder exists. Recheck that plan and current sources at execution. Keep the active behavior without restoring retired instructions.

## Evaluation Criteria

**Quality dimensions**

- Safety. Match all baseline decisions, writes, warnings and stops.
- Cost. Avoid only the three conditional sections on the empty path. Report source bytes separately from elapsed time.

**Done when**

- Only the empty case omits the three sections. Every other applicable step still runs in order.
- The router stays within its byte budget with no net line growth.

## Review Scope

**Explicit must-fix**

- Task 1 covers only `agents/skills/learn/SKILL.md`.

**Plan-related extension**

Trace the four modules, their callers and the dispatch tests for conflicts.

**Out of scope**

Changing capture policy, module bodies, callers, reminder policy or automation. No new classifier or cache.

## Validation Commands

```bash
wc -c agents/skills/learn/step-*.md
git diff --check HEAD -- agents/skills/learn/SKILL.md
git diff --numstat HEAD -- agents/skills/learn/SKILL.md
PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_learn_router_dispatch.py -q
```

### Task 1: Narrow the placement read

Context surface: agents/skills/learn/step-1-extract.md, step-2-placement.md, step-6-instruction-updates.md and step-completion.md in the same folder. The existing dispatch suite checks structure and order. It cannot prove a conditional read.

Files:
- `agents/skills/learn/SKILL.md`

- [ ] Read how-to-write-skills. Before editing, trace the cases below in isolated sample contexts with the original router. List files opened, bytes, actions and final status per case. Check all placement triggers against extraction, especially Step 5 feedback and Step 4 consolidation. If any trigger cannot be ruled out from the available context, load placement. [class: IMPLEMENTATION_REQUIRED]
- [ ] Shorten the dispatch introduction and the Steps 2 through 5 inventory. Retain “loads the named module”, all module links, load verbs and order. Allow partial reading only for placement. Keep Step 2 First and Guideline file roles at startup, including user and project facts before path use. After complete extraction through 1.9 with no signal or pending work, load all remaining placement text except the Fork-4 project-corpus existence subsection, Step 3 and Step 4.5. Those apply to project captures, rule additions and placed lessons respectively. Retain temporary artifact handling, all of Steps 4 and 5, and later modules. Use headings, never fixed line offsets in the skill. If selective reading is unavailable, use the whole file. [class: IMPLEMENTATION_REQUIRED]
- [ ] Use full placement on any candidate, correction, challenge, retraction, rejection, repeat, pending capture, incomplete context or doubt. Preserve earlier stops. If any later work surfaces, load omitted material before acting, including before any corpus write, without repeating completed actions. Keep the Goal order, active counter reset, Steps 6 through 7 including 6.5 and 6.6 and completion with freshness checks. [class: IMPLEMENTATION_REQUIRED]
- [ ] Check the empty case against the same documentation roots with a duplicate topic, then with unhelpful raw output in a workflow spec. Step 4 must still discover each and restore full reading before normalization. Try alternate and missing facts and preserve baseline resolution or failure. Resolve the runtime twin per plans/task-design.md Twin sync tasks. The current alias into primary needs no pre-landing write. Verify equality with cmp and runtime discovery after landing. [class: IMPLEMENTATION_REQUIRED]
- [ ] Repeat with identical inputs and fresh context. A successful routine task with no issues reads 79,472 unique module bytes at this baseline (placement lines 1-4, 19-95, 108-130 and 154-end total 13,992 bytes). Measure actual reads including repeated text separately. If the run still loads the full file, report zero savings for it. Separately try a wording correction, a rejected suggestion without a proposed lesson, a repeated witness already documented, a pending capture after interruption and an uncertain inventory. Each reaches the original placement path when allowed to proceed. Preserve deduplication and pending work. Compare a clean inventory with a duplicate identifier in an adopted test corpus. Expect the same Step 6.6 block even without placement. Repeat with failed extraction and with missing evidence for a prior committed receipt at a multi-boundary close. Preserve the original stop or recovery and report unresolved receipts as unverifiable. Use disposable fixtures only. Compare the reminder state and each applicable check. Reject any lost issue, altered outcome or missing check. Separate router size changes from module bytes. Claim no runtime savings without measurements. Run validation before committing and follow skill discovery and review checks. [class: IMPLEMENTATION_REQUIRED]
