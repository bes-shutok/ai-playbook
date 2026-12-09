# Plan: Release-time identity census over the publish delta

Backlog origins (scope of record):
- docs/history/backlog/2026-12-07-repo-local-fixture-git-identity-override.md

Driving force: automation
Surface: scripts/release-rewrite.sh, scripts/release_identity_census.sh (new), scripts/test_release_identity_census.py (new), and agents/skills/release/SKILL.md.
Fix level: cause
Triggers: T1 yes, T2 yes, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-07-commit-identity-inspection-machinery.md
Cause evidence: the origin row and the dispatch entry docs/history/prompts/plan/2026-12-09-repo-local-fixture-git-identity-override.md. Seen 4 over the release surfaces with the origin row excluded. The census joins the pre-backup audit at scripts/release-rewrite.sh:290; commit ed4a0ff55 introduced the author-carry.
Machinery admission: witness docs/history/questions/answered/2026-12-07-commit-identity-inspection-machinery.md. That answer approves the census machinery (Option 1, the release-time identity census). Expected catch frequency: each publish delta carrying a non-configured identity share. False-positive cost: one warning line per legitimate multi-identity delta. Review date 2027-03-08. The census lands warning-only; promotion to blocking needs a true catch under the admission protocol and stays out of scope here.
Gate delta: one read-only warning-only census joins the pre-backup audit block; no existing gate's matching set, skip semantics, content scope, or blocking posture changes. The author-carry stays unchanged.
Plan review record: the review series .ai-playbook/reviews/2026-12-09-plan-review-repo-local-fixture-git-identity-override-r*.md. The highest rN is authoritative, including any residual-findings list.
Execution budget: 1.25h total, largest task 0.5h
Executed: yes (ab2ae7df6aebd9d856c2ee63d74c44ae2d4e61b2)
Growth payment: the release skill grows about 0.35 kB (one duty sentence). The rewrite script grows about 1.3 kB (the census block). Neither file sits over its skill-text cap, so no deletion is owed. The helper and the test suite are new files outside the skill-text cap set.

## Terms

- Publish delta: the commit range a release rewrite squashes (ordinary mode `refs/remotes/<remote>/main..refs/heads/main`; recovery mode the recorded pre-rewrite base..refs/heads/main).
- Identity census: a read-only listing of author and committer identities across that range.
- Share unit: one commit's contribution of its author identity plus one for its committer identity, so a delta of N commits carries 2N share units.
- Configured identity: the identity this repository's effective local git config selects, composed as `name <email>`.
- Foreign identity: any identity string other than the configured one.
- Warning-only: the check reports and never blocks.

## Why

Every publish gate scans content and none reads identity fields, so a stamped pile passes every gate and surfaces only in post-publish verification. The witnessed arc published 11 placeholder-authored squashes, needed a forced re-publish, and cost one operator-visible surprise. The operator selected the release-time identity census (Option 1) as the fix.

## Gist & Examples

TLDR: the release rewrite gains a warning-only identity census of the publish delta before the backup ref (driving force: automation). The release skill's step 3 gains one duty sentence beside the excluded-path audit. A stamped pile now warns before it spends the publish.

Before: the pre-backup block audits excluded paths only; identity fields go unread, and a foreign-authored delta publishes silently.

After: the census helper prints the delta's identity distribution under the `IDENTITY CENSUS` stderr banner and prints one warning line per foreign identity holding a share. The release skill's step 3 names the census beside the audit, with the same manual-replay duty. Every report exits 0; only wrong argument count exits nonzero.

Edge cases: an empty delta prints one skip line. A repository with no configured user.name or user.email prints one notice line and treats every share as foreign. A missing helper prints one skip line in release-rewrite.sh; a nonzero helper exit prints one warning line; both continue.

## Outcome

A publish delta carrying any non-configured identity share warns before the backup ref. The release stops spending publishes that a mailmap pass and a forced push must later repair.

## Assumptions

- Every old replacement literal in this plan is byte-exact and unique in its file at the authoring base 96e42477b.
- `$top`, `$upstream`, `$recovery_mode`, and `$sel_base` are all defined before the release-rewrite.sh insertion point (lines 146 through 175 precede line 306).
- The release skill's numbered steps are prose, so the appended sentence renumbers nothing.

Decision points requiring a grill: none remain.

## Standing constraints

- The author-carry step stays byte-identical.
- Every existing publish gate's content scope stays unchanged: the census adds one read, and no gate's scan, matching set, or skip semantics changes.
- The census and the helper stay read-only and warning-only; promotion to blocking stays out of scope (it needs a true catch per the admission protocol).
- Never push to origin.

## Evaluation Criteria

**Quality dimensions:** exact line replacements and exact new-file contents. The census is read-only and warning-only. The test pins cover the clean-delta distribution, the foreign-share warning, the empty-delta skip, and the misuse exit.

**Done when:**

- release-rewrite.sh invokes the census helper in the pre-backup block, using the same delta range the excluded-path audit reads. The missing-helper skip line and the nonzero-exit warning line mirror the audit's contract.
- The release skill's step 3 names the identity census beside the excluded-path audit, including the manual-replay duty.
- The test suite pins the clean-delta distribution, the foreign-share warning (author foreign, committer configured, both roles counted), the empty-delta skip, and the misuse exit.
- The new helper is executable, and the validation set passes.

**Ship when:** none; every condition above is repository-verifiable at landing.

## Review Scope

- scripts/release-rewrite.sh
- scripts/release_identity_census.sh (new)
- scripts/test_release_identity_census.py (new)
- agents/skills/release/SKILL.md

## Tasks

### Task 1: the census helper and its release-rewrite.sh invocation (0.5h)

Replacement 1, `scripts/release-rewrite.sh:306`, insert the census block between the excluded-path audit invocation and step 5:

- old:

```bash
if [ ! -f "$audit_src" ]; then
  printf 'release-rewrite: excluded-path audit helper not found, skipping: %s\n' "$audit_src" >&2
else
  run_excluded_path_audit
fi
```

- new: the same five lines, then a blank line, then:

```bash

# 4d. Identity census (warning-only machinery; plan
#     docs/history/plans/2026-12-09-repo-local-fixture-git-identity-override.md
#     Task 1): before the backup ref, the publish delta's author and committer
#     identities are counted and printed on stderr under the IDENTITY CENSUS
#     banner, and any identity outside the configured one holding a share
#     prints one warning line. Read-only and warning-only; never aborts the
#     run (this step's stdout stays the push-script path; the helper writes
#     only stderr). Ordinary and recovery paths use the same publish-delta
#     range as 4c.
census_rel="scripts/release_identity_census.sh"
census_src="$top/$census_rel"
if [ ! -f "$census_src" ]; then
  printf 'release-rewrite: identity census helper not found, skipping: %s\n' "$census_src" >&2
else
  run_identity_census() {
    if [ "$recovery_mode" -eq 1 ]; then
      census_range="${sel_base}..refs/heads/main"
    else
      census_range="$upstream..refs/heads/main"
    fi
    census_rc=0
    "$census_src" "$census_range" || census_rc=$?
    if [ "$census_rc" -ne 0 ]; then
      printf 'release-rewrite: warning: identity census helper %s exited %s; the identity census is unavailable for this run\n' "$census_rel" "$census_rc" >&2
    fi
    return 0
  }
  run_identity_census
fi
```

New file, `scripts/release_identity_census.sh`, mode 755:

```bash
#!/usr/bin/env bash
# Release-identity census: counts the publish delta's author and committer
# identities and warns when an identity outside the configured one holds a
# share, before the rewrite spends the publish.
#
# Usage (run inside the audited repository):
#   release_identity_census.sh <commit-range>
#
# The commit range is the publish delta (ordinary mode
# refs/remotes/<remote>/main..refs/heads/main; recovery mode the recorded
# pre-rewrite base..refs/heads/main), the same range the excluded-path
# audit reads.
#
# The configured identity is this repository's effective `git config
# user.name` and `user.email`, composed as `name <email>`. Each commit
# contributes two share units: its author identity and its committer
# identity. Output goes to stderr under the IDENTITY CENSUS banner: one
# header line, then one share line per distinct identity, most shares
# first:
#
#   IDENTITY CENSUS: <2N> share units over <range>
#   IDENTITY CENSUS: <count>/<2N> <identity>
#
# An identity outside the configured one holding a share prints one
# warning line per foreign identity:
#
#   IDENTITY CENSUS: warning: identity outside the configured one holds a share: <identity> (<count>/<2N>)
#
# A delta with no commits prints one skip line. A repository with no
# configured user.name or user.email prints one notice line and treats
# every share as foreign.
#
# Warning-only machinery: the census reports and exits 0 on every input;
# only tool misuse (wrong argument count) exits nonzero.
# Machinery admission: witness
# docs/history/questions/answered/2026-12-07-commit-identity-inspection-machinery.md;
# promotion to blocking needs a true catch (review 2027-03-08).

set -u

if [ "$#" -ne 1 ]; then
  printf 'usage: release_identity_census.sh <commit-range>\n' >&2
  exit 2
fi

range="$1"

uname="$(git config user.name || true)"
uemail="$(git config user.email || true)"
configured=""
if [ -n "$uname" ] && [ -n "$uemail" ]; then
  configured="$uname <$uemail>"
fi
if [ -z "$configured" ]; then
  printf 'IDENTITY CENSUS: notice: no configured user identity; treating every share as foreign\n' >&2
fi

total="$(git rev-list --count "$range" 2>/dev/null)" || total=0
if [ "$total" -eq 0 ]; then
  printf 'IDENTITY CENSUS: publish delta %s is empty; nothing to census\n' "$range" >&2
  exit 0
fi
units=$(( total * 2 ))

shares="$( { git log --format='%an <%ae>' "$range"; git log --format='%cn <%ce>' "$range"; } | sort | uniq -c | sort -rn )"

printf 'IDENTITY CENSUS: %s share units over %s\n' "$units" "$range" >&2
printf '%s\n' "$shares" | while read -r count ident; do
  [ -n "$count" ] || continue
  printf 'IDENTITY CENSUS: %s/%s %s\n' "$count" "$units" "$ident" >&2
  if [ "$ident" != "$configured" ]; then
    printf 'IDENTITY CENSUS: warning: identity outside the configured one holds a share: %s (%s/%s)\n' "$ident" "$count" "$units" >&2
  fi
done

exit 0
```

### Task 2: the release skill's duty sentence (0.25h)

Replacement 1, `agents/skills/release/SKILL.md:127`, the step 3 continuation line, one sentence appended:

- old: `   replay must run the same audit before mutating history.`
- new: `   replay must run the same audit before mutating history. The rewrite also runs a warning-only identity census of the publish delta before the backup ref: an identity outside the configured one holding a share prints an `IDENTITY CENSUS` stderr warning line, and a manual replay must run the same census before mutating history.`

### Task 3: the census test suite (0.5h)

New file, `scripts/test_release_identity_census.py`:

```python
"""Tests for scripts/release_identity_census.sh.

Pins the warning-only release-identity census helper's landed contract
(plan
docs/history/plans/2026-12-09-repo-local-fixture-git-identity-override.md,
Tasks 1 and 3).

CLI contract (run inside the audited repository; the helper must be
executable, mode 755, mirroring the other release scripts):
    release_identity_census.sh <commit-range>

Banner contract: a stderr header line, one stderr share line per distinct
identity (IDENTITY CENSUS: <count>/<total> <identity>). A foreign identity
holding a share gets one stderr warning line. A
repo with no configured user.name or user.email prints one notice line
and treats every share as foreign. Warning-only: exit 0 on every report;
only wrong argument count exits nonzero (2).

Exercised arms: a clean delta (every share unit carries the scratch
repo's configured identity: distribution lines present, no warning
line), a delta holding a foreign author share while the committer stays
configured (one warning line naming the foreign identity, both roles'
share lines present, exit 0), an empty range (one skip line, exit 0), a
repo with no configured user.name or user.email (one notice line, every
share foreign, exit 0), and a wrong argument count (nonzero exit).

The scratch repositories build under mktemp -d once per suite run and
tear down at suite end. Helper invocations are read-only over git
objects. The tests themselves append commits in run order, and the
count pins name the cumulative totals that order produces.
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HELPER = REPO / "scripts" / "release_identity_census.sh"

NAME = "Release Runner"
EMAIL = "runner@example.com"
CONFIGURED = f"{NAME} <{EMAIL}>"
FOREIGN_NAME = "Fixture"
FOREIGN_EMAIL = "fixture@example.invalid"
FOREIGN = f"{FOREIGN_NAME} <{FOREIGN_EMAIL}>"


class IdentityCensusContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(tempfile.mkdtemp(prefix="identity-census-test-"))
        cls.repo = cls.root / "repo"
        cls.repo.mkdir()
        _git(cls.repo, "init", "-q", "-b", "main")
        _git(cls.repo, "config", "user.name", NAME)
        _git(cls.repo, "config", "user.email", EMAIL)
        _git(cls.repo, "commit", "--allow-empty", "-m", "base")
        _git(cls.repo, "tag", "base")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root, ignore_errors=True)

    def _census(self, *args):
        return subprocess.run(
            [str(HELPER), *args],
            capture_output=True, text=True, cwd=self.repo, check=False,
        )

    def test_clean_delta_distribution_and_no_warning(self):
        _commit(self.repo, "clean one")
        _commit(self.repo, "clean two")
        out = self._census("base..main")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("4 share units over base..main", out.stderr)
        self.assertIn(f"4/4 {CONFIGURED}", out.stderr)
        self.assertNotIn("warning:", out.stderr)

    def test_foreign_author_share_warns_and_counts_both_roles(self):
        _commit(self.repo, "foreign authored", author=(FOREIGN_NAME, FOREIGN_EMAIL))
        _commit(self.repo, "back to configured")
        out = self._census("base..main")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(
            f"IDENTITY CENSUS: warning: identity outside the configured one "
            f"holds a share: {FOREIGN} (1/8)", out.stderr)
        self.assertIn(f"1/8 {FOREIGN}", out.stderr)
        self.assertIn(f"7/8 {CONFIGURED}", out.stderr)

    def test_missing_configured_identity_notices_and_treats_all_foreign(self):
        bare = self.root / "bare"
        bare.mkdir()
        _git(bare, "init", "-q", "-b", "main")
        _commit(bare, "sole", config=("Temp", "temp@example.com"))
        out = subprocess.run([str(HELPER), "HEAD"], capture_output=True,
                             text=True, cwd=bare, check=False)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("no configured user identity", out.stderr)
        self.assertIn(
            "warning: identity outside the configured one holds a share",
            out.stderr)
        self.assertIn("2/2 Temp <temp@example.com>", out.stderr)

    def test_empty_range_skips(self):
        out = self._census("base..base")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("nothing to census", out.stderr)

    def test_wrong_argument_count_exits_nonzero(self):
        out = self._census()
        self.assertNotEqual(out.returncode, 0)


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _commit(repo, subject, author=None, config=None):
    args = ["git", "-C", str(repo)]
    if config is not None:
        name, email = config
        args += ["-c", f"user.name={name}", "-c", f"user.email={email}"]
    args += ["commit", "--allow-empty", "-m", subject]
    if author is not None:
        name, email = author
        args += ["--author", f"{name} <{email}>"]
    subprocess.run(args, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    unittest.main()
```

No other file changes. The census reads only git metadata (rev-list, log, config) and writes only stderr. No publish gate's content scan changes. The author-carry block sits untouched below the insertion point, in the rewrite section's carry lines.

## Validation Commands

- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest scripts/test_release_identity_census.py -q`
- `[ -x scripts/release_identity_census.sh ] && echo census-executable-ok`
- `bash scripts/py_guard.sh python3 scripts/skill_text_budget.py --check`
- `CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file docs/history/plans/2026-12-09-repo-local-fixture-git-identity-override.md`
- `python3 scripts/check_sentence_length.py docs/history/plans/2026-12-09-repo-local-fixture-git-identity-override.md`
- `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh`

## Execution note (2026-12-09)

Executed in worktree exec/repo-local-fixture-git-identity-override-t1 on branch exec/repo-local-fixture-git-identity-override, base `9a1240b93`. Implementation commit `ab2ae7df6aebd9d856c2ee63d74c44ae2d4e61b2` carries the four-file delta (+246/-1).

One declared execution-time deviation: the missing-identity test pins its helper invocation to an isolated env (`GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` set to `os.devnull`). Reason: the host global gitconfig carries an identity, so a fresh scratch repo is not identity-free without the isolation. The focused review panel adjudicated it accepted on all three axes: faithful to the no-configured-identity contract. Portable: git 2.32 or newer, with in-repo precedent. Scoped: only that one test invocation.

Panels: focused r1 doing-code-review over the full delta, verdict ready=yes, counts 0 critical, 0 high, 0 medium, 1 Low. The Low finding names one 43-word duty sentence flagged by the advisory sentence-length checker. Triage: accepted, no fold owed; the check already failed at base, and the sentence is this plan's byte-exact approved Task 2 literal. Plan review of record: the r1 series in the reviews directory.

Suites: census suite 5 passed, including a RED check that the foreign-share pin discriminates. Release regression: 101 passed. Skill-text budget: exit 0, growth matching the disclosure. Hygiene scan: exit 0. Budget OUTCOME: pass. Zero new lessons.

This archive commit deletes the origin row `docs/history/backlog/2026-12-07-repo-local-fixture-git-identity-override.md` in the same commit.
