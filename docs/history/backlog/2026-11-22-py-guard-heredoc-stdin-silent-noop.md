# Backlog: py_guard.sh drops heredoc stdin, so `python3 -` under the guard runs an empty script and exits 0

- **Filed:** 2026-11-22, 24h session-pattern harvest (window 2026-11-21T02:00Z - 2026-11-22T02:00Z)
- **Status:** open
- **Workflow:** backlog
- **Priority:** high
- **Class:** fix-class
- **Origin class:** witnessed recurrence (five silent no-ops in one window; the wrapper's own docstring advertises heredoc support)
- **Skill/step:** `scripts/py_guard.sh` (guard-bearing path, plan route per the Ad-hoc backlog arm eligibility test)

Cluster: docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md

## Observed versus expected

Observed: `py_guard.sh python3 - <<'PY' ... PY` produces no output, exits 0, and changes nothing - the wrapper does not forward stdin, so the wrapped interpreter reads an empty script and succeeds. Five sessions hit it in one window (the diagnostics investigation that captured the behavior to a memory record at ~08:5x; a scheduler turn at 11:03 that flagged it in-session as "worth remembering"; an authoring run at 11:08 whose staged freeze edit was silently dropped by it and surfaced only when a downstream checker failed on unmodified bytes; another authoring run at 12:32; a night walk at ~01:10 that retried via a `-c` form). The memory record landed mid-window and did not prevent the later hits: sibling carriers do not consult cross-runtime memory. Expected: the guard either forwards stdin to the wrapped interpreter (preserving the documented heredoc contract) or refuses loudly when invoked in a stdin-script form it cannot forward, naming the script-file recipe in the refusal.

## Mechanism

The wrapper rewrites the interpreter invocation and pipes nothing through, so fd 0 of the child is empty (or the heredoc is consumed by the wrapper's own shell layer); rc 0 with no output looks like success, and the silent class is the worst failure shape a guard can have - the guard's whole purpose is to make agent-run Python observable and bounded.

## Expected

`py_guard.sh python3 -` with redirected stdin either executes the stdin script under the guard (stdout, stderr, RSS bound, and incident recording all as with a script file) or fails with a non-zero exit and a one-line remedy ("write the script to a file and pass its path"). The docstring stops over-promising whichever way the fix lands.

## Suggested correction

Fix in the wrapper: forward the caller's stdin to the wrapped process (the guard measures the child process group either way), or add an explicit stdin-script detection that refuses with the recipe. If the refusal arm lands, its admission fields: concrete incident - this row's five witnesses (durable home: this row plus the mid-window feedback memory record); expected catch - every stdin-script invocation, currently a silent corruption so any catch is true; false-positive cost - none expected (fires only when stdin is redirected at a `-` script target); review date 2027-05-22. The forwarding arm needs no admission wording (behavior fix, not a gate). Tests for the chosen shape land with the change under the guard itself.

## Evidence

- Wrapper docstring line 9: "wrapper for agent-initiated Python: suites, single scripts, and heredocs."
- No stdin-forwarding construct in the wrapper (no fd-0 redirection on the wrapped invocation).
- Witness timeline and the memory record's capture: the diagnostics session's feedback record (origin session in the memory store, filed ~08:5x 2026-11-21) documents the empty-script exit-0 shape and the script-file remedy that worked first try.

## Rejected alternatives

- Documentation-only fix (README warning, memory record): rejected by direct witness - the knowledge existed mid-window and the hits continued at 11:03/11:08/12:32/01:10 (evidence basis: this row's Observed section).
- Require script files always, drop heredoc support: rejected - heredocs are the documented contract and the dominant invocation shape for quick probes; breaking it moves the failure, not fixes it (evidence basis: the wrapper docstring; the AGENTS.md guard rule's invocation examples).
- Drop the guard for stdin scripts (run them unguarded): rejected - the guard is the control the memory-guard incident landed; exempting a shape reopens the incident class (evidence basis: `docs/history/backlog/completed/2026-11-21-agent-runaway-python-memory-guard.md`).
