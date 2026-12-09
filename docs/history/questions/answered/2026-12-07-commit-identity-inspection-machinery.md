---
asked: 2026-12-07
for:
  - docs/history/backlog/2026-12-07-repo-local-fixture-git-identity-override.md
  - docs/history/plans/2026-12-09-repo-local-fixture-git-identity-override.md
answer: "1"
---
# Question: Should commit identity inspection join the release flow or the commit path?

## Words used

- **Author-carry**: the release rewrite step copies each squash group's oldest original commit's author fields onto the squashed commit.
- **Identity census**: a read-only check that lists the author identities in the publish delta before the release rewrite runs.
- **Warning-only**: the check reports and does not block. Promotion to blocking needs a true catch, per the machinery admission protocol.
- **Placeholder identity**: the fixture author identity that stamped commits here between 2026-11-20 and 2026-12-07.
- **T1**: the recurrence trigger of the root-cause skill. Three or more recorded rows on one surface fire it.
- **T2**: the machinery-on-machinery trigger. The harness built the failing thing, and the fix adds more machinery.

## Options

Recommended: Option 1.
Why: it is the smallest arm that removes the witnessed cost, and it lands warning-only inside a script that already runs.

1. **Release-time identity census (recommended)**. Before the backup ref, the release rewrite prints the identity distribution of the publish delta. It warns when an identity outside the configured one holds a share. Warning-only at first. Cost: one read-only pass in an existing script plus one duty line in the release skill.
2. **Warning-only commit-time guard**. A pre-commit hook warns when the author or committer email matches the placeholder pattern. This catches a stamped pile at the first commit instead of at release time. It can be added later beside Option 1. Cost: one hook plus an allowlist, firing on every commit in every session.
3. **Stay unchanged**. Post-publish verification stays the only control; it caught the 2026-12-07 defect. Cost: any recurrence repeats the full arc before anything notices. The repair is a published force push.

## What happened

On 2026-11-20 an unknown writer put a placeholder identity into this repository's local git config. Nine hundred seventy-five commits inherited it while every content gate stayed green. On 2026-12-07 the config was restored. The same day's release squashed the stamped pile into 11 feature commits. The rewrite's author-carry moved the placeholder identity onto them. The first publish carried it to the public remote. A mailmap filter-repo pass re-attributed all 14 stamped commits on main. A lease-bound force push published the repair. Tree bytes, dates, and subjects were preserved; only identity fields changed.

## Why it matters

Every publish gate here scans content: blobs, subjects, and file bytes. None reads author or committer fields. An identity defect therefore passes every gate, reaches the public remote, and costs a force-push cycle to repair. The 2026-12-07 arc cost one re-publish and one operator-visible surprise. The carrier that produced it is still unattributed.

## What I tried

The cause pass fired T1 and T2. No lean option fixes the cause. The ambient carrier is fixed, but preventing the next stamped pile from publishing requires reading identity fields somewhere. That is machinery. The delete option fails: removing the author-carry would misattribute every future squash to the machine identity. The carry predates the defect (2026-09-27) with a correct-service record. The admission witness rule requires an incident from another project or your answer. The incidents witnessed here are all inside this repository, so the net growth needs this approval.

## Examples

Option 1, before: the 2026-12-07 release published 11 placeholder-authored squashes and needed a forced re-publish. After: the release stops at a warning line naming the placeholder share. The operator fixes the pile before anything publishes.
Option 2, before: the first placeholder commit landed silently on 2026-11-20 and 975 more followed. After: the first stamped commit prints a warning. The carrier is visible within minutes instead of seventeen days.
Option 3, before and after: no change. The next stamped pile publishes first, and repair happens after.
