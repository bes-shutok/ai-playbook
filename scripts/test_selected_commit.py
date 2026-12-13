"""Disposable-repository tests for scripts/selected_commit.py (kept-branch selection)."""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("selected_commit.py")
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
       "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
ENV.pop("GIT_INDEX_FILE", None)


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=ENV)
    if check:
        assert r.returncode == 0, r.stderr
    return r.stdout.strip()


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "r"
    r.mkdir()
    git(r, "init", "-q", "-b", "task")
    (r / "a.md").write_text("a0\n")
    (r / "b.md").write_text("b0\n")
    git(r, "add", ".")
    git(r, "commit", "-q", "-m", "base")
    git(r, "branch", "other")
    return r


def entry(repo, path, delete=False):
    git_idx = git(repo, "ls-files", "-s", "--", path)
    prior = None
    if git_idx:
        mode, blob = git_idx.split()[:2]
        prior = {"mode": mode, "blob": blob}
    if delete:
        return {"path": path, "delete": True, "index_prior": prior}
    blob = git(repo, "hash-object", "-w", "--", path)
    mode = "100755" if (repo / path).stat().st_mode & stat.S_IXUSR else "100644"
    return {"path": path, "blob": blob, "mode": mode, "index_prior": prior}


def spec_for(repo, paths, tmp_path, message="task: do it"):
    spec = {"branch": "task", "parent": git(repo, "rev-parse", "HEAD"), "message": message,
            "entries": [entry(repo, p) for p in paths]}
    f = tmp_path / "spec.json"
    f.write_text(json.dumps(spec))
    return spec, f


def run(repo, spec_file, command="commit"):
    r = subprocess.run([sys.executable, str(SCRIPT), command, "--repo", str(repo), "--spec", str(spec_file)],
                       capture_output=True, text=True, env=ENV)
    return r.returncode, json.loads(r.stdout)


def hook(repo, name, body):
    p = repo / ".git" / "hooks" / name
    p.write_text("#!/bin/sh\n" + body + "\n")
    p.chmod(0o755)


def committed_paths(repo):
    return set(git(repo, "show", "--name-only", "--pretty=", "HEAD").split())


def incident(repo):
    """a.md: staged edit plus a newer working edit; b.md: modified; new.md: untracked; task.txt: task work."""
    (repo / "a.md").write_text("a1\n")
    git(repo, "add", "a.md")
    (repo / "a.md").write_text("a2\n")
    (repo / "b.md").write_text("b1\n")
    (repo / "new.md").write_text("n\n")
    (repo / "task.txt").write_text("t\n")


def test_two_note_incident_selects_only_untracked_note(repo, tmp_path):
    incident(repo)
    staged_a = git(repo, "ls-files", "-s", "a.md")
    spec, f = spec_for(repo, ["task.txt", "new.md"], tmp_path)
    rc, out = run(repo, f)
    assert rc == 0 and out["pending_reconciliation"] == []
    assert committed_paths(repo) == {"task.txt", "new.md"}
    assert git(repo, "symbolic-ref", "HEAD") == "refs/heads/task"
    assert git(repo, "ls-files", "-s", "a.md") == staged_a
    assert (repo / "a.md").read_text() == "a2\n" and (repo / "b.md").read_text() == "b1\n"
    assert git(repo, "status", "--short", "--", "task.txt", "new.md") == ""


def test_none_selected_commits_only_task_files(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt"], tmp_path)
    assert run(repo, f)[0] == 0
    assert committed_paths(repo) == {"task.txt"}
    assert git(repo, "show", "HEAD:a.md") == "a0"


def test_all_selected_commits_approved_final_versions_and_reconciles_index(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt", "new.md", "a.md", "b.md"], tmp_path)
    rc, out = run(repo, f)
    assert rc == 0 and out["pending_reconciliation"] == []
    assert git(repo, "show", "HEAD:a.md") == "a2"
    assert git(repo, "status", "--short") == ""


def test_selected_file_edited_after_approval_commits_approved_bytes(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt", "new.md"], tmp_path)
    (repo / "new.md").write_text("newer\n")
    assert run(repo, f)[0] == 0
    assert git(repo, "show", "HEAD:new.md") == "n"
    assert (repo / "new.md").read_text() == "newer\n"


def test_same_file_conflict_with_newer_index_version_is_pending_not_overwritten(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt", "a.md"], tmp_path)
    (repo / "a.md").write_text("a3\n")
    git(repo, "add", "a.md")
    rc, out = run(repo, f)
    assert rc == 0 and out["pending_reconciliation"] == ["a.md"]
    assert git(repo, "show", ":a.md") == "a3"
    assert git(repo, "show", "HEAD:a.md") == "a2"


def test_foreign_staged_path_survives_outside_commit(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt"], tmp_path)
    (repo / "foreign.txt").write_text("f\n")
    git(repo, "add", "foreign.txt")
    assert run(repo, f)[0] == 0
    assert "foreign.txt" not in committed_paths(repo)
    assert git(repo, "ls-files", "--", "foreign.txt") == "foreign.txt"


def test_concurrent_commit_after_tree_preparation_blocks_publication(repo, tmp_path):
    incident(repo)
    hook(repo, "pre-commit",
         "[ -e .git/ran ] && exit 0; touch .git/ran; unset GIT_INDEX_FILE; echo x > other-file.txt; git add other-file.txt; git commit -q -m concurrent")
    spec, f = spec_for(repo, ["task.txt"], tmp_path)
    tip_before = git(repo, "rev-parse", "HEAD")
    rc, out = run(repo, f)
    assert rc == 3 and "moved" in out["reason"]
    assert git(repo, "log", "-1", "--format=%s") == "concurrent"
    assert git(repo, "rev-parse", "HEAD~1") == tip_before
    assert "task.txt" not in committed_paths(repo) and "other-file.txt" in committed_paths(repo)


def test_branch_switch_at_same_tip_blocks_publication(repo, tmp_path):
    incident(repo)
    hook(repo, "pre-commit", "unset GIT_INDEX_FILE; git switch -q other")
    spec, f = spec_for(repo, ["task.txt"], tmp_path)
    tips = (git(repo, "rev-parse", "task"), git(repo, "rev-parse", "other"))
    rc, out = run(repo, f)
    assert rc == 3 and "checked-out branch" in out["reason"]
    assert (git(repo, "rev-parse", "task"), git(repo, "rev-parse", "other")) == tips


def test_hook_adding_a_file_blocks_publication(repo, tmp_path):
    incident(repo)
    hook(repo, "pre-commit", "echo x > extra.txt; git add extra.txt")
    spec, f = spec_for(repo, ["task.txt"], tmp_path)
    tip = git(repo, "rev-parse", "HEAD")
    rc, out = run(repo, f)
    assert rc == 3 and "hook changed" in out["reason"]
    assert git(repo, "rev-parse", "HEAD") == tip


def test_rejecting_hook_blocks_and_passing_hook_publishes(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt"], tmp_path)
    tip = git(repo, "rev-parse", "HEAD")
    hook(repo, "pre-commit", "exit 1")
    rc, out = run(repo, f)
    assert rc == 3 and "rejected" in out["reason"]
    assert git(repo, "rev-parse", "HEAD") == tip
    hook(repo, "pre-commit", "exit 0")
    rc, out = run(repo, f)
    assert rc == 0 and git(repo, "rev-parse", "HEAD") == out["commit"]


def test_stale_parent_refused(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt"], tmp_path)
    git(repo, "commit", "-q", "--allow-empty", "-m", "moved")
    rc, out = run(repo, f)
    assert rc == 3 and "expected parent" in out["reason"]


def test_interrupted_recovery_reconciles_without_new_commit(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt", "a.md"], tmp_path)
    (repo / ".git" / "index.lock").write_text("")  # index busy: reconciliation pends
    rc, out = run(repo, f)
    assert rc == 0 and set(out["pending_reconciliation"]) == {"task.txt", "a.md"}
    (repo / ".git" / "index.lock").unlink()
    spec["parent"] = git(repo, "rev-parse", "HEAD~1")
    commit = git(repo, "rev-parse", "HEAD")
    rc, out = run(repo, f, "reconcile")
    assert rc == 0 and out["pending_reconciliation"] == []
    assert git(repo, "rev-parse", "HEAD") == commit
    assert git(repo, "status", "--short", "--", "task.txt", "a.md") == ""


def test_reconcile_refuses_when_head_lacks_approved_result(repo, tmp_path):
    incident(repo)
    spec, f = spec_for(repo, ["task.txt"], tmp_path)
    rc, out = run(repo, f, "reconcile")
    assert rc == 3 and "approved result" in out["reason"]
