#!/usr/bin/env python3
"""One-shot migration runner to family-shard the lessons corpus behind a slim
numbered index (plan: 2026-12-03-lessons-corpus-family-shard, Task 2).

Stdlib only plus repo-local ``lessons_corpus`` and ``lessons_index``.

Contract:
- Reads the legacy single-file corpus through ``lessons_corpus.iter_lessons``
  paired with a line-offset helper so every lesson moves by its verbatim
  original byte span (zero content edits; tag lines verbatim; every emitted
  shard file ends with a newline).
- Routes each lesson via ``lessons_corpus.lesson_family_keys`` (legal family
  letters A-H -> ``family-<letter>.md``, ``excluded`` -> ``family-excluded.md``,
  missing or out-of-vocabulary tag -> ``family-unclassified.md``). A lesson
  carrying multiple distinct legal family tags fails loud naming the lesson
  number rather than placing one lesson into two shards.
- Sub-shards any over-ceiling family through ``lessons_corpus.plan_subshards``
  (single source of the greedy-fill split rule: ``family-<key>1.md``,
  ``family-<key>2.md``, ...; never re-encoded here). The requested ceiling may
  not exceed ``lessons_corpus.SINGLE_READ_CEILING``.
- Equivalence check BEFORE any write: builds all outputs in memory; verifies
  that concatenating the shard files reproduces the pre-image lesson list
  (same numbers, titles, ``body_lines`` tuples, tags) through ``iter_lessons``
  and that the hub-form gate validator (``lessons_index.validate``) produces
  the exact same violation set on the post-image stream as on the pre-image.
  Any mismatch aborts loud leaving both surfaces untouched.
- Preconditions and atomic write order: refuses on a dirty git tree over the
  write scope (the corpus file, its ``.tmp`` sibling, and the ``lessons/``
  directory) or a non-git directory; prints a no-concurrency affirmation
  requiring no active ``learn`` run; writes shard files FIRST via
  ``lessons_corpus.atomic_write_text``, then
  replaces the corpus file with the slim numbered index SECOND.
- Recovery procedure on mid-write failure (citing ``lessons_migrate`` recovery
  discipline): restore the corpus with
  ``git checkout -- docs/maintenance/development_lessons.md``, then remove the
  untracked ``docs/maintenance/lessons`` contents (and remove the empty
  ``docs/maintenance/lessons`` directory to return to the pure legacy layout,
  since the loader's mixed-layout guard rejects a legacy corpus beside an
  existing ``lessons/`` directory).

Exit codes: 0 ok, 1 failure, 2 usage error.
"""

from __future__ import annotations

import argparse
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, replace
from pathlib import Path

# Allow ``import lessons_corpus`` / ``import lessons_index`` whether run as a
# script or via ``python -m``.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import lessons_corpus  # noqa: E402
import lessons_index  # noqa: E402

#: Default corpus target relative to the repository root.
DEFAULT_CORPUS_TARGET = "docs/maintenance/development_lessons.md"

#: Canonical write-scope paths for recovery documentation.
CANONICAL_CORPUS_REL = "docs/maintenance/development_lessons.md"
CANONICAL_LESSONS_REL = "docs/maintenance/lessons"

# Same heading shape the shared parser uses (``lessons_corpus._HEADING_RE``);
# kept here so the line-offset helper matches ``iter_lessons`` without reaching
# into a private symbol (cite lessons_adopt.py / lesson #119).
_HEADING_RE = re.compile(r"^##\s+(\d+)\.\s+(.*)$")
_INDEX_LINE_PREFIX_RE = re.compile(r"^#(\d+):\s+")


class MigrationError(Exception):
    """Base error for loud migration runner failures."""


class DirtyTreeError(MigrationError):
    """Refusal when git status over the write scope is dirty or non-git."""


class MigrationRoutingError(MigrationError):
    """Refusal on multi-legal-tag, duplicate, empty, or already-sharded input."""


class MigrationEquivalenceError(MigrationError):
    """Refusal when post-image lessons or gate violations diverge from pre-image."""


@dataclass(frozen=True)
class LessonSpan:
    """One parsed lesson paired with its verbatim source slice and UTF-8 byte span.

    ``start_byte`` and ``end_byte`` delimit the lesson's exact UTF-8 byte span
    in the source corpus. ``raw_text`` is that verbatim slice guaranteed to end
    with ``\\n`` so concatenated shard reads never glue a body line onto the
    next heading; ``raw_bytes`` is ``len(raw_text.encode("utf-8"))``.
    """

    lesson: lessons_corpus.Lesson
    start_line: int
    end_line: int
    start_byte: int
    end_byte: int
    raw_text: str
    raw_bytes: int


@dataclass(frozen=True)
class ShardFile:
    """One emitted family shard (or numeric sub-shard) built in memory."""

    filename: str
    family_key: str
    part_number: int | None
    text: str
    byte_size: int
    lesson_count: int
    under_ceiling: bool


@dataclass(frozen=True)
class MigrationPlan:
    """Complete in-memory pre-image and post-image migration plan and record."""

    preamble: str
    pre_lessons: tuple[lessons_corpus.Lesson, ...]
    pre_total_bytes: int
    pre_violations: tuple[str, ...]
    index_text: str
    index_bytes: int
    index_under_ceiling: bool
    shards: tuple[ShardFile, ...]
    post_total_bytes: int
    post_violations: tuple[str, ...]
    ceiling: int


def extract_lesson_spans(text: str) -> tuple[str, list[LessonSpan]]:
    """Pair ``lessons_corpus.iter_lessons(text)`` with verbatim source byte spans.

    Returns ``(preamble, spans)`` where ``preamble`` holds all lines preceding
    the first ``## N.`` heading verbatim and each ``LessonSpan`` carries the
    verbatim slice for one lesson. Fails loud on empty/already-sharded inputs,
    duplicate lesson numbers, or any parser/heading-offset divergence.
    """
    plain_lines = text.splitlines()
    raw_lines = text.splitlines(keepends=True)
    if len(plain_lines) != len(raw_lines):
        raise MigrationError(
            f"line-count mismatch between splitlines ({len(plain_lines)}) "
            f"and splitlines(keepends=True) ({len(raw_lines)})"
        )

    heading_indices: list[int] = [
        idx for idx, line in enumerate(plain_lines) if _HEADING_RE.match(line)
    ]
    lessons = list(lessons_corpus.iter_lessons(text))
    if len(lessons) != len(heading_indices):
        raise MigrationError(
            f"parser/heading-offset mismatch ({len(lessons)} lessons vs "
            f"{len(heading_indices)} headings)"
        )

    if not lessons:
        if any(_INDEX_LINE_PREFIX_RE.match(line) for line in plain_lines):
            raise MigrationRoutingError(
                "corpus appears already sharded (found #N: index lines and "
                "zero legacy ## N. headings)"
            )
        raise MigrationRoutingError(
            "corpus contains zero ## N. lessons; refusing empty migration"
        )

    line_byte_offsets: list[int] = [0]
    for rline in raw_lines:
        line_byte_offsets.append(line_byte_offsets[-1] + len(rline.encode("utf-8")))

    preamble = "".join(raw_lines[: heading_indices[0]])
    if preamble and not preamble.endswith("\n"):
        preamble += "\n"

    seen_numbers: set[int] = set()
    spans: list[LessonSpan] = []
    for i, (lesson, start_line) in enumerate(
        zip(lessons, heading_indices, strict=True)
    ):
        if lesson.number in seen_numbers:
            raise MigrationRoutingError(
                f"duplicate lesson number #{lesson.number} in source corpus; "
                "refusing sharded migration"
            )
        seen_numbers.add(lesson.number)

        heading_match = _HEADING_RE.match(plain_lines[start_line])
        if heading_match is None or int(heading_match.group(1)) != lesson.number:
            raise MigrationError(
                f"heading alignment mismatch at line {start_line + 1} for "
                f"lesson #{lesson.number}"
            )

        end_line = (
            heading_indices[i + 1] if i + 1 < len(heading_indices) else len(raw_lines)
        )
        start_byte = line_byte_offsets[start_line]
        end_byte = line_byte_offsets[end_line]
        raw_slice = "".join(raw_lines[start_line:end_line])
        emitted_text = raw_slice if raw_slice.endswith("\n") else raw_slice + "\n"
        emitted_bytes = len(emitted_text.encode("utf-8"))
        spans.append(
            LessonSpan(
                lesson=lesson,
                start_line=start_line,
                end_line=end_line,
                start_byte=start_byte,
                end_byte=end_byte,
                raw_text=emitted_text,
                raw_bytes=emitted_bytes,
            )
        )

    return preamble, spans


def route_lesson(lesson: lessons_corpus.Lesson) -> str:
    """Resolve one lesson to a single lowercase family key via
    ``lessons_corpus.lesson_family_keys``.

    Legal letters A-H map to lowercase ``a``..``h``; ``excluded`` stays
    ``excluded``; missing or out-of-vocabulary tags map to ``unclassified``.
    A lesson carrying multiple distinct legal family tags fails loud naming
    the lesson number rather than silently placing it in two shards.
    """
    keys = lessons_corpus.lesson_family_keys(lesson)
    if len(keys) != 1:
        raise MigrationRoutingError(
            f"lesson #{lesson.number} carries multiple legal family keys "
            f"{sorted(keys)}; refusing nondeterministic multi-shard placement"
        )
    return next(iter(keys))


def gate_violations(text: str) -> list[str]:
    """Compute the hub-form gate violation list for ``text`` via
    ``lessons_index.validate`` (same validator invoked by ``lessons.py index``).
    """
    violations, _counts, _total = lessons_index.validate(text)
    return violations


def verify_equivalence(
    pre_lessons: tuple[lessons_corpus.Lesson, ...],
    shards: tuple[ShardFile, ...],
    pre_violations: tuple[str, ...],
) -> tuple[str, ...]:
    """Verify the concatenated shard stream reproduces the pre-image lessons
    and gate violation set before any write touches disk.

    Raises ``MigrationEquivalenceError`` on any mismatch. Returns the verified
    post-image violation tuple.
    """
    for shard in shards:
        if shard.text and not shard.text.endswith("\n"):
            raise MigrationEquivalenceError(
                f"shard {shard.filename} does not end with a trailing newline"
            )

    concat_stream = "".join(shard.text for shard in shards)
    post_lessons = list(lessons_corpus.iter_lessons(concat_stream))

    post_by_num: dict[int, lessons_corpus.Lesson] = {}
    for lesson in post_lessons:
        if lesson.number in post_by_num:
            raise MigrationEquivalenceError(
                f"post-image shard stream contains duplicate lesson #{lesson.number}"
            )
        post_by_num[lesson.number] = lesson

    pre_nums = {lesson.number for lesson in pre_lessons}
    post_nums = set(post_by_num)
    if pre_nums != post_nums:
        missing = sorted(pre_nums - post_nums)
        extra = sorted(post_nums - pre_nums)
        raise MigrationEquivalenceError(
            f"post-image lesson numbers differ from pre-image "
            f"(missing={missing}, extra={extra})"
        )

    for pre in pre_lessons:
        post = post_by_num[pre.number]
        if post.title != pre.title:
            raise MigrationEquivalenceError(
                f"lesson #{pre.number} title mismatch: "
                f"pre={pre.title!r}, post={post.title!r}"
            )
        if post.body_lines != pre.body_lines:
            raise MigrationEquivalenceError(
                f"lesson #{pre.number} body_lines mismatch: "
                f"pre={len(pre.body_lines)} lines, post={len(post.body_lines)} lines"
            )
        if post.tags != pre.tags:
            raise MigrationEquivalenceError(
                f"lesson #{pre.number} tags mismatch: "
                f"pre={pre.tags!r}, post={post.tags!r}"
            )

    post_violations = tuple(gate_violations(concat_stream))
    if set(post_violations) != set(pre_violations) or sorted(post_violations) != sorted(
        pre_violations
    ):
        pre_set = set(pre_violations)
        post_set = set(post_violations)
        dropped = sorted(pre_set - post_set)
        added = sorted(post_set - pre_set)
        raise MigrationEquivalenceError(
            f"post-image gate violation set differs from pre-image "
            f"(pre={len(pre_violations)}, post={len(post_violations)}, "
            f"dropped={dropped[:5]}, added={added[:5]})"
        )

    return post_violations


def build_migration(
    text: str,
    *,
    ceiling: int = lessons_corpus.SINGLE_READ_CEILING,
) -> MigrationPlan:
    """Build all migration outputs in memory and verify pre/post equivalence."""
    if ceiling <= 0:
        raise ValueError(f"ceiling must be positive, got {ceiling}")

    preamble, spans = extract_lesson_spans(text)
    for line in preamble.splitlines():
        if _INDEX_LINE_PREFIX_RE.match(line):
            raise MigrationRoutingError(
                f"preamble contains an index-shaped line that would corrupt "
                f"the sharded index: {line!r}"
            )

    pre_lessons = tuple(span.lesson for span in spans)
    pre_total_bytes = len(text.encode("utf-8"))
    pre_violations = tuple(gate_violations(text))

    by_family: dict[str, list[LessonSpan]] = {}
    for span in spans:
        key = route_lesson(span.lesson)
        by_family.setdefault(key, []).append(span)

    shards: list[ShardFile] = []
    assigned_shard: dict[int, str] = {}
    for family_key in sorted(by_family, key=lessons_corpus.family_sort_key):
        group = by_family[family_key]
        parts = lessons_corpus.plan_subshards(
            [span.raw_bytes for span in group],
            ceiling=ceiling,
        )
        multi = len(parts) > 1
        for part_idx, lesson_indices in enumerate(parts, start=1):
            filename = (
                f"family-{family_key}{part_idx}.md"
                if multi
                else f"family-{family_key}.md"
            )
            part_spans = [group[i] for i in lesson_indices]
            shard_text = "".join(span.raw_text for span in part_spans)
            shard_bytes = len(shard_text.encode("utf-8"))
            shards.append(
                ShardFile(
                    filename=filename,
                    family_key=family_key,
                    part_number=part_idx if multi else None,
                    text=shard_text,
                    byte_size=shard_bytes,
                    lesson_count=len(part_spans),
                    under_ceiling=shard_bytes < ceiling,
                )
            )
            for span in part_spans:
                assigned_shard[span.lesson.number] = filename

    index_lines: list[str] = []
    for span in spans:
        shard_name = assigned_shard[span.lesson.number]
        if span.lesson.title:
            index_lines.append(
                f"#{span.lesson.number}: {span.lesson.title} ({shard_name})\n"
            )
        else:
            index_lines.append(f"#{span.lesson.number}: ({shard_name})\n")
    index_text = preamble + "".join(index_lines)
    index_bytes = len(index_text.encode("utf-8"))

    shards_tuple = tuple(shards)
    post_violations = verify_equivalence(pre_lessons, shards_tuple, pre_violations)
    post_total_bytes = index_bytes + sum(s.byte_size for s in shards_tuple)

    return MigrationPlan(
        preamble=preamble,
        pre_lessons=pre_lessons,
        pre_total_bytes=pre_total_bytes,
        pre_violations=pre_violations,
        index_text=index_text,
        index_bytes=index_bytes,
        index_under_ceiling=index_bytes < ceiling,
        shards=shards_tuple,
        post_total_bytes=post_total_bytes,
        post_violations=post_violations,
        ceiling=ceiling,
    )


def resolve_targets(target: str | os.PathLike[str]) -> tuple[Path, Path, Path]:
    """Resolve ``(root_dir, corpus_file, lessons_dir)`` from a corpus file or
    corpus root directory (matching ``lessons_corpus`` path resolution).
    """
    path = Path(target)
    if path.name == lessons_corpus.CORPUS_FILENAME:
        root_dir = path.parent
    elif path.is_file():
        raise ValueError(
            f"expected a directory or {lessons_corpus.CORPUS_FILENAME}, "
            f"got other file: {path}"
        )
    else:
        root_dir = path
    corpus_file = root_dir / lessons_corpus.CORPUS_FILENAME
    lessons_dir = root_dir / lessons_corpus.LESSONS_DIR_NAME
    return root_dir, corpus_file, lessons_dir


def _parse_porcelain_z(raw: str) -> list[tuple[str, str]]:
    """Parse ``git status --porcelain -z`` output into ``(status, path)`` pairs.

    For rename/copy entries (``R`` or ``C`` in status), emits both the new path
    and the original path so renames into or out of the write scope are caught.
    """
    tokens = raw.split("\0")
    entries: list[tuple[str, str]] = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if len(tok) < 4:
            i += 1
            continue
        status = tok[:2]
        path = tok[3:]
        entries.append((status, path))
        if ("R" in status or "C" in status) and i + 1 < len(tokens):
            orig = tokens[i + 1]
            if orig:
                entries.append((status, orig))
            i += 2
        else:
            i += 1
    return entries


def _path_in_write_scope(rel_path: str, corpus_rel: str, lessons_rel: str) -> bool:
    """Return True iff repo-relative ``rel_path`` intersects the write scope.

    The corpus's atomic-write ``.tmp`` sibling counts as in-scope: a leftover
    from an interrupted write would otherwise survive the clean check and fail
    the flip's final corpus write with ``O_EXCL`` after the shards are rewritten.
    """
    norm = rel_path.rstrip("/")
    return (
        norm == corpus_rel
        or norm == corpus_rel + ".tmp"
        or norm == lessons_rel
        or norm.startswith(lessons_rel + "/")
    )


def check_git_clean_write_scope(
    corpus_file: Path, lessons_dir: Path
) -> tuple[Path, str, str]:
    """Refuse unless ``git status --porcelain`` over the write scope
    (the corpus file plus the ``lessons/`` directory) is clean.

    A non-git directory is refused because the recovery procedure assumes git.
    """
    corpus_abs = corpus_file.resolve()
    lessons_abs = lessons_dir.resolve()
    try:
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(corpus_abs.parent),
            capture_output=True,
            text=True,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise DirtyTreeError(
            f"unable to run git to verify clean write scope: {exc}"
        ) from exc
    if top.returncode != 0 or not top.stdout.strip():
        raise DirtyTreeError(
            f"target {corpus_abs} is not inside a git repository; refusing to "
            "write because recovery relies on git checkout"
        )

    repo_root = Path(top.stdout.strip()).resolve()
    try:
        corpus_rel = corpus_abs.relative_to(repo_root).as_posix()
        lessons_rel = lessons_abs.relative_to(repo_root).as_posix().rstrip("/")
    except ValueError as exc:
        raise DirtyTreeError(
            f"write scope ({corpus_abs}, {lessons_abs}) is outside git "
            f"repository root {repo_root}"
        ) from exc

    try:
        st = subprocess.run(
            ["git", "status", "--porcelain", "-z", "--untracked-files=all"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise DirtyTreeError(
            f"unable to run git status over write scope: {exc}"
        ) from exc
    if st.returncode != 0:
        raise DirtyTreeError(
            f"git status failed (exit {st.returncode}): {st.stderr.strip()}"
        )

    dirty_hits: list[str] = []
    for status, rel_path in _parse_porcelain_z(st.stdout):
        if _path_in_write_scope(rel_path, corpus_rel, lessons_rel):
            dirty_hits.append(f"{status} {rel_path}")

    if dirty_hits:
        raise DirtyTreeError(
            "refusing to migrate: uncommitted or untracked changes inside the "
            f"write scope ({corpus_rel}, {lessons_rel}/). Commit, stash, or "
            "clean these paths first: " + ", ".join(dirty_hits)
        )

    return repo_root, corpus_rel, lessons_rel


def _display_relpath(path: Path, fallback: str) -> str:
    """Return a git-repo-relative POSIX path when inside a git repo, else fallback."""
    abs_path = path.resolve()
    probe = abs_path if abs_path.is_dir() else abs_path.parent
    if not probe.is_dir():
        return fallback
    try:
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(probe),
            capture_output=True,
            text=True,
            check=False,
        )
        if top.returncode == 0 and top.stdout.strip():
            return abs_path.relative_to(Path(top.stdout.strip()).resolve()).as_posix()
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return path.as_posix()


def format_no_concurrency_affirmation(
    corpus_rel: str = CANONICAL_CORPUS_REL,
) -> str:
    """Format the no-concurrency affirmation requiring no active learn run."""
    return (
        "No-concurrency affirmation: no active learn run may execute "
        f"concurrently while sharding {corpus_rel}."
    )


def format_recovery_procedure(
    corpus_rel: str = CANONICAL_CORPUS_REL,
    lessons_rel: str = CANONICAL_LESSONS_REL,
) -> str:
    """Format the mid-write recovery procedure citing lessons_migrate discipline."""
    return (
        "Recovery procedure (lessons_migrate recovery discipline): "
        f"restore the corpus with `git checkout -- {corpus_rel}` "
        "(run from the repository root; the pathspec is repo-relative), "
        f"then remove the untracked `{lessons_rel}` contents "
        f"(and remove the empty `{lessons_rel}` directory to return to the "
        "pure legacy layout). If a leftover "
        f"`{corpus_rel}.tmp` from an interrupted write remains, remove it too."
    )


def format_report(
    plan: MigrationPlan,
    *,
    corpus_rel: str,
    lessons_rel: str,
    dry_run: bool = False,
    include_affirmation: bool = True,
) -> str:
    """Format the measured before and after record."""
    before_verdict = "OK" if plan.pre_total_bytes < plan.ceiling else "OVER"
    index_verdict = "OK" if plan.index_under_ceiling else "OVER"
    shards_bytes = plan.post_total_bytes - plan.index_bytes

    lines: list[str] = []
    if include_affirmation:
        lines.append(format_no_concurrency_affirmation(corpus_rel))
    if dry_run:
        lines.append("Mode: DRY RUN (no files written)")
    lines.extend(
        [
            f"Before: {plan.pre_total_bytes} total bytes, "
            f"{len(plan.pre_lessons)} lessons, "
            f"ceiling verdict {before_verdict} (ceiling {plan.ceiling}), "
            f"pre-image violations={len(plan.pre_violations)}",
            f"After: {plan.post_total_bytes} total bytes "
            f"(index {plan.index_bytes} + shards {shards_bytes}), "
            f"{len(plan.pre_lessons)} lessons across {len(plan.shards)} shard(s), "
            f"post-image violations={len(plan.post_violations)} (equivalent)",
            f"Files (single-read ceiling {plan.ceiling} bytes):",
            f"  {corpus_rel}: {plan.index_bytes} bytes "
            f"(index, {len(plan.pre_lessons)} entries) [{index_verdict}]",
        ]
    )
    for shard in plan.shards:
        verdict = "OK" if shard.under_ceiling else "OVER"
        lines.append(
            f"  {lessons_rel}/{shard.filename}: {shard.byte_size} bytes "
            f"({shard.lesson_count} lessons) [{verdict}]"
        )
    lines.append(
        f"Gate violations: pre-image={len(plan.pre_violations)}, "
        f"post-image={len(plan.post_violations)} (equivalent)"
    )
    lines.append(format_recovery_procedure(corpus_rel, lessons_rel))
    return "\n".join(lines)


def write_migration(
    plan: MigrationPlan,
    corpus_file: Path,
    lessons_dir: Path,
    *,
    corpus_rel: str,
    lessons_rel: str,
    writer: Callable[[str, str], None] = lessons_corpus.atomic_write_text,
) -> list[Path]:
    """Write shard files FIRST, then replace the corpus file with the index
    SECOND, via ``lessons_corpus.atomic_write_text``.

    On mid-write failure, emits the recovery procedure to stderr citing
    ``lessons_migrate`` recovery discipline and raises ``MigrationError``.
    """
    written: list[Path] = []
    try:
        lessons_dir.mkdir(parents=True, exist_ok=True)
        for shard in plan.shards:
            target = lessons_dir / shard.filename
            writer(str(target), shard.text)
            written.append(target)
        writer(str(corpus_file), plan.index_text)
        written.append(corpus_file)
    except BaseException as exc:
        recovery = format_recovery_procedure(corpus_rel, lessons_rel)
        sys.stderr.write(
            f"lessons_shard: mid-write failure after {len(written)} file(s): "
            f"{exc}\n{recovery}\n"
        )
        if isinstance(exc, Exception):
            raise MigrationError(
                f"mid-write failure after {len(written)} file(s): {exc}. "
                f"{recovery}"
            ) from exc
        raise
    return written


def run_migration(
    target: str | os.PathLike[str],
    *,
    dry_run: bool = False,
    ceiling: int = lessons_corpus.SINGLE_READ_CEILING,
    writer: Callable[[str, str], None] = lessons_corpus.atomic_write_text,
) -> MigrationPlan:
    """Execute the one-shot migration (or ``--dry-run`` preview) on ``target``."""
    if ceiling <= 0:
        raise ValueError(f"ceiling must be positive, got {ceiling}")
    if ceiling > lessons_corpus.SINGLE_READ_CEILING:
        raise ValueError(
            f"requested ceiling {ceiling} exceeds the loader single-read "
            f"ceiling {lessons_corpus.SINGLE_READ_CEILING}; sharding above it "
            "would emit files the loader itself flags OVER"
        )

    _root_dir, corpus_file, lessons_dir = resolve_targets(target)
    if not corpus_file.is_file():
        raise ValueError(f"corpus file not found: {corpus_file}")

    corpus_rel = CANONICAL_CORPUS_REL
    lessons_rel = CANONICAL_LESSONS_REL
    if not dry_run:
        _repo_root, corpus_rel, lessons_rel = check_git_clean_write_scope(
            corpus_file, lessons_dir
        )
        if lessons_dir.is_symlink():
            raise MigrationRoutingError(
                f"refusing to write into symlinked lessons directory: {lessons_dir}"
            )
        if lessons_dir.exists():
            if not lessons_dir.is_dir():
                raise MigrationRoutingError(
                    f"lessons path exists and is not a directory: {lessons_dir}"
                )
            existing = sorted(p.name for p in lessons_dir.iterdir())
            if existing:
                raise MigrationRoutingError(
                    f"lessons directory {lessons_dir} already exists and is "
                    f"non-empty ({existing[:5]}); corpus may already be sharded"
                )
    else:
        corpus_rel = _display_relpath(corpus_file, CANONICAL_CORPUS_REL)
        lessons_rel = _display_relpath(lessons_dir, CANONICAL_LESSONS_REL)

    corpus_text = corpus_file.read_text(encoding="utf-8")
    plan = build_migration(corpus_text, ceiling=ceiling)

    print(format_no_concurrency_affirmation(corpus_rel))
    if not dry_run:
        write_migration(
            plan,
            corpus_file,
            lessons_dir,
            corpus_rel=corpus_rel,
            lessons_rel=lessons_rel,
            writer=writer,
        )

    print(
        format_report(
            plan,
            corpus_rel=corpus_rel,
            lessons_rel=lessons_rel,
            dry_run=dry_run,
            include_affirmation=False,
        )
    )
    return plan


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for the one-shot migration runner."""
    parser = argparse.ArgumentParser(
        prog="lessons_shard.py",
        description=(
            "One-shot migration runner: family-shard the lessons corpus "
            "behind a slim numbered index."
        ),
    )
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="run hermetic fixture selftest (never reads or writes the real corpus)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="build outputs, verify equivalence, and print the measured record without writing",
    )
    parser.add_argument(
        "--ceiling",
        type=int,
        default=lessons_corpus.SINGLE_READ_CEILING,
        help=f"single-read byte ceiling (default: {lessons_corpus.SINGLE_READ_CEILING})",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=DEFAULT_CORPUS_TARGET,
        help=f"corpus file or corpus root directory (default: {DEFAULT_CORPUS_TARGET})",
    )
    try:
        ns = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        return int(code) if isinstance(code, int) else 2

    if ns.selftest:
        return selftest()

    if ns.ceiling <= 0:
        sys.stderr.write(f"lessons_shard: --ceiling must be positive, got {ns.ceiling}\n")
        return 2

    try:
        run_migration(ns.target, dry_run=ns.dry_run, ceiling=ns.ceiling)
    except ValueError as exc:
        sys.stderr.write(f"lessons_shard: {exc}\n")
        return 2
    except MigrationError as exc:
        sys.stderr.write(f"lessons_shard: {exc}\n")
        return 1
    return 0


# --------------------------------------------------------------------------- #
# Hermetic self-test (temp dirs only; NEVER touches the real corpus).
# --------------------------------------------------------------------------- #
def _selftest_check(label: str, condition: bool, detail: str = "") -> bool:
    if condition:
        print(f"PASS: {label}")
    else:
        print(f"FAIL: {label}" + (f" - {detail}" if detail else ""))
    return condition


def _init_scratch_git_repo(repo_root: Path, corpus_text: str) -> tuple[Path, Path]:
    """Create a clean scratch git repository with a committed legacy corpus."""
    corpus_file = repo_root / CANONICAL_CORPUS_REL
    lessons_dir = repo_root / CANONICAL_LESSONS_REL
    corpus_file.parent.mkdir(parents=True, exist_ok=True)
    corpus_file.write_text(corpus_text, encoding="utf-8")
    (repo_root / "README.md").write_text("# Scratch repo\n", encoding="utf-8")
    subprocess.run(
        ["git", "init", "-q"],
        cwd=str(repo_root),
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "add", CANONICAL_CORPUS_REL, "README.md"],
        cwd=str(repo_root),
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "commit",
            "-q",
            "-m",
            "seed corpus",
        ],
        cwd=str(repo_root),
        check=True,
        capture_output=True,
    )
    return corpus_file, lessons_dir


_MIXED_CORPUS_FIXTURE = (
    "# Development lessons\n"
    "\n"
    "Introductory preamble kept verbatim.\n"
    "\n"
    "## 6. Alpha rule\n"
    "**Principle:** Family A (alpha reason)\n"
    "Alpha line 1.\n"
    "\n"
    "## 7. Beta (paren) rule\n"
    "```markdown\n"
    "**Principle:** Family H (decoy inside fence)\n"
    "```\n"
    "**Principle:** Family B (real outside fence)\n"
    "Beta line 1.\n"
    "\n"
    "## 8. Unbalanced fence opener\n"
    "**Principle:** Family A (fence opener)\n"
    "```python\n"
    "unclosed = True\n"
    "## 9. Tagless rule after unbalanced fence\n"
    "No principle tag on this lesson.\n"
    "\n"
    "## 10. Out-of-vocabulary tag rule\n"
    "**Principle:** Family 17 (odd token preserved verbatim)\n"
    "Odd tag body.\n"
    "\n"
    "## 11. Excluded process rule\n"
    "**Principle:** Family excluded (process-only)\n"
    "Excluded body.\n"
    "\n"
    "## 12. Explicit unclassified rule\n"
    "**Principle:** Family unclassified (explicit)\n"
    "Explicit unclassified body.\n"
    "\n"
    "## 13. Last lesson without trailing newline\n"
    "**Principle:** Family H (trailing eof test)\n"
    "Final line without newline"
)


def selftest() -> int:
    """Hermetic fixture-only selftest covering every Task 2 checklist box."""
    all_ok = True

    def check(label: str, cond: bool, detail: str = "") -> None:
        nonlocal all_ok
        all_ok = _selftest_check(label, cond, detail) and all_ok

    def expect_error(label: str, exc_type: type, thunk) -> str:
        try:
            thunk()
        except exc_type as exc:
            check(label, True)
            return str(exc)
        except Exception as exc:  # noqa: BLE001 - selftest boundary
            check(
                label,
                False,
                f"raised {type(exc).__name__}, expected {exc_type.__name__}: {exc}",
            )
            return ""
        check(label, False, f"no {exc_type.__name__} raised")
        return ""

    # ---- 1. Core build, routing, verbatim spans, index order, loader round-trip ----
    try:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_basic"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            pre_lessons = list(lessons_corpus.iter_lessons(_MIXED_CORPUS_FIXTURE))
            pre_violations = gate_violations(_MIXED_CORPUS_FIXTURE)

            buf_out = io.StringIO()
            buf_err = io.StringIO()
            with redirect_stdout(buf_out), redirect_stderr(buf_err):
                rc = main([str(corpus_file)])
            out_text = buf_out.getvalue()

            check("basic: main exits 0 on clean scratch repo", rc == 0, buf_err.getvalue())
            check("basic: lessons directory created", lessons_dir.is_dir())
            shard_names = sorted(p.name for p in lessons_dir.glob("*.md"))
            check(
                "basic: expected shard files emitted",
                shard_names
                == [
                    "family-a.md",
                    "family-b.md",
                    "family-excluded.md",
                    "family-h.md",
                    "family-unclassified.md",
                ],
                str(shard_names),
            )
            check(
                "basic: every shard ends with a newline",
                all(
                    (lessons_dir / name).read_text(encoding="utf-8").endswith("\n")
                    for name in shard_names
                ),
            )

            # Verify Task 1 loader reads the migrated output cleanly.
            entries = lessons_corpus.read_index(corpus_file.parent)
            check(
                "basic: index entries preserve lesson order [6..13]",
                [e.number for e in entries.values()] == [6, 7, 8, 9, 10, 11, 12, 13],
                str([e.number for e in entries.values()]),
            )
            check(
                "basic: index preserves preamble verbatim",
                corpus_file.read_text(encoding="utf-8").startswith(
                    "# Development lessons\n\nIntroductory preamble kept verbatim.\n\n#6: "
                ),
            )
            check(
                "basic: #7 inner parenthetical kept and rightmost shard is family-b.md",
                entries[7].title == "Beta (paren) rule"
                and entries[7].shard == "family-b.md",
                str(entries[7]),
            )
            check(
                "basic: #9 tagless + #10 out-of-vocab + #12 explicit route to unclassified",
                entries[9].shard == "family-unclassified.md"
                and entries[10].shard == "family-unclassified.md"
                and entries[12].shard == "family-unclassified.md",
                str((entries[9], entries[10], entries[12])),
            )
            loaded_all = lessons_corpus.load_all(corpus_file.parent)
            check(
                "basic: load_all reproduces pre-image lessons identically",
                loaded_all == pre_lessons,
                f"pre={len(pre_lessons)} post={len(loaded_all)}",
            )
            odd_lesson = lessons_corpus.load_lesson(corpus_file.parent, 10)
            check(
                "basic: out-of-vocabulary tag line preserved verbatim",
                "**Principle:** Family 17 (odd token preserved verbatim)"
                in odd_lesson.body_lines,
                str(odd_lesson.body_lines),
            )
            check(
                "basic: pre-image violations had untagged (#9) and invalid-family (#10)",
                sorted(pre_violations) == ["UL#10: invalid-family", "UL#9: untagged"],
                str(pre_violations),
            )

            # ---- 2. Report record & no-concurrency affirmation ----
            check(
                "report: prints no-concurrency affirmation requiring no active learn run",
                "no active learn run" in out_text.lower(),
                out_text,
            )
            # Exact report record, derived from the files actually on disk so a
            # deleted field, a hardcoded verdict, or a wrong byte count fails.
            index_bytes_disk = len(corpus_file.read_bytes())
            shard_bytes_disk: dict[str, int] = {}
            shard_counts_disk: dict[str, int] = {}
            for shard_path in sorted(lessons_dir.glob("*.md")):
                shard_text_disk = shard_path.read_text(encoding="utf-8")
                shard_bytes_disk[shard_path.name] = len(
                    shard_text_disk.encode("utf-8")
                )
                shard_counts_disk[shard_path.name] = len(
                    list(lessons_corpus.iter_lessons(shard_text_disk))
                )
            shards_total_disk = sum(shard_bytes_disk.values())
            fixture_bytes = len(_MIXED_CORPUS_FIXTURE.encode("utf-8"))
            expected_lines = [
                f"Before: {fixture_bytes} total bytes, "
                f"{len(pre_lessons)} lessons, ceiling verdict OK "
                f"(ceiling {lessons_corpus.SINGLE_READ_CEILING}), "
                f"pre-image violations={len(pre_violations)}",
                f"After: {index_bytes_disk + shards_total_disk} total bytes "
                f"(index {index_bytes_disk} + shards {shards_total_disk}), "
                f"{len(pre_lessons)} lessons across {len(shard_bytes_disk)} shard(s), "
                f"post-image violations={len(pre_violations)} (equivalent)",
                f"  docs/maintenance/development_lessons.md: {index_bytes_disk} bytes "
                f"(index, {len(pre_lessons)} entries) [OK]",
            ]
            for name, size in shard_bytes_disk.items():
                verdict = "OK" if size < lessons_corpus.SINGLE_READ_CEILING else "OVER"
                expected_lines.append(
                    f"  docs/maintenance/lessons/{name}: {size} bytes "
                    f"({shard_counts_disk[name]} lessons) [{verdict}]"
                )
            check(
                "report: exact before/after record, per-file bytes, per-file verdicts",
                all(line in out_text for line in expected_lines),
                out_text,
            )

        # Also verify passing the corpus root directory (not just the file path).
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_root_arg"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            buf_out = io.StringIO()
            buf_err = io.StringIO()
            with redirect_stdout(buf_out), redirect_stderr(buf_err):
                rc = main([str(corpus_file.parent)])
            check(
                "basic: root-dir target argument succeeds",
                rc == 0 and lessons_dir.is_dir() and len(lessons_corpus.load_all(corpus_file.parent)) == 8,
                buf_err.getvalue(),
            )

        # Verify line-offset byte spans match UTF-8 byte slices verbatim (incl. multibyte).
        utf8_corpus = (
            "# Header caf\u00e9\n\n"
            "## 1. First caf\u00e9\n"
            "**Principle:** Family A (r\u00e9sum\u00e9)\n"
            "Body with multibyte: \u03b1\u03b2\u03b3.\n"
            "## 2. Second\n"
            "**Principle:** Family B (ascii)\n"
            "Plain body.\n"
        )
        utf8_bytes = utf8_corpus.encode("utf-8")
        _pre, utf8_spans = extract_lesson_spans(utf8_corpus)
        check(
            "spans: UTF-8 byte offsets reproduce original byte slices verbatim",
            len(utf8_spans) == 2
            and all(
                utf8_bytes[s.start_byte : s.end_byte].decode("utf-8") == s.raw_text
                and s.raw_bytes == s.end_byte - s.start_byte
                for s in utf8_spans
            ),
            str([(s.start_byte, s.end_byte, s.raw_bytes) for s in utf8_spans]),
        )
    except Exception as exc:  # noqa: BLE001
        check("basic_migration_and_routing: unexpected exception", False, repr(exc))

    # ---- 3. Sub-sharding via plan_subshards (10+ numeric parts + oversized verdict) ----
    try:
        h_blocks = [
            f"## {i}. H item {i}\n"
            f"**Principle:** Family H (part test {i})\n"
            f"{'x' * 70}\n"
            for i in range(1, 22)
        ]
        subshard_corpus = "# Sub-shard fixture\n\n" + "".join(h_blocks)
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_sub"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, subshard_corpus)
            # Each lesson is ~135 bytes; ceiling=300 fits 2 lessons per part -> 11 parts (h1..h11).
            buf_out = io.StringIO()
            with redirect_stdout(buf_out):
                plan = run_migration(corpus_file, ceiling=300)
            part_names = [s.filename for s in plan.shards]
            check(
                "subshard: 11 numeric parts h1..h11 (no unnumbered family-h.md)",
                part_names == [f"family-h{n}.md" for n in range(1, 12)]
                and not (lessons_dir / "family-h.md").exists(),
                str(part_names),
            )
            check(
                "subshard: every sub-shard strictly under ceiling 300",
                all(s.byte_size < 300 and s.under_ceiling for s in plan.shards),
                str([(s.filename, s.byte_size) for s in plan.shards]),
            )
            loaded_h = lessons_corpus.load_family(corpus_file.parent, "H")
            check(
                "subshard: load_family reads h1..h11 in numeric lesson order [1..21]",
                [l.number for l in loaded_h] == list(range(1, 22)),
                str([l.number for l in loaded_h]),
            )

        # Oversized single lesson surfaces OVER ceiling verdict.
        oversized_corpus = (
            "## 1. Huge single lesson\n"
            "**Principle:** Family C (oversized)\n"
            + ("y" * 400)
            + "\n"
        )
        plan_over = build_migration(oversized_corpus, ceiling=200)
        over_report = format_report(
            plan_over,
            corpus_rel=CANONICAL_CORPUS_REL,
            lessons_rel=CANONICAL_LESSONS_REL,
        )
        over_shard = plan_over.shards[0]
        check(
            "subshard: oversized single lesson forms one part marked OVER",
            len(plan_over.shards) == 1
            and not over_shard.under_ceiling
            and f"  {CANONICAL_LESSONS_REL}/{over_shard.filename}: "
            f"{over_shard.byte_size} bytes (1 lessons) [OVER]" in over_report
            and f": {plan_over.index_bytes} bytes (index, 1 entries) [OK]"
            in over_report
            and "ceiling verdict OVER (ceiling 200)" in over_report,
            over_report,
        )
    except Exception as exc:  # noqa: BLE001
        check("subshard_greedy_split: unexpected exception", False, repr(exc))

    # ---- 4. Multi-legal-tag & duplicate-number loud refusals ----
    try:
        multi_tag_corpus = (
            "## 42. Ambiguous lesson\n"
            "**Principle:** Family A (first)\n"
            "**Principle:** Family B (second)\n"
            "body\n"
        )
        msg = expect_error(
            "routing: multi-legal-tag lesson fails loud",
            MigrationRoutingError,
            lambda: build_migration(multi_tag_corpus),
        )
        check("routing: multi-legal-tag error names lesson #42", "#42" in msg, msg)

        dup_corpus = (
            "## 5. First five\n"
            "**Principle:** Family A (r)\n"
            "## 5. Duplicate five\n"
            "**Principle:** Family B (r)\n"
        )
        msg = expect_error(
            "routing: duplicate lesson number fails loud",
            MigrationRoutingError,
            lambda: build_migration(dup_corpus),
        )
        check("routing: duplicate error names lesson #5", "#5" in msg, msg)
    except Exception as exc:  # noqa: BLE001
        check("routing_loud_refusals: unexpected exception", False, repr(exc))

    # ---- 5. Equivalence check mismatch aborts with both surfaces untouched ----
    try:
        base_plan = build_migration(_MIXED_CORPUS_FIXTURE)

        def _retext(shard: ShardFile, new_text: str) -> ShardFile:
            return replace(shard, text=new_text)

        # 5a: Tamper shard body_lines -> MigrationEquivalenceError.
        tampered_shards = list(base_plan.shards)
        s0 = tampered_shards[0]
        tampered_shards[0] = ShardFile(
            filename=s0.filename,
            family_key=s0.family_key,
            part_number=s0.part_number,
            text=s0.text.replace("Alpha line 1.", "CORRUPTED line 1."),
            byte_size=s0.byte_size,
            lesson_count=s0.lesson_count,
            under_ceiling=s0.under_ceiling,
        )
        msg = expect_error(
            "equivalence: body_lines mismatch raises MigrationEquivalenceError",
            MigrationEquivalenceError,
            lambda: verify_equivalence(
                base_plan.pre_lessons,
                tuple(tampered_shards),
                base_plan.pre_violations,
            ),
        )
        check("equivalence: body mismatch names lesson #6", "#6" in msg, msg)

        # 5b: Tamper pre_violations set -> gate violation-set mismatch aborts.
        msg = expect_error(
            "equivalence: violation-set mismatch raises MigrationEquivalenceError",
            MigrationEquivalenceError,
            lambda: verify_equivalence(
                base_plan.pre_lessons,
                base_plan.shards,
                ("UL#9: untagged",),
            ),
        )
        check(
            "equivalence: violation mismatch names violation drift",
            "violation" in msg.lower(),
            msg,
        )

        # 5c: Extra validly-tagged lesson leaked into a shard -> numbers differ.
        leaked = base_plan.shards[0]
        extra_block = (
            "## 15. Extra leaked lesson\n"
            "**Principle:** Family A (leak)\n"
            "Leaked body.\n"
        )
        msg = expect_error(
            "equivalence: extra lesson in shard raises MigrationEquivalenceError",
            MigrationEquivalenceError,
            lambda: verify_equivalence(
                base_plan.pre_lessons,
                (_retext(leaked, leaked.text + extra_block),) + base_plan.shards[1:],
                base_plan.pre_violations,
            ),
        )
        check("equivalence: extra lesson names extra=[15]", "extra=[15]" in msg, msg)

        # 5d: Dropped lesson (#6 block removed from its shard).
        drop_block = (
            "## 6. Alpha rule\n"
            "**Principle:** Family A (alpha reason)\n"
            "Alpha line 1.\n"
            "\n"
        )
        dropped = base_plan.shards[0]
        msg = expect_error(
            "equivalence: dropped lesson raises MigrationEquivalenceError",
            MigrationEquivalenceError,
            lambda: verify_equivalence(
                base_plan.pre_lessons,
                (_retext(dropped, dropped.text.replace(drop_block, "")),)
                + base_plan.shards[1:],
                base_plan.pre_violations,
            ),
        )
        check("equivalence: dropped lesson names missing=[6]", "missing=[6]" in msg, msg)

        # 5e: Duplicate lesson number across two shards.
        dup_shard = base_plan.shards[1]
        msg = expect_error(
            "equivalence: duplicate lesson number raises MigrationEquivalenceError",
            MigrationEquivalenceError,
            lambda: verify_equivalence(
                base_plan.pre_lessons,
                base_plan.shards[:1]
                + (_retext(dup_shard, dup_shard.text + drop_block),)
                + base_plan.shards[2:],
                base_plan.pre_violations,
            ),
        )
        check(
            "equivalence: duplicate names post-image duplicate #6",
            "duplicate lesson #6" in msg,
            msg,
        )

        # 5f: Mutated title survives into a shard.
        titled = base_plan.shards[0]
        msg = expect_error(
            "equivalence: mutated title raises MigrationEquivalenceError",
            MigrationEquivalenceError,
            lambda: verify_equivalence(
                base_plan.pre_lessons,
                (
                    _retext(
                        titled,
                        titled.text.replace("## 6. Alpha rule", "## 6. Renamed rule"),
                    ),
                )
                + base_plan.shards[1:],
                base_plan.pre_violations,
            ),
        )
        check(
            "equivalence: title mismatch names lesson #6",
            "#6" in msg and "title mismatch" in msg,
            msg,
        )

        # 5g: Final shard missing its trailing newline.
        last = base_plan.shards[-1]
        no_nl = last.text.rstrip("\n")
        msg = expect_error(
            "equivalence: shard without trailing newline raises",
            MigrationEquivalenceError,
            lambda: verify_equivalence(
                base_plan.pre_lessons,
                base_plan.shards[:-1] + (_retext(last, no_nl),),
                base_plan.pre_violations,
            ),
        )
        check(
            "equivalence: newline refusal names the shard",
            last.filename in msg and "trailing newline" in msg,
            msg,
        )

        # Refusals guarding the build: preamble index line, empty corpus.
        msg = expect_error(
            "refusal: preamble index-shaped line raises MigrationRoutingError",
            MigrationRoutingError,
            lambda: build_migration(
                _MIXED_CORPUS_FIXTURE.replace(
                    "# Development lessons",
                    "# Development lessons\n#5: family-fake.md (planted index line)",
                )
            ),
        )
        check(
            "refusal: preamble index line names the corrupting line",
            "#5: family-fake.md" in msg,
            msg,
        )
        msg = expect_error(
            "refusal: zero-lesson corpus raises MigrationRoutingError",
            MigrationRoutingError,
            lambda: build_migration("# Empty header\n\nNo lessons here.\n"),
        )
        check(
            "refusal: empty corpus names the refusal",
            "zero ## N. lessons" in msg,
            msg,
        )

        # 5h: End-to-end equivalence-mismatch abort via main() leaves both surfaces untouched.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_equiv_abort"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            before_bytes = corpus_file.read_bytes()
            real_gate = gate_violations
            call_count = 0

            def drifting_gate(text: str) -> list[str]:
                nonlocal call_count
                call_count += 1
                res = real_gate(text)
                if call_count == 2:
                    return res + ["UL#999: untagged"]
                return res

            globals()["gate_violations"] = drifting_gate
            try:
                buf_err = io.StringIO()
                with redirect_stderr(buf_err):
                    rc = main([str(corpus_file)])
            finally:
                globals()["gate_violations"] = real_gate
            check(
                "equivalence end-to-end abort: exit 1, corpus untouched, lessons dir absent",
                rc == 1
                and "violation" in buf_err.getvalue().lower()
                and corpus_file.read_bytes() == before_bytes
                and not lessons_dir.exists(),
                buf_err.getvalue(),
            )
    except Exception as exc:  # noqa: BLE001
        check("equivalence_mismatch: unexpected exception", False, repr(exc))

    # ---- 6. Atomic write order (shards before index) & mid-write recovery ----
    try:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_order"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            written: list[Path] = []

            def recording_writer(path_str: str, text: str) -> None:
                written.append(Path(path_str).resolve())
                lessons_corpus.atomic_write_text(path_str, text)

            buf_out = io.StringIO()
            with redirect_stdout(buf_out):
                run_migration(corpus_file, writer=recording_writer)
            check(
                "write-order: every shard is written strictly before the index",
                len(written) >= 2
                and written[-1] == corpus_file.resolve()
                and all(p.parent == lessons_dir.resolve() for p in written[:-1]),
                str([p.name for p in written]),
            )

        # Simulate mid-write crash on 2nd shard: index stays untouched, recovery printed,
        # and executing the recovery procedure restores the legacy corpus cleanly.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_midwrite"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            pre_bytes = corpus_file.read_bytes()
            calls = 0

            def failing_writer(path_str: str, text: str) -> None:
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("simulated disk full on shard 2")
                lessons_corpus.atomic_write_text(path_str, text)

            buf_out = io.StringIO()
            buf_err = io.StringIO()

            def failing_run() -> None:
                # Redirect only the runner's own output so expect_error's
                # PASS/FAIL line still reaches the real stdout.
                with redirect_stdout(buf_out), redirect_stderr(buf_err):
                    run_migration(corpus_file, writer=failing_writer)

            msg = expect_error(
                "mid-write failure: raises MigrationError",
                MigrationError,
                failing_run,
            )
            recovery_err = buf_err.getvalue()
            check(
                "mid-write failure: corpus file still untouched (shards wrote before index)",
                corpus_file.read_bytes() == pre_bytes,
            )
            check(
                "mid-write failure: stderr recovery cites git checkout and lessons contents",
                "git checkout -- docs/maintenance/development_lessons.md" in recovery_err
                and "docs/maintenance/lessons" in recovery_err
                and "lessons_migrate" in recovery_err,
                recovery_err,
            )
            check(
                "mid-write failure: MigrationError carries the recovery procedure",
                "git checkout -- docs/maintenance/development_lessons.md" in msg
                and "lessons_migrate" in msg,
                msg,
            )
            # Execute recovery: git checkout -- corpus, remove lessons contents.
            subprocess.run(
                ["git", "checkout", "--", CANONICAL_CORPUS_REL],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
            for child in list(lessons_dir.iterdir()):
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
            # Re-running the migration after emptying lessons/ succeeds cleanly.
            buf_out2 = io.StringIO()
            with redirect_stdout(buf_out2):
                rc_retry = main([str(corpus_file)])
            check(
                "mid-write recovery: re-run succeeds after emptying lessons/ contents",
                rc_retry == 0 and len(lessons_corpus.load_all(corpus_file.parent)) == 8,
            )
            # And removing the empty lessons/ dir returns to pure legacy mode.
            subprocess.run(
                ["git", "checkout", "--", CANONICAL_CORPUS_REL],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
            shutil.rmtree(lessons_dir)
            check(
                "mid-write recovery: pure legacy loader succeeds after removing lessons/",
                len(lessons_corpus.load_all(corpus_file.parent)) == 8,
            )
    except Exception as exc:  # noqa: BLE001
        check("atomic_write_order_and_recovery: unexpected exception", False, repr(exc))

    # ---- 7. Safety witness: dirty-tree refusal over write scope ----
    try:
        # 7a: Unstaged edit to development_lessons.md -> refuse loud, both untouched.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_dirty_unstaged"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            dirty_text = _MIXED_CORPUS_FIXTURE + "\n# uncommitted trailing edit\n"
            corpus_file.write_text(dirty_text, encoding="utf-8")
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc = main([str(corpus_file)])
            check(
                "dirty-tree (unstaged corpus): exit 1, loud error, both surfaces untouched",
                rc == 1
                and CANONICAL_CORPUS_REL in buf_err.getvalue()
                and corpus_file.read_text(encoding="utf-8") == dirty_text
                and not lessons_dir.exists(),
                buf_err.getvalue(),
            )

        # 7b: Staged edit to development_lessons.md -> refuse loud, both untouched.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_dirty_staged"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            dirty_text = _MIXED_CORPUS_FIXTURE + "\n# staged edit\n"
            corpus_file.write_text(dirty_text, encoding="utf-8")
            subprocess.run(
                ["git", "add", CANONICAL_CORPUS_REL],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc = main([str(corpus_file)])
            check(
                "dirty-tree (staged corpus): exit 1, names the dirty path, untouched",
                rc == 1
                and CANONICAL_CORPUS_REL in buf_err.getvalue()
                and corpus_file.read_text(encoding="utf-8") == dirty_text
                and not lessons_dir.exists(),
                buf_err.getvalue(),
            )

        # 7c: Untracked file inside docs/maintenance/lessons/ -> refuse loud, both untouched.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_dirty_lessons"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            pre_bytes = corpus_file.read_bytes()
            lessons_dir.mkdir(parents=True)
            stray = lessons_dir / "stray.md"
            stray.write_text("stray content\n", encoding="utf-8")
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc = main([str(corpus_file)])
            check(
                "dirty-tree (untracked file in lessons/): exit 1, both surfaces untouched",
                rc == 1
                and "docs/maintenance/lessons/stray.md" in buf_err.getvalue()
                and corpus_file.read_bytes() == pre_bytes
                and sorted(p.name for p in lessons_dir.iterdir()) == ["stray.md"],
                buf_err.getvalue(),
            )

        # 7d: Unrelated dirty file outside write scope (README.md) -> allowed.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_unrelated_dirty"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            (repo / "README.md").write_text("# modified outside write scope\n", encoding="utf-8")
            buf_out = io.StringIO()
            buf_err = io.StringIO()
            with redirect_stdout(buf_out), redirect_stderr(buf_err):
                rc = main([str(corpus_file)])
            check(
                "dirty-tree (outside write scope README.md): allowed, exits 0",
                rc == 0 and lessons_dir.is_dir(),
                buf_err.getvalue(),
            )

        # 7e: Non-git directory -> refuse loud, both surfaces untouched.
        with tempfile.TemporaryDirectory() as tmp:
            non_git = Path(tmp) / "not_a_repo"
            corpus_file = non_git / CANONICAL_CORPUS_REL
            lessons_dir = non_git / CANONICAL_LESSONS_REL
            corpus_file.parent.mkdir(parents=True)
            corpus_file.write_text(_MIXED_CORPUS_FIXTURE, encoding="utf-8")
            pre_bytes = corpus_file.read_bytes()
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc = main([str(corpus_file)])
            check(
                "dirty-tree (non-git directory): exit 1, names the cause, untouched",
                rc == 1
                and "not inside a git repository" in buf_err.getvalue()
                and corpus_file.read_bytes() == pre_bytes
                and not lessons_dir.exists(),
                buf_err.getvalue(),
            )

        # 7f: git mv INTO lessons/ (rename entry, new path in scope) -> refuse.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_gitmv_into"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            pre_bytes = corpus_file.read_bytes()
            (repo / "README.md").write_text("# rename me\n", encoding="utf-8")
            subprocess.run(
                ["git", "add", "README.md"],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [
                    "git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                    "commit", "-q", "-m", "init readme",
                ],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
            lessons_dir.mkdir(parents=True)  # git mv needs the destination dir
            subprocess.run(
                ["git", "mv", "README.md", "docs/maintenance/lessons/moved.md"],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc_mv = main([str(corpus_file)])
            check(
                "dirty-tree (git mv into lessons/): exit 1, names the renamed path",
                rc_mv == 1
                and "docs/maintenance/lessons/moved.md" in buf_err.getvalue()
                and corpus_file.read_bytes() == pre_bytes,
                buf_err.getvalue(),
            )

        # 7g: Leftover corpus .tmp residue from an interrupted write -> in scope.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_tmp_residue"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            pre_bytes = corpus_file.read_bytes()
            residue = Path(str(corpus_file) + ".tmp")
            residue.write_text("stale tmp residue\n", encoding="utf-8")
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc_tmp = main([str(corpus_file)])
            check(
                "dirty-tree (leftover corpus .tmp residue): exit 1, names the tmp path",
                rc_tmp == 1
                and "development_lessons.md.tmp" in buf_err.getvalue()
                and corpus_file.read_bytes() == pre_bytes
                and not lessons_dir.exists(),
                buf_err.getvalue(),
            )
    except Exception as exc:  # noqa: BLE001
        check("dirty_tree_refusal_witness: unexpected exception", False, repr(exc))

    # ---- 8. Dry-run writes nothing; re-run & CLI usage exit codes ----
    try:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo_dry_and_rerun"
            corpus_file, lessons_dir = _init_scratch_git_repo(repo, _MIXED_CORPUS_FIXTURE)
            pre_bytes = corpus_file.read_bytes()
            buf_out = io.StringIO()
            with redirect_stdout(buf_out):
                rc = main(["--dry-run", str(corpus_file)])
            check(
                "dry-run: exits 0, writes nothing, prints measured record",
                rc == 0
                and corpus_file.read_bytes() == pre_bytes
                and not lessons_dir.exists()
                and "DRY RUN" in buf_out.getvalue(),
                buf_out.getvalue(),
            )

            # Execute real flip, commit it, then re-run -> must refuse loud.
            buf_out = io.StringIO()
            with redirect_stdout(buf_out):
                rc1 = main([str(corpus_file)])
            check("rerun setup: initial migration exits 0", rc1 == 0)
            subprocess.run(
                ["git", "add", CANONICAL_CORPUS_REL, CANONICAL_LESSONS_REL],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [
                    "git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                    "commit", "-q", "-m", "committed shard flip",
                ],
                cwd=str(repo),
                check=True,
                capture_output=True,
            )
            post_index = corpus_file.read_bytes()
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc2 = main([str(corpus_file)])
            check(
                "rerun on already-sharded committed repo: refuses loud (exit 1), untouched",
                rc2 == 1 and corpus_file.read_bytes() == post_index,
                buf_err.getvalue(),
            )

            # Usage errors exit 2.
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc_ceil = main(["--ceiling", "0", str(corpus_file)])
            check("usage: non-positive --ceiling exits 2", rc_ceil == 2, f"rc={rc_ceil}")

            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc_cap = main(
                    [
                        "--ceiling",
                        str(lessons_corpus.SINGLE_READ_CEILING + 1),
                        str(corpus_file),
                    ]
                )
            check(
                "usage: ceiling above loader single-read ceiling exits 2",
                rc_cap == 2
                and "exceeds the loader single-read ceiling" in buf_err.getvalue(),
                buf_err.getvalue(),
            )

            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc_missing = main(
                    [str(Path(tmp) / "nowhere" / "development_lessons.md")]
                )
            check(
                "usage: missing corpus target exits 2 with loud stderr",
                rc_missing == 2
                and "corpus file not found" in buf_err.getvalue(),
                buf_err.getvalue(),
            )

            other_file = Path(tmp) / "not_corpus.md"
            other_file.write_text("# other\n", encoding="utf-8")
            buf_err = io.StringIO()
            with redirect_stderr(buf_err):
                rc_other = main([str(other_file)])
            check("usage: non-corpus file path exits 2", rc_other == 2, f"rc={rc_other}")
    except Exception as exc:  # noqa: BLE001
        check("dry_run_and_rerun: unexpected exception", False, repr(exc))

    if all_ok:
        print("selftest OK")
        return 0
    print("selftest FAILED")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
