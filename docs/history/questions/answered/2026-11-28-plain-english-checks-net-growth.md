---
asked: 2026-11-28
for: []
answer: "Two checks (Recommended). Approve all lines (Recommended)."
---
# Question: Do you approve one new script and a few new rule lines so that plain technical English can be checked?

## Options

1. **Approve the script and the rule lines (recommended).** A small script reports each sentence with more than 25 words, the rule lines make the plans chat show a dictionary first and make the review check it, and the skill text is rewritten in plain words with these two checks; cost: one new script with tests, more reviewer time for each file, and the largest rewrite. This is the only option that can catch a short phrase made of special words.
2. **Approve the rule lines only, with no script.** The plans chat shows a dictionary first and the review checks the words, but nobody measures sentence length; cost: lower, because no script is written; risk: long sentences stay, and "rewritten" stays an opinion.
3. **Approve nothing new.** The skill text is rewritten with no script and no rule line; cost: nothing is added; risk: the rewrite can stop halfway as on 2026-11-17, and nothing checks the words.

## What happened

- On 2026-11-28 a plans chat used the phrase "census adjudication legs" with no definition. You asked for a dictionary first.
- The hard rule "Clear technical English" in docs/AGENTS.md was loaded in that session. It requires the standard ASD-STE100 for text that agents write.
- A rewrite of the skill text ran on 2026-11-17. Its six commits changed 33 lines in 10 of 170 skill files. The share of long sentences was the same before and after it: 21.4 percent.
- Today 16 sampled special words occur 4,021 times in the skill text. The glossary docs/maintenance/glossary.md defines none of them.
- No script checks words or sentence length. No review checks the words in skill text.

## Why it matters

You read text that agents write in each session. When the loaded skill text uses special words and long sentences, the agent copies that style, and you must ask for a translation. The repository rule says that an agent asks you before it adds a script or rule lines.

## What I tried

- I looked for a fix that adds nothing. A rewrite with no check cannot be shown to prevent a new case: the rewrite of 2026-11-17 had no check and changed almost nothing.
- The cause check gives seen 37 for the files of this plan. Trigger one fires, because three or more earlier items name the same files. Trigger two fires, because the skills of this repository built the special words and the fix adds a script and rule lines. Ask condition one applies: the fix must add machinery, so you decide.
- Option 2 leaves sentence length unmeasured. Option 3 repeats the method of 2026-11-17.

## Examples

- Option 1: a rewritten file passes when the script reports no sentence over 25 words and the review finds no undefined special word.
- Option 2: the same file passes on the opinion of the reviewer only.
- Option 3: the file counts as rewritten when the agent says so, as on 2026-11-17.

## Words used

- **script**: a small program in the scripts folder.
- **rule line**: one sentence in a skill that tells an agent to do a step.
- **plans chat**: the questions and the confirmation that the plans skill writes in chat before a plan file exists.
- **review**: the check that other agents make of a change before it is merged.
- **skill text**: the instruction files in the agents/skills folder.
- **special word**: a word that this repository gave a special meaning, for example closeout or duty.
- **hard rule**: a rule in the instruction file docs/AGENTS.md that is always in force.
- **docs/AGENTS.md**: the instruction file that all agents load in each session.
- **ASD-STE100**: the writing standard that the hard rule requires.
- **loaded**: present in the context of a session.
- **glossary**: the file that defines the project terms of this repository.
- **seen 37**: 37 earlier plans and backlog rows in the last 60 days name the same file.
- **trigger**: a condition that starts a deeper search for a cause.
- **ask condition**: a condition under which an agent must ask you instead of deciding alone.
