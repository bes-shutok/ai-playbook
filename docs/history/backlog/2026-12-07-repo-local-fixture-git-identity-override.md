---
worth: yes
reason: A repo-local git identity override ("Fixture <fixture@example.invalid>") has stamped every commit in this repository since 2026-11-20, masking the operator's identity despite a correct global config
where: .git/config (untracked repo-local runtime file, not a tracked surface)
added: 2026-12-07
seen: 2
level: cause
---
# Repo-local fixture git identity override stamps all commits

## Observed versus expected

Every commit in this repository since 2026-11-20 21:00 UTC (first occurrence
`885c0d675`, immediately after the last gmail-authored primary commit
`84b29bb66` at 20:50) carries author and committer `Fixture
<fixture@example.invalid>`: 975 commits as of discovery. The global git
config was never wrong: `~/.gitconfig` holds the operator's identity
(work-domain address, present since before 2026-10-08). The cause is a
repo-local `[user]` block in `.git/config` overriding the global scope for
this repository only. The operator's original private-email identity for this
repository (the maintainer identity `Andrey Dmitriev` at the private gmail
address, 192 commits, 2026-06-05 through 2026-11-30) was displaced by the
override.

Expected: commits in this repository carry the operator's chosen identity;
no tooling silently substitutes a fixture identity.

## Why it keeps happening

The override persisted because nothing in the repository validates the
commit identity, so every automation session inherited it silently. Writer
attribution (who wrote the block into `.git/config` around 2026-11-20
20:51–21:00 UTC, during the release-replay session) is NOT conclusively
established. Ruled out by evidence: repo scripts (`lessons_adopt.py`,
`lessons_shard.py` use the same fixture spelling but only as ephemeral
`git -c` flags on temp repos), test suites (all fixture config writes are
temp-repo-scoped), git hooks (both non-sample hooks are graphify rebuild
hooks, no config writes), shell profiles, the graphify tool venv, the ZCode
app bundle and CLI config, and other repositories (only this repo is
stamped). The exact spelling (capital-F `Fixture` + `example.invalid`)
matches this repository's own test-fixture convention, so the writer knew
that convention; most plausible remaining hypotheses are an automation
session that hit a missing-identity failure in a sandboxed environment and
"fixed" it repo-locally, or a leaky hermetic test. A secondary variant
exists: five commits on 2026-12-06 22:15–22:31 carry `Fixture
<fixture@local>`, the signature of an environment where only
`user.name=Fixture` was set (git composes `name@hostname`), showing at
least one partial write of the same kind.

## Why it persisted through the 2026-12-07 release (session analysis)

The identity lived in two independent carriers, and fixing one left the
other intact:

1. Ambient carrier: the `.git/config` override stamped every new commit.
   Restoring the config removed this carrier.
2. Metadata carrier: the 975 stamped commits carried the identity inside
   their own author fields. No content gate reads identity fields, so the
   pile looked clean to every check.

The release then re-materialized the metadata carrier by design:
`release-rewrite.sh` carries each group's oldest original commit's author
name, email, and date onto the squashed feature commit (introduced
2026-09-27 in ed4a0ff55, when every pile was gmail-authored, so the carry
had only ever produced correct attribution). With a stamped pile it
published the stamp. The mechanism is faithful attribution preservation,
not a defect; the pile was the corrupted input.

Supporting findings from the session:

- No repository gate inspects commit identity: the privacy gate, hygiene
  scan, and publish-scope check scan file blobs and commit subjects only
  (grounded twice: a working-tree search and a tip `git grep` over
  `scripts/` find no identity validation outside the release scripts that
  set identities).
- The session's release pre-flight measured the delta's shape (count,
  merges, remote tip, tooling) but took no identity census of the pile, so
  the fixture authors surfaced only in post-publish verification. That
  verification did catch the defect; it is the one control that worked.
- Onset attribution probes added this run: the desktop CLI log for
  2026-11-20 contains zero `git config` lines, and no assistant transcripts
  exist in the 20:40 to 21:30 window across all three runtimes (the CLI
  log and two agent-session homes). The original writer stays unattributed.

Cause pass (root-cause skill): Seen 4 over `scripts/release-rewrite.sh` and
the release skill (T1 recurrence fires); the only fix that inspects
identities adds machinery (T2); no lean option fixes the cause (ask
condition A1), so the identity-inspection arm routes to
`docs/history/questions/2026-12-07-commit-identity-inspection-machinery.md`
as a needs-operator ask.

## Suggested resolution

Applied 2026-12-07: the repo-local `[user]` block now restores the original
private identity (`Andrey Dmitriev` / gmail address), verified via
`git var GIT_COMMITTER_IDENT`; the global (work-domain) config is untouched.

## Pushed-history resolution (2026-12-07 release, same day)

The fixture-era commits were never pushed: the remote main tip sat at the
last gmail-authored commit (2026-11-20 20:50), so all 975 stamped commits
existed only locally. The 2026-12-07 release squashed the 984-commit pile
into 11 feature commits, but the release rewrite carries each group's
oldest original commit's author onto the squash, so the 11 squashes
inherited the fixture identity and the first publish carried them. A mailmap
git-filter-repo pass then re-attributed every stamped commit on main (the
11 squashes' authors plus 3 fixture committers left by the 2026-11-20
release squashes) to the restored identity: commit count and tree hash
byte-identical, author and committer dates and subjects preserved, verified
zero fixture identities remaining, and published with a lease-bound forced
push at tip 1a7a5bfad. Residual watch: release squashes carry the pile's
oldest authors by design; with the identity restored, future piles are
gmail-authored and the carry produces gmail.

Remaining, operator decision:

1. Writer attribution: the deep-dive above exhausted disk evidence; closing
   this needs either a smoking-gun log or an operator recollection of what
   ran on 2026-11-20 ~21:00.
2. Identity inspection machinery: a warning-only identity census at release
   time and a warning-only commit-time identity guard are priced in
   `docs/history/questions/2026-12-07-commit-identity-inspection-machinery.md`;
   the in-repo incidents cannot qualify as admission witnesses, so the
   operator's answer owns the net growth.

Source: this ZCode session, 2026-12-07 (operator ask: analyze, create
backlog, investigate, restore the original private email).
