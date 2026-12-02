---
asked: 2026-12-02
for: []
answer: "We should also use in answer not verbatim but the adjusted answer with fixed spelling issues. If any doubts answer can ask operator to confirm the wording"
---

# Question: Should answer recording fix spelling issues by default and ask the operator to confirm wording when in doubt?

## Options

1. **Recommended:** fix clear spelling issues by default and confirm wording whenever any doubt exists. Why: raw typos survive into durable records while phrasing stays faithful. Cost: an occasional confirmation turn on unclear wording.
2. **Keep copying replies word for word unless told to clean spelling.** Existing rules stay unchanged. Cost: typos stay in recorded answers until the operator requests cleanup.
3. **Let agents paraphrase operator replies freely into summaries.** Answers read cleanly without confirmation. Risk: agents alter operator intent, which broke an earlier policy record.

## What happened

On 2026-12-02, commit `85ffb417a` recorded an operator chat ask in `docs/history/questions/2026-12-02-question-recommendation-and-rationale-visibility.md`.
Because `agents/skills/answer/SKILL.md:30` required word-for-word copying unless told otherwise, three typos stayed in the file: `outpit`, `recomended`, and `backog`.
The operator then directed that `answer` should record spelling-cleaned text.
When any doubt exists, `answer` should ask the operator to confirm.

## Why it matters

Question files serve as durable policy witnesses cited by plans and audits.
Leaving obvious typos in recorded answers degrades clarity and forces extra cleanup turns.
At the same time, allowing free paraphrasing risks distorting the operator's decision.

## What I tried

Cause pass on `agents/skills/answer/SKILL.md` (`seen: 1`), `agents/skills/root-cause/SKILL.md` (`seen: 6`), `agents/skills/root-cause/question-standard.md` (`seen: 7`), and `docs/history/questions/README.md` (`seen: 5`).
Triggers `T1` yes and `T2` yes.

Why chain: recorded answers keep raw spelling typos (symptom).
`agents/skills/answer/SKILL.md:30` restricts spelling cleanup to explicit operator requests, and `agents/skills/root-cause/SKILL.md:183` names verbatim answer recording (mechanism).
Commits `a637b4ac1`, `e0ac333d6`, and `e617d5e07` tied anti-paraphrasing protection to raw typo preservation (cause).

The lean test did not settle the change alone (ask conditions `A1` and `A3`).
Deleting the fidelity rule breaks anti-paraphrasing protection witnessed in `docs/history/questions/answered/2026-11-29-carrier-payload-cap-wording.md`.
Updating Stage 2 adds a confirm-on-doubt step and changes shared cross-project skill behavior.
The operator's chat ask on 2026-12-02 authorizes this change directly and serves as the admission witness under `AGENTS.md`.

## Examples

- Option 1 after: obvious typos like `outpit` or `backog` become `output` and `backlog` automatically. Ambiguous wording triggers one confirmation ask before recording.
- Option 2 after: `outpit`, `recomended`, and `backog` stay in the question file until the operator asks for a fix.
- Option 3 after: an agent rewrites a short reply into a summary. That summary can drift from the operator's choice.

## Words used

- `A1`: the `root-cause` ask condition that fires when fixing the cause adds a duty or grows the harness.
- `A3`: the `root-cause` ask condition that fires when a fix changes behavior seen by other projects or replaces an earlier operator rule.
- `AGENTS.md`: the repository guidelines file containing the machinery admission protocol.
- `T1`: the recurrence trigger of `root-cause` (three or more touching records in 60 days).
- `T2`: the machinery-on-machinery trigger of `root-cause` (adding a check or duty to a harness surface).
- `a637b4ac1`: the commit that introduced the `root-cause` question standard and the own-words answer rule.
- `agents/skills/answer/SKILL.md`: the skill that owns presenting open questions and recording answers.
- `agents/skills/answer/SKILL.md:30`: the Stage 2 line restricting spelling cleanup to explicit operator requests.
- `agents/skills/root-cause/SKILL.md`: the skill that owns the cause pass and links to the `answer` skill.
- `agents/skills/root-cause/SKILL.md:183`: the integration bullet that calls Stage 2 verbatim answer recording.
- `agents/skills/root-cause/question-standard.md`: the file defining the structure and fields of operator question files.
- `answer`: the skill (`agents/skills/answer/SKILL.md`) that presents operator questions and records replies.
- `backog`: a spelling typo for `backlog` recorded verbatim in commit `85ffb417a`.
- `backlog`: the intended spelling of `backog`.
- `docs/history/questions/2026-12-02-question-recommendation-and-rationale-visibility.md`: the witness file where typos were preserved under the old rule.
- `docs/history/questions/README.md`: the lifecycle summary file for operator questions.
- `docs/history/questions/answered/2026-11-29-carrier-payload-cap-wording.md`: the earlier question file where agent paraphrasing had to be replaced with operator words.
- `e0ac333d6`: the commit that added `agents/skills/answer/SKILL.md` with word-for-word copying.
- `e617d5e07`: the commit that allowed spelling cleanup only at the operator's direction.
- `85ffb417a`: the commit that recorded raw spelling typos verbatim in a question file on 2026-12-02.
- `outpit`: a spelling typo for `output` recorded verbatim in commit `85ffb417a`.
- `output`: the intended spelling of `outpit`.
- `recomended`: a spelling typo for `recommended` recorded verbatim in commit `85ffb417a`.
- `root-cause`: the skill that owns the question standard and cause-pass rules.
- `seen: 1`: a 60-day touching-record count of one reported by `scripts/cause_check.py`.
- `seen: 5`: a 60-day touching-record count of five reported by `scripts/cause_check.py`.
- `seen: 6`: a 60-day touching-record count of six reported by `scripts/cause_check.py`.
- `seen: 7`: a 60-day touching-record count of seven reported by `scripts/cause_check.py`.
