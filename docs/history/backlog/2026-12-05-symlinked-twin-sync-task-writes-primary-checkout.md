---
worth: yes
reason: the same sanctioned write was misread as stray dirt three times, and the landing helper refuses a dirty primary while the copy stands
where: agents/skills/plans/SKILL.md
added: 2026-12-05
seen: 41
level: cause
plan: docs/history/plans/2026-12-05-symlinked-twin-sync-task-writes-primary-checkout.md
---
# A plan's runtime twin sync task writes into the primary checkout when the twin is a symlink

## Observed versus expected

Expected: a plan task that syncs a skill's runtime twin changes only the
twin, and the primary checkout stays clean until the landing. Observed: on
2026-12-05 the primary checkout showed `agents/skills/root-cause/SKILL.md`
as modified, with no commit and no note beside it. The operator read it as
a skill change left uncommitted.

The bytes were equal to commit `bdc8b9cbb` on the run branch
`exec/operator-question-frequency-standing-defaults-t1`. That commit holds
Task 2 of the plan
`docs/history/plans/2026-12-04-operator-question-frequency-standing-defaults.md`.
Task 3 then applied the "runtime twin" bytes to
`~/.agents/skills/root-cause/SKILL.md`. On this host `~/.agents/skills` is a
symlink to the primary checkout's `agents/skills` directory, so the write
landed in the primary working tree. The run parked at the quota wall with
phase 3 pending, and the dirt then stood with no owner visible on disk.

The same class of write was restored to `HEAD` twice on 2026-11-25 and once
more on 2026-12-05 by sessions that read it as stray dirt. Lesson 530
records the first two. The landing helper refuses a dirty primary, so the
run must reconcile the copy before it can land.

Source: interactive session 2026-12-05, operator ask "analy and fix why
skill change is uncomitted". Capture hygiene: scan-public-hygiene --files
pass.

## Why it keeps happening

Symptom: the primary checkout carries an uncommitted skill change that no
commit explains. Mechanism: the twin path resolves through a symlink into
the primary checkout, and the sync task writes through it. Cause: the plan
task calls the twin "outside the repo" without resolving its real path.
The layout document already records the symlink
(`projects/.ai-playbook/agent-runtime-layout.md`). The execute-plan text
then classifies the dirt after the fact, so the write keeps happening and
every reader must derive its owner again.

## Cause check

1. **Seen:** 41 for `agents/skills/plans/SKILL.md`, computed with
   `scripts/cause_check.py seen`. Trigger T1 fires.
2. **Level:** cause. The fix removes the write that produces the dirt.
3. **Why chain:** the plan task carries an unverified premise (observed:
   plan lines 93 and 152 say "outside the repo"). The premise is false on a
   symlinked host (observed: `ls -la ~/.agents/skills`). The execute-plan
   text adjudicates the result instead of preventing it (observed:
   `agents/skills/execute-plan/worktree-first.md` step 4 and
   `agents/skills/execute-plan/implementation-loop.md` step 3).
4. **Self-made:** yes. The harness's own sanctioned twin sync built the
   dirt, and each adjudication rule added text about the dirt rather than
   removing its source.
5. **Delete option:** with no pre-landing write, a symlinked twin gets the
   bytes from the landing itself, so nothing breaks. A host where the twin
   is a real copy keeps the write.

## Candidate directions

Suggested fix, lean: a plan's runtime twin sync task resolves the twin's
real path first. When the path lies inside the primary checkout, the task
writes nothing before the landing. The landing carries the bytes, and the
task verifies the twin with `cmp` after the landing. The same change
retires the two after-the-fact classification sentences named in the why
chain, because no copy is left to classify.

Rejected direction: keep the write and add a marker that names the owning
run. It adds machinery and leaves the landing refusal in place.

Not fixed now: the fix edits duty sentences in two tracked skill surfaces,
so it needs a plan and a review panel. It is not related to the in-flight
plan that produced the dirt.
