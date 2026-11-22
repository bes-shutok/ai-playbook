import subprocess
import sys
from pathlib import Path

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
