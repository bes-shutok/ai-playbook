---
worth: yes
reason: the verifier test suite exercises only explicit-path invocations, so a repo-anchor default-path resolution bug would reach production unwitnessed
where: scripts/test_scheduler_state_verify.py
added: 2026-11-24
seen: 0
level: mechanism
---
# Backlog: the scheduler-state verifier's default-path invocation has no witness

## Observed versus expected

Observed (2026-11-24, execute-plan Task 1 intermediate review, Step 1.2b):
`scripts/test_scheduler_state_verify.py`'s `run_verifier` helper always passes the
state path explicitly, and the plan battery's CLI gate also passes an explicit
path; no test exercises the no-argument default
(`.ai-playbook/scheduler-state.json` relative to the repo anchor, the Task 2
behavior). A repo-anchor resolution bug (cwd-relative instead of repo-root)
would pass every gate and first surface at the Task 3-wired post-write
invocation or the first live maintenance turn.

Amendment (2026-11-24, code-review r1 fold): the negative arm is now witnessed
by the committed no-arg test (`test_no_arg_from_non_repo_cwd_tool_error`: a
no-argument run from a non-repo cwd expects exit 3 naming the unresolved repo
anchor), so this row's open lead narrows to the success arm: the default
resolution resolving the repo anchor onto a fixture placed at a repo root
(the Suggested fix's positive case, still unwitnessed).

Expected: the suite witnesses the default-path invocation resolves to the repo
anchor, not the process cwd.

## Suggested fix

One test: run the verifier with no path argument from a non-root cwd against a
fixture placed at the repo anchor, expects exit consistent with the fixture
(resolution from the repo anchor, not cwd). Fits as a follow-up test after Task
2 lands the CLI; capture now so the lead survives execution.

## Why it keeps happening

Why chain: the default path is unwitnessed (symptom); every current invocation
form in the suite and the battery passes an explicit path, and hermeticity
discipline (cwd=tmp_path) makes the no-arg form awkward to witness inside the
same helper (mechanism); nothing pins the anchor semantics, so the resolution
choice stays unobserved until a live run depends on it (cause).

Source reference: Step 1.2b Task 1 review finding F3 (plan-related: no,
testability). Not fixed now because the default-path CLI behavior lands in Task
2 and the witness belongs with it; this row is the durable lead.
capture hygiene: scan not applicable (private owning repository).
