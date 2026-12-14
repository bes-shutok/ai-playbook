"""Read optional committed project choices. Never run code from the target."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib

CHOICES = {
    "project_type": {"pet", "company"},
    "artifact_visibility": {"public", "private"},
    "worktree_policy": {"primary", "worktrees"},
}
PATHS = {"plans_dir", "plans_completed_dir", "backlog_dir", "backlog_completed_dir",
         "rfcs_dir", "proposals_dir", "tmp_dir"}
COMPANY = {"readability", "security", "efficiency", "code quality"}
PRIORITIES = {"automation", "simplicity", "efficiency", "token usage", "code quality"}
DEFER = {"formal-hardening", "security-hardening", "prose-polish"}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL)


def read_policy(root):
    root = root.resolve()
    file = root / "ai-playbook.toml"
    if file.is_symlink():
        raise ValueError
    if not file.exists():
        return {}
    if not file.is_file() or file.stat().st_size > 16384:
        raise ValueError
    data = file.read_bytes()
    if data != git(root, "show", "HEAD:ai-playbook.toml"):
        raise ValueError
    policy = tomllib.loads(data.decode())
    for key, value in policy.items():
        if key in CHOICES:
            valid = isinstance(value, str) and value in CHOICES[key]
        elif key == "base_branch":
            valid = isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_./-]*", value)
            if valid:
                git(root, "check-ref-format", "refs/heads/" + value)
        elif key in PATHS:
            valid = isinstance(value, str) and re.fullmatch(r"docs/(?:[A-Za-z0-9_][-A-Za-z0-9_.]*/)+", value)
            if valid:
                directory = root
                for part in Path(value).parts:
                    directory /= part
                    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
                        raise ValueError
                valid = value == "docs/tmp/" if key == "tmp_dir" else not value.casefold().startswith("docs/tmp/")
        elif key in {"priority_order", "deferred_classes"}:
            allowed = (COMPANY if policy.get("project_type") == "company" else PRIORITIES) if key == "priority_order" else DEFER
            valid = (isinstance(value, list) and all(isinstance(v, str) and v in allowed for v in value)
                     and len(set(value)) == len(value))
        else:
            valid = False
        if not valid:
            raise ValueError
    if "artifact_visibility" in policy and policy.get("project_type") != "pet":
        raise ValueError
    if "priority_order" in policy or "deferred_classes" in policy:
        expected = COMPANY if policy.get("project_type") == "company" else PRIORITIES
        if "project_type" not in policy or set(policy.get("priority_order", [])) != expected or "deferred_classes" not in policy:
            raise ValueError
    return policy


if __name__ == "__main__":
    try:
        print(json.dumps(read_policy(Path.cwd())))
    except (OSError, ValueError, subprocess.CalledProcessError):
        sys.exit("Cannot reuse project policy. Check committed file, allowed choices and directories.")
