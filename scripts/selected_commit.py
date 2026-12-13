#!/usr/bin/env python3
"""Commit exactly the approved entries on a retained task branch.

Used by primary placement when the user keeps a task branch that holds other
edits (agents/skills/execute-plan/placement-primary.md, Kept-branch selection).
The commit is built from a temporary index seeded from HEAD, so staged edits
outside the approved set never enter it, and the real index is only touched
afterwards, under its lock, for entries still in their approved-at-consent state.

Spec (JSON file): {"branch": str, "parent": sha, "message": str,
  "entries": [{"path": str, "blob": sha, "mode": "100644",
               "index_prior": {"blob": sha, "mode": str} | null,
               "delete": bool}]}
`blob` and `mode` are the approved result recorded at consent. Working files
are never reread here.

Commands: `commit --repo R --spec S` and `reconcile --repo R --spec S`.
Exit 0 done (stdout JSON lists pending_reconciliation), 3 refused with no ref
or index change, 2 bad input.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time


class Refused(Exception):
    pass


def git(repo, *args, env=None, input_text=None, check=True):
    e = dict(os.environ)
    e["GIT_LITERAL_PATHSPECS"] = "1"
    if env:
        e.update(env)
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                       env=e, input=input_text)
    if check and r.returncode != 0:
        raise Refused(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r


def git_path(repo, name):
    p = git(repo, "rev-parse", "--git-path", name).stdout.strip()
    return p if os.path.isabs(p) else os.path.join(repo, p)


def index_entry(repo, path, index_file=None):
    env = {"GIT_INDEX_FILE": index_file} if index_file else None
    out = git(repo, "ls-files", "-s", "--", path, env=env).stdout.strip()
    stages = [ln.split() for ln in out.splitlines()]
    if not stages:
        return None
    if any(s[2] != "0" for s in stages):
        return "conflict"
    return {"mode": stages[0][0], "blob": stages[0][1]}


def tree_entry(repo, rev, path):
    out = git(repo, "ls-tree", rev, "--", path).stdout.strip()
    if not out:
        return None
    meta, _ = out.split("\t", 1)
    mode, _typ, blob = meta.split()
    return {"mode": mode, "blob": blob}


def same(a, b):
    return a == b


def approved_state(entry):
    return None if entry.get("delete") else {"mode": entry["mode"], "blob": entry["blob"]}


def build_tree(repo, spec, tmp_index):
    git(repo, "read-tree", "HEAD", env={"GIT_INDEX_FILE": tmp_index})
    env = {"GIT_INDEX_FILE": tmp_index}
    for e in spec["entries"]:
        if e.get("delete"):
            git(repo, "update-index", "--force-remove", "--", e["path"], env=env)
        else:
            git(repo, "update-index", "--add", "--cacheinfo",
                f"{e['mode']},{e['blob']},{e['path']}", env=env)
    # Exactly the accepted entries differ from HEAD; verify blobs and modes.
    changed = git(repo, "diff-index", "--cached", "--name-only", "-z", "HEAD", env=env).stdout.split("\0")
    changed = [c for c in changed if c]
    accepted = {e["path"] for e in spec["entries"]}
    extra = set(changed) - accepted
    if extra:
        raise Refused(f"temporary index differs from HEAD outside approved set: {sorted(extra)}")
    for e in spec["entries"]:
        if not same(index_entry(repo, e["path"], tmp_index), approved_state(e)):
            raise Refused(f"staged blob or mode mismatch for {e['path']}")
    return git(repo, "write-tree", env=env).stdout.strip()


def run_hook(repo, name, tmp_index, *hook_args):
    r = git(repo, "hook", "run", "--ignore-missing", name, "--", *hook_args,
            env={"GIT_INDEX_FILE": tmp_index}, check=False)
    if r.returncode != 0:
        raise Refused(f"{name} hook rejected: {(r.stdout + r.stderr).strip()}")


def lock(path):
    return os.open(path + ".lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)


def publish(repo, branch, parent, new_commit):
    """Verify HEAD and the branch tip, then move the branch, under git's own locks."""
    head_lock = git_path(repo, "HEAD")
    common = git(repo, "rev-parse", "--git-common-dir").stdout.strip()
    common = common if os.path.isabs(common) else os.path.join(repo, common)
    ref_path = os.path.join(common, "refs", "heads", branch)
    try:
        hfd = lock(head_lock)
    except FileExistsError:
        raise Refused("HEAD is locked by another git process")
    try:
        try:
            rfd = lock(ref_path)
        except FileExistsError:
            raise Refused("task branch is locked by another git process")
        except FileNotFoundError:
            os.makedirs(os.path.dirname(ref_path), exist_ok=True)
            rfd = lock(ref_path)
        try:
            cur_head = git(repo, "symbolic-ref", "-q", "HEAD", check=False).stdout.strip()
            if cur_head != f"refs/heads/{branch}":
                raise Refused(f"checked-out branch is {cur_head or 'detached'}, expected refs/heads/{branch}")
            tip = git(repo, "rev-parse", "--verify", "-q", f"refs/heads/{branch}", check=False).stdout.strip()
            if tip != parent:
                raise Refused(f"branch tip moved to {tip[:12]}, expected {parent[:12]}")
            os.write(rfd, (new_commit + "\n").encode())
            os.close(rfd)
            rfd = None
            os.rename(ref_path + ".lock", ref_path)
            stamp = f"{int(time.time())} +0000"
            ident = git(repo, "var", "GIT_COMMITTER_IDENT").stdout.strip().rsplit(" ", 2)[0]
            line = f"{parent} {new_commit} {ident} {stamp}\tcommit: selected-commit\n"
            for log in (git_path(repo, "logs/HEAD"),
                        os.path.join(common, "logs", "refs", "heads", branch)):
                try:
                    os.makedirs(os.path.dirname(log), exist_ok=True)
                    with open(log, "a") as fh:
                        fh.write(line)
                except OSError:
                    pass
        finally:
            if rfd is not None:
                os.close(rfd)
                if os.path.exists(ref_path + ".lock"):
                    os.unlink(ref_path + ".lock")
    finally:
        os.close(hfd)
        if os.path.exists(head_lock + ".lock"):
            os.unlink(head_lock + ".lock")


def reconcile(repo, spec):
    """Align accepted real-index entries to the committed result, never foreign edits."""
    index = git_path(repo, "index")
    try:
        fd = lock(index)
    except FileExistsError:
        return [e["path"] for e in spec["entries"]]
    pending = []
    tmpdir = tempfile.mkdtemp()
    try:
        tmp_index = os.path.join(tmpdir, "index")
        if os.path.exists(index):
            shutil.copyfile(index, tmp_index)
        env = {"GIT_INDEX_FILE": tmp_index}
        for e in spec["entries"]:
            target = approved_state(e)
            cur = index_entry(repo, e["path"], tmp_index if os.path.exists(tmp_index) else None)
            if same(cur, target):
                continue
            if cur == "conflict" or not same(cur, e.get("index_prior")):
                pending.append(e["path"])
                continue
            if target is None:
                git(repo, "update-index", "--force-remove", "--", e["path"], env=env)
            else:
                git(repo, "update-index", "--add", "--cacheinfo",
                    f"{target['mode']},{target['blob']},{e['path']}", env=env)
        with open(tmp_index, "rb") as fh:
            os.write(fd, fh.read())
        os.close(fd)
        fd = None
        os.rename(index + ".lock", index)
    except Exception:
        pending = [e["path"] for e in spec["entries"]]
    finally:
        if fd is not None:
            os.close(fd)
            if os.path.exists(index + ".lock"):
                os.unlink(index + ".lock")
        shutil.rmtree(tmpdir, ignore_errors=True)
    return pending


def do_commit(repo, spec):
    tmpdir = tempfile.mkdtemp()
    try:
        tmp_index = os.path.join(tmpdir, "index")
        head = git(repo, "rev-parse", "HEAD").stdout.strip()
        if head != spec["parent"]:
            raise Refused(f"HEAD {head[:12]} is not the expected parent {spec['parent'][:12]}")
        tree = build_tree(repo, spec, tmp_index)
        msg_file = os.path.join(tmpdir, "MSG")
        with open(msg_file, "w") as fh:
            fh.write(spec["message"].rstrip("\n") + "\n")
        run_hook(repo, "pre-commit", tmp_index)
        run_hook(repo, "commit-msg", tmp_index, msg_file)
        if git(repo, "write-tree", env={"GIT_INDEX_FILE": tmp_index}).stdout.strip() != tree:
            raise Refused("a hook changed the prepared tree; nothing published")
        with open(msg_file) as fh:
            message = fh.read()
        commit = git(repo, "commit-tree", tree, "-p", spec["parent"], input_text=message).stdout.strip()
        publish(repo, spec["branch"], spec["parent"], commit)
        return commit
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def do_reconcile_check(repo, spec):
    for e in spec["entries"]:
        if not same(tree_entry(repo, "HEAD", e["path"]), approved_state(e)):
            raise Refused(f"HEAD does not hold the approved result for {e['path']}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["commit", "reconcile"])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--spec", required=True)
    a = ap.parse_args(argv)
    try:
        with open(a.spec) as fh:
            spec = json.load(fh)
        repo = os.path.abspath(a.repo)
        commit = None
        if a.command == "commit":
            commit = do_commit(repo, spec)
        else:
            do_reconcile_check(repo, spec)
        try:
            pending = reconcile(repo, spec)
        except OSError:
            pending = [e["path"] for e in spec["entries"]]
    except Refused as exc:
        print(json.dumps({"status": "refused", "reason": str(exc)}))
        return 3
    except (OSError, KeyError, ValueError) as exc:
        print(json.dumps({"status": "bad-input", "reason": str(exc)}))
        return 2
    print(json.dumps({"status": "committed" if commit else "reconciled",
                      "commit": commit, "pending_reconciliation": pending}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
