#!/usr/bin/env bash
# Cursor lessons-recall adapter (best-effort sessionStart one-shot).
#
# LIMITATION (documented in README): Cursor cannot silently inject context on
# every prompt the way Claude UserPromptSubmit does. Cursor fires a sessionStart
# hook ONCE per session, so this adapter emits a COMPACT FAMILY INDEX built
# directly from the corpora at session start, rather than per-prompt recall:
# the project-corpus arm reads through lessons_corpus.read_index (after the
# shard flip, the slim index file is the sole read source; before the flip, the
# loader falls back to the single-file corpus), while the user-corpus arm keeps
# its existing lessons_corpus.iter_lessons read. Both arms route family keys
# through lessons_corpus and pick the lowest-numbered lesson per present family
# as a recall menu the agent can inspect later.
#
# Prompt extraction: Cursor's sessionStart payload may carry a `.prompt` or be
# empty; this adapter does NOT depend on it (it builds the index regardless).
#
# Session model (r10-B1): SID is derived VERBATIM as
#   SID="$(python3 ~/.ai-playbook/scripts/session_channel.py)"
# (shared helper contract, owned by agents/hooks/lessons-recall/README.md,
# "Session channel precedence").
#
# Bridge dependency (v2, optional): per-tab session isolation requires
# cursor-session-bridge.sh registered FIRST in the sessionStart array so
# Cursor exports .session_id into CURSOR_SESSION_ID for later
# hooks in the same composer tab. Only when every supported source is unset or
# empty (Cursor without the bridge) does the helper print empty -> this adapter
# OMITS `--session-id` -> core keys `no-session` + FULL window (v1 steady
# state, unchanged). With the bridge, each tab gets a distinct session hash for
# dedup state and skill-gate markers.
#
# The session args are passed to the index-builder only for path-key
# consistency of the per-(project,session) state file used by the core's dedup
# on later calls; this one-shot itself emits the index without consulting
# dedup state (the index is a menu, not a de-duplicated reminder).
#
# Exit 0 ALWAYS.
set -u

CORE_DIR="$HOME/.ai-playbook/scripts"

# Derive the session id VERBATIM via the shared helper subprocess.
SID="$(python3 "$CORE_DIR/session_channel.py")"

# Build the compact family index:
# - User-corpus arm: keeps its existing lessons_corpus.iter_lessons read,
#   routing tags via lessons_corpus.lesson_family_keys (single source of truth).
# - Project-corpus arm: reads through lessons_corpus.read_index (on sharded
#   corpora the slim index file is the read source and entry.families comes
#   from shard_family_key; on legacy single-file corpora read_index falls back
#   to iter_lessons + lesson_family_keys). LessonsCorpusNotFoundError is benign
#   cold-start absence; any other LessonsCorpusError is corruption and logs
#   keying=error to hooks.log without blocking sessionStart.
# The project corpus RELATIVE path is imported from the lessons_recall core
# (PROJECT_CORPUS_REL) so the path constant has ONE home (Family D).
#
# stderr is discarded; never fail.
index="$(python3 -c '
import os, sys
from datetime import datetime, timezone
from pathlib import Path
# Resolve the REPO scripts dir via the symlinked core (the cores siblings
# facts_paths/lessons_corpus are NOT symlinked into ~/.ai-playbook/scripts/;
# only session_channel.py and lessons_recall.py are). The resolved parent of
# the lessons_recall.py symlink IS the repo scripts dir where the siblings
# live.
core_link = Path(os.path.expanduser("~/.ai-playbook/scripts/lessons_recall.py"))
scripts_dir = str(core_link.resolve().parent)
sys.path.insert(0, scripts_dir)
import facts_paths
import lessons_corpus
import lessons_recall

seen = {}  # family -> (number, title)

# 1. User-corpus arm: existing iter_lessons read.
user_corpus = facts_paths.user_corpus_path(Path.cwd())
if user_corpus is not None:
    try:
        text = user_corpus.read_text(encoding="utf-8")
    except OSError:
        text = ""
    for L in lessons_corpus.iter_lessons(text):
        for key in lessons_corpus.lesson_family_keys(L):
            fam = key.upper()
            if fam in lessons_corpus.VALID_FAMILIES:
                if fam not in seen or L.number < seen[fam][0]:
                    seen[fam] = (L.number, L.title)

# 2. Project-corpus arm: read through the loader (index-only after sharding,
#    legacy single-file fallback before sharding).
project_corpus = Path.cwd() / lessons_recall.PROJECT_CORPUS_REL
try:
    entries = lessons_corpus.read_index(project_corpus)
except lessons_corpus.LessonsCorpusNotFoundError:
    entries = {}
except OSError as exc:
    # An unreadable corpus file must not discard the healthy user-corpus
    # family menu (same robustness arm the user-corpus read keeps).
    facts_paths._append_hooks_log_line({
        "ts": datetime.now(timezone.utc).isoformat(),
        "keying": "error",
        "source": "cursor",
        "error": repr(exc),
    })
    entries = {}
except lessons_corpus.LessonsCorpusError as exc:
    facts_paths._append_hooks_log_line({
        "ts": datetime.now(timezone.utc).isoformat(),
        "keying": "error",
        "source": "cursor",
        "error": repr(exc),
    })
    entries = {}

for entry in entries.values():
    for key in entry.families:
        fam = key.upper()
        if fam in lessons_corpus.VALID_FAMILIES:
            if fam not in seen or entry.number < seen[fam][0]:
                seen[fam] = (entry.number, entry.title)

# Emit one line per family, sorted by family letter.
lines = []
for fam in sorted(seen):
    n, title = seen[fam]
    lines.append(f"Family {fam}: #{n} {title}")
sys.stdout.write("\n".join(lines))
' 2>/dev/null || true)"

if [ -n "$index" ]; then
    # Cursor envelope shape mirrors the flat additionalContext form. The index
    # is injected as the additionalContext value via json.dumps dict
    # construction.
    printf '%s' "$index" | python3 -c 'import json,sys
idx = sys.stdin.read()
if idx.strip():
    sys.stdout.write(json.dumps({"additionalContext": idx}))
'
fi
exit 0
