---
worth: yes
reason: shared maintenance instructions and helpers contain ZCode-only database paths even though runtime adapters own those sources; other runtimes can inherit defaults they cannot use
where: agents/skills/maintenance/SKILL.md, agents/skills/maintenance/survey-arms.md, agents/skills/maintenance/scripts/friction_audit_quant.py, scripts/maintenance_fire_outcomes.py, scripts/tool_runtime_stats.py, scripts/execute_plan_runtime.py, docs/maintenance/recurring-tasks/weekly-measurement-rider.md
added: 2026-12-12
seen: 49
level: cause
---

# ZCode-only store locators remain in shared maintenance surfaces

## Observed versus expected

**Observed:** `agents/skills/maintenance/SKILL.md` gives `session_store_path` the ZCode path `$HOME/.zcode/cli/db/db.sqlite`. The shared weekly measurement task repeats that fallback. `agents/skills/maintenance/survey-arms.md` names `ZCODE_DATA_BASE_DIR` and `~/.zcode/v2/tasks-index.sqlite` for post-fire verification. The same paths also appear in `scripts/maintenance_fire_outcomes.py`, `scripts/tool_runtime_stats.py`, `scripts/execute_plan_runtime.py`, and `agents/skills/maintenance/scripts/friction_audit_quant.py`. The ZCode adapter owns explicit descriptions of these stores in `zcode-context-audit.md` and `zcode-primitive-verification.md`.

**Expected:** shared maintenance instructions name the data or capability they need. The active runtime adapter supplies its own locator and limit. ZCode-specific paths stay in the ZCode adapter.

**Session witness:** the operator identified the ZCode path as runtime-specific. The operator said this should apply to all such limits, not only the child-ledger count. The count is a shared retention rule. These database paths are runtime-specific source locators. This sets the investigation scope: audit shared maintenance text for runtime-only details. Keep verified runtime behavior with its adapter.

## Why it keeps happening

The cause check reports `seen: 49` for `agents/skills/maintenance/SKILL.md`. It reports `seen: 44` for `agents/skills/maintenance/survey-arms.md`. Both counts cover the 60-day window. T1 applies. Commit `aba0177cb` added the session-store facts default for the weekly rider. The post-fire verification plan added the task-index locator to the shared survey arm. It also recorded the ZCode source in the ZCode overlay. Both shared and runtime-specific descriptions still carry the paths.

| Branch | Evidence and check | Disproof | Result |
| --- | --- | --- | --- |
| The exact paths are needed in shared instructions as a cross-runtime default. | Both paths name ZCode environment variables or home-directory stores. The ZCode adapter has sections for the same stores. The child workflow has separate Codex and Claude adapters. | A second runtime using these exact stores as its supported source would support a shared default. The current adapters show no such shared source. | Not supported. |
| Runtime-specific detail leaked into shared text when a ZCode-only source was added to a shared maintenance step. | The weekly measurement row and post-fire survey arm name ZCode-only locators, while the ZCode adapter owns the source details. | A cross-runtime adapter contract already owning these locators would disprove this branch. No such contract was found in the cited surfaces. | Supported by the current file layout; the exact authoring cause remains inferred. |

**Self-made check:** yes. The repository's shared modules contain these concrete paths. The fix can move the locator details to runtime-owned modules and keep the shared workflow's data need runtime-neutral.

**Delete option:** remove the ZCode path literals from the shared modules and make their consumers resolve the active runtime's source. If no adapter supplies one, the existing unknown or no-op behavior must remain; do not guess another runtime's path.

## Proposed investigation

Survey the shared maintenance router and modules. Find runtime-specific paths, provider limits, missing capabilities, and numeric limits. For each match, verify whether it is a shared contract or one runtime's behavior. Move only verified runtime-specific details to that runtime's adapter. Leave the shared consumer with a runtime-neutral input or an explicit unsupported outcome.

The verified examples include shared documentation and implementation defaults for both stores. This item does not treat the child ledger's 20-row cap as runtime-specific. It applies to shared maintenance history, including in-session rows with no scheduled automation ID.

## Why not fixed now

The two examples have different consumers. The weekly rider reads session-store data; the survey arm reads task-index run rows and the retention horizon. Moving either locator needs a checked runtime input shape and a consumer scan across the supported adapters. A focused plan should inventory the other runtime-specific limits before changing the shared contract.
