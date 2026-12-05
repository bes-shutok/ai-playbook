#!/usr/bin/env python3
"""Read-only contract pins for parked retry intent surviving the claim boundary.

Plan: docs/history/plans/2026-12-04-retry-claim-execution-recovery.md, Task 1
(interruption-after-claim witness). The suite pins the operative duty text that
owns the claim, survey recovery, and closeout of a keyed `carrier-retry-arm|`
retry intent:

- agents/skills/maintenance/survey-arms.md (the Parked retry discharge bullet
  and the Later-turn parked-marker reader bullet): the claim retains the
  marker, the paired copy, and a matching `pending_dispatch` through the
  claimant run, and the claimant resolution defines the live,
  terminal-no-work, completed, partial-progress, and unknown cases;
- agents/skills/maintenance/state-file.md (the `carrier-retry-arm|` notes
  paragraph): the completion record finalizes the intent, clearing only a
  matching `pending_dispatch` and removing the paired copy only after that
  state edit survives;
- agents/skills/maintenance/template-authoring.md and template-execution.md
  (the CLOSING PARK DISCHARGE DUTY paragraphs): a retry-keyed park is not a
  discharge candidate on the closing path.

RED contract: against the pre-plan text the claim paragraph ordered
`Clear pending_dispatch` and the paired-copy removal before the completion
record (the early-consume sequence), so the ordering and retention pins fail;
they pass only when intent survives the claim boundary.

Hermeticity: read-only over the tracked operative files; no state file, no
network, no automation primitives.
"""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURVEY_ARMS = ROOT / "agents/skills/maintenance/survey-arms.md"
STATE_FILE = ROOT / "agents/skills/maintenance/state-file.md"
TEMPLATE_AUTHORING = ROOT / "agents/skills/maintenance/template-authoring.md"
TEMPLATE_EXECUTION = ROOT / "agents/skills/maintenance/template-execution.md"


def bullet(text: str, marker: str) -> str:
    """Return the list-item line whose text starts with `marker`."""
    for line in text.splitlines():
        if line.startswith("- ") and line.lstrip("- ").startswith(marker):
            return line
    raise AssertionError(f"bullet not found: {marker!r}")


class RetryClaimIntentPreservationTest(unittest.TestCase):
    """The claim boundary preserves a keyed retry intent until resolution."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.survey = SURVEY_ARMS.read_text(encoding="utf-8")
        cls.state = STATE_FILE.read_text(encoding="utf-8")
        cls.authoring = TEMPLATE_AUTHORING.read_text(encoding="utf-8")
        cls.execution = TEMPLATE_EXECUTION.read_text(encoding="utf-8")
        cls.discharge = bullet(cls.survey, "Parked retry discharge:")
        cls.reader = bullet(cls.survey, "Later-turn parked-marker reader:")

    def test_claim_keeps_marker_payload_path(self):
        """The claim flips the marker to armed without nulling its payload
        path, so the paired payload stays discoverable while a claimant
        runs."""
        self.assertIn("keeping its recorded payload path", self.discharge)
        self.assertNotIn(
            "null carrier, schedule time, and payload path", self.discharge
        )

    def test_claim_clears_nothing_before_the_completion_record(self):
        """The early-consume sequence is gone: the claim paragraph retains
        marker, paired copy, and a matching pending_dispatch through the
        claimant run, and the park clear plus paired-copy removal sit only at
        the completion record."""
        self.assertIn(
            "retains the marker, the paired copy, and a `pending_dispatch`"
            " that still names the discharged target through the claimant run",
            self.discharge,
        )
        completion = self.discharge.index("record the child's completion")
        clear = self.discharge.index("Clear `pending_dispatch`")
        remove = self.discharge.index("remove the paired copy")
        self.assertLess(completion, clear)
        self.assertLess(clear, remove)
        self.assertIn("only after that state edit survives", self.discharge)

    def test_reader_defines_the_five_claimant_cases(self):
        """The survey recovery arm names one exact claimant match and the
        five outcome cases with their exact dispositions: live holds and
        never dispatches a second claim; terminal no-work flips the marker
        to parked on the same key once with no new retry generation;
        completed finalizes without replay; partial progress flips to
        parked for an exact existing resume path; unknown evidence holds
        everything, never clearing and never dispatching."""
        for needle in (
            "claimant",
            "note lineage token `retry_origin` equals the marker's"
            " `(automation_id, scheduled_at)` key",
            "the discharge claim writes that key on the appended row",
            "`carrier-retry-arm|disposition=armed` marker, independently",
            "never dispatches a second claim",
            "flips the marker to `disposition=parked` on the same key",
            "no new retry generation",
            "a further terminal no-work on the same key",
            "holds the marker for the operator",
            "finalizes without replay",
            "existing target resume path",
            "never clearing and never dispatching",
            "the gap is reported",
            "counts as that one action",
            "names its key in `decision_reason` each turn",
        ):
            self.assertIn(needle, self.reader)

    def test_state_file_finalizes_only_through_the_completion_record(self):
        """The marker paragraph owns the completion finalization: clear only
        a matching pending_dispatch, payload-path nulling and paired-copy
        removal only after the state edit survives, completed work never
        replayed."""
        marker_start = self.state.index("`carrier-retry-arm|` notes records")
        marker_text = self.state[marker_start : marker_start + 4000]
        self.assertIn("completion record", marker_text)
        self.assertIn("matching `pending_dispatch`", marker_text)
        self.assertIn("only after that state edit survives", marker_text)

    def test_closing_discharge_skips_retry_keyed_parks(self):
        """Both child blueprints' closing park discharge duty refuse a
        retry-keyed park, leaving its resolution to the survey arms' parked
        retry discharge rule."""
        for name, text in (("authoring", self.authoring), ("execution", self.execution)):
            with self.subTest(template=name):
                self.assertIn("carrier-retry-arm|", text)
                self.assertIn("not a discharge candidate", text)

    def test_unrelated_park_stays_byte_for_byte(self):
        """The pre-existing unrelated-park guards keep their sentences."""
        self.assertIn("even while an unrelated park occupies the singleton field", self.discharge)
        self.assertIn(
            "An unrelated `pending_dispatch` park and its payload stay"
            " byte-for-byte unchanged",
            self.reader,
        )


if __name__ == "__main__":
    unittest.main()
