---
worth: yes
reason: A repo-local git identity override ("Fixture <fixture@example.invalid>") has stamped every commit in this repository since 2026-11-20, masking the operator's identity despite a correct global config
where: .git/config (untracked repo-local runtime file, not a tracked surface)
added: 2026-12-07
seen: 1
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

## Suggested resolution

Applied 2026-12-07: the repo-local `[user]` block now restores the original
private identity (`Andrey Dmitriev` / gmail address), verified via
`git var GIT_COMMITTER_IDENT`; the global (work-domain) config is untouched.
Remaining, operator decision:

1. Writer attribution: the deep-dive above exhausted disk evidence; closing
   this needs either a smoking-gun log or an operator recollection of what
   ran on 2026-11-20 ~21:00.
2. History re-attribution: 975 commits carry the fixture identity. Rewriting
   (filter-repo + force-push) is destructive and touches the public remote;
   not attempted. Decide whether the history should be re-attributed or left
   as-is.
3. Optional identity guard: a warning-only pre-commit identity check (commits
   not matching an allowlist warn at commit time) would catch any recurrence;
   per the machinery admission protocol it needs a witness and should stay
   warning-only until a true catch.

Source: this ZCode session, 2026-12-07 (operator ask: analyze, create
backlog, investigate, restore the original private email).
