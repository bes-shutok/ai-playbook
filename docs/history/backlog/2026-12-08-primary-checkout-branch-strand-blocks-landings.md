---
worth: yes
reason: an agent session executed the runtime-scripts manifest repair plan, then checked out two fix branches and committed twice in the primary checkout and left it stranded off main, silently blocking a peer landing and four scheduler state writes; the same checkout-and-commit-in-primary shape recurred the next morning across three work branches
where: scripts/land_squash.sh
added: 2026-12-08
seen: 21
level: cause
plan: docs/history/plans/2026-12-09-primary-checkout-strand-remedies.md
---
# Backlog: agent sessions strand the primary checkout off main and block peer landings

## Observed versus expected

Affected surfaces: `scripts/land_squash.sh` (landing stop path), `agents/skills/maintenance` (exec and authoring modules), `agents/skills/execute-plan` (Phase 0 and Phase 4 placement), and `.ai-playbook/facts.md` (`worktree_policy`).

On 2026-12-07 the run executing the runtime-scripts manifest repair plan landed it at 22:29:31Z (telemetry `.ai-playbook/metrics/runtime-scripts-manifest-missing-lessons-shard.log`, phases 21:24Z to 22:31Z).
At 22:43:59Z the primary checkout moved from main to `fix/runtime-manifest-plan-scope-gap`.
At 22:45:09Z the actor committed `c148b526a` in the primary (a backlog row, a question file, and a probe plan naming a fake surface `scripts/foo.py`).
At 22:52:05Z it moved back to main, at 22:52:20Z to `fix/runtime-manifest-scope-analysis`, and at 22:57:30Z committed `1d711d56e` and left the checkout stranded on that branch.
`worktree_policy = worktrees` forbids committing in the primary checkout outside `land_squash.sh` landings.

The strand blocked a peer landing: session sess_2b4036ce Phase 4 `land_squash.sh` stopped with "primary checkout is not on main" and had no holder branch, tip, age, or owner in the message.
That session then judged the hold a legitimate peer parking (clean tree plus a committed docs capture) and armed a watcher instead of reporting the strand for repair.
The scheduler session took four consecutive guard-blocked state-write skips across its 22:50Z to 23:50Z fires naming foreign occupancy of the primary.
The stranded row and question were invisible to main until a peer fast-forwarded the branch into main at 08:23Z on 2026-12-08.

The actor's session id is not recoverable: the app session store, the session-rem captures, the scheduler state children, the offpeak registry, the clocked orders, and the landing commit receipts name none.
The repo carries durable mutations from an actor the session layer cannot attribute.

The shape recurred the next morning: the primary moved through three work branches (08:27Z, 08:43Z, 08:59Z), and commit `c89a055f0` sits unmerged on `work/2026-12-08-runtime-manifest-scope-entry` at filing time.

Second victim session witness (2026-12-08): one-shot maintenance exec carrier `automation-e8581f3c` stopped in `scripts/land_squash.sh` at 04:04 WET while landing `plan/children-writer-shape-drift-recurred-post-remedy` (`97b94dd16`) because the primary checkout was still stranded on `fix/runtime-manifest-scope-analysis` over five hours after the overnight strand. Its scheduled 09:00 WET resume carrier (`automation-798997c3`) rebased (`323cfb29f`) and stopped a second consecutive time at 09:01 WET on `work/2026-12-08-config-instruction-context-separation` during the morning wave, forcing a D-18 `operator-park` until interactive operator rescue landed `2ffce01c9` at 09:42 WET.

Expected: runs author and commit only inside owned worktrees and land through `scripts/land_squash.sh`; the primary checkout sits on main between landings; a session that touches the primary for a landing returns it to main before exit.

## Why it keeps happening

The landing stop message names the condition but not the holder branch, its tip, its age, or an owner.
The victim's only recovery heuristic was judging a clean tree plus committed docs capture as legitimate parking, and that heuristic blessed the strand.
No turn-start survey warns when the primary checkout is off main; the scheduler's main guard refuses its own state write, so the fleet pays a silent blocked-landing tax on every fire.
No operative sentence in the maintenance exec or authoring modules or in the execute-plan placement sections forbids checkout or commit in the primary outside a `land_squash.sh` landing.
Improvised post-landing follow-up tails (answer recording, question filing, backlog capture) have no placement arm directing them into a worktree, so they reach for the checkout the session happens to hold.
The attribution gap compounds all of the above: with no session record, no reconciliation pass can even name the holder to the operator.

Remedy direction for the authoring pass: warning-only survey detection of primary-not-on-main, enriched `land_squash.sh` stop output naming holder branch, tip, and age, a duty sentence never to checkout or commit in the primary outside a sanctioned landing in the maintenance and execute-plan modules, and a return-to-main duty after every sanctioned landing.
Machinery admission: the witness rule (an incident from a project other than this repository, or an answered question) still gates any actual gate or check, so this row is the incident record and that call belongs to the operator.
The evidence branches `fix/runtime-manifest-plan-scope-gap` (carrying `c148b526a`, sole home of the probe plan) and `fix/runtime-manifest-scope-analysis` are kept until the operator rules on disposition.
