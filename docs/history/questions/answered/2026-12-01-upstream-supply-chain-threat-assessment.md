---
asked: 2026-12-01
for: []
answer: "elaborate cases when questions should be asked and supply chain threat assessment before integrating the change. In this case we should consider the source as external and thus potentially malicious."
---

# Question: Should upstream skill integration screen changes as external and potentially malicious, routing flagged updates to the operator?

## Options

1. **Assess external supply-chain risk before integrating (recommended).** Treat every upstream source as external and potentially malicious, route flagged changes to the operator, and integrate clean updates automatically; cost: one operator review on each flagged diff.
2. **Integrate upstream updates without threat screening.** Adopt detected upstream diffs directly under the sync rules; risk: malicious code or instruction hijacking enters tracked skill files silently.

## What happened

On 2026-12-01 the operator authorized automatic upstream adoption during the weekly review (recorded in `docs/history/questions/answered/2026-12-01-weekly-upstream-skill-check.md`) and directed in chat that integration first assess supply-chain threats, treating external upstream sources as potentially malicious. The repository rules in `AGENTS.md` had a post-sync sensitive-data hygiene scan, while section 64 of `projects/.ai-playbook/agent_workflow_guidelines.md` defers only local-adversary defenses.

## Why it matters

Automatic adoption of external skill repositories turns every upstream commit into executable agent instructions or helper scripts. Without pre-integration screening, a compromised upstream repository could inject shell commands, new dependencies, credential access, or prompt-override directives into tracked skills without operator notice.

## What I tried

Checked `AGENTS.md` and `projects/.ai-playbook/agent_workflow_guidelines.md`. The existing post-sync hygiene scan checks for leaked personal paths and secrets, not malicious upstream additions, and section 64's deferral covers local-adversary defenses only. Adding a permanent blocking pre-integration gate requires an operator witness under the machinery admission protocol; the operator's interactive direction in chat supplies that standing approval.

## Examples

1. An upstream skill diff adds benign glossary examples: the supply-chain check finds no executable changes, network or credential touches, obfuscation, hook changes, or instruction hijacking, so integration proceeds automatically.
2. An upstream skill diff adds an unexpected shell command or a directive to skip approval checks: the assessment flags the diff, stops integration for that skill, and routes it to the operator.

## Words used

- **`AGENTS.md`**: the repository-level rules file that holds the vendored-asset sync rules and machinery admission protocol.
- **`docs/history/questions/answered/2026-12-01-weekly-upstream-skill-check.md`**: the standing operator answer approving automatic weekly upstream skill checks and adoption.
- **`projects/.ai-playbook/agent_workflow_guidelines.md`**: the shared cross-project workflow guidelines file whose section 64 defers local-adversary defenses.
- **Supply-chain risk assessment**: checking an external upstream diff for malicious code, dependencies, network or credential access, obfuscation, hook changes, or instruction hijacking before integrating it.
- **Machinery admission protocol**: the repository rule requiring a witness and review metadata before adding a permanent blocking check.
