---
asked: 2026-12-16
for: []
answer: "1"
---

# Question: Should one local report include both work and personal sessions?

## Words used

- Profile: a separate folder for one account.
- Session: a saved conversation.
- Reader: the program that prepares reports from saved conversations.
- Progress: the time through which the reader has checked a folder.

## Options

Recommended: Option 1, combine the reports locally.
Why: One report lets the reader count copied sessions only once.

1. Combine work and personal reports locally and check the last 30 days once. Excerpts from both accounts appear together.
2. Keep reports separate and check the last 30 days once. Comparing repeated work across accounts takes more effort.

## What happened

On December 16, 2026, the daily report listed only the standard folders. The reader in agents/skills/session-rem/scripts/session_digest.py resolves “each of the three store paths” once.

## Why it matters

A successful run can miss a whole account. The first check can also repeat findings from earlier reports.

## What I tried

I checked the folder identities and the reader. A longer time range alone still misses separate folders. Both options need separate progress because one folder can fail while others succeed.

## Examples

1. Before, only one account appears. After, both appear in one local report.
2. Before, only one account appears. After, each has its own local report.
