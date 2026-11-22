"""Regression checks for the self-heal Recovery step 5 authoring-continuation spans."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELF_HEAL = (ROOT / "agents/skills/self-heal/SKILL.md").read_text(encoding="utf-8")

STEP5_PREFIX = "5. If no safe action is possible"


def recovery_step5() -> str:
    return next(line for line in SELF_HEAL.splitlines() if line.startswith(STEP5_PREFIX))


class RecoveryStep5Test(unittest.TestCase):
    def test_self_heal_step5_cross_reference(self) -> None:
        step5 = recovery_step5()
        self.assertIn("authoring-run continuation", step5)
        self.assertIn("continuation ownership rule", step5)

    def test_self_heal_step5_authorization_tail(self) -> None:
        self.assertIn("Do not treat elapsed time or the user's silence as authorization", recovery_step5())


if __name__ == "__main__":
    unittest.main()
