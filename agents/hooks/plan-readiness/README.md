# plan-readiness host gate

Desired host-level enforcement around the readiness check
`scripts/plan_readiness.py`: block the agent's FINAL response in a session whose
deliverable is a plan file, when that plan has no `### Task N` heading, fails the
cause-gate rule (when it is in Gate scope), or its latest plain-markdown review
round does not say `ready=yes`.

## What the gate would do

Before the final response is delivered, run the validator with the project git
root as cwd, resolving the script via env-var override with two fallbacks
(repo-local copy if present, then the deployed runtime copy):

```bash
GATE_TOP="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
PLAN_READINESS_VALIDATOR="${PLAN_READINESS_VALIDATOR:-}"
if [ -z "$PLAN_READINESS_VALIDATOR" ] && [ -f "$GATE_TOP/scripts/plan_readiness.py" ]; then
  PLAN_READINESS_VALIDATOR="$GATE_TOP/scripts/plan_readiness.py"
fi
PLAN_READINESS_VALIDATOR="${PLAN_READINESS_VALIDATOR:-$HOME/.ai-playbook/scripts/plan_readiness.py}"
python3 "$PLAN_READINESS_VALIDATOR" <plan-path>
```

Exit 0 releases the response; a non-zero exit (with its first-failed-condition
reason) blocks it, so an unreviewed or post-review-edited plan cannot be
presented as ready for execution. This mirrors what the `skill-gate` adapters do
for gated writes, but at the session-finalization boundary instead of the
tool-call boundary. Where the runtime copy of the validator resolves is
governed by the deployment note below.

**Deployment note:** the validator's canonical copy lives at
`scripts/plan_readiness.py` in the skills repository; the command above resolves
the runtime copy at `~/.ai-playbook/scripts/plan_readiness.py` (overridable via
`PLAN_READINESS_VALIDATOR`). The runtime copy is deployed as a symlink to the
canonical repo file (decision recorded in
`docs/history/backlog/completed/2026-09-04-deploy-plan-readiness-runtime-copy.md`);
if that symlink is removed, the command resolves to a path that does not exist
and fails loudly rather than silently passing.

## Current host limitation (documented, not hidden)

Codex `Stop` and `SubagentStop` hooks can return a blocking decision. Their
blocking response is supported for continuation and worker lifecycle policy;
it does not make `Interrupt` a blocking event. `Interrupt` is a best-effort
snapshot point, and `SessionEnd` has no blocking response. This plan-readiness
adapter remains unwired here, so its registry row continues to describe the
plan-readiness capability rather than execute-plan lifecycle hooks.

This is also a payload rule: whether a host event can enforce the policy is
governed by the hook capability boundary stated once in
`agents/skills/execute-plan/runtime-contract.md`; read that file for the
normative rule. Keep that protocol translation in a thin per-runtime adapter.
The agent-neutral validator and the runtime profile registry remain the sources
of truth; the capability probe reports missing adapter, missing registration,
unsupported event, and degraded fallback separately and fails closed for
malformed adapter data.

The lifecycle hook capability is distinct from plan-readiness wiring.

## Compensating enforcement until a host event exists

Until an adapter is wired for a host, enforcement is carried by the skill-layer
gates, both fail-closed:

- **Execution gate** (`execute-plan` Step 0.5, "Plan readiness gate"): runs
  the readiness check before any task implementation; a non-zero exit is a
  hard stop with the first failed readiness condition.
- **Finalization gate** (`done` skill): runs the same validator before
  finalizing a plan-creation session and refuses to finalize on failure, except
  when the user explicitly chooses to stop without finalization and that choice
  is recorded in the session log.

The validator itself is the single source of readiness truth; both gates call
it rather than re-implementing its conditions.

## Verdict representation

The check reads the latest round file
`*-plan-review-<slug>[-p<8-lowercase-hex>]-r<N>.md` under
`{reviews_dir}`. The LAST `ready=yes` or `ready=no` token in the file decides.
A review record is a plain markdown file; there is no sidecar, digest, or seal.

## Wiring recipe (add when a host event ships)

When a host gains a blocking final-response (stop-equivalent) event:

1. Author an adapter under `agents/hooks/plan-readiness/` per agent (modeled
   on the `agents/hooks/skill-gate/` adapters; follow every adapter invariant
   documented in `agents/hooks/skill-gate/README.md` rather than restating them
   here): derive the plan path for the session's deliverable, run the readiness
   validator with the env-override resolution shown above, with a host-level
   hook timeout of at least 10 seconds, and translate the non-zero exit into
   the host's block contract.
2. Symlink the adapter into the host's hooks directory (as the skill-gate
   install block does) and register it under the new event in the host config,
   preserving every existing wired hook.
3. Flip that agent's `plan-readiness` row in the `PROBE_MATRIX` of
   `scripts/hooks_probe.py` from UNSUPPORTED to the wired expectation
   (FULL or DEGRADED), and update the `frozen_agents_listed` cell
   count if rows change. Detecting a wired-but-unflipped adapter is
   process discipline, not a probe property: the probe cannot see a working
   adapter whose row was never flipped, so the row flip is a mandatory part
   of the wiring recipe, not an optional cleanup.
4. Re-run `python3 scripts/hooks_probe.py --selftest` and `--all`; the row must
   reflect the wired tier, and the probe must still never PASS while unwired.

## Capability probe (steady state)

`python3 scripts/hooks_probe.py --all` reports one `plan-readiness` row per
agent, in the probe's `Agent | Hook | Status | Expected | Detail` columns.
Until an adapter is implemented for a host, every row is honest steady state
UNSUPPORTED: the limitation recorded, not hidden. Run
`python3 scripts/hooks_probe.py --all` for the live table; one illustrative
row:

| Agent | Hook | Status | Expected | Detail |
|-------|------|--------|----------|--------|
| Claude | plan-readiness | UNSUPPORTED | UNSUPPORTED | no adapter implemented (unwired by scope) |

Invariant: while a `plan-readiness` row reads UNSUPPORTED, no adapter for that
agent may exist on disk (an UNSUPPORTED row asserts "unwired by scope";
wiring an adapter without flipping the row breaks that assertion; see the
wiring recipe step 3).

The probe never PASSes for a `plan-readiness` cell while the capability is
unwired: an UNSUPPORTED expected tier
resolves before any adapter or config check, and no tier below UNSUPPORTED is
reported while the capability is unwired.

No adapter ships today; there is nothing to install. Enforcement lives in the
`execute-plan` and `done` skill gates until the wiring recipe above applies.
