#!/usr/bin/env python3
"""Tag-backfill writer for the user-level lessons corpus (SRP).

Separate script from the read-only gate (``lessons_index.py``) per the
single-responsibility invariant: this is the ONLY writer that backfills family
tags, and it is a MANUAL tool (never invoked automatically by ``learn``).

Contract (plan: Two-Layer Lessons Corpus, 2026-06-29):
- ``--tag-unclassified <lessons_file>``: mark every untagged lesson's first body
  line ``**Principle:** Family unclassified (pre-gate migration)``. Idempotent.
- Safety contract: refuse if ``<lessons_file>`` has uncommitted git changes
  (``git diff --quiet -- <file>`` must succeed; clean pre-edit state means
  ``git checkout -- <file>`` is full recovery, so no ``.bak``).
- Write via the shared ``lessons_corpus.atomic_write_text`` helper
  (``O_EXCL|O_NOFOLLOW`` ``.tmp`` + ``os.replace``; cite #119 - diverging write
  contracts on the same highest-value asset are forbidden).
- Shared collection logic (cite #119): MUST reuse the heading parser,
  fence-aware tag-collection (incl. heading-boundary reset), and ``VALID_FAMILIES``
  from ``lessons_corpus`` (import downward; do NOT ``import lessons_index`` -
  that couples the read-only gate to a mutator, Family F).
- Usage constraint: whole-file rewriter; do NOT run concurrently with a ``learn``
  append. No lock, no ``.bak``; git-clean precondition is the recovery.

Threat model: the git-clean precondition is the sole guard against clobbering
uncommitted edits. ``git checkout -- <file>`` is full recovery precisely because
the file was clean before this tool ran. There is no ``.bak`` and no lock; the
operator ensures no concurrent ``learn`` append (both rewrite the whole file,
last-writer-wins).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

# Allow ``import lessons_corpus`` whether run as a script or via ``python -m``.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import lessons_corpus  # noqa: E402  (shared primitive, intentional import)
import lessons_shard  # noqa: E402  (shared write-scope precondition, intentional import)

# Same heading shape the shared parser uses (``lessons_corpus._HEADING_RE``); kept
# here so the adopter can locate the insertion point (heading line index) for each
# lesson without reaching into the parser's private symbol.
_HEADING_RE = re.compile(r"^##\s+(\d+)\.\s+(.*)$")

#: Marker written as the first body line of an untagged lesson by
#: ``--tag-unclassified``. The parenthetical is mandatory free-text (the gate
#: requires it; the gate ignores its content).
UNCLASSIFIED_TAG_LINE = "**Principle:** Family unclassified (pre-gate migration)"


_INDEX_NUM_RE = re.compile(r"^#(\d+):\s+")


def _git_is_clean(file_path: str) -> bool:
    """Return True iff ``file_path`` has NO uncommitted git changes.

    Uses ``git diff --quiet -- <file>``: exit 0 means clean (no unstaged changes
    to that path). The repo root is resolved from ``file_path`` so the command
    works regardless of the caller's CWD. A non-git directory (exit 128) is
    treated as NOT clean (refuse to run; the recovery recipe assumes git).
    """
    abspath = Path(file_path).resolve()
    try:
        result = subprocess.run(
            ["git", "diff", "--quiet", "--", str(abspath)],
            cwd=str(abspath.parent),
            capture_output=True,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0


def plan_rewrites(text: str) -> list[int]:
    """Return the list of lesson NUMBERS that are untagged and need a backfill.

    A lesson is "untagged" iff ``lessons_corpus.iter_lessons`` reports zero tags
    for it (tags are collected OUTSIDE fenced code blocks, with heading-boundary
    fence reset). Reusing the shared collector (cite #119) guarantees the adopter
    and the gate agree on what counts as a tag - a fenced pseudo-tag does NOT
    protect a lesson from being rewritten, and a real tag after a dangling-open
    fence DOES protect it.
    """
    return [lesson.number for lesson in lessons_corpus.iter_lessons(text) if not lesson.tags]


def rewrite_text(text: str, tag_line: str = UNCLASSIFIED_TAG_LINE) -> tuple[str, int]:
    """Return ``(new_text, n_rewritten)``: insert ``tag_line`` as the first body
    line of every untagged lesson.

    The rewrite is structural and byte-stable outside the inserted lines: it
    walks the original line list, and immediately after each untagged lesson's
    HEADING line it inserts the tag line. A lesson is "untagged" per the shared
    fence-aware collector. Idempotent: a lesson that already has any tag (valid
    or not, outside fences) is left untouched; re-running on already-backfilled
    text rewrites zero lessons.
    """
    lines = text.splitlines(keepends=True)

    # Map heading line-index -> is-untagged, by replaying the shared parser's
    # lesson segmentation. iter_lessons yields lessons in document order; we need
    # the heading line index for each so we know WHERE to insert.
    heading_indices: list[int] = []
    for idx, line in enumerate(lines):
        if _HEADING_RE.match(line):
            heading_indices.append(idx)

    # Build a set of heading line-indices whose lesson is untagged.
    untagged_heading_indices: set[int] = set()
    # iter_lessons segments the same way; pair its output with heading_indices.
    lessons = list(lessons_corpus.iter_lessons(text))
    if len(lessons) != len(heading_indices):
        # Defensive: the parser and our index list must agree. If they ever
        # diverge, refuse rather than risk inserting at a wrong offset.
        raise RuntimeError(
            "lessons_adopt: parser/heading-index mismatch "
            f"({len(lessons)} lessons vs {len(heading_indices)} headings)"
        )
    for lesson, h_idx in zip(lessons, heading_indices, strict=True):
        if not lesson.tags:
            untagged_heading_indices.add(h_idx)

    # Insert the tag line right after each untagged lesson's heading. Walk in
    # REVERSE so earlier insertions don't shift later indices.
    out = list(lines)
    insert_count = 0
    for h_idx in sorted(untagged_heading_indices, reverse=True):
        # Preserve the line-ending style of the heading line for the inserted tag.
        heading_line = out[h_idx]
        eol = "\n" if heading_line.endswith("\n") else ""
        # If the heading has NO trailing newline (last line of file), the tag
        # line carries its own newline so the structure stays valid.
        inserted = f"{tag_line}\n" if not eol else f"{tag_line}{eol}"
        if not eol:
            # Heading was the final line without newline: add a newline after it
            # before the tag so the heading itself stays well-formed.
            out[h_idx] = heading_line + "\n"
        out.insert(h_idx + 1, inserted)
        insert_count += 1

    new_text = "".join(out)
    return new_text, insert_count


def _extract_untagged_blocks(
    text: str,
    target_numbers: set[int],
    tag_line: str = UNCLASSIFIED_TAG_LINE,
) -> tuple[str, list[tuple[int, str, str]]]:
    """Remove lessons in ``target_numbers`` from ``text`` and return
    ``(remaining_text, extracted)`` where each item in ``extracted`` is
    ``(number, title, tagged_block_text)`` with ``tag_line`` inserted right
    after its heading line."""
    lines = text.splitlines(keepends=True)
    heading_indices: list[int] = [
        idx for idx, line in enumerate(lines) if _HEADING_RE.match(line)
    ]
    lessons = list(lessons_corpus.iter_lessons(text))
    if len(lessons) != len(heading_indices):
        raise RuntimeError(
            "lessons_adopt: parser/heading-index mismatch "
            f"({len(lessons)} lessons vs {len(heading_indices)} headings)"
        )
    keep_parts: list[str] = []
    extracted: list[tuple[int, str, str]] = []
    if heading_indices:
        keep_parts.append("".join(lines[: heading_indices[0]]))
    else:
        keep_parts.append(text)
    for i, (lesson, start_idx) in enumerate(zip(lessons, heading_indices, strict=True)):
        end_idx = heading_indices[i + 1] if i + 1 < len(heading_indices) else len(lines)
        span_lines = list(lines[start_idx:end_idx])
        if lesson.number not in target_numbers:
            keep_parts.append("".join(span_lines))
            continue
        heading_line = span_lines[0]
        if not heading_line.endswith("\n"):
            span_lines[0] = heading_line + "\n"
        span_lines.insert(1, f"{tag_line}\n")
        block = "".join(span_lines)
        if not block.endswith("\n"):
            block += "\n"
        extracted.append((lesson.number, lesson.title, block))
    return "".join(keep_parts), extracted


def _rewrite_index_lines(
    index_text: str,
    updates: dict[int, tuple[str, str]],
) -> str:
    """Update only the ``#N:`` index lines present in ``updates``
    (``number -> (title, shard_name)``), keeping preamble and all other lines
    byte-verbatim."""
    out: list[str] = []
    for line in index_text.splitlines(keepends=True):
        m = _INDEX_NUM_RE.match(line)
        if m is not None:
            num = int(m.group(1))
            if num in updates:
                title, shard_name = updates[num]
                out.append(lessons_corpus.format_index_line(num, title, shard_name))
                continue
        out.append(line)
    return "".join(out)


def _tag_unclassified_sharded(root_dir: Path) -> int:
    """Sharded-layout backfill: rewrite owning shard(s) and update affected
    index lines instead of rewriting the slim index file as a legacy corpus.

    - Untagged lessons already in an ``unclassified`` shard are rewritten in
      place inside that shard.
    - Untagged lessons sitting in a non-``unclassified`` shard are tagged,
      moved to the target ``unclassified`` shard (via ``select_append_shard``),
      and their index lines updated to name the destination shard.
    - Atomic write order: touched shard(s) FIRST, index file SECOND.
    """
    idx_path = lessons_corpus.corpus_path(root_dir)
    ldir = lessons_corpus.lessons_dir(root_dir)
    try:
        # Shared write-scope precondition (same helper the migration runner
        # uses): one vocabulary for clean-tree refusal, not a second encoding.
        lessons_shard.check_git_clean_write_scope(idx_path, ldir)
    except lessons_shard.DirtyTreeError:
        sys.stderr.write(
            f"lessons_adopt: refusing to rewrite sharded corpus at {root_dir}: "
            "uncommitted or untracked git changes present in the corpus write "
            f"scope ({idx_path}, {ldir}). Commit or stash first.\n"
        )
        return 1

    try:
        entries = lessons_corpus.read_index(root_dir)
        all_lessons = lessons_corpus.load_all(root_dir)
    except lessons_corpus.LessonsCorpusError as exc:
        sys.stderr.write(f"lessons_adopt: {exc}\n")
        return 1

    untagged = [lesson for lesson in all_lessons if not lesson.tags]
    if not untagged:
        print("lessons_adopt: 0 lessons rewritten (all already tagged)")
        return 0

    by_shard: dict[str, list[lessons_corpus.Lesson]] = {}
    for lesson in untagged:
        shard_name = entries[lesson.number].shard
        by_shard.setdefault(shard_name, []).append(lesson)

    pending_shards: dict[str, str] = {}
    index_updates: dict[int, tuple[str, str]] = {}
    total_rewritten = 0

    def _read_pending(shard_name: str) -> str:
        if shard_name not in pending_shards:
            sp = lessons_corpus.shard_path(root_dir, shard_name)
            pending_shards[shard_name] = sp.read_text(encoding="utf-8") if sp.is_file() else ""
        return pending_shards[shard_name]

    def _pending_size(shard_name: str) -> int:
        # Effective byte size of a staged shard, separator-normalized the same
        # way select_append_shard normalizes on-disk shards.
        text = _read_pending(shard_name)
        size = len(text.encode("utf-8"))
        if text and not text.endswith("\n"):
            size += 1
        return size

    def _select_dest_unclassified(block_bytes: int) -> str:
        # The rollover rule lives only in select_append_shard; pending sizes
        # feed the decision without re-encoding it.
        return lessons_corpus.select_append_shard(
            root_dir,
            "unclassified",
            block_bytes,
            pending_sizes={name: _pending_size(name) for name in pending_shards},
        )

    for shard_name in sorted(by_shard):
        shard_lessons = by_shard[shard_name]
        if lessons_corpus.shard_family_key(shard_name) == "unclassified":
            new_text, count = rewrite_text(_read_pending(shard_name))
            pending_shards[shard_name] = new_text
            total_rewritten += count
            for lesson in shard_lessons:
                index_updates[lesson.number] = (lesson.title, shard_name)
        else:
            target_nums = {lesson.number for lesson in shard_lessons}
            remaining, extracted = _extract_untagged_blocks(
                _read_pending(shard_name), target_nums
            )
            pending_shards[shard_name] = remaining
            for num, title, block in extracted:
                dest_shard = _select_dest_unclassified(len(block.encode("utf-8")))
                dest_text = _read_pending(dest_shard)
                if dest_text and not dest_text.endswith("\n"):
                    dest_text += "\n"
                pending_shards[dest_shard] = dest_text + block
                index_updates[num] = (title, dest_shard)
                total_rewritten += 1

    # Write modified shard files FIRST, then index file SECOND.
    for shard_name, new_shard_text in pending_shards.items():
        lessons_corpus.atomic_write_text(
            str(lessons_corpus.shard_path(root_dir, shard_name)),
            new_shard_text,
        )

    idx_text = idx_path.read_text(encoding="utf-8")
    new_idx_text = _rewrite_index_lines(idx_text, index_updates)
    if new_idx_text != idx_text:
        lessons_corpus.atomic_write_text(str(idx_path), new_idx_text)

    print(f"lessons_adopt: {total_rewritten} lesson(s) rewritten with 'Family unclassified'")
    return 0


def tag_unclassified(file_path: str) -> int:
    """Backfill ``Family unclassified`` tags into every untagged lesson in
    ``file_path`` (single corpus file or sharded corpus root). Returns the
    process exit code (0 = success, 1 = refusal/error, 2 = usage/missing path).

    Refuses if the target write scope has uncommitted git changes. Writes
    atomically via ``lessons_corpus.atomic_write_text``. Prints how many
    lessons were rewritten.
    """
    path = Path(file_path)
    if path.is_dir():
        if not lessons_corpus.is_sharded(path):
            sys.stderr.write(
                f"lessons_adopt: lessons directory not found under {path}; "
                "pass a corpus file or a sharded corpus root\n"
            )
            return 2
        return _tag_unclassified_sharded(path)

    if not path.is_file():
        sys.stderr.write(f"lessons_adopt: not a file or sharded root: {path}\n")
        return 2

    if (
        path.name == lessons_corpus.CORPUS_FILENAME
        and lessons_corpus.is_sharded(path.parent)
    ):
        return _tag_unclassified_sharded(path.parent)

    if not _git_is_clean(str(path)):
        sys.stderr.write(
            f"lessons_adopt: refusing to rewrite {path}: uncommitted git changes "
            f"present. Commit or stash first; 'git checkout -- {path}' is the "
            f"post-run recovery ONLY because the file is clean before this tool "
            f"runs.\n"
        )
        return 1

    text = path.read_text(encoding="utf-8")
    new_text, n = rewrite_text(text)
    if n == 0:
        print(f"lessons_adopt: 0 lessons rewritten (all already tagged)")
        return 0

    lessons_corpus.atomic_write_text(str(path), new_text)
    print(f"lessons_adopt: {n} lesson(s) rewritten with 'Family unclassified'")
    return 0


def _selftest_check(label: str, condition: bool, detail: str = "") -> bool:
    if condition:
        print(f"PASS: {label}")
    else:
        print(f"FAIL: {label}" + (f" - {detail}" if detail else ""))
    return condition


def selftest() -> int:
    """In-memory fixtures only.

    Fixtures:
    - one tagged + one fenced pseudo-tag (with a real tag outside the fence) +
      one untagged -> rewrites EXACTLY the untagged one.
    - unbalanced-fence corpus is NOT over-rewritten: already-tagged lessons
      after a dangling-open fence are left tagged (the fence-aware collector with
      heading-boundary reset sees their real tags).
    - idempotency: re-running on backfilled text rewrites zero lessons.
    """
    all_ok = True

    def check(label: str, cond: bool, detail: str = "") -> None:
        nonlocal all_ok
        all_ok = _selftest_check(label, cond, detail) and all_ok

    # --- Fixture: tagged + fenced-pseudo-tag + untagged -> rewrite the untagged only
    corpus = (
        "## 1. Tagged\n"
        "**Principle:** Family A (real)\n"
        "body A\n"
        "## 2. Fenced pseudo-tag (has a real tag too)\n"
        "```\n"
        "**Principle:** Family B (decoy inside fence)\n"
        "```\n"
        "**Principle:** Family B (real outside)\n"
        "## 3. Untagged\n"
        "no tag here\n"
    )
    new_text, n = rewrite_text(corpus)
    check("tagged+fenced+untagged: rewrites exactly 1", n == 1, f"n={n}")
    # The rewritten text should contain the unclassified tag exactly once, and
    # it should appear immediately after the "## 3. Untagged" heading.
    check("tagged+fenced+untagged: one unclassified tag inserted",
          new_text.count(UNCLASSIFIED_TAG_LINE) == 1,
          f"count={new_text.count(UNCLASSIFIED_TAG_LINE)}")
    # The original real tags are preserved verbatim.
    check("tagged+fenced+untagged: Family A preserved",
          "**Principle:** Family A (real)\n" in new_text)
    check("tagged+fenced+untagged: Family B (real outside) preserved",
          "**Principle:** Family B (real outside)\n" in new_text)
    # The fenced decoy is preserved (unchanged) - we did not touch fence bodies.
    check("tagged+fenced+untagged: fenced decoy preserved",
          "**Principle:** Family B (decoy inside fence)\n" in new_text)
    # The untagged lesson's body is preserved.
    check("tagged+fenced+untagged: untagged body preserved",
          "no tag here\n" in new_text)
    # plan_rewrites agrees: only lesson 3 is untagged.
    check("plan_rewrites: only lesson 3 untagged",
          plan_rewrites(corpus) == [3], str(plan_rewrites(corpus)))

    # --- Fixture: unbalanced fence - already-tagged lessons after dangling-open
    #     fence are LEFT TAGGED (not over-rewritten to unclassified).
    corpus = (
        "## 1. Opens fence, has real tag\n"
        "**Principle:** Family A (opener)\n"
        "```python\n"
        "code = 'never closed'\n"
        "## 2. After dangling fence, has real tag\n"
        "**Principle:** Family B (after)\n"
        "## 3. After dangling fence, also tagged\n"
        "**Principle:** Family A (also after)\n"
    )
    new_text, n = rewrite_text(corpus)
    check("unbalanced fence: zero rewrites (all tagged)", n == 0, f"n={n}")
    check("unbalanced fence: no unclassified tag inserted",
          UNCLASSIFIED_TAG_LINE not in new_text)
    check("unbalanced fence: real tags preserved",
          "**Principle:** Family B (after)\n" in new_text
          and "**Principle:** Family A (also after)\n" in new_text)

    # --- Fixture: idempotency - re-running on backfilled text rewrites 0 ---
    corpus = (
        "## 1. Untagged\n"
        "body one\n"
        "## 2. Tagged\n"
        "**Principle:** Family A (real)\n"
    )
    once, n1 = rewrite_text(corpus)
    check("idempotency: first pass rewrites 1", n1 == 1, f"n1={n1}")
    twice, n2 = rewrite_text(once)
    check("idempotency: second pass rewrites 0", n2 == 0, f"n2={n2}")
    check("idempotency: second pass is a no-op (text stable)", once == twice)

    # --- Sharded fixtures (scratch git repos in TemporaryDirectory) ---
    import io
    import tempfile
    from contextlib import redirect_stderr, redirect_stdout

    def _init_sharded_repo(repo_root: Path, index_text: str, shards: dict[str, str]) -> Path:
        root = repo_root / "docs" / "maintenance"
        ldir = root / lessons_corpus.LESSONS_DIR_NAME
        ldir.mkdir(parents=True)
        (root / lessons_corpus.CORPUS_FILENAME).write_text(index_text, encoding="utf-8")
        for name, body in shards.items():
            (ldir / name).write_text(body, encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=str(repo_root), check=True, capture_output=True)
        subprocess.run(["git", "add", "."], cwd=str(repo_root), check=True, capture_output=True)
        subprocess.run(
            [
                "git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "commit", "-q", "-m", "seed sharded corpus",
            ],
            cwd=str(repo_root),
            check=True,
            capture_output=True,
        )
        return root

    # 1) Shard-scoped rewrite in place: family-unclassified.md rewritten,
    #    family-a.md untouched, index keeps valid #N lines (no **Principle:** leaked).
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td) / "repo_inplace"
        idx_in = (
            "# Sharded index\n\n"
            "#1: Tagged A (family-a.md)\n"
            "#2: Untagged item (family-unclassified.md)\n"
            "#3: Odd tag item (family-unclassified.md)\n"
        )
        a_body = "## 1. Tagged A\n**Principle:** Family A (ok)\nbody A\n"
        u_body = (
            "## 2. Untagged item\nbody 2\n"
            "## 3. Odd tag item\n**Principle:** Family 17 (odd)\nbody 3\n"
        )
        root = _init_sharded_repo(
            repo, idx_in, {"family-a.md": a_body, "family-unclassified.md": u_body}
        )
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = tag_unclassified(str(root))
        post_a = (root / "lessons" / "family-a.md").read_text(encoding="utf-8")
        post_u = (root / "lessons" / "family-unclassified.md").read_text(encoding="utf-8")
        post_idx = (root / lessons_corpus.CORPUS_FILENAME).read_text(encoding="utf-8")
        check("sharded in-place: exit 0 and reports 1 lesson rewritten",
              rc == 0 and "1 lesson(s) rewritten" in buf.getvalue(),
              f"rc={rc} out={buf.getvalue()!r}")
        check("sharded in-place: family-a.md byte-untouched", post_a == a_body, repr(post_a))
        check("sharded in-place: family-unclassified.md gets tag on #2 only (not #3)",
              post_u.count(UNCLASSIFIED_TAG_LINE) == 1
              and "**Principle:** Family 17 (odd)\n" in post_u,
              repr(post_u))
        check("sharded in-place: index untouched and carries no Principle tag",
              post_idx == idx_in and "**Principle:**" not in post_idx,
              repr(post_idx))
        loaded_2 = lessons_corpus.load_lesson(root, 2)
        check("sharded in-place: loader reads adopted #2 with unclassified tag",
              loaded_2.tags == ("unclassified",), str(loaded_2.tags))
        # Commit and confirm idempotency on second run.
        subprocess.run(["git", "add", "."], cwd=str(repo), check=True, capture_output=True)
        subprocess.run(
            [
                "git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "commit", "-q", "-m", "after adopt",
            ],
            cwd=str(repo),
            check=True,
            capture_output=True,
        )
        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = tag_unclassified(str(root))
        check("sharded in-place idempotency: second run rewrites 0",
              rc2 == 0 and "0 lessons rewritten" in buf2.getvalue(),
              f"rc={rc2} out={buf2.getvalue()!r}")

    # 2) Cross-shard move + index-line rewrite (invoked via corpus file path beside lessons/).
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td) / "repo_move"
        idx_in = (
            "# Sharded index\n\n"
            "#1: Tagged A (family-a.md)\n"
            "#2: Misplaced untagged (family-a.md)\n"
        )
        a_body = (
            "## 1. Tagged A\n**Principle:** Family A (ok)\nbody A\n"
            "## 2. Misplaced untagged\nno tag yet\n"
        )
        root = _init_sharded_repo(repo, idx_in, {"family-a.md": a_body})
        # Recording spy over the shared atomic writer: touched shards must be
        # written FIRST and the index SECOND (the established atomic order).
        written_order: list[str] = []
        orig_write = lessons_corpus.atomic_write_text

        def _recording_write(path_str: str, text: str) -> None:
            written_order.append(str(Path(path_str)))
            orig_write(path_str, text)

        lessons_corpus.atomic_write_text = _recording_write
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = tag_unclassified(str(root / lessons_corpus.CORPUS_FILENAME))
        finally:
            lessons_corpus.atomic_write_text = orig_write
        post_a = (root / "lessons" / "family-a.md").read_text(encoding="utf-8")
        post_u = (root / "lessons" / "family-unclassified.md").read_text(encoding="utf-8")
        post_idx = (root / lessons_corpus.CORPUS_FILENAME).read_text(encoding="utf-8")
        check("sharded cross-shard move: exit 0 via corpus file path", rc == 0, f"rc={rc}")
        shard_writes = [p for p in written_order if f"/{lessons_corpus.LESSONS_DIR_NAME}/" in p]
        idx_writes = [p for p in written_order if p.endswith(lessons_corpus.CORPUS_FILENAME)]
        check(
            "sharded cross-shard move: shards written before index (atomic order)",
            rc == 0
            and len(shard_writes) >= 1
            and len(idx_writes) == 1
            and written_order.index(idx_writes[0])
            > max(written_order.index(p) for p in shard_writes),
            str(written_order),
        )
        check("sharded cross-shard move: family-a.md keeps only #1",
              [l.number for l in lessons_corpus.iter_lessons(post_a)] == [1],
              repr(post_a))
        check("sharded cross-shard move: family-unclassified.md receives tagged #2",
              [l.number for l in lessons_corpus.iter_lessons(post_u)] == [2]
              and UNCLASSIFIED_TAG_LINE in post_u,
              repr(post_u))
        check("sharded cross-shard move: index rewrites ONLY #2 pointer to family-unclassified.md",
              "#1: Tagged A (family-a.md)\n" in post_idx
              and "#2: Misplaced untagged (family-unclassified.md)\n" in post_idx,
              repr(post_idx))
        check("sharded cross-shard move: load_lesson #2 resolves cleanly after rewrite",
              lessons_corpus.load_lesson(root, 2).tags == ("unclassified",),
              str(lessons_corpus.load_lesson(root, 2)))

    # 3) Dirty-tree refusal in sharded mode + directory-without-lessons refusal.
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td) / "repo_dirty"
        root = _init_sharded_repo(
            repo,
            "#1: Untagged (family-unclassified.md)\n",
            {"family-unclassified.md": "## 1. Untagged\nbody\n"},
        )
        dirty_u = "## 1. Untagged\nuncommitted edit\n"
        (root / "lessons" / "family-unclassified.md").write_text(dirty_u, encoding="utf-8")
        err_buf = io.StringIO()
        with redirect_stderr(err_buf):
            rc_dirty = tag_unclassified(str(root))
        check("sharded dirty-tree refusal: exit 1 and shard untouched",
              rc_dirty == 1
              and (root / "lessons" / "family-unclassified.md").read_text(encoding="utf-8") == dirty_u,
              f"rc={rc_dirty} err={err_buf.getvalue()!r}")

        plain_dir = Path(td) / "no_lessons_dir"
        plain_dir.mkdir()
        err_buf2 = io.StringIO()
        with redirect_stderr(err_buf2):
            rc_noless = tag_unclassified(str(plain_dir))
        check("adopt pre-flip dir refusal: exit 2 when lessons/ absent",
              rc_noless == 2 and "lessons directory not found" in err_buf2.getvalue(),
              f"rc={rc_noless} err={err_buf2.getvalue()!r}")

    if all_ok:
        print("selftest OK")
        return 0
    print("selftest FAILED")
    return 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv

    if len(args) == 1 and args[0] == "--selftest":
        return selftest()

    if len(args) == 2 and args[0] == "--tag-unclassified":
        return tag_unclassified(args[1])

    sys.stderr.write(
        "usage: lessons_adopt.py --tag-unclassified <corpus_path_or_root> | --selftest\n"
        "  --tag-unclassified <path>  backfill untagged lessons with "
        "'Family unclassified' (file or sharded root)\n"
        "  --selftest                 run fixtures\n"
    )
    return 2


# Standalone CLI dispatch moved to scripts/lessons.py (the lessons
# hub, harness triage plan Task 7); this module stays an importable
# library and keeps main(argv)/selftest() for the hub to delegate to.
