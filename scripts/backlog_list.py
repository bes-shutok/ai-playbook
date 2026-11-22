#!/usr/bin/env python3
"""List docs/history/backlog/*.md items with worth, where, and STALE flags.

Item front matter keys: worth (yes|later|no), reason, where (path[:line] or
unknown), added, optional plan; new items also carry seen and level. A `where` anchor is stale when it is
`unknown`, the path is missing, or `path:line` has line > file length.
Stale items are reported as stale, not as work.
"""
import sys
from pathlib import Path


def front_matter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    meta = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, val = line.partition(":")
        if sep:
            meta[key.strip()] = val.strip()
    return meta


def stale_reason(where, repo):
    if not where or where == "unknown":
        return "unknown anchor"
    path, _, line = where.partition(":")
    target = repo / path
    if not target.is_file():
        return "path missing"
    if line.isdigit():
        count = len(target.read_text(errors="replace").splitlines())
        if int(line) > count:
            return f"line {line} > {count}"
    return None


def main(argv):
    repo = Path(argv[1] if len(argv) > 1 else ".").resolve()
    work, stale = [], []
    for item in sorted((repo / "docs/history/backlog").glob("*.md")):
        meta = front_matter(item.read_text(errors="replace"))
        why = stale_reason(meta.get("where", ""), repo)
        row = (item.name, meta.get("worth", "?"), meta.get("where", "?"))
        (stale if why else work).append(row + (why,))
    for name, worth, where, _ in work:
        print(f"{worth:6} {where}  {name}")
    for name, worth, where, why in stale:
        print(f"STALE  {worth:6} {where}  {name}  ({why})")
    print(f"summary: {len(work)} work, {len(stale)} stale")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
