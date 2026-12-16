---
asked: 2026-12-15
for:
  - docs/history/backlog/2026-12-07-rtk-pretooluse-rewrite-voids-auto-mode-review.md
answer: "1 (Turn the hook off)"
---

# Question: Should the command rewrite hook in your personal Claude settings stay on while auto mode reviews each command?

## Words used

- Hook: a small program that Claude Code runs before a command. This one changes the command.
- Rewrite hook: the hook set in your personal settings file. It adds the word rtk in front of commands such as git and grep.
- rtk: a tool that shortens command output to save tokens.
- Auto mode: the mode where a checker approves or refuses each command without asking you.
- Checker: the part of auto mode that reads a command and says allow or refuse.
- Re-issue: send the same rewritten command a second time, so the checker reads the changed text.
- Permission rule: a line in the settings file that allows a kind of command without a check.
- A3: the root-cause rule that says to ask you before a fix changes a file outside this repository that other projects share.
- agents/skills/maintenance/claude.md:64: line 64 of the Claude maintenance overlay, which says to re-issue a rewritten call once.
- git status: a command that lists changed files.
- ~/.claude/settings.json: your personal Claude Code settings file.
- ~/.claude/settings.json:84: line 84 of that file, which holds the hook command.

## Options

Recommended: Turn the rewrite hook off and call rtk by hand when you want shorter output.
Why: it removes the repeated refused turns and weakens no check, and the cost is only the automatic token saving.

1. Turn the rewrite hook off in your personal settings file. Run rtk by hand when you want it. Cost: you lose the automatic token saving on every command.
2. Keep the hook as it is. Sessions in this repository re-issue each new command once, as the maintenance overlay says. Cost: one extra turn per new command shape. It was at least eight turns in one session today.
3. Keep the hook and add a permission rule that allows commands starting with rtk. Cost and risk: rtk can wrap any command, so the rule lets wrapped commands run without a check. That weakens a security control, and only you can choose to do it.

## What happened

The rewrite hook sits in your personal settings file, `~/.claude/settings.json`, as the command `rtk hook claude` for every Bash call. Auto mode reads the original command first. The hook then changes it, and the checker returns no verdict, because the text it reviewed is no longer the text that would run. It tells the session to send the rewritten text again, and that second send passes.

The backlog row `docs/history/backlog/2026-12-07-rtk-pretooluse-rewrite-voids-auto-mode-review.md` has the record. It was first seen on 2026-12-07. The session digest for 2026-12-14 lists 59 refusals in seven sessions in one day. In this session today I hit it at least eight times on git, grep, ls, sed and shasum commands. Writing the rtk word by hand in a command did not help, because the hook still rewrote the other commands inside it.

## Why it matters

Each refusal costs one turn. Seven sessions paid it 59 times in one day. A session that runs many commands pays it for each new command shape. The cost grows with the amount of unattended work.

## What I tried

I ran the cause pass of the root-cause skill.

- History: the repository added one fix. The Claude maintenance overlay (`agents/skills/maintenance/claude.md:64`) says to re-issue the rewritten call once. It lowers the cost of one refusal to one turn. It does not remove the refusals.
- Why table. Observed: the hook is on disk with the Bash matcher (`~/.claude/settings.json:84`). Observed: the refusal text says a hook changed the input after the checker read it. Inferred: the order is the cause, because the rewrite runs after the checker. I did not find a setting that moves the rewrite before the checker.
- Branch checked and dropped: "the commands are unsafe". The checker states that it is not a judgment of safety, and the same text passes on the second send.
- Self-made check: partly. You chose the hook, and the repository cannot change it.
- Options and the lean test. Every option changes a file outside this repository, and the file affects every project you open. That is ask condition A3. No repository change can remove the cause. The only change inside the repository is the overlay sentence that already exists.
- Backward check: Option 1 would have prevented every witnessed refusal. Option 3 would have too, with the security cost above. Option 2 prevents none and keeps the cost at one turn each.

## Examples

- Option 1, before: `git status` becomes `rtk git status`, the checker gives no verdict, and the session sends the command again. After: the command runs once with its full output.
- Option 2, before and after: unchanged. The next new command shape refuses once and passes on the second send.
- Option 3, before: the refusal appears. After: every command that starts with rtk runs with no check, including `rtk proxy` with any wrapped command.
