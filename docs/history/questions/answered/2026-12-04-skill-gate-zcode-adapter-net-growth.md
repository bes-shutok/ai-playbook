---
asked: 2026-12-04
for: []
answer: "1"
---
# Question: Should we deploy the skill-write consent gate to the fifth agent host (ZCode, this desktop agent) as well?

## Words used

- **Skill-write consent gate (skill gate)**: it refuses a write to a plan file or the lessons corpus. It refuses when the owning skill was not invoked first.
- **Fifth agent host (this host)**: ZCode, the desktop agent this session runs on.
- **Adapter**: a small per-host script. It reads the host's hook payload, calls the shared core, and translates the decision into the host's own contract.
- **Shared core (`scripts/skill_gate.py`)**: the deciding script every adapter calls. It holds all refusal logic and is already approved machinery.
- **Consent marker**: a small file the owning skill refreshes before each gated write. The gate reads it as proof the skill ran.
- **Marker recipe**: the exact steps a skill runs to refresh the consent marker before a gated write.
- **Gated write**: a write to the plans tree or the project lessons corpus.
- **Plans tree**: the folder of implementation plans, `docs/history/plans/`.
- **Lessons corpus**: the project lessons file the learn skill writes.
- **Silent bypass**: a gated write that goes through with no reminder and no refusal.
- **Fail-loud**: a design that turns a miss into a visible error right away.
- **Honor-system**: a rule with no mechanism behind it. Only the runner's discipline keeps it.
- **Doctor**: a self-check command in the shared core. It verifies the adapter install surface.
- **Doctor's checked set**: the list of install paths the doctor verifies. It grows by one when a fifth adapter is added.
- **Hook contract**: the exit codes and message shapes a host expects from a hook script.
- **Registration**: adding the adapter to the host's own hook configuration. Then it fires on every write.
- **Learn run**: a session applying the learn skill. The learn skill writes project lessons.
- **Cause pass**: the structured look for why a miss keeps happening. It runs before a fix is proposed.
- **Lean test**: the rule that prefers reusing or removing before adding anything new.
- **Growth rule**: the repository rule for new always-on machinery. It needs an incident from another project or your answer here.
- **Grandfathered**: machinery that already exists. The growth rule does not re-judge it.
- **PreToolUse**: the host hook event that fires before a tool call runs. It can refuse the call.
- **agents/hooks/skill-gate/**: the deployment folder in this repository. It holds the shared gate's README and the per-host adapter scripts.
- **claude.sh, codex.sh, cursor.sh, agy.sh**: the four adapter scripts already deployed for the covered hosts.

## Options

Recommended: Option 1, deploy the gate on the fifth host.
Why: The core stays shared and agent-neutral. The skills stay agent-neutral. The silent bypass closes with the same shape the four covered hosts already use.

1. **Deploy the gate on the fifth host.** Add one thin adapter script. It translates the shared gate's decision into the fifth host's hook contract. List the new path in the doctor's checked set. Document the registration. Register one hook entry in the host's own config. Cost: the checked path set grows from 11 to 12. One new small script must stay in sync with the other four.
2. **Documentation only.** The host list in the gate's README names the uncovered host and its limitation. No script and no registration. Cost: the silent bypass stays. Every gated write on this host still skips the consent reminder.
3. **Skill-side self-check only.** Strengthen the skill text. A run can then run the marker recipe as one command before each gated write. Cost: this is already the recorded shape. A run that works from memory skips re-reading the skill. The silent bypass stays.

## What happened

- On 2026-12-03 a learn run appended a lesson to the project lessons corpus. It did not refresh the consent marker first. The write went through.
- The miss was caught only later. The same session re-read the skill text during a formal re-run.
- A probe after the fact showed no consent marker for the kinds of writes the gate protects. No adapter was registered in this host's hook configuration.
- The repository's adapter set covers four other hosts by name. `agents/hooks/skill-gate/` holds `claude.sh`, `codex.sh`, `cursor.sh`, and `agy.sh`. The shared core is `scripts/skill_gate.py`.

## Why it matters

The gate is a consent reminder, not a security boundary. Its whole value is loudness. A skipped skill invocation becomes a visible refusal instead of a silent pass. On an uncovered host that loudness is off. Every plan write and every lessons-corpus write on this host runs without the reminder. The "did the skill run?" question never gets asked here.

## What I tried

The cause pass found the mechanism. Enforcement lives only where an adapter is registered. The marker recipe lives in skill text as a fail-loud discipline mandate. On an unregistered host it is honor-system. A run executing from memory skips it with no signal. The gate's own README already anticipates this host. It documents the explicit session-identity input such a host must pass to the shared helper.

The alternatives fail the lean test:

- The skill-side self-check is already the recorded shape. The recipe is one command. The witnessed miss happened exactly under that shape. Re-strengthening the text does not close the bypass.
- Documentation only names the gap. Every gated write on this host stays silent.
- The adapter is not a new gate. The deciding logic stays in the existing, grandfathered core. The plan changes no skill text, so skills stay agent-neutral. Host-specific facts stay where the repo already keeps them. The deployment README names four hosts today. Per-runtime overlay files sit beside runtime-neutral skill text. The new checked path in the doctor is priced by the backlog row this file names. That row records the alternatives and why each fails.

The growth rule needs an incident from a project other than this one, or it needs your answer. The incident here is inside this repository. Your answer is the missing approval.

## Examples

- Option 1: a plan-file write without a fresh marker gets refused. The message is the same one the other hosts show. After the skill runs and refreshes the marker, the write passes. Cost: the doctor checks one more path.
- Option 2: the README names this host as uncovered. It says the gate is honor-system here. Writes stay unrefused.
- Option 3: the skill text gains a one-command pre-write check. A run that skips re-reading the skill never runs it. Writes stay unrefused.

