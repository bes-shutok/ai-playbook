## land-squash-message-from-newest-subject

Added: 2026-12-18

Terms:

- Squash message: the one commit message that `scripts/land_squash.sh` writes when it squashes a multi-commit branch.
- Newest subject: the subject of the last commit on the branch. `git log` lists it first.
- Archive commit: the commit that moves a finished plan into `completed/`.

Work-type verdict: plan-worthy. The landing script is a guard-bearing path. It holds the merge landing lock and runs the tests. The remedy also has a design choice, so it needs a plan.

Origins:

- `docs/history/backlog/2026-12-18-land-squash-message-from-newest-subject.md`

Roster note: single-origin group. Two sibling rows on the same script have other mechanisms, so they keep their own items. They are `docs/history/backlog/2026-12-18-land-squash-retry-loses-race-with-main-during-tests.md` (the retry race) and `docs/history/backlog/2026-12-14-done-landing-test-cmd-lacks-test-venv.md` (the test environment). The witness is commit `9a011e300` on main. Its subject names the archive move, not the code change in the same landing.

Cause check:

1. Seen: 4 on `scripts/land_squash.sh` (the `cause_check.py seen` count, origin row excluded). Most matches cite the script and do not repeat this defect. T1 is treated as yes under the rule the sibling plan-restatement entry applies.
2. Why chain: the symptom is that the landed commit carries the archive commit's subject. The mechanism is in `prepare`. It takes the message from `git log --format=%s`, and `awk` prints the first non-`wip:` line. That line is the newest commit, because `git log` lists newest first. The 2026-12-08 commit `43f77c3cb` rewrote that expression. Before it, a non-`wip:` newest commit set the message from its full body. After it, the message is the first non-`wip:` subject. In both versions the newest commit decides the message, so the defect predates that commit.
3. Level: cause. The message rule picks one commit. No step checks that the chosen commit describes the whole change.
4. Self-made: yes. The script chose the rule. The archive convention puts the plan move in the newest commit, which makes that commit the least informative one.
5. Delete option: stop naming the squash commit. Rejected below, because `main` shows only that subject for the landing.

Triggers: T1 yes (the count in point 1). T2 no: the lean fix adds no gate and no state field. T3 no: the fix sits inside the existing `prepare` expression. T4 no: one script file changes, plus its test.

Resolution: lean

Cause evidence: `scripts/land_squash.sh` (the `prepare` message expression) and `docs/history/backlog/2026-12-18-land-squash-message-from-newest-subject.md` (the witness is `9a011e300`).

Lean claim: no added gate or state. The `prepare` message expression changes in place. The claim is not yet measured. The plan's first task measures the net non-test line change before certification. See `docs/history/prompts/plan/2026-12-14-lean-claim-unmeasured-before-certification.md`.

Prompt: author a plan with one task. The task changes the message expression in `prepare` in `scripts/land_squash.sh`. The subject is the oldest non-`wip:` subject on the branch. The first change the branch made sets it. The body lists every other non-`wip:` subject, newest first, one per line. When every subject is `wip:`, keep the current fallback to the branch-name subject. Add one test case to the existing landing test module. A two-commit branch whose newest commit is an archive move must land with the change commit's subject. Probe before the plan states a fact. Confirm the `prepare` expression at the base tip with `git show`. Confirm the subject of `9a011e300` with `git log -1 --format=%s`.

Rules for the wording:

- Change only the message expression and add the one test case.
- Do not change the retry, the lock, or the test command.
- Add no gate that refuses a landing.
- Keep the all-`wip:` fallback byte-identical.

Rejected alternatives:
- Refuse the landing when the branch has more than one non-`wip:` subject. Rejected: it blocks landings whose message is correct. This is an added gate, so the machinery admission fields would apply, and no incident beyond this one supports them. Evidence: docs/history/backlog/2026-12-18-land-squash-message-from-newest-subject.md
- Keep the plan move out of the archive commit, so the newest commit is the change. Rejected: it changes the archive convention for every plan, not one script. Evidence: docs/history/plans/completed/2026-12-17-ad-hoc-landing-panel-gate-unreachable-in-session.md
- Keep the message and rely on review. Rejected: the script sets the message, and review does not read the squash message. Evidence: scripts/land_squash.sh
- Keep the newest-commit rule because it predates `43f77c3cb`. Rejected: the rule is the defect, so keeping it keeps the title wrong. Evidence: commit 43f77c3cb
