"""Witnesses for the sentence-length report script (check_sentence_length.py).

Each witness builds its own Markdown fixture in a temp directory and drives
the script: module-level anchors directly (prose_lines, sentence_lengths)
and the real CLI through a subprocess for every report and outcome witness,
asserting the outcome contract from scripts/OUTCOME_CONTRACT.md (exit 0
pass / exit 1 fail / exit 3 tool_error, the final OUTCOME: line last on
stdout, and no file ever written).
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check_sentence_length.py"

# Collection-time module-load pin: the anchors must exist for this test
# module to even collect, so a missing implementation fails at collection.
_spec = importlib.util.spec_from_file_location(
    "check_sentence_length_under_test", SCRIPT_PATH
)
MODULE = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = MODULE
_spec.loader.exec_module(MODULE)


def words(count, start=1):
    """A plain-word run of exactly `count` whitespace-separated words."""
    return " ".join(f"word{i}" for i in range(start, start + count))


def sentence(count, start=1):
    """One complete sentence of exactly `count` words, period included."""
    run = words(count, start)
    return run[0].upper() + run[1:] + "."


def write_fixture(tmp_path, name, lines):
    """Write a Markdown fixture of one block per line; return its path."""
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def run_cli(*args):
    """Drive the real CLI; return (exit code, stdout, stderr)."""
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *[str(arg) for arg in args]],
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout, proc.stderr


def test_prose_lines_yields_only_prose_lines(tmp_path):
    prose_line = "The one prose line sits here."
    fixture = "\n".join(
        [
            "---",
            "title: fixture",
            "---",
            "",
            "```text",
            "code line one stays out",
            "```",
            "",
            "## A heading stays out",
            "",
            "| Column | Value |",
            "|---|---|",
            "| a | b |",
            "",
            "> A block quote stays out.",
            "",
            prose_line,
            "",
        ]
    )
    path = tmp_path / "mixed.md"
    path.write_text(fixture, encoding="utf-8")
    expected_lineno = fixture.splitlines().index(prose_line) + 1

    selected = list(MODULE.prose_lines(fixture))
    assert selected == [(expected_lineno, prose_line)]

    rc, out, _ = run_cli(path)
    assert rc == 0
    assert f"{path}: 1 sentences, 0 over 20 words, 0 over 25 words" in out.splitlines()
    assert out.splitlines()[-1] == "OUTCOME: pass"


def test_sentence_lengths_counts_a_code_span_as_one_word():
    # The first code span hides ". The" on purpose: a span is atomic, so the
    # period inside it must never split the sentence.
    line = f"{words(12)} `a.py. The b` {words(12, start=13)} `x.sh`"
    assert MODULE.sentence_lengths(line) == [26]


def test_sentence_lengths_splits_two_sentences_on_one_line():
    line = f"{sentence(10)} {sentence(30)}"
    assert MODULE.sentence_lengths(line) == [10, 30]


def test_boundaries_report_21_25_26_only_and_fail(tmp_path):
    path = write_fixture(
        tmp_path,
        "bounds.md",
        [sentence(20), sentence(21), sentence(25), sentence(26)],
    )
    rc, out, _ = run_cli(path)
    assert rc == 1
    assert out.splitlines() == [
        f"{path}:2: 21 words",
        f"{path}:3: 25 words",
        f"{path}:4: 26 words",
        f"{path}: 4 sentences, 3 over 20 words, 1 over 25 words",
        "OUTCOME: fail",
    ]


def test_main_reports_each_long_sentence_and_fails(tmp_path):
    path = write_fixture(tmp_path, "report.md", [sentence(30), sentence(22)])
    rc, out, _ = run_cli(path)
    assert rc == 1
    assert out.splitlines() == [
        f"{path}:1: 30 words",
        f"{path}:2: 22 words",
        f"{path}: 2 sentences, 2 over 20 words, 1 over 25 words",
        "OUTCOME: fail",
    ]


def test_main_passes_when_no_sentence_exceeds_25_words(tmp_path):
    # A 22-word sentence is reported (over 20) yet the run passes (the fail
    # threshold is over 25, not over 20).
    path = write_fixture(tmp_path, "clean.md", [sentence(22), sentence(8)])
    rc, out, _ = run_cli(path)
    assert rc == 0
    assert out.splitlines() == [
        f"{path}:1: 22 words",
        f"{path}: 2 sentences, 1 over 20 words, 0 over 25 words",
        "OUTCOME: pass",
    ]


def test_missing_path_is_tool_error_and_writes_nothing(tmp_path):
    missing = tmp_path / "no-such-file.md"
    rc, out, _ = run_cli(missing)
    assert rc == 3
    assert out.splitlines()[-1] == "OUTCOME: tool_error"
    assert "no-such-file.md" in out
    assert list(tmp_path.iterdir()) == []


def test_word_tokens_keep_hyphenated_and_unicode_words_whole():
    line = "The done-check re-derive pair and one résumé naïve count."
    assert MODULE.sentence_lengths(line) == [9]


def test_lowercase_follower_after_terminator_does_not_split():
    # "e.g." is two word tokens (the period splits it), yet the sentence
    # stays whole: a lower-case follower never starts a new sentence.
    line = f"{words(8)} e.g. the {words(8, start=9)} run ends here."
    assert MODULE.sentence_lengths(line) == [22]


def test_straight_single_quote_follower_splits_sentences():
    line = f"{sentence(10)} 'A quoted run of eight words sits here.'"
    assert MODULE.sentence_lengths(line) == [10, 8]


def test_first_file_over_limit_drives_the_outcome(tmp_path):
    first = write_fixture(tmp_path, "first.md", [sentence(26)])
    second = write_fixture(tmp_path, "second.md", [sentence(8)])
    rc, out, _ = run_cli(first, second)
    assert rc == 1
    assert out.splitlines() == [
        f"{first}:1: 26 words",
        f"{first}: 1 sentences, 1 over 20 words, 1 over 25 words",
        f"{second}: 1 sentences, 0 over 20 words, 0 over 25 words",
        "OUTCOME: fail",
    ]


def test_zero_args_is_a_usage_tool_error():
    rc, out, _ = run_cli()
    assert rc == 3
    assert out.splitlines()[-1] == "OUTCOME: tool_error"


def test_mixed_operands_report_readable_and_tool_error_dominates(tmp_path):
    # The readable operand still gets its full report; the missing one turns
    # the whole run into a tool error (error line names the path, OUTCOME last).
    good = write_fixture(tmp_path, "good.md", [sentence(8)])
    missing = tmp_path / "no-such-file.md"
    rc, out, _ = run_cli(good, missing)
    assert rc == 3
    assert f"{good}: 1 sentences, 0 over 20 words, 0 over 25 words" in out.splitlines()
    assert "no-such-file.md" in out
    assert out.splitlines()[-1] == "OUTCOME: tool_error"


def test_directory_operand_is_a_tool_error_beside_a_readable_file(tmp_path):
    good = write_fixture(tmp_path, "good.md", [sentence(8)])
    rc, out, _ = run_cli(tmp_path, good)
    assert rc == 3
    assert f"{good}: 1 sentences, 0 over 20 words, 0 over 25 words" in out.splitlines()
    assert str(tmp_path) in out
    assert out.splitlines()[-1] == "OUTCOME: tool_error"
