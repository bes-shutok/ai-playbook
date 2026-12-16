---
name: answer
description: 'Own the answer side after a question file exists for the operator: present the question, record the answer, adjudicate blocked work, and dispose the served file. Use when a question file exists for the operator or an answer was just recorded. Trigger phrases: "ask the operator", "operator question", "record the answer", "dispose the question file".'
---

# Answer

This skill owns the answer side of operator questions. The `root-cause` skill (`agents/skills/root-cause/SKILL.md`) keeps the intake side: the Question standard, the recurrence rule, and the mechanical checks. Origin: the answer-side operator-question flow backlog row, admitted as commit ee95a352c; the archived copy of this plan carries the covering record.

## When this skill runs

Run this skill when a question file exists for the operator and the session is about to present it, or when an answer was just recorded.

An unattended session never presents a question and never fills the answer field. When the operator's answer already exists in the question file, Stages 3 and 4 still route the adjudication and disposal.

## Present one choice

Define unfamiliar terms first. Ask one question at a time. Show the alternatives and a concrete cost or risk for each.
Show **Recommended:** and **Why:** together. If the owner forbids a default, say there is no recommendation and explain why.
Wait for the operator. A recommendation never counts as their answer.

[Bootstrap](../bootstrap-ai-playbook/SKILL.md) uses just this section for setup. Its interview owns the choices and confirmation.
For an existing question file apply this section together with Stage 1, then follow the remaining stages.

## Stage 1: Present the question

Read the whole question file before you write the chat message. Follow the section order of the Question standard in `agents/skills/root-cause/question-standard.md`.

- Open the message with the dictionary: every project term, coined phrase, and identifier gets one plain line before the question text.
- Show the full question file in the chat message; a path alone is not a presentation. This follows the document-review exception in the root `AGENTS.md` Skill Design Guidelines output bullet (citing `agent_workflow_guidelines.md` section 69).
- Follow the Clear technical English hard rule in `docs/AGENTS.md` (ASD-STE100 Issue 9).
- Show a visible `Recommended:` and `Why:` block beside the dictionary and full question file before asking for a choice. Include this block in every chat presentation, even for older question files written before the new format. Read the recommendation and reason from the file when present. If the file omits one or both, state that omission plainly instead of letting it pass silently.

## Stage 2: Record the answer

Only the operator's answer fills the `answer:` field, in double quotes.

Record the operator's chat reply into `answer:`. When an interactive chat ask already authorizes the work without a separate question, record that ask. Fix clear spelling typos silently by default while keeping wording and decision faithful. Do not paraphrase, summarize, or substitute a default. If an edit could shift meaning or intent is unclear, ask the operator to confirm adjusted wording before writing `answer:`. Resolve placement before the first write: read the `worktree_policy` fact and load only the matching placement module through [worktree-first](../execute-plan/worktree-first.md). Under the `worktrees` resolution, claim the run's own task branch with `git branch`, write the recording in a worktree on that branch, and land it through the placement module's landing step. Never create or switch a branch in the primary checkout. Under the `primary` resolution, commit on the task branch in the placement root. Commits go through the [done](../done/SKILL.md) skill. Land the recording before or with the disposal that serves it, and never leave it as uncommitted bytes in the primary checkout.

Recording the answer carries the Answer-recording disposition duty of `agents/skills/plans/plan-lifecycle.md` by reference; Stage 4 routes that duty.

## Stage 3: Route the adjudication

When the operator's answer decides work that a landing or review blocked (for example, a refused lean check), route the answer to the rider section and the same-landing disposal that the Question-file closeout bullet of `agents/skills/plans/plan-lifecycle.md` owns. Route to that owner and do not restate what the rider section contains or when disposal runs. When the operator's answer authorizes a fix whose dispatch artifacts are missing, restore or re-emit them in the same landing that records the answer.

Precedent: `docs/history/plans/completed/2026-11-26-governor-constrained-defer-doctrine-conflict-completed.md`.

## Stage 4: Dispose the served file

In maintenance, "No" to a squash merge offer keeps the caller's authoring task active. "Stop authoring" ends it.

A file is served when every document on its `for:` list got what it needed or the document no longer exists.

Follow the Question-file closeout bullet of `agents/skills/plans/plan-lifecycle.md` as the mechanics owner, and run whichever disposition arm it selects for the served file.

Check `scripts/cause_check.py digest --repo .` for answered residue standing in the open folder. Route each standing file through the disposal condition that the Question-file closeout and Answer-recording disposition duties carry.

## Integration Points

- [Bootstrap](../bootstrap-ai-playbook/SKILL.md) consumes Present one choice without opening a plan question.

- **`root-cause` (`agents/skills/root-cause/SKILL.md`, `agents/skills/root-cause/question-standard.md`):** provider of the intake side (Question standard, recurrence rule, and mechanical checks). Once a question file exists, `root-cause` hands the question file and answered-question flow over to this skill (provider: `root-cause`; consumer: `answer`).
- **`plans` (`agents/skills/plans/plan-lifecycle.md`):** mechanics owner of the Question-file closeout and Answer-recording disposition duties. This skill routes recording, adjudication, and disposal to those duties and never restates them (provider: `plans`; consumer: `answer`).
- **`scripts/cause_check.py` (`digest` view):** provider of the open-question and answered-residue report that Stage 4 consumes (provider: `scripts/cause_check.py`; consumer: `answer`).
