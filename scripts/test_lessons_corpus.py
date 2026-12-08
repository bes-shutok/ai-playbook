#!/usr/bin/env python3
"""Focused unit tests for sharded and legacy lesson numbering in lessons_corpus."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lessons_corpus  # noqa: E402
from lessons_corpus import (  # noqa: E402
    CORPUS_FILENAME,
    LESSONS_DIR_NAME,
    LessonsIndexError,
    append_lesson,
    next_lesson_number,
)


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _snapshot_tree(root: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def _make_skewed_corpus(root: Path) -> Path:
    """Create a sharded corpus with index #1..#5 and un-indexed shard ## 10."""
    index_lines = ["# Lessons index\n", "\n"]
    shard_a_blocks = []
    for n in range(1, 6):
        index_lines.append(f"#{n}: Lesson {n} (family-a.md)\n")
        shard_a_blocks.append(
            f"## {n}. Lesson {n}\n**Principle:** Family A (reason {n})\nbody {n}\n"
        )
    _write(root, CORPUS_FILENAME, "".join(index_lines))
    _write(root, f"{LESSONS_DIR_NAME}/family-a.md", "".join(shard_a_blocks))
    _write(
        root,
        f"{LESSONS_DIR_NAME}/family-b.md",
        "## 10. Unindexed shard lesson\n**Principle:** Family B (skew)\norphan body\n",
    )
    return root


def test_next_lesson_number_includes_unindexed_shard_body(tmp_path: Path) -> None:
    root = _make_skewed_corpus(tmp_path / "corpus")
    assert next_lesson_number(root) == 11


def test_append_lesson_auto_numbers_past_unindexed_shard_body(tmp_path: Path) -> None:
    root = _make_skewed_corpus(tmp_path / "corpus")

    assigned, shard_name = append_lesson(
        root,
        "Fresh family B lesson",
        "**Principle:** Family B (fresh)\nfresh body\n",
    )

    assert assigned == 11
    assert shard_name == "family-b.md"
    shard_text = (root / LESSONS_DIR_NAME / "family-b.md").read_text(encoding="utf-8")
    assert "## 10. Unindexed shard lesson\n" in shard_text
    assert "## 11. Fresh family B lesson\n" in shard_text
    index_text = (root / CORPUS_FILENAME).read_text(encoding="utf-8")
    assert "#11: Fresh family B lesson (family-b.md)\n" in index_text


def test_append_lesson_refuses_explicit_duplicate_in_unindexed_shard_with_zero_writes(
    tmp_path: Path,
) -> None:
    root = tmp_path / "corpus"
    _write(
        root,
        CORPUS_FILENAME,
        "# Lessons index\n\n"
        "#1: First lesson (family-a.md)\n"
        "#10: Tenth lesson (family-a.md)\n",
    )
    _write(
        root,
        f"{LESSONS_DIR_NAME}/family-a.md",
        "## 1. First lesson\n**Principle:** Family A (r)\nbody 1\n"
        "## 10. Tenth lesson\n**Principle:** Family A (r)\nbody 10\n",
    )
    _write(
        root,
        f"{LESSONS_DIR_NAME}/family-b.md",
        "## 5. Unindexed five\n**Principle:** Family B (r)\norphan 5\n",
    )
    before = _snapshot_tree(root)

    with pytest.raises(LessonsIndexError, match="already exists"):
        append_lesson(
            root,
            "Duplicate five",
            "**Principle:** Family B (r)\ndup body\n",
            number=5,
        )

    assert _snapshot_tree(root) == before


def test_next_lesson_number_empty_sharded_corpus_returns_one(tmp_path: Path) -> None:
    root = tmp_path / "empty_sharded"
    _write(root, CORPUS_FILENAME, "# Lessons index\n")
    (root / LESSONS_DIR_NAME).mkdir(parents=True)

    assert next_lesson_number(root) == 1


def test_next_lesson_number_dangling_index_above_shards_returns_index_max_plus_one(
    tmp_path: Path,
) -> None:
    root = tmp_path / "dangling"
    _write(
        root,
        CORPUS_FILENAME,
        "# Lessons index\n\n"
        "#5: Present five (family-a.md)\n"
        "#9: Dangling nine (family-b.md)\n",
    )
    _write(
        root,
        f"{LESSONS_DIR_NAME}/family-a.md",
        "## 5. Present five\n**Principle:** Family A (r)\nbody 5\n",
    )

    assert next_lesson_number(root) == 10


def test_next_lesson_number_tolerates_duplicate_shard_headings(tmp_path: Path) -> None:
    root = tmp_path / "dup_shards"
    _write(
        root,
        CORPUS_FILENAME,
        "# Lessons index\n\n#1: First lesson (family-a.md)\n",
    )
    _write(
        root,
        f"{LESSONS_DIR_NAME}/family-a.md",
        "## 1. First lesson\n**Principle:** Family A (r)\nbody 1\n"
        "## 6. Duplicate six A\n**Principle:** Family A (r)\nbody 6a\n",
    )
    _write(
        root,
        f"{LESSONS_DIR_NAME}/family-b.md",
        "## 6. Duplicate six B\n**Principle:** Family B (r)\nbody 6b\n",
    )

    assert next_lesson_number(root) == 7


def test_next_lesson_number_accepts_corpus_file_path_under_skew(tmp_path: Path) -> None:
    root = _make_skewed_corpus(tmp_path / "corpus")
    assert next_lesson_number(root / CORPUS_FILENAME) == 11


def test_next_lesson_number_legacy_single_file_returns_max_plus_one(
    tmp_path: Path,
) -> None:
    root = tmp_path / "legacy"
    _write(
        root,
        CORPUS_FILENAME,
        "# Legacy corpus\n\n"
        "## 1. Alpha\n**Principle:** Family A (r)\nbody 1\n"
        "## 4. Delta\n**Principle:** Family B (r)\nbody 4\n",
    )

    assert next_lesson_number(root) == 5
    assert next_lesson_number(root / CORPUS_FILENAME) == 5


def test_next_lesson_number_and_append_lesson_mixed_layout_raises_index_error(
    tmp_path: Path,
) -> None:
    root = tmp_path / "mixed"
    _write(
        root,
        CORPUS_FILENAME,
        "# Legacy corpus\n\n## 1. Legacy heading\n**Principle:** Family A (r)\nbody\n",
    )
    (root / LESSONS_DIR_NAME).mkdir(parents=True)

    with pytest.raises(LessonsIndexError, match="legacy lesson heading"):
        next_lesson_number(root)

    with pytest.raises(LessonsIndexError, match="legacy lesson heading"):
        append_lesson(root, "Blocked", "**Principle:** Family A (r)\nbody\n")


def test_append_lesson_legacy_auto_and_duplicate_refusal(tmp_path: Path) -> None:
    root = tmp_path / "legacy_append"
    _write(
        root,
        CORPUS_FILENAME,
        "# Legacy corpus\n\n## 2. Two\n**Principle:** Family A (r)\nbody 2\n",
    )

    assigned, target = append_lesson(
        root, "Three", "**Principle:** Family B (r)\nbody 3\n"
    )
    assert assigned == 3
    assert target == CORPUS_FILENAME
    assert lessons_corpus.load_lesson(root, 3).title == "Three"

    before = _snapshot_tree(root)
    with pytest.raises(LessonsIndexError, match="already exists"):
        append_lesson(root, "Dup two", "**Principle:** Family A (r)\nbody\n", number=2)
    assert _snapshot_tree(root) == before
