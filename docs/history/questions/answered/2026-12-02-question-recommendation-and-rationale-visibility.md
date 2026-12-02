---
asked: 2026-12-02
for: []
answer: "we should really always have in the question (and in the answer output) which option is recommended and why. Create corresponding backlog and investigate it"
---

# Question: Should question files and answer presentations always show which option is recommended and why, with a linter check?

## Options

1. **Recommended:** require an explicit recommendation and reason in both skills and the linter. Why: eight of thirteen recent files omit or bury them. Cost: small growth in two skills and one script.
2. **Tighten skill prose without changing the linter.** The script stays unchanged. Risk: authors keep omitting the label or reason because the linter still passes incomplete files.
3. **Keep the current rules unchanged.** Nothing changes in the harness. Cost: operators still scan dense paragraphs or ask follow-up questions to find the recommendation and its reason.

## What happened

On 2026-12-02, an interactive `answer` session presented `docs/history/questions/2026-12-01-plans-router-enumeration-drift.md`.
That file buried `Recommended:` at the end of a dense option sentence.
The chat message echoed the file verbatim without a recommendation summary.
The operator had to ask which option was recommended and why.
The operator then directed that question files and `answer` output always state both.

An audit of 13 recent question files confirmed the pattern.
Five files omit any recommended label.
Two files label option 1 recommended without stating why.
One file buries the label mid-option.
All 13 files passed `scripts/cause_check.py` `lint-question` with exit 0.

## Why it matters

An operator deciding an open question needs the recommended option and its reason visible at once.
When a file omits or buries them, `answer` echoes the omission.
The operator then spends an extra turn asking for a summary the standard meant to give up front.

## What I tried

Cause pass on `agents/skills/root-cause/question-standard.md` (`seen: 6`), `agents/skills/answer/SKILL.md` (`seen: 1`), and `scripts/cause_check.py` (`seen: 6`).
Triggers `T1` yes and `T2` yes.

Why chain: the operator asked which option was recommended and why (symptom).
`agents/skills/root-cause/question-standard.md:49` states only an unformatted sub-bullet.
`scripts/cause_check.py:391-410` checks option counts and identifiers, not recommendation or reason presence.
`agents/skills/answer/SKILL.md:20-23` does not require a visible recommendation block in chat (mechanism).
Commits `a637b4ac1` and `e0ac333d6` left recommendation visibility as unchecked prose instead of a structured contract (cause).

The lean test failed (ask condition `A1`).
A prose-only edit fails the backward check because line 49 already asks for a reason sentence.
Still, 8 of 13 recent files missed or buried the recommendation or reason.
Deleting the recommendation rule contradicts the operator requirement.
Fixing the cause adds a structured slot, a warning-first check in `scripts/cause_check.py`, and a Stage 1 chat block in `agents/skills/answer/SKILL.md`.
The operator's chat ask on 2026-12-02 authorizes this work directly and serves as the admission witness under `AGENTS.md`.

## Examples

- Option 1 after: new question files carry a checked recommendation and reason slot. Every `answer` Stage 1 reply highlights the recommended option and why.
- Option 2 after: both skills carry stricter prose, but `lint-question` still passes files missing the label or reason.
- Option 3 after: question files stay inconsistent, and operators still ask which option is recommended and why.

## Words used

- `A1`: the `root-cause` ask condition that fires when no zero-machinery lean option fixes the cause.
- `AGENTS.md`: the repository guidelines file containing the machinery admission protocol.
- `Recommended:`: the explicit label marking the recommended choice in a question file.
- `T1`: the recurrence trigger of `root-cause` (three or more touching records in 60 days).
- `T2`: the machinery-on-machinery trigger of `root-cause` (adding a check or duty to a harness surface).
- `a637b4ac1`: the commit that introduced the `root-cause` question standard and `scripts/cause_check.py`.
- `agents/skills/answer/SKILL.md`: the skill that owns presenting open questions and recording answers.
- `agents/skills/answer/SKILL.md:20-23`: the Stage 1 presentation bullets in the `answer` skill.
- `agents/skills/root-cause/question-standard.md`: the file defining the required structure of operator question files.
- `agents/skills/root-cause/question-standard.md:49`: the sub-bullet stating that the recommended option goes first with one sentence that says why.
- `answer`: the skill (`agents/skills/answer/SKILL.md`) that presents operator questions and records replies.
- `docs/history/questions/2026-12-01-plans-router-enumeration-drift.md`: the question file whose buried recommendation triggered the 2026-12-02 operator ask.
- `e0ac333d6`: the commit that added `agents/skills/answer/SKILL.md`.
- `lint-question`: the `scripts/cause_check.py` subcommand that checks question files against the question standard.
- `root-cause`: the skill that owns the question standard and cause-pass rules.
- `scripts/cause_check.py`: the helper script implementing `seen`, `lint-question`, and `digest`.
- `scripts/cause_check.py:391-410`: the options and terms check block inside `lint_question_text`.
- `seen: 1`: a 60-day touching-record count of one reported by `scripts/cause_check.py`.
- `seen: 6`: a 60-day touching-record count of six reported by `scripts/cause_check.py`.
