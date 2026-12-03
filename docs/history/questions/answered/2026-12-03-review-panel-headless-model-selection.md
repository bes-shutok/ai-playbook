---
asked: 2026-12-03
for:
  - docs/history/plans/completed/2026-12-03-review-panel-dispatch-primitive-diagnosis.md
answer: "definitely set, let's always use by default GLM-5.3 Flash with High effort. Do it yourself, and set the lite to GLM-5.3-Flash$low. Applied 2026-12-04: config.json model.main = account:zai-individual-coding-plan/GLM-5.3-Flash$high and model.lite = account:zai-individual-coding-plan/GLM-5.3-Flash$low (operator-directed agent edit, edits kept). Verified 2026-12-04: no working standalone headless launch exists on this runtime. Five bounded probes exited 1 with the session-start model-selection error. The probes were zcode --prompt with the config default set in three id forms. A temp copy of the v2 personal provider config gained defaultModelSelection and still failed. zcode --resume of a completed session with a persisted model selection still failed. The desktop surface flag still failed. zcode login is blocked because the OS credential store is unavailable in the agent context. Root cause from the app bundle: the desktop host alone injects the model adapter (hasInjectedModelAdapter false in every standalone startup) and mints the entitled account providers. The standalone CLI resolves no model from any operator-owned configuration. Operative consequence: review lenses keep running in-session on this runtime per the review-plan runtime-conditional sentence until the app ships a headless model flag or a CLI-usable entitlement. The recorded model defaults govern host-side sessions; this session itself runs GLM-5.3-Flash at High effort."
---

# Question: Should you set a headless default model for review workers or keep running review lenses in-session?

## Options

Recommended: Set the model key for headless runs in your own coding tool configuration file and verify one launch.
Why: Restoring headless launches brings back independent worker reviews without adding any new harness checks or scripts.

1. **Set the model key in your coding tool configuration file**. Update that key so headless prompts select a working default model. The key already holds a value, so confirm the new choice with the launch test. Then record the working launch command in your answer. Cost: one manual edit in your personal configuration file and one launch test.
2. **Keep running review lenses in the main session on this runtime**. Leave your configuration unchanged and treat in-session reviews as the primary path here. Risk: plan reviews stay degraded to one reviewer instead of independent parallel workers.

## What happened

On 2026-12-03, plan review `r1` for the answer-recording placement plan tried launching two headless review workers.
Both launches failed at session start with exit code 1 and `Error: Select a model before sending a message`.
A trivial-prompt retry failed the same way, producing three failed attempts and zero worker coverage.
Both lenses then ran in-session as degraded single-reviewer coverage, recorded in `docs/history/backlog/2026-12-03-review-panel-subagent-dispatch-primitive-failure.md`.

On 2026-12-03, Task 1 of `docs/history/plans/2026-12-03-review-panel-dispatch-primitive-diagnosis.md` probed the headless command again.
Two bounded `zcode --prompt` launches at 23:13:05Z and 23:13:11Z exited 1 with `Error: Select a model before sending a message`.
The full `zcode --help` text documents no model-selection flag and no environment variable override for headless launches.
The only model command in help is the interactive `/model [id]` slash command.
Your operator-owned configuration file `~/.zcode/cli/config.json` carries the keys `hooks`, `model`, `plugins`, and `provider`.
Agents never edit `~/.zcode/cli/config.json`, so an agent cannot repair headless model selection there.
Until a working launch exists, `agents/skills/review-plan/SKILL.md` (line 53) makes in-session lenses the deliberate primary path.

## Why it matters

Without a working headless launch, every plan review on this runtime loses independent parallel worker checks.
Leaving the broken launch as the default wastes two failed attempts and retries on every review round.
Only you can decide whether to adjust `~/.zcode/cli/config.json` or accept in-session reviews here.

## What I tried

I ran the `root-cause` cause pass and executed the bounded Task 1 probe on 2026-12-03.
Symptom: headless worker launches fail at session start before any review work starts.
Mechanism: `zcode --prompt` rejects requests without a resolved session model, and no flag or environment override sets one.
Cause: headless model selection depends on operator-owned configuration in `~/.zcode/cli/config.json` that agents cannot edit.
The two trivial-prompt `zcode --prompt` attempts both exited 1 at session start with the same model-selection error.
Reading all 66 lines of `zcode --help` confirmed no headless model flag or environment variable exists.
Inspecting `~/.zcode/cli/config.json` keys showed `hooks`, `model`, `plugins`, and `provider`, confirming the operator owns that file.
That file's `model` key already holds a value, yet both launches still failed at session start.
No agent-suppliable invocation passed the lean test, so Task 2 added one runtime-conditional sentence and filed this question.

## Examples

- Option 1 before: `zcode --prompt` exits 1 asking to select a model, so panels run lenses in-session.
- Option 1 after: You configure the `model` key in `~/.zcode/cli/config.json` so `zcode --prompt` succeeds, then record that invocation.
- Option 2 before: `agents/skills/review-plan/SKILL.md` runs lenses in-session while records carry degraded coverage.
- Option 2 after: Your configuration stays untouched, and panels keep running lenses in-session as the accepted path on this runtime.

## Words used

- `/model [id]`: interactive slash command in `zcode` that shows or switches the session model inside the terminal interface.
- `Error: Select a model before sending a message`: exact session-start error line returned by `zcode --prompt` on exit 1.
- `agents/skills/review-plan/SKILL.md`: skill file that defines the plan review steps, including Step 2 worker launch rules.
- `docs/history/backlog/2026-12-03-review-panel-subagent-dispatch-primitive-failure.md`: origin backlog row recording the failed worker launches and degraded coverage.
- `docs/history/plans/2026-12-03-review-panel-dispatch-primitive-diagnosis.md`: implementation plan covering the Task 1 probe and Task 2 skill update.
- `hooks`: top-level key in `~/.zcode/cli/config.json` holding registered automation hooks.
- `model`: top-level key in `~/.zcode/cli/config.json` storing model selection settings for the coding tool.
- `plugins`: top-level key in `~/.zcode/cli/config.json` listing installed coding tool plugins.
- `provider`: top-level key in `~/.zcode/cli/config.json` holding provider configuration entries.
- `r1`: first plan review round where both headless worker launches failed.
- `root-cause`: skill defining the cause pass and operator question standard (`agents/skills/root-cause/SKILL.md`).
- `zcode --help`: command printing the coding tool options and slash commands (66 lines).
- `zcode --prompt`: headless single-prompt launch command used to dispatch review workers.
- `~/.zcode/cli/config.json`: operator-owned configuration file for the local coding tool; agents never modify it.
