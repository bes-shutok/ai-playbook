"""Tests for scripts/release_excluded_path_audit.sh.

Pins the warning-only group-end excluded-path audit helper's landed contract
(plan
docs/history/plans/2026-11-20-release-intermediate-tree-excluded-path-audit.md,
Tasks 1-2; the NUL-safety pins cover the Phase 3 emit_banner correction).

CLI contract (run inside the audited repository; the helper must be
executable, mode 755, mirroring the other release scripts):
    release_excluded_path_audit.sh <commit-range> <groups-file>

The groups file is the release rewrite's format: a "base <sha>" line, then
alternating "group <count>" / "msg <subject>" lines, oldest group first.
The helper reads the counts leniently and tiles the range's first-parent
commit walk (git rev-list --reverse --first-parent) with them.

Banner contract: one stderr line per carrying group-end tree,

    EXCLUDED-PATH AUDIT: <short-sha> group <n>: <matched classes>

naming the chunk-end tree's short sha, the 1-based group position, and the
matched path classes. Warning-only: exit 0 on every finding, skip, or
degraded input; one stderr skip line when the groups file cannot be read.

Exercised arms: a chunk-end tree carrying a root .ai-playbook/ file
force-added mid-delta and removed before the tip (one warning line), a file
added and removed inside one chunk (silent), a file added in chunk 2 and
removed in chunk 3 (warns at chunk 2's tree only), the charter README and a
completed row deleted inside the delta (never match), the sibling
completed-spring directory (component-boundary non-match), an unreadable
groups file (one skip line, exit 0), a recovery-style range containing
a merge side branch (banner names only first-parent chunk-end trees), a
carrying chunk-end tree whose first sorted root entry sorts before
.ai-playbook/ (still exactly one banner: the NUL-safe listing keeps every
path matched), and a positive dated-row banner (a chunk-end tree carrying
a dated row under docs/history/backlog/completed/ plus README.md, which
sorts before docs/, names the completed class).

The class fixture builds the scratch git repositories under mktemp -d once
per suite run and tears the whole scratch root down at suite end; every
helper invocation is read-only over git objects, so the shared fixtures are
never mutated by a test.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HELPER = REPO / "scripts" / "release_excluded_path_audit.sh"

BANNER = "EXCLUDED-PATH AUDIT"
CHARTER_README = "docs/history/backlog/completed/README.md"
DELETED_ROW = "docs/history/backlog/completed/2026-01-01-row.md"
SPRING_ITEM = "docs/history/backlog/completed-spring/2026-01-03-item.md"


def pinned_env(scratch_root):
    # Fixture hermeticity: drop any ambient GIT_* state (GIT_DIR, worktree,
    # config counters), pin the config lookups to fixture-local no-op paths,
    # and keep system/global git config from flipping fixture verdicts.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CONFIG_GLOBAL"] = str(Path(scratch_root) / ".gitconfig-fixture")
    env["GIT_CONFIG_SYSTEM"] = "/dev/null"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


def audit_lines(stderr):
    return [ln for ln in stderr.splitlines() if ln.startswith(BANNER)]


class ExcludedPathAuditHelperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Path(tempfile.mkdtemp(prefix="excpath-audit-"))
        cls.env = pinned_env(cls.base)
        cls._build_canonical_repo()
        cls._build_recovery_repo()
        cls._build_sortorder_repo()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base, ignore_errors=True)

    @classmethod
    def _git(cls, repo, *args):
        r = subprocess.run(
            ["git", *args],
            cwd=str(repo),
            capture_output=True,
            text=True,
            env=cls.env,
            timeout=120,
        )
        if r.returncode != 0:
            raise AssertionError(
                "fixture git step failed (%s): %s" % (" ".join(args), r.stderr)
            )
        return r.stdout.strip()

    @classmethod
    def _build_canonical_repo(cls):
        # Multi-group delta over a linear main line; group counts 3/2/1 tile
        # the six delta commits. The chunk-end trees are: chunk 1 -> c3,
        # chunk 2 -> c5, chunk 3 -> c6.
        repo = cls.base / "repo"
        repo.mkdir()
        cls.repo = repo
        cls._git(repo, "init", "-q", "-b", "main", ".")
        cls._git(repo, "config", "user.email", "fixture@example.invalid")
        cls._git(repo, "config", "user.name", "fixture")
        (repo / ".gitignore").write_text(".ai-playbook/\n")
        (repo / "plain.md").write_text("one\n")
        charter = repo / "docs/history/backlog/completed"
        spring = repo / "docs/history/backlog/completed-spring"
        charter.mkdir(parents=True)
        spring.mkdir(parents=True)
        (charter / "README.md").write_text("# charter-empty rule home\n")
        (charter / "2026-01-01-row.md").write_text("x\n")
        (spring / "2026-01-03-item.md").write_text("x\n")
        cls._git(repo, "add", "-A", ".")
        cls._git(repo, "commit", "-qm", "base")
        cls.base_sha = cls._git(repo, "rev-parse", "HEAD")

        # chunk 1, commit 1: the completed row is deleted inside the delta,
        # so it is present at no chunk-end tree (mirrors the checker's
        # deletion arm: a deleted row never matches).
        cls._git(repo, "rm", "-q", DELETED_ROW)
        cls._git(repo, "commit", "-qm", "c1 delete completed row")
        # chunk 1, commits 2-3: a file added and removed again inside the
        # same chunk never reaches any chunk-end tree.
        (repo / "in-chunk-only.txt").write_text("temp\n")
        cls._git(repo, "add", "-A", ".")
        cls._git(repo, "commit", "-qm", "c2 add in-chunk file")
        cls._git(repo, "rm", "-q", "in-chunk-only.txt")
        cls._git(repo, "commit", "-qm", "c3 remove in-chunk file")
        cls.chunk1_end = cls._git(repo, "rev-parse", "HEAD")

        # chunk 2, commit 1: the audit-home file is force-added mid-delta
        # (the witnessed defect shape).
        audit_dir = repo / ".ai-playbook/records"
        audit_dir.mkdir(parents=True)
        (audit_dir / "note.md").write_text("secret\n")
        cls._git(repo, "add", "-f", ".ai-playbook/records/note.md")
        cls._git(repo, "commit", "-qm", "c4 force-add audit home file")
        # chunk 2, commit 2: an unrelated change so the carrying tree is the
        # chunk-end tree of chunk 2.
        (repo / "plain.md").write_text("one\ntwo\n")
        cls._git(repo, "add", "-A", ".")
        cls._git(repo, "commit", "-qm", "c5 plain change")
        cls.chunk2_end = cls._git(repo, "rev-parse", "HEAD")

        # chunk 3: the audit-home file is removed again before the tip, so
        # the tip tree is clean and the end-state gates stay silent.
        cls._git(repo, "rm", "-q", "-f", ".ai-playbook/records/note.md")
        cls._git(repo, "commit", "-qm", "c6 remove audit home file")
        cls.chunk3_end = cls._git(repo, "rev-parse", "HEAD")

        # A separate tail delta whose only churn sits inside one chunk: the
        # ephemeral file is added and removed again before that chunk's end
        # (a two-commit range, one group, a fully clean delta).
        (repo / ".ai-playbook").mkdir(exist_ok=True)
        (repo / ".ai-playbook/ephemeral.txt").write_text("temp\n")
        cls._git(repo, "add", "-f", ".ai-playbook/ephemeral.txt")
        cls._git(repo, "commit", "-qm", "c7 add ephemeral audit home file")
        cls._git(repo, "rm", "-q", "-f", ".ai-playbook/ephemeral.txt")
        cls._git(repo, "commit", "-qm", "c8 remove ephemeral audit home file")
        cls.tail_end = cls._git(repo, "rev-parse", "HEAD")

        cls.short = {
            name: cls._git(repo, "rev-parse", "--short", sha)
            for name, sha in (
                ("chunk1_end", cls.chunk1_end),
                ("chunk2_end", cls.chunk2_end),
                ("chunk3_end", cls.chunk3_end),
            )
        }

        cls.canonical_range = "%s..%s" % (cls.base_sha, cls.chunk3_end)
        cls.groups_file = cls.base / "groups-canonical.txt"
        cls.groups_file.write_text(
            "base %s\n"
            "group 3\nmsg chunk one\n"
            "group 2\nmsg chunk two\n"
            "group 1\nmsg chunk three\n" % cls.base_sha
        )
        cls.tail_range = "%s..%s" % (cls.chunk3_end, cls.tail_end)
        cls.tail_groups = cls.base / "groups-in-chunk.txt"
        cls.tail_groups.write_text(
            "base %s\ngroup 2\nmsg in-chunk only\n" % cls.chunk3_end
        )

    @classmethod
    def _build_recovery_repo(cls):
        # Recovery shape: a merge side branch hangs inside the delta, so the
        # plain commit enumeration (5 commits) disagrees with the groups
        # counts while the first-parent walk (4 commits) tiles exactly. The
        # side-branch-only audit-home file reaches the merge tree but never
        # a first-parent chunk-end tree; the mainline audit-home file is
        # present at both first-parent chunk-end trees (m2 and the tip m3).
        repo = cls.base / "recovery"
        repo.mkdir()
        cls.recovery_repo = repo
        cls._git(repo, "init", "-q", "-b", "main", ".")
        cls._git(repo, "config", "user.email", "fixture@example.invalid")
        cls._git(repo, "config", "user.name", "fixture")
        (repo / ".gitignore").write_text(".ai-playbook/\n")
        (repo / "plain.md").write_text("base\n")
        cls._git(repo, "add", "-A", ".")
        cls._git(repo, "commit", "-qm", "recovery base")
        cls.recovery_base = cls._git(repo, "rev-parse", "HEAD")

        # m1: first-parent line commit, no excluded-path class.
        (repo / "docs-a.md").write_text("a\n")
        cls._git(repo, "add", "-A", ".")
        cls._git(repo, "commit", "-qm", "m1 mainline change")

        # s1: the side branch carries its own audit-home file.
        cls._git(repo, "checkout", "-q", "-b", "side")
        (repo / ".ai-playbook").mkdir()
        (repo / ".ai-playbook/side-only.md").write_text("side\n")
        cls._git(repo, "add", "-f", ".ai-playbook/side-only.md")
        cls._git(repo, "commit", "-qm", "s1 side audit home file")
        cls.recovery_side_tip = cls._git(repo, "rev-parse", "HEAD")
        cls._git(repo, "checkout", "-q", "main")

        # m2: first-parent line commit carrying its own audit-home file.
        (repo / ".ai-playbook").mkdir(exist_ok=True)
        (repo / ".ai-playbook/mainline.md").write_text("main\n")
        cls._git(repo, "add", "-f", ".ai-playbook/mainline.md")
        cls._git(repo, "commit", "-qm", "m2 mainline audit home file")
        cls.recovery_m2 = cls._git(repo, "rev-parse", "HEAD")

        # The merge brings the side file into main's tree at the merge
        # commit (a non-chunk-end first-parent commit).
        cls._git(repo, "merge", "-q", "--no-ff", "-m", "merge side branch", "side")
        cls.recovery_merge = cls._git(repo, "rev-parse", "HEAD")

        # m3: the tip drops the side file again; the mainline file stays.
        cls._git(repo, "rm", "-q", "-f", ".ai-playbook/side-only.md")
        cls._git(repo, "commit", "-qm", "m3 remove side audit home file")
        cls.recovery_tip = cls._git(repo, "rev-parse", "HEAD")

        cls.recovery_short = {
            name: cls._git(repo, "rev-parse", "--short", sha)
            for name, sha in (
                ("m2", cls.recovery_m2),
                ("merge", cls.recovery_merge),
                ("tip", cls.recovery_tip),
                ("side", cls.recovery_side_tip),
            )
        }
        cls.recovery_range = "%s..%s" % (cls.recovery_base, cls.recovery_tip)
        cls.recovery_groups = cls.base / "groups-recovery.txt"
        cls.recovery_groups.write_text(
            "base %s\n"
            "group 2\nmsg recovery one\n"
            "group 2\nmsg recovery two\n" % cls.recovery_base
        )

    @classmethod
    def _build_sortorder_repo(cls):
        # Sort-order shape: the carried paths never sit first in the -z
        # listing. A root entry whose name sorts before .ai-playbook/
        # ("+" < "." byte-wise) guards the NUL-safe enumeration arm: a
        # listing that lost its NUL separators would glue the paths into
        # one leading-unmatched line and silently match nothing.
        repo = cls.base / "sortorder"
        repo.mkdir()
        cls.sortorder_repo = repo
        cls._git(repo, "init", "-q", "-b", "main", ".")
        cls._git(repo, "config", "user.email", "fixture@example.invalid")
        cls._git(repo, "config", "user.name", "fixture")
        (repo / ".gitignore").write_text(".ai-playbook/\n")
        (repo / "README.md").write_text("sort fixture\n")
        cls._git(repo, "add", "-A", ".")
        cls._git(repo, "commit", "-qm", "sortorder base")
        cls.sortorder_base = cls._git(repo, "rev-parse", "HEAD")

        # s1: the root +vendor-lib.txt sorts before .ai-playbook/, so the
        # audit-home file is never the listing's first path.
        (repo / "+vendor-lib.txt").write_text("vendored\n")
        audit_dir = repo / ".ai-playbook/records"
        audit_dir.mkdir(parents=True)
        (audit_dir / "order.md").write_text("sorted\n")
        cls._git(repo, "add", "-A", ".")
        cls._git(repo, "add", "-f", ".ai-playbook/records/order.md")
        cls._git(repo, "commit", "-qm", "s1 vendor entry before audit home")
        cls.sortorder_s1 = cls._git(repo, "rev-parse", "HEAD")

        # s2: the dated completed row lands under docs/, which sorts after
        # every earlier root entry, so the positive dated-row banner pins a
        # non-first listing position too.
        row_dir = repo / "docs/history/backlog/completed"
        row_dir.mkdir(parents=True)
        (row_dir / "2026-02-03-row.md").write_text("row\n")
        cls._git(repo, "add", "-A", ".")
        cls._git(repo, "commit", "-qm", "s2 dated completed row")
        cls.sortorder_s2 = cls._git(repo, "rev-parse", "HEAD")

        cls.sortorder_short = {
            name: cls._git(repo, "rev-parse", "--short", sha)
            for name, sha in (
                ("s1", cls.sortorder_s1),
                ("s2", cls.sortorder_s2),
            )
        }
        cls.sortorder_range_a = "%s..%s" % (cls.sortorder_base, cls.sortorder_s1)
        cls.sortorder_groups_a = cls.base / "groups-sortorder-a.txt"
        cls.sortorder_groups_a.write_text(
            "base %s\ngroup 1\nmsg sortorder vendor chunk\n" % cls.sortorder_base
        )
        cls.sortorder_range_b = "%s..%s" % (cls.sortorder_base, cls.sortorder_s2)
        cls.sortorder_groups_b = cls.base / "groups-sortorder-b.txt"
        cls.sortorder_groups_b.write_text(
            "base %s\ngroup 2\nmsg sortorder dated chunk\n" % cls.sortorder_base
        )

    def run_audit(self, repo, range_expr, groups_file):
        if not HELPER.exists():
            raise FileNotFoundError("helper script missing: %s" % HELPER)
        return subprocess.run(
            [str(HELPER), range_expr, str(groups_file)],
            cwd=str(repo),
            capture_output=True,
            text=True,
            env=self.env,
            timeout=120,
        )

    def test_warns_once_at_carrying_chunk_end(self):
        # Chunk 2's chunk-end tree carries the root .ai-playbook/ file that
        # chunk 3 removes again: exactly one banner line naming that tree.
        r = self.run_audit(self.repo, self.canonical_range, self.groups_file)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn(BANNER, r.stdout)
        self.assertEqual(audit_lines(r.stdout), [], r.stdout)
        lines = audit_lines(r.stderr)
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertIn(self.short["chunk2_end"], lines[0])
        self.assertIn("group 2", lines[0])
        self.assertIn(".ai-playbook", lines[0])

    def test_add_remove_inside_one_chunk_stays_silent(self):
        # The ephemeral file is added and removed inside one chunk, so it
        # never reaches that chunk's end tree: no banner line at all.
        r = self.run_audit(self.repo, self.tail_range, self.tail_groups)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(audit_lines(r.stderr), [], r.stderr)
        self.assertNotIn("ephemeral.txt", r.stderr)

    def test_across_boundary_warns_at_earlier_chunk_only(self):
        # The audit-home file is added in chunk 2 and removed in chunk 3:
        # the warning lands at chunk 2's chunk-end tree only, never at the
        # chunk 1 or chunk 3 chunk-end trees.
        r = self.run_audit(self.repo, self.canonical_range, self.groups_file)
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = audit_lines(r.stderr)
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertIn(self.short["chunk2_end"], lines[0])
        self.assertNotIn(self.short["chunk1_end"], r.stderr)
        self.assertNotIn(self.short["chunk3_end"], r.stderr)

    def test_charter_readme_and_deleted_row_never_match(self):
        # The charter README sits in every chunk-end tree and the completed
        # row is deleted inside the delta: neither ever matches, so the only
        # banner line is the .ai-playbook one. Positive control: the row's
        # deletion really is in the delta, so the non-match below is the
        # deletion arm working, not a fixture that never carried the row.
        deletion = self._git(
            self.repo, "log", "--oneline", "-1", "--", DELETED_ROW
        )
        self.assertTrue(deletion.strip(), DELETED_ROW)
        r = self.run_audit(self.repo, self.canonical_range, self.groups_file)
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = audit_lines(r.stderr)
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertNotIn("README.md", r.stderr)
        self.assertNotIn(CHARTER_README, r.stderr)
        self.assertNotIn(DELETED_ROW, r.stderr)
        self.assertNotIn("2026-01-01-row.md", r.stderr)

    def test_sibling_completed_spring_never_matches(self):
        # The dated item under completed-spring/ sits in every chunk-end
        # tree: a component-boundary match must skip it (never a string
        # prefix match against docs/history/backlog/completed).
        r = self.run_audit(self.repo, self.canonical_range, self.groups_file)
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = audit_lines(r.stderr)
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertNotIn("completed-spring", r.stderr)
        self.assertNotIn(SPRING_ITEM, r.stderr)

    def test_unreadable_groups_file_skips_once(self):
        # An unreadable groups file degrades to exactly one stderr skip
        # line; the audit still exits 0 and emits no banner lines.
        # A directory in place of the groups file is unreadable for every
        # uid (chmod-0o000 is void under root), so it is the hermetic form.
        groups = self.base / "groups-unreadable-dir"
        groups.mkdir()
        r = self.run_audit(self.repo, self.canonical_range, groups)
        self.assertEqual(r.returncode, 0, r.stderr)
        err_lines = r.stderr.splitlines()
        self.assertEqual(len(err_lines), 1, r.stderr)
        self.assertNotIn(BANNER, err_lines[0])

    def test_recovery_range_walks_first_parent_only(self):
        # The recovery-style range carries a merge side branch: the chunk
        # walk tiles the first-parent commit order only (4 commits), so the
        # banner names exactly the two first-parent chunk-end trees (m2 for
        # group 1, the tip m3 for group 2) and never the merge commit or the
        # side-branch tip, whose trees also carry excluded-path classes.
        r = self.run_audit(
            self.recovery_repo, self.recovery_range, self.recovery_groups
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = audit_lines(r.stderr)
        self.assertEqual(len(lines), 2, r.stderr)
        named = " | ".join(lines)
        self.assertNotIn(self.recovery_short["merge"], named)
        self.assertNotIn(self.recovery_short["side"], named)
        self.assertNotIn("side-only", named)
        group1 = [ln for ln in lines if "group 1" in ln]
        group2 = [ln for ln in lines if "group 2" in ln]
        self.assertEqual(len(group1), 1, r.stderr)
        self.assertEqual(len(group2), 1, r.stderr)
        self.assertIn(self.recovery_short["m2"], group1[0])
        self.assertIn(self.recovery_short["tip"], group2[0])
        self.assertIn(".ai-playbook", named)

    def test_first_sorted_entry_before_audit_home_still_banners_once(self):
        # NUL-safety pin: the chunk-end tree's first sorted entry is
        # +vendor-lib.txt, which sorts before .ai-playbook/ ("+" < "."
        # byte-wise). A listing that lost its NUL separators would glue the
        # paths into one line that no longer starts with .ai-playbook/ and
        # silently match nothing; the landed temp-file listing keeps every
        # path, so the tree still produces exactly one banner naming it.
        r = self.run_audit(
            self.sortorder_repo, self.sortorder_range_a, self.sortorder_groups_a
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn(BANNER, r.stdout)
        lines = audit_lines(r.stderr)
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertIn(self.sortorder_short["s1"], lines[0])
        self.assertIn(".ai-playbook", lines[0])
        # The vendor entry itself is not an excluded-path class.
        self.assertNotIn("vendor", lines[0])

    def test_dated_completed_row_banners_from_non_first_listing_position(self):
        # Positive dated-row pin: the chunk-end tree carries the dated row
        # under docs/history/backlog/completed/ plus README.md, which sorts
        # before docs/, so the dated row never sits first in the listing. A
        # NUL-stripped listing would glue it into an unmatched prefix; the
        # banner must name the completed class.
        r = self.run_audit(
            self.sortorder_repo, self.sortorder_range_b, self.sortorder_groups_b
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = audit_lines(r.stderr)
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertIn(self.sortorder_short["s2"], lines[0])
        self.assertIn("docs/history/backlog/completed/ dated row", lines[0])


if __name__ == "__main__":
    unittest.main()
