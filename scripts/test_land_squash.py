"""Behavior tests for land_squash.sh: squash, rebase, test, ff-only merge under the lock."""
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
    out, _ = p.communicate(timeout=60)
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


def _case(fn):
    def run(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            env = {"MERGE_LOCK_ROOT": str(tmp / "locks"), "MERGE_LOCK_POLL_SECS": "1",
                   "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                   "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
            with mock.patch.dict(os.environ, env):
                fn(Repo(tmp))
    return run


class LandSquashTest(unittest.TestCase):
    pass


for _name, _fn in list(globals().items()):
    if _name.startswith("case_") and callable(_fn):
        setattr(LandSquashTest, "test_" + _name[5:], _case(_fn))
del _name, _fn  # a leftover module-level class alias would be collected twice


if __name__ == "__main__":
    unittest.main()
