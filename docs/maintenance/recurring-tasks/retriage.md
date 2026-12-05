```toml
id = "deferred-retriage"
cadence_days = 30
kind = "audit"
state_file = ".ai-playbook/friction-audit/retriage-state.json"
```

# Recurring task: backlog re-check

You are running the `recurring task deferred-retriage lane` in the repository at <REPO_ROOT> (the resolved repository root; this body runs verbatim in a fresh session with only that root). The registry consult in the maintenance skill owns this task's due-read and dispatch; this file is the procedure of record.

Run `scripts/py_guard.sh python3 scripts/backlog_list.py` and re-check the item files under `docs/history/backlog/` whose `worth` is `later` or whose `where` anchor is reported stale. For each one:

- `later`: test the unknown named in `reason`. When the unknown is settled, change `worth` to `yes` or `no` and update `reason`.
- `no`, and any item whose problem no longer exists in the repository: delete the file.
- stale `where`: re-point `where` to the new location of the code, or delete the item when the code is gone.

Close each item by deleting its file; there is no `Status:` line and no move to another folder. Commit the changes on the run's own branch and land them with the normal landing. Record the counts (deleted, re-pointed, changed to `yes`, kept) in `decision_reason`, and write `next_due` (completion time plus `cadence_days`) to the state file.
