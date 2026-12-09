## resolve-ticket-id-before-it-names-artifacts

Added: 2026-12-11

Terms:

- Tracker key: the id of a work item in the issue tracker, for example `PROJ-1234` (a neutral placeholder).
- Prose-named identifier: an id or a person name that a request or a plan gives in free text. Nothing checks it against the tracker or the code host.
- Plan-key sentence: the sentence at line 47 of `agents/skills/plans/SKILL.md` that tells a plan to use a phase task key in its filename and title.

Work-type verdict: plan-worthy. The eligibility test (the maintenance skill's Ad-hoc backlog arm bullet) excludes the item on its "no open design choice" clause. The row names a "resolve identifiers" step in two skills and a verified-login record in repo facts. The home skill and the record shape are open. A fired trigger (T1) also forces the plan lane.

Origins:

- `docs/history/backlog/2026-12-11-external-identifiers-taken-from-prose-unverified.md`

Roster note: single-origin group. The Stage 0 survey found one related entry: `docs/history/prompts/plan/2026-12-10-plan-premise-probes-and-rule-deviation.md`. It covers premises about files and runners, which are other premise kinds on other surfaces, so the two are not grouped. A plan authored from this entry cites that entry as design input in prose. It does not cite it as an origin.

Cause check:

1. Seen: 42 on `agents/skills/plans/SKILL.md` and 6 on `agents/skills/github-pr-workflow/SKILL.md` (the `cause_check.py seen` maximum, origin row excluded), so T1 is yes. Both files are edited by many plans, so the count measures path mentions. It is not a count of this defect. The origin row's own surface, `agents/skills/plan-stack/SKILL.md`, has Seen 2. No earlier fix addresses identifier checks.
2. Why chain: symptom, a wrong tracker key sat in branch names, commit subjects, and pull request text until the operator saw it. Mechanism, the plan-key sentence says to use the key and says nothing about checking it, so the first wrong copy is copied everywhere. Why this class recurs: copying costs less than checking, and a wrong copy shows in no diff.
3. Level: mechanism. The origin row says symptom, because it proposes a new step. The lean arm below widens the plan-key sentence where the key enters a plan. That is the deepest link the repository can change.
4. Self-made: partly. The harness wrote the plan-key sentence without a check. The `jira-workflow` skill already fetches a ticket by key (its Step 2), so the check exists elsewhere in the repository. The fix points at it.
5. Delete option: drop the rule that a plan filename carries the key. Rejected below, because a key in the filename is the traceability that plans use.

Triggers: T1 yes, T2 no, T3 no, T4 no. T2 is no because the fix widens one existing sentence by a clause and adds no step, field, or record. T4 is no because the edit stays on the surfaces named here.

Resolution: lean

Cause evidence: `agents/skills/plans/SKILL.md` line 47 (the plan-key sentence, which names the key's use and not its check). Also `agents/skills/jira-workflow/SKILL.md` lines 87 to 92 (the existing fetch by key).

Lean claim: no machinery; harness non-test lines <= 0.

Prompt: author a plan with one small task. The origin row has one witness and `worth: later`, so keep the task to the smallest arm. The task widens the plan-key sentence at line 47 of `agents/skills/plans/SKILL.md` by one clause. It adds no step, field, gate, script, or record.

Rules for the wording:

- Before a tracker key names a plan file or title, confirm the key's title with the tracker through the existing fetch in `agents/skills/jira-workflow/SKILL.md`. Name that skill by reference and do not restate its steps.
- If the tracker cannot be reached, the plan header marks the key as unverified, in prose, on an existing header line.
- Do not add a reviewer arm. In the witnessed run the agent met three plausible logins and stopped to ask, which is the right behavior. The step in `agents/skills/github-pr-workflow/SKILL.md` that handles named teammates (step 10 at line 262) stays as is.
- Hold net non-test harness lines at zero or less by trimming a restated clause in the same paragraph.
- Do not write a repo facts mapping of reviewer names to logins.

Probes before the plan states a fact: read line 47 and the `jira-workflow` fetch step at the base branch tip. Confirm with `git grep` that no other skill already tells a plan to check a key against its title. Check the byte headroom of `agents/skills/plans/SKILL.md` in `scripts/skill_text_budget_caps.json` before the edit.

Admission fields, because the clause is a duty sentence. Witness: one run in a consumer project of 2026-12-11, in the origin row (a project other than this repository). Expected catch frequency: each plan that names a tracker key from prose, not every plan. False-positive cost: one tracker read per such plan. Review date: 2027-03-11. The row is a single witness, so the plan may defer the arm under the standing defaults until a second witness appears.

Rejected alternatives:
- A "resolve identifiers" step in both the plan and stack skills with a verified-login map in repo facts: rejected. It is a new step and a new record on one witness, and it grows two skills. Evidence: docs/history/backlog/2026-12-11-external-identifiers-taken-from-prose-unverified.md
- A reviewer-name check in the pull request skill: rejected. The origin row shows the agent stopped and asked when three logins fit, so the cost was one question. Evidence: docs/history/backlog/2026-12-11-external-identifiers-taken-from-prose-unverified.md
- A validator that compares plan keys with the tracker at readiness: rejected. It is new machinery on a single witness, and plan readiness has no tracker access. Evidence: scripts/plan_readiness.py
- Remove the key from the plan filename (the remove arm): rejected. The plan-key sentence keeps the key as traceability, and the check is cheaper than losing it. Evidence: agents/skills/plans/SKILL.md
- Fold the arm into the premise-probe plan from the earlier entry: rejected. That entry covers files and runners on two other surfaces, and an edit there would break its plan scope. Evidence: docs/history/prompts/plan/2026-12-10-plan-premise-probes-and-rule-deviation.md

Standing pre-authorization: accept all recommended options and suggestions throughout this entry's plan authoring without asking. Exception: an ask condition of the root-cause skill (A1 to A5) is never accepted by default.
