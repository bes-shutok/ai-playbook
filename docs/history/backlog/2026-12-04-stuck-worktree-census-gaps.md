---
worth: yes
reason: three branch-resident work items stranded 3-4 days (2026-11-30/12-01 to the 2026-12-04 operator census) without any survey, census, or claim duty reporting them; the detection gaps are enumerable
where: agents/skills/maintenance/survey-arms.md (Branch-claim consult, Top-level presence probe), agents/skills/maintenance/SKILL.md (queue-empty census surfaces, dispatch-gate branch vocabulary)
added: 2026-12-04
seen: 3
level: cause
---
# Backlog: stuck-worktree detection gaps (vocabulary, latency, in-worktree records, branch-resident plans)

## Observed versus expected

Expected: branch-resident in-flight work of a dead session surfaces to the operator within bounded latency regardless of branch prefix, and records sitting untracked inside a standing worktree are enumerated as records-at-risk before any teardown.

Observed: the 2026-12-04 operator-directed worktree census found three stranded items no fleet lane had reported.

1. `plan/py-guard-suite-ambient-env-launch-paths`: an open plan authored on the branch, never landed to main; last disk touch 2026-12-01 20:39 (commits `11fa6b601`, `37a683104`); round r2 parked at the 92 percent quota pause. The plan file sat only on the branch, so the queue-empty census surfaces (open plans read main's plans root) never saw it. A 0.25h-budget plan stalled 3 days until the census landed it (1f7b64a83).
2. `plan/2026-11-29-agent-runtime-layout-retired-receiving-code-review-consumer`: plan left ready=no at its three-round cap (r4, 2026-11-30, record `.ai-playbook/reviews/2026-11-30-plan-review-agent-runtime-layout-retired-receiving-code-review-consumer-r4.md`) with residual blockers no lane consumes; stranded until the census disposed it (cd413c70c).
3. `work/done-model-policy-preflight`: ad-hoc intake records (backlog row plus exec entry) written untracked inside the worktree; branch forked at e9ff486ef (2026-12-01 10:45) and carries zero commits from its owning session; the `work/*` prefix sits outside the claim vocabulary; no scheduler-state `children[]` entry exists. A routine teardown would have destroyed the records silently. The census preserved them tracked (a3ac6ec65) before the item's landing (4f507acfb).

Four named gaps in the current machinery:

- Latency and strand attribution: the Branch-claim consult's stale bar is 7 idle days, and its detached-draft arm requires the worktree already gone; claim-level strand-liveness admits only terminal-error attributed strands, so a cleanly ended session holding a standing worktree ages silently toward the 7-day report (py-guard would first surface 2026-12-08).
- Vocabulary: the consult and the dispatch gate read only `exec/*`, `plan/*`, `fix/*`; practiced ad-hoc prefixes `work/*` and `adhoc/*` (the Ad-hoc arm in `agents/skills/maintenance/decisions.md` names no branch prefix) are outside both.
- In-worktree untracked records: the Top-level presence probe reads the primary checkout only; untracked files inside standing worktrees are enumerated nowhere.
- Branch-resident plans: the queue-empty and open-plans censuses read main's tree (the 2026-12-02 false-empty fix enumerated prompts and backlog on main only); a plan authored on an unlanded branch appears in no census as work, only as an anonymous claim.

## Why it keeps happening

Claims machinery models branches and worktrees as occupancy (targets to skip), never as work inventory, and the work censuses enumerate main-tree surfaces; a dead session's residue is therefore invisible unless a lane independently targets the same item. The 7-day bar predates the observed 3-4 day stall class, and branch prefixes grew by practice without a contract home. The guidelines rule that durable records must land or leave a tracked landing path has no detection counterpart for violations stranded inside worktrees.

Related rows, same family, different mechanisms: `docs/history/backlog/2026-12-04-interactive-exec-error-endings-stall-fleet-dispatch.md` (dead exec chains block dispatch through scheduler-state holds; those chains held state entries, the three instances here held none), `docs/history/backlog/2026-12-03-carrier-exit-records-unreliable-or-absent.md`, `docs/history/backlog/2026-12-03-plans-leg-paused-authoring-wip-decay-claim-over.md`.

## Candidate directions

A survey census arm enumerating standing worktrees as work inventory (tip subject, idle age, plan or intake linkage), report-only. Widening the claim vocabulary or giving the ad-hoc arm's prefixes a contract home in `decisions.md`. Extending the presence probe to standing worktrees' untracked non-ignored files. Any machinery addition needs the admission witness (an incident from a project other than this repository or an answered question file); this row's three incidents are in-repo only and do not qualify alone.
