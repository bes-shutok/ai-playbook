---
asked: 2026-12-13
for:
  - docs/history/backlog/2026-12-11-external-identifiers-taken-from-prose-unverified.md
  - docs/history/plans/2026-12-15-resolve-ticket-id-before-it-names-artifacts.md
answer: "option 1 is fine"
---

# Question: Should the plans skill compare a Jira key with the ticket summary before using it in a filename or title?

## Words used

- `agents/skills/jira-workflow/SKILL.md`: how to read a ticket.
- `agents/skills/plans/SKILL.md`: the plan naming rule.
- `docs/history/backlog/2026-12-11-external-identifiers-taken-from-prose-unverified.md`: the incident report.
- Jira tracks work in tickets.
- A key identifies a ticket. The summary is its title.
- The plans skill gives shared instructions for writing implementation plans.
- A commit saves changes. A branch groups commits. A pull request proposes changes for review.

## Options

Recommended: Option 1, check the key before naming the plan.

Why: The existing ticket lookup can catch a wrong key before later work copies it.

1. Compare the ticket summary with the intended work. Ask about a mismatch. Mark an unavailable result as unverified. A mismatch can delay naming.
2. Keep the current naming rule. This avoids an extra comparison but a plausible wrong key can spread.

## What happened

On 2026-12-11, a report recorded “the wrong ticket id in branch names, commit subjects, and PR text”. PR means pull request.

See `docs/history/backlog/2026-12-11-external-identifiers-taken-from-prose-unverified.md`.

## Why it matters

One incorrect key can connect work to the wrong ticket across several projects.

## What I tried

The naming rule in `agents/skills/plans/SKILL.md` chooses a phase ticket over its parent. It does not compare the title with the work.

The requirements step already reads the ticket. Step 2 in `agents/skills/jira-workflow/SKILL.md` returns the summary. Reusing that read avoids another lookup. This choice affects every project using the shared rule. Changing reviewer selection would not fix the ticket error.

## Examples

1. A request names the billing ticket for a search change. The author sees the mismatch and asks before naming the plan.
2. The same request supplies the filename directly. The author may discover the mistake only after making commits.
