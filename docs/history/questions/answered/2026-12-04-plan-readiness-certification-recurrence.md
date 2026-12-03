---
asked: 2026-12-04
for: []
answer: "Document the limit (Recommended)"
---
# Question: Should the plan certification gate only document its limit, start to check the exact reviewed plan content, or stay fully unchanged?

## Words used

- **Plan certification gate**: the check that says a plan is ready to land after its review rounds.
- **Review round**: one review of a plan by the review panel. It ends with a verdict: ready or not ready.
- **Round record**: the review file that holds the verdict of one round.
- **Fold**: an edit to the plan made after the last review round. It applies findings that do not block.
- **Plan content**: the exact text of the plan file at one moment.
- **Digest**: a short fixed-length value computed from a file. Two different files give two different values.
- **Fold receipt**: a note in the round record that names the digest of the plan after a fold.
- **Machinery**: a gate, check, receipt, seal, pin, ledger, record, or duty sentence.
- **Admission witness**: the repository rule for new machinery. It needs an incident from another project or your answer.
- **Lean**: a fix that adds no machinery and does not grow the repository's own scripts and skill text.
- **Recurrence rule**: the authoring walk's rule for a file that three or more rows and plans named in 60 days. It sends the decision to you instead of another fix.
- `scripts/plan_readiness.py`: the script that runs the plan certification gate.
- `docs/history/backlog/2026-12-03-plan-readiness-certifies-verdict-not-bytes.md`: the backlog row that recorded the gap.
- `docs/history/prompts/plan/2026-12-03-plan-readiness-round-bytes-pinning.md`: the plan-lane entry this question decides.
- `scripts/cause_check.py`: the repository tool that counts the rows and plans naming a file.

## Options

Recommended: Option 1, document the limit and add no check.
Why: The witnessed edits were honest and recorded, and the gate is the script that most rows and plans named.

1. **Document the limit.** The gate's help text will say that its pass covers the review verdicts, not edits made after the last round. One test will hold that statement. No new refusal. Cost: a wrong edit made after the last round still passes the gate with no warning.
2. **Bind the pass to the plan content.** After a fold, the round record names the digest of the edited plan. The gate refuses a plan whose digest differs. A commit marker for later edits works the same way. Cost: new machinery in a script that 32 rows and plans named in 60 days. Every plan with a fold must write the receipt, or the gate refuses it. The admission rule needs your answer.
3. **Change nothing.** Keep the gate and its text as they are. Cost: the limit stays undocumented. The next reader can again take a pass as a promise about the plan content.

## What happened

- On 2026-12-03 one authoring session landed three plans. Each plan got review findings folded into it after its last review round.
- The folds were allowed, and each round record described them.
- The gate passed each plan. It reads the plan's shape, the earlier gate results, and the verdict of the highest round record. Its own help text says: "There is no sidecar, digest, seal, or schema check."
- So any edit between the last round record and the landing passes the same way. That holds for a documented fold, an honest amendment, and a silent wrong edit.
- The authoring walk counted the rows and plans that name `scripts/plan_readiness.py` with `scripts/cause_check.py`. The count is 32 for the last 60 days. The entry itself recorded a count of 1.

## Why it matters

A pass can be read as a promise about the plan content. It is only a promise about the review verdicts. A wrong edit after the last round can reach the main branch with the same evidence as a clean plan.

## What I tried

The cause pass found the cause. The gate was built without a digest because folds are allowed after the last round. A digest with no fold rule would refuse every plan that has a fold.

Two recent fixes changed this script. On 2026-11-26 it learned to find review rounds by their highest number. On 2026-11-29 it learned to read its settings from the main checkout. Neither fix bound the pass to the plan content.

Against the lean test, the document option adds no machinery. It does not close the gap. It records the limit. The receipt option closes the gap, but it adds machinery, so it fails the lean test and needs your approval. The third option changes nothing.

The recurrence rule applies. The script was named by more than three rows and plans in 60 days. So the walk writes this question instead of another fix.

## Examples

- Option 1: before, a reader sees a pass and assumes the plan content was reviewed. After, the help text says the pass covers the verdicts only. The reader then checks the fold notes in the round record.
- Option 2: before, a plan edited after the last round passes. After, the gate compares the plan's digest with the digest in the round record. It refuses a mismatch until the fold is recorded.
- Option 3: nothing changes. The next reader can again take the pass as a promise about the plan content.
