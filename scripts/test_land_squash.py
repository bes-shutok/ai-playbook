"""Behavior tests for land_squash.sh: squash, rebase, test, ff-only merge under the lock."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent
LAND = SCRIPTS / "land_squash.sh"
LOCK = SCRIPTS / "done-lock.sh"


def _isolated_git_env():
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.com",
    })
    return env


def git(cwd, *args):
    r = subprocess.run(["git", "-C", str(cwd), *args], env=_isolated_git_env(), capture_output=True, text=True, check=True)
    return r.stdout.strip()


class Repo:
    def __init__(self, tmp_path):
        self.root = tmp_path / "primary"
        self.root.mkdir()
        self.env = {
            **_isolated_git_env(),
            "MERGE_LOCK_ROOT": str(tmp_path / "locks"),
            "MERGE_LOCK_POLL_SECS": "1",
            "LAND_SQUASH_LOCK_WAIT_SECS": "300",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
        }
        git(self.root, "init", "-q", "-b", "main")
        self.commit(self.root, "shared.txt", "base\n", "base")
        self.wts = tmp_path / "wts"
        self.wts.mkdir()

    def commit(self, cwd, name, text, msg, allow_empty_message=False):
        (Path(cwd) / name).parent.mkdir(parents=True, exist_ok=True)
        (Path(cwd) / name).write_text(text)
        git(cwd, "add", name)
        args = ["commit", "-q"]
        if allow_empty_message:
            args.append("--allow-empty-message")
        git(cwd, *args, "-m", msg)

    def branch(self, name, files):
        wt = self.wts / name
        git(self.root, "worktree", "add", "-q", "-b", name, str(wt), "main")
        for i, (fname, text) in enumerate(files.items()):
            self.commit(wt, fname, text, f"{name} c{i}")
        return wt

    def land(self, branch, test_cmd="true", wait=False, script=None, extra_args=(), **kw):
        cmd = ["bash", str(script or LAND), "land", branch, "--test-cmd", test_cmd,
               "--primary", str(self.root), *extra_args]
        p = subprocess.Popen(cmd, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **kw)
        if wait:
            return p
        out, _ = p.communicate(timeout=120)
        return p.returncode, out

    def main_files(self):
        return set(git(self.root, "ls-tree", "-r", "--name-only", "main").split())

    def main_count(self):
        return int(git(self.root, "rev-list", "--count", "main"))


def case_disjoint_branches_land_in_either_order(repo, order=("a", "b")):
    repo.branch("a", {"a1.txt": "1", "a2.txt": "2"})
    repo.branch("b", {"b.txt": "b"})
    for name in order:
        rc, out = repo.land(name)
        assert rc == 0, out
        assert out.rstrip().endswith("OUTCOME: pass")
    assert {"a1.txt", "a2.txt", "b.txt"} <= repo.main_files()
    assert repo.main_count() == 3  # base plus one squashed commit per branch
    assert git(repo.root, "status", "--porcelain", "--untracked-files=no") == ""
    assert (repo.root / "a1.txt").exists() and (repo.root / "b.txt").exists()
    status = subprocess.run(["bash", str(LOCK), "merge-status"], cwd=repo.root, env=repo.env,
                            capture_output=True, text=True)
    assert "free" in status.stdout + status.stderr


def case_rebase_conflict_retries_once_then_stops(repo):
    repo.branch("c", {"shared.txt": "from branch\n"})
    repo.commit(repo.root, "shared.txt", "from main\n", "main edit")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("c")
    assert rc == 1
    assert out.count("rebase conflict") == 2
    assert "branch 'c' is kept" in out
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "rev-parse", "--verify", "c")


def case_failing_test_stops_before_the_lock(repo):
    repo.branch("d", {"d.txt": "d"})
    probe = repo.wts / "lock-state"
    cmd = f"bash {LOCK} merge-status > {probe} 2>&1; false"
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("d", test_cmd=cmd)
    assert rc == 1 and "tests failed" in out
    assert "free" in probe.read_text()
    assert git(repo.root, "rev-parse", "main") == before
    assert not (Path(repo.env["MERGE_LOCK_ROOT"]).exists() and any(Path(repo.env["MERGE_LOCK_ROOT"]).rglob("meta.env")))


def case_main_moving_between_test_and_merge_causes_one_retry(repo):
    repo.branch("e", {"e.txt": "e"})
    marker = repo.wts / "moved"
    cmd = (f"if [ ! -e {marker} ]; then touch {marker}; "
           f"git -C {repo.root} commit -q --allow-empty -m moved; fi; echo ran >> {repo.wts}/runs")
    rc, out = repo.land("e", test_cmd=cmd)
    assert rc == 0, out
    assert out.count("attempt 1:") == 1 and "attempt 2:" not in out
    assert (repo.wts / "runs").read_text().count("ran") == 2
    assert "e.txt" in repo.main_files()
    assert git(repo.root, "log", "--format=%s", "main").splitlines()[1] == "moved"


def case_second_lander_waits_for_the_lock_then_lands(repo):
    repo.branch("f", {"f.txt": "f"})
    held = subprocess.run(
        ["bash", str(LOCK), "merge-acquire", "--label", "holder"], cwd=repo.root,
        env={**repo.env, "MERGE_LOCK_HOLDER_PID": str(os.getpid())},
        capture_output=True, text=True, check=True)
    lock_env = {}
    for line in held.stdout.splitlines():
        if line.startswith(("export ", "MERGE_LOCK_")):
            k, _, v = line.removeprefix("export ").partition("=")
            lock_env[k] = v.strip("'\"")
    p = repo.land("f", wait=True)
    time.sleep(3)
    assert p.poll() is None, "lander must wait while the lock is held"
    subprocess.run(["bash", str(LOCK), "merge-release"], cwd=repo.root,
                   env={**repo.env, **lock_env}, check=True, capture_output=True)
    out, _ = p.communicate(timeout=120)
    assert p.returncode == 0, out
    assert "f.txt" in repo.main_files()


def case_primary_on_wrong_branch_stops(repo):
    repo.branch("g", {"g.txt": "g"})
    git(repo.root, "checkout", "-q", "-b", "other")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("g")
    assert rc == 1 and "not on main" in out
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "symbolic-ref", "HEAD") == "refs/heads/other"
    assert git(repo.root, "rev-parse", "--verify", "g")


def case_off_base_stop_names_holder_facts(repo):
    repo.branch("g2", {"g2.txt": "g2"})
    # The holder strands at the task branch's tip, not main's, so the asserted
    # tip cannot pass under a bug that renders the base tip instead.
    git(repo.root, "checkout", "-q", "-b", "other", "g2")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("g2")
    assert rc == 1 and "not on main" in out, out
    assert f"(holder other at {git(repo.root, 'rev-parse', '--short', 'other')}, " in out, out
    assert re.search(r"off base for \d+m\)", out), out
    assert "branch 'g2' is kept" in out, out
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "symbolic-ref", "HEAD") == "refs/heads/other"
    assert git(repo.root, "rev-parse", "--verify", "g2")


def case_off_base_stop_reports_detached_holder_as_unknown(repo):
    repo.branch("j", {"j.txt": "j"})
    git(repo.root, "checkout", "-q", "--detach")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("j")
    assert rc == 1 and "not on main" in out, out
    assert f"(holder branch unknown at {git(repo.root, 'rev-parse', '--short', 'HEAD')}, age unknown)" in out, out
    assert "branch 'j' is kept" in out, out
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "rev-parse", "--verify", "j")


def case_off_base_stop_reports_age_unknown_without_reflog(repo):
    repo.branch("k", {"k.txt": "k"})
    git(repo.root, "checkout", "-q", "-b", "bare2")
    shutil.rmtree(Path(repo.root) / ".git" / "logs")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("k")
    assert rc == 1 and "not on main" in out, out
    assert f"(holder bare2 at {git(repo.root, 'rev-parse', '--short', 'HEAD')}, age unknown)" in out, out
    assert "branch 'k' is kept" in out, out
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "rev-parse", "--verify", "k")


def case_branch_equal_to_base_is_a_usage_error(repo):
    rc, out = repo.land("main")
    assert rc == 3 and "equals the base" in out


def case_dirty_worktree_stops_before_squashing(repo):
    wt = repo.branch("h", {"h.txt": "h"})
    (wt / "h.txt").write_text("edited\n")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("h")
    assert rc == 1 and "worktree has uncommitted changes" in out
    assert git(repo.root, "rev-parse", "main") == before


def case_dirty_primary_makes_the_merge_refuse(repo):
    repo.branch("i", {"shared.txt": "from branch\n"})
    (repo.root / "shared.txt").write_text("dirty\n")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("i")
    assert rc == 1 and "primary checkout has uncommitted changes" in out
    assert "branch 'i' is kept" in out
    assert git(repo.root, "rev-parse", "main") == before


def case_disjoint_branches_land_in_reverse_order(repo):
    case_disjoint_branches_land_in_either_order(repo, ("b", "a"))


def case_preserve_commits_lands_witness_then_pin_after_tests(repo):
    wt = repo.wts / "witness"
    git(repo.root, "worktree", "add", "-q", "-b", "witness", str(wt), "main")
    repo.commit(wt, "directive.txt", "D-18 changed\n", "rewrite directive")
    witness_sha = git(wt, "rev-parse", "HEAD")
    repo.commit(wt, "pin.txt", witness_sha + "\n", "pin directive witness")
    test_cmd = (
        'test "$(git rev-list --count main..HEAD)" = 2 && '
        'test "$(git rev-parse HEAD^)" = "$(cat pin.txt)"'
    )
    rc, out = repo.land("witness", test_cmd=test_cmd, extra_args=["--preserve-commits"])
    assert rc == 0, out
    assert git(repo.root, "rev-parse", "main^") == witness_sha
    assert git(repo.root, "rev-parse", "main") != witness_sha
    assert git(repo.root, "show", "main:pin.txt") == witness_sha
    assert git(repo.root, "rev-list", "--count", "main").splitlines()[0] == "3"


def case_preserve_commits_test_failure_keeps_base_unchanged(repo):
    wt = repo.branch("witness-fail", {"witness.txt": "first\n"})
    repo.commit(wt, "pin.txt", "unrelated\n", "pin witness")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("witness-fail", test_cmd="false", extra_args=["--preserve-commits"])
    assert rc == 1 and "tests failed" in out, out
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "rev-list", "--count", "main..witness-fail") == "2"


def case_preserve_commits_refuses_one_or_three_branch_commits(repo):
    one = repo.branch("witness-one", {"one.txt": "one\n"})
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("witness-one", extra_args=["--preserve-commits"])
    assert rc == 1 and "requires exactly two branch commits (found 1)" in out, out
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "rev-list", "--count", "main..witness-one") == "1"

    wt = repo.wts / "witness-three"
    git(repo.root, "worktree", "add", "-q", "-b", "witness-three", str(wt), "main")
    repo.commit(wt, "one.txt", "one\n", "first")
    repo.commit(wt, "two.txt", "two\n", "second")
    repo.commit(wt, "three.txt", "three\n", "third")
    rc, out = repo.land("witness-three", extra_args=["--preserve-commits"])
    assert rc == 1 and "requires exactly two branch commits (found 3)" in out, out
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "rev-list", "--count", "main..witness-three") == "3"


def case_preserve_commits_stops_if_main_moves_without_rewriting_witness(repo):
    wt = repo.wts / "witness-moved"
    git(repo.root, "worktree", "add", "-q", "-b", "witness-moved", str(wt), "main")
    repo.commit(wt, "directive.txt", "D-18 changed\n", "rewrite directive")
    witness_sha = git(wt, "rev-parse", "HEAD")
    repo.commit(wt, "pin.txt", witness_sha + "\n", "pin directive witness")
    marker = repo.wts / "moved-preserve"
    runs = repo.wts / "preserve-runs"
    cmd = (
        f"echo run >> {runs}; if [ ! -e {marker} ]; then touch {marker}; "
        f"git -C {repo.root} commit -q --allow-empty -m moved; fi"
    )
    rc, out = repo.land("witness-moved", test_cmd=cmd, extra_args=["--preserve-commits"])
    assert rc == 1 and "refuses a moved base" in out, out
    assert runs.read_text().splitlines() == ["run"]
    assert git(wt, "rev-parse", "HEAD~1") == witness_sha
    assert git(repo.root, "rev-list", "--count", "main..witness-moved") == "2"
    assert git(wt, "show", "witness-moved:pin.txt") == witness_sha
    assert git(repo.root, "rev-parse", "main^") != witness_sha


def case_single_wip_commit_lands_with_a_branch_derived_subject(repo):
    branch = "plan/one-wip"
    wt = repo.wts / "one-wip"
    git(repo.root, "worktree", "add", "-q", "-b", branch, str(wt), "main")
    repo.commit(wt, "one.txt", "one\n", "wip: checkpoint")
    rc, out = repo.land(branch)
    assert rc == 0, out
    assert git(repo.root, "log", "-1", "--format=%s", "main") == "plan: one-wip"


def case_multi_commit_all_wip_range_lands_with_a_branch_derived_subject(repo):
    branch = "exec/multi-wip"
    wt = repo.wts / "multi-wip"
    git(repo.root, "worktree", "add", "-q", "-b", branch, str(wt), "main")
    repo.commit(wt, "one.txt", "one\n", "wip: checkpoint one")
    repo.commit(wt, "two.txt", "two\n", "wip: checkpoint two")
    rc, out = repo.land(branch)
    assert rc == 0, out
    assert git(repo.root, "log", "-1", "--format=%s", "main") == "exec: multi-wip"


def case_multi_commit_range_preserves_the_newest_usable_subject(repo):
    branch = "plan/usable"
    wt = repo.wts / "usable"
    git(repo.root, "worktree", "add", "-q", "-b", branch, str(wt), "main")
    repo.commit(wt, "one.txt", "one\n", "feat: earlier usable")
    repo.commit(wt, "two.txt", "two\n", "fix: newest usable")
    rc, out = repo.land(branch)
    assert rc == 0, out
    assert git(repo.root, "log", "-1", "--format=%s", "main") == "fix: newest usable"


def case_multi_commit_range_skips_a_newer_wip_subject(repo):
    branch = "plan/mixed-wip"
    wt = repo.wts / "mixed-wip"
    git(repo.root, "worktree", "add", "-q", "-b", branch, str(wt), "main")
    repo.commit(wt, "one.txt", "one\n", "feat: earlier usable")
    repo.commit(wt, "two.txt", "two\n", "wip: checkpoint two")
    rc, out = repo.land(branch)
    assert rc == 0, out
    assert git(repo.root, "log", "-1", "--format=%s", "main") == "feat: earlier usable"


def case_single_empty_commit_subject_gets_a_branch_derived_fallback(repo):
    branch = "plan/empty-subject"
    wt = repo.wts / "empty-subject"
    git(repo.root, "worktree", "add", "-q", "-b", branch, str(wt), "main")
    repo.commit(wt, "one.txt", "one\n", "", allow_empty_message=True)
    rc, out = repo.land(branch)
    assert rc == 0, out
    assert git(repo.root, "log", "-1", "--format=%s", "main") == "plan: empty-subject"


def case_multi_commit_range_skips_a_newer_empty_subject(repo):
    branch = "feat/empty-tip"
    wt = repo.wts / "empty-tip"
    git(repo.root, "worktree", "add", "-q", "-b", branch, str(wt), "main")
    repo.commit(wt, "one.txt", "one\n", "feat: earlier usable")
    repo.commit(wt, "two.txt", "two\n", "", allow_empty_message=True)
    rc, out = repo.land(branch)
    assert rc == 0, out
    assert git(repo.root, "log", "-1", "--format=%s", "main") == "feat: earlier usable"


def case_repo_environment_filters_ambient_git_hooks(repo):
    hooks = repo.root.parent / "ambient-hooks"
    hooks.mkdir()
    hook = hooks / "prepare-commit-msg"
    hook.write_text("#!/bin/sh\nprintf 'ambient-hook: changed\\n' > \"$1\"\n")
    hook.chmod(0o755)
    with mock.patch.dict(os.environ, {
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": "core.hooksPath",
        "GIT_CONFIG_VALUE_0": str(hooks),
    }):
        isolated_root = repo.root.parent / "ambient"
        isolated_root.mkdir()
        isolated = Repo(isolated_root)
    branch = "plan/environment"
    wt = isolated.wts / "environment"
    git(isolated.root, "worktree", "add", "-q", "-b", branch, str(wt), "main")
    isolated.commit(wt, "one.txt", "one\n", "wip: checkpoint one")
    isolated.commit(wt, "two.txt", "two\n", "wip: checkpoint two")
    rc, out = isolated.land("plan/environment")
    assert rc == 0, out
    assert git(isolated.root, "log", "-1", "--format=%s", "main") == "plan: environment"


def case_single_wip_commit_without_slash_gets_a_deterministic_subject(repo):
    branch = "plain-topic"
    wt = repo.wts / branch
    git(repo.root, "worktree", "add", "-q", "-b", branch, str(wt), "main")
    repo.commit(wt, "one.txt", "one\n", "wip: checkpoint")
    rc, out = repo.land(branch)
    assert rc == 0, out
    assert git(repo.root, "log", "-1", "--format=%s", "main") == "land: plain-topic"


PLAN_REL = "docs/history/plans/2026-11-23-demo.md"
OPERATOR_PLAN_REL = "docs/history/plans/2026-11-23-skip-probe.md"
DONE_REL = "docs/history/plans/completed/2026-11-23-demo.md"
FOO = "".join("line %d\n" % i for i in range(20))


def lean_plan(resolution="lean", files=("scripts/foo.py",)):
    header = ["# Plan: demo", "", "Surface: scripts/foo.py", "Fix level: cause",
              "Triggers: T1 yes, T2 no, T3 no, T4 no", "Resolution: " + resolution]
    if resolution == "lean":
        header += ["Cause evidence: scripts/foo.py:1", "Lean claim: no machinery; harness non-test lines <= 0"]
    else:
        header += ["Operator decision: docs/history/questions/q.md"]
    body = ["", "## Tasks", "", "### Task 1: x", "", "**Files:**"] + ["- Modify: `%s`" % f for f in files]
    return "\n".join(header + body + ["", "- [ ] step", ""])


def gate_base(repo, plan=None):
    """Main carries the questions README, a harness file, and optionally a plan."""
    repo.commit(repo.root, "docs/history/questions/README.md", "# Questions\n\nenabled: 2026-01-01\n", "readme")
    repo.commit(repo.root, "scripts/foo.py", FOO, "foo")
    if plan:
        repo.commit(repo.root, PLAN_REL, plan, "plan")


def assert_kept(repo, branch, before):
    assert git(repo.root, "rev-parse", "main") == before
    assert git(repo.root, "rev-parse", "--verify", branch)


def case_lean_plan_with_a_net_negative_diff_lands(repo):
    gate_base(repo)
    repo.branch("l1", {PLAN_REL: lean_plan(), "scripts/foo.py": "".join("line %d\n" % i for i in range(15))})
    rc, out = repo.land("l1")
    assert rc == 0, out
    assert PLAN_REL in repo.main_files()


def case_lean_plan_with_a_new_script_is_refused_and_the_branch_stays(repo):
    gate_base(repo)
    repo.branch("l2", {PLAN_REL: lean_plan(files=("scripts/foo.py", "scripts/new.py")), "scripts/new.py": "x\n"})
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l2")
    assert rc == 1, out
    assert "needs-operator: lean-check " + PLAN_REL in out and "scripts/new.py" in out
    assert out.count("OUTCOME:") == 1 and out.rstrip().endswith("OUTCOME: fail")
    assert "attempt 2" not in out
    assert_kept(repo, "l2", before)


def case_operator_resolved_plan_with_growth_lands(repo):
    gate_base(repo)
    repo.branch("l3", {PLAN_REL: lean_plan("operator"), "scripts/new.py": "x\n"})
    rc, out = repo.land("l3")
    assert rc == 0, out
    assert "lean-check:" not in out, out  # forwarding is ack-gated (the --operator-ack flag)
    assert "scripts/new.py" in repo.main_files()


def case_branch_with_no_plan_lands_as_before(repo):
    gate_base(repo)
    repo.branch("l4", {"scripts/new.py": "x\n"})
    rc, out = repo.land("l4")
    assert rc == 0, out


def case_lean_plan_moved_to_completed_is_still_checked(repo):
    gate_base(repo, lean_plan())
    wt = repo.branch("l5", {"scripts/new.py": "x\n"})
    (wt / DONE_REL).parent.mkdir(parents=True)
    git(wt, "mv", PLAN_REL, DONE_REL)
    git(wt, "commit", "-q", "-m", "archive")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l5")
    assert rc == 1 and "needs-operator: lean-check " + PLAN_REL in out, out
    assert_kept(repo, "l5", before)


def case_moved_plan_is_judged_by_its_head_side_header(repo):
    gate_base(repo, lean_plan())
    wt = repo.branch("l6", {"scripts/new.py": "x\n"})
    (wt / DONE_REL).parent.mkdir(parents=True)
    git(wt, "mv", PLAN_REL, DONE_REL)
    (wt / DONE_REL).write_text(lean_plan("operator"))
    git(wt, "add", "-A")
    git(wt, "commit", "-q", "-m", "archive")
    rc, out = repo.land("l6")
    assert rc == 0, out


def case_deleted_plan_is_read_from_the_base_side(repo):
    gate_base(repo, lean_plan())
    wt = repo.branch("l7", {"scripts/new.py": "x\n"})
    git(wt, "rm", "-q", PLAN_REL)
    git(wt, "commit", "-q", "-m", "drop plan")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l7")
    assert rc == 1 and "needs-operator: lean-check " + PLAN_REL in out, out
    assert_kept(repo, "l7", before)


def case_a_failing_plan_listing_refuses_the_landing(repo):
    import shutil
    gate_base(repo)
    repo.branch("l10", {PLAN_REL: lean_plan(), "scripts/new.py": "x\n"})
    stub = repo.wts.parent / "stub-bin"
    stub.mkdir()
    (stub / "git").write_text('#!/bin/bash\ncase "$*" in *name-status*) echo listing failed >&2; exit 1;; esac\n'
                              'exec %s "$@"\n' % shutil.which("git"))
    (stub / "git").chmod(0o755)
    repo.env["PATH"] = str(stub) + os.pathsep + repo.env["PATH"]
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l10")
    assert rc == 1 and "cannot list the plan changes" in out, out
    assert out.count("OUTCOME:") == 1 and out.rstrip().endswith("OUTCOME: fail")
    assert_kept(repo, "l10", before)


def case_a_reactivated_lean_plan_is_checked_by_its_head_side_path(repo):
    gate_base(repo)
    repo.commit(repo.root, DONE_REL, lean_plan(), "archived plan")
    wt = repo.branch("l11", {"scripts/new.py": "x\n"})
    git(wt, "mv", DONE_REL, PLAN_REL)
    git(wt, "commit", "-q", "-m", "reactivate")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l11")
    assert rc == 1 and "needs-operator: lean-check " + PLAN_REL in out, out
    assert_kept(repo, "l11", before)


def case_the_refusal_prints_the_token_on_its_own_line(repo):
    gate_base(repo)
    repo.branch("l12", {PLAN_REL: lean_plan(files=("scripts/foo.py", "scripts/new.py")), "scripts/new.py": "x\n"})
    rc, out = repo.land("l12")
    assert rc == 1
    assert any(line.startswith("needs-operator: lean-check " + PLAN_REL + " ") for line in out.splitlines()), out


def case_a_directory_plan_charter_is_checked(repo):
    gate_base(repo)
    charter = "docs/history/plans/2026-11-23-demo/PLAN.md"
    repo.branch("l13", {charter: lean_plan(files=("scripts/foo.py", "scripts/new.py")), "scripts/new.py": "x\n"})
    rc, out = repo.land("l13")
    assert rc == 1 and "needs-operator: lean-check " + charter in out, out


def case_a_plan_renamed_to_another_top_level_name_is_checked_by_its_base_path(repo):
    gate_base(repo, lean_plan())
    wt = repo.branch("l14", {"scripts/new.py": "x\n"})
    git(wt, "mv", PLAN_REL, "docs/history/plans/2026-11-23-renamed.md")
    git(wt, "commit", "-q", "-m", "rename")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l14")
    assert rc == 1 and "needs-operator: lean-check " + PLAN_REL + " " in out, out
    assert_kept(repo, "l14", before)


def case_a_lean_plan_under_deferred_is_ignored(repo):
    gate_base(repo)
    repo.branch("l15", {"docs/history/plans/deferred/2026-11-23-demo.md": lean_plan(), "scripts/new.py": "x\n"})
    rc, out = repo.land("l15")
    assert rc == 0, out


def case_the_second_of_two_plans_is_refused_by_name(repo):
    gate_base(repo)
    second = "docs/history/plans/2026-11-24-second.md"
    skill = "agents/skills/foo/SKILL.md"
    # the first plan names every changed harness file; the second names only foo.py
    repo.branch("l16", {PLAN_REL: lean_plan(files=("scripts/foo.py", skill)), second: lean_plan(),
                        skill: "x\n", "scripts/foo.py": "".join("line %d\n" % i for i in range(5))})
    rc, out = repo.land("l16")
    assert rc == 1 and "needs-operator: lean-check " + second + " " + skill in out, out
    assert "needs-operator: lean-check " + PLAN_REL not in out


def case_a_crashing_helper_is_a_tool_error_not_a_refusal(repo):
    gate_base(repo)
    repo.branch("l17", {PLAN_REL: lean_plan(), "scripts/foo.py": "x\n"})
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l17", script=_scripts_copy(repo, "raise RuntimeError('crash')\n"))
    assert rc == 3 and "needs-operator" not in out, out
    assert_kept(repo, "l17", before)


ACK_ENV = "AI_PLAYBOOK_LEAN_CHECK_ACK_FILE"


def net_growth_files():
    """A lean plan whose diff grows scripts/foo.py (in its surfaces) by two net lines."""
    return {PLAN_REL: lean_plan(), "scripts/foo.py": FOO + "extra one\nextra two\n"}


def write_ack(repo):
    ack = repo.wts.parent / "acks.json"
    key = str(Path(repo.root).resolve() / PLAN_REL)
    ack.write_text('{"%s": {"max_net_lines": 5}}' % key)
    repo.env[ACK_ENV] = str(ack)


def case_operator_ack_flag_reaches_lean_check_and_the_consumption_line_lands(repo):
    gate_base(repo)
    write_ack(repo)
    repo.branch("l18", net_growth_files())
    rc, out = repo.land("l18", extra_args=["--operator-ack"])
    assert rc == 0, out
    assert out.count("lean-check: ack consumed: %s net +2 of 5" % PLAN_REL) == 1, out
    assert out.count("OUTCOME:") == 1 and out.rstrip().endswith("OUTCOME: pass")
    assert PLAN_REL in repo.main_files()


def case_net_positive_refusal_without_the_flag_stays_unchanged(repo):
    gate_base(repo)
    write_ack(repo)
    repo.branch("l19", net_growth_files())
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l19")
    assert rc == 1, out
    assert "needs-operator: lean-check " + PLAN_REL + " net non-test harness lines +2" in out, out
    assert "ack consumed" not in out
    assert out.count("OUTCOME:") == 1
    assert_kept(repo, "l19", before)


def case_usage_names_the_operator_ack_flag_and_ack_file(repo):
    text = LAND.read_text()
    usage = next(ln for ln in text.splitlines() if "usage: land <task-branch>" in ln)
    assert "[--operator-ack]" in usage  # the runtime usage_error line, not the header
    assert "~/.ai-playbook/lean-check-acks.json" in text  # the ack file lives in the header
    assert "--preserve-commits" in usage


def case_acked_landing_forwards_a_skip_note_for_a_skipped_plan(repo):
    gate_base(repo)
    write_ack(repo)
    files = net_growth_files()
    files[OPERATOR_PLAN_REL] = lean_plan(resolution="operator", files=("scripts/foo.py",))
    repo.branch("l21", files)
    rc, out = repo.land("l21", extra_args=["--operator-ack"])
    assert rc == 0, out
    assert out.count("lean-check: skipped") == 1, out
    assert out.count("lean-check: ack consumed:") == 1, out
    assert out.count("OUTCOME:") == 1 and out.rstrip().endswith("OUTCOME: pass")


def case_acked_retry_prints_the_consumption_line_once(repo):
    gate_base(repo)
    write_ack(repo)
    repo.branch("l23", net_growth_files())
    marker = repo.wts / "moved-acked"
    cmd = (f"if [ ! -e {marker} ]; then touch {marker}; "
           f"git -C {repo.root} commit -q --allow-empty -m moved; fi")
    rc, out = repo.land("l23", test_cmd=cmd, extra_args=["--operator-ack"])
    assert rc == 0, out
    assert out.count("attempt 1:") == 1, out  # the one-retry notice
    assert out.count("lean-check: ack consumed: %s net +2 of 5" % PLAN_REL) == 1, out
    assert out.count("OUTCOME:") == 1 and out.rstrip().endswith("OUTCOME: pass")
    assert PLAN_REL in repo.main_files()


def case_stopped_landing_prints_no_consumption_line(repo):
    gate_base(repo)
    write_ack(repo)
    repo.branch("l24", net_growth_files())
    git(repo.root, "checkout", "-q", "-b", "other")
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l24", extra_args=["--operator-ack"])
    assert rc == 1 and "not on main" in out, out
    assert "lean-check: ack consumed:" not in out, out
    assert_kept(repo, "l24", before)


def case_acked_landing_works_through_the_temporary_worktree_arm(repo):
    gate_base(repo)
    write_ack(repo)
    repo.branch("l25", net_growth_files())
    git(repo.root, "worktree", "remove", "--force", str(repo.wts / "l25"))
    rc, out = repo.land("l25", extra_args=["--operator-ack"])
    assert rc == 0, out
    assert out.count("lean-check: ack consumed: %s net +2 of 5" % PLAN_REL) == 1, out
    assert PLAN_REL in repo.main_files()


def case_unknown_argument_is_a_usage_error(repo):
    gate_base(repo)
    repo.branch("l22", net_growth_files())
    rc, out = repo.land("l22", extra_args=["--bogus"])
    assert rc == 3, out
    assert "unknown argument: --bogus" in out, out


def _scripts_copy(repo, stub=None):
    """A scripts directory with land_squash.sh and done-lock.sh; cause_check.py is a stub or absent."""
    d = repo.wts.parent / "scripts-copy"
    d.mkdir()
    for name in ("land_squash.sh", "done-lock.sh"):
        (d / name).write_text((SCRIPTS / name).read_text())
    if stub is not None:
        (d / "cause_check.py").write_text(stub)
    return d / "land_squash.sh"


def case_cause_check_tool_error_refuses_with_exit_3_and_no_retry(repo):
    gate_base(repo)
    repo.branch("l8", {PLAN_REL: lean_plan(), "scripts/foo.py": "x\n"})
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l8", script=_scripts_copy(repo, "import sys\nprint('boom')\nsys.exit(2)\n"))
    assert rc == 3, out
    assert "attempt 2" not in out and out.rstrip().endswith("OUTCOME: tool_error")
    assert_kept(repo, "l8", before)


def case_missing_cause_check_refuses_with_exit_3_before_any_merge(repo):
    repo.branch("l9", {"a.txt": "a"})
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("l9", script=_scripts_copy(repo))
    assert rc == 3 and "cause_check.py" in out, out
    assert_kept(repo, "l9", before)


# ---- archive warning step (warning-only; plan 2026-12-17-inline-run-archives-without-gate) ----
WARN = "land_squash: warning: "
CLEAN_PLAN = "# Plan: demo\n\n## Tasks\n\n- [x] done\n\n## Disposition of question file\n\nnone\n"
OPEN_PLAN = CLEAN_PLAN.replace("- [x] done", "- [ ] open")


def live_rel(slug):
    return "docs/history/plans/2026-12-01-%s.md" % slug


def done_rel(slug):
    return "docs/history/plans/completed/2026-12-01-%s.md" % slug


def archive_branch(repo, name, slugs, texts=None):
    """Main carries each live plan; the branch moves each one into completed/."""
    gate_base(repo)
    for slug in slugs:
        repo.commit(repo.root, live_rel(slug), (texts or {}).get(slug, CLEAN_PLAN), "plan " + slug)
    wt = repo.branch(name, {"scripts/new.py": "x\n"})
    (wt / done_rel(slugs[0])).parent.mkdir(parents=True, exist_ok=True)
    for slug in slugs:
        git(wt, "mv", live_rel(slug), done_rel(slug))
    git(wt, "commit", "-q", "-m", "archive")
    return wt


def write_facts(root, value):
    f = Path(root) / ".ai-playbook" / "facts.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text('# facts\n\n```toml\nreviews_dir = "%s"\n```\n' % value)
    home = Path(value) if os.path.isabs(value) else Path(root) / value
    home.mkdir(parents=True, exist_ok=True)
    return home


def both_homes(repo, wt):
    return write_facts(wt, str(repo.wts / "rev-wt")), write_facts(repo.root, str(repo.wts / "rev-primary"))


def put_note(home, slug, n=1, kind="plan-review", tail="exec"):
    (Path(home) / ("2026-12-02-%s-%s-%s-r%d.md" % (kind, slug, tail, n))).write_text("note\n")


def warnings(out):
    return [ln for ln in out.splitlines() if ln.startswith(WARN)]


def case_archive_without_a_note_stops_the_landing(repo):
    wt = archive_branch(repo, "w1", ["demo"])
    both_homes(repo, wt)
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("w1")
    assert rc == 1, out
    assert "archive without an execution note: " + done_rel("demo") in out, out
    assert "land_squash: landed" not in out, out
    assert "OUTCOME: fail" in out, out
    assert "branch 'w1' is kept" in out, out
    assert_kept(repo, "w1", before)
    assert done_rel("demo") not in repo.main_files()


def case_archive_waiver_flag_turns_the_stop_into_a_warning(repo):
    wt = archive_branch(repo, "w11", ["demo"])
    both_homes(repo, wt)
    rc, out = repo.land("w11", extra_args=["--archive-no-note", done_rel("demo")])
    assert rc == 0, out
    assert warnings(out) == [WARN + done_rel("demo") + ": no execution note, waived by --archive-no-note"], out
    assert "land_squash: landed w11 on main" in out, out


def case_archive_waiver_names_one_plan_only(repo):
    wt = archive_branch(repo, "w12", ["one", "two"])
    both_homes(repo, wt)
    rc, out = repo.land("w12", extra_args=["--archive-no-note", done_rel("one")])
    assert rc == 1, out
    assert "archive without an execution note: " + done_rel("two") + " (" in out, out
    assert "land_squash: landed" not in out, out


def case_archive_gate_stop_still_prints_the_archive_check_warnings(repo):
    wt = archive_branch(repo, "w1b", ["demo"], {"demo": OPEN_PLAN})
    both_homes(repo, wt)
    rc, out = repo.land("w1b")
    assert rc == 1, out
    assert warnings(out) == [WARN + done_rel("demo") + ": archive-check: unchecked boxes: 1"], out
    assert "archive without an execution note: " + done_rel("demo") in out, out


def case_empty_and_suffixed_notes_do_not_count(repo):
    wt = archive_branch(repo, "w3b", ["demo"])
    home, _ = both_homes(repo, wt)
    (Path(home) / "2026-12-02-plan-review-demo-exec-r1.md").write_text("")
    (Path(home) / "2026-12-02-plan-review-demo-exec-r1x.md").write_text("note\n")
    rc, out = repo.land("w3b")
    assert rc == 1, out
    assert "archive without an execution note: " + done_rel("demo") in out, out


def case_note_removed_before_the_retry_stops_the_landing(repo):
    wt = archive_branch(repo, "w10", ["demo"])
    home, _ = both_homes(repo, wt)
    note = Path(home) / "2026-12-02-plan-review-demo-exec-r1.md"
    note.write_text("note\n")
    marker = repo.wts / "moved-w10"
    cmd = (f"if [ ! -e {marker} ]; then touch {marker}; "
           f"git -C {repo.root} commit -q --allow-empty -m moved; "
           f"else rm -f {note}; fi")
    rc, out = repo.land("w10", test_cmd=cmd)
    assert rc == 1, out
    assert out.count("attempt 1:") == 1, out
    assert "archive without an execution note: " + done_rel("demo") in out, out
    assert "land_squash: landed" not in out, out
    assert git(repo.root, "log", "--format=%s", "main").splitlines()[0] == "moved", out
    assert git(repo.root, "rev-parse", "--verify", "w10"), out


def case_note_for_only_one_of_two_plans_names_the_other(repo):
    wt = archive_branch(repo, "w2", ["one", "two"])
    home, _ = both_homes(repo, wt)
    put_note(home, "one")
    rc, out = repo.land("w2")
    assert rc == 1, out
    assert done_rel("two") in out and done_rel("one") not in out, out


def case_note_for_a_longer_slug_does_not_count(repo):
    wt = archive_branch(repo, "w3", ["demo"])
    home, _ = both_homes(repo, wt)
    put_note(home, "demo-extra")
    rc, out = repo.land("w3")
    assert rc == 1, out
    assert "archive without an execution note: " + done_rel("demo") in out, out


def case_review_records_that_are_not_the_note_do_not_count(repo):
    wt = archive_branch(repo, "w4", ["demo"])
    home, _ = both_homes(repo, wt)
    (Path(home) / "2026-12-02-demo-code-review-r1.md").write_text("review\n")  # the real code-review record shape
    put_note(home, "demo", tail="plain")  # plan review record without the exec marker
    rc, out = repo.land("w4")
    assert rc == 1, out
    assert "archive without an execution note: " + done_rel("demo") in out, out


def case_unticked_box_prints_an_archive_check_line_with_the_plan_path(repo):
    wt = archive_branch(repo, "w5", ["demo"], {"demo": OPEN_PLAN})
    home, _ = both_homes(repo, wt)
    put_note(home, "demo")
    rc, out = repo.land("w5")
    assert rc == 0, out
    assert warnings(out) == [WARN + done_rel("demo") + ": archive-check: unchecked boxes: 1"], out


def case_a_plan_archived_as_delete_plus_add_is_selected(repo):
    gate_base(repo)
    repo.commit(repo.root, live_rel("demo"), "# Plan: a\n\nold words one\nold words two\n", "plan")
    wt = repo.branch("w6", {"scripts/new.py": "x\n"})
    (wt / done_rel("demo")).parent.mkdir(parents=True)
    git(wt, "rm", "-q", live_rel("demo"))
    repo.commit(wt, done_rel("demo"), CLEAN_PLAN + "\nplenty of different text\n" * 5, "archive")
    listing = git(wt, "diff", "--name-status", "-M", "main", "HEAD", "--", "docs/history/plans/")
    assert listing.startswith("A") and "\nD" in listing or listing.startswith("D"), listing
    both_homes(repo, wt)
    rc, out = repo.land("w6")
    assert rc == 1, out
    assert "archive without an execution note: " + done_rel("demo") in out, out


def _invalid_utf8_plan_branch(repo, name):
    gate_base(repo)
    wt = repo.branch(name, {"scripts/new.py": "x\n"})
    (wt / done_rel("demo")).parent.mkdir(parents=True)
    (wt / done_rel("demo")).write_bytes(b"# Plan\n\xff\xfe\xfa\n")
    git(wt, "add", done_rel("demo"))
    git(wt, "commit", "-q", "-m", "archive")
    return wt


def _could_not_run(repo, wt, out, rc):
    assert rc == 0, out
    assert out.count(WARN + "archive-check could not run for " + done_rel("demo")) == 1, out
    assert not any("archive-check: " in ln for ln in out.splitlines()), out
    assert done_rel("demo") in repo.main_files()


def case_archive_check_tool_error_on_invalid_utf8_still_lands(repo):
    wt = _invalid_utf8_plan_branch(repo, "w7a")
    home, _ = both_homes(repo, wt)
    put_note(home, "demo")
    rc, out = repo.land("w7a")
    _could_not_run(repo, wt, out, rc)


def _delegating_stub(tail):
    return ("import subprocess, sys\nif sys.argv[1] == 'lean-check':\n"
            "    sys.exit(subprocess.call([sys.executable, %r] + sys.argv[1:]))\n%s" % (str(SCRIPTS / "cause_check.py"), tail))


def _stub_copy_with_facts(repo, tail):
    script = _scripts_copy(repo, _delegating_stub(tail))
    shutil.copy(SCRIPTS / "facts_paths.py", script.parent / "facts_paths.py")
    return script


def case_archive_check_nonzero_exit_counts_as_could_not_run(repo):
    wt = _invalid_utf8_plan_branch(repo, "w7b")
    home, _ = both_homes(repo, wt)
    put_note(home, "demo")
    script = _stub_copy_with_facts(repo, "print('archive-check: boom')\nprint('OUTCOME: tool_error')\nsys.exit(2)\n")
    rc, out = repo.land("w7b", script=script)
    _could_not_run(repo, wt, out, rc)


def case_archive_check_exit_0_without_an_outcome_line_counts_as_could_not_run(repo):
    wt = _invalid_utf8_plan_branch(repo, "w7c")
    home, _ = both_homes(repo, wt)
    put_note(home, "demo")
    script = _stub_copy_with_facts(repo, "print('archive-check: stray')\nsys.exit(0)\n")
    rc, out = repo.land("w7c", script=script)
    _could_not_run(repo, wt, out, rc)


def case_retried_landing_prints_each_warning_once_after_the_retry_notice(repo):
    # The warning buffer resets per attempt and prints once after the merge, so the new lines
    # never need the awk duplicate filter that the lean-check lines pass through.
    wt = archive_branch(repo, "w8", ["demo"], {"demo": OPEN_PLAN})
    home, _ = both_homes(repo, wt)
    put_note(home, "demo")
    marker = repo.wts / "moved-w8"
    cmd = (f"if [ ! -e {marker} ]; then touch {marker}; "
           f"git -C {repo.root} commit -q --allow-empty -m moved; fi")
    rc, out = repo.land("w8", test_cmd=cmd)
    assert rc == 0, out
    assert out.count("attempt 1:") == 1
    assert out.count(WARN + done_rel("demo") + ": archive-check: unchecked boxes: 1") == 1, out
    assert out.index("attempt 1:") < out.index(WARN) < out.index("land_squash: landed w8 on main")


def case_archive_with_a_note_and_a_clean_check_prints_nothing(repo):
    wt = archive_branch(repo, "w9b", ["demo"])
    home, _ = both_homes(repo, wt)
    put_note(home, "demo")
    rc, out = repo.land("w9b")
    assert rc == 0 and warnings(out) == [], out
    assert "land_squash: landed w9b on main" in out, out


def case_note_in_the_worktree_home_only_gives_no_warning(repo):
    wt = archive_branch(repo, "w9", ["one", "two"])
    home, _ = both_homes(repo, wt)
    put_note(home, "one")
    put_note(home, "two")
    rc, out = repo.land("w9")
    assert rc == 0 and warnings(out) == [], out


def case_note_in_the_primary_home_only_gives_no_warning(repo):
    wt = archive_branch(repo, "w10", ["one", "two"])
    _, home = both_homes(repo, wt)
    put_note(home, "one")
    put_note(home, "two")
    rc, out = repo.land("w10")
    assert rc == 0 and warnings(out) == [], out


def case_two_exec_notes_count_as_one_found_note(repo):
    wt = archive_branch(repo, "w11", ["one", "two"])
    home, _ = both_homes(repo, wt)
    put_note(home, "one", 1)
    put_note(home, "one", 2)
    put_note(home, "two")
    rc, out = repo.land("w11")
    assert rc == 0 and warnings(out) == [], out


def case_other_plan_moves_give_no_warning(repo):
    gate_base(repo)
    for slug in ("defer", "reject", "done-a", "edit"):
        repo.commit(repo.root, live_rel(slug), CLEAN_PLAN + "\nunique %s\n" % slug * 4, "plan " + slug)
    repo.commit(repo.root, "docs/history/plans/2026-12-01-dir/PLAN.md", CLEAN_PLAN + "\nunique dir\n" * 4, "dir plan")
    repo.commit(repo.root, done_rel("old"), CLEAN_PLAN + "\nunique old\n" * 4, "archived")
    repo.commit(repo.root, done_rel("renamed"), CLEAN_PLAN + "\nunique renamed\n" * 4, "archived2")
    repo.commit(repo.root, live_rel("real"), CLEAN_PLAN + "\nunique real\n" * 4, "plan real")
    wt = repo.branch("w12", {"scripts/new.py": "x\n"})
    plans = wt / "docs/history/plans"
    for sub in ("deferred", "rejected", "completed/2026-12-01-dir"):
        (plans / sub).mkdir(parents=True, exist_ok=True)
    git(wt, "mv", live_rel("defer"), "docs/history/plans/deferred/2026-12-01-defer.md")
    git(wt, "mv", live_rel("reject"), "docs/history/plans/rejected/2026-12-01-reject.md")
    git(wt, "mv", "docs/history/plans/2026-12-01-dir/PLAN.md", "docs/history/plans/completed/2026-12-01-dir/PLAN.md")
    git(wt, "mv", done_rel("renamed"), done_rel("renamed2"))
    (wt / done_rel("old")).write_text(CLEAN_PLAN + "\nunique old\n" * 4 + "edited\n")
    git(wt, "mv", live_rel("real"), done_rel("real"))
    git(wt, "add", "-A")
    git(wt, "commit", "-q", "-m", "moves")
    home, _ = both_homes(repo, wt)
    put_note(home, "real")
    rc, out = repo.land("w12")
    assert rc == 0, out
    assert warnings(out) == [], out


def case_landing_with_no_plan_move_prints_no_warning(repo):
    gate_base(repo)
    repo.branch("w13", {"scripts/new.py": "x\n"})
    rc, out = repo.land("w13")
    assert rc == 0 and WARN not in out, out


def case_stopped_landing_prints_no_archive_warning(repo):
    wt = archive_branch(repo, "w14", ["demo"])
    both_homes(repo, wt)
    rc, out = repo.land("w14", test_cmd="false")
    assert rc == 1 and "tests failed" in out and WARN not in out, out


def case_temporary_worktree_arm_resolves_the_primary_home(repo):
    wt = archive_branch(repo, "w15", ["one", "two"])
    home = write_facts(repo.root, str(repo.wts / "rev-primary"))
    put_note(home, "one")
    put_note(home, "two")
    git(repo.root, "worktree", "remove", "--force", str(wt))
    rc, out = repo.land("w15")
    assert rc == 0 and warnings(out) == [], out


def case_relative_and_absolute_reviews_dir_both_resolve(repo):
    wt = archive_branch(repo, "w16", ["one", "two", "three"])
    rel_home = write_facts(wt, "reviews-rel")
    abs_home = write_facts(repo.root, str(repo.wts / "rev-primary"))
    put_note(rel_home, "one")
    put_note(abs_home, "two")
    put_note(abs_home, "three")
    rc, out = repo.land("w16")
    assert rc == 0 and warnings(out) == [], out


def case_no_resolvable_home_prints_one_unresolved_line_and_no_note_line(repo):
    # Fail-open by design: with no reviews_dir no note can exist, so the landing warns and proceeds.
    archive_branch(repo, "w17", ["demo"])
    rc, out = repo.land("w17")
    assert rc == 0, out
    assert warnings(out) == [WARN + "reviews home unresolved for " + done_rel("demo")], out


def case_missing_reviews_dir_counts_as_an_unresolved_home(repo):
    wt = archive_branch(repo, "w18", ["demo"])
    write_facts(wt, "reviews-here")
    (wt / "reviews-here").rmdir()
    rc, out = repo.land("w18")
    assert rc == 0, out
    assert warnings(out) == [WARN + "reviews home unresolved for " + done_rel("demo")], out


def case_plan_name_with_sed_special_characters_keeps_a_whole_warning_line(repo):
    slug = "a&b|c"
    wt = archive_branch(repo, "w19", [slug], texts={slug: CLEAN_PLAN.replace("[x]", "[ ]")})
    put_note(write_facts(wt, "reviews-here"), slug)
    rc, out = repo.land("w19")
    assert rc == 0, out
    assert WARN + done_rel(slug) + ": archive-check: unchecked boxes: 1" in warnings(out), out
    assert not any(p.name.endswith("archive-check: |p") for p in Path(repo.root).iterdir()), out

def _flap_harness(repo, codes, tag=""):
    """Counting stub test command plus a recording sleep seam; returns (cmd, runs, sleeps).

    An entry of codes is an exit code, the base-move sentinel "M", or a pair
    (code, payload): the stub prints the payload text to standard output on
    that run, then exits with the code. TMPDIR points at a dedicated empty
    directory, which the stub inherits (see _assert_tmp_empty).
    """
    runs, sleeps = repo.wts / f"flap-runs{tag}", repo.wts / f"flap-sleeps{tag}"
    script = repo.wts / f"flap-stub{tag}.sh"
    script.write_text(
        f"echo x >> {runs}\n"
        f"ls \"$TMPDIR\" | wc -l >> {repo.wts}/flap-tmpseen{tag}\n"
        f"n=$(wc -l < {runs} | tr -d ' ')\n"
        f"code=$(sed -n \"${{n}}p\" {repo.wts}/flap-codes{tag})\n"
        f"if [ -f {repo.wts}/flap-out{tag}-$n ]; then cat {repo.wts}/flap-out{tag}-$n; fi\n"
        f"if [ \"$code\" = M ]; then git -C {repo.root} commit -q --allow-empty -m moved; code=0; fi\n"
        f"exit ${{code:-0}}\n")
    lines = []
    for n, entry in enumerate(codes, 1):
        if isinstance(entry, tuple):
            entry, payload = entry
            (repo.wts / f"flap-out{tag}-{n}").write_text(payload)
        lines.append(str(entry))
    (repo.wts / f"flap-codes{tag}").write_text("\n".join(lines) + "\n")
    sleeper = repo.wts / f"flap-sleep{tag}.sh"
    sleeper.write_text(f"echo \"$1\" >> {sleeps}\n")
    repo.env["LAND_SQUASH_SLEEP_CMD"] = f"bash {sleeper}"
    repo.env["LAND_SQUASH_RETRY_BASE"] = "30"
    tmp = repo.wts.parent / "land-tmp"
    tmp.mkdir(exist_ok=True)
    repo.env["TMPDIR"] = str(tmp)
    return f"bash {script}", runs, sleeps


def _assert_tmp_empty(repo):
    left = sorted(p.name for p in (repo.wts.parent / "land-tmp").iterdir())
    assert left == [], left


def _summary(*suites, **fields):
    """One runner-shaped summary line whose timed_out lists the given suite paths."""
    line = {"status": "timeout", "report": "r.json", "suite_count": 3, "collected": 0,
            "executed": 0, "duration": 1.0, "timed_out": list(suites)}
    line.update(fields)
    return json.dumps(line, sort_keys=True) + "\n"


def _count(path):
    return len(path.read_text().split()) if path.exists() else 0


def _printed_delays(out):
    return [(int(n), int(d)) for n, d in re.findall(r"load flap: retry (\d)/3 in (\d+)s", out)]


def _assert_delays_match(out, sleeps):
    recorded = [int(x) for x in sleeps.read_text().split()] if sleeps.exists() else []
    printed = _printed_delays(out)
    assert [d for _, d in printed] == recorded, (printed, recorded)
    assert [n for n, _ in printed] == list(range(1, len(printed) + 1)), printed
    for n, d in printed:
        assert 0 <= d <= min(240, 30 * 2 ** n), (n, d)


def case_flap_then_pass_lands_after_two_runs_and_one_sleep(repo):
    repo.branch("fl1", {"fl1.txt": "x"})
    cmd, runs, sleeps = _flap_harness(repo, [76, 0])
    rc, out = repo.land("fl1", test_cmd=cmd)
    assert rc == 0, out
    assert _count(runs) == 2 and _count(sleeps) == 1, out
    _assert_delays_match(out, sleeps)
    assert "fl1.txt" in repo.main_files()


def case_four_flaps_stop_after_four_runs_and_three_sleeps(repo):
    repo.branch("fl2", {"fl2.txt": "x"})
    cmd, runs, sleeps = _flap_harness(repo, [76, 76, 76, 76])
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("fl2", test_cmd=cmd)
    assert rc == 1 and "load flap after 3 retries" in out, out
    assert _count(runs) == 4 and _count(sleeps) == 3, out
    _assert_delays_match(out, sleeps)
    assert git(repo.root, "rev-parse", "main") == before


def case_gate_busy_exit_stops_without_retry(repo):
    repo.branch("fl3", {"fl3.txt": "x"})
    cmd, runs, sleeps = _flap_harness(repo, [75, 0])
    rc, out = repo.land("fl3", test_cmd=cmd)
    assert rc == 1 and "gate busy" in out and "load flap" not in out, out
    assert _count(runs) == 1 and _count(sleeps) == 0


def case_real_failure_stops_after_one_run_without_sleep(repo):
    repo.branch("fl4", {"fl4.txt": "x"})
    cmd, runs, sleeps = _flap_harness(repo, [1, 0])
    rc, out = repo.land("fl4", test_cmd=cmd)
    assert rc == 1 and "tests failed" in out, out
    assert _count(runs) == 1 and _count(sleeps) == 0


def case_flaps_across_a_base_move_share_one_counter(repo):
    repo.branch("fl5", {"fl5.txt": "x"})
    # run 1 flaps; run 2 passes but moves main (second rebase attempt); runs 3-5 flap.
    cmd, runs, sleeps = _flap_harness(repo, [76, "M", 76, 76, 76])
    rc, out = repo.land("fl5", test_cmd=cmd)
    assert rc == 1 and "load flap after 3 retries" in out, out
    assert "attempt 1:" in out
    assert _count(runs) == 5 and _count(sleeps) == 3, out
    _assert_delays_match(out, sleeps)


def case_load_flap_deadline_stops_further_retries(repo):
    repo.branch("fl6", {"fl6.txt": "x"})
    cmd, runs, sleeps = _flap_harness(repo, [76, 76])
    repo.env["LAND_SQUASH_DEADLINE_SECS"] = "0"
    rc, out = repo.land("fl6", test_cmd=cmd)
    assert rc == 1 and "load flap after 0 retries" in out, out
    assert _count(runs) == 1 and _count(sleeps) == 0


def case_real_runner_with_a_failing_test_runs_once(repo):
    repo.branch("fl7", {"fl7.txt": "x"})
    fixture = repo.wts / "runner-fixture"
    (fixture / "scripts").mkdir(parents=True)
    (fixture / "scripts" / "test_fail_fixture.py").write_text(
        "import unittest\nclass T(unittest.TestCase):\n    def test_fail(self):\n        self.fail('x')\n")
    runs = repo.wts / "e2e-runs"
    repo.env.pop("AI_PLAYBOOK_TEST_SLOT_HELD", None)
    repo.env.update({
        "AI_PLAYBOOK_TEST_SLOT_DIR": str(repo.wts / "e2e-slots"), "AI_PLAYBOOK_TEST_SLOTS": "1",
        "AI_PLAYBOOK_TEST_VENV": str(Path(sys.executable).parent),
    })
    for key in ("PYTHONHOME", "PYTHONPATH"):
        repo.env.pop(key, None)
    cmd = (f"echo x >> {runs}; {sys.executable} {SCRIPTS / 'run_required_test_suite.py'} "
           f"--repo-root {fixture} --json-report {repo.wts / 'e2e-report.json'} --workers 1 "
           f"--suite-timeout 60 --per-script-timeout 30 --cleanup-grace 2")
    rc, out = repo.land("fl7", test_cmd=cmd)
    assert rc == 1 and "tests failed" in out and "load flap" not in out, out
    assert _count(runs) == 1


X = "scripts/test_x.py"
NOTE = "land_squash: note: no usable summary line after exit 76; hang check skipped"
HANG_TEXT = "hanging test suspected:"


def _p(*suites):
    return (76, _summary(*suites))


# Regression pins: they pass against the script before the hang stop and stay green after it.
def case_pin_exit_codes_with_a_summary_line_present(repo):
    rows = [
        ("pa", [(0, _summary())], 0, "landed", 1, 0),
        ("pb", [(1, _summary(X)), 0], 1, "tests failed (before the lock)", 1, 0),
        ("pc", [(75, _summary(X)), 0], 1, "gate busy", 1, 0),
        ("pd", [(76, _summary()), (0, _summary())], 0, "load flap: retry 1/3", 2, 1),
    ]
    for i, (name, codes, want_rc, text, want_runs, want_sleeps) in enumerate(rows):
        repo.branch(name, {f"{name}.txt": "x"})
        cmd, runs, sleeps = _flap_harness(repo, codes, tag=str(i))
        rc, out = repo.land(name, test_cmd=cmd)
        assert rc == want_rc and text in out, (name, out)
        assert _count(runs) == want_runs and _count(sleeps) == want_sleeps, (name, out)
        assert HANG_TEXT not in out, (name, out)


def case_pin_stub_output_is_kept_byte_for_byte_per_stream(repo):
    # Each stream keeps its bytes and its own order. The order between the two streams is not pinned:
    # the capture adds one pipe hop to standard output only, so a tight interleaving can swap.
    repo.branch("po", {"po.txt": "x"})
    stub = repo.wts / "order-stub.sh"
    stub.write_text("echo out1\necho err1 >&2\necho out2\necho err2 >&2\nprintf 'tail-no-newline\\n'\n")
    cmd = ["bash", str(LAND), "land", "po", "--test-cmd", f"bash {stub}", "--primary", str(repo.root)]
    done = subprocess.run(cmd, env=repo.env, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert "out1\nout2\ntail-no-newline\nland_squash: landed po" in done.stdout, done.stdout
    assert done.stderr == "err1\nerr2\n", done.stderr


def case_pin_no_file_is_left_in_tmpdir_on_every_exit_path(repo):
    rows = [
        ("lp", [0]),
        ("lh", [_p(X), _p(X), 0]),
        ("lr", [76, 76, 76, 76]),
        ("lb", [75]),
        ("lf", [1]),
    ]
    for i, (name, codes) in enumerate(rows):
        repo.branch(name, {f"{name}.txt": "x"})
        cmd, _, _ = _flap_harness(repo, codes, tag=str(i))
        repo.land(name, test_cmd=cmd)
        # positive control: during the run the side file exists in TMPDIR, so the check can fail
        seen = [int(x) for x in (repo.wts / f"flap-tmpseen{i}").read_text().split()]
        assert seen and min(seen) >= 1, (name, seen)
        _assert_tmp_empty(repo)


def case_two_runs_naming_the_same_suite_stop_with_the_hang_text(repo):
    repo.branch("h1", {"h1.txt": "x"})
    cmd, runs, sleeps = _flap_harness(repo, [_p(X), _p(X), 0])
    before = git(repo.root, "rev-parse", "main")
    rc, out = repo.land("h1", test_cmd=cmd)
    assert rc == 1 and f"{HANG_TEXT} {X} (timed out on 2 runs in a row)" in out, out
    assert "load flap after" not in out and "branch 'h1' is kept" in out, out
    assert _count(runs) == 2 and _count(sleeps) == 1, out
    assert git(repo.root, "rev-parse", "main") == before


A, B, C = "scripts/test_a.py", "scripts/test_b.py", "scripts/test_c.py"
# name, run entries, stop expected, names in the stop text, runs, sleeps
HANG_ROWS = [
    ("overlap_names_only_the_shared_suite", [_p(A, B), _p(B, C), 0], True, [B], 2, 1),
    ("shared_suites_are_sorted", [_p(C, B, A), _p(C, A), 0], True, [A, C], 2, 1),
    ("alternating_sets_do_not_stop", [_p(A), _p(B), _p(A), 0], False, [], 4, 3),
    ("a_run_with_no_list_between_clears", [_p(A), 76, _p(A), 0], False, [], 4, 3),
    ("two_empty_lists_do_not_stop", [_p(), _p(), 0], False, [], 3, 2),
    ("a_pass_and_a_new_attempt_clear_the_set", [_p(A), "M", _p(A), 0], False, [], 4, 2),
]


def case_table_hang_stop_rows(repo):
    for i, (name, codes, stops, names, want_runs, want_sleeps) in enumerate(HANG_ROWS):
        branch = f"t{i}"
        repo.branch(branch, {f"{branch}.txt": "x"})
        cmd, runs, sleeps = _flap_harness(repo, codes, tag=str(i))
        rc, out = repo.land(branch, test_cmd=cmd)
        assert (HANG_TEXT in out) == stops, (name, out)
        assert _count(runs) == want_runs and _count(sleeps) == want_sleeps, (name, out)
        if stops:
            assert rc == 1 and f"{HANG_TEXT} {', '.join(names)} (timed out" in out, (name, out)
        else:
            assert rc == 0 and "load flap" in out, (name, out)


VALID_X = _summary(X)
# name, payload that must not stop, payload with the same shape and a valid final line that must stop
PARSE_ROWS = [
    ("no_summary_line", "plain output\n", "plain output\n" + VALID_X),
    ("malformed_last_line", '{"timed_out": ["scripts/test_x.py"\n', '{"timed_out": ["scripts/test_x.py"\n' + VALID_X),
    ("valid_line_then_other_output", VALID_X + "trailing output\n", "trailing output\n" + VALID_X),
    ("fake_line_earlier", '{"timed_out": ["scripts/test_x.py"]}\nall done\n',
     '{"timed_out": ["scripts/test_x.py"]}\n' + VALID_X),
    ("non_list_field", _summary(X).replace('["scripts/test_x.py"]', '"scripts/test_x.py"'), VALID_X),
    ("list_of_non_strings", _summary().replace('"timed_out": []', '"timed_out": [1]'), VALID_X),
    ("no_runner_keys", '{"timed_out": ["scripts/test_x.py"]}\n', VALID_X),
    ("empty_string_suite", _summary().replace('"timed_out": []', '"timed_out": [""]'), VALID_X),
    ("missing_suite_count_only", _summary(X).replace('"suite_count": 3, ', ''), VALID_X),
]


def case_table_parse_rows_keep_retries_and_print_the_note(repo):
    for i, (name, bad, good) in enumerate(PARSE_ROWS):
        branch = f"n{i}"
        repo.branch(branch, {f"{branch}.txt": "x"})
        cmd, runs, sleeps = _flap_harness(repo, [(76, bad)] * 4, tag=f"n{i}")
        rc, out = repo.land(branch, test_cmd=cmd)
        assert rc == 1 and "load flap after 3 retries" in out and HANG_TEXT not in out, (name, out)
        assert _count(runs) == 4 and out.count(NOTE) == 4, (name, out)
        branch = f"g{i}"
        repo.branch(branch, {f"{branch}.txt": "x"})
        cmd, runs, sleeps = _flap_harness(repo, [(76, good)] * 2, tag=f"g{i}")
        rc, out = repo.land(branch, test_cmd=cmd)
        assert rc == 1 and HANG_TEXT in out and NOTE not in out, (name, out)
        assert _count(runs) == 2, (name, out)


def case_real_failure_on_run_two_is_not_the_hang_stop(repo):
    repo.branch("sw", {"sw.txt": "x"})
    cmd, runs, sleeps = _flap_harness(repo, [_p(X), (1, _summary(X))])
    rc, out = repo.land("sw", test_cmd=cmd)
    assert rc == 1 and "tests failed (before the lock)" in out and HANG_TEXT not in out, out
    assert _count(runs) == 2, out


def case_real_runner_summary_line_feeds_the_hang_stop(repo):
    repo.branch("rr", {"rr.txt": "x"})
    fixture = repo.wts / "hang-fixture"
    (fixture / "scripts").mkdir(parents=True)
    (fixture / "scripts" / "test_hang_fixture.py").write_text(
        "import time, unittest\nclass T(unittest.TestCase):\n    def test_hang(self):\n        time.sleep(30)\n")
    env = {**os.environ, "AI_PLAYBOOK_TEST_SLOT_HELD": "1", "AI_PLAYBOOK_TEST_VENV": str(Path(sys.executable).parent)}
    for key in ("PYTHONHOME", "PYTHONPATH"):
        env.pop(key, None)
    done = subprocess.run(
        [sys.executable, str(SCRIPTS / "run_required_test_suite.py"), "--repo-root", str(fixture),
         "--json-report", str(repo.wts / "hang-report.json"), "--workers", "1",
         "--timeout-context", "strict", "--per-script-timeout", "3", "--suite-timeout", "20",
         "--cleanup-grace", "0.1"],
        env=env, capture_output=True, text=True, timeout=120)
    assert done.returncode == 76, (done.stdout, done.stderr)
    line = [ln for ln in done.stdout.splitlines() if ln.strip()][-1]
    listed = json.loads(line)["timed_out"]
    assert listed, line
    cmd, runs, sleeps = _flap_harness(repo, [(76, line + "\n"), (76, line + "\n"), 0])
    rc, out = repo.land("rr", test_cmd=cmd)
    assert rc == 1 and f"{HANG_TEXT} {', '.join(listed)} (timed out" in out, out
    assert _count(runs) == 2, out


def _case(fn):
    def run(self):
        fn(self.repo)
    return run


class LandSquashTest(unittest.TestCase):
    def setUp(self):
        tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(tmp_dir.cleanup)
        self.tmp = Path(tmp_dir.name)
        env = {"MERGE_LOCK_ROOT": str(self.tmp / "locks"), "MERGE_LOCK_POLL_SECS": "1",
               "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
        env_patch = mock.patch.dict(os.environ, env)
        env_patch.start()
        self.addCleanup(env_patch.stop)
        self.repo = Repo(self.tmp)


for _name, _fn in list(globals().items()):
    if _name.startswith("case_") and callable(_fn):
        setattr(LandSquashTest, "test_" + _name[5:], _case(_fn))
del _name, _fn  # a leftover module-level class alias would be collected twice


def load_tests(loader, tests, pattern):
    # The tests are generated with setattr, so the required-suite runner's
    # source scan finds no test method. This hook makes it pick the unittest
    # policy, which splits them across workers. Pinned by
    # test_required_test_suite.LandSquashSchedulingTest.
    return tests


if __name__ == "__main__":
    unittest.main()
