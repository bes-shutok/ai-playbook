# Codex selected subagent model guard

This Codex-specific hook enforces the user's selected subagent model from the
effective Codex configuration (`[agents].default_subagent_model`, normally
`~/.codex/config.toml`). That single value is the policy source. It does not
constrain the parent session's active model.

The guard has two checks:

1. On a worker launch, it requires a direct nonempty model in the
   current hook input and compares it with the selected subagent model.
   A launch is recognized by exact worker-creation tool identities: the
   lowercased tool name must equal one of `agent`, `spawn_agent`,
   `spawn-agent`, `subagent`. A tool whose name merely contains one of
   those fragments (for example `manage_agent_pool` or `send_to_agent`)
   is not a launch.
2. Missing or malformed policy, missing event model, and a mismatch fail
   closed before invocation. Transcript history and the parent's active model
   cannot authorize a worker launch. Lifecycle operations such as wait,
   inspect, send, and close are not worker creations and stay callable
   without a launch model field.

Decision table:

| Tool name | Launch? | Rule |
|---|---|---|
| `agent`, `spawn_agent`, `spawn-agent`, `subagent` (exact) | yes | requires a direct nonempty model equal to the selected policy |
| any other name, including names merely containing `agent`/`subagent` fragments | no | allowed without a model field |

The Codex user configuration should set:

```toml
[agents]
default_subagent_model = "<user-selected-model>"
```

The configuration is the policy source. The hook checks each explicit worker
launch request against it. The installed hook and this versioned source are
program copies; their bytes must match. The standalone, read-only alignment
probe checks the active registration, installed target, source-byte equality,
and selected model in the effective config. Execute-plan does not run this
probe; run it manually during setup and before a workflow that depends on
worker launches. Follow the active-run precautions in the
[execute-plan runtime contract](../../skills/execute-plan/runtime-contract.md)
before changing host policy files.

## Host wiring

Keep the hook source versioned here and make the Codex user hook path point to
this file. Register it for `UserPromptSubmit` and the catch-all `PreToolUse`
entry in `~/.codex/hooks.json`. The catch-all entry lets the guard inspect
worker-launch arguments before the launch is executed.

Set `REPO_ROOT` to the absolute path of this checkout. Run the read-only
alignment probe from a terminal outside a blocked Codex session, with the
current directory set to the working directory used by the registered hook
(the working directory of the Codex session the hook serves; for the default
config path and an absolute registered command the directory does not matter
and this requirement binds only relative inputs):

```bash
HOOK_CONFIG_LITERAL="${CODEX_CONFIG:-$HOME/.codex/config.toml}"
test -f "$HOOK_CONFIG_LITERAL" && test -r "$HOOK_CONFIG_LITERAL"
HOOK_CONFIG_ABS="$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve(strict=True))' "$HOOK_CONFIG_LITERAL")"

python3 "$REPO_ROOT/scripts/codex_model_guard_probe.py" \
  --registration "$HOME/.codex/hooks.json" \
  --source "$REPO_ROOT/agents/hooks/codex-model-guard/require-luna.py" \
  --config "$HOOK_CONFIG_ABS"
```

Run this probe after configuring the selected worker model and before any
workflow that requires worker launches. Run it from the hook's working
directory so relative registration and config paths resolve as they do for the
hook. Check the hook's effective config: use its nonempty `CODEX_CONFIG`
literally (the hook does not expand `~`), resolving a relative path from the
hook's working directory, or use `~/.codex/config.toml` when `CODEX_CONFIG` is
unset or empty. From that directory, confirm the literal config path is a
readable regular file before canonicalizing it. Set `HOOK_CONFIG_ABS` to its
canonical absolute path. Always pass `--config`; without it the probe resolves
a nonempty `CODEX_CONFIG` differently from the hook (it expands `~`). Run the probe with `--config "$HOOK_CONFIG_ABS"`,
then confirm the result reports the same canonical `config_path`, the expected
registered `hook_path`, and `status: ok`. The probe reports `hook_path` only
when all checks pass. On any failure, inspect `~/.codex/hooks.json` directly
and identify the active `PreToolUse` command whose matcher applies to `Agent`;
do not infer the registered target from a failed probe result. Check that the
literal registered target is a readable regular file from the hook's working
directory before canonicalizing it. If the hook's config path is unknown,
the path checks fail, or the probe does not return `ok`, do not start a
workflow that requires worker launches. The probe does not select a model or
change host configuration.

An `ok` result means the registration resolves to one installed guard, the
installed bytes match this source, and the selected config value is readable.
On `runtime-policy-unavailable`, use `failed_check`, `error`, and `recovery` in
the JSON result to identify the failed check. For `guard_alignment`, inspect
the active target named by `~/.codex/hooks.json` and refresh that installed
file from this versioned source:

```bash
INSTALLED_GUARD_LITERAL="<literal registered target confirmed in ~/.codex/hooks.json>"
test -f "$INSTALLED_GUARD_LITERAL" && test -r "$INSTALLED_GUARD_LITERAL"
INSTALLED_GUARD_PATH="$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve(strict=True))' "$INSTALLED_GUARD_LITERAL")"
cp "$REPO_ROOT/agents/hooks/codex-model-guard/require-luna.py" "$INSTALLED_GUARD_PATH"
python3 "$REPO_ROOT/scripts/codex_model_guard_probe.py" \
  --registration "$HOME/.codex/hooks.json" \
  --source "$REPO_ROOT/agents/hooks/codex-model-guard/require-luna.py" \
  --config "$HOOK_CONFIG_ABS"
```

Before copying, inspect the active registration and confirm the literal target
is the intended installed guard. Do not use `hook_path` from a failed probe;
failure results do not include it. After copying, re-derive and check the
effective config path, then run the probe from the hook's working directory
with absolute repository paths and verify
`hook_path`, `config_path`, and `status: ok` again.

For registration or config failures, correct the active hook registration or
`agents.default_subagent_model` in the effective config, then re-derive the
effective config path and rerun the probe from the hook's working directory.
Verify `hook_path`, `config_path`, and `status: ok` again.
The probe never writes host files. Do not edit the guard to bypass its check or
ask a blocked agent to repair its own hook. Before changing host hook or config
files, follow the active-run precautions in the execute-plan runtime contract.
Rerun the probe before the next run.

Run the hermetic worker-launch regression test with:

```bash
python3 scripts/test_codex_model_guard.py
```

This guard is intentionally Codex-specific. Other agents need their own
provider-native model policy if the same restriction is required there.
