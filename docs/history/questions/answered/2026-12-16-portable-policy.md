---
asked: 2026-12-16
for: []
answer: "sure do it both here and in the ai-playbook where all generic skills reside. For skill change start with backlogs and investigations to select either plan or exec root for the imlementation"
---

# Question: Should projects save shared choices separately and keep unanswered setup questions locally?

## Words used
- Bootstrap means the first setup of a project.
- Policy means the choices that should carry across copies.
- Runtime means the local files an agent uses during work.

## Options
Recommended: Option 1
Why: A fresh copy can reuse choices without exposing local files.

1. Save shared choices separately and explain each question. This adds a file to maintain.
2. Keep choices local. Each new copy may need another interview.

## What happened
On 2026-12-16 the setup combined two choices. The heading “Batch-confirm pass” in agents/skills/bootstrap-ai-playbook/SKILL.md follows individual questions.

## Why it matters
A single confirmation can hide tradeoffs. Ignored files disappear on a new clone.

## What I tried
The layout has no home for pending setup decisions. Removing the ignore rule would expose local state. A separate policy adds a reader. Local choices alone repeat the interview.

## Examples
1. A new copy used to ask again. Now it reads shared choices and asks only for missing values.
2. A new copy asked again. It still asks again.
