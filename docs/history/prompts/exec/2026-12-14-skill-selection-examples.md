## skill-selection-examples

Added: 2026-12-14

Terms: Seen counts recent records that name the same file. It does not count failures of this kind.

Work-type verdict: ad-hoc-able. The maintenance Ad-hoc backlog arm admits this single reference edit. The examples have a fixed scope. No guard, dependency, state or policy changes.

Origins:
- `docs/history/backlog/2026-12-14-skill-selection-examples.md`

Cause check:
1. Seen: 0. The evaluation reference separates choosing a skill from judging its output. Its category list leaves the example prompts to the reader. Evidence: 023487558.
2. Why chain: An activation rule already exists. The missing complement is paired examples that vary the active task while keeping the message fixed.
3. Level: cause. The examples pair context with observable outcomes.
4. Self-made: the playbook owns this reference. Reuse its existing examples without adding machinery.
5. Delete option: Dropping output evaluation would miss a skill that ran but failed to present the question.

Prompt: Under Skill evaluation, substitute compact examples for generic categories. Use a short refusal after a merge question and after a stop question. Contrast an explicit learn request with a question about learn. Cover the remaining cases in the origin. Run each as a manual walkthrough. Apply the Ad-hoc backlog arm in agents/skills/maintenance/decisions.md.

Verification: Compare the same wording with different context. Include an explicit invocation, a near miss, a typo, a multi-step task, a scoped refusal and a stop. Note the expected action, forbidden side effect and result. Keep the exercise manual.

Rejected alternatives:
- Dropping output evaluation would miss a skill that ran but failed to present the question. Evidence: docs/history/backlog/2026-12-14-question-asked-in-app-box-without-answer-presentation.md
- A forced activation hook changes every interaction. No witnessed incident justifies selecting every vaguely related skill. Evidence: agents/skills/agents-best-practices/references/skills-and-connectors.md
- Score only whether the skill name appeared. An invocation may still produce an incorrect action. Evidence: docs/history/backlog/2026-12-14-skill-selection-examples.md
