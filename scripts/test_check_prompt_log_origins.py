#!/usr/bin/env python3
"""Fixture suite for the prompt-log origin checker.

Every test drives the real script through subprocess against a fixture
log written into a temporary directory, never by importing the script's
helpers, so the CLI contract (report lines and exit codes) is the tested
surface. Fixtures mirror the tracked log's section shape: an entry-
template fence in the header, then one ``## <slug>`` section per entry
with its ``Origins:`` list. Origins are cited in the corpus style
(``docs/history/backlog/<name>.md``) while the fixture files sit beside
the fixture log, exercising the checker's basename resolution. Every
fixture git and checker subprocess runs under the shared sanitized
environment (``fixture_env``): inherited ``GIT_*`` variables stripped
and system/global git configuration disabled. The fixture-only
subprocess contract scopes to the origin, prune-audit, receipt-repair,
and collateral classes; ``TestPromptLogStandingRulesPreamble`` reads
committed repository log bytes directly (a conscious widening that
accepts red on checkouts without the preamble relocation).
"""

from __future__ import annotations

import io
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

import pytest

SCRIPT = Path(__file__).resolve().parent / "check_prompt_log_origins.py"
LOG_REL = "docs/history/backlog/PLAN-PROMPTS.md"
EXEC_LOG_REL = "docs/history/backlog/EXEC-PROMPTS.md"

# The fixture-owned empty HOME: with it the global git configuration
# resolves to nothing for every fixture subprocess (the OS reaps the
# session's temporary directory).
_FIXTURE_HOME = Path(tempfile.mkdtemp(prefix="prune-audit-fixture-home-"))


def fixture_env() -> dict[str, str]:
    """The shared sanitized environment passed to every fixture git and
    checker subprocess: inherited ``GIT_*`` variables are stripped,
    system and global git configuration are disabled
    (``GIT_CONFIG_NOSYSTEM`` plus the fixture-owned empty ``HOME``, with
    ``XDG_CONFIG_HOME`` dropped so the XDG config path also resolves
    inside it), and only the required fixture values are added, so a
    hostile inherited environment can never redirect a fixture write."""
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("GIT_")
    }
    env.pop("XDG_CONFIG_HOME", None)
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["HOME"] = str(_FIXTURE_HOME)
    return env

TEMPLATE_FENCE = """\
Entry template (one section per entry):

```
## <short-slug>

Added: <date and provenance>

Origins:
- docs/history/backlog/<origin>.md

Urgency: <judgment>

Prompt: <full ready-to-dispatch authoring prompt payload>

Rejected alternatives:
- <one line per rejected alternative, with the reason>
```
"""


def write_origin(tmp_path: Path, name: str, status_line: str | None) -> None:
    """A fixture origin file beside the fixture log; the status line is
    the file's first ``Status:`` line verbatim when given."""
    text = "# fixture origin\n"
    if status_line is not None:
        text += f"\n{status_line}\n"
    (tmp_path / name).write_text(text, encoding="utf-8")


def log_text(sections: list[str]) -> str:
    """The fixture log's full text: header, entry-template fence, then
    the sections verbatim."""
    return "Tracked rolling log fixture.\n\n" + TEMPLATE_FENCE + "\n".join(sections)


def log_text_with_ledger(sections: list[str], receipts: list[str]) -> str:
    """The fixture log's full text with a receipt ledger block in the
    header, mirroring the tracked log's shape (receipt lines before the
    entry-template fence)."""
    header = "".join(f"{line}\n" for line in receipts)
    return (
        "Tracked rolling log fixture.\n\n"
        + header
        + "\n"
        + TEMPLATE_FENCE
        + "\n".join(sections)
    )


def write_log(tmp_path: Path, sections: list[str]) -> Path:
    log = tmp_path / "PLAN-PROMPTS.md"
    log.write_text(log_text(sections), encoding="utf-8")
    return log


def entry(slug: str, origins: list[str], frozen_line: str | None = None) -> str:
    lines = [f"## {slug}", ""]
    if frozen_line is not None:
        lines += [frozen_line, ""]
    lines += [
        "Added: fixture provenance",
        "",
        "Origins:",
    ]
    lines += [f"- docs/history/backlog/{name}" for name in origins]
    lines += [
        "",
        "Urgency: fixture",
        "",
        "Prompt: fixture payload",
        "",
        "Rejected alternatives:",
        "- none",
        "",
    ]
    return "\n".join(lines)


def run_checker(log: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(log)],
        capture_output=True,
        text=True,
        timeout=60,
        env=fixture_env(),
    )


def test_prompt_log_origins_flags_done_origin(tmp_path):
    write_origin(tmp_path, "2026-10-01-done-origin.md", "Status: done")
    log = write_log(tmp_path, [entry("solo-entry", ["2026-10-01-done-origin.md"])])
    proc = run_checker(log)
    assert proc.returncode == 1, proc.stdout + proc.stderr
    assert "SERVED: solo-entry -> 2026-10-01-done-origin.md [done]" in proc.stdout
    assert "STALE: solo-entry" in proc.stdout
    assert "LIVE" not in proc.stdout


def test_prompt_log_origins_flags_covered_origin(tmp_path):
    write_origin(
        tmp_path,
        "2026-10-01-covered-origin.md",
        "- **Status:** covered (docs/history/plans/fixture-plan.md)",
    )
    log = write_log(
        tmp_path, [entry("solo-entry", ["2026-10-01-covered-origin.md"])]
    )
    proc = run_checker(log)
    assert proc.returncode == 1, proc.stdout + proc.stderr
    assert (
        "SERVED: solo-entry -> 2026-10-01-covered-origin.md "
        "[covered (docs/history/plans/fixture-plan.md)]"
    ) in proc.stdout
    assert "STALE: solo-entry" in proc.stdout


def test_prompt_log_origins_flags_missing_origin(tmp_path):
    log = write_log(tmp_path, [entry("solo-entry", ["2026-10-01-nowhere.md"])])
    proc = run_checker(log)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "LIVE: solo-entry -> 2026-10-01-nowhere.md" in proc.stdout
    assert "SERVED" not in proc.stdout
    assert "STALE" not in proc.stdout


def test_prompt_log_origins_skips_template_block(tmp_path):
    write_origin(tmp_path, "2026-10-01-live-origin.md", "Status: open")
    log = write_log(tmp_path, [entry("real-entry", ["2026-10-01-live-origin.md"])])
    proc = run_checker(log)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    # The fenced template placeholders never parse as an entry.
    assert "<short-slug>" not in proc.stdout
    assert "<origin>.md" not in proc.stdout
    assert "LIVE: real-entry -> 2026-10-01-live-origin.md" in proc.stdout


def test_prompt_log_origins_clean_log_exits_zero(tmp_path):
    write_origin(tmp_path, "2026-10-01-live-origin.md", "Status: open")
    log = write_log(
        tmp_path,
        [
            entry("first-entry", ["2026-10-01-live-origin.md"]),
            entry("second-entry", ["2026-10-01-other-live.md"]),
        ],
    )
    write_origin(tmp_path, "2026-10-01-other-live.md", "Status: in review")
    proc = run_checker(log)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "STALE" not in proc.stdout
    assert "LIVE: first-entry -> 2026-10-01-live-origin.md" in proc.stdout
    assert "LIVE: second-entry -> 2026-10-01-other-live.md" in proc.stdout


def test_prompt_log_origins_pending_token_served(tmp_path):
    # The covered-pending-execution token joins the served class (plan
    # docs/history/plans/2026-11-04-execution-lane-authored-plans-misread-
    # as-landed.md Task 3): an all-pending entry goes stale at the authoring
    # flip and owes its prune; the execution flip is staleness-preserving.
    write_origin(tmp_path, "2026-10-01-pending-origin.md",
                 "Status: covered-pending-execution"
                 " (docs/history/plans/2026-01-01-p.md)")
    log = write_log(tmp_path, [
        entry("pending-entry", ["2026-10-01-pending-origin.md"]),
    ])
    proc = run_checker(log)
    assert proc.returncode == 1, proc.stdout + proc.stderr
    assert "STALE" in proc.stdout


def test_prompt_log_origins_frozen_entry_still_checked(tmp_path):
    write_origin(tmp_path, "2026-10-01-served-origin.md", "Status: done")
    log = write_log(
        tmp_path,
        [
            entry(
                "frozen-entry",
                ["2026-10-01-served-origin.md"],
                frozen_line=(
                    "- Frozen: fixture witness, 2026-10-01, authoring claim fixture"
                ),
            )
        ],
    )
    proc = run_checker(log)
    # A frozen entry whose origins are all served is exactly the wedge:
    # the freeze rule itself already orders its prune.
    assert proc.returncode == 1, proc.stdout + proc.stderr
    assert "STALE: frozen-entry" in proc.stdout


def test_prompt_log_origins_mixed_entry_stays(tmp_path):
    write_origin(tmp_path, "2026-10-01-done-origin.md", "Status: done")
    archive = tmp_path / "completed"
    archive.mkdir()
    (archive / "2026-10-01-archived-origin.md").write_text(
        "# fixture origin moved to the archive\n", encoding="utf-8"
    )
    write_origin(tmp_path, "2026-10-01-live-origin.md", "Status: open")
    log = write_log(
        tmp_path,
        [
            entry(
                "mixed-entry",
                [
                    "2026-10-01-done-origin.md",
                    "2026-10-01-archived-origin.md",
                    "2026-10-01-live-origin.md",
                ],
            )
        ],
    )
    proc = run_checker(log)
    # A mixed entry is dispatchable and stays: exit 0, no STALE verdict.
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "SERVED: mixed-entry -> 2026-10-01-done-origin.md [done]" in proc.stdout
    assert (
        "SERVED: mixed-entry -> 2026-10-01-archived-origin.md "
        "[completed/2026-10-01-archived-origin.md]"
    ) in proc.stdout
    assert "LIVE: mixed-entry -> 2026-10-01-live-origin.md" in proc.stdout
    assert "STALE" not in proc.stdout


def test_prompt_log_origins_deferred_only_entry_stays_open(tmp_path):
    deferred_dir = tmp_path / "deferred"
    deferred_dir.mkdir()
    (deferred_dir / "2026-10-01-deferred-origin.md").write_text(
        "# fixture origin moved to the deferred archive\n", encoding="utf-8"
    )
    log = write_log(
        tmp_path, [entry("deferred-entry", ["2026-10-01-deferred-origin.md"])]
    )
    proc = run_checker(log)
    # A deferral is still-actionable work: the entry stays open, its only
    # origin prints as its own DEFERRED line class, never SERVED, and the
    # all-served staleness predicate never fires on it.
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert (
        "DEFERRED: deferred-entry -> 2026-10-01-deferred-origin.md "
        "[deferred/2026-10-01-deferred-origin.md (still actionable:"
        " deferred is neither completed nor rejected)]"
    ) in proc.stdout
    assert "still actionable" in proc.stdout
    assert "SERVED" not in proc.stdout
    assert "STALE" not in proc.stdout


def test_prompt_log_origins_mixed_deferred_and_live_stays_open(tmp_path):
    deferred_dir = tmp_path / "deferred"
    deferred_dir.mkdir()
    (deferred_dir / "2026-10-01-deferred-origin.md").write_text(
        "# fixture origin moved to the deferred archive\n", encoding="utf-8"
    )
    write_origin(tmp_path, "2026-10-01-live-origin.md", "Status: open")
    log = write_log(
        tmp_path,
        [
            entry(
                "mixed-deferred",
                [
                    "2026-10-01-deferred-origin.md",
                    "2026-10-01-live-origin.md",
                ],
            )
        ],
    )
    proc = run_checker(log)
    # An entry split between a deferred and a live origin carries
    # unlanded work on both counts: it stays open with both lines.
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert (
        "DEFERRED: mixed-deferred -> 2026-10-01-deferred-origin.md "
        "[deferred/2026-10-01-deferred-origin.md (still actionable:"
        " deferred is neither completed nor rejected)]"
    ) in proc.stdout
    assert "LIVE: mixed-deferred -> 2026-10-01-live-origin.md" in proc.stdout
    assert "STALE" not in proc.stdout


def test_prompt_log_origins_completed_hit_wins_over_deferred_twin(tmp_path):
    archive = tmp_path / "completed"
    archive.mkdir()
    (archive / "2026-10-01-twin-state-origin.md").write_text(
        "# fixture origin completed\n", encoding="utf-8"
    )
    deferred_dir = tmp_path / "deferred"
    deferred_dir.mkdir()
    (deferred_dir / "2026-10-01-twin-state-origin.md").write_text(
        "# fixture origin deferred twin\n", encoding="utf-8"
    )
    log = write_log(
        tmp_path, [entry("twin-entry", ["2026-10-01-twin-state-origin.md"])]
    )
    proc = run_checker(log)
    # The same basename present in both archive states classifies served
    # via the completed hit: the served pair keeps its precedence over the
    # deferred lookup (sorted first-match determinism included).
    assert proc.returncode == 1, proc.stdout + proc.stderr
    assert (
        "SERVED: twin-entry -> 2026-10-01-twin-state-origin.md "
        "[completed/2026-10-01-twin-state-origin.md]"
    ) in proc.stdout
    assert "DEFERRED" not in proc.stdout
    assert "STALE: twin-entry" in proc.stdout


class TestDeletedOriginServedClass:
    """The check_log layer's deleted-origin served class: an origin the
    shared classifier reads live (no top-level, status, archive, or
    deferred hit) is served when its resolved backlog-relative path is
    absent from the HEAD tree and a HEAD-reachable commit deleted it.

    Every fixture drives the real script through subprocess from the
    suite's own cwd against a scratch git repository reusing the
    committed-deletion-capable helper shape (per-commit identity
    plumbing, two commits: the origin rows, then their deletion), so
    the checker must resolve the repository from the log path, never
    from the caller's cwd. Every fixture git and checker subprocess
    runs under the shared sanitized environment (``fixture_env``).
    """

    def git(self, repo: Path, *args: str) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, f"git {args}: {proc.stderr}"
        return proc.stdout

    def write(self, repo: Path, rel: str, text: str) -> None:
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, repo: Path, message: str) -> str:
        self.git(repo, "add", "-A")
        self.git(
            repo,
            "-c",
            "user.name=Deleted Origin Fixture",
            "-c",
            "user.email=deleted-origin-fixture@example.test",
            "commit",
            "-m",
            message,
        )
        return self.git(repo, "rev-parse", "HEAD").strip()

    def seed_rows(
        self, repo: Path, sections: list[str], origins: dict[str, str]
    ) -> str:
        """Init the scratch repo, write the origin rows and the log,
        commit; returns the seed commit. Commit one of the two-commit
        deletion shape (the origin rows, then their deletion)."""
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        for name, text in origins.items():
            self.write(repo, f"docs/history/backlog/{name}", text)
        self.write(repo, LOG_REL, log_text(sections))
        return self.commit(repo, "seed the log and origin rows")

    def run_checker_env(
        self, log: Path, env: dict[str, str]
    ) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(log)],
            capture_output=True,
            text=True,
            timeout=60,
            env=env,
        )

    def test_deleted_origin_served_with_deletion_commit(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-deleted-served-origin.md"
        self.seed_rows(
            repo,
            # The citation names a differing directory: only the
            # resolved-path derivation (the backlog directory joined
            # with the basename) can find the deletion commit.
            [entry("deleted-served-entry", [f"another/place/{name}"])],
            {name: "# fixture origin\n\n- **Status:** open\n"},
        )
        (repo / f"docs/history/backlog/{name}").unlink()
        del_commit = self.commit(repo, "delete the covered row (delete-not-stub)")
        proc = run_checker(repo / LOG_REL)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"SERVED: deleted-served-entry -> {name} [deleted in {del_commit}]"
            in proc.stdout
        )
        assert "STALE: deleted-served-entry" in proc.stdout
        assert "LIVE" not in proc.stdout

    def test_never_existed_origin_stays_live(self, tmp_path):
        repo = tmp_path
        self.seed_rows(
            repo,
            [entry("ghost-entry", ["2026-10-01-never-was.md"])],
            # The cited origin is never written, so it has no history
            # and no deletion commit can exist for it.
            {},
        )
        proc = run_checker(repo / LOG_REL)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "LIVE: ghost-entry -> 2026-10-01-never-was.md" in proc.stdout
        assert "SERVED" not in proc.stdout
        assert "STALE" not in proc.stdout
        # No lookup failed, so neither the stdout summary nor the
        # stderr diagnostic may appear.
        assert "deletion-lookup" not in proc.stdout
        assert "deletion-lookup" not in proc.stderr

    def test_same_basename_unrelated_directory_deletion_stays_live(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-crossdir-origin.md"
        self.seed_rows(
            repo,
            # A deletion of a same-basename path in an unrelated
            # directory must never serve the backlog origin: only the
            # resolved backlog-relative pathspec may match.
            [entry("crossdir-entry", [name])],
            {name: "# fixture origin\n\n- **Status:** open\n"},
        )
        (repo / f"docs/history/plans/{name}").parent.mkdir(parents=True)
        (repo / f"docs/history/plans/{name}").write_text("# unrelated twin\n", encoding="utf-8")
        self.commit(repo, "add an unrelated same-basename file")
        (repo / f"docs/history/plans/{name}").unlink()
        self.commit(repo, "delete the unrelated same-basename file")
        proc = run_checker(repo / LOG_REL)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert f"LIVE: crossdir-entry -> {name}" in proc.stdout
        assert "[deleted in" not in proc.stdout

    def test_deleted_then_readded_at_head_stays_live(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-readded-origin.md"
        self.seed_rows(
            repo,
            [entry("readded-entry", [name])],
            {name: "# fixture origin\n\n- **Status:** open\n"},
        )
        (repo / f"docs/history/backlog/{name}").unlink()
        self.commit(repo, "delete the covered row")
        # HEAD-tree absence gate: the path exists at HEAD again, so
        # the deletion commit witnesses history, not the current
        # served state, and the origin stays live.
        (repo / f"docs/history/backlog/{name}").write_text("# re-added row\n\n- **Status:** open\n", encoding="utf-8")
        self.commit(repo, "re-add the row at a new path state")
        proc = run_checker(repo / LOG_REL)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert f"LIVE: readded-entry -> {name}" in proc.stdout
        assert "[deleted in" not in proc.stdout

    def test_working_tree_readd_after_head_deletion_reads_served(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-dirty-readd-origin.md"
        self.seed_rows(
            repo,
            [entry("dirty-readd-entry", [name])],
            {name: "# fixture origin\n\n- **Status:** open\n"},
        )
        (repo / f"docs/history/backlog/{name}").unlink()
        del_commit = self.commit(repo, "delete the covered row")
        # HEAD is authoritative for the deletion class: an uncommitted
        # working-tree re-add is dirt until committed, so the origin
        # still reads served.
        (repo / f"docs/history/backlog/{name}").write_text(
            "# fixture origin\n\n- **Status:** open\n", encoding="utf-8"
        )
        proc = run_checker(repo / LOG_REL)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"SERVED: dirty-readd-entry -> {name} [deleted in {del_commit}]"
            in proc.stdout
        )

    def test_literal_pathspec_ignores_glob_matching_decoy(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-glob*origin.md"
        decoy = "2026-10-01-globXorigin.md"
        self.seed_rows(
            repo,
            [entry("glob-entry", [name])],
            {
                name: "# fixture origin\n\n- **Status:** open\n",
                decoy: "# decoy\n\n- **Status:** open\n",
            },
        )
        (repo / f"docs/history/backlog/{name}").unlink()
        real_commit = self.commit(repo, "delete the real row")
        (repo / f"docs/history/backlog/{decoy}").unlink()
        self.commit(repo, "delete the glob-matching decoy later")
        # Without :(literal) the bare pathspec glob-matches the decoy
        # and the most recent deletion (the decoy's) is named instead.
        proc = run_checker(repo / LOG_REL)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"SERVED: glob-entry -> {name} [deleted in {real_commit}]"
            in proc.stdout
        )

    def test_deletion_lookup_decode_error_stays_live(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-decode-origin.md"
        self.seed_rows(
            repo,
            [entry("decode-entry", [name])],
            {name: "# fixture\n\n- **Status:** open\n"},
        )
        (repo / f"docs/history/backlog/{name}").unlink()
        self.commit(repo, "delete the row so the deletion lookup runs")
        real_git = shutil.which("git")
        assert real_git, "a real git binary is required to build the shim"
        shim_dir = tmp_path / "git-shim-decode"
        shim_dir.mkdir()
        shim = shim_dir / "git"
        # The shim delegates root resolution, reports the path absent
        # from HEAD, and answers the deletion walk with a raw non-UTF-8
        # byte so the text-mode decode raises inside the arm.
        shim.write_text(
            "#!/bin/sh\n"
            f'if [ "$1" = "rev-parse" ]; then exec {shlex.quote(real_git)} "$@"; fi\n'
            'if [ "$1" = "cat-file" ]; then exit 1; fi\n'
            "printf '\\377\\n'\n"
            "exit 0\n",
            encoding="utf-8",
        )
        shim.chmod(0o755)
        shimmed = fixture_env()
        shimmed["PATH"] = f"{shim_dir}{os.pathsep}{shimmed.get('PATH', os.defpath)}"
        proc = self.run_checker_env(repo / LOG_REL, shimmed)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert f"LIVE: decode-entry -> {name}" in proc.stdout
        assert "deletion-lookup failures: 1" in proc.stdout
        assert "Traceback" not in proc.stderr
        stderr_lines = [line for line in proc.stderr.splitlines() if line.strip()]
        assert len(stderr_lines) == 1, proc.stderr
        assert stderr_lines[0].startswith("deletion-lookup:")
        assert "decode-error" in stderr_lines[0]

    def test_deletion_lookup_decode_error_at_presence_gate_stays_live(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-decode-gate-origin.md"
        self.seed_rows(
            repo,
            [entry("decode-gate-entry", [name])],
            {name: "# fixture\n\n- **Status:** open\n"},
        )
        (repo / f"docs/history/backlog/{name}").unlink()
        self.commit(repo, "delete the row so the presence gate runs")
        real_git = shutil.which("git")
        assert real_git, "a real git binary is required to build the shim"
        shim_dir = tmp_path / "git-shim-decode-gate"
        shim_dir.mkdir()
        shim = shim_dir / "git"
        # The shim delegates root resolution and answers the HEAD-tree
        # presence probe (the arm's first site) with a raw non-UTF-8
        # byte; the deletion walk must never be reached.
        shim.write_text(
            "#!/bin/sh\n"
            f'if [ "$1" = "rev-parse" ]; then exec {shlex.quote(real_git)} "$@"; fi\n'
            'if [ "$1" = "cat-file" ]; then printf \'\\377\\n\'; exit 0; fi\n'
            'echo "deletion walk reached" >&2\n'
            "exit 1\n",
            encoding="utf-8",
        )
        shim.chmod(0o755)
        shimmed = fixture_env()
        shimmed["PATH"] = f"{shim_dir}{os.pathsep}{shimmed.get('PATH', os.defpath)}"
        proc = self.run_checker_env(repo / LOG_REL, shimmed)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert f"LIVE: decode-gate-entry -> {name}" in proc.stdout
        assert "deletion-lookup failures: 1" in proc.stdout
        assert "deletion walk reached" not in proc.stderr
        stderr_lines = [line for line in proc.stderr.splitlines() if line.strip()]
        assert len(stderr_lines) == 1, proc.stderr
        assert stderr_lines[0].startswith("deletion-lookup:")
        assert "decode-error" in stderr_lines[0]

    def test_deletion_lookup_embedded_nul_stays_live(self, tmp_path):
        repo = tmp_path
        # An origin token carrying a NUL byte is a corrupt log, not a
        # file that can exist; the arm's git argv refuses it at the
        # process layer and the lookup degrades to live.
        name = "2026-10-01-nul\x00origin.md"
        self.seed_rows(repo, [entry("nul-entry", [name])], {})
        proc = run_checker(repo / LOG_REL)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "Traceback" not in proc.stderr
        assert "LIVE: nul-entry -> " in proc.stdout
        assert "deletion-lookup failures: 1" in proc.stdout
        stderr_lines = [line for line in proc.stderr.splitlines() if line.strip()]
        assert len(stderr_lines) == 1, proc.stderr
        assert stderr_lines[0].startswith("deletion-lookup:")
        assert "invalid-argument" in stderr_lines[0]

    def test_mixed_deleted_and_open_entry_stays(self, tmp_path):
        repo = tmp_path
        del_name = "2026-10-01-mx-deleted.md"
        live_name = "2026-10-01-mx-open.md"
        self.seed_rows(
            repo,
            [
                entry(
                    "mixed-deleted-entry",
                    [f"docs/history/backlog/{del_name}", f"docs/history/backlog/{live_name}"],
                )
            ],
            {
                del_name: "# fixture\n\n- **Status:** open\n",
                live_name: "# fixture\n\n- **Status:** open\n",
            },
        )
        (repo / f"docs/history/backlog/{del_name}").unlink()
        del_commit = self.commit(repo, "delete the covered row of the pair")
        proc = run_checker(repo / LOG_REL)
        # A mixed entry still carries unlanded work: exit 0, no STALE.
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert proc.stdout.count("SERVED:") == 1, proc.stdout
        assert (
            f"SERVED: mixed-deleted-entry -> {del_name} [deleted in {del_commit}]"
            in proc.stdout
        )
        assert proc.stdout.count("LIVE:") == 1, proc.stdout
        assert f"LIVE: mixed-deleted-entry -> {live_name}" in proc.stdout
        assert "STALE" not in proc.stdout

    def test_deferred_hit_wins_over_top_level_deletion(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-deferred-deleted.md"
        self.seed_rows(
            repo,
            [entry("deferred-deleted-entry", [name])],
            {name: "# fixture\n\n- **Status:** open\n"},
        )
        # One commit parks the basename in deferred/ and deletes the
        # top-level copy: the deferred class must keep its never-serves
        # precedence, so the deletion arm is never consulted.
        self.write(repo, f"docs/history/backlog/deferred/{name}", "# fixture deferred\n")
        (repo / f"docs/history/backlog/{name}").unlink()
        self.commit(repo, "defer the row and delete its top-level copy")
        proc = run_checker(repo / LOG_REL)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"DEFERRED: deferred-deleted-entry -> {name} "
            f"[deferred/{name} (still actionable: deferred is neither"
            " completed nor rejected)]"
        ) in proc.stdout
        assert "SERVED" not in proc.stdout
        assert "STALE" not in proc.stdout

    def test_archive_hit_wins_over_top_level_deletion(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-archive-deleted.md"
        self.seed_rows(
            repo,
            [entry("archive-deleted-entry", [name])],
            {name: "# fixture\n\nStatus: covered\n"},
        )
        self.write(
            repo, f"docs/history/backlog/completed/{name}", "# fixture archived\n"
        )
        (repo / f"docs/history/backlog/{name}").unlink()
        self.commit(repo, "archive the covered row and delete the top-level copy")
        proc = run_checker(repo / LOG_REL)
        # The archive hit keeps the resolved archive path as the detail;
        # the deletion arm is never consulted for a served origin.
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"SERVED: archive-deleted-entry -> {name} [completed/{name}]"
            in proc.stdout
        )
        assert "[deleted in" not in proc.stdout
        assert "STALE: archive-deleted-entry" in proc.stdout

    def test_deletion_lookup_git_failure_stays_live(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-shim-origin.md"
        resolved_rel = f"docs/history/backlog/{name}"
        self.seed_rows(
            repo,
            # The twin entry cites the same basename: the memoized
            # lookup must count the shared failing path once.
            [entry("shim-entry", [name]), entry("shim-twin", [name])],
            {name: "# fixture\n\n- **Status:** open\n"},
        )
        (repo / f"docs/history/backlog/{name}").unlink()
        self.commit(repo, "delete the row so the deletion lookup runs")
        # Leg one (nonzero exit): the PATH shim delegates the
        # repository-root resolution to the real git and fails every
        # other call, so the HEAD-tree gate reads absent and the
        # deletion lookup exits nonzero.
        real_git = shutil.which("git")
        assert real_git, "a real git binary is required to build the shim"
        shim_dir = tmp_path / "git-shim"
        shim_dir.mkdir()
        shim = shim_dir / "git"
        shim.write_text(
            "#!/bin/sh\n"
            f'if [ "$1" = "rev-parse" ]; then exec {shlex.quote(real_git)} "$@"; fi\n'
            "exit 1\n",
            encoding="utf-8",
        )
        shim.chmod(0o755)
        shimmed = fixture_env()
        shimmed["PATH"] = f"{shim_dir}{os.pathsep}{shimmed.get('PATH', os.defpath)}"
        proc = self.run_checker_env(repo / LOG_REL, shimmed)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert f"LIVE: shim-entry -> {name}" in proc.stdout
        assert f"LIVE: shim-twin -> {name}" in proc.stdout
        assert "deletion-lookup failures: 1" in proc.stdout
        assert "Traceback" not in proc.stderr
        stderr_lines = [line for line in proc.stderr.splitlines() if line.strip()]
        assert len(stderr_lines) == 1, proc.stderr
        assert stderr_lines[0].startswith("deletion-lookup:")
        assert resolved_rel in stderr_lines[0]
        assert "nonzero-exit" in stderr_lines[0]
        # Leg two (missing binary): PATH stripped of git must land in
        # the same exception arm, with the same live verdict and the
        # one-line diagnostic naming the origin path.
        stripped = fixture_env()
        stripped["PATH"] = str(_FIXTURE_HOME)
        bare = self.run_checker_env(repo / LOG_REL, stripped)
        assert bare.returncode == 0, bare.stdout + bare.stderr
        assert f"LIVE: shim-entry -> {name}" in bare.stdout
        assert "deletion-lookup failures: 1" in bare.stdout
        assert "Traceback" not in bare.stderr
        bare_lines = [line for line in bare.stderr.splitlines() if line.strip()]
        assert len(bare_lines) == 1, bare.stderr
        assert bare_lines[0].startswith("deletion-lookup:")
        assert name in bare_lines[0]
        assert "git-missing" in bare_lines[0]


class TestPromptLogPruneAudit:
    """The ``--prune-audit --base <ref>`` mode: every removal from the
    prompt log in base..HEAD is classified against its plan-file witness
    at the removal commit's tree.

    Each test drives the real script through subprocess against a scratch
    git repository (identity plumbed explicitly per commit) while the
    checker subprocess itself runs from the suite's own cwd, so the
    mode's run-from-anywhere promise is exercised: the audit must resolve
    the repository from the log path, never from the caller's working
    directory. The venv pytest runner is the canonical invocation; bare
    ``python3`` on this file executes nothing (no runner below). Every
    fixture git and checker subprocess runs under one shared sanitized
    environment (``fixture_env``): inherited ``GIT_*`` variables
    stripped, system and global git configuration disabled, and only
    the required fixture values added.
    """

    def git(self, repo: Path, *args: str) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, f"git {args}: {proc.stderr}"
        return proc.stdout

    def write(self, repo: Path, rel: str, text: str) -> None:
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, repo: Path, message: str) -> str:
        self.git(repo, "add", "-A")
        self.git(
            repo,
            "-c",
            "user.name=Prune Audit Fixture",
            "-c",
            "user.email=prune-audit-fixture@example.test",
            "commit",
            "-m",
            message,
        )
        return self.git(repo, "rev-parse", "HEAD").strip()

    def init_repo_with_log(
        self, repo: Path, sections: list[str], message: str
    ) -> str:
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        self.write(repo, LOG_REL, log_text(sections))
        return self.commit(repo, message)

    def audit(
        self, log_path: Path, base: str, head: str | None = None
    ) -> subprocess.CompletedProcess:
        args = [sys.executable, str(SCRIPT), "--prune-audit", "--base", base]
        if head is not None:
            args += ["--head", head]
        args.append(str(log_path))
        return subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )

    def final_line(self, proc: subprocess.CompletedProcess) -> str:
        lines = proc.stdout.strip().splitlines()
        assert lines, proc.stdout + proc.stderr
        return lines[-1]

    def test_non_utf8_log_blob_in_range_is_tool_error(self, tmp_path):
        repo = tmp_path
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        log = repo / LOG_REL
        log.parent.mkdir(parents=True, exist_ok=True)
        # A latin-1 byte in the log blob: the audit's text-mode git
        # reads must surface the mode's tool-error contract, never a
        # traceback.
        log.write_bytes(
            log_text([entry("latin-entry", ["2026-10-01-latin-origin.md"])]).encode("utf-8")
            + b"\n<!-- caf\xe9 -->\n"
        )
        base = self.commit(repo, "seed the log with a non-UTF-8 byte")
        log.write_bytes(log.read_bytes() + b"\n")
        self.commit(repo, "touch the log inside the range")
        proc = self.audit(log, base)
        assert proc.returncode == 3, proc.stdout + proc.stderr
        assert "Traceback" not in proc.stderr
        assert proc.stdout.rstrip().splitlines()[-1] == "OUTCOME: tool_error", proc.stdout

    def test_witnessed_bulk_removal_is_flagged(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [
                entry("self-own", ["2026-10-01-self-origin.md"]),
                entry("live-entry", ["2026-10-01-live-origin.md"]),
            ],
            "seed the log with two entries",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The re-derived 3032e750 shape: one commit removes both entries
        # while landing a plan file whose basename witnesses self-own only.
        witness_name = "2026-10-05-self-own.md"
        self.write(repo, f"docs/history/plans/{witness_name}", "# fixture plan\n")
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune both entries, land the self-own plan")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: self-own -> docs/history/plans/{witness_name}" in proc.stdout
        )
        assert (
            "REMOVED-WITHOUT-WITNESS: live-entry"
            f" (commit {short} prune both entries, land the self-own plan)"
            in proc.stdout
        )
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_clean_self_prune_passes(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("solo-prune", ["2026-10-01-solo-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The re-derived e81381d6 shape: the plan file lands in the same
        # commit that deletes the entry.
        witness_name = "2026-10-05-solo-prune.md"
        self.write(repo, f"docs/history/plans/{witness_name}", "# fixture plan\n")
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "land the solo-prune plan and prune its entry")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: solo-prune -> docs/history/plans/{witness_name}"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_archived_twin_witness_passes(self, tmp_path):
        repo = tmp_path
        witness_name = "2026-10-05-twin-prune.md"
        self.init_repo_with_log(
            repo, [entry("twin-prune", ["2026-10-01-twin-origin.md"])], "seed the log"
        )
        self.write(repo, f"docs/history/plans/{witness_name}", "# fixture plan\n")
        self.commit(repo, "land the twin-prune plan at the plans root")
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The execution-landing rider shape: the archive move and the entry
        # deletion land as riders of the same commit, so the removal
        # commit's tree carries the plan only under completed/.
        (repo / "docs/history/plans/completed").mkdir()
        self.git(
            repo,
            "mv",
            f"docs/history/plans/{witness_name}",
            f"docs/history/plans/completed/{witness_name}",
        )
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "execute twin-prune: archive the plan, prune its entry")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            "PRUNE-OK: twin-prune -> "
            f"docs/history/plans/completed/{witness_name}" in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_directory_charter_witness_passes_and_fails_closed(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [
                entry("dir-prune", ["2026-10-01-dir-origin.md"]),
                entry("twin-dir", ["2026-10-01-twin-origin.md"]),
                entry("flagged-entry", ["2026-10-01-flagged-origin.md"]),
            ],
            "seed the log with three entries",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # Removal one (the plan-directory-shape plan, Task 4): the landed
        # plan is a directory; the charter path
        # docs/history/plans/<slug>/PLAN.md witnesses at the plans-root
        # depth (5 path parts, keyed on the slug directory name).
        self.write(
            repo,
            "docs/history/plans/2026-10-05-dir-prune/PLAN.md",
            "# fixture charter\n",
        )
        self.write(
            repo,
            LOG_REL,
            log_text(
                [
                    entry("twin-dir", ["2026-10-01-twin-origin.md"]),
                    entry("flagged-entry", ["2026-10-01-flagged-origin.md"]),
                ]
            ),
        )
        self.commit(repo, "land the dir-prune directory plan, prune its entry")
        # Removal two: the completed/ archive twin is a directory; the
        # charter witnesses one part deeper (6 path parts).
        self.write(
            repo,
            "docs/history/plans/completed/2026-10-05-twin-dir/PLAN.md",
            "# fixture charter\n",
        )
        self.write(
            repo,
            LOG_REL,
            log_text([entry("flagged-entry", ["2026-10-01-flagged-origin.md"])]),
        )
        self.commit(repo, "archive the twin-dir directory plan, prune its entry")
        # Removal three: neither the file form nor the charter form at the
        # plans root -> the audit still fails closed.
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune flagged-entry without any witness")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            "PRUNE-OK: dir-prune -> docs/history/plans/2026-10-05-dir-prune/PLAN.md"
            in proc.stdout
        )
        assert (
            "PRUNE-OK: twin-dir -> docs/history/plans/completed/2026-10-05-twin-dir/PLAN.md"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS: flagged-entry" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_superseding_merge_is_reported_not_flagged(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [
                entry("merge-left", ["2026-10-01-left-origin.md"]),
                entry("merge-right", ["2026-10-01-right-origin.md"]),
            ],
            "seed the log with two entries",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The re-derived 94e38903 shape: two removals and one grouped
        # addition in the same edit, no plan file involved.
        self.write(
            repo,
            LOG_REL,
            log_text(
                [
                    entry(
                        "merge-grouped",
                        [
                            "2026-10-01-left-origin.md",
                            "2026-10-01-right-origin.md",
                        ],
                    )
                ]
            ),
        )
        head = self.commit(repo, "merge the two dispatch entries into one")
        short = self.git(repo, "rev-parse", "--short", head).strip()
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert f"SUPERSEDED-IN-COMMIT: merge-left (commit {short})" in proc.stdout
        assert f"SUPERSEDED-IN-COMMIT: merge-right (commit {short})" in proc.stdout
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_segment_match_rejects_substring_slug(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [
                entry("gap", ["2026-10-01-gap-origin.md"]),
                entry("segment-ok", ["2026-10-01-segment-origin.md"]),
            ],
            "seed the log with two entries",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # Removal one: the only same-tree candidate embeds the slug inside
        # a longer hyphen-bounded segment (livenessgap), so no segment of
        # the basename equals the slug.
        self.write(
            repo, "docs/history/plans/2026-10-04-livenessgap.md", "# fixture plan\n"
        )
        self.write(
            repo, LOG_REL, log_text([entry("segment-ok", ["2026-10-01-segment-origin.md"])])
        )
        self.commit(repo, "prune gap against a substring-only plan file")
        # Removal two: a true segment match passes.
        self.write(
            repo, "docs/history/plans/2026-10-05-segment-ok.md", "# fixture plan\n"
        )
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune segment-ok against a true segment match")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: gap (commit" in proc.stdout
        assert (
            "PRUNE-OK: segment-ok -> docs/history/plans/2026-10-05-segment-ok.md"
            in proc.stdout
        )
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_slug_longer_than_basename_never_matches(self, tmp_path):
        repo = tmp_path
        slug = "authoring-round-liveness-gap-extra"
        self.init_repo_with_log(
            repo, [entry(slug, ["2026-10-01-extra-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The origin-named-entry vs shorter-plan-file-name direction: the
        # slug's segment run (five) is longer than every basename's
        # segment run (four), so no window can match.
        self.write(repo, "docs/history/plans/2026-10-04-gap.md", "# fixture plan\n")
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune the long-slug entry against a shorter plan file")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"REMOVED-WITHOUT-WITNESS: {slug} (commit" in proc.stdout
        )
        assert "PRUNE-OK" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_template_fence_never_parses_as_removal(self, tmp_path):
        repo = tmp_path
        seeded = log_text([entry("real-entry", ["2026-10-01-live-origin.md"])])
        self.init_repo_with_log(repo, [entry("real-entry", ["2026-10-01-live-origin.md"])], "seed the log")
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # An edit strictly inside the entry-template fence: the deleted
        # ``## <short-slug>`` placeholder is a heading-shaped line, but it
        # sits inside the fence on both sides.
        renamed = seeded.replace("## <short-slug>", "## <renamed-placeholder>")
        assert renamed != seeded
        self.write(repo, LOG_REL, renamed)
        self.commit(repo, "rename the template placeholder inside the fence")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert "SUPERSEDED-IN-COMMIT" not in proc.stdout
        assert "PRUNE-OK" not in proc.stdout
        assert (
            "0 removals (0 by log ledger) across 1 log-touching commit(s)"
            in proc.stdout
        )
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_untouched_log_audits_clean(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("solo-entry", ["2026-10-01-solo-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo, "docs/history/backlog/2026-10-01-solo-origin.md", "# fixture origin\n"
        )
        self.commit(repo, "touch only an origin file")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "0 removals (0 by log ledger) across 0 log-touching commit(s)" in proc.stdout
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_outcome_line_present_on_both_verdicts(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("kept-entry", ["2026-10-01-kept-origin.md"])], "seed the log"
        )
        clean_base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo, "docs/history/backlog/2026-10-01-kept-origin.md", "# fixture origin\n"
        )
        self.commit(repo, "touch only an origin file")
        clean = self.audit(repo / LOG_REL, clean_base)
        assert clean.returncode == 0, clean.stdout + clean.stderr
        assert self.final_line(clean) == "OUTCOME: pass"
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune the kept entry without any witness")
        flagged = self.audit(repo / LOG_REL, clean_base)
        assert flagged.returncode == 1, flagged.stdout + flagged.stderr
        assert self.final_line(flagged) == "OUTCOME: fail"

    def test_ad_hoc_receipt_witness_accepts_removal(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("plan-entry", ["2026-10-01-plan-origin.md"])], "seed the plan log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The positive probe (two-mode loop policy plan Task 3): an ad-hoc
        # landing commit exists first, and the monitor's prune lands strictly
        # after it carrying the EXEC-PROMPTS-PRUNE receipt naming the removed
        # slug and the landing commit; the landing commit digest substitutes
        # for the plans-root witness (no plan file carries the slug here).
        self.write(
            repo, "docs/history/plans/2026-10-06-unrelated-surface.md", "# unrelated surface\n"
        )
        landing = self.commit(repo, "land the ad-hoc surface change")
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("adhoc-done", ["2026-10-01-done-origin.md"])]),
        )
        self.commit(repo, "append the adhoc-done entry to the exec log")
        self.write(repo, EXEC_LOG_REL, log_text([]))
        self.commit(
            repo,
            f"prune the completed ad-hoc entry\n\n"
            f"EXEC-PROMPTS-PRUNE: adhoc-done -> {landing}",
        )
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: adhoc-done -> {landing} (EXEC-PROMPTS-PRUNE receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_receipted_origins_suffixed_removal_audits_clean(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("plan-entry", ["2026-10-01-plan-origin.md"])], "seed the plan log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # A legacy-form heading whose slug carries the origins suffix
        # (`<slug> (origins: ...)`) is removed under a receipt naming the
        # leading slug only: the receipt grammars capture a single token,
        # so the first-token compare witnesses the removal and the audit
        # stays clean (the matcher-normalization pin).
        self.write(
            repo, "docs/history/plans/2026-10-06-unrelated-surface.md", "# unrelated surface\n"
        )
        landing = self.commit(repo, "land the ad-hoc surface change")
        legacy_slug = (
            "legacy-entry (origins: docs/history/backlog/2026-10-01-legacy-origin.md)"
        )
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry(legacy_slug, ["2026-10-01-legacy-origin.md"])]),
        )
        self.commit(repo, "append the legacy-form entry to the exec log")
        self.write(repo, EXEC_LOG_REL, log_text([]))
        self.commit(
            repo,
            f"prune the completed legacy-form entry\n\n"
            f"EXEC-PROMPTS-PRUNE: legacy-entry -> {landing}",
        )
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: {legacy_slug} -> {landing} (EXEC-PROMPTS-PRUNE receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_receiptless_origins_suffixed_removal_still_flagged(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("plan-entry", ["2026-10-01-plan-origin.md"])], "seed the plan log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The fail-closed complement: a legacy-form removal with no
        # matching receipt still reports REMOVED-WITHOUT-WITNESS naming
        # the full heading slug; the tolerance in matching never becomes
        # an exemption from checking.
        lost_slug = (
            "suffixed-lost (origins: docs/history/backlog/2026-10-01-lost-origin.md)"
        )
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry(lost_slug, ["2026-10-01-lost-origin.md"])]),
        )
        self.commit(repo, "append the suffixed entry to the exec log")
        self.write(repo, EXEC_LOG_REL, log_text([]))
        self.commit(repo, "prune the suffixed entry without any receipt")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        flagged = self.audit(repo / LOG_REL, base)
        assert flagged.returncode == 1, flagged.stdout + flagged.stderr
        assert (
            f"REMOVED-WITHOUT-WITNESS: {lost_slug}"
            f" (commit {short} prune the suffixed entry without any receipt)"
            in flagged.stdout
        )
        assert self.final_line(flagged) == "OUTCOME: fail"

    def test_ledger_receipt_witnesses_suffixed_removal(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("legacy-ledger (origins: docs/history/backlog/2026-10-01-ledger-origin.md)",
                   ["2026-10-01-ledger-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The ledger receipt class for the legacy-form heading: the
        # in-log line names the leading slug only and the first-token
        # compare at the ledger site witnesses the suffixed removal.
        removed_slug = (
            "legacy-ledger (origins: docs/history/backlog/2026-10-01-ledger-origin.md)"
        )
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [
                    f"PLAN-PROMPTS-PRUNE: legacy-ledger -> {base}"
                    " (ad-hoc-superseded: fixture rationale prose after the token)"
                ],
            ),
        )
        self.commit(repo, "prune the suffixed ledger entry with its receipt line")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: {removed_slug} -> {base} (log ledger receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_in_commit_receipt_witnesses_suffixed_removal(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("legacy-incommit (origins: docs/history/backlog/2026-10-01-incommit-origin.md)",
                   ["2026-10-01-incommit-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The in-commit receipt class for the legacy-form heading: the
        # same-commit ``landing`` line names the leading slug only and
        # the first-token compare at the in-commit site witnesses the
        # suffixed removal.
        removed_slug = (
            "legacy-incommit (origins: docs/history/backlog/2026-10-01-incommit-origin.md)"
        )
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                ["EXEC-PROMPTS-PRUNE: legacy-incommit -> landing in this commit"],
            ),
        )
        self.commit(repo, "prune the suffixed in-commit entry with its landing receipt")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: {removed_slug} -> landing (in-commit receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert "1 removals (1 by log ledger)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_ad_hoc_removal_without_matching_receipt_is_flagged(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("plan-entry", ["2026-10-01-plan-origin.md"])], "seed the plan log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        landing = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo, "docs/history/plans/2026-10-06-unrelated-surface.md", "# unrelated surface\n"
        )
        self.commit(repo, "land an unrelated surface change")
        # The negative probe (two-mode loop policy plan Task 3), three
        # fail-closed shapes: (a) no receipt at all, (b) a receipt naming a
        # different slug, (c) a receipt whose landing commit does not
        # resolve; each still exits 1 with REMOVED-WITHOUT-WITNESS.
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("adhoc-lost", ["2026-10-01-lost-origin.md"])]),
        )
        self.commit(repo, "append the adhoc-lost entry to the exec log")
        self.write(repo, EXEC_LOG_REL, log_text([]))
        self.commit(repo, "prune the exec entry without any receipt")
        short_a = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        flagged = self.audit(repo / LOG_REL, base)
        assert flagged.returncode == 1, flagged.stdout + flagged.stderr
        assert (
            "REMOVED-WITHOUT-WITNESS: adhoc-lost"
            f" (commit {short_a} prune the exec entry without any receipt)"
            in flagged.stdout
        )
        assert self.final_line(flagged) == "OUTCOME: fail"
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("adhoc-other", ["2026-10-01-other-origin.md"])]),
        )
        self.commit(repo, "re-append an entry under a different slug")
        self.write(repo, EXEC_LOG_REL, log_text([]))
        self.commit(
            repo,
            f"prune the exec entry under a mismatched receipt\n\n"
            f"EXEC-PROMPTS-PRUNE: not-this-slug -> {landing}",
        )
        short_b = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        mismatched = self.audit(repo / LOG_REL, base)
        assert mismatched.returncode == 1, mismatched.stdout + mismatched.stderr
        assert (
            "REMOVED-WITHOUT-WITNESS: adhoc-other"
            f" (commit {short_b} prune the exec entry under a mismatched receipt)"
            in mismatched.stdout
        )
        assert self.final_line(mismatched) == "OUTCOME: fail"
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("adhoc-ghost", ["2026-10-01-ghost-origin.md"])]),
        )
        self.commit(repo, "re-append the ghost entry")
        self.write(repo, EXEC_LOG_REL, log_text([]))
        self.commit(
            repo,
            "prune the ghost entry with an unresolvable landing commit\n\n"
            "EXEC-PROMPTS-PRUNE: adhoc-ghost -> "
            "0000000000000000000000000000000000000000",
        )
        short_c = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        ghost = self.audit(repo / LOG_REL, base)
        assert ghost.returncode == 1, ghost.stdout + ghost.stderr
        assert (
            "REMOVED-WITHOUT-WITNESS: adhoc-ghost"
            f" (commit {short_c} prune the ghost entry with an unresolvable"
            in ghost.stdout
        )
        assert self.final_line(ghost) == "OUTCOME: fail"

    def test_plan_log_ledger_receipt_witnesses_removal(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("ledger-prune", ["2026-10-01-ledger-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The 04e505e4e shape: the removal commit's own post-image carries
        # the PLAN-PROMPTS-PRUNE ledger line naming the removed slug, with
        # the real trailing rationale prose after a resolving digest token
        # (three of the four incident lines carry such prose).
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [
                    f"PLAN-PROMPTS-PRUNE: ledger-prune -> {base}"
                    " (ad-hoc-superseded: fixture rationale prose after the token)"
                ],
            ),
        )
        self.commit(repo, "prune the ledger entry with the in-log receipt line")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: ledger-prune -> {base} (log ledger receipt)" in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert (
            "1 removals (1 by log ledger) across 1 log-touching commit(s)"
            in proc.stdout
        )
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_receipt_only_in_sibling_ledger_resolves_removal(self, tmp_path):
        repo = tmp_path
        ledger_rel = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        self.write(
            repo,
            LOG_REL,
            log_text([entry("ledger-home-prune", ["2026-10-01-ledger-home.md"])]),
        )
        self.write(repo, ledger_rel, "# fixture receipt ledger header\n")
        base = self.commit(repo, "seed the log and its empty receipt ledger")
        # The migration-duty shape: one commit removes the entry and
        # appends its receipt to the log's sibling receipt ledger, so the
        # removal witness lives only in the ledger source.
        self.write(repo, LOG_REL, log_text([]))
        self.write(
            repo,
            ledger_rel,
            "# fixture receipt ledger header\n\n"
            + f"PLAN-PROMPTS-PRUNE: ledger-home-prune -> {base}"
            + " (own frozen entry pruned at the authoring landing)\n",
        )
        self.commit(repo, "prune the entry, append its receipt to the ledger")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: ledger-home-prune -> {base} (log ledger receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_ledger_home_receipt_deletion_is_flagged(self, tmp_path):
        repo = tmp_path
        ledger_rel = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        self.write(
            repo, LOG_REL, log_text([entry("kept-entry", ["2026-10-01-kept.md"])])
        )
        self.write(
            repo,
            ledger_rel,
            "# fixture receipt ledger header\n\n"
            "PLAN-PROMPTS-PRUNE: ledger-ghost -> abc1234\n",
        )
        base = self.commit(repo, "seed the log and its receipted ledger")
        # The r1-F2 shape: a later commit deletes the receipt from its
        # ledger home; the receipt-loss class refuses exactly as an
        # in-log removal did.
        self.write(
            repo,
            ledger_rel,
            "# fixture receipt ledger header\n",
        )
        self.commit(repo, "delete the receipt from its ledger home")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS: ledger-ghost "
            f"(commit {short} delete the receipt from its ledger home)"
            in proc.stdout
        )
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_receipt_from_neither_source_still_flags(self, tmp_path):
        repo = tmp_path
        ledger_rel = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        # The legacy in-log receipt beside a committed but empty receipt
        # ledger: the deletion resolves from neither source.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("kept-entry", ["2026-10-01-kept.md"])],
                ["PLAN-PROMPTS-PRUNE: neither-home -> abc1234"],
            ),
        )
        self.write(repo, ledger_rel, "# fixture receipt ledger header\n")
        base = self.commit(repo, "seed the log with an in-log receipt")
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}").replace(
                "PLAN-PROMPTS-PRUNE: neither-home -> abc1234\n", ""
            ),
        )
        self.commit(repo, "delete the in-log receipt, ledger empty")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS: neither-home "
            f"(commit {short} delete the in-log receipt, ledger empty)"
            in proc.stdout
        )
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_same_change_relocation_never_flags_receipt_loss(self, tmp_path):
        repo = tmp_path
        ledger_rel = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        self.write(
            repo, LOG_REL, log_text([entry("kept-entry", ["2026-10-01-kept.md"])])
        )
        self.write(repo, ledger_rel, "# fixture receipt ledger header\n")
        base = self.commit(repo, "seed the log and its empty receipt ledger")
        # The migration-duty shape as its own commit: the legacy in-log
        # receipt line leaves the log and appends byte-identically to
        # the ledger in the same change, so the combined receipt text
        # loses nothing and neither the receipt-loss class nor the
        # receipt-without-removal warning fires.
        relocated = (
            f"PLAN-PROMPTS-PRUNE: relocated-entry -> {base}"
            " (own frozen entry pruned at the authoring landing)"
        )
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("kept-entry", ["2026-10-01-kept.md"])], [relocated]
            ),
        )
        self.commit(repo, "carry the legacy in-log receipt")
        # The audited range starts after the receipt landed in the log,
        # so the relocation commit is the only walked one.
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(repo, LOG_REL, log_text([entry("kept-entry", ["2026-10-01-kept.md"])]))
        self.write(
            repo,
            ledger_rel,
            "# fixture receipt ledger header\n\n" + relocated + "\n",
        )
        self.commit(repo, "relocate the in-log receipt into the ledger")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert "RECEIPT-WITHOUT-REMOVAL" not in proc.stdout
        assert "0 warning(s)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_wrong_home_ledger_receipt_never_cross_witnesses(self, tmp_path):
        repo = tmp_path
        plan_ledger_rel = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        self.init_repo_with_log(
            repo, [entry("plan-side-entry", ["2026-10-01-plan-side.md"])], "seed"
        )
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("exec-side-entry", ["2026-10-01-exec-side.md"])]),
        )
        self.commit(repo, "seed the exec log with its entry")
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The receipt lands in the PLAN log's ledger while the removed
        # entry belongs to the EXEC log: the wrong home never witnesses.
        self.write(repo, EXEC_LOG_REL, log_text([]))
        self.write(
            repo,
            plan_ledger_rel,
            "# PLAN receipt ledger\n\n"
            + f"EXEC-PROMPTS-PRUNE: exec-side-entry -> {base}\n",
        )
        self.commit(repo, "remove the exec entry, receipt in the wrong ledger")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: exec-side-entry" in proc.stdout
        assert "(log ledger receipt)" not in proc.stdout
        # The wrong-home append is visible under the same rule: the PLAN
        # log's combined sources gained a receipt while it removed no
        # entry, so the receipt-without-removal arm warns (warning-only).
        assert any(
            line.startswith("RECEIPT-WITHOUT-REMOVAL:")
            and line.endswith(f" {LOG_REL}")
            for line in proc.stdout.splitlines()
        ), proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_ledger_receipt_unresolvable_token_still_flags(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("ledger-ghost", ["2026-10-01-ghost-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # A ledger line whose token resolves to no commit and to no path
        # in the removal commit's tree never witnesses.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [
                    "PLAN-PROMPTS-PRUNE: ledger-ghost -> "
                    "0000000000000000000000000000000000000000"
                ],
            ),
        )
        self.commit(repo, "prune the ghost ledger entry with a dead token")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: ledger-ghost (commit" in proc.stdout
        assert "(log ledger receipt)" not in proc.stdout
        assert "1 removals (0 by log ledger)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_ledger_receipt_mismatched_slug_never_witnesses(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("ledger-other", ["2026-10-01-other-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The ledger line names a different slug: it never witnesses the
        # removed entry, even with a resolving token (the seed commit).
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [f"PLAN-PROMPTS-PRUNE: not-this-slug -> {base}"],
            ),
        )
        self.commit(repo, "prune the entry under a mismatched ledger line")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: ledger-other (commit" in proc.stdout
        assert "(log ledger receipt)" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_ledger_path_token_resolves_through_removal_tree(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("path-ledger", ["2026-10-01-path-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # Land a plans-root file whose basename does not carry the slug,
        # so the plan-file witness misses and the ledger path token is
        # what decides.
        self.write(
            repo, "docs/history/plans/2026-10-07-unrelated.md", "# unrelated plan\n"
        )
        self.commit(repo, "land an unrelated plan file")
        # Positive: the path token exists in the removal commit's tree.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [
                    "PLAN-PROMPTS-PRUNE: path-ledger -> "
                    "docs/history/plans/2026-10-07-unrelated.md"
                ],
            ),
        )
        self.commit(repo, "prune path-ledger with an in-tree ledger path token")
        witnessed = self.audit(repo / LOG_REL, base)
        assert witnessed.returncode == 0, witnessed.stdout + witnessed.stderr
        assert (
            "PRUNE-OK: path-ledger -> "
            "docs/history/plans/2026-10-07-unrelated.md (log ledger receipt)"
            in witnessed.stdout
        )
        assert self.final_line(witnessed) == "OUTCOME: pass"
        # Negative: the path token is absent from the removal commit's
        # tree, so the removal still flags.
        self.write(
            repo,
            LOG_REL,
            log_text([entry("path-ledger-ghost", ["2026-10-01-ghost-origin.md"])]),
        )
        self.commit(repo, "re-append an entry under a fresh slug")
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [
                    "PLAN-PROMPTS-PRUNE: path-ledger-ghost -> "
                    "docs/history/plans/2026-10-07-absent.md"
                ],
            ),
        )
        self.commit(repo, "prune the ghost entry with an out-of-tree path token")
        flagged = self.audit(repo / LOG_REL, base)
        assert flagged.returncode == 1, flagged.stdout + flagged.stderr
        assert "REMOVED-WITHOUT-WITNESS: path-ledger-ghost (commit" in flagged.stdout
        assert self.final_line(flagged) == "OUTCOME: fail"

    def test_exec_removal_reads_own_log_post_image_not_sibling(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("plan-entry", ["2026-10-01-plan-origin.md"])], "seed the plan log"
        )
        seed = self.git(repo, "rev-parse", "HEAD").strip()
        # Negative: an exec-log removal whose EXEC-PROMPTS-PRUNE ledger
        # line lives only in the sibling plan log's post-image still
        # flags; each log's removals consult only that log's post-image.
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("exec-sibling-only", ["2026-10-01-sibling-origin.md"])]),
        )
        self.commit(repo, "append the exec entry")
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("plan-entry", ["2026-10-01-plan-origin.md"])],
                [f"EXEC-PROMPTS-PRUNE: exec-sibling-only -> {seed}"],
            ),
        )
        self.write(repo, EXEC_LOG_REL, log_text([]))
        self.commit(repo, "prune the exec entry, receipt only in the sibling log")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        proc = self.audit(repo / LOG_REL, seed)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            "REMOVED-WITHOUT-WITNESS: exec-sibling-only"
            f" (commit {short} prune the exec entry, receipt only in the sibling log)"
            in proc.stdout
        )
        assert "(log ledger receipt)" not in proc.stdout
        sibling_base = self.git(repo, "rev-parse", "HEAD").strip()
        # Positive: the same removal class receipted by the exec log's own
        # post-image is witnessed.
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("exec-own-ledger", ["2026-10-01-own-origin.md"])]),
        )
        self.commit(repo, "re-append an exec entry")
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text_with_ledger(
                [],
                [f"EXEC-PROMPTS-PRUNE: exec-own-ledger -> {seed}"],
            ),
        )
        self.commit(repo, "prune the exec entry with its own log receipt")
        own = self.audit(repo / LOG_REL, sibling_base)
        assert own.returncode == 0, own.stdout + own.stderr
        assert (
            f"PRUNE-OK: exec-own-ledger -> {seed} (log ledger receipt)"
            in own.stdout
        )
        assert self.final_line(own) == "OUTCOME: pass"

    def test_commit_message_receipt_wins_over_ledger_line(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("plan-entry", ["2026-10-01-plan-origin.md"])], "seed the plan log"
        )
        seed = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo, "docs/history/plans/2026-10-06-unrelated-surface.md", "# unrelated surface\n"
        )
        landing = self.commit(repo, "land the ad-hoc surface change")
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("adhoc-both", ["2026-10-01-both-origin.md"])]),
        )
        self.commit(repo, "append the both-receipt entry")
        # Both receipt classes present with different resolving tokens:
        # the ledger line names the seed commit, the commit message names
        # the landing. Precedence keeps the commit-message receipt first,
        # visible in the printed token and in the reconciliation count.
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text_with_ledger(
                [],
                [f"EXEC-PROMPTS-PRUNE: adhoc-both -> {seed}"],
            ),
        )
        self.commit(
            repo,
            f"prune the completed ad-hoc entry\n\n"
            f"EXEC-PROMPTS-PRUNE: adhoc-both -> {landing}",
        )
        proc = self.audit(repo / LOG_REL, seed)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: adhoc-both -> {landing} (EXEC-PROMPTS-PRUNE receipt)"
            in proc.stdout
        )
        assert "(log ledger receipt)" not in proc.stdout
        assert "1 removals (0 by log ledger)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_tool_error_paths(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("solo-entry", ["2026-10-01-solo-origin.md"])], "seed the log"
        )
        log_path = repo / LOG_REL
        # (a) a missing log at the audit path
        missing = self.audit(tmp_path / "absent" / "PLAN-PROMPTS.md", "main")
        assert missing.returncode == 3, missing.stdout + missing.stderr
        assert "prune-audit: prompt log not found" in missing.stdout
        assert self.final_line(missing) == "OUTCOME: tool_error"
        # (b) an unresolvable base ref
        bad_base = self.audit(log_path, "no-such-ref")
        assert bad_base.returncode == 3, bad_base.stdout + bad_base.stderr
        assert "no-such-ref" in bad_base.stdout
        assert self.final_line(bad_base) == "OUTCOME: tool_error"
        # (c) a corrupted scratch repo: HEAD points at a phantom branch,
        # so the rev-list plumbing call fails over an already-resolved base
        (repo / ".git" / "HEAD").write_text(
            "ref: refs/heads/phantom\n", encoding="utf-8"
        )
        head_sha = self.git(repo, "rev-parse", "main").strip()
        corrupt = self.audit(log_path, head_sha)
        assert corrupt.returncode == 3, corrupt.stdout + corrupt.stderr
        assert self.final_line(corrupt) == "OUTCOME: tool_error"

    def test_stale_mode_regression_fixture_unchanged(self, tmp_path):
        # The checker's built-in selftest still holds (metadata mode).
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--selftest"],
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert proc.stdout.startswith("selftest ok:")
        # And the stale mode's verdict lines are byte-identical to the
        # pre-plan behavior on the driven fixture.
        write_origin(tmp_path, "2026-10-01-done-origin.md", "Status: done")
        log = write_log(tmp_path, [entry("solo-entry", ["2026-10-01-done-origin.md"])])
        stale = run_checker(log)
        assert stale.returncode == 1, stale.stdout + stale.stderr
        assert stale.stdout == (
            "SERVED: solo-entry -> 2026-10-01-done-origin.md [done]\n"
            "STALE: solo-entry: every origin served;"
            " prune per the log's prune rule\n"
        )

    def test_orphan_receipt_warns_without_failing(self, tmp_path):
        # The witnessed 2026-10-18 intermediate shape: a commit adds a
        # receipt line to a rolling log while removing no entry from that
        # same log. Warning-only: exit 0 with OUTCOME: pass unchanged.
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("live-entry", ["2026-10-01-live-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("live-entry", ["2026-10-01-live-origin.md"])],
                ["PLAN-PROMPTS-PRUNE: ghost-entry -> 0f39e725c"],
            ),
        )
        self.commit(repo, "add the receipt with no removal")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert f"RECEIPT-WITHOUT-REMOVAL: {short} {LOG_REL}" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_warning_count_appended_to_summary_line(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("live-entry", ["2026-10-01-live-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("live-entry", ["2026-10-01-live-origin.md"])],
                ["PLAN-PROMPTS-PRUNE: ghost-entry -> 0f39e725c"],
            ),
        )
        self.commit(repo, "add the receipt with no removal")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        summary = next(
            line
            for line in proc.stdout.splitlines()
            if line.startswith("prune-audit summary:")
        )
        # Every existing summary substring stays contiguous; the count is
        # an append at line end only.
        assert (
            "prune-audit summary: 0 removals (0 by log ledger)"
            " across 1 log-touching commit(s)" in summary
        )
        # The pending receipt flag count is an append at line end only
        # (the pending-receipt-removal-audit-promotion plan); zero here.
        assert summary.endswith("1 warning(s), 0 pending receipt flag(s)")

    def test_normal_shape_receipt_with_removal_never_warns(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("solo-prune", ["2026-10-01-solo-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The normal shape: one commit removes the entry and adds its own
        # ledger receipt line to the same log's post-image.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger([], [f"PLAN-PROMPTS-PRUNE: solo-prune -> {base}"]),
        )
        self.commit(repo, "prune the entry with its receipt")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: solo-prune -> {base} (log ledger receipt)" in proc.stdout
        )
        assert "RECEIPT-WITHOUT-REMOVAL" not in proc.stdout
        summary = next(
            line
            for line in proc.stdout.splitlines()
            if line.startswith("prune-audit summary:")
        )
        assert summary.endswith(", 0 warning(s), 0 pending receipt flag(s)")
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_re_apply_repair_receipt_commits_warn_once(self, tmp_path):
        # The priced shape: the receipt commit warns once; the later
        # removal commit completing the receipt classifies PRUNE-OK via
        # the ledger lookup with no warning of its own.
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("solo-prune", ["2026-10-01-solo-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("solo-prune", ["2026-10-01-solo-origin.md"])],
                [f"PLAN-PROMPTS-PRUNE: solo-prune -> {base}"],
            ),
        )
        self.commit(repo, "add the receipt first (the orphan shape)")
        short_receipt = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        # The ledger receipt line stays (append-only ledger); only the
        # entry section is removed, completing the earlier receipt.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [], [f"PLAN-PROMPTS-PRUNE: solo-prune -> {base}"]
            ),
        )
        self.commit(repo, "complete the removal")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert proc.stdout.count("RECEIPT-WITHOUT-REMOVAL") == 1
        assert (
            f"RECEIPT-WITHOUT-REMOVAL: {short_receipt} {LOG_REL}" in proc.stdout
        )
        assert "PRUNE-OK: solo-prune" in proc.stdout
        assert "(log ledger receipt)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_removal_without_witness_fail_class_preserved(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("solo-entry", ["2026-10-01-solo-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "remove the entry with no witness")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: solo-entry" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_per_log_scoping_one_warning_names_receipt_log(self, tmp_path):
        # A receipt added to one rolling log while the same commit removes
        # a sibling-log entry witnessed by that sibling's own ledger
        # receipt: exit 0, one warning naming the receipt's log only.
        repo = tmp_path
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        self.write(repo, LOG_REL, log_text([entry("plan-live", ["2026-10-01-p.md"])]))
        # The exec log seeds with its ledger receipt for exec-entry
        # already in place (beside a completed sacrificial prune's
        # line), so the audited commit's removal of exec-entry is
        # witnessed by that surviving ledger line while the plan-log
        # receipt addition is the window's only orphan shape.
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text_with_ledger(
                [entry("exec-entry", ["2026-10-01-e.md"])],
                [
                    "EXEC-PROMPTS-PRUNE: sacrificial -> 0f39e725c",
                    "EXEC-PROMPTS-PRUNE: exec-entry -> 0f39e725c",
                ],
            ),
        )
        self.commit(repo, "seed both logs")
        seed = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text_with_ledger(
                [],
                [
                    f"EXEC-PROMPTS-PRUNE: sacrificial -> {seed}",
                    f"EXEC-PROMPTS-PRUNE: exec-entry -> {seed}",
                ],
            ),
        )
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("plan-live", ["2026-10-01-p.md"])],
                ["PLAN-PROMPTS-PRUNE: ghost-entry -> 0f39e725c"],
            ),
        )
        self.commit(repo, "remove the exec entry, orphan-receipt the plan log")
        proc = self.audit(repo / LOG_REL, seed)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert proc.stdout.count("RECEIPT-WITHOUT-REMOVAL") == 1
        assert f"RECEIPT-WITHOUT-REMOVAL" in proc.stdout
        assert f"{LOG_REL}" in proc.stdout.split("RECEIPT-WITHOUT-REMOVAL")[1].splitlines()[0]
        assert "PRUNE-OK: exec-entry" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_in_commit_landing_receipt_witnesses_removal(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("incommit-prune", ["2026-10-01-incommit-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The rolling logs' same-commit receipt convention: the removal
        # commit's own log post-image newly carries the ledger line
        # naming the removed slug with the literal token ``landing``
        # (trailing rationale prose tolerated, per the ledger grammar).
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                ["PLAN-PROMPTS-PRUNE: incommit-prune -> landing in this commit"],
            ),
        )
        self.commit(repo, "prune the in-commit entry with its landing receipt")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            "PRUNE-OK: incommit-prune -> landing (in-commit receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        # The accepted in-commit class joins the existing log-ledger
        # receipt count in the summary.
        assert "1 removals (1 by log ledger)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_sibling_log_landing_receipt_never_cross_witnesses(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("cross-prune", ["2026-10-01-cross-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The removal hits the plan log while the newly added ``landing``
        # receipt lives only in the sibling exec log's post-image: each
        # log's receipt delta compares that log alone, so the removal
        # still flags (the orphan sibling receipt stays warning-only).
        self.write(repo, LOG_REL, log_text([]))
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text_with_ledger(
                [], ["EXEC-PROMPTS-PRUNE: cross-prune -> landing in this commit"]
            ),
        )
        self.commit(repo, "prune the entry, landing receipt only in the sibling")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            "REMOVED-WITHOUT-WITNESS: cross-prune"
            f" (commit {short} prune the entry, landing receipt only in"
            in proc.stdout
        )
        assert "(in-commit receipt)" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_in_commit_receipt_witnesses_only_its_own_slug(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [
                entry("receipted-prune", ["2026-10-01-receipted-origin.md"]),
                entry("bare-prune", ["2026-10-01-bare-origin.md"]),
            ],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # One removal carries its landing receipt; the sibling removal in
        # the same commit does not. Receipt matching stays scoped to the
        # one removed slug: the receipted entry passes while the bare one
        # still flags and the audit exits 1.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                ["PLAN-PROMPTS-PRUNE: receipted-prune -> landing in this commit"],
            ),
        )
        self.commit(repo, "prune two entries, receipt only one")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            "PRUNE-OK: receipted-prune -> landing (in-commit receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" in proc.stdout
        assert "bare-prune" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_in_commit_receipt_with_another_token_still_flags(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("token-prune", ["2026-10-01-token-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # A newly added same-log line with any token other than the
        # literal ``landing`` never gets the in-commit class; an
        # unresolvable non-landing token keeps flagging.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [], ["PLAN-PROMPTS-PRUNE: token-prune -> relocated-elsewhere"]
            ),
        )
        self.commit(repo, "prune the entry with a non-landing receipt token")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: token-prune (commit" in proc.stdout
        assert "(in-commit receipt)" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_in_commit_receipt_with_different_slug_still_flags(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("slug-mismatch", ["2026-10-01-mismatch-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # A newly added same-log ``landing`` line naming a different
        # slug never witnesses the removed entry.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [], ["PLAN-PROMPTS-PRUNE: not-this-slug -> landing in this commit"]
            ),
        )
        self.commit(repo, "prune the entry under a mismatched landing receipt")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: slug-mismatch (commit" in proc.stdout
        assert "(in-commit receipt)" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_earlier_landing_line_never_witnesses_later_removal(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("earlier-prune", ["2026-10-01-earlier-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The receipt lands first (the orphan shape, warning-only); the
        # removal commit's post-image adds no new line, so the per-log
        # ``(slug, token)`` count delta is empty and the earlier
        # ``landing`` line never qualifies as the in-commit receipt.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("earlier-prune", ["2026-10-01-earlier-origin.md"])],
                ["PLAN-PROMPTS-PRUNE: earlier-prune -> landing in this commit"],
            ),
        )
        self.commit(repo, "add the landing receipt first (no removal)")
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [], ["PLAN-PROMPTS-PRUNE: earlier-prune -> landing in this commit"]
            ),
        )
        self.commit(repo, "complete the removal without a new receipt line")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: earlier-prune (commit" in proc.stdout
        assert "(in-commit receipt)" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_landing_receipt_only_commit_still_warns_with_exit_zero(self, tmp_path):
        # The receipt-only shape under the new token: a commit adds a
        # same-log ``landing`` receipt line while removing no entry from
        # that log; the RECEIPT-WITHOUT-REMOVAL warning keeps its exit 0.
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("live-entry", ["2026-10-01-live-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("live-entry", ["2026-10-01-live-origin.md"])],
                ["PLAN-PROMPTS-PRUNE: ghost-entry -> landing in this commit"],
            ),
        )
        self.commit(repo, "add the landing receipt with no removal")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert f"RECEIPT-WITHOUT-REMOVAL: {short} {LOG_REL}" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_poisoned_git_env_cannot_redirect_fixture_writes(
        self, tmp_path, monkeypatch
    ):
        # The env-hygiene regression fixture: GIT_DIR, GIT_WORK_TREE,
        # GIT_INDEX_FILE, GIT_COMMON_DIR, and GIT_OBJECT_DIRECTORY all
        # point at a separate temporary repository, and the shared
        # sanitized subprocess environment strips every one of them, so
        # the fixture write lands in the intended repository and the
        # decoy repository stays empty.
        repo = tmp_path / "repo"
        repo.mkdir()
        self.init_repo_with_log(
            repo, [entry("env-entry", ["2026-10-01-env-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        decoy = tmp_path / "decoy"
        decoy.mkdir()
        self.git(decoy, "-c", "init.defaultBranch=main", "init")
        decoy_git_dir = decoy / ".git"
        monkeypatch.setenv("GIT_DIR", str(decoy_git_dir))
        monkeypatch.setenv("GIT_WORK_TREE", str(decoy))
        monkeypatch.setenv("GIT_INDEX_FILE", str(decoy_git_dir / "index"))
        monkeypatch.setenv("GIT_COMMON_DIR", str(decoy_git_dir))
        monkeypatch.setenv("GIT_OBJECT_DIRECTORY", str(decoy_git_dir / "objects"))
        # The fixture write under the fully poisoned environment.
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune the env entry under a poisoned environment")
        head = self.git(repo, "rev-parse", "HEAD").strip()
        assert head != base
        assert "prune the env entry" in self.git(repo, "log", "-1", "--format=%s")
        # The checker subprocess inherits the same sanitization and still
        # audits the intended repository (the unwitnessed removal flags).
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: env-entry" in proc.stdout
        # The decoy repository stayed empty: unborn HEAD, clean status.
        decoy_head = subprocess.run(
            [
                "git",
                "--git-dir",
                str(decoy_git_dir),
                "rev-parse",
                "--verify",
                "--quiet",
                "HEAD",
            ],
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert decoy_head.returncode != 0
        assert self.git(decoy, "status", "--porcelain").strip() == ""

    def seed_with_receipts(self, repo: Path, log_rel: str = LOG_REL) -> str:
        """A committed log carrying a two-line receipt ledger, the base
        for the pending-removal warning tests; returns the base sha."""
        entry_slug = "kept-entry"
        self.init_repo_with_log(
            repo,
            [entry(entry_slug, ["2026-10-01-kept-origin.md"])],
            "seed the log",
        )
        receipt_prefix = "PLAN" if log_rel == LOG_REL else "EXEC"
        self.write(
            repo,
            log_rel,
            log_text_with_ledger(
                [entry(entry_slug, ["2026-10-01-kept-origin.md"])],
                [
                    f"{receipt_prefix}-PROMPTS-PRUNE: gone-entry -> abc1234",
                    f"{receipt_prefix}-PROMPTS-PRUNE: {entry_slug} -> def5678",
                ],
            ),
        )
        return self.commit(repo, "add the receipt ledger lines")

    def test_pending_index_receipt_removal_warns(self, tmp_path):
        repo = tmp_path
        base = self.seed_with_receipts(repo)
        head = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}").replace(
                "PLAN-PROMPTS-PRUNE: gone-entry -> abc1234\n", ""
            ),
        )
        self.git(repo, "add", LOG_REL)
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"PENDING-RECEIPT-REMOVAL: gone-entry -> abc1234 {LOG_REL} "
            f"index (HEAD {head})" in proc.stdout
        )
        assert "1 warning(s), 1 pending receipt flag(s)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_pending_worktree_receipt_removal_warns(self, tmp_path):
        repo = tmp_path
        base = self.seed_with_receipts(repo)
        head = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}").replace(
                "PLAN-PROMPTS-PRUNE: gone-entry -> abc1234\n", ""
            ),
        )
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"PENDING-RECEIPT-REMOVAL: gone-entry -> abc1234 {LOG_REL} "
            f"worktree (HEAD {head})" in proc.stdout
        )
        assert "1 warning(s), 1 pending receipt flag(s)" in proc.stdout
        assert proc.stdout.count("PENDING-RECEIPT-REMOVAL:") == 1
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_pending_removal_attributes_only_its_own_log(self, tmp_path):
        repo = tmp_path
        exec_rel = "docs/history/backlog/EXEC-PROMPTS.md"
        base = self.seed_with_receipts(repo, exec_rel)
        self.write(
            repo,
            exec_rel,
            self.git(repo, "show", f"HEAD:{exec_rel}").replace(
                "EXEC-PROMPTS-PRUNE: gone-entry -> abc1234\n", ""
            ),
        )
        proc = self.audit(repo / exec_rel, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"PENDING-RECEIPT-REMOVAL: gone-entry -> abc1234 {exec_rel}"
            in proc.stdout
        )
        assert (
            f"PENDING-RECEIPT-REMOVAL: gone-entry -> abc1234 {LOG_REL}"
            not in proc.stdout
        )
        assert proc.stdout.count("PENDING-RECEIPT-REMOVAL:") == 1

    def test_pending_clean_addition_and_unrelated_edit_stay_silent(self, tmp_path):
        repo = tmp_path
        base = self.seed_with_receipts(repo)
        head_text = self.git(repo, "show", f"HEAD:{LOG_REL}")
        # Clean working tree: no pending warning at all.
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0
        assert "PENDING-RECEIPT-REMOVAL" not in proc.stdout
        assert "PENDING-SCAN-WARNING" not in proc.stdout
        assert "0 warning(s)" in proc.stdout
        # An added receipt line is not a removal.
        self.write(
            repo,
            LOG_REL,
            head_text + "PLAN-PROMPTS-PRUNE: new-entry -> aaa0000\n",
        )
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0
        assert "PENDING-RECEIPT-REMOVAL" not in proc.stdout
        assert "0 warning(s)" in proc.stdout
        # An unrelated line edit removes no receipt.
        self.write(
            repo,
            LOG_REL,
            head_text.replace(
                "Tracked rolling log fixture.", "Edited header line."
            ),
        )
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0
        assert "PENDING-RECEIPT-REMOVAL" not in proc.stdout
        assert "0 warning(s)" in proc.stdout

    def test_pending_whole_file_deletions_warn_at_their_layer(self, tmp_path):
        repo = tmp_path
        exec_rel = "docs/history/backlog/EXEC-PROMPTS.md"
        base = self.seed_with_receipts(repo, exec_rel)
        head = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        # Staged whole-file deletion of the sibling log: the index layer
        # compares HEAD against an empty image and warns once.
        self.git(repo, "rm", "--cached", "--quiet", exec_rel)
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"PENDING-RECEIPT-REMOVAL: gone-entry -> abc1234 {exec_rel} "
            f"index (HEAD {head})" in proc.stdout
        )
        assert (
            f"PENDING-RECEIPT-REMOVAL: kept-entry -> def5678 {exec_rel} "
            f"index (HEAD {head})" in proc.stdout
        )
        assert proc.stdout.count("PENDING-RECEIPT-REMOVAL:") == 2
        assert "2 warning(s), 2 pending receipt flag(s)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"
        # Unstaged whole-file deletion (plain rm, index still holding the
        # receipts): the worktree layer compares the index image against
        # the empty worktree and carries the delta.
        self.git(repo, "reset", "--quiet")
        (repo / exec_rel).unlink()
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"PENDING-RECEIPT-REMOVAL: gone-entry -> abc1234 {exec_rel} "
            f"worktree (HEAD {head})" in proc.stdout
        )
        assert (
            f"PENDING-RECEIPT-REMOVAL: kept-entry -> def5678 {exec_rel} "
            f"worktree (HEAD {head})" in proc.stdout
        )
        assert proc.stdout.count("PENDING-RECEIPT-REMOVAL:") == 2
        assert "2 warning(s), 2 pending receipt flag(s)" in proc.stdout

    def seed_ledger_home_receipts(self, repo: Path) -> str:
        """A committed log beside a committed receipt ledger carrying
        two receipt lines (the receipt home): the base for the
        ledger-side pending-removal tests; returns the base sha."""
        self.init_repo_with_log(
            repo,
            [entry("kept-entry", ["2026-10-01-kept-origin.md"])],
            "seed the log",
        )
        self.write(
            repo,
            "docs/history/backlog/PLAN-PROMPTS-receipts.md",
            "# fixture receipt ledger header\n\n"
            "PLAN-PROMPTS-PRUNE: gone-entry -> abc1234\n"
            "PLAN-PROMPTS-PRUNE: kept-entry -> def5678\n",
        )
        return self.commit(repo, "commit the receipted ledger")

    def test_pending_ledger_home_removal_flags_naming_the_ledger(self, tmp_path):
        repo = tmp_path
        ledger_rel = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        base = self.seed_ledger_home_receipts(repo)
        head = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        self.write(
            repo,
            ledger_rel,
            self.git(repo, "show", f"HEAD:{ledger_rel}").replace(
                "PLAN-PROMPTS-PRUNE: gone-entry -> abc1234\n", ""
            ),
        )
        self.git(repo, "add", ledger_rel)
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"PENDING-RECEIPT-REMOVAL: gone-entry -> abc1234 {ledger_rel} "
            f"index (HEAD {head})" in proc.stdout
        )
        assert (
            f"PENDING-RECEIPT-REMOVAL: gone-entry -> abc1234 {LOG_REL} "
            not in proc.stdout
        )
        assert "1 warning(s), 1 pending receipt flag(s)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_pending_relocation_delta_stays_silent(self, tmp_path):
        repo = tmp_path
        ledger_rel = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        self.init_repo_with_log(
            repo,
            [entry("kept-entry", ["2026-10-01-kept-origin.md"])],
            "seed the log",
        )
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("kept-entry", ["2026-10-01-kept-origin.md"])],
                ["PLAN-PROMPTS-PRUNE: moving-entry -> abc1234"],
            ),
        )
        self.write(repo, ledger_rel, "# fixture receipt ledger header\n")
        base = self.commit(repo, "commit the legacy in-log receipt")
        # The relocation duty staged in the index: the line leaves the
        # log and appends byte-identically to the ledger, so the
        # combined pending delta loses nothing.
        relocated_log = self.git(repo, "show", f"HEAD:{LOG_REL}").replace(
            "PLAN-PROMPTS-PRUNE: moving-entry -> abc1234\n", ""
        )
        self.write(repo, LOG_REL, relocated_log)
        self.write(
            repo,
            ledger_rel,
            "# fixture receipt ledger header\n\n"
            "PLAN-PROMPTS-PRUNE: moving-entry -> abc1234\n",
        )
        self.git(repo, "add", LOG_REL, ledger_rel)
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "PENDING-RECEIPT-REMOVAL" not in proc.stdout
        assert "0 pending receipt flag(s)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_pending_duplicate_receipt_delta_counts_copies(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("kept-entry", ["2026-10-01-kept-origin.md"])],
            "seed the log",
        )
        doubled = self.git(repo, "show", f"HEAD:{LOG_REL}").replace(
            "Tracked rolling log fixture.\n",
            "Tracked rolling log fixture.\n\n"
            + "PLAN-PROMPTS-PRUNE: twin-entry -> aaa1111\n"
            + "PLAN-PROMPTS-PRUNE: twin-entry -> aaa1111\n",
            1,
        )
        self.write(repo, LOG_REL, doubled)
        self.commit(repo, "double a receipt line")
        base = self.git(repo, "rev-parse", "HEAD").strip()
        head_text = self.git(repo, "show", f"HEAD:{LOG_REL}")
        # The delta is line-level (the mirror of the add-side counter's
        # line accounting): removing one of two identical copies deletes
        # one receipt line and warns once for it; the surviving copy is
        # the log's own ledger anomaly, not this scan's concern.
        self.write(repo, LOG_REL, head_text.replace(
            "PLAN-PROMPTS-PRUNE: twin-entry -> aaa1111\n", "", 1))
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            "PENDING-RECEIPT-REMOVAL: twin-entry -> aaa1111 "
            f"{LOG_REL} worktree" in proc.stdout
        )
        assert "1 warning(s), 1 pending receipt flag(s)" in proc.stdout
        # Removing the second copy as well deletes the second line: two
        # warnings, one per deleted line.
        self.write(repo, LOG_REL, head_text.replace(
            "PLAN-PROMPTS-PRUNE: twin-entry -> aaa1111\n", ""))
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert proc.stdout.count(
            f"PENDING-RECEIPT-REMOVAL: twin-entry -> aaa1111 {LOG_REL} worktree"
        ) == 2
        assert "2 warning(s), 2 pending receipt flag(s)" in proc.stdout

    @pytest.mark.skipif(
        not hasattr(os, "geteuid") or os.geteuid() == 0,
        reason="chmod 000 is still readable as root",
    )
    def test_committed_and_pending_warnings_combine(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("live-entry", ["2026-10-01-live-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # A committed receipt-without-removal (one committed warning)
        # plus a pending worktree removal (one pending warning) share
        # the summary's warning count; the pending removal is the
        # flagged audit class now, so the outcome fails.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("live-entry", ["2026-10-01-live-origin.md"])],
                ["PLAN-PROMPTS-PRUNE: ghost-entry -> 0f39e725c"],
            ),
        )
        self.commit(repo, "add a receipt with no removal")
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}").replace(
                "PLAN-PROMPTS-PRUNE: ghost-entry -> 0f39e725c\n", ""
            ),
        )
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "RECEIPT-WITHOUT-REMOVAL:" in proc.stdout
        assert (
            f"PENDING-RECEIPT-REMOVAL: ghost-entry -> 0f39e725c {LOG_REL} "
            "worktree" in proc.stdout
        )
        assert "2 warning(s), 1 pending receipt flag(s)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_pending_scan_read_failure_warns_without_stopping(self, tmp_path):
        repo = tmp_path
        base = self.seed_with_receipts(repo)
        log = repo / LOG_REL
        log.chmod(0o000)
        try:
            proc = self.audit(log, base)
        finally:
            log.chmod(0o644)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "PENDING-SCAN-WARNING:" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_head_pin_audits_pinned_commit_when_head_moved(self, tmp_path):
        # --head audits base..pinned at the pinned commit: a receipted
        # removal at the pinned tip passes even though the working tree's
        # HEAD has moved to a later commit carrying a receipt-less removal,
        # while the omitted --head call keeps the existing base..HEAD
        # behavior and flags that same removal.
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [
                entry("pinned-entry", ["2026-10-01-pinned-origin.md"]),
                entry("later-entry", ["2026-10-01-later-origin.md"]),
            ],
            "seed the log with two entries",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The pinned tip removes one entry with its own in-commit receipt.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("later-entry", ["2026-10-01-later-origin.md"])],
                ["PLAN-PROMPTS-PRUNE: pinned-entry -> landing"],
            ),
        )
        self.commit(repo, "prune pinned-entry with its receipt")
        pinned = self.git(repo, "rev-parse", "HEAD").strip()
        # HEAD moves past the pinned tip with a receipt-less removal.
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune later-entry without any receipt")
        head = self.git(repo, "rev-parse", "HEAD").strip()
        assert pinned != head

        pinned_proc = self.audit(repo / LOG_REL, base, head=pinned)
        assert pinned_proc.returncode == 0, (
            pinned_proc.stdout + pinned_proc.stderr
        )
        assert "PRUNE-OK: pinned-entry" in pinned_proc.stdout
        assert "REMOVED-WITHOUT-WITNESS" not in pinned_proc.stdout
        summary = next(
            line
            for line in pinned_proc.stdout.splitlines()
            if line.startswith("prune-audit summary:")
        )
        assert f"in {base}..{pinned}" in summary
        assert self.final_line(pinned_proc) == "OUTCOME: pass"

        head_proc = self.audit(repo / LOG_REL, base)
        assert head_proc.returncode == 1, head_proc.stdout + head_proc.stderr
        short = self.git(repo, "rev-parse", "--short", head).strip()
        assert (
            f"REMOVED-WITHOUT-WITNESS: later-entry (commit {short}"
            in head_proc.stdout
        )
        assert f"in {base}..{head}" in head_proc.stdout
        assert self.final_line(head_proc) == "OUTCOME: fail"

    def test_head_pin_reports_pinned_tip_identity_and_range(self, tmp_path):
        # The summary and the pending scan report the pinned tip's own
        # identity, never the working tree HEAD's.
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("solo-entry", ["2026-10-01-solo-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune solo-entry without any receipt")
        pinned = self.git(repo, "rev-parse", "HEAD").strip()
        short = self.git(repo, "rev-parse", "--short", pinned).strip()
        proc = self.audit(repo / LOG_REL, base, head=pinned)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert f"(commit {short}" in proc.stdout
        summary = next(
            line
            for line in proc.stdout.splitlines()
            if line.startswith("prune-audit summary:")
        )
        assert f"in {base}..{pinned}" in summary
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_head_unresolvable_ref_is_tool_error(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo, [entry("solo-entry", ["2026-10-01-solo-origin.md"])], "seed the log"
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        proc = self.audit(repo / LOG_REL, base, head="no-such-ref")
        assert proc.returncode == 3, proc.stdout + proc.stderr
        assert (
            "head ref does not resolve to a commit: no-such-ref" in proc.stdout
        )
        assert self.final_line(proc) == "OUTCOME: tool_error"

    def test_help_describes_pinned_head_endpoint(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"],
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "--head" in proc.stdout
        # argparse wraps help at the terminal width, so compare on
        # whitespace-normalized text
        normalized = " ".join(proc.stdout.split())
        assert "pins the audited range's upper endpoint" in normalized
        assert (
            "the audit enumerates base..head at the pinned commit"
            in normalized
        )


class TestCollateralServedDiscovery:
    """The ``--collateral-served --base <ref>`` read-only discovery mode:
    entries every origin of which is served at HEAD or was served at base
    and deleted in the base..HEAD range, with at least one range-produced
    origin, list one line each naming only the range-produced origins.

    Each test drives the real script through subprocess against a scratch
    git repository (identity plumbed explicitly per commit) so the
    base-side states are committed blobs, never working-tree-only files.
    """

    def git(self, repo: Path, *args: str) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, f"git {args}: {proc.stderr}"
        return proc.stdout

    def write(self, repo: Path, rel: str, text: str) -> None:
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, repo: Path, message: str) -> str:
        self.git(repo, "add", "-A")
        self.git(
            repo,
            "-c",
            "user.name=Collateral Fixture",
            "-c",
            "user.email=collateral-fixture@example.test",
            "commit",
            "-m",
            message,
        )
        return self.git(repo, "rev-parse", "HEAD").strip()

    def discover(self, repo: Path, base: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--collateral-served",
                "--base",
                base,
                str(repo / LOG_REL),
            ],
            capture_output=True,
            text=True,
            timeout=120,
            env=fixture_env(),
        )

    def seed(
        self, repo: Path, log_sections: list[str], origins: dict[str, str]
    ) -> str:
        """Init the scratch repo, write the origin rows and the log, commit;
        returns the base commit."""
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        for name, text in origins.items():
            self.write(repo, f"docs/history/backlog/{name}", text)
        self.write(repo, LOG_REL, log_text(log_sections))
        return self.commit(repo, "seed the log and origin rows")

    def test_status_flip_in_range_lists_with_range_origin_only(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [
                entry(
                    "flip-entry",
                    ["2026-10-01-flip-origin.md", "2026-10-01-both-served.md"],
                )
            ],
            {
                "2026-10-01-flip-origin.md": "# fixture\n\n- **Status:** open\n",
                "2026-10-01-both-served.md": "# fixture\n\nStatus: done\n",
            },
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-flip-origin.md",
            "# fixture\n\nStatus: done\n",
        )
        self.commit(repo, "flip the origin to covered")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        lines = [
            line
            for line in proc.stdout.splitlines()
            if line.startswith("COLLATERAL-SERVED:")
        ]
        assert lines == [
            "COLLATERAL-SERVED: flip-entry -> 2026-10-01-flip-origin.md"
        ], proc.stdout

    def test_sibling_log_swept_in_one_invocation_with_log_name_field(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("plan-flip-entry", ["2026-10-01-plan-flip-origin.md"])],
            {"2026-10-01-plan-flip-origin.md": "# fixture\n\n- **Status:** open\n"},
        )
        # The sibling exec log carries a qualifying entry of its own inside
        # the same range, discovered in the one invocation through the
        # audited plan log's path; the sibling-originated line carries the
        # log name field while the audited log's line keeps today's format.
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("exec-flip-entry", ["2026-10-01-exec-flip-origin.md"])]),
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-exec-flip-origin.md",
            "# fixture\n\n- **Status:** open\n",
        )
        self.commit(repo, "seed the sibling exec log inside the range")
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-plan-flip-origin.md",
            "# fixture\n\nStatus: done\n",
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-exec-flip-origin.md",
            "# fixture\n\nStatus: done\n",
        )
        self.commit(repo, "flip both origins to covered")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        lines = [
            line
            for line in proc.stdout.splitlines()
            if line.startswith("COLLATERAL-SERVED:")
        ]
        assert lines == [
            "COLLATERAL-SERVED: plan-flip-entry -> 2026-10-01-plan-flip-origin.md",
            "COLLATERAL-SERVED: exec-flip-entry ->"
            " 2026-10-01-exec-flip-origin.md"
            " [docs/history/backlog/EXEC-PROMPTS.md]",
        ], proc.stdout

    def test_sibling_log_swept_when_exec_log_is_audited(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [],
            {},
        )
        # The reverse invocation direction: the audited surface is the
        # exec log and the sibling is the plan log, exercising the
        # mapping's EXEC key end to end ("over either rolling log").
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("exec-audited-entry", ["2026-10-01-exec-audited-origin.md"])]),
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-exec-audited-origin.md",
            "# fixture\n\n- **Status:** open\n",
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-plan-sibling-origin.md",
            "# fixture\n\n- **Status:** open\n",
        )
        self.commit(repo, "seed the exec-audited entry")
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-exec-audited-origin.md",
            "# fixture\n\nStatus: done\n",
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-plan-sibling-origin.md",
            "# fixture\n\nStatus: done\n",
        )
        self.write(
            repo,
            LOG_REL,
            log_text([entry("plan-sibling-entry", ["2026-10-01-plan-sibling-origin.md"])]),
        )
        self.commit(repo, "flip both origins and seed the sibling plan entry in range")
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--collateral-served",
                "--base",
                base,
                str(repo / EXEC_LOG_REL),
            ],
            capture_output=True,
            text=True,
            timeout=120,
            env=fixture_env(),
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        lines = [
            line
            for line in proc.stdout.splitlines()
            if line.startswith("COLLATERAL-SERVED:")
        ]
        assert lines == [
            "COLLATERAL-SERVED: exec-audited-entry ->"
            " 2026-10-01-exec-audited-origin.md",
            "COLLATERAL-SERVED: plan-sibling-entry ->"
            " 2026-10-01-plan-sibling-origin.md"
            " [docs/history/backlog/PLAN-PROMPTS.md]",
        ], proc.stdout

    def test_base_archived_only_twin_deleted_in_range_not_listed(self, tmp_path):
        repo = tmp_path
        name = "2026-10-01-archived-only-origin.md"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        # At base the origin exists only as its completed/ twin (served
        # by archive, top-level absent); the range deletes the twin.
        # base_served must stay conjuncted with base_present, so the
        # entry is neither range-produced nor listed.
        self.write(
            repo,
            f"docs/history/backlog/completed/{name}",
            "# fixture\n\n- **Status:** covered\n",
        )
        self.write(repo, LOG_REL, log_text([entry("arch-entry", [name])]))
        base = self.commit(repo, "seed the archived-only twin")
        (repo / f"docs/history/backlog/completed/{name}").unlink()
        self.commit(repo, "delete the archived twin inside the range")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "COLLATERAL-SERVED:" not in proc.stdout, proc.stdout

    def test_sibling_log_absent_lists_audited_log_alone(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("solo-flip-entry", ["2026-10-01-solo-flip-origin.md"])],
            {"2026-10-01-solo-flip-origin.md": "# fixture\n\n- **Status:** open\n"},
        )
        # No EXEC-PROMPTS.md ever exists in the tree: the discovery fails
        # open, listing the audited log alone with exit 0 and no sibling
        # error instead of failing.
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-solo-flip-origin.md",
            "# fixture\n\nStatus: done\n",
        )
        self.commit(repo, "flip the audited origin to covered")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        lines = [
            line
            for line in proc.stdout.splitlines()
            if line.startswith("COLLATERAL-SERVED:")
        ]
        assert lines == [
            "COLLATERAL-SERVED: solo-flip-entry -> 2026-10-01-solo-flip-origin.md"
        ], proc.stdout
        assert "EXEC-PROMPTS" not in proc.stdout
        assert "tool_error" not in proc.stdout

    def test_archive_move_in_range_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("move-entry", ["2026-10-01-move-origin.md"])],
            {"2026-10-01-move-origin.md": "# fixture\n\n- **Status:** open\n"},
        )
        (repo / "docs/history/backlog/2026-10-01-move-origin.md").unlink()
        self.write(
            repo,
            "docs/history/backlog/completed/2026-10-01-move-origin.md",
            "# fixture moved\n",
        )
        self.commit(repo, "archive the covered row")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            "COLLATERAL-SERVED: move-entry -> 2026-10-01-move-origin.md"
            in proc.stdout
        )

    def test_covered_row_deleted_in_range_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("del-entry", ["2026-10-01-del-origin.md"])],
            {"2026-10-01-del-origin.md": "# fixture\n\nStatus: covered\n"},
        )
        (repo / "docs/history/backlog/2026-10-01-del-origin.md").unlink()
        self.commit(repo, "delete the covered row (delete-not-stub)")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            "COLLATERAL-SERVED: del-entry -> 2026-10-01-del-origin.md"
            in proc.stdout
        )

    def test_mixed_entry_with_one_live_origin_never_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [
                entry(
                    "mixed-entry",
                    ["2026-10-01-mx-served.md", "2026-10-01-mx-live.md"],
                )
            ],
            {
                "2026-10-01-mx-served.md": "# fixture\n\nStatus: done\n",
                "2026-10-01-mx-live.md": "# fixture\n\n- **Status:** open\n",
            },
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-mx-served.md",
            "# fixture\n\nStatus: covered\n",
        )
        self.commit(repo, "restate the served origin")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "COLLATERAL-SERVED:" not in proc.stdout

    def test_all_served_already_at_base_never_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("foreign-entry", ["2026-10-01-foreign-origin.md"])],
            {"2026-10-01-foreign-origin.md": "# fixture\n\nStatus: done\n"},
        )
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "COLLATERAL-SERVED:" not in proc.stdout

    def test_origin_absent_at_both_never_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [
                entry(
                    "absent-entry",
                    ["2026-10-01-absent-origin.md", "2026-10-01-abs-flip.md"],
                )
            ],
            {
                "2026-10-01-abs-flip.md": "# fixture\n\n- **Status:** open\n",
                # absent-origin.md is cited by the log but never written.
            },
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-abs-flip.md",
            "# fixture\n\nStatus: done\n",
        )
        self.commit(repo, "flip the second origin; the first stays absent")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "COLLATERAL-SERVED:" not in proc.stdout

    def test_live_or_deferred_at_base_deleted_in_range_never_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [
                entry("nodel-entry", ["2026-10-01-nd-live.md", "2026-10-01-nd-def.md"]),
            ],
            {
                "2026-10-01-nd-live.md": "# fixture\n\n- **Status:** open\n",
                "2026-10-01-nd-def.md": "# fixture\n\n- **Status:** open\n",
            },
        )
        (repo / "docs/history/backlog/2026-10-01-nd-live.md").unlink()
        (repo / "docs/history/backlog/2026-10-01-nd-def.md").unlink()
        self.write(
            repo,
            "docs/history/backlog/deferred/2026-10-01-nd-def.md",
            "# fixture deferred\n",
        )
        self.commit(repo, "delete the live row and defer the other")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "COLLATERAL-SERVED:" not in proc.stdout

    def test_reopened_covered_row_never_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("reopen-entry", ["2026-10-01-reopen-origin.md"])],
            {"2026-10-01-reopen-origin.md": "# fixture\n\nStatus: done\n"},
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-reopen-origin.md",
            "# fixture\n\n- **Status:** open\n",
        )
        self.commit(repo, "reopen the covered row")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "COLLATERAL-SERVED:" not in proc.stdout

    def test_deferred_at_base_and_head_never_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("defstay-entry", ["2026-10-01-defstay-origin.md"])],
            {"2026-10-01-defstay-origin.md": "# fixture\n\n- **Status:** open\n"},
        )
        (repo / "docs/history/backlog/2026-10-01-defstay-origin.md").unlink()
        self.write(
            repo,
            "docs/history/backlog/deferred/2026-10-01-defstay-origin.md",
            "# fixture deferred\n",
        )
        self.commit(repo, "defer the origin (still actionable)")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "COLLATERAL-SERVED:" not in proc.stdout

    def test_deferred_at_base_turned_served_lists_with_that_origin(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("defserved-entry", ["2026-10-01-ds-origin.md"])],
            {"2026-10-01-ds-origin.md": "# fixture\n\n- **Status:** open\n"},
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-ds-origin.md",
            "# fixture\n\nStatus: done\n",
        )
        self.commit(repo, "serve the deferred origin")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            "COLLATERAL-SERVED: defserved-entry -> 2026-10-01-ds-origin.md"
            in proc.stdout
        )

    def test_own_entry_removed_before_discovery_never_lists(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("own-entry", ["2026-10-01-own-origin.md"])],
            {"2026-10-01-own-origin.md": "# fixture\n\nStatus: done\n"},
        )
        # The landing pruned its own dispatch entry before discovery runs:
        # the log at HEAD no longer carries the entry.
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune the own entry with its receipt")
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "own-entry" not in proc.stdout

    def test_discovery_run_is_read_only(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [entry("ro-entry", ["2026-10-01-ro-origin.md"])],
            {"2026-10-01-ro-origin.md": "# fixture\n\nStatus: done\n"},
        )
        self.write(
            repo,
            "docs/history/backlog/2026-10-01-ro-origin.md",
            "# fixture\n\nStatus: covered\n",
        )
        self.commit(repo, "restate the served origin")
        log_before = (repo / LOG_REL).read_text(encoding="utf-8")
        origin_before = {
            p.name: p.read_text(encoding="utf-8")
            for p in sorted((repo / "docs/history/backlog").rglob("*.md"))
        }
        proc = self.discover(repo, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (repo / LOG_REL).read_text(encoding="utf-8") == log_before
        origin_after = {
            p.name: p.read_text(encoding="utf-8")
            for p in sorted((repo / "docs/history/backlog").rglob("*.md"))
        }
        assert origin_after == origin_before
        assert self.git(repo, "status", "--porcelain").strip() == ""

    def test_unresolvable_base_is_tool_error(self, tmp_path):
        repo = tmp_path
        self.seed(
            repo,
            [entry("te-entry", ["2026-10-01-te-origin.md"])],
            {"2026-10-01-te-origin.md": "# fixture\n\nStatus: done\n"},
        )
        proc = self.discover(repo, "no-such-ref")
        assert proc.returncode == 3, proc.stdout + proc.stderr
        assert self.final_line_is_tool_error(proc)

    def final_line_is_tool_error(self, proc: subprocess.CompletedProcess) -> bool:
        lines = proc.stdout.strip().splitlines()
        return bool(lines) and lines[-1] == "OUTCOME: tool_error"

class TestReceiptRepair:
    """The ``--repair`` landing mode and the promoted receipt-line audit
    class (the pending-receipt-removal-audit-promotion plan): exact
    restoration from committed bytes, one-for-one reconciliation by
    full-line identity and multiplicity, idempotence, read-only
    defaults, and the named unrecoverable/conflict conditions."""

    def git(self, repo: Path, *args: str) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, f"git {args}: {proc.stderr}"
        return proc.stdout

    def write(self, repo: Path, rel: str, text: str) -> None:
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, repo: Path, message: str) -> str:
        self.git(repo, "add", "-A")
        self.git(
            repo,
            "-c",
            "user.name=Prune Audit Fixture",
            "-c",
            "user.email=prune-audit-fixture@example.test",
            "commit",
            "-m",
            message,
        )
        return self.git(repo, "rev-parse", "HEAD").strip()

    PLAN_LEDGER_REL = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
    LEDGER_HEADER = "# fixture receipt ledger header\n"

    def seed(self, repo: Path, receipts: list[str]) -> str:
        """A committed log beside its committed receipt ledger carrying
        the given receipt lines (the receipt home): the base for the
        repair tests."""
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        self.write(
            repo,
            LOG_REL,
            log_text([entry("live-entry", ["2026-10-01-live.md"])]),
        )
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.LEDGER_HEADER + "".join(f"{line}\n" for line in receipts),
        )
        return self.commit(repo, "seed the log and its receipt ledger")

    def run(self, repo: Path, base: str, repair: bool) -> subprocess.CompletedProcess:
        args = [sys.executable, str(SCRIPT), "--prune-audit", "--base", base]
        if repair:
            args.append("--repair")
        args.append(str(repo / LOG_REL))
        return subprocess.run(
            args, capture_output=True, text=True, timeout=60, env=fixture_env()
        )

    def final_line(self, proc: subprocess.CompletedProcess) -> str:
        lines = proc.stdout.strip().splitlines()
        assert lines, proc.stdout + proc.stderr
        return lines[-1]

    def strip_receipt(self, repo: Path, line: str, commit_message: str) -> str:
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}").replace(
                line + "\n", ""
            ),
        )
        return self.commit(repo, commit_message)

    def test_committed_deletion_is_restored_and_rerun_passes(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        base = self.seed(repo, [line])
        self.strip_receipt(repo, line, "delete the receipt line without a witness")
        first = self.run(repo, base, repair=False)
        assert first.returncode == 1, first.stdout + first.stderr
        assert "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS: ghost-a" in first.stdout
        assert self.final_line(first) == "OUTCOME: fail"
        # The landing repair restores the exact bytes into the receipt
        # ledger (the receipt home) and the rerun passes.
        proc = self.run(repo, base, repair=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "PRUNE-OK: ghost-a -> landing (repair reconciliation" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail" or self.final_line(proc) == "OUTCOME: pass"
        assert self.final_line(proc) == "OUTCOME: pass"
        worktree = (repo / self.PLAN_LEDGER_REL).read_text(encoding="utf-8")
        assert line in worktree
        assert line in self.git(repo, "show", f":{self.PLAN_LEDGER_REL}")
        # The log is never a restore target: its bytes stay untouched.
        log_after = self.git(repo, "show", f"HEAD:{LOG_REL}")
        assert line not in (repo / LOG_REL).read_text(encoding="utf-8")
        assert (repo / LOG_REL).read_text(encoding="utf-8") == log_after
        # Idempotence: the second repair makes no further change.
        before = worktree
        again = self.run(repo, base, repair=True)
        assert again.returncode == 0, again.stdout + again.stderr
        assert (repo / self.PLAN_LEDGER_REL).read_text(encoding="utf-8") == before

    def test_legacy_in_log_deletion_restores_into_the_ledger(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: legacy-home -> abc1234"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        # The pre-migration shape: the receipt lives in the log body
        # beside an empty committed receipt ledger.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("live-entry", ["2026-10-01-live.md"])], [line]
            ),
        )
        self.write(repo, self.PLAN_LEDGER_REL, self.LEDGER_HEADER)
        base = self.commit(repo, "seed the log with an in-log receipt")
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}").replace(line + "\n", ""),
        )
        self.commit(repo, "delete the in-log receipt line without a witness")
        proc = self.run(repo, base, repair=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        # The restoration lands in the receipt ledger (the receipt
        # home), never back into the log body.
        assert line in (repo / self.PLAN_LEDGER_REL).read_text(
            encoding="utf-8"
        )
        assert line in self.git(repo, "show", f":{self.PLAN_LEDGER_REL}")
        assert line not in (repo / LOG_REL).read_text(encoding="utf-8")

    def test_whole_ledger_worktree_loss_recreates_the_fixed_header(
        self, tmp_path
    ):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: headerless -> abc1234"
        base = self.seed(repo, [line])
        self.strip_receipt(repo, line, "delete the receipt line without a witness")
        # Whole-ledger worktree loss: the tracked ledger's working-tree
        # file is gone, so the repair's absence-create arm must recreate
        # it with the fixed header line ahead of the restored receipt
        # line. (A ledger never tracked at all cannot apply: the index
        # update leg refuses untracked paths and the insertion rolls
        # back, the accepted limitation the safety suite pins.)
        (repo / self.PLAN_LEDGER_REL).unlink()
        proc = self.run(repo, base, repair=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        expected_header = (
            "Receipt ledger for docs/history/backlog/PLAN-PROMPTS.md, that "
            "log's receipt home of record (added 2026-11-21, plan "
            "docs/history/plans/2026-11-21-rolling-log-prune-receipt-"
            "accumulation.md): append-only, one receipt line per line, byte "
            "grammar identical to the in-log receipt form pinned in the "
            "shared Standing rules block.\n"
        )
        expected = expected_header + line + "\n"
        assert (
            (repo / self.PLAN_LEDGER_REL).read_text(encoding="utf-8")
            == expected
        )
        # The index image keeps its exact prior bytes (the fixture's own
        # seeded header) with only the restored receipt line appended;
        # header injection is absence-create only, never index rewriting.
        assert (
            self.git(repo, "show", f":{self.PLAN_LEDGER_REL}")
            == self.LEDGER_HEADER + line + "\n"
        )
        # The recreated header is byte-identical to the tracked receipt
        # ledger's first line (the canonical seeded shape; repo bytes
        # read per the TestPromptLogStandingRulesPreamble widening).
        tracked_first_line = (
            (SCRIPT.parent.parent / self.PLAN_LEDGER_REL)
            .read_text(encoding="utf-8")
            .splitlines(True)[0]
        )
        assert expected_header == tracked_first_line

    def test_whole_sibling_log_worktree_loss_fails_the_repair(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        # The audited log beside its committed receipt ledger, the
        # sibling log committed too, so its whole-file loss reads as a
        # committed loss and never the benign never-committed absence.
        self.write(
            repo,
            LOG_REL,
            log_text([entry("live-entry", ["2026-10-01-live.md"])]),
        )
        self.write(repo, self.PLAN_LEDGER_REL, self.LEDGER_HEADER + f"{line}\n")
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("sibling-live", ["2026-10-02-live.md"])]),
        )
        base = self.commit(repo, "seed both logs and the receipt ledger")
        self.strip_receipt(repo, line, "delete the receipt line without a witness")
        # The committed sibling log's whole working-tree file is gone.
        (repo / EXEC_LOG_REL).unlink()
        proc = self.run(repo, base, repair=True)
        # The whole-file loss names itself and fails the mode (the
        # fail-loud predecessor behavior) even though the restorable
        # receipt need still applies: recovery and the exit are
        # orthogonal.
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"RECEIPT-REPAIR-UNRECOVERABLE: {EXEC_LOG_REL}: the "
            "working-tree image is absent while the log is committed"
        ) in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"
        assert "PRUNE-OK" not in proc.stdout
        # The restoration still landed in the receipt ledger (the
        # receipt home), both images.
        assert line in (repo / self.PLAN_LEDGER_REL).read_text(
            encoding="utf-8"
        )
        assert line in self.git(repo, "show", f":{self.PLAN_LEDGER_REL}")
        # The lost log itself is never recreated by the repair.
        assert not (repo / EXEC_LOG_REL).exists()

    def test_default_audit_fails_on_committed_sibling_log_worktree_loss(
        self, tmp_path
    ):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        # Both logs and the receipt ledger committed, no receipt delta
        # anywhere (the receipt survives at HEAD and in the worktree):
        # the committed sibling log's whole working-tree file is simply
        # gone, so the default prune-audit must fail naming the loss
        # instead of auditing the absence-mapped empty images as pass.
        self.write(
            repo,
            LOG_REL,
            log_text([entry("live-entry", ["2026-10-01-live.md"])]),
        )
        self.write(repo, self.PLAN_LEDGER_REL, self.LEDGER_HEADER + f"{line}\n")
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("sibling-live", ["2026-10-02-live.md"])]),
        )
        base = self.commit(repo, "seed both logs and the receipt ledger")
        (repo / EXEC_LOG_REL).unlink()
        proc = self.run(repo, base, repair=False)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            f"PENDING-SOURCE-WORKTREE-LOSS: {EXEC_LOG_REL} committed but "
            "absent from the working tree"
        ) in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"
        assert "OUTCOME: pass" not in proc.stdout

    def test_repair_rerun_after_whole_log_loss_still_fails(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        # The whole-sibling-log-loss repair fails; the rerun must not
        # pass either: the applied ledger restoration reconciles the
        # committed receipt deletion, but the loss persists, so the
        # worktree-presence probe names it on the second invocation.
        self.write(
            repo,
            LOG_REL,
            log_text([entry("live-entry", ["2026-10-01-live.md"])]),
        )
        self.write(repo, self.PLAN_LEDGER_REL, self.LEDGER_HEADER + f"{line}\n")
        self.write(
            repo,
            EXEC_LOG_REL,
            log_text([entry("sibling-live", ["2026-10-02-live.md"])]),
        )
        base = self.commit(repo, "seed both logs and the receipt ledger")
        self.strip_receipt(repo, line, "delete the receipt line without a witness")
        (repo / EXEC_LOG_REL).unlink()
        first = self.run(repo, base, repair=True)
        assert first.returncode == 1, first.stdout + first.stderr
        assert not (repo / EXEC_LOG_REL).exists()
        second = self.run(repo, base, repair=True)
        assert second.returncode == 1, second.stdout + second.stderr
        assert (
            f"PENDING-SOURCE-WORKTREE-LOSS: {EXEC_LOG_REL} committed but "
            "absent from the working tree"
        ) in second.stdout
        assert self.final_line(second) == "OUTCOME: fail"
        assert "OUTCOME: pass" not in second.stdout
        # The rerun's reconciliation must not duplicate the restored
        # receipt line in the ledger.
        assert (
            (repo / self.PLAN_LEDGER_REL).read_text(encoding="utf-8").count(
                line
            )
            == 1
        )

    def test_multiplicity_one_pending_readd_reconciles_one_deletion(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: dup -> abc1234"
        base = self.seed(repo, [line, line])
        self.strip_receipt(repo, line, "delete both identical receipt copies")
        # One pending restoration of the identical line.
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}") + line + "\n",
        )
        proc = self.run(repo, base, repair=False)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        # Exactly one occurrence reconciled; the second stays named.
        assert proc.stdout.count("(repair reconciliation") == 1
        assert "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS: dup" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_ambiguous_source_is_named_never_invented(self, tmp_path):
        repo = tmp_path
        base = self.seed(
            repo,
            [
                "PLAN-PROMPTS-PRUNE: amb -> aaa1111",
                "PLAN-PROMPTS-PRUNE: amb -> bbb2222",
            ],
        )
        # One commit deletes both distinct variants of the same slug:
        # no unique exact source exists, so the repair names the line
        # and never invents either variant.
        self.write(repo, self.PLAN_LEDGER_REL, self.LEDGER_HEADER)
        self.commit(repo, "delete both ambiguous receipt variants")
        proc = self.run(repo, base, repair=True)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "RECEIPT-REPAIR-UNRECOVERABLE: amb" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"
        worktree = (repo / self.PLAN_LEDGER_REL).read_text(encoding="utf-8")
        assert "PLAN-PROMPTS-PRUNE: amb" not in worktree

    def test_default_invocation_is_read_only(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        base = self.seed(repo, [line])
        self.strip_receipt(repo, line, "delete the receipt line without a witness")
        before_worktree = (repo / self.PLAN_LEDGER_REL).read_bytes()
        before_index = self.git(repo, "show", f":{self.PLAN_LEDGER_REL}")
        proc = self.run(repo, base, repair=False)
        assert proc.returncode == 1
        assert (repo / self.PLAN_LEDGER_REL).read_bytes() == before_worktree
        assert self.git(repo, "show", f":{self.PLAN_LEDGER_REL}") == before_index

    def test_pending_deletion_is_repaired_in_both_images(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        base = self.seed(repo, [line])
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}").replace(
                line + "\n", ""
            ),
        )
        self.git(repo, "add", self.PLAN_LEDGER_REL)
        proc = self.run(repo, base, repair=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        worktree = (repo / self.PLAN_LEDGER_REL).read_text(encoding="utf-8")
        index = self.git(repo, "show", f":{self.PLAN_LEDGER_REL}")
        assert line in worktree
        assert line in index
        # No duplication: each image holds exactly one copy of the
        # restored line.
        assert worktree.count(line) == 1
        assert index.count(line) == 1

    def test_staged_index_deletion_with_current_worktree_never_duplicates(
        self, tmp_path
    ):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        base = self.seed(repo, [line])
        # The staged-index deletion with an up-to-date worktree: the
        # index image loses the receipt line while the working tree
        # keeps its HEAD bytes.
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}").replace(
                line + "\n", ""
            ),
        )
        self.git(repo, "add", self.PLAN_LEDGER_REL)
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}"),
        )
        proc = self.run(repo, base, repair=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        worktree = (repo / self.PLAN_LEDGER_REL).read_text(encoding="utf-8")
        index = self.git(repo, "show", f":{self.PLAN_LEDGER_REL}")
        # The index regains the line through the staging blob; the
        # working tree already held it and gains no duplicate copy.
        assert worktree.count(line) == 1
        assert index.count(line) == 1

    def test_unrelated_staged_bytes_survive_the_repair(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        base = self.seed(repo, [line])
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}").replace(
                line + "\n", ""
            ),
        )
        self.git(repo, "add", self.PLAN_LEDGER_REL)
        # An unrelated staged edit in another file.
        self.write(repo, "docs/unrelated.txt", "keep me\n")
        self.git(repo, "add", "docs/unrelated.txt")
        proc = self.run(repo, base, repair=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        staged = self.git(repo, "diff", "--cached", "--name-only")
        assert "docs/unrelated.txt" in staged
        assert (
            self.git(repo, "show", ":docs/unrelated.txt") == "keep me\n"
        )


class TestReceiptRepairSafety:
    """The repair mode's safety arms (the plan's Done-when bar): the
    fresh-read retry settles a concurrent unrelated edit, a persistently
    moving image reports the conflict and inserts nothing, and a partway
    index-update failure rolls the worktree insertion back."""

    def git(self, repo: Path, *args: str) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, f"git {args}: {proc.stderr}"
        return proc.stdout

    def write(self, repo: Path, rel: str, text: str) -> None:
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, repo: Path, message: str) -> str:
        self.git(repo, "add", "-A")
        self.git(
            repo,
            "-c",
            "user.name=Prune Audit Fixture",
            "-c",
            "user.email=prune-audit-fixture@example.test",
            "commit",
            "-m",
            message,
        )
        return self.git(repo, "rev-parse", "HEAD").strip()

    def final_line(self, proc: subprocess.CompletedProcess) -> str:
        lines = proc.stdout.strip().splitlines()
        assert lines, proc.stdout + proc.stderr
        return lines[-1]

    PLAN_LEDGER_REL = "docs/history/backlog/PLAN-PROMPTS-receipts.md"

    def seed_pending_deletion(self, repo: Path) -> tuple[str, str]:
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        line = "PLAN-PROMPTS-PRUNE: ghost-a -> abc1234"
        self.write(
            repo,
            LOG_REL,
            log_text([entry("live-entry", ["2026-10-01-live.md"])]),
        )
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            "# fixture receipt ledger header\n\n" + line + "\n",
        )
        base = self.commit(repo, "seed the log and its receipt ledger")
        return base, line

    def test_partway_index_failure_rolls_worktree_back(self, tmp_path):
        import check_prompt_log_origins as m

        repo = tmp_path
        base, line = self.seed_pending_deletion(repo)
        # The staged deletion leaves the receipt ledger untracked in the
        # index, so the repair's index update leg has no tracked mode to
        # keep and fails after the worktree insertion landed: the
        # rollback arm.
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}").replace(
                line + "\n", ""
            ),
        )
        self.git(repo, "rm", "--cached", "--quiet", self.PLAN_LEDGER_REL)
        args = [
            sys.executable, str(SCRIPT),
            "--prune-audit", "--repair", "--base", base, str(repo / LOG_REL),
        ]
        proc = subprocess.run(
            args, capture_output=True, text=True, timeout=60, env=fixture_env()
        )
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "RECEIPT-REPAIR-CONFLICT" in proc.stdout
        assert "rolled back" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"
        # Both images retain their pre-repair content.
        assert line not in (repo / self.PLAN_LEDGER_REL).read_text(
            encoding="utf-8"
        )

    def test_concurrent_edit_settles_on_the_fresh_read_retry(self, tmp_path):
        import check_prompt_log_origins as m

        repo = tmp_path
        base, line = self.seed_pending_deletion(repo)
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}").replace(
                line + "\n", ""
            ),
        )
        self.commit(repo, "delete the receipt line")
        real_reader = m._worktree_text
        state = {"reads": 0}

        def flaky_reader(path):
            text = real_reader(path)
            state["reads"] += 1
            if state["reads"] == 1:
                # A concurrent writer lands an unrelated byte after the
                # compose read, so the fresh-read verification mismatches
                # once and the compose retries.
                path.write_text(
                    text + "concurrent unrelated byte\n", encoding="utf-8"
                )
            return real_reader(path)

        ledger_path = repo / self.PLAN_LEDGER_REL
        out = io.StringIO()
        with mock.patch.object(m, "_worktree_text", flaky_reader):
            code = m.prune_audit_repair(repo / LOG_REL, repo, base, out)
        assert code == 0, out.getvalue()
        text = ledger_path.read_text(encoding="utf-8")
        assert line in text
        assert "concurrent unrelated byte" in text

    def test_persistent_conflict_inserts_nothing(self, tmp_path):
        import check_prompt_log_origins as m

        repo = tmp_path
        base, line = self.seed_pending_deletion(repo)
        self.write(
            repo,
            self.PLAN_LEDGER_REL,
            self.git(repo, "show", f"HEAD:{self.PLAN_LEDGER_REL}").replace(
                line + "\n", ""
            ),
        )
        self.commit(repo, "delete the receipt line")
        real_reader = m._worktree_text
        state = {"reads": 0}

        def churning_reader(path):
            text = real_reader(path)
            state["reads"] += 1
            path.write_text(
                text + f"churn {state['reads']}\n", encoding="utf-8"
            )
            return real_reader(path)

        ledger_path = repo / self.PLAN_LEDGER_REL
        out = io.StringIO()
        with mock.patch.object(m, "_worktree_text", churning_reader):
            code = m.prune_audit_repair(repo / LOG_REL, repo, base, out)
        assert code == 1
        assert "RECEIPT-REPAIR-CONFLICT" in out.getvalue()
        assert "kept changing" in out.getvalue()
        # The repair inserted nothing: the receipt line is still absent.
        assert line not in ledger_path.read_text(encoding="utf-8")


class TestTipRecognition:
    """The tip-recognition classification class (the
    prune-audit-standing-flags plan): the audited tip's committed log
    image witnessing what a removal commit's own images lack. A tip-side
    ledger line naming the removed slug with a token resolvable at the
    tip re-classifies an entry removal ``PRUNE-OK`` (tip receipt); an
    eaten receipt line's exact committed bytes back at the committed tip
    image re-classify the pure receipt-line deletion ``PRUNE-OK`` (tip
    restoration), one draw per byte-identical copy. Negatives stay
    flagged: a token resolving through neither probe (prose, the
    in-commit ``landing`` literal, a dead digest) never fires the tip
    receipt, and a fresh non-byte-identical line never restores an eaten
    line."""

    def git(self, repo: Path, *args: str) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, f"git {args}: {proc.stderr}"
        return proc.stdout

    def write(self, repo: Path, rel: str, text: str) -> None:
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, repo: Path, message: str) -> str:
        self.git(repo, "add", "-A")
        self.git(
            repo,
            "-c",
            "user.name=Prune Audit Fixture",
            "-c",
            "user.email=prune-audit-fixture@example.test",
            "commit",
            "-m",
            message,
        )
        return self.git(repo, "rev-parse", "HEAD").strip()

    def audit(
        self, log_path: Path, base: str, head: str | None = None
    ) -> subprocess.CompletedProcess:
        args = [sys.executable, str(SCRIPT), "--prune-audit", "--base", base]
        if head is not None:
            args += ["--head", head]
        args.append(str(log_path))
        return subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )

    def final_line(self, proc: subprocess.CompletedProcess) -> str:
        lines = proc.stdout.strip().splitlines()
        assert lines, proc.stdout + proc.stderr
        return lines[-1]

    def init_repo_with_log(
        self, repo: Path, sections: list[str], message: str
    ) -> str:
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        self.write(repo, LOG_REL, log_text(sections))
        return self.commit(repo, message)

    def seed_ledger(self, repo: Path, receipts: list[str]) -> str:
        """A committed log carrying a kept entry and the given receipt
        ledger lines: the base for the eaten-line recognition tests."""
        self.git(repo, "-c", "init.defaultBranch=main", "init")
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("kept-entry", ["2026-10-01-kept.md"])], receipts
            ),
        )
        return self.commit(
            repo, "seed the log with an entry and its receipt ledger"
        )

    def strip_line(self, repo: Path, line: str, message: str) -> str:
        """One commit deleting the exact receipt-ledger line (the ledger
        rewrite's eat shape); the kept entry stays."""
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}").replace(line + "\n", ""),
        )
        return self.commit(repo, message)

    def test_tip_receipt_witnesses_receiptless_removal(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("backfilled-prune", ["2026-10-01-backfilled-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # The subclass A receipt-less shape: the removal commit carries no
        # receipt at all, so the flag stands while the tip lacks a line.
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune backfilled-prune without any receipt")
        removal = self.git(repo, "rev-parse", "HEAD").strip()
        before = self.audit(repo / LOG_REL, base)
        assert before.returncode == 1, before.stdout + before.stderr
        assert "REMOVED-WITHOUT-WITNESS: backfilled-prune" in before.stdout
        # The backfilled tip line names the removal commit's full digest,
        # resolved by git in the fixture's own command (resolve-at-use),
        # with the trailing rationale prose the ledger grammar tolerates.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [
                    f"EXEC-PROMPTS-PRUNE: backfilled-prune -> {removal}"
                    " (backfilled: fixture rationale prose after the token)"
                ],
            ),
        )
        self.commit(repo, "backfill the receipt line at the tip")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: backfilled-prune -> {removal} (tip receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert "1 removals (1 by log ledger)" in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_tip_receipt_path_token_resolves_through_tip_tree(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("path-tip-prune", ["2026-10-01-path-tip-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune path-tip-prune without any receipt")
        # The tip line's token is an in-tree path that exists at the
        # audited tip but not at the removal commit's tree: the path probe
        # is the tip's tree. The basename carries none of the slug's
        # hyphen-bounded segments, so the plan-file witness never decides.
        witness_rel = "docs/history/plans/2026-11-01-tip-path-unrelated.md"
        self.write(repo, witness_rel, "# fixture tip witness surface\n")
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [f"PLAN-PROMPTS-PRUNE: path-tip-prune -> {witness_rel}"],
            ),
        )
        self.commit(repo, "backfill the path-token receipt at the tip")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: path-tip-prune -> {witness_rel} (tip receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_tip_receipt_resolves_from_the_receipt_ledger_image(self, tmp_path):
        repo = tmp_path
        ledger_rel = "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        self.init_repo_with_log(
            repo,
            [entry("ledger-tip-prune", ["2026-10-01-ledger-tip-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune ledger-tip-prune without any receipt")
        removal = self.git(repo, "rev-parse", "HEAD").strip()
        before = self.audit(repo / LOG_REL, base)
        assert before.returncode == 1, before.stdout + before.stderr
        assert "REMOVED-WITHOUT-WITNESS: ledger-tip-prune" in before.stdout
        # The backfilled receipt appends to the sibling receipt ledger
        # (the receipt home), and the tip receipt resolves from that
        # ledger source of the tip's committed receipt text.
        self.write(
            repo,
            ledger_rel,
            "# fixture receipt ledger header\n\n"
            + f"PLAN-PROMPTS-PRUNE: ledger-tip-prune -> {removal}"
            + " (backfilled into the receipt home)\n",
        )
        self.commit(repo, "backfill the receipt into the ledger at the tip")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert (
            f"PRUNE-OK: ledger-tip-prune -> {removal} (tip receipt)"
            in proc.stdout
        )
        assert "REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"

    def test_committed_restoration_reads_the_committed_tip_image(self, tmp_path):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: restored-once -> 0f39e725c"
        base = self.seed_ledger(repo, [line])
        # The ledger rewrite eats the line (a pure receipt-line deletion).
        self.strip_line(repo, line, "rewrite the ledger without the line")
        first = self.audit(repo / LOG_REL, base)
        assert first.returncode == 1, first.stdout + first.stderr
        assert (
            "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS: restored-once" in first.stdout
        )
        # The committed byte-exact restoration: recognition survives the
        # restore being committed.
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}") + line + "\n",
        )
        self.commit(repo, "restore the eaten receipt line byte-exact")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert proc.stdout.count("(tip restoration)") == 1
        assert "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: pass"
        # A later uncommitted working-tree mutation of the restored line
        # never changes the committed classification: the recognition
        # reads the committed tip image, and the uncommitted deletion is
        # the pending layer's own finding.
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}").replace(
                line, line + " (drifted)"
            ),
        )
        reproc = self.audit(repo / LOG_REL, base)
        assert reproc.stdout.count("(tip restoration)") == 1
        assert "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS" not in reproc.stdout
        assert "1 pending receipt flag(s)" in reproc.stdout
        assert self.final_line(reproc) == "OUTCOME: fail"

    def test_unresolvable_tip_token_and_drifted_restoration_stay_flagged(
        self, tmp_path
    ):
        repo = tmp_path
        # (a) A later tip line whose token is prose (the subclass C
        # defect's `landed <abbrev>` shape) resolves through neither
        # probe, so the receipt-less removal stays flagged.
        self.init_repo_with_log(
            repo,
            [entry("prose-prune", ["2026-10-01-prose-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune prose-prune without any receipt")
        short = self.git(repo, "rev-parse", "--short", "HEAD").strip()
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [],
                [
                    "EXEC-PROMPTS-PRUNE: prose-prune -> landed 5fd2cd482"
                    " (prose rationale, no resolvable token)"
                ],
            ),
        )
        self.commit(repo, "backfill a prose-token receipt line at the tip")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert (
            "REMOVED-WITHOUT-WITNESS: prose-prune"
            f" (commit {short} prune prose-prune without any receipt)"
            in proc.stdout
        )
        assert "(tip receipt)" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"
        # (b) A ledger rewrite's fresh, non-byte-identical re-add naming
        # the eaten slug with a RESOLVABLE token never restores the eaten
        # line: byte identity is the only restoration criterion, and the
        # slug-token disjunct never clears an eaten-line flag.
        other = tmp_path / "drift"
        other.mkdir()
        eaten = "PLAN-PROMPTS-PRUNE: drift-prune -> 0f39e725c"
        base_b = self.seed_ledger(other, [eaten])
        self.strip_line(other, eaten, "rewrite the ledger without the line")
        self.write(
            other,
            LOG_REL,
            self.git(other, "show", f"HEAD:{LOG_REL}")
            + f"PLAN-PROMPTS-PRUNE: drift-prune -> {base_b}"
            " (fresh rewritten rationale)\n",
        )
        self.commit(other, "re-add a fresh drifted line for the eaten slug")
        drift = self.audit(other / LOG_REL, base_b)
        assert drift.returncode == 1, drift.stdout + drift.stderr
        assert (
            "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS: drift-prune" in drift.stdout
        )
        assert "(tip restoration)" not in drift.stdout
        assert self.final_line(drift) == "OUTCOME: fail"

    def test_two_removals_of_one_line_reconcile_one_draw_per_tip_copy(
        self, tmp_path
    ):
        repo = tmp_path
        line = "PLAN-PROMPTS-PRUNE: twice-removed -> 0f39e725c"
        base = self.seed_ledger(repo, [line])
        # Two committed removals of the same line, each followed by a
        # byte-exact re-add; the tip carries exactly one copy.
        self.strip_line(repo, line, "first removal of the receipt line")
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}") + line + "\n",
        )
        self.commit(repo, "first byte-exact restoration")
        self.strip_line(repo, line, "second removal of the receipt line")
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}") + line + "\n",
        )
        self.commit(repo, "second byte-exact restoration")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        # One draw per byte-identical tip copy: exactly one removal
        # reconciles, the other stays named.
        assert proc.stdout.count("(tip restoration)") == 1
        assert (
            proc.stdout.count(
                "RECEIPT-LINE-REMOVED-WITHOUT-WITNESS: twice-removed"
            )
            == 1
        )
        assert self.final_line(proc) == "OUTCOME: fail"

    def test_head_pinned_tip_image_never_reads_working_tree(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [entry("pinned-prune", ["2026-10-01-pinned-origin.md"])],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(repo, LOG_REL, log_text([]))
        self.commit(repo, "prune pinned-prune without any receipt")
        removal = self.git(repo, "rev-parse", "HEAD").strip()
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [], [f"EXEC-PROMPTS-PRUNE: pinned-prune -> {removal}"]
            ),
        )
        self.commit(repo, "backfill the receipt line at the tip")
        # (a) An explicit --head pins the tip image to that commit: the
        # pre-backfill tip carries no line, so the flag stands even
        # though the real tip's committed image would clear it.
        pinned = self.audit(repo / LOG_REL, base, head=removal)
        assert pinned.returncode == 1, pinned.stdout + pinned.stderr
        assert "REMOVED-WITHOUT-WITNESS: pinned-prune" in pinned.stdout
        assert "(tip receipt)" not in pinned.stdout
        # (b) Uncommitted working-tree drift at the real tip never
        # feeds the recognition: an UNCOMMITTED ledger-line addition
        # drifts the working-tree image without touching the committed
        # tip, and the committed-tip audit still classifies from HEAD's
        # image (a pure addition draws no pending budget).
        self.write(
            repo,
            LOG_REL,
            self.git(repo, "show", f"HEAD:{LOG_REL}")
            + "PLAN-PROMPTS-PRUNE: unrelated-drift -> docs\n",
        )
        drift = self.audit(repo / LOG_REL, base)
        assert drift.returncode == 0, drift.stdout + drift.stderr
        assert f"PRUNE-OK: pinned-prune -> {removal} (tip receipt)" in (
            drift.stdout
        )
        assert self.final_line(drift) == "OUTCOME: pass"

    def test_mismatched_slug_tip_line_never_witnesses(self, tmp_path):
        repo = tmp_path
        self.init_repo_with_log(
            repo,
            [
                entry("solo-prune", ["2026-10-01-solo-origin.md"]),
                entry("other-kept", ["2026-10-01-other-origin.md"]),
            ],
            "seed the log",
        )
        base = self.git(repo, "rev-parse", "HEAD").strip()
        # Remove solo-prune without any receipt, keeping other-kept.
        self.write(repo, LOG_REL, log_text([entry("other-kept", [
            "2026-10-01-other-origin.md",
        ])]))
        self.commit(repo, "prune solo-prune without any receipt")
        removal = self.git(repo, "rev-parse", "HEAD").strip()
        before = self.audit(repo / LOG_REL, base)
        assert before.returncode == 1, before.stdout + before.stderr
        assert "REMOVED-WITHOUT-WITNESS: solo-prune" in before.stdout
        # A tip line naming a DIFFERENT slug, even with a resolvable
        # token, never witnesses solo-prune's removal.
        self.write(
            repo,
            LOG_REL,
            log_text_with_ledger(
                [entry("other-kept", ["2026-10-01-other-origin.md"])],
                [f"EXEC-PROMPTS-PRUNE: other-kept -> {removal}"],
            ),
        )
        self.commit(repo, "backfill a receipt line for a different slug")
        proc = self.audit(repo / LOG_REL, base)
        assert proc.returncode == 1, proc.stdout + proc.stderr
        assert "REMOVED-WITHOUT-WITNESS: solo-prune" in proc.stdout
        assert "(tip receipt)" not in proc.stdout
        assert self.final_line(proc) == "OUTCOME: fail"


class TestPromptLogStandingRulesPreamble:
    """The Standing rules preamble placement invariants over the real
    committed prompt log.

    The real-repo reads in this class are a conscious widening of the
    module's fixture-only subprocess contract (which scopes to the
    origin, prune-audit, receipt-repair, and collateral classes): this
    class reads the committed repository log bytes directly through
    ``git show HEAD:<path>`` and accepts red on checkouts without the
    preamble relocation. The repo root resolves as the suite file's
    grandparent directory and is passed explicitly to git (never
    cwd-resolved); the read runs under the suite's shared sanitized
    environment (``fixture_env``); the class never writes to the real
    repository (mutated copies live in scratch fixtures only).
    """

    LABELS = (
        "Order:",
        "Prune rule:",
        "Coverage and removal rule:",
        "Freeze rule:",
        "Not a backlog item:",
        "Writes are targeted section edits",
        "Before every write",
        "Every log write is committed",
        "Write boundary rule:",
        "Entries carry repo-relative paths",
        "An entry is a prompt",
        "Receipt vocabulary",
    )
    ORIENTATION_MARKER = "outside every entry range"
    BLOCK_HEADER = "Standing rules:"
    RECEIPT_PREFIX = "PLAN-PROMPTS-PRUNE:"

    def committed_log(self) -> str:
        """The real committed log bytes at HEAD, read through the suite
        file's grandparent repo root under the sanitized environment."""
        repo_root = Path(__file__).resolve().parent.parent
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "show", f"HEAD:{LOG_REL}"],
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert proc.returncode == 0, proc.stderr
        return proc.stdout

    def block_span(self, lines: list[str]) -> tuple[int, int]:
        """The Standing rules block's line span: the header line plus its
        bullets, the blank lines between bullets, and every wrapped
        continuation line of a bullet (a hard-wrapped rule's continuation
        never terminates the block, a receipt-prefixed line hugging a
        bullet being one such continuation). The block ends at a
        terminator, never at a continuation: an entry heading, a receipt
        line after the block's bullet run (the start of the receipt
        region), a blank line whose next non-blank line is not a bullet,
        or the end of the file."""
        start = next(
            i for i, line in enumerate(lines) if line.strip() == self.BLOCK_HEADER
        )
        end = start + 1
        while end < len(lines):
            line = lines[end]
            if line.startswith("## "):
                break
            if line.startswith(self.RECEIPT_PREFIX):
                if not self._inside_bullet_run(lines, start, end):
                    break
                # A receipt-prefixed line directly following a bullet or
                # a continuation is that bullet's wrapped continuation.
                end += 1
                continue
            if line.startswith("- "):
                end += 1
                continue
            if line.strip() == "":
                nxt = next(
                    (j for j in range(end + 1, len(lines)) if lines[j].strip()),
                    None,
                )
                if nxt is not None and lines[nxt].startswith("- "):
                    end += 1
                    continue
                break
            # Any other non-blank line: a wrapped continuation line.
            end += 1
        return start, end

    def _inside_bullet_run(
        self, lines: list[str], start: int, end: int
    ) -> bool:
        """True when the line at ``end`` directly follows the block's
        bullet-or-continuation run (the previous block line is a bullet
        or a continuation), i.e. it is itself a wrapped continuation
        rather than a post-block receipt line."""
        prev = end - 1
        if prev <= start or prev >= len(lines):
            return False
        prev_line = lines[prev]
        return prev_line.startswith("- ") or (
            prev_line.strip() != "" and not prev_line.startswith("## ")
        )

    def preamble_bounds(self, lines: list[str]) -> tuple[int, int]:
        """The preamble region: after the title line, before the first
        ``## `` entry heading."""
        first_heading = next(
            i for i, line in enumerate(lines) if line.startswith("## ")
        )
        return 1, first_heading

    def test_placement_exactly_one_block_in_preamble(self):
        lines = self.committed_log().splitlines()
        header_lines = [
            i for i, line in enumerate(lines) if line.strip() == self.BLOCK_HEADER
        ]
        assert len(header_lines) == 1, f"expected one block, found {len(header_lines)}"
        start, _ = self.block_span(lines)
        lo, hi = self.preamble_bounds(lines)
        assert lo <= start < hi, (
            f"Standing rules block at line {start} is not in the preamble "
            f"region (lines {lo}..{hi})"
        )
        first_heading = hi
        after = [line for line in lines[first_heading:]]
        assert not any(line.lstrip().startswith("- Order:") for line in after), (
            "Order bullet bytes appear after the first entry heading"
        )

    def test_label_set_in_preamble_block(self):
        lines = self.committed_log().splitlines()
        start, end = self.block_span(lines)
        block = "\n".join(lines[start:end])
        for label in self.LABELS:
            assert any(
                line.lstrip().startswith("- " + label) for line in lines[start:end]
            ), f"missing rule bullet: {label}"
        assert block.strip() != ""

    def test_block_span_wrapped_bullets_span_to_the_receipt_terminator(self):
        """The walker over a synthetic wrapped block: a hard-wrapped
        rule's continuation lines (receipt-prefixed example lines
        hugging the bullet included) stay inside the span, and the block
        ends at a terminator (the receipt region's first line, here)
        never at a continuation; an entry heading terminates too."""
        lines = [
            "Tracked rolling log fixture.",
            "The Standing rules block below is the contract's canonical home,"
            " outside every entry range",
            "Standing rules:",
            "",
            "- Order: fixture order rule",
            "- Prune rule: an entry is removed when its plan file exists, printed"
            " as one",
            f"{self.RECEIPT_PREFIX} wrapped-example -> docs/history/plans/fixture.md"
            " (wrapped continuation of the Prune rule bullet)",
            f"{self.RECEIPT_PREFIX} <slug> -> <witness>\u0060 receipt line per"
            " removed entry; the bullet's prose resumes here",
            "- Freeze rule: fixture freeze rule",
            "",
            "PLAN-PROMPTS-PRUNE: first-pruned-entry -> docs/history/plans/one.md",
            "",
            "## first-real-entry",
            "",
            "Origins:",
            "- docs/history/backlog/fixture-origin.md",
        ]
        start, end = self.block_span(lines)
        assert lines[start].strip() == self.BLOCK_HEADER
        span = lines[start:end]
        # Every bullet is inside the span, including the one after the
        # wrapped continuation run.
        assert any(line.startswith("- Order:") for line in span)
        assert any(line.startswith("- Prune rule:") for line in span)
        assert any(line.startswith("- Freeze rule:") for line in span)
        # The wrapped receipt-prefixed continuation lines stay inside the
        # span: the walker never ends the block at a continuation.
        assert any(
            line.startswith(self.RECEIPT_PREFIX + " wrapped-example")
            for line in span
        )
        assert any("receipt line per" in line for line in span)
        # The block ends at the terminator after the bullet run: the
        # post-block receipt line (the receipt region's first line) and
        # the entry heading stay outside the span.
        joined = "\n".join(span)
        assert "first-pruned-entry" not in joined
        assert "## first-real-entry" not in joined
        last_content = [line for line in span if line.strip()][-1]
        assert last_content == "- Freeze rule: fixture freeze rule"

    def test_hermeticity_pins(self):
        source = Path(__file__).read_text(encoding="utf-8")
        assert "Path(__file__).resolve().parent.parent" in source, (
            "repo root must resolve as the suite file's grandparent directory"
        )
        assert '"git", "-C", str(repo_root), "show"' in source, (
            "git must receive the repo root explicitly, never cwd-resolve it"
        )
        cls_start = source.index("class TestPromptLogStandingRulesPreamble")
        cls_source = source[cls_start:]
        assert "fixture_env()" in cls_source, (
            "real-repo reads must run under the sanitized environment helper"
        )
        writes = [
            line
            for line in cls_source.splitlines()
            if re.match(r"\s*\S+\.write_(text|bytes)\(", line)
        ]
        for line in writes:
            assert "repo /" in line or "log_path" in line or "path" in line, (
                f"unexpected real-repo write in the preamble class: {line}"
            )

    def _scratch_repo(self, tmp_path: Path, log_text_value: str) -> tuple[Path, str]:
        repo = tmp_path
        git = lambda *args: subprocess.run(  # noqa: E731
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        assert git("-c", "init.defaultBranch=main", "init").returncode == 0
        path = repo / LOG_REL
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(log_text_value, encoding="utf-8")
        git("add", "-A")
        assert git(
            "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
            "commit", "-m", "base: pristine committed log bytes",
        ).returncode == 0
        base = git("rev-parse", "HEAD").stdout.strip()
        return repo, base

    def _commit_file(self, repo: Path, rel: str, text: str, message: str) -> None:
        (repo / rel).write_text(text, encoding="utf-8")
        git = lambda *args: subprocess.run(  # noqa: E731
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
            env=fixture_env(),
        )
        git("add", "-A")
        assert git(
            "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
            "commit", "-m", message,
        ).returncode == 0

    def _first_entry_range(self, lines: list[str]) -> tuple[int, int]:
        first_heading = next(
            i for i, line in enumerate(lines) if line.startswith("## ")
        )
        nxt = next(
            (i for i, line in enumerate(lines[first_heading + 1:], first_heading + 1)
             if line.startswith("## ")),
            len(lines),
        )
        return first_heading, nxt

    def _simulated_prune(self, text: str, slug: str, witness: str) -> tuple[str, list[str]]:
        """Remove the first entry's heading range, relocating every
        receipt line byte-for-byte in original order outside the removed
        span and adding the removal receipt."""
        lines = text.splitlines(keepends=True)
        start, end = self._first_entry_range(lines)
        receipts = [
            line for line in lines[start:end] if line.startswith(self.RECEIPT_PREFIX)
        ]
        removal_receipt = f"{self.RECEIPT_PREFIX} {slug} -> {witness}\n"
        kept = lines[:start] + receipts + [removal_receipt] + lines[end:]
        return "".join(kept), receipts

    def test_prune_survival_and_nonvacuous(self, tmp_path):
        pristine = self.committed_log()
        pristine_lines = pristine.splitlines()
        start, end = self.block_span(pristine_lines)
        block_before = "".join(pristine_lines[start:end])
        # Non-vacuous: the preamble block is asserted present and
        # non-empty before the mutation, so the survival assertion fails
        # at RED rather than passing over an absent block.
        assert block_before.strip() != ""
        # The removed entry needs a covered witness in the scratch tree
        # for the prune audit to accept the removal.
        entry_lines = pristine_lines
        fstart, fend = self._first_entry_range(entry_lines)
        slug = entry_lines[fstart][len("## "):].strip()
        origins = [
            line.strip().lstrip("- ").strip()
            for line in entry_lines[fstart:fend]
            if line.strip().startswith("- docs/history/backlog/")
        ]
        plan_rel = f"docs/history/plans/2026-01-01-{slug}.md"
        plan_text = (
            "# fixture covering plan\n\nBacklog origin:\n"
            + "".join(f"- {origin}\n" for origin in origins)
        )
        repo, base = self._scratch_repo(tmp_path, pristine)
        (repo / plan_rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / plan_rel).write_text(plan_text, encoding="utf-8")
        self._commit_file(
            repo, plan_rel, plan_text, "add the covering plan file"
        )
        mutated, receipts = self._simulated_prune(pristine, slug, plan_rel)
        self._commit_file(repo, LOG_REL, mutated, f"prune the first entry ({slug})")
        mutated_lines = mutated.splitlines()
        mstart, mend = self.block_span(mutated_lines)
        block_after = "".join(mutated_lines[mstart:mend])
        assert block_after == block_before, "preamble Standing rules bytes changed"
        # Receipt-preservation witness: every pre-existing receipt line
        # relocated byte-for-byte and in original order outside the
        # removed span, with the removal receipt added.
        first_remaining = next(
            i for i, line in enumerate(mutated_lines) if line.startswith("## ")
        )
        preamble_receipts = [
            line for line in mutated_lines[1:first_remaining]
            if line.startswith(self.RECEIPT_PREFIX)
        ]
        assert preamble_receipts[: len(receipts)] == receipts, (
            "pre-existing receipts not preserved byte-for-byte in order"
        )
        assert preamble_receipts[-1].startswith(
            f"{self.RECEIPT_PREFIX} {slug} -> "
        ), "the removal receipt is missing"

        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--prune-audit", "--base", base,
             str(repo / LOG_REL)],
            capture_output=True, text=True, timeout=60, env=fixture_env(),
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert slug in proc.stdout
        assert "OUTCOME: pass" in proc.stdout

    def test_anti_shape_block_inside_first_entry_range(self, tmp_path):
        inside_block = (
            "Standing rules:\n\n"
            "- Order: fixture order rule\n"
            "- Prune rule: fixture prune rule\n\n"
        )
        first_entry = (
            "## first-entry\n\n"
            "Added: fixture\n\n"
            "Origins:\n- docs/history/backlog/2026-01-01-anti-shape-origin.md\n\n"
            f"{inside_block}"
            "Prompt: fixture\n\n"
        )
        second_entry = (
            "## second-entry\n\n"
            "Added: fixture\n\n"
            "Origins:\n- docs/history/backlog/2026-01-01-anti-shape-origin.md\n\n"
            "Prompt: fixture\n\n"
        )
        text = "Tracked rolling log fixture.\n\n" + first_entry + second_entry
        lines = text.splitlines()
        start, end = self.block_span(lines)
        block_bytes = "".join(lines[start:end])
        assert block_bytes.strip() != ""
        stripped, _ = self._simulated_prune(
            text, "first-entry", "docs/history/plans/fixture.md"
        )
        assert "- Order: fixture order rule" not in stripped, (
            "the anti-shape must lose the block bytes with the entry range"
        )

    def test_orientation_line_pin(self):
        lines = self.committed_log().splitlines()
        start, _ = self.block_span(lines)
        assert start >= 1
        above = lines[start - 1]
        assert self.ORIENTATION_MARKER in above, (
            f"the line above the block must name the canonical home "
            f"'{self.ORIENTATION_MARKER}'; got: {above!r}"
        )


class TestPruneAuditHeadlessBodyDetector:
    """The warning-only headless-body arms over one commit's log pre-
    and post-images (the 2026-11-15 prompt-log-prune-audit-headless-body-
    detector row): a body-form line moved outside any entry region, and
    a removed heading whose section body survives. Warning-only: the
    lines never change the prune-audit exit code.

    Helper-surface widening: unlike the CLI-driven classes above, most
    cells here import the module and call ``headless_body_warnings``
    directly, because the arms are pure pre-/post-image functions; one
    cell still drives the real ``--prune-audit`` CLI end to end to pin
    the warning line's passage and the unchanged exit code."""

    def glued_prune_text(self) -> tuple[str, str]:
        """The witnessed shape: the slice removes the heading while
        keeping the body, gluing it under the receipt/header region."""
        before = log_text([entry("alpha-entry", ["2026-11-01-alpha.md"]), entry("beta-entry", ["2026-11-02-beta.md"])])
        body = [
            "Added: fixture provenance",
            "",
            "Origins:",
            "- docs/history/backlog/2026-11-02-beta.md",
            "",
            "Urgency: fixture",
            "",
            "Prompt: fixture payload",
            "",
        ]
        after = (
            log_text([entry("alpha-entry", ["2026-11-01-alpha.md"])])
            + "".join(f"{line}\n" for line in body)
        )
        return before, after

    def test_witnessed_headless_prune_warns_section_arm(self):
        before, after = self.glued_prune_text()
        import check_prompt_log_origins as m
        messages = m.headless_body_warnings(before, after)
        joined = "\n".join(messages)
        assert (
            "HEADLESS-BODY-SECTION: entry body survives without its "
            "heading: beta-entry" in joined
        ), joined
        # Only the removed entry's own bytes warn, never alpha's body
        # or header prose or receipt lines.
        for message in messages:
            assert "2026-11-01-alpha" not in message, message

    def test_body_line_moved_outside_entry_warns_outside_arm(self):
        entry_text = entry("alpha-entry", ["2026-11-01-alpha.md"])
        before = log_text([entry_text, entry("beta-entry", ["2026-11-02-beta.md"])])
        # A genuine relocation: beta's unique body line leaves beta's
        # section and reappears in the header region (the splice
        # shape's relocation half).
        moved = "- docs/history/backlog/2026-11-02-beta.md"
        assert before.count(moved) == 1
        after = before.replace(moved + "\n", "", 1)
        after = after.replace(
            "Tracked rolling log fixture.\n\n",
            "Tracked rolling log fixture.\n\n" + moved + "\n\n",
            1,
        )
        import check_prompt_log_origins as m
        messages = m.headless_body_warnings(before, after)
        assert any("HEADLESS-BODY-OUTSIDE-ENTRY" in m for m in messages), messages

    def test_clean_whole_section_prune_warns_nothing(self):
        before = log_text(
            [
                entry("alpha-entry", ["2026-11-01-alpha.md"]),
                entry("beta-entry", ["2026-11-02-beta.md"]),
            ]
        )
        after = log_text([entry("alpha-entry", ["2026-11-01-alpha.md"])])
        import check_prompt_log_origins as m
        assert m.headless_body_warnings(before, after) == []

    def test_superseded_merge_and_header_prose_exempt(self):
        # The editorial merge shape: two entries removed while one added
        # entry carries both removed entries' origin lines (net heading
        # decrease with an added heading), plus fresh header prose:
        # all exempt.
        before = log_text(
            [
                entry("alpha-entry", ["2026-11-01-alpha.md"]),
                entry("beta-entry", ["2026-11-02-beta.md"]),
            ]
        )
        merged = entry(
            "gamma-entry",
            ["2026-11-01-alpha.md", "2026-11-02-beta.md"],
        )
        after = log_text([merged])
        after = after.replace(
            "Tracked rolling log fixture.\n\n",
            "Tracked rolling log fixture.\n\nFresh header note.\n\n",
            1,
        )
        import check_prompt_log_origins as m
        assert m.headless_body_warnings(before, after) == []

    def test_receipt_line_in_header_region_never_warns(self):
        before = log_text([entry("alpha-entry", ["2026-11-01-alpha.md"])])
        # A newly added receipt ledger line in the header region is the
        # sanctioned receipt-block growth shape: exempt.
        after = before.replace(
            "Tracked rolling log fixture.\n\n",
            "Tracked rolling log fixture.\n\n"
            "EXEC-PROMPTS-PRUNE: gamma-entry -> landing\n\n",
            1,
        )
        import check_prompt_log_origins as m
        assert m.headless_body_warnings(before, after) == []

    def test_template_fence_headings_are_not_entries(self):
        # The entry-template fence carries a `## ` line; the detector's
        # fence-aware bounds must never treat it as an entry heading.
        text = log_text([entry("alpha-entry", ["2026-11-01-alpha.md"])])
        import check_prompt_log_origins as m
        assert m.headless_body_warnings(text, text) == []
        first, count = m.entry_region_bounds(text.splitlines())
        fence_heading_index = next(
            i for i, line in enumerate(text.splitlines()) if line.strip() == "## <short-slug>"
        )
        # The fence heading sits before the first real entry heading
        # and the bounds count exactly one entry heading.
        assert fence_heading_index < first, (first, fence_heading_index)
        assert count == 1, count

    def test_prune_audit_exit_unchanged_with_warning_line(self, tmp_path):
        repo = tmp_path
        subprocess.run(
            ["git", "-c", "init.defaultBranch=main", "init", str(repo)],
            check=True, capture_output=True, env=fixture_env(),
        )
        log_path = repo / LOG_REL
        log_path.parent.mkdir(parents=True, exist_ok=True)
        before, after = self.glued_prune_text()
        log_path.write_text(before, encoding="utf-8")
        env = fixture_env()

        def commit(message: str) -> str:
            subprocess.run(
                ["git", "add", "-A"], cwd=repo, check=True,
                capture_output=True, env=env,
            )
            subprocess.run(
                ["git", "-c", "user.name=Fixture", "-c", "user.email=f@example.test", "commit", "-m", message],
                cwd=repo, check=True, capture_output=True, env=env,
            )
            return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True, env=env).stdout.strip()

        base = commit("seed the log")
        _before, glued_after = self.glued_prune_text()
        log_path.write_text(
            glued_after + "EXEC-PROMPTS-PRUNE: beta-entry -> landing\n",
            encoding="utf-8",
        )
        commit("glue beta body under the header")
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--prune-audit", "--base", base, str(log_path)],
            capture_output=True, text=True, timeout=60, env=env,
        )
        lines = proc.stdout.rstrip().splitlines()
        assert lines[-1] == "OUTCOME: pass", proc.stdout + proc.stderr
        assert any("HEADLESS-BODY-SECTION" in line for line in lines), proc.stdout
        assert any("warning(s)" in line for line in lines), proc.stdout

    def test_prune_with_ledger_relocation_warns_nothing(self, tmp_path):
        """The both-sources cell: the entry prune relocates its receipt
        into the log's sibling receipt ledger in the same commit, so
        neither headless-body arm fires (the receipt left the log with
        its section; the ledger append is never log-body prose)."""
        repo = tmp_path
        subprocess.run(
            ["git", "-c", "init.defaultBranch=main", "init", str(repo)],
            check=True, capture_output=True, env=fixture_env(),
        )
        log_path = repo / LOG_REL
        ledger_path = repo / "docs/history/backlog/PLAN-PROMPTS-receipts.md"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        before = log_text_with_ledger(
            [
                entry("alpha-entry", ["2026-11-01-alpha.md"]),
                entry("relocated-entry", ["2026-11-02-relocated.md"]),
            ],
            [],
        )
        receipt = (
            "PLAN-PROMPTS-PRUNE: relocated-entry -> landing"
            " (own frozen entry pruned at the authoring landing)"
        )
        log_path.write_text(before, encoding="utf-8")
        ledger_path.write_text(
            "# fixture receipt ledger header\n", encoding="utf-8"
        )
        env = fixture_env()

        def commit(message: str) -> str:
            subprocess.run(
                ["git", "add", "-A"], cwd=repo, check=True,
                capture_output=True, env=env,
            )
            subprocess.run(
                ["git", "-c", "user.name=Fixture", "-c", "user.email=f@example.test", "commit", "-m", message],
                cwd=repo, check=True, capture_output=True, env=env,
            )
            return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True, env=env).stdout.strip()

        base = commit("seed the log and its empty receipt ledger")
        log_path.write_text(
            log_text([entry("alpha-entry", ["2026-11-01-alpha.md"])]),
            encoding="utf-8",
        )
        ledger_path.write_text(
            "# fixture receipt ledger header\n\n" + receipt + "\n",
            encoding="utf-8",
        )
        commit("prune the entry, relocate its receipt into the ledger")
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--prune-audit", "--base", base, str(log_path)],
            capture_output=True, text=True, timeout=60, env=env,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        assert "HEADLESS-BODY" not in proc.stdout
        assert "COLLATERAL-RECEIPT-REMOVAL" not in proc.stdout
        assert "RECEIPT-WITHOUT-REMOVAL" not in proc.stdout
        assert f"PRUNE-OK: relocated-entry -> landing (in-commit receipt)" in proc.stdout
        assert "0 warning(s)" in proc.stdout
        lines = proc.stdout.rstrip().splitlines()
        assert lines[-1] == "OUTCOME: pass", proc.stdout + proc.stderr


class TestPruneAuditCollateralReceiptDetector:
    """The warning-only collateral-receipt arm over one commit's log
    pre- and post-images (the 2026-11-17
    prune-audit-collateral-sibling-receipt-deletion-undetected row): a
    commit pruning an entry must not silently eat sibling durable
    receipt lines naming other slugs. Warning-only: never an exit-code
    input. Pure pre-/post-image cells like the headless-body class."""

    @staticmethod
    def _witnessed_pair() -> tuple[str, str]:
        """The witnessed splice shape: the inventory-count entry's
        section (with two sibling receipts for other slugs sitting
        between its body and the next heading) is replaced by one
        in-commit receipt for the removed entry itself."""
        before = log_text_with_ledger(
            [
                entry("alpha-entry", ["2026-11-01-alpha.md"]),
                entry("inventory-count-reconciliation", ["2026-10-30-inventory.md"]),
                entry("beta-entry", ["2026-11-02-beta.md"]),
            ],
            [
                "EXEC-PROMPTS-PRUNE: execute-plan-dispatch-blocked-panel"
                "-fallback-arm -> landing in this commit (ad-hoc)",
                "EXEC-PROMPTS-PRUNE: machinery-inventory-baseline-red"
                "-repair -> landing in this commit (ad-hoc)",
            ],
        )
        after = log_text_with_ledger(
            [
                entry("alpha-entry", ["2026-11-01-alpha.md"]),
                entry("beta-entry", ["2026-11-02-beta.md"]),
            ],
            [
                "EXEC-PROMPTS-PRUNE: execute-plan-dispatch-blocked-panel"
                "-fallback-arm -> landing in this commit (ad-hoc)",
                "EXEC-PROMPTS-PRUNE: machinery-inventory-baseline-red"
                "-repair -> landing in this commit (ad-hoc)",
                "EXEC-PROMPTS-PRUNE: inventory-count-reconciliation"
                " -> landing in this commit (ad-hoc completion)",
            ],
        )
        # Simulate the splice: drop the two sibling receipts from the
        # post-image (they sat inside the removed entry's section).
        after = "\n".join(
            line
            for line in after.splitlines()
            if "execute-plan-dispatch-blocked-panel-fallback-arm" not in line
            and "machinery-inventory-baseline-red-repair" not in line
        ) + "\n"
        return before, after

    def test_witnessed_splice_warns_collateral_receipts(self):
        import check_prompt_log_origins as m
        before, after = self._witnessed_pair()
        messages = m.collateral_receipt_removal_warnings(before, after)
        joined = "\n".join(messages)
        assert "COLLATERAL-RECEIPT-REMOVAL" in joined, joined
        assert "execute-plan-dispatch-blocked-panel-fallback-arm" in joined
        assert "machinery-inventory-baseline-red-repair" in joined
        # The removed entry's own receipt is never collateral.
        assert (
            sum("COLLATERAL-RECEIPT-REMOVAL" in m for m in messages) == 2
        ), messages

    def test_own_slug_receipt_removal_is_exempt(self):
        import check_prompt_log_origins as m
        before = log_text_with_ledger(
            [
                entry("alpha-entry", ["2026-11-01-alpha.md"]),
                entry("beta-entry", ["2026-11-02-beta.md"]),
            ],
            ["EXEC-PROMPTS-PRUNE: beta-entry -> 1234567 (landing)"],
        )
        after = log_text([entry("alpha-entry", ["2026-11-01-alpha.md"])])
        assert m.collateral_receipt_removal_warnings(before, after) == []

    def test_receipt_only_cleanup_without_entry_removal_is_exempt(self):
        import check_prompt_log_origins as m
        receipts = ["EXEC-PROMPTS-PRUNE: old-entry -> 1234567 (landing)"]
        before = log_text_with_ledger(
            [entry("alpha-entry", ["2026-11-01-alpha.md"])], receipts
        )
        after = log_text([entry("alpha-entry", ["2026-11-01-alpha.md"])])
        assert m.collateral_receipt_removal_warnings(before, after) == []

    def test_same_commit_readd_is_exempt(self):
        import check_prompt_log_origins as m
        before, after = self._witnessed_pair()
        # A same-commit byte-verbatim restoration of one sibling keeps
        # the counter balanced; only the other sibling warns.
        restored = after.replace(
            "EXEC-PROMPTS-PRUNE: inventory-count-reconciliation",
            "EXEC-PROMPTS-PRUNE: machinery-inventory-baseline-red-repair"
            " -> landing in this commit (ad-hoc)\n"
            "EXEC-PROMPTS-PRUNE: inventory-count-reconciliation",
            1,
        )
        messages = m.collateral_receipt_removal_warnings(before, restored)
        joined = "\n".join(messages)
        assert "machinery-inventory-baseline-red-repair" not in joined, joined
        assert "execute-plan-dispatch-blocked-panel-fallback-arm" in joined

    def test_identical_images_warn_nothing(self):
        import check_prompt_log_origins as m
        text = log_text_with_ledger(
            [entry("alpha-entry", ["2026-11-01-alpha.md"])],
            ["EXEC-PROMPTS-PRUNE: old-entry -> 1234567 (landing)"],
        )
        assert m.collateral_receipt_removal_warnings(text, text) == []

    def test_splice_eating_a_ledger_receipt_warns_collateral(self):
        """The both-sources cell: the splice removes the entry section
        from the log while the sibling receipt line is eaten from the
        sibling receipt ledger's post-image; the walk consults the
        combined receipt text, so the ledger-side loss warns like an
        in-log one."""
        import check_prompt_log_origins as m
        ledger_before = (
            "# fixture receipt ledger header\n\n"
            "EXEC-PROMPTS-PRUNE: sibling-durable-entry -> landing in"
            " this commit (ad-hoc)\n"
        )
        before = m.combined_receipt_text(
            log_text_with_ledger(
                [
                    entry("alpha-entry", ["2026-11-01-alpha.md"]),
                    entry("spliced-entry", ["2026-10-30-spliced.md"]),
                    entry("beta-entry", ["2026-11-02-beta.md"]),
                ],
                [],
            ),
            ledger_before,
        )
        after = m.combined_receipt_text(
            log_text_with_ledger(
                [
                    entry("alpha-entry", ["2026-11-01-alpha.md"]),
                    entry("beta-entry", ["2026-11-02-beta.md"]),
                ],
                [],
            ),
            "# fixture receipt ledger header\n",
        )
        messages = m.collateral_receipt_removal_warnings(before, after)
        joined = "\n".join(messages)
        assert "COLLATERAL-RECEIPT-REMOVAL" in joined, joined
        assert "sibling-durable-entry" in joined, joined

    def test_relocation_between_sources_warns_nothing(self):
        """The migration shape at the arm's own seam: the entry's receipt
        leaves the log and appends byte-identically to the ledger in one
        commit whose entry (if any) was removed elsewhere — the combined
        delta loses and adds nothing, so the arm stays silent."""
        import check_prompt_log_origins as m
        receipt = "EXEC-PROMPTS-PRUNE: old-entry -> 1234567 (landing)"
        before = m.combined_receipt_text(
            log_text_with_ledger(
                [entry("alpha-entry", ["2026-11-01-alpha.md"])], [receipt]
            ),
            "# fixture receipt ledger header\n",
        )
        after = m.combined_receipt_text(
            log_text([entry("alpha-entry", ["2026-11-01-alpha.md"])]),
            "# fixture receipt ledger header\n\n" + receipt + "\n",
        )
        assert m.collateral_receipt_removal_warnings(before, after) == []
