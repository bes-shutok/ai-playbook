---
asked: 2026-12-18
for: []
answer: "C: append a dated note under the answered record and keep the original text. Operator chat reply 2026-12-18: C."
---

# Question: Should the answered record's example text be edited to match the implemented stop message, or left as it was?

## Words used

- **Answered record:** the file "docs/history/questions/answered/2026-12-18-execute-plan-archive-after-landing-warning.md". The operator answered it on 2026-12-18 with "Make it blocking".
- **Example text:** the quoted message in that record's examples, which reads "land_squash: error: no execution note for <plan>".
- **Implemented message:** the message the landing script now prints, which reads "land_squash: stopped: archive without an execution note: <plan>".
- **Landing script:** the file "scripts/land_squash.sh". It merges a finished task branch onto main after the tests pass.

## Options

Recommended: Option C, append a dated note and keep the original text.

Why: the operator's answer is part of the record. A dated note shows what changed, and the original text stays readable for the reader who asked the question.

1. **Edit the example text to the implemented message.** Cost: the answered record no longer shows the wording the operator read when they answered.
2. **Leave the record unchanged, with no note.** Cost: a later reader sees an example that does not match the script. The reader cannot tell that the mismatch is known.
3. **Append a dated note and keep the original text (chosen).** The note states the implemented message, the exit code, and the later waiver flag. Cost: the record is a little longer.

## What happened

- The answered record quoted the message "land_squash: error: no execution note for <plan>" in its examples.
- The landing script prints "land_squash: stopped: archive without an execution note: <plan> (...)" and exits 1, with the branch kept.
- The operator chose option 3 in chat on 2026-12-18. The record now has a dated note at the end. The original answer and examples are unchanged. The note landed on main as "231e08984".

## Why it matters

A reader who searches for the example's wording will not find it in the script. The dated note tells that reader which wording the script prints, and why the record quotes a different one.

## What I tried

The cause pass was not run here. This is a wording choice on an answered record, so the operator's answer stays as it was. Option 1 changes what the operator read. Option 2 leaves a known mismatch with no mark. Option 3 keeps both and marks the difference.

## Examples

Option 1, before: the record quotes "land_squash: error: no execution note for <plan>". After: the record quotes "land_squash: stopped: archive without an execution note: <plan>", and the operator's reading is lost.

Option 2, before: the record quotes "land_squash: error: no execution note for <plan>". After: the same quote, and no note explains the difference.

Option 3, before: the record quotes "land_squash: error: no execution note for <plan>". After: the same quote, plus a dated note. The note says the script prints "land_squash: stopped: archive without an execution note: <plan>" with exit 1 and the branch kept. It also says the waiver flag was added later on 2026-12-18.
