---
worth: yes
reason: corpus rows teach landing mechanics that e7abdec40 deliberately deleted; witnessed live by a same-day landing whose claim subject was a payload-commit subject
where: docs/maintenance/development_lessons.md
added: 2026-11-23
---
# Backlog: development_lessons.md landing-mechanics rows still teach the land_squash.sh contract the 2026-11-22 simplification deleted

## Observed versus expected

- **Skill/step:** `docs/maintenance/development_lessons.md` rows #14, #34, #50, #54, #61, #99, #264, #378, #500 (operative rules and triggers citing `scripts/land_squash.sh` mechanics)

**Observed:** commit `e7abdec40` (2026-11-22, "simplify: replace coordination machinery with a no-shared-files model") reduced `scripts/land_squash.sh` from 1572 to 111 lines with a review panel pass and did not touch `docs/maintenance/development_lessons.md` (empty path stat at `e7abdec40`). The current contract is `land <task-branch> --test-cmd <cmd> [--primary <path>] [--base main]` (`scripts/land_squash.sh` usage line): no `--message`, no `--expected-tip`, no `probe` or `land-worktree` subcommands, no landing-claim grammar check, no reverse-squash or archive-egress gate modules. Nine lessons still direct future action at the removed surfaces: #14 (`land-worktree` lock-pairing reference), #34 (`--expected-tip` contract split), #50 ("read the guard constant" for the landing-claim grammar), #54 (land vs `land-worktree` opposite contracts), #61 (`land-worktree` landing runs from the ad-hoc worktree), #99 (gate enumeration naming `reverse_squash_guard.py check-landing` and the archive-egress leg), #264 (full stale invocation `land-worktree --branch <source> --expected-tip <sha> --message <text>`), #378 (`probe` before the lock, `land-worktree` under it, `--message` composed before acquisition, commit-tree/CAS repair), #500 (`land-worktree --message` trigger, pre-compose grammar warning, See-also citing "the landing grammar check in scripts/land_squash.sh").

**Expected:** every lesson rule that directs an agent at `scripts/land_squash.sh` names flags, subcommands, and gates that exist at the current script tip; corpus rows whose subject mechanism a landed simplification removed are amended, reframed as history, or dispositioned in the same stream that landed the removal, or the residual is left on a tracked landing path.

**Witnessed cost:** an agent following #264's rule today hits `usage_error: unknown argument` (the current usage accepts only `--test-cmd`, `--primary`, `--base`), and #50's rule directs reading a guard constant that no longer exists on disk. The new mechanic is undocumented in the corpus: with no `--message`, the squash composes the landing commit's subject from the branch tip commit, so a payload-commit subject becomes the landing claim; two same-day landings carried payload subjects (`fd4340dd5`, a `learn:` subject; `c8d1b611c`, a `riders:` subject) while a third same-day landing shows the surviving practice, a tip commit authored with the intended landing-claim subject (`81be2dce3`, `plans:` prefixed).

2026-11-26 witness (self-heal recovery landing, same surface): a second current-contract mechanic the corpus does not document - `land` composes from COMMITTED branch bytes and refuses a worktree carrying uncommitted changes (`land_squash: stopped: worktree has uncommitted changes; branch kept for the operator`), while the carried corpus/memory belief that uncommitted working-tree edits ride the squash describes the REMOVED `land-worktree` closeout, not `land`. The recovery committed on the landing branch first and the identical invocation passed. Ride this row's authorized amendment stream: the amended landing rows should name the committed-bytes contract alongside the tip-subject composition mechanic.

2026-11-30 witness (plan-authoring run, same surface): a third current-contract mechanic - a stopped `land` (two rebase-conflict attempts) leaves the branch consolidated into a single squash commit, so a drift rebase replays one commit whose tip subject is the last fold's, not the landing's; the run amended the tip message to the landing subject before the fresh attempt. The authorized surviving-practice write-down landed as development_lessons.md #574, carrying this consolidation residue and the delete-vs-modify drift class as its new mechanism details.

## Root area

Corpus-vs-disk drift after a machinery simplification: the simplification's own panel fixed stale citations in skills (no `land-worktree` references remain under `agents/skills/`) but skipped the lessons corpus. Related same-surface row, not a member: `docs/history/backlog/2026-11-20-land-worktree-lock-ownership-undocumented.md` names the removed subcommand and rides this group's archaeology.

## Operator decision (recorded 2026-11-23)

The recurrence route (commit db81a8026) carried this item to
`docs/history/questions/2026-11-23-lessons-corpus-drift-remediation.md`, and the operator answered:
"Row fixes now, redesign later (Recommended): amend the nine rows now." The per-row amendment arm is
authorized, including writing the surviving tip-subject practice down once; the corpus-wide drift
policy and the successor landing-claim composition redesign stay deferred ("redesign later"). The
dispatch artifacts (this row and its entry) were deleted by the decline commit while the question
remained open; the 2026-11-24 session-patterns harvest restored them so the answered authorization
is dispatchable again (class record:
`docs/history/backlog/2026-11-24-answered-question-dispatch-restoration.md`). The re-emitted entry
routes exec-lane per the narrowed scope
(`docs/history/prompts/exec/2026-11-24-lessons-corpus-drift-nine-row-amendment.md`).
