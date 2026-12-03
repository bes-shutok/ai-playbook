#!/usr/bin/env python3
"""Tests for the lesson scope duplicate validator (check_lesson_scope.py)."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import difflib
import unittest.mock

SCRIPT_PATH = Path(__file__).resolve().parent / "check_lesson_scope.py"

RULE_A = (
    "When a configuration rollout expands the pull request scope beyond its "
    "original title, update the title before merging so reviewers can rely on "
    "the title as the scope of record for later audits and incident tracing."
)

RULE_B = (
    "Before renaming a shared database column, grep every repository that "
    "consumes the schema and file the migration plan with each consuming team, "
    "because silent consumers break at runtime long after the rename lands."
)

SHORT_POINTER = "See the company guidelines master for the rollout title scope rule."

TAIL = (
    "This witness tail documents where the rule was first applied and why "
    "the audit trail keeps the rollout title as the scope of record for "
    "every later incident trace."
)

# Exactly 25 words (MIN_RULE_WORDS); see test_exact_min_word_boundary_flagged.
EXACT_MIN_BODY = (
    "A boundary rule body repeated verbatim in both files with exactly "
    "the minimum number of normalized words required for the duplicate "
    "floor to apply here"
)

# Shared clean-run fixture: a topically distinct rule body used by both
# the no-duplicate pin and the empty-stderr pin so the pair cannot drift.
DIVERGENT_BODY = (
    "Before approving a rollout, verify that the feature flag "
    "default matches the intended launch state, because a wrong "
    "default silently ships the change to every environment and "
    "defeats the staged ramp plan."
)

# Characterization fixtures pinning the two fence-closer conjuncts (same
# character; nothing but whitespace after the run). The triple-backtick
# runs sit mid-line inside the string literals; both bodies were probed
# verbatim to exit 1 on the correct parser and exit 2 (unclosed fence)
# under the corresponding single-conjunct mutant.
FENCE_TILDE_BODY = f"{RULE_A}\n\n" + "```bash\n~~~\nprintf titles\n```\n"
FENCE_TRAILING_BODY = f"{RULE_A}\n\n" + "```text\n```bash extra\n### fake heading\n```\n"


def _run(*args: str) -> tuple[int, str, str]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout, proc.stderr


def _load_validator_module():
    # Direct import for unit-level assertions: register in sys.modules
    # before exec_module so the frozen dataclass resolves its module.
    spec = importlib.util.spec_from_file_location("check_lesson_scope_under_test", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class CheckLessonScopeTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.corpus = self.dir / "development_lessons.md"
        self.master = self.dir / "company-guidelines.md"

    def _write(self, path: Path, text: str) -> Path:
        path.write_text(text, encoding="utf-8")
        return path

    def _corpus_with(self, heading: str, body: str) -> str:
        return f"# Project lessons\n\n## {heading}\n\n{body}\n"

    def _master_with(self, heading: str, body: str) -> str:
        return f"# Company guidelines\n\n## {heading}\n\n{body}\n"

    def test_verbatim_duplicate_flagged(self) -> None:
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", RULE_A))
        # Leading paragraph puts the master heading on line 5 while the
        # corpus heading sits on line 3, so the line-number fields below
        # cannot pass by coincidence.
        self._write(
            self.master,
            f"# Company guidelines\n\nThis master governs shared engineering rules.\n\n"
            f"## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n",
        )
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)
        self.assertIn("development_lessons.md:3", out)
        self.assertIn("company-guidelines.md:5", out)
        self.assertIn("Keep rollout PR titles in sync", out)

    def test_near_verbatim_duplicate_flagged(self) -> None:
        noisy_body = "  When   a CONFIGURATION rollout\nexpands the pull request scope beyond its original title, update the title before merging so reviewers can rely on the title as the scope of record for later audits and incident tracing.  "
        self._write(self.corpus, self._corpus_with("7. Keep Rollout PR Titles In Sync", noisy_body))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)
        self.assertIn("development_lessons.md", out)
        self.assertIn("company-guidelines.md", out)

    def test_near_verbatim_with_real_edits_flagged(self) -> None:
        reworded = (
            "When a config rollout grows the pull request scope past its "
            "original title, update the title before merging so reviewers can "
            "treat the title as the scope of record for later audits and "
            "incident tracing."
        )
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", reworded))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)

    def test_divergent_rule_bodies_clean(self) -> None:
        self._write(self.corpus, self._corpus_with("12. Verify flag defaults before approval", DIVERGENT_BODY))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_h4_subheading_does_not_split_block(self) -> None:
        body = f"{RULE_A}\n\n#### Evidence\n\nThe audit trail confirmed the title update."
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", body))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", body))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)

    def test_headingless_file_is_one_block(self) -> None:
        self._write(self.corpus, f"{RULE_A}\n")
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)

    def test_multilevel_enum_heading_pairs_with_unnumbered(self) -> None:
        # This test covers the numbered-vs-unnumbered pair-detection
        # path only: the corpus enum heading still pairs with the
        # unnumbered master heading. It cannot discriminate _ENUM_RE,
        # because the DUPLICATE line prints the raw headings verbatim;
        # the enum strip itself is enforced at code level.
        self._write(self.corpus, self._corpus_with("12.3. Keep rollout PR titles in sync", RULE_A))
        self._write(self.master, self._master_with("Keep rollout PR titles in sync", RULE_A))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)
        self.assertIn("development_lessons.md:3 12.3. Keep rollout PR titles in sync", out)
        self.assertIn("company-guidelines.md:3 Keep rollout PR titles in sync", out)

    def test_multiple_duplicates_each_reported(self) -> None:
        corpus_text = (
            f"# Project lessons\n\n## 12. Keep rollout PR titles in sync\n\n{RULE_A}\n\n"
            f"## 13. Grep consumers before column renames\n\n{RULE_B}\n"
        )
        master_text = (
            f"# Company guidelines\n\n## 51. Grep consumers before column renames\n\n{RULE_B}\n\n"
            f"## 52. Keep rollout PR titles in sync\n\n{RULE_A}\n"
        )
        self._write(self.corpus, corpus_text)
        self._write(self.master, master_text)
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        dup_lines = [line for line in out.splitlines() if line.startswith("DUPLICATE:")]
        self.assertEqual(len(dup_lines), 2)
        self.assertIn("Keep rollout PR titles in sync", out)
        self.assertIn("Grep consumers before column renames", out)

    def test_project_only_rule_clean(self) -> None:
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", RULE_A))
        self._write(self.master, self._master_with("51. Grep consumers before column renames", RULE_B))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_witness_pointer_clean(self) -> None:
        self._write(self.corpus, self._corpus_with("12. Rollout title witness", SHORT_POINTER))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_temporary_note_no_false_positive(self) -> None:
        note = "Session note: the rollout title scope discussion is parked until the audit meeting next week."
        self._write(self.corpus, self._corpus_with("Parking lot", note))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_ecosystem_tier_out_of_comparison(self) -> None:
        # Ecosystem-tier files (language guidelines) stay out of the
        # comparison unless passed explicitly. Invocation 1: corpus and
        # master hold distinct rules, so the run is clean even though a
        # third ecosystem file repeats the corpus rule verbatim.
        # Invocation 2: the same ecosystem file passed as the master
        # argument IS compared and flags the duplicate, proving the
        # comparison set is exactly the two CLI arguments.
        language_file = self.dir / "python_guidelines.md"
        self._write(language_file, f"# Python guidelines\n\n## 9. Keep rollout PR titles in sync\n\n{RULE_A}\n")
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", RULE_A))
        self._write(self.master, self._master_with("51. Grep consumers before column renames", RULE_B))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)
        code, out, _err = _run(str(self.corpus), str(language_file))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)

    def test_missing_company_master_clean(self) -> None:
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", RULE_A))
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertIn("WARNING:", err)

    def test_missing_corpus_clean(self) -> None:
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertIn("WARNING:", err)

    def test_empty_path_argument_exit_two(self) -> None:
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, _out, err = _run("", str(self.master))
        self.assertEqual(code, 2)
        self.assertIn("usage", err)
        code, _out, err = _run("   ", str(self.master))
        self.assertEqual(code, 2)
        self.assertIn("usage", err)

    def test_non_utf8_corpus_exit_two(self) -> None:
        self.corpus.write_bytes(b"# Project lessons\n\n## 12. Bad encoding\n\n\xff\n")
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 2)
        self.assertIn("ERROR:", err)
        self.assertNotIn("DUPLICATE:", out)

    def test_usage_error_exit_two(self) -> None:
        code, _out, err = _run()
        self.assertEqual(code, 2)
        self.assertIn("usage", err)
        code, _out, err = _run(str(self.corpus))
        self.assertEqual(code, 2)
        self.assertIn("usage", err)

    def test_extra_argument_exit_two(self) -> None:
        extra = self.dir / "extra.md"
        code, _out, err = _run(str(self.corpus), str(self.master), str(extra))
        self.assertEqual(code, 2)
        self.assertIn("usage", err)

    def test_unreadable_corpus_exit_two(self) -> None:
        if os.geteuid() == 0:
            self.skipTest("running as root; permission bits do not block reads")
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", RULE_A))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        os.chmod(self.corpus, 0o000)
        self.addCleanup(os.chmod, self.corpus, 0o644)
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 2)
        self.assertIn("ERROR:", err)

    def test_unreadable_company_master_exit_two(self) -> None:
        if os.geteuid() == 0:
            self.skipTest("running as root; permission bits do not block reads")
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", RULE_A))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        os.chmod(self.master, 0o000)
        self.addCleanup(os.chmod, self.master, 0o644)
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 2)
        self.assertIn("ERROR:", err)

    def test_exact_min_word_boundary_flagged(self) -> None:
        # Loud pin on the word counts so fixture drift is visible: the
        # duplicated body is exactly 25 normalized words (MIN_RULE_WORDS)
        # and must be flagged; the truncated variant is exactly 24 words
        # and must stay clean.
        words = EXACT_MIN_BODY.split()
        self.assertEqual(len(words), 25, "fixture drift: EXACT_MIN_BODY must be exactly 25 words")
        self._write(self.corpus, f"{EXACT_MIN_BODY}\n")
        self._write(self.master, f"{EXACT_MIN_BODY}\n")
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)
        truncated = " ".join(words[:24])
        self.assertEqual(len(truncated.split()), 24, "fixture drift: truncated variant must be exactly 24 words")
        self._write(self.corpus, f"{truncated}\n")
        self._write(self.master, f"{truncated}\n")
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_shared_preamble_not_compared(self) -> None:
        # Content before the first heading is a preamble, not a block.
        # Folding-mutant rationale: the two headed bodies are IDENTICAL
        # short witnesses (under the 25-word floor), so a parse_blocks
        # change that folds the identical >=25-word preamble into the
        # first compared block pairs the preamble at ratio 1.0 and fails
        # this test; the correct parser compares only the short witness
        # pair, which stays under the floor, so the run is clean.
        self.assertGreaterEqual(len(EXACT_MIN_BODY.split()), 25)
        self._write(
            self.corpus,
            f"{EXACT_MIN_BODY}\n\n## 12. Rollout title witness\n\n{SHORT_POINTER}\n",
        )
        self._write(
            self.master,
            f"{EXACT_MIN_BODY}\n\n## 51. Rollout title witness\n\n{SHORT_POINTER}\n",
        )
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_short_identical_body_stays_clean(self) -> None:
        self._write(self.corpus, self._corpus_with("12. Rollout witness", SHORT_POINTER))
        self._write(self.master, self._master_with("51. Rollout witness", SHORT_POINTER))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_fenced_hash_line_does_not_split(self) -> None:
        # A `#`-prefixed line inside a fenced code block is body text,
        # not a heading: the verbatim duplicated rule stays one block per
        # file and must still be flagged.
        body = (
            f"{RULE_A}\n\n"
            "```bash\n# not a heading: setup comment inside the fence\n"
            "echo check titles\n```\n"
        )
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", body))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", body))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)

    def test_distinct_fenced_content_stays_clean(self) -> None:
        # Identical prose but materially different fenced content (with
        # heading-like lines inside the fences) is one block per file;
        # the full-block ratio lands well under DUPLICATE_RATIO, so the
        # pair stays clean. A fence-blind parser would split at the
        # in-fence `##` lines and compare the identical prose fragments.
        corpus_body = (
            f"{RULE_A}\n\nRunbook excerpt:\n\n"
            "```text\n## Before merge: confirm title scope\n"
            "## After merge: log the title as scope of record\n```\n"
        )
        master_body = (
            f"{RULE_A}\n\nRunbook excerpt:\n\n"
            "~~~text\n## Grep the rollout diff for scope growth\n"
            "## Ask the author to retitle the request\n~~~\n"
        )
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", corpus_body))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", master_body))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_reworded_beyond_ratio_threshold_clean(self) -> None:
        # Pins the upper side of DUPLICATE_RATIO: a topically related
        # but materially rewritten body must stay clean. Measured
        # SequenceMatcher(autojunk=False) ratio against RULE_A (block
        # text including normalized heading): 0.864, between 0.80 and
        # 0.87 and under the 0.90 threshold.
        reworded = (
            "When a configuration rollout widens the pull request scope beyond its "
            "original title, update the title before merge so reviewers can treat "
            "the title as the record of scope for audits and tracing of incidents."
        )
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", reworded))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertNotIn("DUPLICATE:", out)

    def test_heading_normalization_contract(self) -> None:
        module = _load_validator_module()
        self.assertEqual(module._normalize("## 12.3. Keep Rollout PR Titles"), "keep rollout pr titles")
        self.assertEqual(module._normalize("### 7. Rule"), "rule")
        self.assertEqual(module._normalize("##  Sloppy   heading  text "), "sloppy heading text")

    def test_stray_standalone_fence_not_clean(self) -> None:
        # A stray standalone fence line opens a fence that never closes;
        # the verbatim duplicated rule after it must not read as a clean
        # pass. With the unclosed-fence loud failure the run exits 2.
        corpus_text = (
            "# Project lessons\n\n## 12. Setup notes\n\n```\n\n"
            f"## 13. Keep rollout PR titles in sync\n\n{RULE_A}\n"
        )
        self._write(self.corpus, corpus_text)
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 2)
        self.assertNotIn("DUPLICATE:", out)
        self.assertIn("ERROR: unclosed code fence", err)

    def test_inner_fence_inside_longer_wrapper_does_not_close(self) -> None:
        # An inner ``` line inside a ```` wrapper does not close the outer
        # fence (CommonMark: same character, run at least as long as the
        # opener, trailing whitespace only). The rule spanning the wrapper
        # stays one block per file and still matches.
        body = (
            f"{RULE_A}\n\n"
            "````text\n```bash\n# not a heading: inner fence\n```\n````\n"
        )
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", body))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", body))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)

    def test_unclosed_fence_exit_two(self) -> None:
        # A fence still open at EOF is a loud tool failure: exit 2 with
        # the ERROR line naming the file and the opening line on stderr.
        self._write(self.corpus, "# Project lessons\n\n## 12. Setup\n\n```bash\necho check titles\n")
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 2)
        self.assertNotIn("DUPLICATE:", out)
        self.assertIn("ERROR: unclosed code fence", err)
        self.assertIn(str(self.corpus), err)
        self.assertIn("line 5", err)

    def test_zero_block_corpus_warns(self) -> None:
        # An existing corpus file that parses to zero blocks warns on
        # stderr (done WARNING semantics stop the commit); exit stays 0
        # so direct personal-repo runs keep the cold-start contract.
        self._write(self.corpus, "")
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertIn("WARNING:", err)
        self.assertIn(str(self.corpus), err)

    def test_whitespace_only_corpus_warns(self) -> None:
        # A corpus wiped to blank lines must not parse as a silent clean
        # block: same zero-block WARNING contract as an empty file.
        self._write(self.corpus, "\n   \n")
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertIn("WARNING:", err)
        self.assertIn(str(self.corpus), err)

    def test_h3_heading_does_not_split_blocks(self) -> None:
        # h3 and deeper headings are body text inside their block (the
        # h1/h2 boundary amendment), so this parses to a single block.
        module = _load_validator_module()
        text = "# Top\nintro\n\n### Sub\nbody\n"
        blocks = module.parse_blocks(text)
        self.assertEqual([block.line for block in blocks], [1])

    def test_h3_split_duplicate_evasion_closed(self) -> None:
        # A duplicated rule whose corpus copy carries an internal h3
        # subheading must not split into fragments that individually miss
        # the 25-word floor or the ratio gate; the pair is a duplicate.
        self._write(self.corpus, self._corpus_with("12. Rollout title rule", f"{RULE_A}\n\n### Subsection\n\n{TAIL}"))
        self._write(self.master, self._master_with("51. Rollout title rule", f"{RULE_A}\n\n{TAIL}"))
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)

    def test_tilde_line_does_not_close_backtick_fence(self) -> None:
        # Pins the same-character closer conjunct: a `~~~` line does not
        # close an open ``` fence, so the verbatim duplicated rule stays
        # one block per file and is flagged. Under a mutant that closes on
        # any fence character, the trailing ``` line opens an unclosed
        # fence and the run exits 2 instead.
        self._write(self.corpus, self._corpus_with("12. Rule", FENCE_TILDE_BODY))
        self._write(self.master, self._master_with("51. Rule", FENCE_TILDE_BODY))
        code, out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)
        self.assertEqual(err, "")

    def test_fence_line_with_trailing_text_does_not_close(self) -> None:
        # Pins the no-trailing-content closer conjunct: a ```-run line
        # with trailing info text ("```bash extra") does not close the
        # open fence, so the duplicated rule (including the in-fence fake
        # heading) stays one block per file and is flagged. Under a mutant
        # that closes on any trailing text, the final ``` opens an
        # unclosed fence and the run exits 2 instead.
        self._write(self.corpus, self._corpus_with("12. Rule", FENCE_TRAILING_BODY))
        self._write(self.master, self._master_with("51. Rule", FENCE_TRAILING_BODY))
        code, out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)
        self.assertEqual(err, "")

    def test_zero_block_master_warns(self) -> None:
        # Master-side mirror of test_zero_block_corpus_warns: an existing
        # master file that parses to zero blocks warns on stderr (done
        # WARNING semantics stop the commit); exit stays 0 so direct
        # personal-repo runs keep the cold-start contract.
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", RULE_A))
        self._write(self.master, "")
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertIn("WARNING:", err)
        self.assertIn(str(self.master), err)

    def test_warning_lines_only_in_documented_conditions(self) -> None:
        # WARNING is emitted only for a missing file or a zero-block
        # file; a clean run and a duplicate run must both keep stderr
        # completely empty so gate consumers stop on WARNING lines only
        # in the documented cold-start/zero-block conditions.
        self._write(self.corpus, self._corpus_with("12. Verify flag defaults before approval", DIVERGENT_BODY))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self._write(self.corpus, self._corpus_with("12. Keep rollout PR titles in sync", RULE_A))
        self._write(self.master, self._master_with("51. Keep rollout PR titles in sync", RULE_A))
        code, _out, err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertEqual(err, "")


if __name__ == "__main__":
    unittest.main()


class FocusModeTest(unittest.TestCase):
    """The focused cross-corpus duplicate check (the
    lesson-scope-gate-quadratic-runtime plan): --focus corpus:<line> /
    --focus master:<line> selectors, quick_ratio prefilter, and the
    dispatch-moment behaviors Done and Learn consume."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.corpus = self.dir / "development_lessons.md"
        self.master = self.dir / "company-guidelines.md"

    def _write(self, path: Path, text: str) -> Path:
        path.write_text(text, encoding="utf-8")
        return path

    def _full_corpus(self) -> str:
        # Line map: 1 "# Project lessons", 3 the duplicated RULE_A lesson,
        # 7 a clean RULE_B lesson, 11 the tail lesson.
        return (
            "# Project lessons\n\n"
            "## 12. Keep rollout PR titles in sync\n\n"
            f"{RULE_A}\n\n"
            "## 13. File database migration plans\n\n"
            f"{RULE_B}\n\n"
            "## 14. Keep the audit tail\n\n"
            f"{TAIL}\n"
        )

    def test_full_mode_regression_witness(self) -> None:
        # The regression witness: the no-selector two-path invocation keeps
        # its full-corpus reports and exit status (green before the focus
        # implementation landed; re-run here at the same bytes).
        self._write(self.corpus, self._full_corpus())
        self._write(
            self.master,
            f"# Company guidelines\n\n## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n",
        )
        code, out, _err = _run(str(self.corpus), str(self.master))
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)
        self.assertIn("development_lessons.md:3", out)
        self.assertIn("company-guidelines.md:3", out)

    def test_focus_corpus_selector_matches_full_mode_subset(self) -> None:
        self._write(self.corpus, self._full_corpus())
        self._write(
            self.master,
            f"# Company guidelines\n\n## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n",
        )
        code, out, _err = _run(str(self.corpus), str(self.master), "--focus", "corpus:3")
        self.assertEqual(code, 1)
        # The report is identical to the full-mode report line for the
        # selected block: original paths and heading lines preserved.
        self.assertIn("DUPLICATE:", out)
        self.assertIn("development_lessons.md:3", out)
        self.assertIn("company-guidelines.md:3", out)
        # The clean block (line 7) produced no extra comparison output.
        self.assertNotIn("development_lessons.md:7", out)

    def test_focus_master_selector_is_symmetric(self) -> None:
        self._write(self.corpus, self._full_corpus())
        self._write(
            self.master,
            f"# Company guidelines\n\n## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n",
        )
        code, out, _err = _run(str(self.corpus), str(self.master), "--focus", "master:3")
        self.assertEqual(code, 1)
        self.assertIn("DUPLICATE:", out)
        self.assertIn("development_lessons.md:3", out)
        self.assertIn("company-guidelines.md:3", out)

    def test_focus_repeated_selectors_on_one_side(self) -> None:
        self._write(self.corpus, self._full_corpus())
        master_with_both = (
            f"# Company guidelines\n\n## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n\n"
            f"## 52. File database migration plans\n\n{RULE_B}\n"
        )
        self._write(self.master, master_with_both)
        code, out, _err = _run(
            str(self.corpus), str(self.master), "--focus", "corpus:3", "--focus", "corpus:7"
        )
        self.assertEqual(code, 1)
        self.assertIn("development_lessons.md:3", out)
        self.assertIn("development_lessons.md:7", out)

    def test_focus_merged_block_selected_by_current_heading_line(self) -> None:
        # A removed h2 boundary merges the tail text into the preceding
        # block; the caller selects the merged block's current heading line
        # and the checker compares the merged text.
        merged = (
            "# Project lessons\n\n"
            "## 12. Keep rollout PR titles in sync\n\n"
            f"{RULE_A}\n\n{TAIL}\n"
        )
        self._write(self.corpus, merged)
        self._write(
            self.master,
            f"# Company guidelines\n\n## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n",
        )
        code, out, err = _run(str(self.corpus), str(self.master), "--focus", "corpus:3")
        # The merged block was checked against the full opposite input
        # without a checker error; its extra tail text legitimately lowers
        # the similarity, so no duplicate report is demanded here.
        self.assertIn(code, (0, 1))
        self.assertNotIn("ERROR:", err)

    def test_invalid_and_mixed_selectors_exit_2_without_full_fallback(self) -> None:
        self._write(self.corpus, self._full_corpus())
        self._write(
            self.master,
            f"# Company guidelines\n\n## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n",
        )
        for selector in ("foo:3", "corpus:notaline", "corpus:"):
            code, _out, err = _run(str(self.corpus), str(self.master), "--focus", selector)
            self.assertEqual(code, 2, selector)
            self.assertNotIn("DUPLICATE:", _out)
        # Mixed sides refuse.
        code, _out, _err = _run(
            str(self.corpus), str(self.master), "--focus", "corpus:3", "--focus", "master:3"
        )
        self.assertEqual(code, 2)
        # A line that is not an h1/h2 start (line 2 is blank) refuses.
        code, _out, err = _run(str(self.corpus), str(self.master), "--focus", "corpus:2")
        self.assertEqual(code, 2)
        self.assertIn("not an h1/h2 block start", err)

    def test_quick_ratio_prefilter_via_spy(self) -> None:
        spec = importlib.util.spec_from_file_location("check_lesson_scope_spy", SCRIPT_PATH)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        low = module._make_block(["## Low", "", "totally unrelated short words here"], 1)
        dup_a = module._make_block(["## Dup", "", RULE_A], 3)
        dup_b = module._make_block(["## Dup master", "", RULE_A], 5)
        calls = {"ratio": 0}

        real_matcher = difflib.SequenceMatcher

        class SpyMatcher:
            def __init__(self, *args, **kwargs):
                self._inner = real_matcher(*args, **kwargs)

            def quick_ratio(self):
                return self._inner.quick_ratio()

            def ratio(self):
                calls["ratio"] += 1
                return self._inner.ratio()

        with unittest.mock.patch.object(module.difflib, "SequenceMatcher", SpyMatcher):
            reports = module.find_duplicates(
                "corpus.md", [dup_a, low], "master.md", [dup_b]
            )
        self.assertEqual(len(reports), 1)
        # The low-similarity pair skipped the exact ratio call; the
        # duplicate pair paid it.
        self.assertEqual(calls["ratio"], 1)

    def test_focused_run_completes_within_60_seconds(self) -> None:
        import time

        blocks = ["# Project lessons", ""]
        for index in range(1, 200):
            blocks.append(f"## {index}. Lesson number {index} about rollout titles")
            blocks.append("")
            blocks.append(
                f"Rule body {index} describing an unrelated operational step "
                "with enough words to clear the minimum word floor for the "
                "comparison bounds and nothing else of note here."
            )
            blocks.append("")
        self._write(self.corpus, "\n".join(blocks))
        self._write(
            self.master,
            f"# Company guidelines\n\n## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n",
        )
        start = time.monotonic()
        code, out, _err = _run(str(self.corpus), str(self.master), "--focus", "corpus:3")
        elapsed = time.monotonic() - start
        self.assertLess(elapsed, 60.0, f"focused run took {elapsed:.1f}s")
        self.assertTrue(code in (0, 1))


HUB_SCRIPT = Path(__file__).resolve().parent / "lessons.py"


def _run_hub(*args: str, stdin_text: str | None = None) -> tuple[int, str, str]:
    proc = subprocess.run(
        [sys.executable, str(HUB_SCRIPT), *args],
        input=stdin_text,
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout, proc.stderr


class ShardedCaptureRoundTripTest(unittest.TestCase):
    """Capture round-trip over a synthetic sharded fixture root (plan Task 3):
    append lands body in the family shard plus the index line, load_lesson
    returns it, the fixture gate violation set shifts only by the new lesson,
    sub-shard append targets the numerically-last part and rolls over at the
    ceiling, legacy single-file append stays intact, and check_lesson_scope
    audits changed shards directly."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "docs" / "maintenance"
        self.lessons_dir = self.root / "lessons"
        self.index_file = self.root / "development_lessons.md"
        scripts_dir = str(Path(__file__).resolve().parent)
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import lessons_corpus

        self.lessons_corpus = lessons_corpus

    def _seed_one_shard_fixture(self) -> None:
        self.lessons_dir.mkdir(parents=True, exist_ok=True)
        self.index_file.write_text(
            "# Fixture lessons index\n\n"
            "#10: Seed alpha rule (family-a.md)\n",
            encoding="utf-8",
        )
        (self.lessons_dir / "family-a.md").write_text(
            "## 10. Seed alpha rule\n"
            "**Principle:** Family A (seed reason)\n"
            "Seed alpha body.\n",
            encoding="utf-8",
        )

    def test_capture_round_trip_append_load_and_gate_delta(self) -> None:
        self._seed_one_shard_fixture()
        # Pre-append gate verdict: clean (0 violations).
        rc_pre, out_pre, _err = _run_hub("index", str(self.root))
        self.assertEqual(rc_pre, 0, out_pre)

        # Pre-append index bytes, captured for the append-only prefix assert.
        idx_before = self.index_file.read_text(encoding="utf-8")

        # 1) Append a validly tagged Family A lesson through the hub.
        rc_a, out_a, err_a = _run_hub(
            "append",
            str(self.root),
            "--title",
            "New alpha rule",
            "--body",
            "**Principle:** Family A (captured reason)\nCaptured alpha body.\n",
        )
        self.assertEqual(rc_a, 0, err_a)
        self.assertEqual(out_a.strip(), "appended: #11 (family-a.md)")

        # Body landed in family-a.md AND index line appended to development_lessons.md.
        shard_text = (self.lessons_dir / "family-a.md").read_text(encoding="utf-8")
        self.assertIn("## 11. New alpha rule\n", shard_text)
        self.assertIn("Captured alpha body.\n", shard_text)
        idx_text = self.index_file.read_text(encoding="utf-8")
        self.assertIn("#11: New alpha rule (family-a.md)\n", idx_text)
        # Append-only contract: pre-append index content is byte-intact as an
        # exact prefix (no existing line rewritten or reordered).
        self.assertTrue(idx_text.startswith(idx_before), idx_text)

        # load_lesson returns the appended lesson verbatim.
        loaded_11 = self.lessons_corpus.load_lesson(self.root, 11)
        self.assertEqual(loaded_11.number, 11)
        self.assertEqual(loaded_11.title, "New alpha rule")
        self.assertEqual(loaded_11.tags, ("A",))

        # Gate violation set stays empty (validly tagged lesson adds 0 violations).
        rc_post_a, out_post_a, _err = _run_hub("index", str(self.root))
        self.assertEqual(rc_post_a, 0, out_post_a)
        self.assertIn("OK: 2 lessons validated", out_post_a)

        # 2) Append an untagged lesson: lands in family-unclassified.md + index line,
        #    load_lesson returns it, and the fixture gate violation set shifts ONLY
        #    by the new lesson (UL#12: untagged).
        rc_u, out_u, err_u = _run_hub(
            "append",
            str(self.root),
            "--title",
            "Untagged follow-up",
            "--body",
            "Body without a principle tag.\n",
        )
        self.assertEqual(rc_u, 0, err_u)
        self.assertEqual(out_u.strip(), "appended: #12 (family-unclassified.md)")
        loaded_12 = self.lessons_corpus.load_lesson(self.root, 12)
        self.assertEqual(loaded_12.title, "Untagged follow-up")
        self.assertEqual(loaded_12.tags, ())

        rc_gate_root, out_gate_root, _err = _run_hub("index", str(self.root))
        self.assertEqual(rc_gate_root, 1)
        self.assertEqual(out_gate_root.splitlines(), ["UL#12: untagged"])

        # File-argument form resolves to root when lessons/ exists beside it.
        rc_gate_file, out_gate_file, _err = _run_hub("index", str(self.index_file))
        self.assertEqual(rc_gate_file, 1)
        self.assertEqual(out_gate_file, out_gate_root)

    def test_subshard_append_numerically_last_and_ceiling_rollover(self) -> None:
        self.lessons_dir.mkdir(parents=True, exist_ok=True)
        self.index_file.write_text(
            "# H sub-shard fixture\n\n"
            "#1: H part one (family-h1.md)\n"
            "#2: H part two (family-h2.md)\n"
            "#9: H part ten (family-h10.md)\n",
            encoding="utf-8",
        )
        (self.lessons_dir / "family-h1.md").write_text(
            "## 1. H part one\n**Principle:** Family H (p1)\nbody 1\n", encoding="utf-8"
        )
        (self.lessons_dir / "family-h2.md").write_text(
            "## 2. H part two\n**Principle:** Family H (p2)\nbody 2\n", encoding="utf-8"
        )
        (self.lessons_dir / "family-h10.md").write_text(
            "## 9. H part ten\n**Principle:** Family H (p10)\nbody 10\n", encoding="utf-8"
        )

        # Under ceiling: targets numerically-last family-h10.md (not lexicographic h2),
        # deriving next number from index maximum (9 + 1 = 10).
        rc1, out1, err1 = _run_hub(
            "append",
            str(self.root),
            "--title",
            "Fits in part ten",
            "--body",
            "**Principle:** Family H (fits)\nshort body\n",
        )
        self.assertEqual(rc1, 0, err1)
        self.assertEqual(out1.strip(), "appended: #10 (family-h10.md)")

        # At/over ceiling: rolls over into new numeric part family-h11.md.
        h10_bytes = (self.lessons_dir / "family-h10.md").stat().st_size
        rc2, out2, err2 = _run_hub(
            "append",
            str(self.root),
            "--title",
            "Starts part eleven",
            "--body",
            "**Principle:** Family H (rollover)\n" + ("x" * 40) + "\n",
            "--ceiling",
            str(h10_bytes + 20),
        )
        self.assertEqual(rc2, 0, err2)
        self.assertEqual(out2.strip(), "appended: #11 (family-h11.md)")
        self.assertEqual(
            [l.number for l in self.lessons_corpus.load_family(self.root, "H")],
            [1, 2, 9, 10, 11],
        )

    def test_legacy_single_file_append_and_hub_read(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        self.index_file.write_text(
            "# Legacy corpus\n\n"
            "## 5. Existing rule\n"
            "**Principle:** Family B (legacy)\n"
            "Existing body.\n",
            encoding="utf-8",
        )
        # Pre-flip root-form gate refuses loud (exit 2), never a pass.
        rc_pre, _out_pre, err_pre = _run_hub("index", str(self.root))
        self.assertEqual(rc_pre, 2)
        self.assertIn("lessons directory not found", err_pre)

        # Legacy append writes directly to development_lessons.md without creating lessons/.
        rc_app, out_app, err_app = _run_hub(
            "append",
            str(self.index_file),
            "--title",
            "Legacy appended rule",
            "--body",
            "**Principle:** Family A (legacy add)\nNew legacy body.\n",
        )
        self.assertEqual(rc_app, 0, err_app)
        self.assertEqual(out_app.strip(), "appended: #6 (development_lessons.md)")
        self.assertFalse(self.lessons_dir.exists())

        # Hub read subcommand works through the loader on both layouts.
        rc_rd, out_rd, err_rd = _run_hub("read", str(self.root), "--number", "6")
        self.assertEqual(rc_rd, 0, err_rd)
        self.assertIn("## 6. Legacy appended rule", out_rd)
        self.assertIn("New legacy body.", out_rd)

    def test_check_lesson_scope_audits_changed_shard_directly(self) -> None:
        self._seed_one_shard_fixture()
        rc_app, _out_app, err_app = _run_hub(
            "append",
            str(self.root),
            "--title",
            "Keep rollout PR titles in sync",
            "--body",
            f"**Principle:** Family A (dup scope check)\n\n{RULE_A}\n",
        )
        self.assertEqual(rc_app, 0, err_app)
        master = Path(self._tmp.name) / "company-guidelines.md"
        master.write_text(
            f"# Company guidelines\n\n## 51. Keep rollout PR titles in sync\n\n{RULE_A}\n",
            encoding="utf-8",
        )
        shard_path = self.lessons_dir / "family-a.md"
        shard_lines = shard_path.read_text(encoding="utf-8").splitlines()
        new_heading_line = next(
            i for i, ln in enumerate(shard_lines, start=1) if ln.startswith("## 11.")
        )
        code, out, err = _run(
            str(shard_path), str(master), "--focus", f"corpus:{new_heading_line}"
        )
        self.assertEqual(code, 1, err)
        self.assertIn("DUPLICATE:", out)
        self.assertIn(f"family-a.md:{new_heading_line}", out)

