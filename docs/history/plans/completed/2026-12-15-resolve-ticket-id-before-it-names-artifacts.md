# Plan: Check a ticket key against its summary before it names a plan

Backlog origin: docs/history/backlog/2026-12-11-external-identifiers-taken-from-prose-unverified.md (deleted at archive; see Backlog disposition)
Driving force: code-quality
Surface: agents/skills/plans/SKILL.md
Fix level: mechanism
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: lean
Cause evidence: agents/skills/plans/SKILL.md:44, agents/skills/plans/SKILL.md:49, agents/skills/jira-workflow/SKILL.md:87
Lean claim: no machinery; harness non-test lines <= 0
Plan review record: .ai-playbook/reviews/2026-12-15-plan-review-resolve-ticket-id-before-it-names-artifacts-r*.md
Execution budget: 1h total, largest task 0.5h
Executed: yes (e135d756c)

## Terms

- Ticket key: the id of a work item in the issue tracker, for example `PROJ-1234` (a neutral placeholder).
- Ticket summary: the title of that work item, as the tracker returns it.
- Tracker: the issue tracking system that owns the ticket.
- Key line: the `Save plans to` line in `agents/skills/plans/SKILL.md`. It is where a story key first enters a plan filename.
- Unverified: a key whose summary could not be read from the tracker.
- Witness: a recorded run where the failure happened.

## Why

A wrong ticket key sat in branch names, commit subjects, and pull request text until the operator noticed. The plans skill tells a plan to use a key in its filename and title and never says to check it. Every later artifact copies the first wrong key. The operator chose to add the check (answer "option 1 is fine" in `docs/history/questions/answered/2026-12-13-resolve-ticket-id-before-it-names-artifacts.md`).

## Gist & Examples

TLDR: Add one check clause to the plans skill so a ticket key is compared with its summary before it names a plan, to reduce wrong-key copies (code-quality).

Before: A request names the billing ticket for a search change. The plan takes the key, names its file with it, and later branches and commits copy it.
After: The author reads the ticket summary through the existing `jira-workflow` fetch. The summary says billing, the work is search, so the author asks before naming the plan.
Edge cases: A matching summary changes nothing. After one failed or impossible fetch (a tracker error, or no cloud ID available), the plan goes on: the key is marked unverified on the header ticket reference line, and the author adds that line when the plan has none. A request that gives the filename directly gets the same check when the filename carries a key. A date-prefix plan with no key gets no check.

## Outcome

Gate delta: adds one check clause with two conditions (ask on a mismatch, which pauses naming, and mark unverified when the fetch fails) to one existing sentence; adds no step, field, gate, script, or record; removes nothing. The ask condition is priced by the origin witness, a completed run where a wrong key reached branch names, commit subjects, and pull request text.

The aim: a ticket key is confirmed against its summary before it names a plan.

- A key that does not match the planned work is caught before any file, branch, or commit carries it.
- An unreachable tracker leaves a visible "unverified" mark on the plan header, so a reader knows the key was not checked.
- The skill grows by one clause and no new line.

## Assumptions

- The origin row's candidate fix (a "resolve identifiers" step in the plan and stack skills, and a reviewer-login map in repo facts) is narrowed to the one arm the operator chose. The prompt entry rejected the other arms with evidence, and the operator's answer matches the entry's wording. Basis: `a86b6a204` (the prompt entry that commit consumed) and the answered question file.
- The row says `worth: later` with one witness, and the prompt entry allows deferral until a second witness. The operator's answer overrides that deferral. Basis: the answer field of the question file.
- The prompt entry names "line 47". At base tip `4bbb934b1` the sentences are at line 44 (the Key line) and line 49 (the RFC phase key sentence). The clause goes on line 44. Simpler-design comparison: line 49 only chooses between keys, so a clause there misses a story key that comes straight from the request. Line 44 is where every key enters a plan, so one clause covers both. Basis: `git grep -n 'STORY-KEY\|phase task key' agents/skills/plans/SKILL.md`.
- The `jira-workflow` skill stays in this repository and its Step 2 already returns the ticket summary. The clause names the skill and does not restate its steps. Basis: `agents/skills/jira-workflow/SKILL.md:87-92`.
- No other skill tells a plan to compare a key with its summary. Basis: a `git grep` over `agents/skills` at base tip, probed during authoring, found only unrelated matches.
- `agents/skills/plans/SKILL.md` is 17911 bytes against a cap of 25247 in `scripts/skill_text_budget_caps.json`, so one clause fits with no cap edit. The file has one copy: `git ls-files` lists no twin.
- No README or doc change is needed: no skill name, path, or usage changes.
- Admission fields for the new duty sentence. Witness: one run in a consumer project on 2026-12-11, in the origin row. Expected catch frequency: each plan that names a ticket key from prose. False-positive cost: one tracker read per such plan. Review date: 2027-03-11.

Decision points requiring a grill: none remain.

## Evaluation Criteria

**Quality dimensions:**
- Correctness: the clause says what to compare, when to ask, and where the unverified mark goes, and does not conflict with the RFC phase key sentence.
- Size: no new line in the skill and no cap edit.
- Reuse: the clause points at `jira-workflow` and does not copy its steps.

**Done when:**
- `agents/skills/plans/SKILL.md` carries the clause on the Key line, and `git diff --numstat` shows net added lines of zero or less for that file.
- A walk of five inputs (match, mismatch, unreachable tracker with no reference line, filename carrying a key, date prefix with no key) against the edited text gives proceed, ask, mark-and-add-line, check, and no-check in that order.
- The em dash scan and the public hygiene scan pass.

**Ship when:**
- none.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/plans/SKILL.md` (Task 1)

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is causally related to this plan: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plan-stack/SKILL.md` and `agents/skills/execute-plan-stack/SKILL.md`: the origin row's second surface. The operator chose the plans skill only.
- `agents/skills/github-pr-workflow/SKILL.md`: the reviewer-name arm is rejected in the prompt entry.
- `agents/skills/jira-workflow/SKILL.md`: the fetch step is reused as is.
- A reviewer-to-login map in repo facts, and any validator script: rejected in the prompt entry.

## Validation Commands

```bash
git diff --check HEAD -- agents/skills/plans/SKILL.md
git diff --numstat HEAD -- agents/skills/plans/SKILL.md
wc -c agents/skills/plans/SKILL.md
bash scripts/check-no-em-dash.sh touched
```

### Task 1: Add the key check clause to the Key line

Context surface: the plan's Terms and this task; referenced, never restated.

Files:
- `agents/skills/plans/SKILL.md`

- [x] Read the Key line (line 44), the RFC phase key sentence (line 49), and Step 2 of `agents/skills/jira-workflow/SKILL.md` at the base branch tip; run `git grep` to confirm no other skill already tells a plan to compare a key with its summary. [class: REPOSITORY_TEST]
- [x] Edit the Key line only: add one clause saying that, before a ticket key names the plan file or title, the author compares the ticket summary (read through the `jira-workflow` ticket fetch) with the planned work, asks the operator on a mismatch, and, after one failed or impossible fetch (a tracker error, or no cloud ID available; at most one retry offer), marks the key unverified on the header ticket reference line and goes on, adding that line when the plan has none. Keep the edit inside the existing line: add no step, field, gate, script, or record. Shorten a phrase on the same line if the line grows. [class: IMPLEMENTATION_REQUIRED]
- [x] Walk five inputs against the edited text and record each outcome in the execution notes: a key whose summary matches the work (proceed), a key whose summary names other work (ask before naming), an unreachable tracker on a plan with no ticket reference line (key marked unverified and the line added), a request that supplies a filename carrying a key (check runs), and a date-prefix plan with no key (no check). Reword if any walk gives a different outcome. [class: REPOSITORY_TEST]
- [x] Run the Validation Commands: net added lines for the file are zero or less, the file stays under its cap in `scripts/skill_text_budget_caps.json`, and the em dash scan passes; then run the public hygiene scan (`public_hygiene_scan_script` in user facts) and require exit 0. [class: REPOSITORY_TEST]
- [x] Commit: `skills: check a ticket key against its summary before it names a plan` [class: IMPLEMENTATION_REQUIRED]

## Execution notes

- Run inline in one worktree (`exec/resolve-ticket-key-check`). No sub-agents or review panel were launched for this one-task plan.
- Walk: a matching summary proceeds; a mismatch asks before naming; an unreachable tracker on a plan with no reference line marks the key unverified and adds the line; a filename carrying a key is checked because the key names the file; a date-prefix plan with no key is not checked.
- Checks: `git diff --check` clean; numstat `1 1` (net zero added lines); 18253 bytes against the 25247 cap; zero added em dashes (counted by script, because the em dash script could not create its temp file under the sandbox); public hygiene scan exit 0.
- Sentence-length check flags lines 61 and 66, as on the base. The new clause adds no flagged sentence.

## Backlog disposition

- Promoted: the ticket key check on the plan naming line (this plan).
- Rejected: the reviewer login map and the "resolve identifiers" step for the plan-stack and execute-plan-stack skills. The prompt entry that carried this ruling was consumed by commit `a86b6a204`. The ruling is in the answered question file and in the Assumptions section above.
- The origin row was deleted in the commit that archived this plan. Its text is in the git history before that commit.
