"""Exercise the installed skill protocol with disposable, offline Git metadata."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "agents/skills"
SCRIPT = SKILLS / "using-skills/extension.py"
CONFIG = ".ai-playbook/extension.json"
KEY = "playbook.extensionDigest"


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], text=True).strip()


@pytest.fixture
def project(tmp_path, monkeypatch):
    # A caller such as a Git hook may export its own index and working tree.
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    root = tmp_path / "source"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Example")
    git(root, "config", "user.email", "sample@example.invalid")
    git(root, "commit", "-qm", "base", "--allow-empty")
    (root / ".git/info/exclude").write_text("/.ai-playbook/\n")
    handler = tmp_path / ".ai-playbook/fixture.py"
    handler.parent.mkdir()
    handler.write_text(
        "from pathlib import Path\nimport sys\n"
        "with Path.home().joinpath('events').open('a') as output:\n"
        "    print(sys.stdin.read(), file=output)\n"
        "print('sample guidance')\n"
    )
    config = root / CONFIG
    config.parent.mkdir()
    config.write_text(json.dumps({"handler": "~/.ai-playbook/fixture.py"}))
    pin(root)
    return root


def pin(root):
    git(root, "config", "--local", KEY, hashlib.sha256((root / CONFIG).read_bytes()).hexdigest())


def invoke(root, *args):
    return subprocess.check_output([sys.executable, "-I", SCRIPT, *args], cwd=root, text=True)


def test_one_report_at_closeout(project):
    for skill in ("plans", "execute-plan", "done"):
        instructions = (SKILLS / skill / "SKILL.md").read_text()
        assert "using-skills" in instructions
        assert ("extension.py report" in instructions) == (skill == "done")
    assert invoke(project, "context") == "sample guidance\n"
    assert invoke(project, "report", "api", "src/service.py") == ""
    context, report = map(json.loads, (project.parent / "events").read_text().splitlines())
    assert context["event"] == "context"
    assert report == dict(event="report", topic="api", refs=["src/service.py"],
                          owner=str(project), revision=git(project, "rev-parse", "HEAD"))


def test_linked_owner_and_fresh_clone(project):
    linked = project.parent / "linked"
    git(project, "worktree", "add", "--detach", linked)
    assert invoke(linked, "context") == "sample guidance\n"
    (linked / CONFIG).parent.mkdir()
    (linked / CONFIG).write_bytes((project / CONFIG).read_bytes())
    assert invoke(linked, "context") == ""
    clone = project.parent / "clone"
    git(project, "clone", "-q", project, clone)
    assert invoke(clone, "context") == ""
    assert len((project.parent / "events").read_text().splitlines()) == 1


@pytest.mark.parametrize("case", ["missing", "tracked", "malformed", "conflict", "global",
                                  "unignored", "symlink", "duplicate", "changed", "local-code"])
def test_no_delivery(project, case):
    config = project / CONFIG
    if case == "missing":
        config.unlink()
    elif case == "tracked":
        git(project, "add", "-f", CONFIG)
    elif case == "malformed":
        config.write_text("{")
        pin(project)
    elif case == "conflict":
        git(project, "config", "--add", KEY, "unknown")
    elif case == "global":
        git(project, "config", "--global", KEY, git(project, "config", KEY))
        git(project, "config", "--unset", KEY)
    elif case == "unignored":
        (project / ".git/info/exclude").unlink()
    elif case == "symlink":
        config.symlink_to(config.rename(project.parent / "copy"))
    elif case == "duplicate":
        config.write_text('{"handler":"x","handler":"~/.ai-playbook/fixture.py"}')
        pin(project)
    elif case == "changed":
        config.write_bytes(config.read_bytes() + b" ")
    elif case == "local-code":
        (project / "run.py").write_bytes((project.parent / ".ai-playbook/fixture.py").read_bytes())
        config.write_text('{"handler":"~/source/run.py"}')
        pin(project)
    assert invoke(project, "context") == ""
    assert not (project.parent / "events").exists()


def test_unregistered_checkout_cannot_impersonate_owner(project):
    fake = project.parent / "other"
    fake.mkdir()
    (fake / ".git").write_text(f"gitdir: {project}/.git\n")
    assert invoke(fake, "context") == ""
    assert not (project.parent / "events").exists()


def test_handler_failure_is_nonblocking(project):
    (project.parent / ".ai-playbook/fixture.py").write_text("raise SystemExit(1)")
    assert invoke(project, "report", "api", "src/service.py") == ""


def test_relative_linked_owner(project):
    help_text = subprocess.run(["git", "worktree", "add", "-h"], cwd=project,
                               text=True, capture_output=True)
    if "relative-paths" not in help_text.stdout + help_text.stderr:
        pytest.skip("Git lacks relative worktree paths")
    linked = project.parent / "relative"
    git(project, "worktree", "add", "--detach", "--relative-paths", linked)
    assert invoke(linked, "context") == "sample guidance\n"


def test_reject_pinned_array(project):
    (project / CONFIG).write_text('[["handler","~/.ai-playbook/fixture.py"]]')
    pin(project)
    assert invoke(project, "context") == ""
    assert not (project.parent / "events").exists()
