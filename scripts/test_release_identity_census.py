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

import os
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
        isolated = dict(os.environ)
        isolated["GIT_CONFIG_GLOBAL"] = os.devnull
        isolated["GIT_CONFIG_SYSTEM"] = os.devnull
        out = subprocess.run([str(HELPER), "HEAD"], capture_output=True,
                             text=True, cwd=bare, check=False, env=isolated)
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
