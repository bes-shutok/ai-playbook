"""Optional per-project context and completed-change delivery.

The installer writes {"handler":"~/.ai-playbook/example/handler.py"} to
.ai-playbook/extension.json after excluding it in the primary checkout.
Pin the file's SHA-256 hex digest in git config --local playbook.extensionDigest.
Keep the trusted handler in a private local directory outside repositories.
It receives a JSON object on stdin with event, owner and revision. Reports also
have a topic and relative refs. The handler validates approved references before
reading anything and deduplicates by project, revision and topic. Only context
may return guidance on stdout. Remove the local pin to disable the extension.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

CONFIG = ".ai-playbook/extension.json"


def git(root, *args):
    return subprocess.check_output(
        ["git", "-C", root, *args], text=True, stderr=subprocess.DEVNULL, timeout=5,
    ).removesuffix("\n")


def resolve_handler(root, owner):
    config = owner / CONFIG
    if not config.is_file() or config.resolve() != config:
        return None
    if root != owner:
        admin = Path(git(root, "rev-parse", "--absolute-git-dir")).resolve()
        if admin.parent != owner / ".git/worktrees" or os.path.lexists(root / CONFIG):
            return None
        backlink = (admin / "gitdir").read_text().rstrip("\n")
        if (admin / backlink).resolve() != root / ".git":
            return None
    if git(owner, "check-ignore", "--", CONFIG) != CONFIG:
        return None
    for checkout in {root, owner}:
        if git(checkout, "ls-files", "--", CONFIG) or git(checkout, "ls-tree", "HEAD", "--", CONFIG):
            return None
    pin = git(owner, "config", "--local", "--no-includes", "--get-all", "playbook.extensionDigest")
    data = config.read_bytes()
    if hashlib.sha256(data).hexdigest() != pin:
        return None
    pairs = json.loads(data, object_pairs_hook=tuple)
    if not isinstance(pairs, tuple) or len(pairs) != 1:
        return None
    key, name = pairs[0]
    if key != "handler" or not isinstance(name, str) or not name.startswith("~/.ai-playbook/"):
        return None
    handler = Path(name).expanduser()
    if handler.suffix != ".py" or not handler.is_file() or handler.resolve() != handler:
        return None
    if any((parent / ".git").exists() for parent in handler.parents):
        return None
    return handler


def main(args):
    if any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE")):
        return
    root = Path(git(".", "rev-parse", "--show-toplevel")).resolve()
    common = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")).resolve()
    if common.name != ".git":
        return
    owner = common.parent
    handler = resolve_handler(root, owner)
    if not handler:
        return
    event = dict(owner=str(owner), revision=git(root, "rev-parse", "HEAD"))
    if args == ["context"]:
        event.update(event="context")
    elif len(args) >= 3 and args[0] == "report" and re.fullmatch("[a-z][a-z0-9-]{0,62}", args[1]):
        if any(not re.fullmatch(r"[a-zA-Z0-9_./-]+", ref) or Path(ref).is_absolute()
               or ".." in Path(ref).parts for ref in args[2:]):
            return
        event.update(event="report", topic=args[1], refs=args[2:])
    else:
        return
    response = subprocess.run(
        [sys.executable, "-I", handler], cwd=handler.parent, input=json.dumps(event),
        text=True, capture_output=True, check=True, timeout=30,
    )
    if event["event"] == "context":
        sys.stdout.write(response.stdout)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        # Optional integration. Never echo paths, config, or handler diagnostics.
        pass
