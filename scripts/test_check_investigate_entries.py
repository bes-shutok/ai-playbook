"""Pins for the entry-validator floor (entry-validator floor follow-ups plan)."""

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "check_investigate_entries.py"
_GIT_ENV_STRIP = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
    "GIT_CEILING_DIRECTORIES",
)


def _hermetic_env():
    env = {k: v for k, v in os.environ.items() if k not in _GIT_ENV_STRIP}
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["GIT_CONFIG_SYSTEM"] = "/dev/null"
    return env


def _write_entry(tmp_path, disposition):
    log = tmp_path / "entry.md"
    log.write_text(
        "## entry-one\n\n"
        "Rejected alternatives:\n"
        "- %s\n" % disposition,
        encoding="utf-8",
    )
    return log


def _init_scratch_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(
        ["git", "init", "-q"],
        cwd=repo,
        env=_hermetic_env(),
        check=True,
        capture_output=True,
        text=True,
    )
    return repo


def _load_validator():
    spec = importlib.util.spec_from_file_location("check_investigate_entries", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def log_fixture(tmp_path):
    return _write_entry(
        tmp_path,
        "Skip the check: rejected (agents/skills/investigate/SKILL.md)",
    )


def _run(cwd, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        env=_hermetic_env(),
        capture_output=True,
        text=True,
    )


def test_entry_validator_floor_refuses_subdirectory_invocation(tmp_path):
    """A subdirectory invocation refuses with the named message (exit 2)."""
    sub = tmp_path / "sub"
    sub.mkdir()
    proc = _run(sub)
    assert proc.returncode == 2
    assert "invoked outside the repository root" in proc.stderr
    assert "run from the repository root" in proc.stderr


def test_entry_validator_floor_repo_root_invocation_unchanged(tmp_path, log_fixture):
    """Repo-root invocation with an explicit --log fixture behaves as today."""
    proc = _run(REPO, "--log", str(log_fixture))
    assert proc.returncode == 0, proc.stderr
    assert "0 violation(s)" in proc.stdout


def test_entry_validator_accepts_a_prompt_directory(tmp_path):
    """A directory of per-entry files is checked as one entry set."""
    prompts = tmp_path / "prompts"
    prompts.mkdir()
    for name in ("a", "b"):
        (prompts / ("2026-01-01-%s.md" % name)).write_text(
            "## entry-%s\n\nRejected alternatives:\n"
            "- Skip the check: rejected (agents/skills/investigate/SKILL.md)\n"
            % name, encoding="utf-8")
    proc = _run(REPO, "--log", str(prompts))
    assert proc.returncode == 0, proc.stderr
    assert "2 entry(ies)" in proc.stdout


def test_entry_validator_accepts_canonical_guidelines_citation(tmp_path):
    """A disposition ending with the canonical guidelines path exits 0."""
    log = _write_entry(
        tmp_path,
        "Skip the check: rejected (projects/.ai-playbook/agent_workflow_guidelines.md)",
    )
    proc = _run(REPO, "--log", str(log))
    assert proc.returncode == 0, proc.stderr
    assert "0 violation(s)" in proc.stdout


def test_entry_validator_accepts_markdown_link_citation(tmp_path):
    """A disposition ending with a Markdown link to a non-legacy .md exits 0."""
    log = _write_entry(
        tmp_path,
        "Skip the check: rejected ([guidelines](projects/.ai-playbook/agent_workflow_guidelines.md))",
    )
    proc = _run(REPO, "--log", str(log))
    assert proc.returncode == 0, proc.stderr
    assert "0 violation(s)" in proc.stdout


def test_entry_validator_accepts_root_readme_citation(tmp_path):
    """A disposition ending with root-level README.md exits 0."""
    log = _write_entry(tmp_path, "Skip the check: rejected (README.md)")
    proc = _run(REPO, "--log", str(log))
    assert proc.returncode == 0, proc.stderr
    assert "0 violation(s)" in proc.stdout


def test_entry_validator_rejects_absent_new_form_markdown(tmp_path):
    """A new-form Markdown citation to an absent file exits 1 with violation."""
    log = _write_entry(
        tmp_path,
        "Skip the check: rejected (projects/.ai-playbook/missing_file.md)",
    )
    proc = _run(REPO, "--log", str(log))
    assert proc.returncode == 1
    assert "lacks an evidence-basis marker" in proc.stderr


def test_entry_validator_rejects_directory_citation(tmp_path):
    """A new-form citation to a bare or .md-named directory exits 1."""
    repo = _init_scratch_repo(tmp_path)
    (repo / "notes.md").mkdir()
    for target in ("projects/.ai-playbook/", "notes.md"):
        log = _write_entry(tmp_path, "Skip the check: rejected (%s)" % target)
        cwd = REPO if target.startswith("projects/") else repo
        proc = _run(cwd, "--log", str(log))
        assert proc.returncode == 1, target
        assert "lacks an evidence-basis marker" in proc.stderr


def test_entry_validator_rejects_other_workspace_markdown(tmp_path):
    """A relative traversal or escaping symlink to another workspace exits 1."""
    repo = _init_scratch_repo(tmp_path)
    outside_dir = tmp_path / "repo-other"
    outside_dir.mkdir()
    outside_file = outside_dir / "README.md"
    outside_file.write_text("# outside\n", encoding="utf-8")
    (repo / "escape.md").symlink_to(outside_file)
    for target in ("../repo-other/README.md", "escape.md"):
        log = _write_entry(tmp_path, "Skip the check: rejected (%s)" % target)
        proc = _run(repo, "--log", str(log))
        assert proc.returncode == 1, target
        assert "lacks an evidence-basis marker" in proc.stderr


def test_entry_validator_rejects_absolute_in_repo_markdown(tmp_path, monkeypatch):
    """An absolute path to an existing in-repo Markdown file is rejected."""
    repo = _init_scratch_repo(tmp_path)
    readme = repo / "README.md"
    readme.write_text("# inside\n", encoding="utf-8")
    monkeypatch.chdir(repo)
    mod = _load_validator()
    monkeypatch.setattr(mod, "PATH_MARKER_RE", re.compile(r"(?!)"))
    assert mod._has_path_marker("Skip: (README.md)")
    assert not mod._has_path_marker("Skip: (%s)" % readme)


def test_entry_validator_rejects_prose_and_parenthetical_after_new_form(tmp_path):
    """Prose and a separate parenthetical after a new-form citation exit 1."""
    log = _write_entry(
        tmp_path,
        "Use README.md instead because it is shorter (see note)",
    )
    proc = _run(REPO, "--log", str(log))
    assert proc.returncode == 1
    assert "lacks an evidence-basis marker" in proc.stderr


def test_entry_validator_keeps_legacy_md_suffix_acceptance(tmp_path):
    """A legacy docs/ .md suffix citation still exits 0 even if absent."""
    log = _write_entry(
        tmp_path,
        "Skip the check: rejected (docs/nonexistent-legacy-note.md)",
    )
    proc = _run(REPO, "--log", str(log))
    assert proc.returncode == 0, proc.stderr


def test_entry_validator_keeps_legacy_existing_non_md_acceptance(tmp_path):
    """An existing legacy non-Markdown file under scripts/ still exits 0."""
    log = _write_entry(
        tmp_path,
        "Skip the check: rejected (scripts/check_investigate_entries.py)",
    )
    proc = _run(REPO, "--log", str(log))
    assert proc.returncode == 0, proc.stderr
