---
asked: 2026-12-08
for:
  - docs/history/backlog/2026-12-07-children-writer-shape-drift-recurred-post-remedy.md
  - docs/history/plans/2026-12-09-children-writer-shape-drift-recurred-post-remedy.md
answer: "1"
---

# Question: Task records in the scheduler ledger keep arriving without their required fields; should future writes be refused, repaired, or accepted?

## Words used

- `scheduler-state.json`: the shared ledger file at `.ai-playbook/scheduler-state.json` where every session records dispatch and work state. It is untracked, so no git check ever sees it.
- `children[]`: the ledger's list of task records, one per dispatched or in-session work unit.
- `requested_at`, `quota_status`, `resume_count`: three of the fields every task record must carry. Dispatch bookkeeping reads them.
- `scheduler_state_verify.py`: the script that checks ledger records against the field contract. Today it only reports.
- `agents/skills/maintenance/state-file.md`: the skill file holding the field contract for task records.
- `docs/history/backlog/2026-12-07-children-writer-shape-drift-recurred-post-remedy.md`: the tracking row this question decides.
- `scripts/cause_check.py seen`: the counter command behind the root-cause skill's recurrence trigger. It counts rows and plans naming a surface in the last 60 days.
- `2026-12-05-scheduler-state-children-writer-shape-drift-no-repair-path.md`: the completed plan that decided the ledger keeps malformed records.
- `2026-12-06-child-writers-still-omit-required-keys-post-schema-pointers.md`: the completed plan that listed the required key names at every write site.
- `1a7a5bfad`: the commit that landed the field contract on 2026-12-07.
- report-only: the verifier prints a finding but changes nothing and blocks nothing.
- T1: the recurrence trigger of the root-cause skill: a surface seen three or more times in 60 days.
- A1: the ask condition meaning no fix without new machinery reaches the cause.
- machinery: a gate, check, validator, receipt, seal, pin, ledger, or duty sentence. Adding one needs an operator decision.

## Options

Recommended: option 1

Why: three text fixes did not hold, so only a check at the write boundary can stop new incomplete records.

1. Refuse incomplete writes. Add a boundary check on the shared ledger file: a task record missing required fields is refused at write time. The writing session parks its dispatch with a recorded reason instead of stranding the work. Cost: one new gate on a hot path, and the park fallback must stay race-safe with live dispatches.
2. Repair flagged records. Keep the verifier report-only but add a sanctioned repair step. It fills a flagged record's missing fields from the writing session's own evidence, under the shared lock. Cost: a smaller change, but new incomplete records keep arriving, so repair treats symptoms only.
3. Accept the drift and close the class. Keep the verifier report-only, stop filing recurrence rows, and let consumers tolerate records with gaps. Cost: no new machinery, but the ledger stays partly untrustworthy and every consumer of the missing fields keeps guessing.

## What happened

On 2026-12-07 at 13:40:27Z the field contract for task records landed (`1a7a5bfad`, `agents/skills/maintenance/state-file.md`). The same day at 16:40:58Z a live session wrote a task record missing `requested_at`, `quota_status`, and `resume_count`. The verifier flagged it report-only. The claim fence that protects live work also bars any repair, so the malformed record stays in the ledger.

Three text-level remedies landed and none held:

- 2026-12-05, the completed plan `2026-12-05-scheduler-state-children-writer-shape-drift-no-repair-path.md`. It decided no repair path.
- 2026-12-06, the completed plan `2026-12-06-child-writers-still-omit-required-keys-post-schema-pointers.md`. It enumerated the required key names at every append site, so writers conform without opening the contract file.
- 2026-12-07, the contract commit itself (`1a7a5bfad`).

The class recurred after each one. The tracking row records 21 sightings.

## Why it matters

The ledger drives dispatch, pause, and resume decisions. A record missing its fields makes those reads guess. Each malformed entry stays wrong until a human intervenes: the same fence that protects live claims blocks repair. Twenty-one sightings means the inflow never stopped.

## What I tried

The root-cause cause pass, run 2026-12-08:

1. Seen: 21, derived with `scripts/cause_check.py seen` over the two surfaces (`agents/skills/maintenance/state-file.md`, `scripts/scheduler_state_verify.py`), excluding the tracking row itself.
2. History: the three remedies above. Each failed the same way: text binds only sessions that load it. Writers are autonomous sessions across runtimes. Their loaded instructions can predate any landed remedy.
3. Why table: two branches. First branch, a missed append site: disproved, because the enumeration plan covered the sites and a violation still followed. Second branch: no single write choke point exists across runtimes. Text alone cannot bind a stale or foreign writer. It stands. A violation was written hours after three remedies landed.
4. Self-made check: yes, the ledger, the field contract, and the verifier are all harness-built. Every candidate fix adds more of the same.
5. Options against the lean test: each option above adds machinery, so none passes. The delete option, dropping the field contract, breaks the consumers that read those fields for dispatch and resume.
6. Backward check: a boundary check would have prevented all 21 sightings. A repair step would have cleared each one.

This is ask condition A1: no fix without new machinery reaches the cause, so the decision is yours.

## Examples

- Option 1, before: a session appends a task record with three fields missing; the ledger keeps it. After: the write is refused, the session parks its dispatch with a recorded reason, and the ledger never holds the malformed record.
- Option 2, before: the verifier prints a finding and the record stays wrong. After: a keyed repair fills the fields from the session's own evidence and the record becomes complete, while new incomplete records still arrive.
- Option 3, before: recurrence rows file every few days. After: the class is closed, the verifier's findings stay informational, and consumers tolerate the gaps.
