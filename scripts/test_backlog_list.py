import subprocess
import sys
from pathlib import Path

import backlog_list

SCRIPT = Path(__file__).with_name("backlog_list.py")


def item(root, name, where, worth="yes"):
    d = root / "docs/history/backlog"
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(
        f"---\nworth: {worth}\nreason: r\nwhere: {where}\nadded: 2026-11-22\n---\nbody\n"
    )


def test_lists_work_and_stale_items(tmp_path):
    (tmp_path / "a.py").write_text("x\ny\n")
    item(tmp_path, "ok.md", "a.py:2")
    item(tmp_path, "high-line.md", "a.py:3")
    item(tmp_path, "gone.md", "missing.py")
    item(tmp_path, "unk.md", "unknown", worth="later")
    sub = tmp_path / "docs/history/backlog/completed"
    sub.mkdir()
    (sub / "old.md").write_text("---\nwhere: a.py\n---\n")
    out = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path)],
        capture_output=True, text=True, check=True,
    ).stdout
    lines = out.splitlines()
    assert any(l.endswith("ok.md") and not l.startswith("STALE") for l in lines)
    for name in ("high-line.md", "gone.md", "unk.md"):
        assert any(l.startswith("STALE") and name in l for l in lines)
    assert "old.md" not in out
    assert lines[-1] == "summary: 1 work, 3 stale"


def test_stale_reason_single_files_lines_unknown_and_missing(tmp_path):
    (tmp_path / "a.py").write_text("one\ntwo\nthree\n")
    assert backlog_list.stale_reason("a.py", tmp_path) is None
    assert backlog_list.stale_reason("a.py:3", tmp_path) is None
    assert backlog_list.stale_reason("a.py:1-3", tmp_path) is None
    assert backlog_list.stale_reason("`a.py:2`", tmp_path) is None
    assert backlog_list.stale_reason("`a.py`:2", tmp_path) is None
    assert backlog_list.stale_reason("a.py:4", tmp_path) == "line 4 > 3"
    assert backlog_list.stale_reason("a.py:2-5", tmp_path) == "line 5 > 3"
    assert backlog_list.stale_reason("a.py:0", tmp_path) == "line 0 < 1"
    assert backlog_list.stale_reason("a.py:2-0", tmp_path) == "line 0 < 1"
    assert backlog_list.stale_reason("a.py:3-1", tmp_path) == "line 3-1 invalid"
    assert backlog_list.stale_reason("missing.py", tmp_path) == "path missing"
    assert backlog_list.stale_reason("unknown", tmp_path) == "unknown anchor"
    assert backlog_list.stale_reason("UNKNOWN", tmp_path) == "unknown anchor"
    assert backlog_list.stale_reason("", tmp_path) == "unknown anchor"
    assert backlog_list.stale_reason("   ", tmp_path) == "unknown anchor"
    assert backlog_list.stale_reason(".", tmp_path) == "path missing"


def test_stale_reason_repo_confinement_and_symlinks(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    target = repo / "a.py"
    target.write_text("one\ntwo\nthree\n")
    outside = tmp_path / "outside.py"
    outside.write_text("outside\n")
    (repo / "sub").mkdir()
    (repo / "~").mkdir()
    (repo / "~/settings.json").write_text("{}\n")
    (repo / "internal-link.py").symlink_to(target)
    (repo / "escape-link.py").symlink_to(outside)
    (repo / "self-link").symlink_to(repo)

    assert backlog_list.stale_reason(str(target.resolve()), repo) == "path missing"
    assert backlog_list.stale_reason("../outside.py", repo) == "path missing"
    assert backlog_list.stale_reason("sub/../a.py", repo) == "path missing"
    assert backlog_list.stale_reason("~/settings.json", repo) == "path missing"
    assert backlog_list.stale_reason("escape-link.py", repo) == "path missing"
    assert backlog_list.stale_reason("escape-link.py:1", repo) == "path missing"
    assert backlog_list.stale_reason("self-link", repo) == "path missing"
    assert backlog_list.stale_reason("internal-link.py", repo) is None
    assert backlog_list.stale_reason("internal-link.py:2", repo) is None


def test_stale_reason_parenthetical_notes_and_prose_labels(tmp_path):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/foo.py").write_text("line1\nline2\n")
    (tmp_path / "docs/prompts").mkdir(parents=True)
    assert backlog_list.stale_reason(
        "scripts/foo.py (helper, lines 1-2; nested (note))", tmp_path
    ) is None
    assert backlog_list.stale_reason(
        "scripts/foo.py(note)label", tmp_path
    ) is None
    assert backlog_list.stale_reason(
        "scripts/foo.py: helper description", tmp_path
    ) is None
    assert backlog_list.stale_reason(
        "scripts/foo.py:2 trailing label", tmp_path
    ) is None
    assert backlog_list.stale_reason(
        "scripts/foo.py:9 trailing label", tmp_path
    ) == "line 9 > 2"
    assert backlog_list.stale_reason(
        "docs/prompts/ entry format", tmp_path
    ) is None
    assert backlog_list.stale_reason(
        "the external runtime primitive (no pagination, filter); scripts/foo.py (verify)",
        tmp_path,
    ) is None
    assert backlog_list.stale_reason(
        "scripts/foo.py; docs/missing/ entry format", tmp_path
    ) == "path missing"
    assert backlog_list.stale_reason(
        "scripts/foo.py; missing.py trailing label", tmp_path
    ) == "path missing"
    assert backlog_list.stale_reason(
        "scripts/foo.py; .missing trailing label", tmp_path
    ) == "path missing"
    assert backlog_list.stale_reason(
        "scripts/foo.py (unclosed; missing.py", tmp_path
    ) == "path missing"
    assert backlog_list.stale_reason(
        "user-level hook configuration (outside this repo; ~/.claude/settings.json)",
        tmp_path,
    ) == "path missing"
    assert backlog_list.stale_reason(
        "missing.py (parenthetical note)", tmp_path
    ) == "path missing"


def test_stale_reason_multi_path_lists_and_directories(tmp_path):
    (tmp_path / "a.py").write_text("x\ny\n")
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg/b.py").write_text("z\n")
    assert backlog_list.stale_reason("a.py; pkg/b.py", tmp_path) is None
    assert backlog_list.stale_reason("a.py (first), pkg/b.py:1 (second)", tmp_path) is None
    assert backlog_list.stale_reason("a.py and pkg/b.py", tmp_path) is None
    assert backlog_list.stale_reason(
        "a.py (first) and pkg/b.py:1 (second)", tmp_path
    ) is None
    assert backlog_list.stale_reason("a.py, pkg/b.py, and pkg", tmp_path) is None
    assert backlog_list.stale_reason("a.py, pkg/b.py, and others", tmp_path) is None
    assert backlog_list.stale_reason("a.py and missing.py", tmp_path) == "path missing"
    assert backlog_list.stale_reason("a.py and missing.py:9", tmp_path) == "path missing"
    assert backlog_list.stale_reason(
        "a.py, pkg/b.py, and missing.py", tmp_path
    ) == "path missing"
    assert backlog_list.stale_reason("a.py and pkg/b.py:2", tmp_path) == "line 2 > 1"
    assert backlog_list.stale_reason("pkg", tmp_path) is None
    assert backlog_list.stale_reason("pkg/", tmp_path) is None
    assert backlog_list.stale_reason("pkg directory", tmp_path) is None
    assert backlog_list.stale_reason("pkg:1", tmp_path) == "not a file"
    assert backlog_list.stale_reason("a.py, missing.py", tmp_path) == "path missing"
    assert backlog_list.stale_reason("a.py; missing_dir/", tmp_path) == "path missing"
    assert backlog_list.stale_reason("a.py, pkg/b.py:2", tmp_path) == "line 2 > 1"


def test_cli_annotated_and_multi_path_rows_move_to_work(tmp_path):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/a.py").write_text("1\n2\n")
    (tmp_path / "scripts/b.py").write_text("1\n")
    rows = {
        "annotated.md": "scripts/a.py (guard, line ~2; extra note)",
        "multi.md": "scripts/a.py:2 (first); scripts/b.py (second), scripts/ dir",
        "conjunction.md": "scripts/a.py (first) and scripts/b.py:1 (second)",
        "partial-missing.md": "scripts/a.py (ok); scripts/gone.py (deleted)",
        "outside.md": "user-level config (outside this repo)",
    }
    for name, where in rows.items():
        item(tmp_path, name, where)
    out = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path)],
        capture_output=True, text=True, check=True,
    ).stdout
    assert out.splitlines() == [
        f"yes    {rows['annotated.md']}  annotated.md",
        f"yes    {rows['conjunction.md']}  conjunction.md",
        f"yes    {rows['multi.md']}  multi.md",
        f"STALE  yes    {rows['outside.md']}  outside.md  (path missing)",
        f"STALE  yes    {rows['partial-missing.md']}  partial-missing.md  (path missing)",
        "summary: 3 work, 2 stale",
    ]
