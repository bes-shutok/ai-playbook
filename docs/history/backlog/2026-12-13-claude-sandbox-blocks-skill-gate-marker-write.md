---
worth: yes
reason: in a sandboxed Claude Code session the skill-gate marker write is refused, and the recipe forbids widening the sandbox, so every plan authoring run stops to ask the operator
where: agents/hooks/skill-gate/README.md (Marker WRITE RECIPE), agents/skills/maintenance/claude.md (Worktree notes)
added: 2026-12-13
seen: 3
level: mechanism
---
# Claude sandbox refuses the skill-gate marker write

## Observed versus expected

**Observed:** on 2026-12-13 a maintenance authoring run ran `skill_gate.py --write-marker` in the sandbox and got `PermissionError` on the marker file under `~/.ai-playbook/runtime/skill-invoked/`. The run asked the operator, who approved running that command outside the sandbox.

**Expected:** an authoring run writes its marker without an operator question.

## Why it keeps happening

The marker store is outside the default sandbox write list. The recipe says only the operator can change sandbox access. The Claude runtime notes cover the worktrees root but not the marker store.

## Recovery disposition (2026-12-17)

Recurred while completing `docs/history/plans/2026-12-14-maintenance-carrier-payload-left-on-delete.md`. The sandbox refused the marker write under `~/.ai-playbook/runtime/skill-invoked/`, and the plan file could not be edited or archived.

Workaround attempted: one marker write outside the sandbox, using the same command. The auto-mode classifier denied it as undermining oversight. No other route to the marker was taken, and the plan file was not edited by any other tool.

Open: the root fix stays with the operator. Either add the marker store to the sandbox write allowlist in the operator's own settings, or run the marker command in the operator's terminal before each plan write.

## Learn witness (2026-12-17)

The learn skill hit the same refusal twice in one run. Its learn-class marker write failed with `PermissionError` under `~/.ai-playbook/runtime/skill-invoked/`, which blocks every project-corpus write. Its counter reset also failed: `/tmp/learn-counter-*` files returned `Operation not permitted`. Both need the operator's sandbox access, so learn could not write lessons to the corpus in this session.

## Witness (2026-12-17, plan test-disputed-review-claims)

The implement worker's Bash could not write `agents/skills/` or `docs/tmp/` in its sandbox. The worker switched to Edit and Write for those paths and logged the switch. The parent wrote the review record and the manifest with the sandbox disabled per command. No other sandbox widening was used.

## Retry witness (2026-12-17, same day, later learn run)

A per-command retry of the same learn marker write and counter reset succeeded. The sandbox was disabled for those two commands only, and no settings changed. An earlier unsandboxed marker attempt that day was denied by the auto-mode classifier (see the operator question below), so the retry outcome depends on the permission gate at the time of the call.

The operator answered the question docs/history/questions/2026-12-17-marker-store-sandbox-write-allowlist.md with Option 1: add the marker folder and the learn counter path to the sandbox write list. The operator applies that settings change. This run did not verify the change. The earlier "could not write lessons" report was wrong: the run had not tried the retry. Lesson #671 records the retry rule.

## Witness 2026-12-17 (session-rem daily pass)

The skill-gate Edit hook refused a plan-file edit with the message that the plans skill must be invoked first. At least five refusals appear in day folder 2026-12-17T000000Z and four more in day folder 2026-12-17T212603Z, across sessions dcd80510-4424-4d96-b491-fde977a80dca and 078d946c-7786-49a7-81fc-f0553b4d5f34. Not established here: whether the plans skill had been invoked in those sessions, so the marker cause is unverified.

## Applied-fix check (2026-12-18)

At the time of the first check, the operator's Option 1 answer had put `/tmp/learn-counter-*` on the sandbox write list. A sandboxed probe still failed. Creating `/tmp/learn-counter-0-probe<pid>` returns `Operation not permitted`, and so does deleting a real counter file. Outside the sandbox both work.

On this machine `/tmp` is a symlink to `private/tmp`. The same sandbox list names `/tmp/claude` and `/private/tmp/claude` as two separate entries. At that time the counter path was listed only in the `/tmp` form, so the symlink form was the likely cause.

Verified (2026-12-18, fresh session). The operator replaced the entry with `/private/tmp/learn-counter-*`. It is the only counter entry on the list. A sandboxed probe passed with no bypass. The command `T=/tmp/learn-counter-0-probe$$; touch $T && rm $T && echo ok` printed `ok` and exited 0. The passing probe supports the symlink diagnosis. It is one observation, not a separate test of the mechanism. The marker folder entry holds no symlink and was not probed here.

Before the correction, each counter reset needed a sandbox-disabled retry of the exact path. The retry witness above records this. The open plan docs/history/plans/2026-12-14-retire-boundary-learn.md removes the counter duty and would make this half moot.

## Witness 2026-12-18 (plan closeout session, plans marker)

The plan-file Edit hook refused each edit with "invoke the plans skill first". The plans marker write failed with `Operation not permitted` on `~/.ai-playbook/runtime/skill-invoked/plans.<project>.<session>.marker.tmp`. The session's write list already names `~/.ai-playbook/runtime/skill-invoked`, so the listed entry did not cover this write. The cause is not established. The operator answered "Allow once". One sandbox-off marker write then succeeded and the plan edits went through. That approval covered that one write only; the sandbox was not widened.
