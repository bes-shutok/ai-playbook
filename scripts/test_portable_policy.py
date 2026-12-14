"""Exercise the installed reader against disposable repositories."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

READER = Path(__file__).resolve().parents[1] / "agents/skills/bootstrap-ai-playbook/scripts/read_policy.py"


class Policy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.file = self.root / "ai-playbook.toml"
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                       cwd=self.root, check=True)

    def commit(self, data):
        self.file.write_text(data)
        self.git("add", "ai-playbook.toml")
        self.git("commit", "-qm", "policy")

    def read(self, ok=True, root=None):
        result = subprocess.run([sys.executable, "-I", "-B", str(READER)], cwd=root or self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        if ok:
            return json.loads(result.stdout)
        self.assertFalse(result.stdout)

    def test_clone_and_cache(self):
        self.assertEqual(self.read(), {})
        self.commit('base_branch="main"\nplans_dir="docs/history/plans/"')
        clone = self.root / "copy"
        self.git("clone", "-q", "--no-local", ".", "copy")
        self.assertEqual(self.read(root=clone)["base_branch"], "main")
        self.assertFalse((clone / "docs").exists())
        (clone / ".ai-playbook").mkdir()
        (clone / ".ai-playbook/facts.md").write_text('base_branch="old"')
        self.assertEqual(self.read(root=clone)["base_branch"], "main")
        self.file.write_text('base_branch="modified"')
        self.read(False)

    def test_invalid(self):
        for line in ['plans_dir="docs/TmP/archive/"', 'plans_dir="docs/../other/"',
                     'worktree_root="/local"', 'artifact_visibility="public"', 'invalid =',
                     'project_type="company"\nartifact_visibility="private"', 'base_branch="bad..name"']:
            with self.subTest(line=line):
                self.commit(line)
                self.read(False)
        self.commit('plans_dir="docs/history/plans/"')
        (self.root / "docs").symlink_to(self.root)
        self.read(False)
