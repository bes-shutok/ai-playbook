"""Witnesses for the plain-English rule lines (plan Task 2).

Each witness reads one skill file and requires a phrase word for word,
one witness per plan checkbox, in plan order:

1. the requirements buffer opens with a `## Dictionary` and the Step
   1.4 block shows this dictionary first (phase-1-requirements.md);
2. the `**Dictionary:**` line comes before the `**Goal:**` line in the
   Step 1.4 block (phase-1-requirements.md);
3. the `Clear technical English` pointer line in both
   phase-1-requirements.md and plan-format.md;
4. the Terms seed phrase in plan-format.md;
5. the buffer-dictionary review line in review-agents/documentation.md;
6. the done-check home names scripts/check_sentence_length.py in
   how-to-write-skills/SKILL.md (this witness turns GREEN in Task 9,
   which edits that file; this task reads it only).
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS = ROOT / "agents/skills/plans/phase-1-requirements.md"
PLAN_FORMAT = ROOT / "agents/skills/plans/plan-format.md"
DOCUMENTATION_LENS = ROOT / "agents/skills/review-agents/documentation.md"
HOW_TO_WRITE_SKILLS = ROOT / "agents/skills/how-to-write-skills/SKILL.md"


def read(path: Path) -> str:
    """The full text of one skill file."""
    return path.read_text(encoding="utf-8")


def line_index(lines: list[str], prefix: str) -> int:
    """The index of the first line that starts with the prefix, else -1."""
    for i, line in enumerate(lines):
        if line.startswith(prefix):
            return i
    return -1


def test_buffer_dictionary_opening_is_present():
    """Witness 1: the buffer opens with a dictionary, shown first."""
    text = read(REQUIREMENTS)
    assert "## Dictionary" in text
    assert "shows this dictionary first" in text


def test_dictionary_line_comes_before_goal_line():
    """Witness 2: the Step 1.4 block shows the dictionary before the goal."""
    lines = read(REQUIREMENTS).splitlines()
    dictionary = line_index(lines, "**Dictionary:**")
    goal = line_index(lines, "**Goal:**")
    assert dictionary != -1, "no line starts with **Dictionary:**"
    assert goal != -1, "no line starts with **Goal:**"
    assert dictionary < goal


def test_pointer_lines_name_the_hard_rule():
    """Witness 3: both plans modules carry the hard-rule pointer line."""
    assert "Clear technical English" in read(REQUIREMENTS)
    assert "Clear technical English" in read(PLAN_FORMAT)


def test_terms_seed_names_the_buffer_dictionary():
    """Witness 4: the plan template seeds Terms from the buffer dictionary."""
    text = read(PLAN_FORMAT)
    assert (
        "starts its `## Terms` from the dictionary of the requirements buffer"
        in text
    )


def test_review_line_checks_terms_against_the_buffer():
    """Witness 5: the documentation lens checks Terms against the buffer."""
    text = read(DOCUMENTATION_LENS)
    assert "must be in the buffer's `## Dictionary`" in text


def test_done_check_home_names_the_sentence_script():
    """Witness 6: the done-check home names the sentence script (Task 9)."""
    text = read(HOW_TO_WRITE_SKILLS)
    assert "scripts/check_sentence_length.py" in text
