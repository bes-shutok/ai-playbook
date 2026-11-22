"""Tests for scripts/check_adhoc_panel_receipts.py (warning-only audit)."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

spec = importlib.util.spec_from_file_location(
    "check_adhoc_panel_receipts",
    os.path.join(REPO, "scripts", "check_adhoc_panel_receipts.py"),
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def run(*args: str, cwd: str) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True)


class ScratchRepo:
    """A tiny git repo with a boundary landing and three shaped commits."""

    def __init__(self, path: str) -> None:
        self.path = path
        env = dict(os.environ)
        self.env = env
        run("init", "-q", "-b", "main", cwd=path)
        self.commit("a.txt", "seed", "seed")
        self.boundary = self.commit(
            "AGENTS.md",
            "body\n",
            "guidelines: mandate focused review panel for interactive operator-directed ad-hoc changes",
        )
        self.receipt_less = self.commit(
            "scripts/x.py",
            "print(1)\n",
            "skills: admit only findings unrelated to the current feature to the backlog\n\nFocused review run.",
        )
        self.with_receipt = self.commit(
            "agents/skills/foo/SKILL.md",
            "text\n",
            "skills: amend admission rule\n\nAd-hoc-panel-pass: .ai-playbook/reviews/r1.md abc",
        )
        self.with_plan_ref = self.commit(
            "docs/maintenance/note.md",
            "note\n",
            "maintenance: update note\n\nPlan docs/history/plans/2026-11-22-foo.md landed.",
        )
        self.non_operative = self.commit(
            "README.md",
            "readme\n",
            "docs: readme edit with no covered shape at all",
        )

    def commit(self, path: str, content: str, message: str) -> str:
        full = os.path.join(self.path, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as fh:
            fh.write(content)
        run("add", "-A", cwd=self.path)
        subprocess.check_call(
            ["git", "commit", "-q", "-m", message],
            cwd=self.path,
            env={**self.env, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                 "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"},
        )
        return run("rev-parse", "HEAD", cwd=self.path).strip()


class ReceiptLessLandingsTests(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.repo = ScratchRepo(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_receipt_less_operative_text_is_warned(self) -> None:
        warned = mod.receipt_less_landings(boundary=self.repo.boundary, cwd=self.repo.path)
        self.assertIn(self.repo.receipt_less, warned)

    def test_receipt_line_exempts(self) -> None:
        warned = mod.receipt_less_landings(boundary=self.repo.boundary, cwd=self.repo.path)
        self.assertNotIn(self.repo.with_receipt, warned)

    def test_plan_dir_reference_exempts(self) -> None:
        warned = mod.receipt_less_landings(boundary=self.repo.boundary, cwd=self.repo.path)
        self.assertNotIn(self.repo.with_plan_ref, warned)

    def test_non_operative_commit_never_warned(self) -> None:
        warned = mod.receipt_less_landings(boundary=self.repo.boundary, cwd=self.repo.path)
        self.assertNotIn(self.repo.non_operative, warned)

    def test_boundary_itself_never_warned(self) -> None:
        warned = mod.receipt_less_landings(boundary=self.repo.boundary, cwd=self.repo.path)
        self.assertNotIn(self.repo.boundary, warned)

    def test_carries_covered_shape_pin(self) -> None:
        self.assertTrue(mod.carries_covered_shape("x\nAd-hoc-panel-pass: p 1"))
        self.assertTrue(mod.carries_covered_shape("Plan docs/history/plans/ foo"))
        self.assertTrue(mod.carries_covered_shape("record .ai-playbook/reviews/r1.md"))
        self.assertFalse(mod.carries_covered_shape("Focused review run; checks pass."))


class MainTests(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.repo = ScratchRepo(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_exit_zero_with_findings(self) -> None:
        rc = mod.main(["--repo", self.repo.path, "--boundary", self.repo.boundary])
        self.assertEqual(rc, 0)

    def test_tool_error_nonzero_no_findings(self) -> None:
        rc = mod.main(["--repo", self.repo.path, "--boundary", "deadbeef" * 8])
        self.assertNotEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
