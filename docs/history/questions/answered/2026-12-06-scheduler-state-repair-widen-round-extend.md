---
asked: 2026-12-06
for:
  - docs/history/plans/2026-12-05-scheduler-state-children-writer-shape-drift-no-repair-path.md
answer: "Extend + widen (Recommended)"
---
# Question: may the bounded state repair widen to the five currently malformed completed child entries, and may the plan review run one fold re-review round past its cap?

## Words used

- **Repair permission**: the narrow rule Task 2 of the plan adds. It fills absent safe keys on completed child entries whose identity digest and missing-key shape the plan lists. The plan's approved set is six author entries; all six have aged out of the live array.
- **Drifted entries**: five completed child entries now in the live state array that fail the strict verifier and match none of the six approved digests. Each carries an in-session target marker, a terminal outcome, and one exact missing-key shape.
- **Safe key fill**: adding only an absent key whose value follows the schema default or direct recorded evidence. No existing value, outcome, array order, or array length changes.
- **Fold re-review**: one focused review round over the diff that folds the r4 blocking findings into the plan text. The review series reached its cap at r4, so a round past the cap needs this operator answer.
- **Strict verifier**: `scripts/scheduler_state_verify.py`, unchanged, strict, read-only. It reports the five drifted rows today and exits fail.
- **Writer-emission gap**: fresh child entries still omit required keys after Task 1 landed the schema pointers. children[13] and children[14] were written today and both miss `worktree`. That defect class gets its own follow-up row; this question does not cover it.

## The five drifted entries (privacy-safe identity digests)

Each digest is SHA-256 over compact JSON with sorted keys of `{kind, target, created_at, outcome, automation_id}`. Re-derive from live primary state before any write; never write from a transcript.

| Array index | Kind | Outcome | Missing keys | Identity SHA-256 |
| --- | --- | --- | --- | --- |
| 0 | author | done | `outcome_checked_at`, `outcome_reason` | `66eb1ff979d210edda5e7387ba9f94e946e5882af7d1c007b105336610e18363` |
| 1 | execute | done | `outcome_checked_at` | `1a370ff482ae58a097255bb92586b2d831bd5bbc045776b185141f816874a612` |
| 7 | author | done | `outcome_reason` | `6c70d125ab94a4b57748c9062784511bc8012d166a3236ea555e8089d21801d8` |
| 13 | execute | succeeded | `worktree` | `20d9aae39fe7f8ad75a3a7ea2ae9f0049e6894c1490b8c22087af6d42f11d71b` |
| 14 | author | succeeded | `worktree` | `c844c43bd32762ca0768b26999b454a9d3a2f107830c02d5e868db23104c91e5` |

## The decision

The plan's own contract routes both choices here: the review series ended ready=no at its round cap, and the repair need outgrew the approved six-entry set. The plan cannot close while the verifier stays red, and trim-only cannot clear the array because fresh entries keep arriving malformed.

1. **Extend and widen (recommended)**: approve one fold re-review round past the cap, and widen the repair set to the five drifted entries above. The session folds the r4 findings into the plan text, runs the focused r5 re-review, repairs the five entries by safe key fill, and closes the plan when the strict verifier passes.
2. **Extend only**: approve the fold re-review; keep the repair set narrow. The five drifted entries age out through normal retention; the plan stays open until the verifier passes without a widened write.
3. **Park**: no fold round. The plan parks with its residual findings recorded; the backlog origin stays open; the writer-emission gap gets its own follow-up row.
