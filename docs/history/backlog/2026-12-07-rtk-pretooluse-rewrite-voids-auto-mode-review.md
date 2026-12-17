---
worth: yes
reason: the user-level rtk PreToolUse hook (matcher Bash) rewrites Bash inputs after the Claude Code auto-mode classifier reviewed the original call, so the classifier abstains on the rewritten input and the session must re-issue each novel command, one refused turn per command shape, recurring across consecutive daily windows
where: user-level hook configuration outside this repository (the PreToolUse Bash hook in ~/.claude/settings.json) interacting with the Claude Code auto-mode permission flow
added: 2026-12-07
seen: 8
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

## Witness 2026-12-14 (fifth window)

The session-rem digest for the window 2026-12-13T19:56Z to 2026-12-14T19:56Z (day folder `2026-12-14T195614Z`) lists 59 new refusals of this class in seven Claude-runtime sessions, not counting 45e5a955-fcbe-427e-a221-0c627c3862e7 (two, already counted in the fourth window). Per session: 5efcfe06-26af-4ba7-91a0-63326b49b99c 16, 5d9fe4fa-ee8d-4b5f-8e97-ba1261193f98 14, 07b5f36c-762b-4fed-b18a-efc4789b6a91 9, 224403b4-df1f-4aae-b5c4-f11620ad45cf 7, d7fe3077-ab7d-4461-b469-6c11b573dfea 7, plus two sessions in another repository with 5 and 1. Observed: the quoted hook output carries an `rtk` prefix on `git`, `grep`, `ls` or `wc`, and many are commands run with the sandbox disabled (worktree add, commit, worktree remove, landing). Inferred: the count rose from 22 to 59 because the window held more worktree and landing work, which is exactly where the abstention lands. The windows overlap session spans, so the counts are per window listing, not per day.

## Witness 2026-12-13 (fourth window)

One Claude-runtime maintenance run in this repository had the same refusal at least three times. Each cost one re-issue turn, and each identical re-issue passed.

The session-rem digest for the same window (day folder `2026-12-13T131634Z`) adds the count: the window 2026-12-12T13:16Z to 2026-12-13T13:16Z lists 22 refusals of this class in three Claude-runtime sessions: 16 in claude-code 06a0fb96-53e5-48c9-bcd3-d2d3c8e07428 (another repository), 4 in a3e40720-1685-4fd0-8dc6-047bfad609ef and 2 in 45e5a955-fcbe-427e-a221-0c627c3862e7 (both ai-playbook). Observed: each refusal quotes the hook output with an `rtk` prefix on `git`, `gh` or `grep`, and several are calls run with the sandbox disabled (branch rename, `gh pr list`, commit in another repository). The refusal text tells the session to re-issue the identical call. Inferred: the cost grew from three refusals in a day to 22 because long multi-repo sessions run many distinct command shapes. Seen in four separate daily windows.

## Witness 2026-12-15 (sixth window)

One Claude-runtime session in this repository (plan authoring, then learn) hit the refusal at least eight times in one day, on `git`, `grep`, `ls`, `sed` and `shasum` pipelines, with the sandbox on and off. Each time the hook had prefixed `rtk` to part of the command and the identical re-issue passed, as the Claude overlay sanctions. Writing `rtk git ...` by hand avoided one rewrite, but the hook still rewrote the `ls` and `grep` inside the same command, so a hand-written prefix does not remove the cost. Cost: about eight extra turns, one per command shape.

## Operator decision 2026-12-16

Question `docs/history/questions/2026-12-15-command-rewrite-hook-voids-auto-mode-review.md` was answered with option 1: turn the rewrite hook off in the personal settings file and run rtk by hand when wanted. The repository holds no fix for this row. The change is the operator's own edit of `~/.claude/settings.json` (the hook entry `rtk hook claude`, matcher Bash). Close this row after the operator confirms the hook is off. The overlay re-issue rule at `agents/skills/maintenance/claude.md:64` stays until then.

## Witness 2026-12-17 (session-rem daily pass)

The classifier gave no verdict on a Bash call after a hook changed its input in at least 17 tool calls in the day folder 2026-12-17T000000Z (window 2026-12-16T16:44:18+00:00 to 2026-12-17T00:00:00+00:00) and more in day folder 2026-12-17T212603Z. Source: the friction signals in those folders' digest.md; no transcript text is quoted here.

## Witness (2026-12-18, interactive exec, Bash call)

The auto-mode classifier returned no verdict for a Bash call. Its error text said a hook had rewritten the input to `rtk read agents/skills/maintenance/claude.md` and asked the session to re-issue that exact rewritten command once. The session did not re-issue it. It read the file with the Read tool instead. The maintenance overlay in that repository names the same re-issue as the sanctioned route, so the two instructions conflict. The row's own remedy is unchanged.
