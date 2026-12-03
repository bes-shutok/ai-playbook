#!/usr/bin/env python3
"""Quota window probe pure core.

Parses Z.ai/ZCode limit responses and Codex app-server account-rate responses into a
uniform limit contract, selects the binding (earliest resetting) window,
evaluates pause thresholds, and prices and fit-checks a proposed --fire-at
instant (evaluate_fire_at, P6 origin 2). Pure stdlib, no network; Task 2 adds
transports behind injectable interfaces on top of this module.
"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import json
import math
import os
import selectors
from datetime import datetime, timedelta, timezone
import pathlib
import shutil
import sys
import subprocess
import time
from typing import Any, Callable, Iterable, Iterator, Mapping, Optional, Sequence
import urllib.error
import urllib.request

# Shared detection seam (harness-detection-and-budgeting-skip plan): the auto
# path of detect_runtime consults this module attribute at call time so the
# validation canaries can patch the seam at the module boundary.
_SCRIPTS_DIR = str(pathlib.Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)
import harness_detection  # noqa: E402
from quota_sources import RUNTIME_SOURCES  # noqa: E402

# Z.ai limit entry type -> window kind. Kind calibration (do not skip
# silently): cross-check each type's nextResetTime against the observed
# exhaustion line in the local ZCode log; TOKENS_LIMIT is the 5-hour window
# that reports the reset (primary), TIME_LIMIT the weekly secondary window.
# When no local exhaustion line is observable (fresh host, rotated or cleaned
# logs, never-exhausted window), calibrate against a live nextResetTime
# progression observed across two probe calls spaced apart (the moving window
# is primary), or record the mapping as provisionally documented with the
# fixture carrying the documented mapping and an explicit note in the run
# log. Never skip the calibration silently; timezone encoding lives in the
# user facts document only.
ZCODE_KIND_MAP = {
    "TOKENS_LIMIT": "primary",
    "TIME_LIMIT": "secondary",
}

DEFAULT_MINUTES_THRESHOLD = 20
DEFAULT_PERCENT_THRESHOLD = 90
# Protocol-completion margin (origin 2, layer 2): routes a pause candidate
# to wait-for-reset when the binding window's remaining minutes fall below
# the time the boundary's remaining work plus the pause protocol itself
# needs. The margin never produces a pause by itself (a structural floor:
# it only diverts candidates to wait-for-reset). Facts key
# budget_pause_min_protocol_minutes; a floor under the 20-minute line, not
# a second pause line at normal range.
DEFAULT_PROTOCOL_MINUTES_THRESHOLD = 10
# Primary-window start floor (10 percent of the 300-minute window): usage-only
# or projected-cost candidates do not stop work while at least 30 minutes remain
# on a live, non-exhausted primary window (work-to-wall).
START_FLOOR_MINUTES = 30

# Provider-reported resets beyond this horizon are clamped (review r1 F2):
# the widest legitimate window observed is the monthly-scale secondary reset
# in the captured live payload (about 26 days out), so the horizon covers a
# full billing cycle plus margin while still bounding a hostile or buggy
# epoch to weeks instead of an unbounded host-global lockout. The same bound
# is enforced again at flag-write time as defense in depth.
MAX_RESET_HORIZON_SECONDS = 40 * 86400


def make_limit(kind: str, used_percent: float, reset_at_epoch: int, now: float,
               window_minutes: Optional[int] = None) -> dict:
    # ``window_minutes`` stays in the signature for compatibility and is
    # deliberately not carried in the contract: nothing downstream consumes
    # window length, only reset times and usage.
    return {
        "kind": kind,
        "used_percent": used_percent,
        "reset_at_epoch": reset_at_epoch,
        # Local timezone of the host; never a hardcoded zone.
        "reset_at_iso": datetime.fromtimestamp(reset_at_epoch).astimezone().isoformat(),
        "minutes_remaining": int((reset_at_epoch - now) // 60),
    }


def _find_first(obj: Any, predicate: Callable[[Any], bool]) -> Any:
    """Depth-first search for the first value satisfying ``predicate``."""
    if predicate(obj):
        return obj
    if isinstance(obj, Mapping):
        children: Iterable[Any] = obj.values()
    elif isinstance(obj, Sequence) and not isinstance(obj, (str, bytes)):
        children = obj
    else:
        return None
    for child in children:
        found = _find_first(child, predicate)
        if found is not None:
            return found
    return None


def _has_limits_array(node: Any) -> bool:
    limits = node.get("limits") if isinstance(node, Mapping) else None
    return isinstance(limits, Sequence) and not isinstance(limits, (str, bytes))


def _find_limits_array(payload: Any) -> Optional[Sequence[Mapping]]:
    holder = _find_first(payload, _has_limits_array)
    return holder["limits"] if holder is not None else None


def _validated_limit(kind: str, raw_percent: Any, raw_reset: Any, now: float,
                     reset_is_ms: bool = False) -> Optional[dict]:
    """Shared per-entry guard for both parse loops (review r3 F4).

    Absorbs convert -> validate -> clamp -> construct -> marker so a guard
    edit cannot land in one runtime's parser and miss the other's (a drift
    that already materialized once on this branch). Returns None when the
    entry must drop alone; a malformed entry never aborts the parse.

    - Conversion and limit construction sit inside per-entry guards
      (review r2 F3): a non-numeric value, an epoch datetime cannot
      represent, or a platform localtime failure (``OSError`` band,
      review r3 F2) drops only its own entry.
    - Non-finite or out-of-range percentages drop the entry (review r1 F2).
    - Implausibly far horizons clamp to now + MAX_RESET_HORIZON_SECONDS,
      and an engaged clamp is observable via a ``reset_clamped`` marker
      (review r1 F2, r2 F7).
    """
    if isinstance(raw_percent, bool):
        return None
    try:
        used_percent = float(raw_percent)
        reset_at_epoch = int(raw_reset)
        if reset_is_ms:
            reset_at_epoch //= 1000
    except (TypeError, ValueError, OverflowError, OSError):
        return None
    # Reject non-finite or out-of-range percentages per entry (review
    # r1 F2): a fabricated inf/NaN/100+ percent must neither force a
    # false pause nor abort the whole report.
    if not (math.isfinite(used_percent) and 0.0 <= used_percent <= 100.0):
        return None
    # Clamp implausibly far horizons: a provider-chosen epoch must not
    # arm a months-or-years-long host-global lockout (review r1 F2).
    # An engaged clamp is observable (review r2 F7): the limit carries
    # a reset_clamped marker that build_report turns into a reason.
    clamped = min(reset_at_epoch, int(now) + MAX_RESET_HORIZON_SECONDS)
    try:
        entry_limit = make_limit(
            kind=kind,
            used_percent=used_percent,
            reset_at_epoch=clamped,
            now=now,
        )
    except (TypeError, ValueError, OverflowError, OSError):
        # Limit construction stays inside the guard (review r2 F3): an
        # epoch datetime cannot represent (for example a negative value,
        # a year outside 1..9999, or the OSError localtime band) drops
        # its entry alone.
        return None
    if clamped < reset_at_epoch:
        entry_limit["reset_clamped"] = True
    return entry_limit


def parse_zcode_limits(payload: Mapping, now: Optional[float] = None) -> list[dict]:
    """Parse a Z.ai quota/limit response into the limit contract.

    ``nextResetTime`` is epoch milliseconds in the source payload; the contract
    carries epoch seconds. Kind mapping per ZCODE_KIND_MAP.
    """
    if now is None:
        now = time.time()
    entries = _find_limits_array(payload) or []
    limits = []
    for entry in entries:
        # Symmetric entry guard (review r1 F6, extended r2 F3): a
        # non-mapping element, a missing epoch OR a missing percentage
        # drops only this entry, so one malformed limit cannot blind the
        # whole gate (both windows).
        if not isinstance(entry, Mapping):
            continue
        # Review r3 F2: the kind lookup needs a hashable key. A list- or
        # dict-typed ``type`` would raise TypeError (unhashable) outside
        # any guard and abort the whole parse, so validate the shape
        # before the map lookup.
        entry_type = entry.get("type")
        if not isinstance(entry_type, str):
            continue
        kind = ZCODE_KIND_MAP.get(entry_type)
        if kind is None or "nextResetTime" not in entry or "percentage" not in entry:
            continue
        entry_limit = _validated_limit(
            kind, entry["percentage"], entry["nextResetTime"], now, reset_is_ms=True
        )
        if entry_limit is not None:
            limits.append(entry_limit)
    return limits


def _find_codex_rate_limits(payload: Any) -> Optional[Mapping]:
    """Find the structured account/rateLimits/read result in an RPC payload."""
    def has_rate_limits(node: Any) -> bool:
        return isinstance(node, Mapping) and (
            isinstance(node.get("rateLimits"), Mapping)
            or isinstance(node.get("rate_limits"), Mapping)
        )

    holder = _find_first(payload, has_rate_limits)
    if holder is None:
        return None
    return holder.get("rateLimits", holder.get("rate_limits"))


def _parse_epoch(value: Any) -> Optional[int]:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        try:
            numeric = float(value)
        except (OverflowError, ValueError):
            return None
        if not math.isfinite(numeric):
            return None
        epoch = int(value)
        return epoch // 1000 if epoch > 10**12 else epoch
    if isinstance(value, str):
        try:
            normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
            parsed = datetime.fromisoformat(normalized)
            # An offset-free timestamp has no portable epoch: timestamp() would
            # interpret it in the host's local timezone and accept bad quota data.
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                return None
            return int(parsed.timestamp())
        except (ValueError, OverflowError, OSError):
            return None
    return None


def parse_codex_rate_limits(payload: Mapping, now: Optional[float] = None) -> list[dict]:
    """Parse structured primary and secondary windows from the live response."""
    if now is None:
        now = time.time()
    latest = _find_codex_rate_limits(payload)
    if latest is None:
        return []
    limits = []
    for kind in ("primary", "secondary"):
        window = latest.get(kind)
        if not isinstance(window, Mapping):
            continue
        raw_percent = window.get("usedPercent", window.get("used_percent"))
        reset = _parse_epoch(window.get("resetsAt", window.get("resets_at")))
        if reset is None or raw_percent is None:
            continue
        entry_limit = _validated_limit(kind, raw_percent, reset, now)
        if entry_limit is None:
            continue
        duration = window.get("windowDurationMins", window.get("window_duration_mins"))
        if isinstance(duration, int) and not isinstance(duration, bool) and duration > 0:
            entry_limit["window_minutes"] = duration
        name = window.get("limitName", window.get("limit_name"))
        if isinstance(name, str) and name:
            entry_limit["window_name"] = name
        limits.append(entry_limit)
    return limits


def _read_rpc_line(proc: subprocess.Popen, selector: selectors.BaseSelector,
                   buffer: bytearray, deadline: float, max_bytes: int) -> bytes:
    """Read one bounded newline-delimited server frame before the deadline."""
    while True:
        newline = buffer.find(b"\n")
        if newline >= 0:
            frame = bytes(buffer[:newline]).strip()
            del buffer[:newline + 1]
            return frame
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not selector.select(remaining):
            raise TimeoutError("Codex app-server request timed out")
        chunk = os.read(proc.stdout.fileno(), min(65536, max_bytes + 1))
        if not chunk:
            raise RuntimeError("Codex app-server closed stdout before replying")
        buffer.extend(chunk)
        if len(buffer) > max_bytes:
            raise ValueError("Codex app-server response exceeded size limit")


def _codex_app_server_request(timeout_seconds: float = 10.0,
                              max_response_bytes: int = 1024 * 1024) -> Mapping:
    """Ask the local authenticated Codex app-server over bounded stdio RPC."""
    command = shutil.which("codex")
    if not command:
        raise FileNotFoundError("Codex CLI unavailable")
    proc = subprocess.Popen(
        [command, "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, bufsize=0,
    )
    selector = None
    try:
        selector = selectors.DefaultSelector()
        selector.register(proc.stdout, selectors.EVENT_READ)
        deadline = time.monotonic() + timeout_seconds
        buffer = bytearray()
        response_bytes = 0
        assert proc.stdin is not None
        init = {"id": 1, "method": "initialize",
                "params": {"clientInfo": {"name": "maintenance-quota-probe", "version": "1"},
                           "capabilities": {}}}
        proc.stdin.write((json.dumps(init) + "\n").encode())
        proc.stdin.flush()
        while True:
            frame = _read_rpc_line(proc, selector, buffer, deadline, max_response_bytes)
            response_bytes += len(frame) + 1
            if response_bytes > max_response_bytes:
                raise ValueError("Codex app-server response exceeded size limit")
            message = json.loads(frame)
            if not isinstance(message, Mapping):
                raise ValueError("Codex app-server returned a malformed frame")
            if "id" in message:
                if message.get("id") != 1:
                    raise ValueError("Codex app-server initialization response ID mismatch")
                if "error" in message or not isinstance(message.get("result"), Mapping):
                    raise RuntimeError("Codex app-server initialization failed")
                break
        proc.stdin.write((json.dumps({"method": "initialized", "params": {}}) + "\n").encode())
        proc.stdin.write((json.dumps({"id": 2,
                                      "method": "account/rateLimits/read", "params": {}}) + "\n").encode())
        proc.stdin.flush()
        while True:
            frame = _read_rpc_line(proc, selector, buffer, deadline, max_response_bytes)
            response_bytes += len(frame) + 1
            if response_bytes > max_response_bytes:
                raise ValueError("Codex app-server response exceeded size limit")
            message = json.loads(frame)
            if not isinstance(message, Mapping):
                raise ValueError("Codex app-server returned a malformed frame")
            if "id" in message:
                if message.get("id") != 2:
                    raise ValueError("Codex rate-limits response ID mismatch")
                if "error" in message or not isinstance(message.get("result"), Mapping):
                    raise RuntimeError("Codex rate-limits request failed")
                return message["result"]
    finally:
        try:
            if selector is not None:
                selector.close()
        finally:
            try:
                try:
                    proc.kill()
                except OSError:
                    pass
                try:
                    proc.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            finally:
                for stream in (proc.stdin, proc.stdout):
                    if stream is not None:
                        try:
                            stream.close()
                        except OSError:
                            pass

def select_binding(limits: Sequence[Mapping]) -> Optional[str]:
    """The binding window is the limit whose reset_at_epoch is earliest."""
    if not limits:
        return None
    return min(limits, key=lambda limit: limit["reset_at_epoch"])["kind"]


def evaluate_pause(limits: Sequence[Mapping], binding: Optional[str],
                   minutes_threshold: int = DEFAULT_MINUTES_THRESHOLD,
                   percent_threshold: float = DEFAULT_PERCENT_THRESHOLD,
                   protocol_minutes_threshold: int = DEFAULT_PROTOCOL_MINUTES_THRESHOLD,
                   plan_cost_percent: Optional[float] = None) -> tuple[str, list[str]]:
    """Usage gate first; the start floor outranks the imminence checks.

    A pause candidate only when the binding window's usage is at or above
    the max-percent threshold, or the next wave's ``plan_cost_percent``
    cannot fit the remaining quota (with no plan_cost the fit arm is
    inert). Clock proximity with low usage is continue, always (the
    witnessed misfire: a lane must never idle across a reset minutes away).

    For a pause candidate, the start floor is checked before the
    imminence tests: a binding primary window with ``used_percent < 100.0``
    and at least ``START_FLOOR_MINUTES`` (30) remaining resolves
    ``continue`` (work-to-wall) even when the caller raised
    ``minutes-before`` or ``min-protocol-minutes`` above the floor - those
    thresholds only widen the wait-for-reset net, they never idle a
    primary lane with room left. A horizon-clamped primary binding (the
    ``reset_clamped`` marker) remains admitted on the start floor the
    same way, with the engaged clamp preserved as its own reason on the
    report. Below the start floor, an imminent reset
    (``minutes_remaining`` strictly below the minutes-before threshold)
    or a remainder below the protocol margin resolves ``wait-for-reset``
    with ``wait_minutes = minutes_remaining + 2`` (the floor's sub-minute
    remainder means the re-probe lands at least one whole minute past the
    flip): the gate stalls in-session, then re-probes on the fresh window.
    Wait-for-reset writes no guard flag and no pause record.
    Below the start floor, at an actual 100-percent provider wall, or on
    a report-only secondary binding a non-imminent candidate resolves
    ``pause`` - the only flag-arming and only exit-0 decision. Everything
    else continues.
    """
    binding_limit = next((limit for limit in limits if limit["kind"] == binding), None)
    if binding_limit is None:
        return "continue", []
    used_percent = binding_limit["used_percent"]
    minutes_remaining = binding_limit["minutes_remaining"]
    reasons: list[str] = []
    if used_percent >= percent_threshold:
        reasons.append(
            "used_percent {} at or above {}".format(used_percent, percent_threshold)
        )
    # The fit comparison tolerates IEEE-754 residue (review r1 F1): a wave
    # that exactly fits the true remaining quota (78.2 + 21.8 = 100.0)
    # must continue, so the margin 1e-9 absorbs the float residue of
    # 100.0 - used_percent; the semantics stays strictly-greater, cost
    # genuinely above the remaining quota still pauses.
    if plan_cost_percent is not None and plan_cost_percent > (100.0 - used_percent) + 1e-9:
        reasons.append(
            "plan_cost_percent {} does not fit remaining quota {}".format(
                plan_cost_percent, 100.0 - used_percent
            )
        )
    if not reasons:
        # Usage gate first: clock proximity with low usage never pauses.
        return "continue", []
    if binding == "primary" and used_percent < 100.0 and minutes_remaining >= START_FLOOR_MINUTES:
        # The start floor outranks the imminence checks (review r1 F3):
        # caller-raised --minutes-before / --min-protocol-minutes widen the
        # wait-for-reset net but never idle a primary lane with
        # work-to-wall room past the 30-minute floor.
        reasons.append(
            "start floor met: minutes_remaining {} at or above {} (work-to-wall)".format(
                minutes_remaining,
                START_FLOOR_MINUTES,
            )
        )
        return "continue", reasons
    if minutes_remaining < minutes_threshold or minutes_remaining < protocol_minutes_threshold:
        reasons.append(
            "wait-for-reset ride-through: minutes_remaining {} below the "
            "max({}, {}) threshold; waiting {} minutes then re-probing the "
            "fresh window".format(
                minutes_remaining,
                minutes_threshold,
                protocol_minutes_threshold,
                minutes_remaining + 2,
            )
        )
        return "wait-for-reset", reasons
    return "pause", reasons


def build_report(runtime: str, limits: Sequence[Mapping],
                 minutes_threshold: int = DEFAULT_MINUTES_THRESHOLD,
                 percent_threshold: float = DEFAULT_PERCENT_THRESHOLD,
                 now: Optional[float] = None,
                 protocol_minutes_threshold: int = DEFAULT_PROTOCOL_MINUTES_THRESHOLD,
                 plan_cost_percent: Optional[float] = None,
                 source: Optional[str] = None,
                 observed_at_epoch: Optional[float] = None,
                 report_only_plan_cost_percent: Optional[float] = None) -> dict:
    """Evaluate only live windows; an all-expired limit set fails open.

    A limit whose ``reset_at_epoch`` is at or before ``now`` describes a
    window that already closed: the data is stale and must never win the
    binding selection (an expired earliest reset would force a pause that
    immediately thrashes into a resume). If there were limits but none are
    live, the report degrades to status ``unknown`` (fail open). An empty
    ``limits`` sequence is also reported as ``unknown`` ("no limits
    supplied"): pure-core direct callers pass no windows, and no data must
    never be treated as an all-clear.
    """
    if now is None:
        now = time.time()
    if not limits:
        return _unknown_report(runtime, ["no limits supplied"], source=source,
                               observed_at_epoch=observed_at_epoch,
                               report_only_plan_cost_percent=report_only_plan_cost_percent)
    live = [limit for limit in limits if limit["reset_at_epoch"] > now]
    if not live:
        return _unknown_report(runtime, ["all quota windows already reset; data stale"],
                               source=source, observed_at_epoch=observed_at_epoch,
                               report_only_plan_cost_percent=report_only_plan_cost_percent)
    binding = select_binding(live)
    decision, reasons = evaluate_pause(
        live, binding,
        minutes_threshold=minutes_threshold,
        percent_threshold=percent_threshold,
        protocol_minutes_threshold=protocol_minutes_threshold,
        plan_cost_percent=plan_cost_percent,
    )
    # An engaged horizon clamp is observable (review r2 F7): a clamped
    # limit's reset time is a bound, not the provider's real reset.
    if any(limit.get("reset_clamped") for limit in live):
        # Review r3 F6: the day figure derives from the constant so a
        # retune cannot leave this reason lying.
        reasons.append(
            "reset clamped to {}-day horizon".format(
                MAX_RESET_HORIZON_SECONDS // 86400
            )
        )
    report = {
        "runtime": runtime,
        "limits": list(live),
        "binding": binding,
        "pause_decision": decision,
        "reasons": reasons,
        "status": "ok",
    }
    if report_only_plan_cost_percent is not None:
        report["report_only_plan_cost_percent"] = report_only_plan_cost_percent
    if source is not None:
        report["source"] = source
    if observed_at_epoch is not None:
        report["observed_at_epoch"] = observed_at_epoch
    # One binding lookup feeds both the wait-for-reset carry and the wave
    # sizing below (review r1 F10 hoist); fail loud on regression: a
    # wait-for-reset report must always carry wait_minutes, never silently
    # omit it.
    binding_limit = next((limit for limit in live if limit["kind"] == binding), None)
    assert binding_limit is not None
    if decision == "wait-for-reset":
        # The ride-through carry: minutes remaining plus the two-minute
        # buffer, so the in-session re-probe lands past the reset flip.
        # Added on wait-for-reset only; continue and pause reports carry
        # no wait_minutes key.
        report["wait_minutes"] = binding_limit["minutes_remaining"] + 2
    if plan_cost_percent is not None:
        # Forward-looking wave sizing (origin 1, gaps 1 and 5): compare the
        # loop's expected window cost against the binding limit's remaining
        # budget. Full beats split beats pause; the boundary is inclusive
        # (cost exactly equal to remaining launches at full width), so the
        # comparison carries the fit arm's 1e-9 margin: it absorbs the
        # float residue of 100.0 - used_percent, keeping an exact-fit wave
        # on full instead of splitting.
        remaining = 100.0 - binding_limit["used_percent"]
        if plan_cost_percent <= remaining + 1e-9:
            recommendation, wave_size = "full", None
        elif plan_cost_percent / 2 <= remaining:
            recommendation, wave_size = "split", 2
        else:
            recommendation, wave_size = "pause", None
        report["plan_cost_percent"] = plan_cost_percent
        report["wave_recommendation"] = recommendation
        report["wave_size"] = wave_size
    return report


# --- Task 1 (P6 origins 1-2): probe --fire-at mode (pricing and fit) ---

# The observed cadence of the provider's primary token window (the same
# five-hour window family the maintenance surfaces schedule for): the report
# cannot describe a window that has not started, so the cadence anchored at
# the reported reset_at_epoch fills exactly that gap.
FIRE_AT_CADENCE_SECONDS = 5 * 3600

_FIRE_AT_EXIT_CODES = {"fire": 0, "defer-peak": 2, "defer-reset": 3}


def _parse_hhmm(value: str) -> int:
    """Minutes-of-day for a strict HH:MM string; ValueError when malformed."""
    parts = value.split(":")
    if len(parts) != 2:
        raise ValueError("expected HH:MM, got {!r}".format(value))
    hours, minutes = int(parts[0]), int(parts[1])
    if not (0 <= hours <= 23 and 0 <= minutes <= 59):
        raise ValueError("HH:MM out of range, got {!r}".format(value))
    return hours * 60 + minutes


def _split_peak_window(value: str) -> tuple[str, str]:
    """Split an HH:MM-HH:MM peak window into its two validated halves.

    Review r1 F3: a reversed or equal range (``start >= end``) silently
    disables pricing for every instant (the peak predicate can never hold),
    so it is a malformed range, not a midnight wrap: reject it here so the
    CLI wiring surfaces it as a usage error.
    """
    left, sep, right = value.partition("-")
    if not sep or ":" not in left or ":" not in right:
        raise ValueError("expected HH:MM-HH:MM, got {!r}".format(value))
    start_minutes = _parse_hhmm(left)
    end_minutes = _parse_hhmm(right)
    if start_minutes >= end_minutes:
        raise ValueError(
            "peak window start must be before end (no reversed or same-minute "
            "range), got {!r}".format(value)
        )
    return left, right


def _fire_at_window_start_day(fire_local: datetime, start_minutes: int,
                              straddle_minutes: int) -> datetime:
    """The local day whose peak-window start the fire instant prices against.

    F9: the fire instant's own day plus one day ONLY when the fire sits in
    the pre-midnight tail band before a midnight-crossing start
    (``start - straddle < 0`` and ``minute_of_day >= 1440 - (straddle -
    start)``); every other instant, including post-midnight morning fires in
    ``[00:00, start)`` before a same-day midnight-crossing start, keeps the
    fire's own day (the wrapped negative band bound makes those peak, and
    this helper must not drop that arm).
    """
    minute_of_day = fire_local.hour * 60 + fire_local.minute
    if (start_minutes - straddle_minutes < 0
            and minute_of_day >= 1440 - (straddle_minutes - start_minutes)):
        return fire_local + timedelta(days=1)
    return fire_local


def _fire_at_is_peak(fire_local: datetime, start_minutes: int, end_minutes: int,
                     straddle_minutes: int) -> bool:
    """Peak when the window-start day is Mon-Fri and the instant prices peak.

    The window-start day (see ``_fire_at_window_start_day``) is the fire
    instant's own day, plus one day only for a pre-midnight fire in the
    straddle tail band before a midnight-crossing window start.
    ``straddle_minutes`` extends the window backwards (the execution lane's
    straddle margin); a midnight-crossing start is peak through either of
    two arms: the wrapped band bound ``(start - straddle) <= minute_of_day
    < end`` (end exclusive), which keeps the post-midnight morning arm, or
    the pre-midnight tail-band condition.
    """
    if _fire_at_window_start_day(
        fire_local, start_minutes, straddle_minutes
    ).weekday() > 4:  # Monday == 0 .. Sunday == 6
        return False
    minute_of_day = fire_local.hour * 60 + fire_local.minute
    in_existing_band = (start_minutes - straddle_minutes) <= minute_of_day < end_minutes
    in_tail_band = (start_minutes - straddle_minutes < 0
                    and minute_of_day >= 1440 - (straddle_minutes - start_minutes))
    return in_existing_band or in_tail_band


def _fire_at_peak_window_end(fire_local: datetime, start_minutes: int,
                             end_minutes: int, straddle_minutes: int) -> int:
    """Epoch of the pricing window's end on the window-start day (F9).

    A pre-midnight tail-band fire anchors on the next day's window end; a
    post-midnight morning fire (or any other non-tail instant) anchors on
    the same day's end.
    """
    anchor = _fire_at_window_start_day(fire_local, start_minutes, straddle_minutes)
    end_local = anchor.replace(
        hour=end_minutes // 60, minute=end_minutes % 60, second=0, microsecond=0
    )
    return int(end_local.timestamp())


def _fire_at_window_end(slot_epoch: int, reset_at_epoch: int) -> int:
    """End of the quota window live at ``slot_epoch`` (five-hour cadence).

    The reported primary window's end while the slot lies inside it
    (``slot < reset_at_epoch``); the containing cadence window's end once the
    slot is at or beyond the reported reset - an instant exactly at
    ``reset_at_epoch`` evaluates against the fresh cadence window, never
    negatively against the stale reset.
    """
    if slot_epoch < reset_at_epoch:
        return reset_at_epoch
    k = (slot_epoch - reset_at_epoch) // FIRE_AT_CADENCE_SECONDS
    return reset_at_epoch + FIRE_AT_CADENCE_SECONDS * (k + 1)


def _fire_at_verdict(status: str, fire_iso: str, verdict: Optional[str],
                     peak: bool, fits: Optional[bool],
                     minutes_remaining: Optional[int],
                     defer_epoch: Optional[int],
                     tz: timezone) -> dict:
    """The fixed seven-key fire-at output contract."""
    defer_iso = (
        None if defer_epoch is None
        else datetime.fromtimestamp(defer_epoch, tz).isoformat()
    )
    return {
        "status": status,
        "fire_at": fire_iso,
        "verdict": verdict,
        "peak": peak,
        "fits": fits,
        "minutes_remaining_at_fire": minutes_remaining,
        "defer_to": defer_iso,
    }


def evaluate_fire_at(fire_epoch: int, now: Optional[float] = None,
                     need_minutes: Optional[int] = None,
                     straddle_minutes: int = 0,
                     peak_start: str = "14:00", peak_end: str = "18:00",
                     peak_offset_hours: int = 8,
                     limits: Optional[Sequence[Mapping]] = None) -> dict:
    """Price and fit-check one proposed fire instant (P6 origin 2).

    Verdict ladder (one pass, no loops): unfit at the fire instant (when
    ``need_minutes`` is present and minutes_remaining_at_fire < need_minutes)
    -> ``defer-reset`` to the containing window's reset; else peak -> the
    deferred slot at the pricing window's end is fit-checked the same way
    before the deferral is blessed (slot unfit -> ``defer-reset``, slot fit ->
    ``defer-peak`` to the window end); else ``fire``. Starvation beats
    pricing, never fit. Peak computation is pure wall clock in the fixed
    ``timezone(timedelta(hours=peak_offset_hours))`` (Mon-Fri,
    ``peak_start <= t < peak_end``, end exclusive); ``straddle_minutes``
    extends the window backwards.

    Window model: ``minutes_remaining_at_slot = (window_end_of(slot) - slot)
    // 60`` where ``window_end_of`` returns the reported primary
    ``reset_at_epoch`` while the slot lies inside the reported window and the
    containing cadence window's end (``reset_at_epoch + 18000 * (k + 1)`` for
    the largest k with ``reset_at_epoch + 18000 * k <= slot``) at or beyond
    it - an instant exactly at ``reset_at_epoch`` sees the fresh 300-minute
    cadence window.

    Unknown window data invents nothing: with ``need_minutes`` present, a
    missing live primary window (a secondary-only binding never anchors a
    child deferral) or a clamped primary (``reset_clamped`` marker: a bound,
    not a real window end) yields ``status: "unknown"`` with a null verdict
    and no deferral. Without ``need_minutes`` the mode is a pure pricing
    computation: ``limits`` are never consulted and the fit fields stay null.

    Output contract: ``{"status", "fire_at", "verdict", "peak", "fits",
    "minutes_remaining_at_fire", "defer_to"}``; CLI exit 0 fire, 1 unknown,
    2 defer-peak, 3 defer-reset.
    """
    if now is None:
        now = time.time()
    if limits is None:
        limits = []
    tz = timezone(timedelta(hours=peak_offset_hours))
    start_minutes = _parse_hhmm(peak_start)
    end_minutes = _parse_hhmm(peak_end)
    fire_local = datetime.fromtimestamp(fire_epoch, tz)
    fire_iso = fire_local.isoformat()
    peak = _fire_at_is_peak(fire_local, start_minutes, end_minutes, straddle_minutes)
    if need_minutes is None:
        # Pure pricing: wall-clock derived only, no window data consulted.
        if peak:
            defer_epoch = _fire_at_peak_window_end(
                fire_local, start_minutes, end_minutes, straddle_minutes
            )
            return _fire_at_verdict(
                "ok", fire_iso, "defer-peak", True, None, None, defer_epoch, tz
            )
        return _fire_at_verdict("ok", fire_iso, "fire", False, None, None, None, tz)
    # A live, unclamped primary window anchors every deferral; a secondary
    # window never does (the runtime-fit rule computes on the primary), and
    # a clamped reset is a bound, not a real window end.
    live_primary = next(
        (limit for limit in limits
         if limit.get("kind") == "primary"
         and isinstance(limit.get("reset_at_epoch"), (int, float))
         and limit["reset_at_epoch"] > now),
        None,
    )
    if live_primary is None or live_primary.get("reset_clamped"):
        return _fire_at_verdict(
            "unknown", fire_iso, None, peak, None, None, None, tz
        )
    reset = live_primary["reset_at_epoch"]

    def window_end(slot_epoch: int) -> int:
        return _fire_at_window_end(slot_epoch, reset)

    minutes_at_fire = (window_end(fire_epoch) - fire_epoch) // 60
    if minutes_at_fire < need_minutes:
        # Starvation at the fire instant: fit outranks pricing; a fresh
        # window is the only slot that reliably fits the child.
        return _fire_at_verdict(
            "ok", fire_iso, "defer-reset", peak, False, minutes_at_fire,
            window_end(fire_epoch), tz,
        )
    if not peak:
        return _fire_at_verdict(
            "ok", fire_iso, "fire", False, True, minutes_at_fire, None, tz
        )
    # Peak and fitting: the deferred slot at the pricing window's end is
    # fit-checked before the deferral is blessed - never a blessed-unfit
    # exit 2.
    slot_epoch = _fire_at_peak_window_end(
        fire_local, start_minutes, end_minutes, straddle_minutes
    )
    slot_minutes = (window_end(slot_epoch) - slot_epoch) // 60
    if slot_minutes < need_minutes:
        return _fire_at_verdict(
            "ok", fire_iso, "defer-reset", peak, True, minutes_at_fire,
            window_end(slot_epoch), tz,
        )
    return _fire_at_verdict(
        "ok", fire_iso, "defer-peak", peak, True, minutes_at_fire, slot_epoch, tz
    )


# --- Task 2: transports, runtime discovery, fail-open, flag write ---

# Live Z.ai monitor endpoint (extracted from the ZCode desktop app bundle, 2026-09-13); the legacy https://api.z.ai/api/quota/limit answers 404-NOT_FOUND inside HTTP 200, which read as a permanent status: unknown; do not revert.
ZCODE_QUOTA_URL = "https://api.z.ai/api/monitor/usage/quota/limit"
DEFAULT_ZCODE_CONFIG = pathlib.Path("~/.zcode/cli/config.json").expanduser()

Transport = Callable[[str, Mapping[str, str]], str]


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    # Documented replacement idiom (review r2 F9): a redirect handler whose
    # redirect_request returns None makes the opener treat any 3xx as an
    # error instead of following it. The transport's URL is the fixed
    # https ZCODE_QUOTA_URL constant, so the handler-set difference versus
    # the previously hand-assembled opener (which omitted the FTP/File/Data
    # handlers) is moot for scheme coverage; build_opener() drops its
    # default HTTPRedirectHandler in favor of this subclass automatically.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _build_no_redirect_opener() -> "urllib.request.OpenerDirector":
    # urllib's default opener follows redirects and replays every request
    # header (including Authorization) verbatim to the redirect target, so a
    # 3xx from the trusted endpoint could leak the provider API key to an
    # arbitrary cross-host or cleartext downgrade. With _NoRedirectHandler
    # installed, a 3xx surfaces as an HTTPError
    # (HTTPErrorProcessor -> HTTPDefaultErrorHandler) and probe_zcode fails
    # open to status: unknown with that reason. Filtering the handler list
    # of a build_opener() result would NOT unregister the redirect methods,
    # so the subclass replaces the default handler instead.
    return urllib.request.build_opener(_NoRedirectHandler())


_OPENER_NO_REDIRECTS = _build_no_redirect_opener()


def urllib_transport(url: str, headers: Mapping[str, str]) -> str:
    """Default HTTPS transport (stdlib urllib; redirects never followed)."""
    request = urllib.request.Request(url, headers=dict(headers))
    try:
        with _OPENER_NO_REDIRECTS.open(request, timeout=10) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        # Review r3 F9: the fail-open 3xx path surfaces as an HTTPError
        # that carries the open response body; close it deterministically
        # before the error propagates to the guard's unknown report, so
        # the body is never left to the garbage collector's implicit
        # cleanup (witnessed by test_zcode_transport_never_follows_
        # redirects, which escalates ResourceWarning and records
        # sys.unraisablehook unraisables across a forced collection pass;
        # escalation alone is vacuous on py3.14, see python guidelines
        # rule 33; review r4 F2).
        exc.close()
        raise


def load_api_key(config_path: os.PathLike | str) -> Optional[str]:
    """Read provider.zai.options.apiKey from the ZCode CLI config (nested JSON)."""
    try:
        payload = json.loads(pathlib.Path(config_path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    node = payload
    for key in ("provider", "zai", "options"):
        if not isinstance(node, Mapping):
            return None
        node = node.get(key)
    if isinstance(node, Mapping) and isinstance(node.get("apiKey"), str):
        return node["apiKey"]
    return None


def probe_zcode(config_path: os.PathLike | str = DEFAULT_ZCODE_CONFIG,
                url: str = ZCODE_QUOTA_URL,
                transport: Optional[Transport] = None,
                now: Optional[float] = None,
                minutes_threshold: int = DEFAULT_MINUTES_THRESHOLD,
                percent_threshold: float = DEFAULT_PERCENT_THRESHOLD,
                protocol_minutes_threshold: int = DEFAULT_PROTOCOL_MINUTES_THRESHOLD,
                plan_cost_percent: Optional[float] = None,
                report_only_plan_cost_percent: Optional[float] = None) -> dict:
    """Fetch Z.ai limits via the transport; fail open on any failure."""
    source = RUNTIME_SOURCES["zcode"]
    if transport is None:
        transport = urllib_transport
    api_key = load_api_key(config_path)
    if not api_key:
        return _unknown_report("zcode", ["zcode config missing provider.zai.options.apiKey"],
                               source=source, observed_at_epoch=time.time(),
                               report_only_plan_cost_percent=report_only_plan_cost_percent)
    try:
        body = transport(url, {"Authorization": api_key})
        observed_at = time.time()
        effective_now = observed_at if now is None else now
        payload = json.loads(body)
        limits = parse_zcode_limits(payload, now=effective_now)
    except Exception as exc:  # fail open without copying endpoint response or credentials
        detail = "HTTP {}".format(exc.code) if isinstance(exc, urllib.error.HTTPError) else type(exc).__name__
        return _unknown_report("zcode", ["zcode quota fetch failed ({})".format(detail)],
                               source=source, observed_at_epoch=time.time(),
                               report_only_plan_cost_percent=report_only_plan_cost_percent)
    if not any(limit["kind"] == "primary" and limit["reset_at_epoch"] > effective_now
               for limit in limits):
        return _unknown_report("zcode", ["zcode quota response carried no usable primary window"],
                               source=source, observed_at_epoch=observed_at,
                               report_only_plan_cost_percent=report_only_plan_cost_percent)
    return build_report("zcode", limits,
                        minutes_threshold=minutes_threshold,
                        percent_threshold=percent_threshold, now=effective_now,
                        protocol_minutes_threshold=protocol_minutes_threshold,
                        plan_cost_percent=plan_cost_percent, source=source,
                        observed_at_epoch=observed_at,
                        report_only_plan_cost_percent=report_only_plan_cost_percent)


def probe_codex(now: Optional[float] = None,
                minutes_threshold: int = DEFAULT_MINUTES_THRESHOLD,
                percent_threshold: float = DEFAULT_PERCENT_THRESHOLD,
                protocol_minutes_threshold: int = DEFAULT_PROTOCOL_MINUTES_THRESHOLD,
                plan_cost_percent: Optional[float] = None,
                transport: Optional[Callable[[], Mapping]] = None,
                report_only_plan_cost_percent: Optional[float] = None) -> dict:
    """Read the current Codex account limits from its native app-server."""
    source = RUNTIME_SOURCES["codex"]
    try:
        payload = (transport or _codex_app_server_request)()
        observed_at = time.time()
        effective_now = observed_at if now is None else now
        limits = parse_codex_rate_limits(payload, now=effective_now)
    except Exception as exc:  # fail open without copying server text or credentials
        return _unknown_report("codex", ["Codex account rate-limits request failed ({})".format(
            type(exc).__name__)], source=source, observed_at_epoch=time.time(),
            report_only_plan_cost_percent=report_only_plan_cost_percent)
    if not any(limit["kind"] == "primary" and limit["reset_at_epoch"] > effective_now
               for limit in limits):
        return _unknown_report("codex", ["Codex account response carried no usable primary window"],
                               source=source, observed_at_epoch=observed_at,
                               report_only_plan_cost_percent=report_only_plan_cost_percent)
    report = build_report("codex", limits,
                          minutes_threshold=minutes_threshold,
                          percent_threshold=percent_threshold, now=effective_now,
                          protocol_minutes_threshold=protocol_minutes_threshold,
                          plan_cost_percent=plan_cost_percent, source=source,
                          observed_at_epoch=observed_at,
                          report_only_plan_cost_percent=report_only_plan_cost_percent)
    rate_limits = _find_codex_rate_limits(payload)
    if (rate_limits is not None and "secondary" in rate_limits
            and not any(limit["kind"] == "secondary" for limit in limits)):
        report["reasons"].append("Codex secondary window omitted (missing or malformed fields)")
    return report

CLAUDE_USAGE_MAX_AGE_SECONDS = 15 * 60
CLAUDE_USAGE_FUTURE_SKEW_SECONDS = 60
CLAUDE_WINDOW_MINUTES = {"primary": 300, "secondary": 10080}


def parse_claude_usage(payload: Any, now: float) -> list[dict]:
    """Map a get_usage result to the limit contract; empty when unusable."""
    plan = payload.get("plan") if isinstance(payload, Mapping) else None
    if not isinstance(plan, Mapping) or plan.get("status") != "ok":
        return []
    windows = plan.get("windows")
    if not isinstance(windows, Sequence) or isinstance(windows, (str, bytes)):
        return []
    limits: dict[str, dict] = {}
    for window in windows:
        if not isinstance(window, Mapping):
            continue
        label = window.get("label")
        if not isinstance(label, str):
            continue
        if label == "5-hour limit":
            kind = "primary"
        elif label.startswith("Weekly"):
            kind = "secondary"
        else:
            continue
        reset = _parse_epoch(window.get("resetsAt"))
        raw_percent = window.get("percentUsed")
        if reset is None or raw_percent is None:
            continue
        entry = _validated_limit(kind, raw_percent, reset, now)
        if entry is None:
            continue
        entry["window_minutes"] = CLAUDE_WINDOW_MINUTES[kind]
        # Several windows of one kind (for example per-model weekly): keep the
        # fullest, so the reading never depends on payload order.
        if kind not in limits or entry["used_percent"] > limits[kind]["used_percent"]:
            limits[kind] = entry
    return [limits[kind] for kind in ("primary", "secondary") if kind in limits]


def probe_claude(usage_file: Optional[os.PathLike | str] = None,
                 now: Optional[float] = None,
                 minutes_threshold: int = DEFAULT_MINUTES_THRESHOLD,
                 percent_threshold: float = DEFAULT_PERCENT_THRESHOLD,
                 protocol_minutes_threshold: int = DEFAULT_PROTOCOL_MINUTES_THRESHOLD,
                 plan_cost_percent: Optional[float] = None,
                 report_only_plan_cost_percent: Optional[float] = None) -> dict:
    """Read one get_usage JSON file; fail open to unknown on any problem."""
    source = RUNTIME_SOURCES["claude"]
    effective_now = time.time() if now is None else now
    path = usage_file or os.environ.get("CLAUDE_USAGE_JSON")
    if not path:
        return _unknown_report("claude", ["no Claude usage file (pass --usage-file or set CLAUDE_USAGE_JSON)"],
                               source=source, observed_at_epoch=effective_now,
                               report_only_plan_cost_percent=report_only_plan_cost_percent)
    try:
        file_path = pathlib.Path(os.path.expanduser(str(path)))
        observed_at = file_path.stat().st_mtime
        payload = json.loads(file_path.read_text(encoding="utf-8"))
        if (effective_now - observed_at > CLAUDE_USAGE_MAX_AGE_SECONDS
                or observed_at - effective_now > CLAUDE_USAGE_FUTURE_SKEW_SECONDS):
            return _unknown_report("claude", ["Claude usage file is stale or future-dated"],
                                   source=source, observed_at_epoch=observed_at,
                                   report_only_plan_cost_percent=report_only_plan_cost_percent)
        limits = parse_claude_usage(payload, effective_now)
    except Exception as exc:  # fail open without copying file content
        return _unknown_report("claude", ["Claude usage file unreadable ({})".format(
            type(exc).__name__)], source=source, observed_at_epoch=effective_now,
            report_only_plan_cost_percent=report_only_plan_cost_percent)
    if not any(limit["kind"] == "primary" and limit["reset_at_epoch"] > effective_now
               for limit in limits):
        return _unknown_report("claude", ["Claude usage file carried no usable 5-hour window"],
                               source=source, observed_at_epoch=observed_at,
                               report_only_plan_cost_percent=report_only_plan_cost_percent)
    return build_report("claude", limits,
                        minutes_threshold=minutes_threshold,
                        percent_threshold=percent_threshold, now=effective_now,
                        protocol_minutes_threshold=protocol_minutes_threshold,
                        plan_cost_percent=plan_cost_percent, source=source,
                        observed_at_epoch=observed_at,
                        report_only_plan_cost_percent=report_only_plan_cost_percent)


def detect_runtime(explicit: Optional[str] = None) -> Optional[str]:
    """Resolve an explicit supported runtime or an unambiguous live signal."""
    if explicit is not None:
        return explicit if explicit in ("zcode", "codex", "claude") else None
    harness, _method = harness_detection.detect_harness()
    return harness if harness in ("zcode", "codex") else None

def add_secondary_report_only_reason(report: dict) -> dict:
    """When the binding window is the secondary one, mark it report-only."""
    if report.get("binding") == "secondary":
        report["reasons"].append(
            "binding window is the weekly secondary window; report-only, do not schedule a same-day resume"
        )
    return report


@contextlib.contextmanager
def _shared_guard_lock(flag_path: os.PathLike | str,
                       timeout_seconds: float = 2.0,
                       poll_seconds: float = 0.02) -> Iterator[bool]:
    """Acquire the host-global guard lock shared by every flag participant.

    The lock file lives next to the guard flag (canonical:
    ``~/.ai-playbook/runtime/budget-guard.lock``) so the probe writer's
    ``os.replace``, both budget-guard hook adapters' cleanup, the standing
    and fired-marker cleanup serialize on one file. The hook core holds the
    same file by the same name, and the hermetic suites prove the interlock
    end to end.

    Yields True when the lock was acquired (``used with ... as acquired``).
    On lock-unavailability the writer caller skips the arming entirely (not
    arming is the fail-open direction, r1 F13: an unlocked replace could
    delete or corrupt a live flag), and cleanups skip removal quietly.
    """

    path = pathlib.Path(os.path.expanduser(str(flag_path))).parent / "budget-guard.lock"
    fd = None
    acquired = False
    try:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        except OSError:
            yield False
            return
        deadline = time.monotonic() + timeout_seconds
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
                break
            except OSError:
                if time.monotonic() >= deadline:
                    break
                time.sleep(poll_seconds)
        yield acquired
    finally:
        if fd is not None:
            try:
                if acquired:
                    fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)


def write_flag_if_paused(flag_path: os.PathLike | str, runtime: str,
                         limits: Sequence[Mapping], decision: str,
                         plan: Optional[str] = None) -> bool:
    """Atomically write the guard flag (mode 0o600) only on a pause decision.

    The final ``os.replace`` participates in the shared guard lock
    (``budget-guard.lock`` next to the flag): a concurrent expired-window
    cleanup can therefore never interleave a re-read plus unlink between
    this writer's decision and its replacement. When the shared lock cannot
    be acquired the writer does NOT arm (returns False): an unlocked
    replace could be deleted by a concurrent locked cleanup or publish a
    truncated tmp over a live window, so skipping the arming is the
    fail-open direction (r1 F13). The tmp file is pid-unique so two
    writers never truncate each other's staged bytes, and the flag path is
    expanduser'd so a literal-tilde argv arms the same host-global file the
    hooks read (r1 F16).
    """

    if decision != "pause":
        return False
    binding = select_binding(limits)
    if binding == "secondary":
        # Report-only: a weekly secondary window must not arm the host-global
        # guard flag, which gates every registered runtime.
        return False
    binding_limit = next((l for l in limits if l["kind"] == binding), None)
    if binding_limit is None:
        return False
    if binding_limit["reset_at_epoch"] > time.time() + MAX_RESET_HORIZON_SECONDS:
        # Defense in depth (review r1 F2): a direct build_report caller can
        # hand the writer an unclamped limit; never arm the host-global flag
        # with an epoch beyond the clamp horizon. Not arming is the
        # fail-open direction.
        return False
    lines = [
        "runtime={}".format(runtime),
        "reset_at_epoch={}".format(binding_limit["reset_at_epoch"]),
        "reset_at_iso={}".format(binding_limit["reset_at_iso"]),
    ]
    if plan:
        # Review r4 F1: the plan slug is forensic metadata, never trusted
        # key material. parse_flag keeps the LAST occurrence of each key,
        # so a newline-bearing --plan value would inject forged runtime/
        # reset_at_epoch lines into the host-global flag. Keep only the
        # first line (splitlines() also strips a trailing CR) and omit the
        # plan line entirely when nothing remains.
        first_line = plan.splitlines()[0] if plan.splitlines() else ""
        if first_line:
            lines.append("plan={}".format(first_line))
    # Armed-by attribution (origin 1, gap 4): the probe is this flag's
    # writer; manual drives write armed_by=manual. The hook's block reason
    # names the value (unknown when the line is missing), so the host can
    # tell a probe pause from a live-acceptance drive.
    lines.append("armed_by=probe")
    path = pathlib.Path(os.path.expanduser(str(flag_path)))
    path.parent.mkdir(parents=True, exist_ok=True)
    # Pid-unique staged tmp (r1 F13): two concurrent writers must never
    # truncate each other's staged bytes on one fixed tmp path.
    tmp = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    with _shared_guard_lock(path) as acquired:
        if not acquired:
            # Lock unavailable: never arm with an unlocked replace (r1 F13).
            # Not arming is the fail-open direction; the next probe retry
            # arms under the lock.
            return False
        tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    return True


def _unknown_report(runtime: str, reasons: list[str],
                    source: Optional[str] = None,
                    observed_at_epoch: Optional[float] = None,
                    report_only_plan_cost_percent: Optional[float] = None) -> dict:
    report = {
        "runtime": runtime,
        "limits": [],
        "binding": None,
        "pause_decision": "continue",
        "reasons": reasons,
        "status": "unknown",
    }
    if source is not None:
        report["source"] = source
    if observed_at_epoch is not None:
        report["observed_at_epoch"] = observed_at_epoch
    if report_only_plan_cost_percent is not None:
        report["report_only_plan_cost_percent"] = report_only_plan_cost_percent
    return report


def run_probe(runtime: str,
              config_path: os.PathLike | str = DEFAULT_ZCODE_CONFIG,
              url: str = ZCODE_QUOTA_URL,
              transport: Optional[Transport] = None,
              now: Optional[float] = None,
              minutes_threshold: int = DEFAULT_MINUTES_THRESHOLD,
              percent_threshold: float = DEFAULT_PERCENT_THRESHOLD,
              protocol_minutes_threshold: int = DEFAULT_PROTOCOL_MINUTES_THRESHOLD,
              plan_cost_percent: Optional[float] = None,
              codex_transport: Optional[Callable[[], Mapping]] = None,
              usage_file: Optional[os.PathLike | str] = None,
              report_only_plan_cost_percent: Optional[float] = None) -> dict:
    if runtime == "claude":
        report = probe_claude(usage_file=usage_file, now=now,
                              minutes_threshold=minutes_threshold,
                              percent_threshold=percent_threshold,
                              protocol_minutes_threshold=protocol_minutes_threshold,
                              plan_cost_percent=plan_cost_percent,
                              report_only_plan_cost_percent=report_only_plan_cost_percent)
    elif runtime == "zcode":
        report = probe_zcode(config_path=config_path, url=url, transport=transport, now=now,
                             minutes_threshold=minutes_threshold,
                             percent_threshold=percent_threshold,
                             protocol_minutes_threshold=protocol_minutes_threshold,
                             plan_cost_percent=plan_cost_percent,
                             report_only_plan_cost_percent=report_only_plan_cost_percent)
    elif runtime == "codex":
        report = probe_codex(now=now, minutes_threshold=minutes_threshold,
                             percent_threshold=percent_threshold,
                             protocol_minutes_threshold=protocol_minutes_threshold,
                             plan_cost_percent=plan_cost_percent,
                             transport=codex_transport,
                             report_only_plan_cost_percent=report_only_plan_cost_percent)
    else:
        report = _unknown_report(str(runtime or "none"), ["unsupported or unknown runtime"],
                                 report_only_plan_cost_percent=report_only_plan_cost_percent)
    return add_secondary_report_only_reason(report)

def _fire_at_cli(parser: argparse.ArgumentParser, args: argparse.Namespace,
                 now: Optional[float] = None) -> int:
    """--fire-at mode (P6 origin 2): price and fit-check one proposed fire time.

    Early-dispatched by main() before the pause thresholds and the flag
    writer; the mode never writes the guard flag. Exit 0 = fire as planned,
    1 = status unknown or unusable window data, 2 = defer-peak, 3 =
    defer-reset; argparse usage errors keep exit 2 and emit no JSON on
    stdout, so consumers parse the JSON verdict and treat an empty report as
    status unknown. ``now`` is an injected clock (review r1 F2): when given,
    both the transport report's window parsing/filtering and the verdict's
    live-primary check read it instead of the wall clock, so tests can pin
    instants near the fixture windows deterministically; None keeps the real
    clock.
    """
    try:
        fire_dt = datetime.fromisoformat(args.fire_at)
    except ValueError:
        fire_dt = None
    if fire_dt is None or fire_dt.tzinfo is None or fire_dt.utcoffset() is None:
        # The caller must state the zone, mirroring the overlay's
        # never-pin-local-hours rule; a naive wall-clock instant is refused.
        parser.error(
            "--fire-at requires an ISO 8601 instant with an explicit UTC "
            "offset (+HH:MM form, for example 2026-09-23T15:00:00+08:00); "
            "the caller must state the zone, local wall-clock hours are "
            "never pinned"
        )
    fire_epoch = int(fire_dt.timestamp())
    try:
        peak_start, peak_end = _split_peak_window(args.peak_window)
    except ValueError as exc:
        parser.error("--peak-window invalid: {}".format(exc))
    if args.straddle_minutes < 0:
        parser.error("--straddle-minutes must be >= 0")
    if args.need_minutes is not None and args.need_minutes < 0:
        # Review r1 F4: a negative need vacates the fit leg entirely (every
        # window fits); mirror the straddle guard and refuse it up front.
        parser.error("--need-minutes must be >= 0")
    try:
        timezone(timedelta(hours=args.peak_offset_hours))
    except ValueError:
        parser.error(
            "--peak-offset-hours must be strictly between -24 and 24, got "
            "{}".format(args.peak_offset_hours)
        )
    limits: Optional[Sequence[Mapping]] = None
    if args.need_minutes is not None:
        # The fit half needs live window data from the normal transports;
        # the pricing-only form (need_minutes absent) never invokes one.
        try:
            runtime = detect_runtime(args.runtime)
        except Exception:
            runtime = None
        if runtime is None:
            limits = []
        else:
            report = run_probe(runtime, config_path=args.config,
                               url=args.url, now=now,
                               usage_file=args.usage_file)
            limits = report.get("limits") or []
    verdict = evaluate_fire_at(
        fire_epoch,
        now=now,
        need_minutes=args.need_minutes,
        straddle_minutes=args.straddle_minutes,
        peak_start=peak_start,
        peak_end=peak_end,
        peak_offset_hours=args.peak_offset_hours,
        limits=limits,
    )
    json.dump(verdict, sys.stdout, indent=2)
    sys.stdout.write("\n")
    if verdict["status"] == "unknown":
        return 1
    return _FIRE_AT_EXIT_CODES[verdict["verdict"]]


def main(argv: Optional[Sequence[str]] = None,
         now: Optional[float] = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Quota window probe (stdlib only). Default mode exit codes: 0 = "
            "pause decision, 1 = continue, wait-for-reset, or status "
            "unknown. Parse "
            "pause_decision from the stdout JSON report, not from the exit "
            "code. With --fire-at the probe instead prices and fit-checks a "
            "proposed fire time: exit 0 = fire as planned (off-peak and "
            "fitting), 1 = status unknown or unusable window data (no "
            "deferral invented), 2 = peak with a fitting deferred slot "
            "(defer to the pricing window's end), 3 = unfit at the fire "
            "instant or at the deferred slot (defer past the containing "
            "window's reset); argparse usage errors keep their usual exit 2 "
            "and emit no JSON on stdout, so parse the fire-at verdict from "
            "the JSON and treat an empty report as status unknown; --fire-at "
            "never writes the guard flag. Resets beyond "
            "MAX_RESET_HORIZON_SECONDS ({} days) are clamped to that "
            "horizon at parse time (a clamped binding can still arm the flag "
            "at the clamped epoch); the flag writer additionally refuses any "
            "binding still beyond the horizon.".format(
                MAX_RESET_HORIZON_SECONDS // 86400
            )
        )
    )
    parser.add_argument("--runtime", help="canonical runtime identity (codex, zcode, or claude)")
    parser.add_argument("--usage-file", default=None,
                        help="claude runtime: path of a get_usage JSON file "
                             "(falls back to the CLAUDE_USAGE_JSON env var)")
    parser.add_argument("--minutes-before", type=int, default=DEFAULT_MINUTES_THRESHOLD)
    parser.add_argument("--max-percent", type=float, default=DEFAULT_PERCENT_THRESHOLD)
    parser.add_argument("--min-protocol-minutes", type=int, default=DEFAULT_PROTOCOL_MINUTES_THRESHOLD)
    parser.add_argument("--plan-cost", type=float, default=None)
    parser.add_argument("--report-only-plan-cost", type=float, default=None,
                        help="advisory report-only panel cost estimate in [0, 100]; "
                             "reported separately and never passed into pause evaluation")
    parser.add_argument("--write-flag")
    parser.add_argument("--config", default=str(DEFAULT_ZCODE_CONFIG))
    parser.add_argument("--url", default=ZCODE_QUOTA_URL)
    parser.add_argument("--plan")
    parser.add_argument("--fire-at")
    parser.add_argument("--need-minutes", type=int, default=None)
    parser.add_argument("--straddle-minutes", type=int, default=0)
    parser.add_argument("--peak-window", default="14:00-18:00")
    parser.add_argument("--peak-offset-hours", type=int, default=8)
    args = parser.parse_args(argv)
    # --fire-at mode early-dispatches before the pause-threshold validation
    # and the flag writer: it has its own exit contract and never writes the
    # guard flag. The injected ``now`` clock (review r1 F2) matters only on
    # this path; the default pause mode always reads the real clock.
    if args.fire_at is not None:
        return _fire_at_cli(parser, args, now=now)
    if args.min_protocol_minutes < 0:
        parser.error("--min-protocol-minutes must be >= 0")
    # Origin 10: both wait-window overrides bound at the cadence window.
    # An override above it can turn the reported wait into hours or days,
    # silently converting a recoverable pause into an effectively
    # unbounded lane stall; a wait-for-reset ride-through longer than one
    # cadence window is meaningless since the window itself resets.
    cadence_window_minutes = FIRE_AT_CADENCE_SECONDS // 60
    for override_flag, override_value in (
        ("--minutes-before", args.minutes_before),
        ("--min-protocol-minutes", args.min_protocol_minutes),
    ):
        if override_value > cadence_window_minutes:
            parser.error(
                "{} must be <= {} (the {}-minute cadence window); a "
                "ride-through longer than one cadence window is meaningless "
                "since the window itself resets".format(
                    override_flag,
                    cadence_window_minutes,
                    cadence_window_minutes,
                )
            )
    if args.plan_cost is not None and not (0 < args.plan_cost <= 100):
        parser.error("--plan-cost must be within (0, 100]")
    if args.report_only_plan_cost is not None and not (0 <= args.report_only_plan_cost <= 100):
        parser.error("--report-only-plan-cost must be within [0, 100]")
    try:
        runtime = detect_runtime(args.runtime)
    except Exception as exc:
        # Fail open: runtime detection itself must never escape as a traceback
        # (for example an embedded NUL byte in a --config path raises before
        # any filesystem check); degrade to an unknown JSON report.
        report = _unknown_report("none", ["runtime detection failed: {}".format(exc)],
                                 report_only_plan_cost_percent=args.report_only_plan_cost)
    else:
        if runtime is None:
            report = _unknown_report(
                "none",
                ["runtime is unsupported, ambiguous, or not detected; pass --runtime explicitly"],
                report_only_plan_cost_percent=args.report_only_plan_cost,
            )
        else:
            report = run_probe(runtime, config_path=args.config,
                               url=args.url,
                               minutes_threshold=args.minutes_before,
                               percent_threshold=args.max_percent,
                               protocol_minutes_threshold=args.min_protocol_minutes,
                               plan_cost_percent=args.plan_cost,
                               usage_file=args.usage_file,
                               report_only_plan_cost_percent=args.report_only_plan_cost)
    if args.write_flag:
        # r2 F10: the boolean is no longer discarded fire-and-forget. A
        # False return on a pause decision means the guard backstop was
        # NOT armed for a live window (lock unavailable, secondary binding,
        # or a horizon-clamped limit); the report must surface that so a
        # reader trusting the JSON never assumes an armed flag from a
        # pause-only exit code.
        armed = False
        try:
            armed = write_flag_if_paused(args.write_flag, report["runtime"], report["limits"],
                                         report["pause_decision"], plan=args.plan)
        except OSError as exc:
            # Fail-open: a failed flag write never masks the JSON report.
            report = dict(report)
            report["reasons"] = list(report["reasons"]) + ["flag write failed: {}".format(exc)]
        if report.get("pause_decision") == "pause" and not armed:
            report = dict(report)
            report["reasons"] = list(report["reasons"]) + ["guard flag not armed (lock unavailable or report-only binding)"]
            report["guard_armed"] = False
        elif report.get("pause_decision") == "pause":
            report = dict(report)
            report["guard_armed"] = True
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0 if report["pause_decision"] == "pause" else 1


if __name__ == "__main__":
    sys.exit(main())
