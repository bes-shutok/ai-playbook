---
worth: yes
reason: re-triaged 2026-11-25: where anchors re-pointed to surviving per-finding files (directory anchor tdd-guide/ replaced by SKILL.md and java-kotlin.md); the ten-finding cluster is unchanged and still worth yes
where: agents/skills/using-skills/SKILL.md, agents/skills/tdd-guide/SKILL.md, agents/skills/tdd-guide/java-kotlin.md, agents/skills/unit-test-runner/maven.md, agents/skills/update-stacked-branches/SKILL.md, docs/maintenance/demoted-sweep-arms.md, docs/maintenance/recurring-tasks/weekly-measurement-rider.md
added: 2026-11-24
---
# Backlog: skill-layer stale pointers and restatement debt (weekly-skill-review run 2 cluster)

## Observed versus expected

- **Skill/step:** the six files in `where`

**Observed (finding lines, class per the audit's five defect classes):**
1. using-skills/SKILL.md:51 (controversy/stale): rule 10's exit parenthetical points at review-loop's "graded exit", which commit e7abdec40 deleted; the graded exit now lives in execute-plan (SKILL.md, phase-3-review.md Step 3.5); re-point and restate only surviving conditions.
2. using-skills/SKILL.md:33 (repetition/placement): Step 0's TOML key enumeration omits `metrics_dir` (required per bootstrap-ai-playbook line 26, validated at 222) and consumers read `{metrics_dir}`/`{plans_completed_dir}`; replace the enumeration with a pointer to bootstrap's required-key list or add the keys.
3. using-skills/SKILL.md:16-27 (placement): the "How to Add a New Skill" recipe restates how-to-write-skills' authoring contract and omits the mandatory LICENSE.txt and description rules; replace with a one-line pointer.
4. tdd-guide/SKILL.md:88 (controversy): "run the full project test suite at each TDD phase" contradicts agent_workflow_guidelines.md #44's per-repo suite policy (focused-never-full / full-before-final at the final boundary, not per phase); gate the line on the repo's declared `test_suite_policy`.
5. unit-test-runner/maven.md:19,25,35 (repetition): the adapter restates SKILL.md-owned scope rules three times after line 3 declares the split; keep JDK/selector specifics only.
6. update-stacked-branches/SKILL.md (repetition, 9 spans: 7-8, 21, 30, 32, 100, 151, 165, 169, 173): the "explicit rebase -> Method C, no squash unless requested" pair restated across frontmatter, routing table, hard rules, method body, and boundary sections; keep hard rules 3/5 plus the choose-method table.
7. tdd-guide/java-kotlin.md:6 vs unit-test-runner/maven.md:16,30 (controversy): `-DfailIfNoTests=false` vs `-Dsurefire.failIfNoSpecifiedTests=false` diverge for the same workflow; align or drop (line 5 already routes execution through unit-test-runner).
8. tdd-guide/SKILL.md:63-67 (placement): "Fix ALL failing tests" bullets restate guidelines #11 (11.1-11.3) without a pointer though line 57 shows the pointer pattern; replace with a pointer.
9. demoted-sweep-arms.md:2-7 (controversy/stale): claims the two demoted arms run "at the operator's or the loop's discretion" but survey-arms.md (the procedure of record) carries neither arm nor a pointer, and the file has no other inbound reference; add a survey-arms pointer stub or reword to operator discretion.
10. weekly-measurement-rider.md:9,15 (repetition): the never-creates-an-automation sentence appears verbatim twice six lines apart in a 29-line file; delete one.

**Expected:** each pointer resolves to the live home; each contract is stated once at its owner with pointers elsewhere; cooperating files prescribe identical flags; every claim of a loop-side mechanism has a loop-side counterpart.

**Witnessed cost:** a consumer following the using-skills exit recipe looks for conditions that no longer exist; a TDD run following tdd-guide:88 over-runs the suite against the repo's declared policy; the demoted arms have no loop-side dispatch path despite the file claiming one.

## Root area

Same class as the run-1 cross-skill repetition cluster (closed): restatements accrete per-incident and pointers rot when their targets move; the audit lane keeps surfacing them per batch.
