"""Shared primitives for the lessons-index gate, adopter, and migrator.

Single source of truth (cite development_lessons.md #119 - diverging collection
contracts on the same asset silently drop data; sibling collectors MUST use
byte-identical patterns or a shared helper).

Contains:
- ``VALID_FAMILIES`` - the family-letter set (authority: ``coding_guidelines.md``
  #17-#25). The catalog is the authority; this constant is a documented secondary
  view. On catalog growth, update this constant AND the catalog together as an
  explicit cross-project change; the gate surfaces the need by rejecting the
  first tag of a new family letter with ``invalid-family``.
- heading parser + fence-aware collector (robust to UNBALANCED fences; resets
  ``in_fence=False`` at each lesson heading).
- ``atomic_write_text`` - hardened ``.tmp`` + ``os.replace`` writer
  (``O_EXCL|O_NOFOLLOW`` kills the TOCTOU; cite #119).
- Loader API (``read_index`` / ``load_lesson`` / ``load_family`` / ``load_all``)
  with named error subclasses and ``plan_subshards`` - the family-shard
  readers (plan: 2026-12-03-lessons-corpus-family-shard). The lessons
  directory resolves beside the corpus path; when it is absent every loader
  call falls back to the legacy single-file corpus (both-layout tolerance).

Stdlib only. No third-party imports.
"""

from __future__ import annotations

import os
import re
import tempfile
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

# Authority is coding_guidelines.md #17-#25. On catalog growth, update this
# constant and the catalog together as an explicit cross-project change; the
# gate surfaces the need by rejecting the first tag of a new family letter with
# ``invalid-family``.
VALID_FAMILIES: frozenset[str] = frozenset("ABCDEFGH")

# Legal non-letter tag values (always accepted regardless of catalog).
EXTRA_TAG_VALUES: frozenset[str] = frozenset({"excluded", "unclassified"})

# A tag line: ``**Principle:** Family <X> (<free-text reason>)``. The parenthetical
# is mandatory free text, ignored by the gate. ``<X>`` is a single token (one of
# A-H, ``excluded``, ``unclassified``). Match the token after ``Family`` up to the
# first whitespace; the rest is the parenthetical/reason.
_TAG_RE = re.compile(r"^\*\*Principle:\*\*\s+Family\s+(\S*)", re.MULTILINE)

# A lesson heading: ``## N. <Title>``. Numbering is per-layer (UL#N at user level,
# #N at project level); the parser is layer-agnostic.
_HEADING_RE = re.compile(r"^##\s+(\d+)\.\s+(.*)$")

# A fenced code block delimiter line: a line whose first non-space characters are
# three or more backticks (info string allowed after the opening fence).
_FENCE_RE = re.compile(r"^\s*```+")


@dataclass(frozen=True)
class Lesson:
    """A parsed lesson: its number, title, body lines, and the family tags found
    in its body OUTSIDE fenced code blocks."""

    number: int
    title: str
    body_lines: tuple[str, ...]
    tags: tuple[str, ...]


@dataclass(frozen=True)
class TagValue:
    """Validated tag value: either a family letter (in ``VALID_FAMILIES``), one of
    the extra values (``excluded``/``unclassified``), or invalid.

    ``raw`` is the exact token captured from the source line; the gate never echoes
    the free-text parenthetical, only the category (``invalid-family`` etc.).
    """

    raw: str
    valid: bool


def parse_tag_token(token: str) -> TagValue:
    """Classify a single tag token captured from a ``**Principle:** Family <X>``
    line. The token is the maximal non-space run after ``Family`` (the parenthetical
    follows a space and is not part of the token). Empty string (``Family`` with no
    token) is invalid.
    """
    if token in VALID_FAMILIES or token in EXTRA_TAG_VALUES:
        return TagValue(raw=token, valid=True)
    return TagValue(raw=token, valid=False)


def iter_lessons(text: str) -> Iterator[Lesson]:
    """Parse lessons from a corpus.

    A lesson is introduced by a ``## N. <Title>`` heading and its body runs until
    the next ``## N.`` heading or end-of-text. ``#``/``###`` headings do NOT start
    a lesson.

    Fence tracking is robust to UNBALANCED fences (r2 Blocker): ``in_fence`` is
    reset to ``False`` at the start of each lesson (a fenced block cannot legally
    span a ``## N.`` heading). A fence opened and never closed in a lesson body is
    treated as closed at end-of-section (defensive). Do NOT use a naive whole-file
    ```` ``` ```` toggle: the real corpus has an ODD fence count (verified), so a
    naive toggle inverts in/out state and silently drops real tags.

    The family tags collected for each lesson are the ``**Principle:** Family <X>``
    lines found in its body OUTSIDE fenced code blocks.
    """
    lines = text.splitlines()
    # Pre-split into (heading_index, body_start, body_end) runs so the fence state
    # resets cleanly per lesson. A lesson body is [its line+1, next heading line).
    starts: list[tuple[int, int, str]] = []  # (line_idx, number, title)
    for idx, line in enumerate(lines):
        m = _HEADING_RE.match(line)
        if m:
            starts.append((idx, int(m.group(1)), m.group(2).strip()))

    for i, (idx, number, title) in enumerate(starts):
        body_start = idx + 1
        body_end = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
        body = tuple(lines[body_start:body_end])

        tags: list[str] = []
        in_fence = False  # reset at each lesson (heading-boundary reset; r2 Blocker)
        for bline in body:
            if _FENCE_RE.match(bline):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = _TAG_RE.match(bline)
            if m:
                tags.append(m.group(1))

        yield Lesson(number=number, title=title, body_lines=body, tags=tuple(tags))


def atomic_write_text(path: str, text: str) -> None:
    """Atomically write ``text`` to ``path`` via a hardened ``.tmp`` + ``os.replace``.

    Contract (cite development_lessons.md #119 - diverging write contracts on the
    same highest-value asset are forbidden):
    - ``os.open(path, O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW, 0o600)`` on the ``.tmp``:
      ``O_EXCL`` refuses if ``.tmp`` already exists; ``O_NOFOLLOW`` refuses if
      ``.tmp`` is a symlink. Together they kill the TOCTOU (a planted ``.tmp``
      symlink cannot redirect the write).
    - ``os.replace(tmp, path)``: atomic inode swap on POSIX (rename(2)).
    - ``try/finally`` deletes ``.tmp`` on any error; the original file is untouched
      (never opened for write until the atomic replace).

    The caller is responsible for the git-clean precondition (whole-file rewriter;
    ``git checkout -- <file>`` is full recovery, so no ``.bak``).
    """
    tmp = f"{path}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    fd = os.open(tmp, flags, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        # Best-effort cleanup; never raise over the cleanup error.
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# --------------------------------------------------------------------------- #
# Loader API (plan: 2026-12-03-lessons-corpus-family-shard, Task 1). Readers
# for the family-shard layout; one API so consumers never grow private corpus
# parsers (cite #119 - diverging collection contracts on the same asset
# silently drop data).
# --------------------------------------------------------------------------- #

#: The corpus file at its current path. After the data flip this same file IS
#: the index (existing preamble, then one line per lesson). The path never
#: moves, so existing ``#N`` citations keep resolving with one grep.
CORPUS_FILENAME = "development_lessons.md"

#: The lessons directory beside the corpus path (``<root>/lessons/``); one
#: shard file per principle family, named ``family-<key>.md`` (lowercase).
LESSONS_DIR_NAME = "lessons"

#: Single-read ceiling in bytes (the read tool's whole-file limit). A family
#: shard over this ceiling pre-splits into numeric sub-shard parts
#: (``family-<key><n>.md``). Witness: UL 581, the measured miscount when only
#: prefix-sorted search access existed.
SINGLE_READ_CEILING = 262_144

# An index line: ``#N: <title> (<shard>)``. The shard reference is the line's
# RIGHTMOST parenthetical, so a title may itself carry parentheticals.
_INDEX_LINE_RE = re.compile(r"^#(\d+):\s+(.+?)\s*$")

# A shard file name: ``family-<key><part>.md``. The key is lazy so the numeric
# part greedily owns trailing digits: ``family-h10.md`` is key ``h`` part 10,
# never key ``h10`` (legal family keys never end in a digit).
_SHARD_NAME_RE = re.compile(r"^family-(.+?)(\d*)\.md$")

# A family key input prefix: ``family-h``, ``Family H``, ``family H`` all
# normalize to ``h``.
_FAMILY_KEY_PREFIX_RE = re.compile(r"^family[\s-]+", re.IGNORECASE)


class LessonsCorpusError(Exception):
    """Base class for named loud corpus failures. Loader lookups never return
    a silent empty result: absent data raises a subclass naming what is
    missing."""


class LessonsIndexError(LessonsCorpusError):
    """Index-level failure: corpus/index file absent, malformed or duplicate
    index line, a lesson body with no index line, a duplicate legacy number,
    or a number with no index line anywhere."""


class LessonsCorpusNotFoundError(LessonsIndexError):
    """Benign corpus absence: the corpus/index file does not exist at root
    (cold start for optional corpora; distinct from a malformed or mixed-layout
    index)."""


class LessonsShardError(LessonsCorpusError):
    """Shard-level failure: a shard file the index names is absent, an index
    pointer names a shard that lacks the lesson, a number appears in two
    shards, a lookup finds nothing in the corpus content, or a family key is
    outside the legal vocabulary."""


class LessonsInvalidFamilyError(LessonsShardError):
    """Caller error: a family key is outside the legal vocabulary."""


class LessonsFamilyEmptyError(LessonsShardError):
    """Benign empty family: the corpus is healthy and consistent, and carries
    no shard or lessons for the requested legal family key."""


@dataclass(frozen=True)
class IndexEntry:
    """One index line ``#N: <title> (<shard>)``.

    ``shard`` names the file holding the body: a shard file under the lessons
    directory, or - in the legacy single-file layout - the corpus file itself
    (it really does hold every body). ``families`` carries the lowercase legal
    family key(s) derived from ``shard_family_key(shard)`` (sharded) or
    ``lesson_family_keys(lesson)`` (legacy) so consumers never drop family
    identity across layouts.
    """

    number: int
    title: str
    shard: str
    families: tuple[str, ...] = ()


def resolve_root(root: str | os.PathLike[str]) -> Path:
    """Resolve the corpus root: the directory holding the corpus file and the
    lessons directory beside it. The corpus FILE path (present or absent)
    resolves to its parent (the same normalization the hub applies to a file
    argument); any other existing file raises LessonsIndexError instead of
    silently reading a sibling corpus."""
    path = Path(root)
    if path.name == CORPUS_FILENAME:
        return path.parent
    if path.is_file():
        raise LessonsIndexError(
            f"expected a directory or the corpus file {CORPUS_FILENAME}, "
            f"got other file: {path}"
        )
    return path


def corpus_path(root: str | os.PathLike[str]) -> Path:
    """Return the canonical corpus/index file path under ``root``."""
    return resolve_root(root) / CORPUS_FILENAME


def lessons_dir(root: str | os.PathLike[str]) -> Path:
    """Return the lessons shard directory path beside the corpus file."""
    return resolve_root(root) / LESSONS_DIR_NAME


def is_sharded(root: str | os.PathLike[str]) -> bool:
    """Sharded layout iff the lessons directory exists beside the corpus path.
    Otherwise the legacy single-file layout applies (both-layout tolerance)."""
    return lessons_dir(root).is_dir()


def shard_path(root: str | os.PathLike[str], shard_name: str) -> Path:
    """Return the path to ``shard_name`` inside ``lessons_dir(root)``.

    Refuses path separators or parent-traversal segments so callers cannot
    escape the lessons directory.
    """
    if (
        not shard_name
        or shard_name in (".", "..")
        or "/" in shard_name
        or "\\" in shard_name
        or Path(shard_name).name != shard_name
    ):
        raise LessonsShardError(f"invalid shard filename: {shard_name!r}")
    return lessons_dir(root) / shard_name


def _legal_family_keys() -> frozenset[str]:
    return frozenset({v.lower() for v in VALID_FAMILIES} | set(EXTRA_TAG_VALUES))


def shard_family_key(shard_name: str) -> str | None:
    """Return the lowercase legal family key encoded by ``shard_name`` (for
    example ``family-h10.md`` -> ``'h'``, ``family-unclassified.md`` ->
    ``'unclassified'``), or ``None`` if ``shard_name`` is not a legal family
    shard filename (for example ``development_lessons.md``)."""
    m = _SHARD_NAME_RE.match(shard_name)
    if m is None:
        return None
    key = m.group(1)
    if key not in _legal_family_keys():
        return None
    return key


def family_sort_key(family_key: str) -> tuple[int, str]:
    """Deterministic family order: letters A-H, then excluded, then unclassified.

    Single source for every surface that orders families (shard emission in
    the migration runner, ``load_shard_stream`` gate order, shard-file
    enumeration): two independently edited orderings would let migration order
    and gate order silently diverge after the flip."""
    if len(family_key) == 1:
        return (0, family_key)
    if family_key == "excluded":
        return (1, family_key)
    return (2, family_key)


def shard_part_number(shard_name: str) -> int:
    """Return the numeric sub-shard part encoded by ``shard_name`` (base
    ``family-<key>.md`` is part ``0``; ``family-<key>10.md`` is ``10``).

    Single source of the numeric-part parse used by shard enumeration, the
    append rollover rule, and stream ordering."""
    m = _SHARD_NAME_RE.match(shard_name)
    return int(m.group(2)) if (m is not None and m.group(2)) else 0


_resolve_root = resolve_root


def _corpus_path(root: Path) -> Path:
    return root / CORPUS_FILENAME


def _lessons_dir(root: Path) -> Path:
    return root / LESSONS_DIR_NAME


def _is_sharded(root: Path) -> bool:
    return _lessons_dir(root).is_dir()


def _read_corpus_text(root: Path) -> str:
    """Read the corpus file (the index after the flip, the single-file corpus
    before it); loud with LessonsCorpusNotFoundError when the file is absent."""
    path = _corpus_path(root)
    if not path.is_file():
        raise LessonsCorpusNotFoundError(
            f"corpus/index file not found under {root}: {CORPUS_FILENAME}"
        )
    return path.read_text(encoding="utf-8")


def _parse_index_line(line: str) -> IndexEntry | None:
    """Parse one index line. A preamble line (no ``#N:`` prefix) returns
    ``None``. A ``#N:``-shaped line whose rightmost parenthetical is missing or
    empty raises LessonsIndexError - loud, never silently skipped."""
    m = _INDEX_LINE_RE.match(line)
    if m is None:
        return None
    number = int(m.group(1))
    rest = m.group(2)
    lp = rest.rfind("(")
    rp = rest.rfind(")")
    if lp == -1 or rp != len(rest) - 1 or rp < lp:
        raise LessonsIndexError(
            "malformed index line (shard must be the rightmost parenthetical): "
            f"{line!r}"
        )
    shard = rest[lp + 1 : rp].strip()
    title = rest[:lp].rstrip()
    if not shard:
        raise LessonsIndexError(
            f"malformed index line (empty shard reference): {line!r}"
        )
    fkey = shard_family_key(shard)
    families = (fkey,) if fkey is not None else ()
    return IndexEntry(number=number, title=title, shard=shard, families=families)


def lesson_family_keys(lesson: Lesson) -> frozenset[str]:
    """The family keys a lesson routes to, mirroring the migration routing
    (plan Task 2): each legal outside-fence tag maps to its lowercase key; a
    lesson with NO legal tag (missing or out-of-vocabulary tags only) routes to
    ``unclassified``. Shared by the legacy-layout family read and the migration
    so pre- and post-flip family reads cannot diverge (cite #119)."""
    legal = _legal_family_keys()
    keys = {t.lower() for t in lesson.tags if t.lower() in legal}
    if not keys:
        return frozenset({"unclassified"})
    return frozenset(keys)


def normalize_family_key(family: str) -> str:
    """Normalize a family key case-insensitively: ``H``, ``h``, ``family-h``,
    ``Family H`` all become ``h``. Raises LessonsInvalidFamilyError (a
    LessonsShardError subclass) for a key outside the legal vocabulary
    (``VALID_FAMILIES`` plus ``excluded``/``unclassified``) - no silent empty
    results for an unknown family."""
    key = _FAMILY_KEY_PREFIX_RE.sub("", family.strip()).lower()
    legal = _legal_family_keys()
    if key not in legal:
        raise LessonsInvalidFamilyError(
            f"unknown family key: {family!r} (normalized {key!r}); legal keys: "
            f"{sorted(legal)}"
        )
    return key


def read_index(root: str | os.PathLike[str]) -> dict[int, IndexEntry]:
    """Read the numbered index at the corpus path under ``root``.

    Sharded layout (lessons directory present): parse the corpus file's
    ``#N: <title> (<shard>)`` lines in file order; preamble lines are skipped;
    a malformed or duplicate index line raises LessonsIndexError. A legacy
    ``## N.`` lesson heading in the corpus file while the lessons directory
    exists is a corrupt mixed state (unflipped or recovered corpus, including
    a mid-write window) and raises LessonsIndexError - never a silent empty
    index. Index-only: shard files are NOT read here (content consistency is
    the body loaders' contract).

    Legacy layout (lessons directory absent): both-layout tolerance - the
    single-file corpus parses through ``iter_lessons`` and each lesson becomes
    an entry whose shard is the corpus file itself. A duplicate legacy number
    raises LessonsIndexError (duplicate silent-overwrite hazard, lesson #77).
    """
    root_dir = _resolve_root(root)
    if not _is_sharded(root_dir):
        return _legacy_index(root_dir)
    entries: dict[int, IndexEntry] = {}
    idx_text = _read_corpus_text(root_dir)
    _assert_no_legacy_headings(root_dir, idx_text)
    for line in idx_text.splitlines():
        entry = _parse_index_line(line)
        if entry is None:
            continue
        if entry.number in entries:
            raise LessonsIndexError(
                f"duplicate index line for lesson #{entry.number}"
            )
        entries[entry.number] = entry
    return entries


def _assert_no_legacy_headings(root_dir: Path, idx_text: str) -> None:
    """Mixed-layout guard shared by ``read_index`` (sharded path) and
    ``load_shard_stream``: a legacy ``## N.`` heading in the corpus file while
    the lessons directory exists raises LessonsIndexError (never a silent
    empty index). Single-homes the load-bearing message literal the index
    gate's selftest pins on."""

    for line in idx_text.splitlines():
        if _HEADING_RE.match(line):
            raise LessonsIndexError(
                f"legacy lesson heading in the corpus file while the "
                f"lessons directory exists ({_lessons_dir(root_dir)}): "
                f"unflipped or recovered corpus, not a sharded index "
                f"(line: {line!r})"
            )


def _legacy_lessons(root: Path) -> list[Lesson]:
    """Parse the legacy single-file corpus through ``iter_lessons``."""
    return list(iter_lessons(_read_corpus_text(root)))


def _legacy_index(root: Path) -> dict[int, IndexEntry]:
    entries: dict[int, IndexEntry] = {}
    for lesson in _legacy_lessons(root):
        if lesson.number in entries:
            raise LessonsIndexError(
                f"duplicate lesson number #{lesson.number} in legacy corpus "
                f"{_corpus_path(root)}"
            )
        entries[lesson.number] = IndexEntry(
            number=lesson.number,
            title=lesson.title,
            shard=CORPUS_FILENAME,
            families=tuple(sorted(lesson_family_keys(lesson))),
        )
    return entries


def _load_sharded(
    root: Path,
) -> tuple[dict[int, IndexEntry], dict[str, list[Lesson]]]:
    """Full-consistency sharded read: index entries plus shard -> lessons.

    Loud failures (no silent empty results):
    - corpus/index file absent or malformed/duplicate index line ->
      LessonsIndexError
    - an index entry whose shard file is absent -> LessonsShardError
    - a lesson body in a shard with no index line -> LessonsIndexError
    - an index pointer whose shard lacks the lesson, or a number present in
      two shards -> LessonsShardError
    - an index entry whose number no shard carries -> LessonsShardError
    """
    entries = read_index(root)  # sharded mode: index-file parse only
    lessons_dir = _lessons_dir(root)
    shard_lessons: dict[str, list[Lesson]] = {}
    where: dict[int, str] = {}
    for shard_name in sorted(os.listdir(lessons_dir)):
        if not shard_name.endswith(".md"):
            continue
        text = (lessons_dir / shard_name).read_text(encoding="utf-8")
        parsed = list(iter_lessons(text))
        shard_lessons[shard_name] = parsed
        for lesson in parsed:
            if lesson.number in where:
                origin = where[lesson.number]
                if origin == shard_name:
                    raise LessonsShardError(
                        f"lesson #{lesson.number} appears more than once in "
                        f"{shard_name}"
                    )
                raise LessonsShardError(
                    f"lesson #{lesson.number} appears in both "
                    f"{origin} and {shard_name}"
                )
            where[lesson.number] = shard_name
    for number, entry in entries.items():
        if entry.shard not in shard_lessons:
            raise LessonsShardError(
                f"missing shard file for lesson #{number}: {entry.shard} "
                f"(the index names it, {lessons_dir} lacks it)"
            )
    for shard_name, parsed in shard_lessons.items():
        for lesson in parsed:
            entry = entries.get(lesson.number)
            if entry is None:
                raise LessonsIndexError(
                    f"missing index line for lesson #{lesson.number} "
                    f"(found in {shard_name})"
                )
            if entry.shard != shard_name:
                raise LessonsShardError(
                    f"index pointer for lesson #{lesson.number} names "
                    f"{entry.shard} but the lesson body is in {shard_name}"
                )
    for number, entry in entries.items():
        if number not in where:
            raise LessonsShardError(
                f"index pointer names {entry.shard} for lesson #{number} but "
                "no shard carries the lesson body"
            )
    return entries, shard_lessons


def load_lesson(root: str | os.PathLike[str], number: int) -> Lesson:
    """Load one lesson by number.

    Sharded layout: the index must carry the number (a number absent from both
    the index and the shards raises LessonsIndexError), and the full
    consistency sweep of ``_load_sharded`` runs first, so a pointer naming a
    shard that lacks the lesson, or a number in two shards, fails loud.

    Legacy layout: the single-file corpus parses; zero matches raise
    LessonsShardError (number absent), several matches raise LessonsShardError
    (duplicate number).
    """
    root_dir = _resolve_root(root)
    if not _is_sharded(root_dir):
        matches = [l for l in _legacy_lessons(root_dir) if l.number == number]
        if not matches:
            raise LessonsShardError(
                f"lesson #{number} not found in legacy corpus "
                f"{_corpus_path(root_dir)}"
            )
        if len(matches) > 1:
            raise LessonsShardError(
                f"lesson #{number} appears {len(matches)} times in legacy "
                f"corpus {_corpus_path(root_dir)}"
            )
        return matches[0]
    entries, shard_lessons = _load_sharded(root_dir)
    if number not in entries:
        raise LessonsIndexError(
            f"no index line for lesson #{number} and no shard carries it"
        )
    for lesson in shard_lessons[entries[number].shard]:
        if lesson.number == number:
            return lesson
    raise LessonsShardError(  # unreachable: _load_sharded enforces agreement
        f"lesson #{number} missing from {entries[number].shard}"
    )


def _family_parts(lessons_dir: Path, key: str) -> list[str]:
    """Shard file names of ``key``'s family in numeric part order: the base
    ``family-<key>.md`` first (part 0), then ``family-<key>1.md`` ... with
    ``family-<key>10.md`` AFTER ``family-<key>9.md`` (numeric, never
    lexicographic)."""
    parts: list[tuple[int, str]] = []
    for name in sorted(os.listdir(lessons_dir)):
        m = _SHARD_NAME_RE.match(name)
        if m is None or m.group(1) != key:
            continue
        parts.append((shard_part_number(name), name))
    parts.sort()
    return [name for _, name in parts]


def family_shard_names(root: str | os.PathLike[str], family: str) -> list[str]:
    """Return existing shard filenames for ``family`` under ``lessons_dir(root)``
    in numeric part order (base first, then part 1, 2, ..., 10). Returns ``[]``
    when the lessons directory is absent or the family has no shard files yet.
    Raises LessonsInvalidFamilyError for an unknown family key."""
    root_dir = resolve_root(root)
    key = normalize_family_key(family)
    if not _is_sharded(root_dir):
        return []
    return _family_parts(_lessons_dir(root_dir), key)


def load_family(root: str | os.PathLike[str], family: str) -> list[Lesson]:
    """Load one family's lessons.

    ``family`` normalizes case-insensitively (``Family H`` / ``h`` /
    ``family-h`` -> ``h``); an out-of-vocabulary key raises
    LessonsInvalidFamilyError.

    Sharded layout: the full consistency sweep of ``_load_sharded`` runs FIRST
    so corpus corruption (malformed index, mixed layout, missing indexed shard,
    duplicate or orphan lessons) raises LessonsIndexError / LessonsShardError
    and is NEVER misclassified as a benign empty family. Once consistency
    passes, a legal family with no shard file (or zero lessons) raises
    LessonsFamilyEmptyError. Otherwise its shard files (base plus numeric
    sub-shard parts, ordered numerically) return in part order and file order.

    Legacy layout: the single-file corpus parses and lessons route through
    ``lesson_family_keys`` (the same routing the migration applies), so the
    pre-flip read returns exactly the set the flip would place in
    ``family-<key>.md``. An empty match raises LessonsFamilyEmptyError.
    """
    root_dir = _resolve_root(root)
    key = normalize_family_key(family)
    if not _is_sharded(root_dir):
        matched = [
            lesson
            for lesson in _legacy_lessons(root_dir)
            if key in lesson_family_keys(lesson)
        ]
        if not matched:
            raise LessonsFamilyEmptyError(
                f"no lessons routing to family {key!r} in legacy corpus "
                f"{_corpus_path(root_dir)}"
            )
        return matched
    _, shard_lessons = _load_sharded(root_dir)
    lessons_dir_path = _lessons_dir(root_dir)
    names = _family_parts(lessons_dir_path, key)
    if not names:
        raise LessonsFamilyEmptyError(
            f"missing shard for family {key!r}: no family-{key}*.md under "
            f"{lessons_dir_path}"
        )
    result: list[Lesson] = []
    for name in names:
        result.extend(shard_lessons[name])
    if not result:
        raise LessonsFamilyEmptyError(
            f"empty shard(s) for family {key!r}: family-{key}*.md under "
            f"{lessons_dir_path} holds zero lessons"
        )
    return result


def load_shard_stream(root: str | os.PathLike[str]) -> str:
    """Concatenate every ``*.md`` shard under ``lessons_dir(root)`` in
    canonical family and numeric sub-shard order (followed by any non-family
    ``*.md`` files sorted lexicographically).

    Intended for validators (such as the lessons-index gate) that must inspect
    duplicate lesson numbers across or within shards instead of aborting on the
    first duplicate as ``load_all`` does. Still enforces:
    - ``lessons/`` directory must exist (else LessonsShardError);
    - corpus/index file must exist (else LessonsCorpusNotFoundError);
    - no legacy ``## N.`` heading in the corpus/index file while ``lessons/``
      exists (mixed-layout guard -> LessonsIndexError).

    Each non-empty shard is newline-terminated when concatenated so a body line
    never glues onto the next shard's ``## N.`` heading.
    """
    root_dir = resolve_root(root)
    if not _is_sharded(root_dir):
        raise LessonsShardError(
            f"lessons directory not found under {root_dir}: {LESSONS_DIR_NAME}"
        )
    idx_text = _read_corpus_text(root_dir)
    _assert_no_legacy_headings(root_dir, idx_text)
    ldir = _lessons_dir(root_dir)
    family_entries: list[tuple[tuple[int, str], int, str]] = []
    other_entries: list[str] = []
    for name in sorted(os.listdir(ldir)):
        if not name.endswith(".md"):
            continue
        m = _SHARD_NAME_RE.match(name)
        fkey = shard_family_key(name)
        if m is not None and fkey is not None:
            family_entries.append((family_sort_key(fkey), shard_part_number(name), name))
        else:
            other_entries.append(name)
    family_entries.sort()
    ordered_names = [name for _, _, name in family_entries] + other_entries
    chunks: list[str] = []
    for name in ordered_names:
        text = (ldir / name).read_text(encoding="utf-8")
        if text and not text.endswith("\n"):
            text += "\n"
        chunks.append(text)
    return "".join(chunks)


def next_lesson_number(root: str | os.PathLike[str]) -> int:
    """Derive the next lesson number from the index maximum (``max(N) + 1``,
    or ``1`` for an empty corpus). Works identically on sharded and legacy
    layouts through ``read_index``."""
    entries = read_index(root)
    return (max(entries) + 1) if entries else 1


def format_index_line(number: int, title: str, shard_name: str) -> str:
    """Format one canonical index line ``#N: <title> (<shard>)\\n``."""
    if title:
        return f"#{number}: {title} ({shard_name})\n"
    return f"#{number}: ({shard_name})\n"


def select_append_shard(
    root: str | os.PathLike[str],
    family: str,
    entry_bytes: int,
    *,
    ceiling: int = SINGLE_READ_CEILING,
    pending_sizes: Mapping[str, int] | None = None,
) -> str:
    """Select the target shard filename for appending a lesson of ``entry_bytes``
    UTF-8 bytes into ``family`` under a sharded corpus root.

    Sub-shard append rule:
    - If the family has no shard file yet, target ``family-<key>.md``.
    - Otherwise target the family's numerically-last shard (base
      ``family-<key>.md`` has part 0; numeric parts ``family-<key>1.md``, ...,
      ``family-<key>10.md`` order numerically so ``h10`` follows ``h9``).
    - If that numerically-last shard is non-empty and appending ``entry_bytes``
      would reach or exceed ``ceiling``, start the next numeric part
      ``family-<key><last_part + 1>.md`` (e.g. ``h2`` -> ``h3``, or unnumbered
      ``a`` -> ``a1``) so every shard stays strictly under the ceiling with no
      gaps and no existing index rewrites.

    ``pending_sizes`` (shard filename -> effective byte size including
    separator normalization) lets a caller with unflushed in-memory shard
    content (such as lessons_adopt's staged rewrite) size the decision from
    its pending state instead of disk: pending-created shard names join the
    part enumeration, and a pending size for the numerically-last shard
    replaces the on-disk read. The rollover rule itself is never re-encoded by
    callers.
    """
    if ceiling <= 0:
        raise ValueError(f"ceiling must be positive, got {ceiling}")
    if entry_bytes < 0:
        raise ValueError(f"entry_bytes must be non-negative, got {entry_bytes}")
    root_dir = resolve_root(root)
    key = normalize_family_key(family)
    parts = family_shard_names(root_dir, key)
    if pending_sizes:
        for name in pending_sizes:
            if shard_family_key(name) == key and name not in parts:
                parts.append(name)
                parts.sort(key=shard_part_number)
    if not parts:
        return f"family-{key}.md"
    last_name = parts[-1]
    last_part = shard_part_number(last_name)
    if pending_sizes is not None and last_name in pending_sizes:
        last_size = pending_sizes[last_name]
    else:
        last_file = shard_path(root_dir, last_name)
        raw = last_file.read_bytes()
        sep = 1 if (raw and not raw.endswith(b"\n")) else 0
        last_size = len(raw) + sep
    if last_size > 0 and last_size + entry_bytes >= ceiling:
        return f"family-{key}{last_part + 1}.md"
    return last_name


def append_lesson(
    root: str | os.PathLike[str],
    title: str,
    body: str,
    *,
    number: int | None = None,
    ceiling: int = SINGLE_READ_CEILING,
) -> tuple[int, str]:
    """Append one lesson to the corpus under ``root`` and return
    ``(assigned_number, target_filename)``.

    Numbering derives from the index maximum (``max(N) + 1``) unless ``number``
    is explicitly supplied (which refuses duplicates with LessonsIndexError).
    Family routing uses ``lesson_family_keys`` exclusively.

    Sharded layout (``lessons/`` exists): writes the body to the family shard
    chosen by ``select_append_shard`` FIRST via ``atomic_write_text``, then
    appends the ``#N: <title> (<shard>)`` line to the index file SECOND via
    ``atomic_write_text``. A lesson carrying multiple distinct legal family
    keys fails loud with LessonsShardError.

    Legacy layout (``lessons/`` absent): appends the lesson block directly to
    the single-file corpus via ``atomic_write_text`` and returns
    ``(assigned_number, CORPUS_FILENAME)``.
    """
    if ceiling <= 0:
        raise ValueError(f"ceiling must be positive, got {ceiling}")
    title_clean = title.strip()
    if not title_clean or "\n" in title_clean or "\r" in title_clean:
        raise ValueError(f"lesson title must be a non-empty single line: {title!r}")

    root_dir = resolve_root(root)
    entries = read_index(root_dir)
    if number is None:
        assigned = next_lesson_number(root_dir)
    else:
        if number <= 0:
            raise ValueError(f"lesson number must be positive, got {number}")
        if number in entries:
            raise LessonsIndexError(
                f"lesson #{number} already exists in corpus {root_dir}"
            )
        assigned = number

    body_clean = body.rstrip("\n")
    block = f"## {assigned}. {title_clean}\n"
    if body_clean:
        block += f"{body_clean}\n"

    parsed = list(iter_lessons(block))
    if len(parsed) != 1 or parsed[0].number != assigned:
        raise ValueError(
            "lesson body must not contain additional ## N. lesson headings"
        )

    if not _is_sharded(root_dir):
        existing = _read_corpus_text(root_dir)
        if existing and not existing.endswith("\n"):
            existing += "\n"
        atomic_write_text(str(_corpus_path(root_dir)), existing + block)
        return assigned, CORPUS_FILENAME

    keys = lesson_family_keys(parsed[0])
    if len(keys) != 1:
        raise LessonsShardError(
            f"lesson #{assigned} carries multiple legal family keys "
            f"{sorted(keys)}; refusing ambiguous shard placement"
        )
    family_key = next(iter(keys))
    target_shard = select_append_shard(
        root_dir,
        family_key,
        len(block.encode("utf-8")),
        ceiling=ceiling,
    )
    s_path = shard_path(root_dir, target_shard)
    existing_shard = s_path.read_text(encoding="utf-8") if s_path.is_file() else ""
    if existing_shard and not existing_shard.endswith("\n"):
        existing_shard += "\n"
    atomic_write_text(str(s_path), existing_shard + block)

    existing_idx = _read_corpus_text(root_dir)
    if existing_idx and not existing_idx.endswith("\n"):
        existing_idx += "\n"
    index_line = format_index_line(assigned, title_clean, target_shard)
    atomic_write_text(str(_corpus_path(root_dir)), existing_idx + index_line)
    return assigned, target_shard


def load_all(root: str | os.PathLike[str]) -> list[Lesson]:
    """Load every lesson in index order (the index is the lesson-order
    authority).

    Sharded layout: the full consistency sweep of ``_load_sharded`` runs
    first. Legacy layout: the single-file corpus in file order. An empty
    corpus yields an empty list; an absent corpus/index file fails loud.
    """
    root_dir = _resolve_root(root)
    if not _is_sharded(root_dir):
        return _legacy_lessons(root_dir)
    entries, shard_lessons = _load_sharded(root_dir)
    by_number = {
        lesson.number: lesson
        for lessons in shard_lessons.values()
        for lesson in lessons
    }
    return [by_number[entry.number] for entry in entries.values()]


def plan_subshards(
    sizes: list[int], ceiling: int = SINGLE_READ_CEILING
) -> list[list[int]]:
    """Greedy sub-shard plan over per-lesson byte sizes in lesson order.

    Walk lessons in order and accumulate; at the first lesson boundary where
    adding the next lesson would no longer keep the accumulated bytes under
    the ceiling, cut (the boundary is always a lesson boundary). Parts never
    overlap and never skip a lesson (no gaps). A single lesson whose own size
    reaches the ceiling forms its own part at or over the ceiling (the no-gap
    rule wins; the migration's ceiling verdict surfaces it). Empty input
    yields no parts.
    """
    if ceiling <= 0:
        raise ValueError(f"ceiling must be positive, got {ceiling}")
    parts: list[list[int]] = []
    current: list[int] = []
    accumulated = 0
    for idx, size in enumerate(sizes):
        if size < 0:
            raise ValueError(f"negative lesson size at index {idx}: {size}")
        if current and accumulated + size >= ceiling:
            parts.append(current)
            current = []
            accumulated = 0
        current.append(idx)
        accumulated += size
    if current:
        parts.append(current)
    return parts


__all__ = [
    "CORPUS_FILENAME",
    "EXTRA_TAG_VALUES",
    "LESSONS_DIR_NAME",
    "SINGLE_READ_CEILING",
    "IndexEntry",
    "Lesson",
    "LessonsCorpusError",
    "LessonsCorpusNotFoundError",
    "LessonsFamilyEmptyError",
    "LessonsIndexError",
    "LessonsInvalidFamilyError",
    "LessonsShardError",
    "TagValue",
    "VALID_FAMILIES",
    "append_lesson",
    "atomic_write_text",
    "corpus_path",
    "family_shard_names",
    "family_sort_key",
    "format_index_line",
    "is_sharded",
    "iter_lessons",
    "lesson_family_keys",
    "lessons_dir",
    "load_all",
    "load_family",
    "load_lesson",
    "load_shard_stream",
    "normalize_family_key",
    "parse_tag_token",
    "plan_subshards",
    "read_index",
    "resolve_root",
    "select_append_shard",
    "shard_family_key",
    "shard_part_number",
    "shard_path",
]


# --------------------------------------------------------------------------- #
# Self-test (hub-dispatched: ``python3 scripts/lessons.py selftest corpus``).
# Fixture layouts live under a temp dir; the real corpus is never read or
# written here.
# --------------------------------------------------------------------------- #
def _selftest_check(label: str, condition: bool, detail: str = "") -> bool:
    if condition:
        print(f"PASS: {label}")
    else:
        print(f"FAIL: {label}" + (f" - {detail}" if detail else ""))
    return condition


def _write_fixture(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


_INDEX_FIXTURE = (
    "# Lessons index\n"
    "\n"
    "#1: Alpha lesson (family-a.md)\n"
    "#2: Beta (paren) lesson (family-b.md)\n"
    "#3: Tagless lesson (family-unclassified.md)\n"
    "#4: Odd tag lesson (family-unclassified.md)\n"
    "#5: H part one (family-h1.md)\n"
    "#6: H part two (family-h2.md)\n"
    "#7: H part ten (family-h10.md)\n"
)

_SHARDS_FIXTURE = {
    "lessons/family-a.md": (
        "## 1. Alpha lesson\n"
        "**Principle:** Family A (alpha reason)\n"
        "alpha body line\n"
    ),
    "lessons/family-b.md": (
        "## 2. Beta (paren) lesson\n"
        "**Principle:** Family B (beta reason)\n"
        "beta body line\n"
    ),
    "lessons/family-unclassified.md": (
        "## 3. Tagless lesson\n"
        "no principle tag here\n"
        "## 4. Odd tag lesson\n"
        "**Principle:** Family 17 (out-of-vocabulary, moved verbatim)\n"
        "odd body line\n"
    ),
    "lessons/family-h1.md": (
        "## 5. H part one\n"
        "**Principle:** Family H (part one)\n"
        "h1 body\n"
    ),
    "lessons/family-h2.md": (
        "## 6. H part two\n"
        "**Principle:** Family H (part two)\n"
        "h2 body\n"
    ),
    "lessons/family-h10.md": (
        "## 7. H part ten\n"
        "**Principle:** Family H (part ten)\n"
        "h10 body\n"
    ),
}

_LEGACY_FIXTURE = (
    "# Legacy corpus\n"
    "\n"
    "## 1. Alpha lesson\n"
    "**Principle:** Family A (alpha reason)\n"
    "alpha body line\n"
    "## 2. Beta lesson\n"
    "**Principle:** Family B (beta reason)\n"
    "beta body line\n"
    "## 3. Tagless lesson\n"
    "no principle tag here\n"
    "## 4. Odd tag lesson\n"
    "**Principle:** Family 17 (out-of-vocabulary)\n"
    "odd body line\n"
)


def _numbers(lessons: list[Lesson]) -> list[int]:
    return [lesson.number for lesson in lessons]


def selftest() -> int:
    """Fixture layouts only (temp dir). Covers: index-only read, single-lesson
    read, family read, sub-shard disambiguation and numeric part order, loud
    failures, legacy single-file fallback, index-pointer-versus-shard-content
    consistency, out-of-vocabulary routing into the unclassified shard, and the
    sub-shard split rule."""
    all_ok = True

    def check(label: str, cond: bool, detail: str = "") -> None:
        nonlocal all_ok
        all_ok = _selftest_check(label, cond, detail) and all_ok

    def expect_error(label: str, exc_type: type, thunk) -> str:
        """Assert ``thunk()`` raises exactly ``exc_type``; return its message."""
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

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "docs" / "maintenance"

        # ---- index-only read: the index parses with NO shard file present ----
        _write_fixture(root, CORPUS_FILENAME, _INDEX_FIXTURE)
        (root / LESSONS_DIR_NAME).mkdir(parents=True)
        entries = read_index(root)
        check("index-only: entries == {1..7}",
              set(entries) == set(range(1, 8)), str(sorted(entries)))
        check("index-only: #2 keeps inner parenthetical; rightmost is the shard",
              entries[2].title == "Beta (paren) lesson"
              and entries[2].shard == "family-b.md",
              str(entries[2]))
        check("index-only: #7 names sub-shard family-h10.md",
              entries[7].shard == "family-h10.md", str(entries[7]))
        check("index-only: entry order == index file order",
              [e.number for e in entries.values()] == list(range(1, 8)), "")

        # ---- full fixture: single-lesson, family, sub-shard reads ----
        for rel, text in _SHARDS_FIXTURE.items():
            _write_fixture(root, rel, text)

        lesson1 = load_lesson(root, 1)
        check("load_lesson: #1 title", lesson1.title == "Alpha lesson",
              lesson1.title)
        check("load_lesson: #1 body verbatim",
              lesson1.body_lines
              == ("**Principle:** Family A (alpha reason)", "alpha body line"),
              str(lesson1.body_lines))
        check("load_lesson: #1 tag A", lesson1.tags == ("A",), str(lesson1.tags))
        check("load_lesson: sub-shard pointer resolves into family-h10.md",
              load_lesson(root, 7).title == "H part ten",
              load_lesson(root, 7).title)

        check("load_family: H parts in numeric order [5, 6, 7] "
              "(h10 after h2; lexicographic would interleave)",
              _numbers(load_family(root, "H")) == [5, 6, 7],
              str(_numbers(load_family(root, "H"))))
        check("load_family: key case-insensitive 'h'",
              _numbers(load_family(root, "h")) == [5, 6, 7], "")
        check("load_family: 'Family H' normalizes",
              _numbers(load_family(root, "Family H")) == [5, 6, 7], "")
        check("load_family: 'family-h' stem form normalizes",
              _numbers(load_family(root, "family-h")) == [5, 6, 7], "")
        check("load_family: B single shard", _numbers(load_family(root, "B")) == [2],
              str(_numbers(load_family(root, "B"))))
        check("load_family: unclassified holds tagless + out-of-vocabulary",
              _numbers(load_family(root, "unclassified")) == [3, 4],
              str(_numbers(load_family(root, "unclassified"))))
        odd = load_family(root, "unclassified")[1]
        check("load_family: odd tag stays verbatim in the body",
              odd.tags == ("17",), str(odd.tags))

        check("load_all: index order [1..7]",
              _numbers(load_all(root)) == list(range(1, 8)),
              str(_numbers(load_all(root))))

        # ---- loud failures against the healthy fixture ----
        message = expect_error("loud: number absent from index and shards",
                               LessonsIndexError, lambda: load_lesson(root, 999))
        check("loud: absent number names #999", "#999" in message, message)
        message = expect_error("loud: unknown family key", LessonsShardError,
                               lambda: load_family(root, "Z"))
        check("loud: unknown key names the key", "unknown family key" in message,
              message)
        message = expect_error("loud: vocabulary-valid family without a shard file",
                               LessonsShardError, lambda: load_family(root, "C"))
        check("loud: absent family names family-c", "family-c" in message, message)

        # ---- loud failures: mutated minimal fixtures, one defect each ----
        loud_cases = [
            (
                "consistency: pointer names a shard that lacks the lesson",
                LessonsShardError, "family-a.md",
                "#1: Alpha lesson (family-a.md)\n#2: Beta lesson (family-b.md)\n",
                {
                    "lessons/family-a.md": "## 1. Alpha lesson\nbody\n"
                                           "## 2. Beta lesson\nbody\n",
                    "lessons/family-b.md": "",
                },
                lambda r: load_lesson(r, 2),
            ),
            (
                "consistency: one number in two shards",
                LessonsShardError, "both",
                "#1: Alpha lesson (family-a.md)\n#2: Beta lesson (family-b.md)\n",
                {
                    "lessons/family-a.md": "## 1. Alpha lesson\nbody\n"
                                           "## 2. Beta lesson\nbody\n",
                    "lessons/family-b.md": "## 2. Beta lesson\nbody\n",
                },
                lambda r: load_all(r),
            ),
            (
                "loud: lesson body in a shard with no index line",
                LessonsIndexError, "#9",
                "#1: Alpha lesson (family-a.md)\n",
                {
                    "lessons/family-a.md": "## 1. Alpha lesson\nbody\n"
                                           "## 9. Orphan lesson\nbody\n"
                },
                lambda r: load_all(r),
            ),
            (
                "loud: index names a shard file that is absent",
                LessonsShardError, "family-b.md",
                "#1: Alpha lesson (family-a.md)\n#2: Beta lesson (family-b.md)\n",
                {"lessons/family-a.md": "## 1. Alpha lesson\nbody\n"},
                lambda r: load_lesson(r, 2),
            ),
            (
                "loud: malformed index line (no rightmost parenthetical)",
                LessonsIndexError, "parenthetical",
                "#1: no shard named here\n",
                {"lessons/family-a.md": "## 1. Alpha lesson\nbody\n"},
                lambda r: read_index(r),
            ),
            (
                "loud: duplicate index line",
                LessonsIndexError, "duplicate",
                "#1: Alpha lesson (family-a.md)\n#1: Alpha again (family-a.md)\n",
                {"lessons/family-a.md": "## 1. Alpha lesson\nbody\n"},
                lambda r: read_index(r),
            ),
            (
                "loud: lesson heading twice in one shard",
                LessonsShardError, "more than once",
                "#1: Alpha lesson (family-a.md)\n",
                {"lessons/family-a.md": "## 1. Alpha lesson\nbody\n"
                                        "## 1. Alpha again\nbody\n"},
                lambda r: load_all(r),
            ),
        ]
        for label, exc_type, needle, idx_text, shards, probe in loud_cases:
            with tempfile.TemporaryDirectory() as t:
                r = Path(t) / "d"
                _write_fixture(r, CORPUS_FILENAME, idx_text)
                for rel, text in shards.items():
                    _write_fixture(r, rel, text)
                message = expect_error(label, exc_type, lambda rr=r: probe(rr))
                check(f"{label}: error names the artifact", needle in message,
                      message)

        # ---- routing helper: one contract for the legacy read and the migration ----
        check("routing: tagless -> unclassified",
              lesson_family_keys(Lesson(3, "t", (), ()))
              == frozenset({"unclassified"}), "")
        check("routing: out-of-vocabulary tag -> unclassified",
              lesson_family_keys(Lesson(4, "t", (), ("17",)))
              == frozenset({"unclassified"}), "")
        check("routing: letter tag -> lowercase key",
              lesson_family_keys(Lesson(1, "t", (), ("A",))) == frozenset({"a"}), "")
        check("routing: excluded tag stays excluded",
              lesson_family_keys(Lesson(5, "t", (), ("excluded",)))
              == frozenset({"excluded"}), "")

        # ---- sub-shard split rule: greedy fill at a lesson boundary ----
        sizes = [100, 100, 100]
        plan = plan_subshards(sizes, 250)
        check("plan_subshards: greedy fill -> [[0, 1], [2]]",
              plan == [[0, 1], [2]], str(plan))
        check("plan_subshards: every part stays under the ceiling",
              all(sum(sizes[i] for i in part) < 250 for part in plan), str(plan))
        check("plan_subshards: no gaps (concatenation == lesson order)",
              [i for part in plan for i in part] == [0, 1, 2], str(plan))
        check("plan_subshards: cut before the lesson that would reach the ceiling",
              plan_subshards([240, 20], 250) == [[0], [1]],
              str(plan_subshards([240, 20], 250)))
        check("plan_subshards: accumulated + size == ceiling cuts before it "
              "(parts stay under the ceiling, not at it)",
              plan_subshards([150, 100], 250) == [[0], [1]],
              str(plan_subshards([150, 100], 250)))
        check("plan_subshards: a lesson at the ceiling forms its own part "
              "(the no-gap rule wins)",
              plan_subshards([250, 50], 250) == [[0], [1]],
              str(plan_subshards([250, 50], 250)))
        check("plan_subshards: an oversized lesson still lands as one part "
              "(documented over-ceiling case)",
              plan_subshards([300], 250) == [[0]], str(plan_subshards([300], 250)))
        check("plan_subshards: default ceiling is the single-read constant",
              plan_subshards([200_000, 200_000]) == [[0], [1]],
              str(plan_subshards([200_000, 200_000])))
        check("plan_subshards: empty input -> no parts", plan_subshards([]) == [], "")
        try:
            plan_subshards([1], 0)
            check("plan_subshards: nonpositive ceiling raises ValueError", False,
                  "no error raised")
        except ValueError:
            check("plan_subshards: nonpositive ceiling raises ValueError", True)

        # ---- legacy single-file fallback: no lessons directory ----
        with tempfile.TemporaryDirectory() as t:
            legacy_root = Path(t) / "docs" / "maintenance"
            _write_fixture(legacy_root, CORPUS_FILENAME, _LEGACY_FIXTURE)
            entries = read_index(legacy_root)
            check("legacy read_index: synthesized entries {1..4}",
                  set(entries) == {1, 2, 3, 4}, str(sorted(entries)))
            check("legacy read_index: pseudo-shard is the corpus file itself",
                  entries[1].shard == CORPUS_FILENAME, str(entries[1]))
            check("legacy load_lesson: #2 from the single file",
                  load_lesson(legacy_root, 2).title == "Beta lesson", "")
            check("legacy load_family: B by tag",
                  _numbers(load_family(legacy_root, "B")) == [2], "")
            check("legacy load_family: 'family-b' normalizes",
                  _numbers(load_family(legacy_root, "family-b")) == [2], "")
            check("legacy load_family: unclassified routing matches the "
                  "sharded routing (tagless + out-of-vocabulary)",
                  _numbers(load_family(legacy_root, "unclassified")) == [3, 4],
                  str(_numbers(load_family(legacy_root, "unclassified"))))
            check("legacy load_all: file order",
                  _numbers(load_all(legacy_root)) == [1, 2, 3, 4], "")
            expect_error("legacy loud: absent number", LessonsShardError,
                         lambda: load_lesson(legacy_root, 999))
            expect_error("legacy loud: vocabulary-valid family without lessons",
                         LessonsShardError,
                         lambda: load_family(legacy_root, "C"))
            _write_fixture(legacy_root, CORPUS_FILENAME,
                           _LEGACY_FIXTURE + "## 2. Beta again\n"
                           "**Principle:** Family B (r)\n")
            expect_error("legacy loud: duplicate lesson number in the single file",
                         LessonsIndexError, lambda: read_index(legacy_root))

        with tempfile.TemporaryDirectory() as t:
            empty_root = Path(t) / "e"
            empty_root.mkdir(parents=True)
            expect_error("legacy loud: corpus file absent", LessonsIndexError,
                         lambda: load_all(empty_root))

        # ---- mixed-layout guards: lessons dir present over a legacy corpus ----
        with tempfile.TemporaryDirectory() as t:
            mixed_root = Path(t) / "m"
            _write_fixture(mixed_root, CORPUS_FILENAME, _LEGACY_FIXTURE)
            (mixed_root / LESSONS_DIR_NAME).mkdir(parents=True)
            message = expect_error(
                "loud: legacy corpus beside an existing lessons directory",
                LessonsIndexError, lambda: read_index(mixed_root))
            check("loud: legacy-beside-lessons names the state",
                  "lessons directory" in message, message)
            _write_fixture(mixed_root, "lessons/family-a.md",
                           "## 1. Alpha lesson\nbody\n")
            message = expect_error(
                "loud: legacy corpus beside shards (mid-write state)",
                LessonsIndexError, lambda: load_all(mixed_root))
            check("loud: mid-write names the legacy heading",
                  "legacy lesson heading" in message, message)
            other = Path(t) / "other.md"
            other.write_text("#1: X (family-a.md)\n", encoding="utf-8")
            expect_error("loud: a non-corpus file path is refused",
                         LessonsIndexError, lambda: load_all(other))

        # ---- F2 public layout primitives & IndexEntry.families parity ----
        check("f2: is_sharded True on sharded root and corpus file",
              is_sharded(root) and is_sharded(root / CORPUS_FILENAME), "")
        check("f2: resolve_root normalizes file path to parent",
              resolve_root(root / CORPUS_FILENAME) == root, "")
        check("f2: corpus_path and lessons_dir resolve canonically",
              corpus_path(root) == root / CORPUS_FILENAME
              and lessons_dir(root) == root / LESSONS_DIR_NAME, "")
        check("f2: shard_path builds path inside lessons/",
              shard_path(root, "family-a.md") == root / LESSONS_DIR_NAME / "family-a.md",
              "")
        expect_error("f2: shard_path refuses traversal", LessonsShardError,
                     lambda: shard_path(root, "../escape.md"))
        check("f2: shard_family_key parses legal shard names",
              shard_family_key("family-a.md") == "a"
              and shard_family_key("family-h10.md") == "h"
              and shard_family_key("family-unclassified.md") == "unclassified"
              and shard_family_key("family-excluded.md") == "excluded"
              and shard_family_key("development_lessons.md") is None
              and shard_family_key("family-z.md") is None, "")
        check("f2: family_shard_names returns H parts in numeric order",
              family_shard_names(root, "H")
              == ["family-h1.md", "family-h2.md", "family-h10.md"],
              str(family_shard_names(root, "H")))
        sharded_entries = read_index(root)
        check("f2: sharded IndexEntry.families preserves family identity",
              sharded_entries[1].families == ("a",)
              and sharded_entries[3].families == ("unclassified",)
              and sharded_entries[7].families == ("h",),
              str((sharded_entries[1], sharded_entries[3], sharded_entries[7])))
        with tempfile.TemporaryDirectory() as t:
            lroot = Path(t) / "legacy"
            _write_fixture(
                lroot,
                CORPUS_FILENAME,
                _LEGACY_FIXTURE
                + "## 5. Dual tag\n**Principle:** Family A (x)\n**Principle:** Family C (y)\n",
            )
            check("f2: is_sharded False on legacy root", not is_sharded(lroot), "")
            check("f2: family_shard_names empty on legacy root",
                  family_shard_names(lroot, "A") == [], "")
            leg_entries = read_index(lroot)
            check("f2: legacy IndexEntry.families preserves multi-tag and unclassified",
                  leg_entries[1].families == ("a",)
                  and leg_entries[3].families == ("unclassified",)
                  and leg_entries[4].families == ("unclassified",)
                  and leg_entries[5].families == ("a", "c"),
                  str(leg_entries))

        # ---- F3 error subclasses: benign absence vs corruption ----
        with tempfile.TemporaryDirectory() as t:
            absent = Path(t) / "missing"
            absent.mkdir()
            expect_error("f3: absent corpus raises LessonsCorpusNotFoundError",
                         LessonsCorpusNotFoundError, lambda: read_index(absent))
            expect_error("f3: load_family on absent corpus raises LessonsCorpusNotFoundError",
                         LessonsCorpusNotFoundError, lambda: load_family(absent, "A"))
        expect_error("f3: invalid family key raises LessonsInvalidFamilyError",
                     LessonsInvalidFamilyError, lambda: load_family(root, "Z"))
        expect_error("f3: healthy sharded corpus empty family raises LessonsFamilyEmptyError",
                     LessonsFamilyEmptyError, lambda: load_family(root, "C"))
        # Crucial F3 invariant: a CORRUPT sharded corpus (missing indexed shard
        # or malformed index) must NOT raise LessonsFamilyEmptyError when
        # load_family is called on an absent family!
        with tempfile.TemporaryDirectory() as t:
            bad = Path(t) / "corrupt"
            _write_fixture(bad, CORPUS_FILENAME, "#1: Bad line without shard\n")
            (bad / LESSONS_DIR_NAME).mkdir(parents=True)
            caught_type = None
            try:
                load_family(bad, "C")
            except LessonsCorpusError as exc:
                caught_type = type(exc)
            check("f3: corrupt sharded index raises LessonsIndexError (not LessonsFamilyEmptyError)",
                  caught_type is LessonsIndexError, str(caught_type))
        with tempfile.TemporaryDirectory() as t:
            bad2 = Path(t) / "missing_indexed"
            _write_fixture(bad2, CORPUS_FILENAME, "#1: Missing C (family-c.md)\n")
            (bad2 / LESSONS_DIR_NAME).mkdir(parents=True)
            caught_type2 = None
            try:
                load_family(bad2, "C")
            except LessonsCorpusError as exc:
                caught_type2 = type(exc)
            check("f3: missing indexed shard raises LessonsShardError (not LessonsFamilyEmptyError)",
                  caught_type2 is LessonsShardError, str(caught_type2))

        # ---- load_shard_stream: canonical order + tolerates duplicates for gate ----
        stream = load_shard_stream(root)
        check("load_shard_stream: canonical family + numeric order [1, 2, 5, 6, 7, 3, 4]",
              _numbers(list(iter_lessons(stream))) == [1, 2, 5, 6, 7, 3, 4],
              str(_numbers(list(iter_lessons(stream)))))
        with tempfile.TemporaryDirectory() as t:
            dup_root = Path(t) / "dups"
            _write_fixture(dup_root, CORPUS_FILENAME, "#1: A (family-a.md)\n#1: A2 (family-b.md)\n")
            _write_fixture(dup_root, "lessons/family-a.md", "## 1. A\n**Principle:** Family A (r)\n")
            _write_fixture(dup_root, "lessons/family-b.md", "## 1. A2\n**Principle:** Family B (r)\n")
            dup_stream = load_shard_stream(dup_root)
            check("load_shard_stream: does not abort on duplicates (gate can validate)",
                  _numbers(list(iter_lessons(dup_stream))) == [1, 1],
                  str(_numbers(list(iter_lessons(dup_stream)))))

        # ---- next_lesson_number, select_append_shard, append_lesson ----
        check("next_lesson_number: sharded max(1..7)+1 == 8",
              next_lesson_number(root) == 8, str(next_lesson_number(root)))
        with tempfile.TemporaryDirectory() as t:
            app_root = Path(t) / "append_sharded"
            _write_fixture(app_root, CORPUS_FILENAME, _INDEX_FIXTURE)
            for rel, text in _SHARDS_FIXTURE.items():
                _write_fixture(app_root, rel, text)
            # 1) Normal append into existing single-shard family A.
            n_a, s_a = append_lesson(
                app_root, "New alpha", "**Principle:** Family A (r)\nalpha new\n"
            )
            check("append_lesson: sharded A gets #8 in family-a.md",
                  n_a == 8 and s_a == "family-a.md"
                  and load_lesson(app_root, 8).title == "New alpha",
                  f"{n_a}, {s_a}")
            # 2) Sub-shard append into H (has h1, h2, h10) targets numerically-last h10.
            n_h, s_h = append_lesson(
                app_root, "New H", "**Principle:** Family H (r)\nh new\n"
            )
            check("append_lesson: sub-shard targets numerically-last family-h10.md",
                  n_h == 9 and s_h == "family-h10.md"
                  and _numbers(load_family(app_root, "H")) == [5, 6, 7, 9],
                  f"{n_h}, {s_h}")
            # 3) Sub-shard overflow starts next numeric part family-h11.md.
            h10_size = shard_path(app_root, "family-h10.md").stat().st_size
            n_h2, s_h2 = append_lesson(
                app_root,
                "Overflow H",
                "**Principle:** Family H (overflow)\n" + ("z" * 40) + "\n",
                ceiling=h10_size + 20,
            )
            check("append_lesson: sub-shard overflow starts family-h11.md",
                  n_h2 == 10 and s_h2 == "family-h11.md"
                  and _numbers(load_family(app_root, "H")) == [5, 6, 7, 9, 10],
                  f"{n_h2}, {s_h2}")
            # 4) Unnumbered shard overflow (family-a.md -> family-a1.md).
            a_size = shard_path(app_root, "family-a.md").stat().st_size
            n_a2, s_a2 = append_lesson(
                app_root,
                "Overflow A",
                "**Principle:** Family A (overflow)\nbody\n",
                ceiling=a_size + 10,
            )
            check("append_lesson: unnumbered overflow starts family-a1.md",
                  n_a2 == 11 and s_a2 == "family-a1.md"
                  and _numbers(load_family(app_root, "A")) == [1, 8, 11],
                  f"{n_a2}, {s_a2}")
            # 5) New family without shard yet creates family-c.md.
            n_c, s_c = append_lesson(
                app_root, "First C", "**Principle:** Family C (r)\nc body\n"
            )
            check("append_lesson: new family creates family-c.md",
                  n_c == 12 and s_c == "family-c.md"
                  and _numbers(load_family(app_root, "C")) == [12],
                  f"{n_c}, {s_c}")
            # 5b) Exact rollover boundary pins >= (not >): with ceiling =
            #     last_size + 10, the largest staying entry is
            #     ceiling - last_size - 1 (= 9 bytes) and the entry that
            #     reaches the ceiling (10 bytes) rolls over.
            a1_size = shard_path(app_root, "family-a1.md").stat().st_size
            check(
                "select_append_shard: boundary entry at ceiling-last_size-1 stays",
                select_append_shard(app_root, "A", 9, ceiling=a1_size + 10)
                == "family-a1.md",
                str(a1_size),
            )
            check(
                "select_append_shard: boundary entry reaching ceiling rolls over",
                select_append_shard(app_root, "A", 10, ceiling=a1_size + 10)
                == "family-a2.md",
                str(a1_size),
            )
            # 6) Refuses multi-legal-tag append in sharded mode.
            expect_error(
                "append_lesson: multi-tag lesson refused loud",
                LessonsShardError,
                lambda: append_lesson(
                    app_root,
                    "Two families",
                    "**Principle:** Family A (a)\n**Principle:** Family B (b)\n",
                ),
            )
            # 7) Refuses duplicate explicit number.
            expect_error(
                "append_lesson: duplicate explicit number refused",
                LessonsIndexError,
                lambda: append_lesson(
                    app_root, "Dup", "**Principle:** Family A (r)\n", number=1
                ),
            )

        with tempfile.TemporaryDirectory() as t:
            leg_app = Path(t) / "append_legacy"
            _write_fixture(leg_app, CORPUS_FILENAME, _LEGACY_FIXTURE)
            n_l, s_l = append_lesson(
                leg_app, "Legacy five", "**Principle:** Family C (r)\nlegacy body\n"
            )
            check("append_lesson: legacy single-file fallback appends in place",
                  n_l == 5 and s_l == CORPUS_FILENAME
                  and not is_sharded(leg_app)
                  and load_lesson(leg_app, 5).title == "Legacy five",
                  f"{n_l}, {s_l}")

    # ---- Summary line ----
    if all_ok:
        print("selftest OK")
        return 0
    print("selftest FAILED")
    return 1
