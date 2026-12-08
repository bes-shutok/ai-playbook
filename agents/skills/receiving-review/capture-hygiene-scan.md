# Backlog Capture Hygiene Scan

Load this module from `agents/skills/receiving-review/SKILL.md` (`Backlog capture for valid findings not fixed in scope`) for every capture destination that is not a confirmed private owning repository.
This covers public, shared, foreign-origin, absent, unrecognized, malformed, and unresolved destination visibility.
Destination-visibility resolution and the private owning-repository skip verdict stay in `agents/skills/receiving-review/SKILL.md`.

## Five-step scan procedure

1. From the repo root, run the scanner in explicit-paths mode over the draft file: `bash scripts/scan-public-hygiene.sh --files <draft-path>`. Outside the skills repository, run `~/.ai-playbook/scripts/scan-public-hygiene.sh --files <draft-path>`.
2. Read the exit code and the final `OUTCOME:` line together per `scripts/OUTCOME_CONTRACT.md` (four-outcome contract).
   - **Findings verdict (exit 1, `OUTCOME: fail`):** stop the capture, fix the draft in place, and rerun until the scan passes. Never widen or fork the deny-patterns file to make a draft pass.
   - **Tool error (exit 3, `OUTCOME: tool_error`) or missing `OUTCOME:` line**. Examples include a missing patterns file, an unreadable draft path, or an invalid regex in the shared patterns file. This is never a draft finding. Record failed-resolution evidence in the item's source reference and stop. Never edit the draft to bypass a scan that could not run.
   - The scanner's two built-in patterns and the shared deny-patterns file stay the only rule sources.
3. On a clean pass, record the passing verdict in the item's source reference (for example `capture hygiene: scan-public-hygiene --files pass`).
4. A missing or erroring scanner produces no passing verdict. Record failed-resolution evidence in the item's source reference, then run the `bootstrap-ai-playbook` recovery pass. If the scanner still cannot be resolved, stop for user direction. Record the evidence; never guess and never mark the item captured.
5. A passing verdict is scan evidence only. It proves the draft clears the scanner's deny patterns, not that the item belongs here or is safe to publish. Before recording a foreign-origin item in a shared or public repository, apply the Backlog-capture ownership resolution in `agents/skills/receiving-review/SKILL.md`. Scrub project-specific identifiers the scanner does not own: ticket prefixes, organization names, service names, module names, internal document or RFC titles, and project-specific paths. Replace each with neutral phrasing. Turn a ticket prefix into the project tracker, a service name into the owning service, and a module path into the owning repository's module. If scrubbing destroys actionable context, record the item in its owning repository instead. Keep only a sanitized, independently reusable process lesson here. This suitability review is capture-workflow policy and never widens or forks the scanner's deny patterns (step 2).
