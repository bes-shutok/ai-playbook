#!/usr/bin/env python3
"""Single CLI entry point for the lessons tool family (harness triage plan,
Task 7; origin 2026-09-18-harness-paperkeeping-triage-dismantle direction 4:
"Consolidate the lessons scripts behind one entry point with subcommands").

This hub owns ALL lessons CLI dispatch. The five subcommand modules stay in
place as importable libraries and keep their ``main(argv)`` and ``selftest()``
functions; each lost only its standalone ``if __name__ == "__main__"``
dispatch block, which moved here. ``lessons_corpus`` remains the
shared-primitives module and gains no CLI duty; it exposes ``selftest()``
only, which the aggregate selftest runs (family-shard plan Task 1).

Subcommands (module-delegated plus loader-backed read/append):

  index <path_or_root>             validate a lessons corpus file or sharded
                                   root (read-only; the learn Step 6.6 gate)
  adopt --tag-unclassified <path_or_root>
                                   backfill untagged lessons with
                                   'Family unclassified' (manual tool, never
                                   invoked automatically)
  classify --selftest              prompt-classifier fixtures (selftest only)
  migrate <project_lessons> [--dry-run]
                                   cross-project lesson migration (the module
                                   accepts --dry-run anywhere among its args)
  recall [--prompt P] [--session-id S] [--state-dir D] [--budget N]
         [--no-dedup] [--classifier C] [--selftest]
                                   the agent-agnostic recall core (the
                                   lessons-recall hooks call this subcommand)
  read <path_or_root> (--number N | --family KEY | --index | --all)
                                   read lessons or index entries through the
                                   lessons_corpus Loader API (both layouts)
  append <path_or_root> --title T [--body B | --body-file F] [--number N]
                                   append a lesson through the Loader API
                                   (body to family shard + index line when
                                   sharded; single-file fallback when legacy)
  selftest [--all | MODULE]        run one module's selftest, or all modules

Exit codes follow the delegated module: 0 ok, 1 failure, 2 usage error.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lessons_adopt  # noqa: E402
import lessons_classify  # noqa: E402
import lessons_corpus  # noqa: E402
import lessons_index  # noqa: E402
import lessons_migrate  # noqa: E402
import lessons_recall  # noqa: E402

#: Subcommand -> module owning that subcommand's dispatch. The module keeps
#: ``main(argv)`` and ``selftest()``; the hub adds nothing per-subcommand.
_MODULES = {
    "index": lessons_index,
    "adopt": lessons_adopt,
    "classify": lessons_classify,
    "migrate": lessons_migrate,
    "recall": lessons_recall,
}

#: Selftest registry in aggregate-report order: subcommand modules first,
#: then the selftest-only primitives module. ``lessons_corpus`` keeps its
#: no-CLI-duty contract by staying out of ``_MODULES``; dict insertion
#: order is the stable iteration and join order (family-shard plan Task 1).
_SELFTEST_MODULES = {**_MODULES, "corpus": lessons_corpus}

_HUB = Path(__file__).name

_USAGE = f"""usage: {_HUB} <subcommand> [args]

subcommands:
  index <path_or_root>              validate a lessons corpus file or sharded root
  adopt --tag-unclassified <path_or_root>
                                    backfill untagged lessons (manual tool)
  classify --selftest               classifier fixtures (selftest only)
  migrate <project_lessons> [--dry-run]
                                    cross-project lesson migration
  recall [--prompt P] [--session-id S] [flags]
                                    agent-agnostic recall core
  read <path_or_root> (--number N | --family KEY | --index | --all)
                                    read lessons or index via Loader API
  append <path_or_root> --title T [--body B | --body-file F] [--number N]
                                    append a lesson (shard + index, or legacy)
  selftest [--all | MODULE]         one module's selftest, or all modules
                                    (MODULE: {" | ".join(_SELFTEST_MODULES)})
"""


def _format_lesson(lesson: lessons_corpus.Lesson) -> str:
    body = "\n".join(lesson.body_lines)
    if body:
        return f"## {lesson.number}. {lesson.title}\n{body}\n"
    return f"## {lesson.number}. {lesson.title}\n"


def _run_read(argv: list[str]) -> int:
    """Read lessons or index entries through the lessons_corpus Loader API."""
    parser = argparse.ArgumentParser(
        prog=f"{_HUB} read",
        description="Read lessons or index entries through the Loader API.",
    )
    parser.add_argument("target", help="corpus file or corpus root directory")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--number", type=int, help="load one lesson by number")
    mode.add_argument("--family", help="load all lessons in one family")
    mode.add_argument("--index", action="store_true", help="print index entries")
    mode.add_argument("--all", action="store_true", help="load all lessons in index order")
    try:
        ns = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        return int(code) if isinstance(code, int) else 2

    try:
        if ns.index:
            entries = lessons_corpus.read_index(ns.target)
            for entry in entries.values():
                sys.stdout.write(
                    lessons_corpus.format_index_line(
                        entry.number, entry.title, entry.shard
                    )
                )
            return 0
        if ns.number is not None:
            lesson = lessons_corpus.load_lesson(ns.target, ns.number)
            sys.stdout.write(_format_lesson(lesson))
            return 0
        if ns.family is not None:
            lessons = lessons_corpus.load_family(ns.target, ns.family)
        else:
            lessons = lessons_corpus.load_all(ns.target)
        for lesson in lessons:
            sys.stdout.write(_format_lesson(lesson))
        return 0
    except lessons_corpus.LessonsCorpusNotFoundError as exc:
        # Absent corpus target is a usage error (exit 2), matching the index
        # subcommand's exit code for the same condition class.
        sys.stderr.write(f"{_HUB} read: {exc}\n")
        return 2
    except lessons_corpus.LessonsCorpusError as exc:
        sys.stderr.write(f"{_HUB} read: {exc}\n")
        return 1


def _run_append(argv: list[str]) -> int:
    """Append one lesson through ``lessons_corpus.append_lesson``."""
    parser = argparse.ArgumentParser(
        prog=f"{_HUB} append",
        description=(
            "Append one lesson through the Loader API (body to family shard "
            "plus index line when sharded; single-file fallback when legacy)."
        ),
    )
    parser.add_argument("target", help="corpus file or corpus root directory")
    parser.add_argument("--title", required=True, help="single-line lesson title")
    body_src = parser.add_mutually_exclusive_group()
    body_src.add_argument("--body", default=None, help="lesson body text")
    body_src.add_argument("--body-file", default=None, help="file containing lesson body")
    parser.add_argument(
        "--number",
        type=int,
        default=None,
        help="explicit lesson number (default: max across index and shards + 1)",
    )
    parser.add_argument(
        "--ceiling",
        type=int,
        default=lessons_corpus.SINGLE_READ_CEILING,
        help=f"sub-shard byte ceiling (default: {lessons_corpus.SINGLE_READ_CEILING})",
    )
    try:
        ns = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        return int(code) if isinstance(code, int) else 2

    if ns.body is not None:
        body = ns.body
    elif ns.body_file is not None:
        try:
            body = Path(ns.body_file).read_text(encoding="utf-8")
        except OSError as exc:
            sys.stderr.write(f"{_HUB} append: cannot read {ns.body_file}: {exc}\n")
            return 2
    else:
        body = sys.stdin.read()

    try:
        assigned, target_file = lessons_corpus.append_lesson(
            ns.target,
            ns.title,
            body,
            number=ns.number,
            ceiling=ns.ceiling,
        )
    except ValueError as exc:
        sys.stderr.write(f"{_HUB} append: {exc}\n")
        return 2
    except lessons_corpus.LessonsCorpusNotFoundError as exc:
        # Absent corpus target is a usage error (exit 2), matching read/index.
        sys.stderr.write(f"{_HUB} append: {exc}\n")
        return 2
    except lessons_corpus.LessonsCorpusError as exc:
        sys.stderr.write(f"{_HUB} append: {exc}\n")
        return 1

    print(f"appended: #{assigned} ({target_file})")
    return 0


def _run_selftest_all() -> int:
    """Run every module's selftest in stable order; report one line per
    module plus an aggregate verdict. Return 0 only when all pass."""
    results: list[tuple[str, int]] = []
    for name in _SELFTEST_MODULES:
        rc = _SELFTEST_MODULES[name].selftest()
        results.append((name, rc))
        print(f"{_HUB} selftest: {name} {'OK' if rc == 0 else 'FAILED'}")
    failed = [name for name, rc in results if rc != 0]
    passed = len(results) - len(failed)
    if not failed:
        print(f"{_HUB} selftest --all: OK ({passed}/{len(results)} modules)")
        return 0
    print(
        f"{_HUB} selftest --all: FAILED ({passed}/{len(results)} passed; "
        f"failing: {', '.join(failed)})"
    )
    return 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args:
        sys.stderr.write(_USAGE)
        return 2
    cmd, rest = args[0], args[1:]
    if cmd == "selftest":
        if not rest or rest == ["--all"]:
            return _run_selftest_all()
        if len(rest) == 1 and rest[0] in _SELFTEST_MODULES:
            return _SELFTEST_MODULES[rest[0]].selftest()
        sys.stderr.write(
            f"{_HUB}: selftest takes --all or one of: "
            f"{', '.join(_SELFTEST_MODULES)}\n"
        )
        return 2
    if cmd == "read":
        return _run_read(rest)
    if cmd == "append":
        return _run_append(rest)
    module = _MODULES.get(cmd)
    if module is None:
        sys.stderr.write(f"{_HUB}: unknown subcommand {cmd!r}\n{_USAGE}")
        return 2
    return module.main(rest)


if __name__ == "__main__":
    raise SystemExit(main())
