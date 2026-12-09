#!/usr/bin/env python3
"""Read-only contract pins for the registry consult's overdue-default arm.

Plan: docs/history/plans/2026-12-09-idle-quota-exhaustion-stalls-audit-dispatch-leg.md,
Tasks 1-3. The suite pins the operative arm text that makes the in-session
leg the default carrier for an overdue audit whose idle leg stays refused:

- agents/skills/maintenance/survey-arms.md (the Recurring-task registry
  consult bullet): the overdue-default arm names both predicates as a joint
  condition (overdue by more than one cadence step; refusal evidence
  recorded on the target's entry note member), and the arm's own text
  anchors the retained invariants (idle/off-peak preferred when available,
  the D2 start-floor admission, the non-gating carry re-derivation, the
  same-task in-flight guard, the audit hold never blocking the work lanes);
- docs/maintenance/recurring-tasks/friction-audit.md (the Caps section):
  the caps record names the overdue default beside the idle/off-peak
  preference and states its consult-wide audit-kind scope.

RED contract: against the pre-plan text no overdue-default arm exists in
the consult, so the arm, predicate, joint-condition, invariant, and caps
pins all fail; they pass only when Task 2 adds the arm (consult pins) and
Task 3 names the default in the caps record (caps pin).

Hermeticity: read-only over the tracked operative files; no state file, no
network, no automation primitives.
"""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURVEY_ARMS = ROOT / "agents/skills/maintenance/survey-arms.md"
FRICTION_AUDIT = ROOT / "docs/maintenance/recurring-tasks/friction-audit.md"

ARM_MARKER = "Overdue default"
ARM_WINDOW = 1600
PREDICATES_JOINT = (
    "only when the task is overdue by more than one cadence step"
    " and refusal evidence recorded on the target's entry note member"
)


def arm_text(consult: str) -> str:
    """Return the arm's text window anchored at its marker."""
    start = consult.index(ARM_MARKER)
    return consult[start : start + ARM_WINDOW]


class RegistryConsultOverdueDefaultTest(unittest.TestCase):
    """The consult's overdue-default arm and its caps record hold their pins."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.consult = SURVEY_ARMS.read_text(encoding="utf-8")
        cls.caps = FRICTION_AUDIT.read_text(encoding="utf-8")
        cls.has_arm = ARM_MARKER in cls.consult

    def test_arm_present_with_joint_predicates(self):
        """The consult carries the overdue-default arm stating both
        predicates as a joint condition, so neither predicate alone
        triggers the default."""
        self.assertTrue(self.has_arm, "overdue-default arm missing from the consult")
        arm = arm_text(self.consult)
        self.assertIn(PREDICATES_JOINT, arm)

    def test_arm_invariants_anchored_in_arm_text(self):
        """The retained invariants sit in the arm's own text: the idle
        leg preferred when available, the start-floor admission, the
        non-gating carry re-derivation, the same-task in-flight guard,
        and the audit hold never blocking the work lanes."""
        self.assertTrue(self.has_arm, "overdue-default arm missing from the consult")
        arm = arm_text(self.consult)
        for needle in (
            "the idle/off-peak leg stays preferred whenever it is available",
            "the D2 start-floor admission still holds",
            "the per-session carry re-derivation does not gate this arm",
            "the same-task in-flight guard",
            "never blocking the work lanes",
        ):
            self.assertIn(needle, arm)

    def test_caps_note_names_overdue_default(self):
        """The friction-audit caps record names the overdue default beside
        the idle/off-peak preference and states the consult-wide
        audit-kind scope."""
        caps_start = self.caps.index("## Caps")
        caps_section = self.caps[caps_start : self.caps.index("## State advance")]
        self.assertIn("overdue default", caps_section)
        self.assertIn("idle/off-peak", caps_section)
        self.assertIn("consult-wide", caps_section)


if __name__ == "__main__":
    unittest.main()
