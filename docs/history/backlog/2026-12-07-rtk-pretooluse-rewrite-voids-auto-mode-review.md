---
worth: yes
reason: the user-level rtk PreToolUse hook (matcher Bash) rewrites Bash inputs after the Claude Code auto-mode classifier reviewed the original call, so the classifier abstains on the rewritten input and the session must re-issue each novel command, one refused turn per command shape, recurring across consecutive daily windows
where: user-level hook configuration outside this repository (the PreToolUse Bash hook in ~/.claude/settings.json) interacting with the Claude Code auto-mode permission flow
added: 2026-12-07
seen: 3
level: cause
---
# rtk PreToolUse rewrite lands after auto-mode classification and voids the review

## Observed versus expected

Observed: the hook registration (rtk hook claude, matcher Bash, ~/.claude/settings.json) is on disk, verified 2026-12-07. The digest friction signals for claude-code session d06e50b4 carry the same refusal class in two consecutive windows (the 2026-12-06 resume-pass note, then five entries in the 2026-12-07T020102Z day folder): each refuses a distinct Bash call, stating that the server-side auto-mode classifier gave no verdict because a hook changed the call's input after the review, and the hook-produced input wraps the command in rtk. The session completed its investigation and landed 445d2ae8c, so the cost is bounded to re-issue turns, not lost work.

Inferred (this pass): the ordering. The rewrite lands after the classification step, so the reviewed input no longer describes what would run; the run's later progress shows the wrapper form itself can be approved on a fresh review.

Expected: the classification covers the input the hook produces (the rewrite runs before classification, or the wrapper form is reviewed once instead of being refused), so a reviewed call survives its own hook. While the ordering stands, every Claude-runtime session working in this repository pays a refused turn per distinct Bash command, and the refusal text directs the session to stop retrying after a second denial, which can strand foreign-runtime runs mid-task.

Not the same: the PreToolUse Write|Edit guard hook silent-failure row (2026-12-06) covers a hook that fails to run at all; here the hook runs and its output is the problem.

## Witness 2026-12-11 (third window)

A Claude-runtime documentation session in another repository hit the same refusal three times in one day: twice on commands run with the sandbox disabled (a docs-branch sync retry and a `git worktree add`), once on a plain read-only pipeline. Each time the hook had prefixed `rtk` to `git` and `grep`, and the identical re-issue passed. Cost: one extra turn per command shape, and on unsandboxed commands the abstention lands on exactly the calls that most need review. Seen in three separate daily windows now, so this is a standing cost, not noise.

## Witness 2026-12-13 (fourth window)

One Claude-runtime maintenance run in this repository had the same refusal at least three times. Each cost one re-issue turn, and each identical re-issue passed.
