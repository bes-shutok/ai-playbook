#!/usr/bin/env python3
"""Sentence-length report for Markdown files (read-only).

Reports the prose sentences that exceed the two limits of the hard rule
"Clear technical English" (`docs/AGENTS.md`): rule 5.1 caps an instruction
sentence at 20 words and rule 6.3 caps a description sentence at 25 words.
The script cannot tell an instruction sentence from a description sentence,
so it prints an evidence line for every sentence over 20 words and fails
only when a sentence has more than 25 words.

Selection: prose lines only. Skipped: front matter, fenced code blocks (and
their content), ATX headings, table rows (a leading pipe), block quotes, and
blank lines. Inside prose, a code span counts as one word; a word is a run
of letters, digits, apostrophes, or hyphens that holds at least one letter
or digit. A sentence ends at a period, a question mark, or an exclamation
mark that is followed by whitespace and then an upper-case letter, a quote,
a bracket, or a backtick; a trailing part of a line that holds words is a
final sentence. Sentences never run across lines.

Report shape: one evidence line per sentence over 20 words
(`<path>:<line>: <N> words`, the line number of the sentence's line), one
summary line per file (`<path>: <S> sentences, <O> over 20 words, <F> over
25 words`), and the final `OUTCOME:` line.

Outcome contract (`scripts/OUTCOME_CONTRACT.md`): exit 0 pass, exit 1 fail
(some sentence over 25 words), exit 3 tool error. No indeterminate class is
modeled: readable Markdown is either reported or the run is a tool error.
A missing or unreadable operand, or a usage violation, is a tool error; the
report still covers every readable operand and the tool error dominates the
final outcome. `--help` is a metadata exit with no `OUTCOME:` line.

Read-only pledge: the script opens its operands read-only and never writes,
replaces, or removes any file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Outcome contract (scripts/OUTCOME_CONTRACT.md).
OUTCOME_PASS = "pass"
OUTCOME_FAIL = "fail"
OUTCOME_TOOL_ERROR = "tool_error"

INSTRUCTION_LIMIT = 20
DESCRIPTION_LIMIT = 25

FRONT_MATTER_DELIMITER = "---"

FENCE_MARKER_RE = re.compile(r"^(`{3,}|~{3,})")

# A code span is one word. The replacement keeps the backticks so the
# sentence splitter still sees them, and drops the span content, so a
# period inside a span can never split a sentence.
CODE_SPAN_RE = re.compile(r"`+[^`]*`+")
CODE_SPAN_PLACEHOLDER = "`codespan`"

# A sentence break: a terminator, whitespace, then a follower that can
# start a new sentence (upper-case letter, quote, bracket, or backtick).
SENTENCE_BREAK_RE = re.compile(r"[.?!](?=\s+(?=[A-Z\"'“”‘’(\[{`]))")

# A word holds at least one letter or digit; apostrophes and hyphens ride
# inside it (state-file is one word; a bare --- is not a word). Letters are
# Unicode letters, so a non-ASCII word counts once, not per ASCII run.
WORD_RE = re.compile(r"[^\W_]+(?:['’-]+[^\W_]+)*")


def prose_lines(text: str):
    """Yield (line_number, line) for each prose line of a Markdown text.

    Skipped: front matter, fenced code blocks and their content, ATX
    headings, table rows, block quotes, and blank lines.
    """
    lines = text.splitlines()
    in_front_matter = bool(lines) and lines[0].strip() == FRONT_MATTER_DELIMITER
    fence = None
    for lineno, line in enumerate(lines, start=1):
        if in_front_matter:
            if lineno > 1 and line.strip() == FRONT_MATTER_DELIMITER:
                in_front_matter = False
            continue
        stripped = line.strip()
        if fence is not None:
            if stripped.startswith(fence[0] * 3) and set(stripped) <= {fence[0], " "}:
                fence = None
            continue
        marker = FENCE_MARKER_RE.match(stripped)
        if marker:
            fence = marker.group(1)
            continue
        if not stripped or stripped.startswith(("#", "|", ">")):
            continue
        yield lineno, line


def sentence_lengths(line: str) -> list[int]:
    """Split one prose line into sentences; return each sentence's word count."""
    protected = CODE_SPAN_RE.sub(CODE_SPAN_PLACEHOLDER, line)
    counts = []
    for part in SENTENCE_BREAK_RE.split(protected):
        word_count = len(WORD_RE.findall(part))
        if word_count:
            counts.append(word_count)
    return counts


class _ToolErrorParser(argparse.ArgumentParser):
    """A usage violation is a tool error (exit 3), never argparse's exit 2."""

    def error(self, message: str):
        print(f"error: {message}", file=sys.stderr)
        print(f"OUTCOME: {OUTCOME_TOOL_ERROR}")
        raise SystemExit(3)


def report_file(path: Path, text: str) -> tuple[int, int, int]:
    """Print the evidence lines of one file; return (sentences, over 20, over 25)."""
    sentences = over_twenty = over_twenty_five = 0
    for lineno, line in prose_lines(text):
        for word_count in sentence_lengths(line):
            sentences += 1
            if word_count > INSTRUCTION_LIMIT:
                over_twenty += 1
                print(f"{path}:{lineno}: {word_count} words")
            if word_count > DESCRIPTION_LIMIT:
                over_twenty_five += 1
    print(
        f"{path}: {sentences} sentences, {over_twenty} over 20 words, "
        f"{over_twenty_five} over 25 words"
    )
    return sentences, over_twenty, over_twenty_five


def main(argv: list[str] | None = None) -> int:
    parser = _ToolErrorParser(
        description="Report Markdown sentences over 20 and 25 words (read-only)."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="Markdown files to report on.",
    )
    args = parser.parse_args(argv)
    if not args.paths:
        parser.error("no Markdown file given")

    tool_error = False
    any_over_limit = False
    for path in args.paths:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"error: cannot read {path}: {exc}")
            tool_error = True
            continue
        _, _, over_twenty_five = report_file(path, text)
        if over_twenty_five:
            any_over_limit = True

    if tool_error:
        print(f"OUTCOME: {OUTCOME_TOOL_ERROR}")
        return 3
    if any_over_limit:
        print(f"OUTCOME: {OUTCOME_FAIL}")
        return 1
    print(f"OUTCOME: {OUTCOME_PASS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
