"""Region-scoped regression pins for maintenance D-17 continuation scenarios."""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import quota_window_probe
import rearm_on_touch

DECISIONS = (ROOT / "agents/skills/maintenance/decisions.md").read_text(encoding="utf-8")
STATE_FILE = (ROOT / "agents/skills/maintenance/state-file.md").read_text(encoding="utf-8")
MAINTENANCE = (ROOT / "agents/skills/maintenance/SKILL.md").read_text(encoding="utf-8")
DIRECTIVES = (ROOT / "docs/maintenance/operator-directives.md").read_text(encoding="utf-8")
AUTHORING = (ROOT / "agents/skills/maintenance/template-authoring.md").read_text(encoding="utf-8")
GUARDS = (ROOT / "agents/skills/maintenance/guards.md").read_text(encoding="utf-8")
SURVEY_ARMS = (ROOT / "agents/skills/maintenance/survey-arms.md").read_text(encoding="utf-8")
FAILURE_CAP = (ROOT / "agents/skills/maintenance/failure-cap.md").read_text(encoding="utf-8")
TEMPLATE_EXECUTION = (ROOT / "agents/skills/maintenance/template-execution.md").read_text(encoding="utf-8")
TEMPLATE_UNBLOCK = (ROOT / "agents/skills/maintenance/template-unblock.md").read_text(encoding="utf-8")


def heading_section(text: str, heading: str) -> str:
    """Return a Markdown heading's region through the next same-or-higher heading."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line == heading)
    level = len(heading) - len(heading.lstrip("#"))
    end = next(
        (i for i in range(start + 1, len(lines))
         if lines[i].startswith("#") and len(lines[i]) - len(lines[i].lstrip("#")) <= level),
        len(lines),
    )
    return "\n".join(lines[start:end])


def paragraph(text: str, prefix: str) -> str:
    """Return the complete blank-line-delimited paragraph beginning with prefix."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(prefix))
    end = next((i for i in range(start + 1, len(lines)) if not lines[i].strip()), len(lines))
    return "\n".join(lines[start:end])


def paragraph_or_absent(text: str, prefix: str) -> str:
    """Return the prefix's paragraph, or "" while the paragraph is absent.

    The empty span keeps a not-yet-written duty's scenario RED at its own
    tokens instead of failing the whole module at import time.
    """
    if not any(line.startswith(prefix) for line in text.splitlines()):
        return ""
    return paragraph(text, prefix)


def bullet(text: str, prefix: str) -> str:
    """Return the line-prefix-scoped bullet, following the established test precedent."""
    return next(line for line in text.splitlines() if line.startswith(prefix))


def bullet_or_absent(text: str, prefix: str) -> str:
    """Return the line-prefix-scoped bullet, or "" while the bullet is absent.

    The empty span keeps a not-yet-written arm's scenario RED at its own
    tokens instead of failing the whole module at import time.
    """
    for line in text.splitlines():
        if line.startswith(prefix):
            return line
    return ""


BLOCKER_RECOVERY = heading_section(DECISIONS, "### Blocker recovery")
CONTINUE_LOOP = paragraph(DECISIONS, "The continue-loop condition ")
CYCLE_GATE = heading_section(MAINTENANCE, "## Cycle gate (durable pacing between cycles)")
SELF_HEAL_INTEGRATION = bullet(
    heading_section(MAINTENANCE, "## Integration Points"), "- `self-heal` skill"
)
D17 = bullet(heading_section(DIRECTIVES, "## D-17: maintenance autopilot continues across picks without user turns"), "- directive:")
D6 = bullet(heading_section(DIRECTIVES, "## D-6: executing and authoring lanes continue unless the 5h limit is low"), "- directive:")
D1_EXECUTE = bullet(heading_section(DECISIONS, "### Step 3: decision"), "- `D1 (execute)`")
QUOTA_DECISION = bullet(heading_section(DECISIONS, "### Step 3: decision"), "- Quota-aware lane decisions")
RATE_PRESSURE = D1_EXECUTE[D1_EXECUTE.index("Rate-pressure defer:"):]
OCCUPIED_DEFER_RETENTION = D1_EXECUTE[D1_EXECUTE.index("Occupied-defer retention ("):]
EXECUTION_QUEUE = paragraph(STATE_FILE, "`execution_queue` is")
SCHEDULER_WRITERS = paragraph(STATE_FILE, "  - Scheduler turns,")
STATE_CARRY_FORWARD = paragraph(STATE_FILE, "  Every state-file replacement takes `scheduler_state_write_lock`")
D2_AUTHOR = bullet(heading_section(DECISIONS, "### Step 3: decision"), "- `D2 (author)`")
LOOP_LIVENESS = bullet(MAINTENANCE, "- User-directed maintenance payload duties")
HELD_FILTER = bullet(SURVEY_ARMS, "- Held filter")
NEEDS_OPERATOR_CARVE_OUT = bullet(FAILURE_CAP, "- Needs-operator carve-out")
PRE_STEP = paragraph(TEMPLATE_EXECUTION, "PRE-STEP")
AUTHORING_RESUME_ARM = paragraph(AUTHORING, "QUOTA-PAUSE RESUME-ARM DUTY")
EXECUTION_RESUME_ARM = paragraph(TEMPLATE_EXECUTION, "QUOTA-PAUSE RESUME-ARM DUTY")
AUTHORING_WORK_CONSERVATION = paragraph_or_absent(AUTHORING, "WORK-CONSERVATION CONTINUATION DUTY")
EXECUTION_WORK_CONSERVATION = paragraph_or_absent(TEMPLATE_EXECUTION, "WORK-CONSERVATION CONTINUATION DUTY")
UNBLOCK_CLOSING_PARK = paragraph(TEMPLATE_UNBLOCK, "CLOSING PARK DISCHARGE DUTY")
AUTHORING_CLOSING_PARK = paragraph(AUTHORING, "CLOSING PARK DISCHARGE DUTY")
EXECUTION_CLOSING_PARK = paragraph(TEMPLATE_EXECUTION, "CLOSING PARK DISCHARGE DUTY")
PENDING_DISPATCH_FIELD = paragraph(STATE_FILE, "`pending_dispatch` is an object")
CHILD_REARM_WRITERS = bullet(STATE_FILE, "  - A child's re-arm FIRST ACTION")
UNBLOCK_RESUME_ARM = paragraph(TEMPLATE_UNBLOCK, "QUOTA-PAUSE RESUME-ARM DUTY")
SURVEY_DISCHARGE = bullet(SURVEY_ARMS, "- Parked-intent discharge")
PENDING_DISPATCH_READER = bullet(SURVEY_ARMS, "- Pending dispatch:")
STRAND_LIVENESS_CONSULT = bullet_or_absent(SURVEY_ARMS, "- Strand-liveness consult")
STEP_ZERO = heading_section(MAINTENANCE, "### Step 0: context load")

SITES = {
    "step_zero": STEP_ZERO,
    "blocker_recovery": BLOCKER_RECOVERY,
    "continue_loop": CONTINUE_LOOP,
    "cycle_gate": CYCLE_GATE,
    "self_heal_integration": SELF_HEAL_INTEGRATION,
    "d17": D17,
    "d6": D6,
    "d2_author": D2_AUTHOR,
    "authoring_child_rearm": AUTHORING,
    "held_filter": HELD_FILTER,
    "d1_execute": D1_EXECUTE,
    "quota_defer": QUOTA_DECISION,
    "rate_pressure": RATE_PRESSURE,
    "defer_retention": OCCUPIED_DEFER_RETENTION,
    "queue_head": D1_EXECUTE,
    "scheduler_writers": SCHEDULER_WRITERS,
    "execution_queue": EXECUTION_QUEUE,
    "needs_operator_carve_out": NEEDS_OPERATOR_CARVE_OUT,
    "pre_step": PRE_STEP,
    "authoring_resume_arm": AUTHORING_RESUME_ARM,
    "execution_resume_arm": EXECUTION_RESUME_ARM,
    "authoring_work_conservation": AUTHORING_WORK_CONSERVATION,
    "execution_work_conservation": EXECUTION_WORK_CONSERVATION,
    "unblock_resume_arm": UNBLOCK_RESUME_ARM,
    "survey_discharge": SURVEY_DISCHARGE,
    "pending_dispatch_field": PENDING_DISPATCH_FIELD,
    "child_rearm_writers": CHILD_REARM_WRITERS,
    "authoring_closing_park": AUTHORING_CLOSING_PARK,
    "execution_closing_park": EXECUTION_CLOSING_PARK,
    "unblock_closing_park": UNBLOCK_CLOSING_PARK,
    "pending_dispatch_reader": PENDING_DISPATCH_READER,
    "strand_liveness_consult": STRAND_LIVENESS_CONSULT,
}

# Each row states only the clauses that own that scenario; keys make the
# scenario-to-sites agreement explicit and prevent a whole-file match from
# satisfying a missing site.
SCENARIOS = {
    "routine_blocker_with_another_pick": {
        "sites": {
            "blocker_recovery": ("non-user-only blocker", "one `self-heal` consultation", "before the stop is judged unrecoverable"),
            "self_heal_integration": ("consults self-heal once per non-user-only blocker", "before a stop or operator ask"),
            "continue_loop": ("continues into the next lane decision instead of ending at a landing boundary while all four legs hold", "a dispatchable target exists", "a full lane decision through the normal machinery, never a shortcut past a guard"),
        },
        "fixture": "routine blocker; another eligible pick remains; consult once, then resume guarded lane selection",
    },
    "context_management_gate": {
        "sites": {
            "continue_loop": ("context management is cleared with the existing dated trace", "explicit user-paced gate still stops"),
            "cycle_gate": ("context-management stop is not user-paced", "records the D-17 disposition", "without a prompt"),
            "d17": ("context-management stop", "clear it with the existing dated clear trace", "continue without a prompt"),
        },
        "fixture": "autopilot; gate armed only for context management; dated trace; record disposition; continue without prompt",
    },
    "explicit_user_paced_gate": {
        "sites": {
            "continue_loop": ("explicit user-paced gate still stops",),
            "cycle_gate": ("explicit user-paced directive", "reports readiness and stops until a real user directive clears it"),
            "d17": ("requires user action before the next cycle", "still arms the gate and stops"),
        },
        "fixture": "explicit user-paced directive; report readiness; hold until a real user directive clears gate",
    },
    "empty_eligible_queue": {
        "sites": {
            "continue_loop": ("a dispatchable target exists",),
            "cycle_gate": ("empty eligible queue still end the loop",),
            "d17": ("empty-queue stop",),
        },
        "fixture": "no eligible targets remain; stop at the empty-queue boundary",
    },
    "primary_quota_pause": {
        "sites": {
            "d17": ("primary five-hour quota pause",),
            "d6": ("primary-window probe reading at its pause thresholds", "records the resume point in the state file and stops", "weekly-secondary binding window's pause stays report-only"),
        },
        "fixture": "primary five-hour quota pause stops; weekly-secondary pause remains report-only",
    },
    "in_session_authoring_without_child_automation": {
        "expected_outcome": "in_session",
        "sites": {
            "d2_author": (
                "in-session authoring",
                "no automation listing or creation primitive is required before the D2 lane decision",
            ),
            "continue_loop": ("full lane decision through the normal machinery",),
            "authoring_child_rearm": ("FIRST ACTION", "re-arm per the recipe"),
        },
        "fixture": "usable quota; no automation listing or creation primitive; choose in-session D2; child dispatch still performs its FIRST ACTION re-arm",
    },
    "explicit_stop_request": {
        "sites": {
            "cycle_gate": ("Explicit current stop requests", "still end the loop"),
            "d17": ("an explicit current stop or pause request",),
        },
        "fixture": "operator explicitly requests stop; preserve stop request",
    },
    "user_only_blocker": {
        "sites": {
            "blocker_recovery": ("A user-only decision", "stay blocking outside this consultation", "explicit operator stop"),
        },
        "fixture": "missing authority or explicit operator stop; remain held without self-heal bypass",
    },
    "held_work_stays_out_of_selection": {
        "sites": {
            "held_filter": (
                "scripts/cause_check.py held",
                "removes every listed path from the open-plan and open-backlog candidate sets",
                "skip reason `held`",
                "never counts it as a failure",
                "certification run printed `needs-operator:` is held the same way",
                "before the coverage arm and before any lane selection",
                "exit 3 or no final `OUTCOME:` line is a tool error",
                "other lean work stays autonomous",
            ),
            "d1_execute": ("held-filtered candidate set", "a held plan is never picked", "a plan with `Resolution: lean` is not held for that reason alone", "D1 dispatches"),
            "d2_author": ("held-filtered candidate set",),
            "needs_operator_carve_out": ("`outcome_reason` `needs-operator`", "`consecutive_failures` is not incremented", "no failure credit and no progress credit", "`not ready: needs-operator:`", "`stand-down` and `covered-stand-down` win"),
            "pre_step": ("`not ready: needs-operator:`", "runs no review round"),
        },
        "fixture": "five turns; one lean-resolved plan, one plan held by an unanswered question file, one plan held only by a needs-operator refusal that no question file names; D1 never picks either held plan; consecutive_failures stays 0; the lean-resolved plan is dispatched",
    },
    "missing_parent_carrier_capability": {
        "sites": {
            "step_zero": (
                "required parent-carrier primitive is unavailable",
                "non-user-only blocker",
                "consult `self-heal` once",
                "continue to the independent survey and full guarded lane decision",
                "make no liveness claim or guessed re-arm",
                "ownership and safety holds",
            ),
            "blocker_recovery": ("non-user-only blocker", "one `self-heal` consultation"),
            "cycle_gate": ("a blocked stop arms the bounded retry successor", "empty eligible queue still end the loop"),
        },
        "fixture": "usable primary quota; required parent-carrier listing capability absent; consult self-heal once, then continue independent survey and guarded lane decision without asserting carrier live or guessing re-arm",
    },
    "occupied_integrity_defer_retention": {
        "sites": {
            "quota_defer": (
                "Near-reset branch",
                "occupied execution park follows the retention rule below",
            ),
            "rate_pressure": (
                "Rate-pressure defer:",
                "rate_limited",
                "pending_dispatch",
                "execution_queue",
                "if occupied, use the rule below",
            ),
            "defer_retention": (
                "Occupied-defer retention (near-reset quota/rate pressure)",
                "if D1 defers a selected target while `pending_dispatch` is occupied",
                "leave it unchanged",
                "append the target path exactly once to path-only `execution_queue` only when absent",
                "re-read the queue",
                "retry once on outside drift",
                "append in order",
                "target, defer reason, and decision time",
                "D1 rechecks normal guards at queue head",
                "Merge-lock holds precede D1 selection",
                "shared lock",
            ),
            "queue_head": (
                "its head is the selection candidate, still through the guards",
                "certification oracle",
                "skip rules",
            ),
            "scheduler_writers": (
                "scheduler-turn targeted append",
                "near-reset quota",
                "rate pressure",
            ),
            "execution_queue": (
                "path-only",
                "scheduler-turn targeted append",
                "Step 6",
                "latest locked value",
                "shared state-write lock",
                "queue-append lock timeout",
                "no write occurs",
                "report the last-recorded metadata",
                "open",
                "outside the queue",
                "without queue priority",
                "later selection is not guaranteed",
                "Do not claim it was queued",
            ),
        },
        "fixture": "quota and rate-pressure defers with an occupied pending_dispatch keep that entry, append once after a successful locked read, report a lock timeout that leaves the target open outside the queue without guaranteed priority or later selection, and recheck ordinary guards at queue head",
    },
    "quota_pause_resume_arm": {
        "sites": {
            "authoring_resume_arm": (
                "QUOTA-PAUSE RESUME-ARM DUTY",
                "quota-pause-resume",
                "Reduced-toolset terminal (rung 4)",
                "park-with-payload route defined above",
                "displaced-park discipline",
                "this lane's own live resume carrier",
                "append-first one-line entry",
                "never fires into a standing wall",
                "one arming answer per wall (the classifier",
            ),
            "execution_resume_arm": (
                "QUOTA-PAUSE RESUME-ARM DUTY paragraph (agents/skills/maintenance/template-authoring.md)",
                "the arming actor and the reduced-toolset terminal follow that paragraph exactly",
            ),
            "unblock_resume_arm": (
                "QUOTA-PAUSE RESUME-ARM DUTY paragraph (agents/skills/maintenance/template-authoring.md)",
                "the arming actor and the reduced-toolset terminal follow that paragraph exactly, and this lane owns no boundary probe",
            ),
            "survey_discharge": (
                "quota-pause-resume",
                "stop-before-exhaustion",
                "whose quota probe reads fresh",
                "no fresh activity since the park",
                "whose created_at or requested_at read as an offset-bearing instant",
                "never in the session that wrote the park",
            ),
            "pending_dispatch_reader": (
                "quota-pause-resume",
                "retain-and-honor, never a normal dispatch",
            ),
            "pending_dispatch_field": (
                "the quota-pause resume-arm duty's pausing session",
                "quota-pause-resume",
            ),
            "child_rearm_writers": (
                "the quota-pause resume-arm duty's three `pending_dispatch` park writes",
            ),
            "authoring_closing_park": (
                "quota-pause-resume",
                "never a fresh dispatch",
                "stop-before-exhaustion",
            ),
            "execution_closing_park": (
                "quota-pause-resume",
                "never a fresh dispatch",
                "stop-before-exhaustion",
            ),
            "unblock_closing_park": (
                "quota-pause-resume",
                "never a fresh dispatch",
                "stop-before-exhaustion",
            ),
        },
        "fixture": "mid-mandate quota pause arms a reset-anchored one-shot carrier; a refused create or missing reset source parks pending_dispatch carrying quota-pause-resume; token-keyed parks discharge resume-shaped, never a fresh dispatch, never into a standing wall, a live lineage, or the parking session's own fresh park",
    },
    "work_conserving_continuation": {
        "sites": {
            "authoring_work_conservation": (
                "WORK-CONSERVATION CONTINUATION DUTY",
                "re-run the lane's selection",
                "the lane's landed selection rule",
                "the eligible set is non-empty",
                "no pause and below the stop threshold per the Quota leg's deferral vocabulary",
                "no merge or rebase is in progress and the done lock is free",
                "pauses conservation for the boundary",
                "park-with-payload route by reference",
                "no operator-gated refusal",
                "no failure cap is tripped",
                "the full pre-work gate set at its own start",
                "a hard session boundary only when the ask states one",
                "the landed D-18 one-unit handoff direction",
                "conservation governs",
                "quota-pause-resume",
                "stop-before-exhaustion",
                "reset-anchored successor",
                "reset_at_epoch plus the standing 10-minute arming margin",
            ),
            "execution_work_conservation": (
                "WORK-CONSERVATION CONTINUATION DUTY paragraph (agents/skills/maintenance/template-authoring.md)",
                "applied by reference",
                "the execution lane's own Exec-mode selection rule re-run",
                "re-run, urgency-first",
                "D1's ordering by reference for its plans segment",
                "the successor-dispatch duty composing unchanged",
            ),
        },
        "fixture": "a carrier whose unit landed, skipped, declined, or stood down re-runs its lane's selection and keeps taking units while every stop condition holds; an uncapped ask conserves, an ask that states a unit cap ends at the cap under the D-18 one-unit handoff direction; a wall or pause boundary during conservation writes the standing parks (quota-pause-resume, stop-before-exhaustion) and arms the reset-anchored successor at the probe's reset time plus the standing arming margin before the exit; the execution lane runs the same continuation through its by-reference defer with its own Exec-mode selection rule re-run, urgency-first (D1's ordering by reference for its plans segment), and the successor-dispatch duty composing unchanged",
    },
    "strand_liveness_consult": {
        "sites": {
            "strand_liveness_consult": (
                "--operation strand-liveness",
                "whose claim branch or recorded worktree still stands",
                "report-only in the survey output",
                "durable record home",
                "dispatches nothing and blocks nothing",
                "the joined task-index row reads a terminal error status",
                "zero content-bearing assistant records since the strand's dispatch instant",
                "the grace window elapsed since the strand's dispatch instant",
                "resume-shaped recovery",
                "quota-pause resume-carrier pairing",
                "reload-and-re-derive payload",
                "never a fresh dispatch into the still-held claim",
                "park-discharge duty's resume-shaped discharge guard set applying with the strand substituted for the park",
                "a probe-fresh boundary",
                "no fresh activity in the strand's lineage since the strand's dispatch instant",
                "a nonterminal entry stamp or a claim-branch commit strictly after it",
                "the target still valid on disk",
                "never in the consult's own session",
                "a stale-by-time or unknown claim still routes report-to-operator per the Branch-claim consult arm's fence",
                "authorized for verified-dead strands",
                "reset-anchored when the state file's `rate_limited_events` carry a rate-limit event for the strand's target",
                "within the last 24 hours",
                "otherwise at the first probe-fresh boundary",
                "matching prior dispatches by the recognition shape",
                "the strand's session id beside the lane marker",
                "strand-resume-recovery",
                "a pending `children[]` entry minted by the consult's own prior dispatches for the strand stands",
                "recognized by the entry's additive note member",
                "the strand's own standing entry never counts",
                "an ENABLED armed resume carrier stands",
                "a fired resume carrier whose lineage still shows activity or lacks terminal evidence",
                "the fired carrier's own task row going terminal",
                "the strand's entry going terminal",
                "releasing the guard",
                "re-enters detection through the pinned predicate",
                "re-passing the grace window and bounding the rate to one dispatch per window",
                "recognition is never by ENABLED status alone",
                "a standing park record naming the strand holds the dispatch",
                "records its `children[]` entry through the survey's normal dispatch path",
                "the `children[]` record write per Step 6",
                "carrying the additive note member with the `strand-resume-recovery` token beside the strand's session id",
                "never read as an all-clear for the errored candidates",
            ),
        },
        "fixture": "a survey consult reads the strand-liveness operation over standing exec strands and records the verdicts report-only in the survey output; a stranded verdict dispatches the quota-pause resume-carrier pairing's reload-and-re-derive recovery in place under the park-discharge guard set with the strand substituted for the park (a probe-fresh boundary, no fresh activity in the strand's lineage since the strand's dispatch instant, the target still valid on disk, never in the consult's own session), reset-anchored when the state file's rate_limited_events carry a rate-limit event for the strand's target and otherwise at the first probe-fresh boundary, a stale-by-time or unknown claim still routing report-to-operator per the Branch-claim consult arm's fence; the dedup guard matches prior dispatches by the recognition shape (the strand's session id beside the lane marker, the strand-resume-recovery token) and counts a pending children[] entry, an ENABLED armed resume carrier, and a fired resume carrier whose lineage still shows activity or lacks terminal evidence, so a fired resume carrier whose lineage still shows activity dispatches no second resume (the re-consult case), while terminal evidence (the fired carrier's own task row going terminal or the strand's entry going terminal) releases the guard and the re-stranded lineage re-enters detection through the pinned predicate and re-dispatches (the re-death case), each attempt re-passing the grace window and bounding the rate to one dispatch per window; live and unknown verdicts dispatch nothing and block nothing",
    },
}


def active_deny_patterns(patterns_path: Path) -> list[re.Pattern[str]]:
    active = []
    for raw in patterns_path.read_text(encoding="utf-8").splitlines():
        expression = raw.split("#", 1)[0].strip()
        if expression:
            active.append(re.compile(expression))
    return active


class MaintenanceD17ScenarioAgreementTest(unittest.TestCase):
    """Keep continuation outcomes aligned only at their owning prose spans."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._patterns_dir = tempfile.TemporaryDirectory()
        cls.patterns_path = Path(cls._patterns_dir.name) / "public-hygiene.patterns"
        cls.patterns_path.write_text(
            "/" + "Users/" + "|/home/[a-zA-Z0-9._-]+/\n"
            + r"Co-[Aa]uthored-[Bb]y:\s+.+<[^>]+@[^>]+>" + "\n",
            encoding="utf-8",
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls._patterns_dir.cleanup()

    def setUp(self) -> None:
        # Hygiene is checked before any scenario token is pinned. This protects
        # both extracted policy text and the scenario fixtures themselves.
        patterns = active_deny_patterns(self.patterns_path)
        for label, value in [*SITES.items(), *((key, row["fixture"]) for key, row in SCENARIOS.items())]:
            for pattern in patterns:
                self.assertIsNone(pattern.search(value), f"deny pattern {pattern.pattern!r} matched {label}")

    def _assert_scenario(self, name: str) -> None:
        scenario = SCENARIOS[name]
        self.assertTrue(scenario["sites"], f"{name} must own at least one site")
        for site, tokens in scenario["sites"].items():
            self.assertIn(site, SITES, f"{name} maps an unknown site")
            span = SITES[site]
            for token in tokens:
                self.assertIn(token, span, f"{name}: {token!r} missing from owning span {site}")

    def test_blocker_leg_resumes_after_single_self_heal_consult(self) -> None:
        self._assert_scenario("routine_blocker_with_another_pick")

    def test_context_gate_clears_and_continues_without_prompt(self) -> None:
        self._assert_scenario("context_management_gate")

    def test_user_paced_gate_reports_readiness_and_holds(self) -> None:
        self._assert_scenario("explicit_user_paced_gate")

    def test_preserved_terminals_have_owning_clause_pins(self) -> None:
        for name in ("explicit_stop_request", "empty_eligible_queue", "primary_quota_pause", "user_only_blocker"):
            with self.subTest(terminal=name):
                self._assert_scenario(name)

    def test_in_session_authoring_does_not_require_child_automation_tools(self) -> None:
        self.assertEqual(
            SCENARIOS["in_session_authoring_without_child_automation"]["expected_outcome"],
            "in_session",
        )
        self._assert_scenario("in_session_authoring_without_child_automation")

    def test_quota_pause_resume_arm_spans_pinned(self) -> None:
        self._assert_scenario("quota_pause_resume_arm")

    def test_strand_liveness_consult_spans_pinned(self) -> None:
        self._assert_scenario("strand_liveness_consult")
        # Ordering pins inside the arm: the fired-carrier recognition
        # (the re-consult case's holding arm) precedes the terminal-evidence
        # reads, and the terminal-evidence reads precede the re-detection
        # route (the re-death case's release arm).
        span = SITES["strand_liveness_consult"]
        for earlier, later in (
            (
                "a fired resume carrier whose lineage still shows activity or lacks terminal evidence",
                "the fired carrier's own task row going terminal",
            ),
            (
                "the strand's entry going terminal",
                "re-enters detection through the pinned predicate",
            ),
        ):
            self.assertLess(span.index(earlier), span.index(later))

    def test_work_conserving_continuation_spans_pinned(self) -> None:
        self._assert_scenario("work_conserving_continuation")
        # Placement pin: the duty paragraph sits after the
        # QUOTA-PAUSE RESUME-ARM DUTY paragraph, inside the fenced prompt
        # block, so a relocation outside the fence fails this pin.
        lines = AUTHORING.splitlines()
        fences = [i for i, line in enumerate(lines) if line.strip() == "```"]
        duty_at = next(
            (i for i, line in enumerate(lines) if line.startswith("WORK-CONSERVATION CONTINUATION DUTY")),
            None,
        )
        resume_at = next(
            (i for i, line in enumerate(lines) if line.startswith("QUOTA-PAUSE RESUME-ARM DUTY")),
            None,
        )
        self.assertTrue(len(fences) >= 2, "authoring blueprint carries no fenced prompt block")
        self.assertIsNotNone(duty_at, "duty paragraph absent from the authoring blueprint")
        self.assertIsNotNone(resume_at, "quota-pause paragraph absent from the authoring blueprint")
        self.assertLess(resume_at, duty_at, "duty must sit after the QUOTA-PAUSE RESUME-ARM DUTY paragraph")
        self.assertGreater(duty_at, fences[0], "duty must sit inside the fenced prompt block")
        self.assertLess(duty_at, fences[-1], "duty must sit inside the fenced prompt block")
        between = [line for line in lines[resume_at + 1 : duty_at] if line.strip()]
        self.assertEqual(
            between,
            [],
            "duty must sit immediately after the QUOTA-PAUSE RESUME-ARM DUTY paragraph",
        )
        tail = [
            line
            for line in lines[duty_at + 1 : fences[-1]]
            if line.strip() and line.strip() != "```"
        ]
        self.assertEqual(
            tail, [], "duty must sit at the duty block's tail before the closing fence"
        )

    def test_site_mapping_is_explicit_and_region_scoped(self) -> None:
        expected_sites = {
            "routine_blocker_with_another_pick": {"blocker_recovery", "self_heal_integration", "continue_loop"},
            "context_management_gate": {"continue_loop", "cycle_gate", "d17"},
            "explicit_user_paced_gate": {"continue_loop", "cycle_gate", "d17"},
            "empty_eligible_queue": {"continue_loop", "cycle_gate", "d17"},
            "primary_quota_pause": {"d17", "d6"},
            "in_session_authoring_without_child_automation": {"d2_author", "continue_loop", "authoring_child_rearm"},
            "explicit_stop_request": {"cycle_gate", "d17"},
            "user_only_blocker": {"blocker_recovery"},
            "missing_parent_carrier_capability": {"step_zero", "blocker_recovery", "cycle_gate"},
            "held_work_stays_out_of_selection": {"held_filter", "d1_execute", "d2_author", "needs_operator_carve_out", "pre_step"},
            "occupied_integrity_defer_retention": {"quota_defer", "rate_pressure", "defer_retention", "queue_head", "scheduler_writers", "execution_queue"},
            "quota_pause_resume_arm": {"authoring_resume_arm", "execution_resume_arm", "unblock_resume_arm", "survey_discharge", "pending_dispatch_reader", "pending_dispatch_field", "child_rearm_writers", "authoring_closing_park", "execution_closing_park", "unblock_closing_park"},
            "work_conserving_continuation": {"authoring_work_conservation", "execution_work_conservation"},
            "strand_liveness_consult": {"strand_liveness_consult"},
        }
        self.assertEqual({name: set(row["sites"]) for name, row in SCENARIOS.items()}, expected_sites)
        for name in SCENARIOS:
            with self.subTest(scenario=name):
                self._assert_scenario(name)

    def test_held_work_stays_out_of_selection_and_earns_no_failure_credit(self) -> None:
        self._assert_scenario("held_work_stays_out_of_selection")
        # an ask condition of the cause pass is a user-only decision (it is never defaulted)
        self.assertIn("an ask condition from the cause pass", BLOCKER_RECOVERY)
        # the held skip reason reaches D1's fall-through, so an all-held plan queue falls to D2
        self.assertIn("or held by the Step 1 held filter", D1_EXECUTE)
        # the held filter runs before the coverage arm, so held work never reaches lane selection
        self.assertLess(SURVEY_ARMS.index("- Held filter"), SURVEY_ARMS.index("- Plan coverage:"))
        # the certification arm sends a needs-operator refusal to held, not to needs-recert
        certification = bullet(SURVEY_ARMS, "- Certification:")
        self.assertIn("marks the plan held, not needs-recert", certification)

    def test_occupied_quota_and_rate_defers_retain_queue_targets(self) -> None:
        self._assert_scenario("occupied_integrity_defer_retention")
        self.assertIn("occupied execution park follows the retention rule below", QUOTA_DECISION)
        self.assertIn("if occupied, use the rule below", RATE_PRESSURE)
        self.assertIn("scheduler-turn targeted append", SCHEDULER_WRITERS)
        self.assertIn("latest queue value it observed", STATE_CARRY_FORWARD)
        self.assertIn("A two-second timeout", STATE_CARRY_FORWARD)

    def test_missing_parent_carrier_capability_recovers_into_independent_lane_decision(self) -> None:
        self.assertIn("turn-start carrier re-arm", STEP_ZERO)
        tokens = SCENARIOS["missing_parent_carrier_capability"]["sites"]["step_zero"]
        for token in tokens:
            self.assertIn(token, STEP_ZERO)
        self.assertLess(STEP_ZERO.index(tokens[1]), STEP_ZERO.index(tokens[2]))
        self.assertLess(STEP_ZERO.index(tokens[2]), STEP_ZERO.index(tokens[3]))
        self._assert_scenario("missing_parent_carrier_capability")
        for terminal in ("explicit_stop_request", "empty_eligible_queue", "primary_quota_pause", "user_only_blocker"):
            self._assert_scenario(terminal)

    def test_hygiene_scan_reports_no_hit_for_this_file(self) -> None:
        executable_dirs = [
            str(Path(path).parent)
            for path in (shutil.which("git"), shutil.which("rg"))
            if path
        ]
        environment = {
            "HOME": str(self.patterns_path.parent),
            "LC_ALL": "C",
            "PATH": os.pathsep.join(dict.fromkeys([*executable_dirs, *os.defpath.split(os.pathsep)])),
            "PUBLIC_HYGIENE_PATTERNS_FILE": str(self.patterns_path),
            "PUBLIC_HYGIENE_REPO_ROOT": str(ROOT),
        }
        command = [shutil.which("bash") or "/bin/bash", "scripts/scan-public-hygiene.sh", "--files", "scripts/test_maintenance_d17_continuation_scenarios.py"]
        result = subprocess.run(command, cwd=ROOT, env=environment, text=True, capture_output=True, check=False)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("OUTCOME: pass", output)
        self.assertNotIn("PUBLIC_HYGIENE_REPORT: path=scripts/test_maintenance_d17_continuation_scenarios.py", output)
        self.assertNotIn("note: skipped excluded path:", output)
        self.assertNotIn("HIT:", output)


class MaintenanceD17GuardCompositionTest(unittest.TestCase):
    """Compose real quota and rearm verdicts as D-17 inputs."""

    def test_quota_headroom_and_wall_verdicts_feed_the_d17_loop(self) -> None:
        now = 1_000
        headroom = quota_window_probe.make_limit(
            "primary", 40.0, now + 150 * 60, now=now
        )
        quota_wall = quota_window_probe.make_limit(
            "primary", 95.0, now + 150 * 60, now=now
        )

        headroom_verdict, headroom_reasons = quota_window_probe.evaluate_pause(
            [headroom], "primary"
        )
        self.assertEqual((headroom_verdict, headroom_reasons), ("continue", []))
        quota_clause_by_verdict = {
            "continue": ("abundant, tightening, and constrained continue the loop", CONTINUE_LOOP),
            "pause": ("primary five-hour quota pause", D17),
        }
        self.assertIn(*quota_clause_by_verdict[headroom_verdict])
        pause, reasons = quota_window_probe.evaluate_pause([quota_wall], "primary")
        self.assertEqual(pause, "pause")
        self.assertTrue(any("used_percent" in reason for reason in reasons), reasons)
        self.assertIn(*quota_clause_by_verdict[pause])

    def test_quota_core_forbids_host_reads_writes_and_transports(self) -> None:
        now = 1_000
        fixture = quota_window_probe.make_limit(
            "primary", 40.0, now + 150 * 60, now=now
        )
        forbidden = AssertionError("pure evaluate_pause crossed a host-touching surface")
        with ExitStack() as stack:
            for name in (
                "run_probe", "probe_zcode", "probe_codex", "load_api_key",
                "urllib_transport", "_codex_app_server_request",
                "write_flag_if_paused", "_shared_guard_lock",
            ):
                stack.enter_context(mock.patch.object(quota_window_probe, name, side_effect=forbidden))
            for name in ("open",):
                stack.enter_context(mock.patch("builtins." + name, side_effect=forbidden))
            for method in ("read_text", "write_text", "mkdir", "unlink"):
                stack.enter_context(mock.patch.object(Path, method, side_effect=forbidden))
            stack.enter_context(mock.patch.object(quota_window_probe.os, "replace", side_effect=forbidden))
            stack.enter_context(mock.patch.object(quota_window_probe.fcntl, "flock", side_effect=forbidden))
            stack.enter_context(mock.patch.object(quota_window_probe.urllib.request, "urlopen", side_effect=forbidden))
            stack.enter_context(mock.patch.object(quota_window_probe.subprocess, "Popen", side_effect=forbidden))
            decision, reasons = quota_window_probe.evaluate_pause([fixture], "primary")

        self.assertEqual(decision, "continue")
        self.assertEqual(reasons, [])

    def assert_rearm_parent_ok_fixture_is_loop_liveness_input(self, tmp_path) -> None:
        repo_root = tmp_path / "fixture-repository"
        repo_root.mkdir()
        state_path = tmp_path / "scheduler-state.fixture.json"
        listing_path = tmp_path / "automation-listing.fixture.json"
        state = {
            "parent_automation_id": "fixture-parent-enabled",
            "parent_absent_since": None,
            "children": [],
            "rearm_note": None,
        }
        state_path.write_text(json.dumps(state) + "\n", encoding="utf-8")
        listing = [{
            "automationId": "fixture-parent-enabled",
            "title": rearm_on_touch.RECOGNITION_TITLE,
            "prompt": rearm_on_touch.RECOGNITION_PROMPT_OPENING + " " + str(repo_root),
            "enabled": True,
            "lifecycleStatus": "active",
        }]
        listing_path.write_text(json.dumps(listing) + "\n", encoding="utf-8")

        stdout, stderr = io.StringIO(), io.StringIO()
        args = [
            "--repo-root", str(repo_root),
            "--state-path", str(state_path),
            "--listing-json", str(listing_path),
        ]
        with mock.patch.dict(os.environ, {}, clear=True), redirect_stdout(stdout), redirect_stderr(stderr), mock.patch.object(
            rearm_on_touch.subprocess, "run", side_effect=AssertionError("explicit fixture root must avoid git lookup")
        ):
            result = rearm_on_touch.main(args)

        output_lines = stdout.getvalue().splitlines()
        verdict = json.loads(output_lines[0])
        self.assertEqual(output_lines[-1], "OUTCOME: pass")
        self.assertEqual(result, 0)
        self.assertEqual(verdict["class"], "parent-ok")
        self.assertTrue(verdict["listing_used"])
        self.assertEqual(verdict["recognition_matches"], 1)
        self.assertFalse(verdict["rearm_required"])
        self.assertEqual(json.loads(state_path.read_text(encoding="utf-8")), state)
        liveness_clause_by_verdict = {
            "parent-ok": (
                LOOP_LIVENESS,
                "ENABLED recognition match exists",
                "reports `loop-liveness:`",
            ),
        }
        for clause in liveness_clause_by_verdict[verdict["class"]][1:]:
            self.assertIn(clause, liveness_clause_by_verdict[verdict["class"]][0])
        self.assertIn("a dispatchable target exists", CONTINUE_LOOP)


def test_rearm_parent_ok_fixture_is_loop_liveness_input(tmp_path) -> None:
    MaintenanceD17GuardCompositionTest().assert_rearm_parent_ok_fixture_is_loop_liveness_input(tmp_path)


if __name__ == "__main__":
    unittest.main()
