---
worth: yes
reason: the investigate unit never reads the answered-question folder, so a row whose fix the operator already approved looks uncovered, gets a second question, and the new question can contradict the standing answer
where: agents/skills/investigate/SKILL.md (Stage 0 coverage predicate and Stage 2 prior-answer search), agents/skills/maintenance/survey-arms.md (Question-answer consumption arm), agents/skills/answer/SKILL.md (Stage 2 recording), scripts/cause_check.py (answered subcommand has no caller)
added: 2026-12-18
seen: 1
level: cause
---
# Investigate does not consult a standing answered question for its origin row

## Observed versus expected

Observed: on 2026-12-18 an investigate run took the row `docs/history/backlog/2026-12-04-review-round-park-stranded-no-durable-resume.md` as uncovered. A trigger fired, so the run wrote a new question file (commit `744ed4908`) and offered the operator "keep the status quo" as the recommended option. The operator had already answered "Option 1" (build the report-only check) on 2026-12-16. That answer is in `docs/history/questions/answered/2026-12-14-review-round-park-stranded-no-durable-resume.md`. The operator's reply "1" to the new question meant the opposite. The run saw the conflict only after the reply. It recorded nothing. It deleted the new file in commit `988dcb551` and emitted the entry that the old answer already authorized.

Expected: before the run asks anything about an origin row, it finds each answered question file whose `for:` lists that row. It binds the answer, as the A1 rule of the `root-cause` skill says ("bind that file instead of asking again"). Then it emits the entry the answer approves.

## Evidence

- `python3 scripts/cause_check.py answered --repo . <row>` prints `answered: yes` for this row. The subcommand exists in `scripts/cause_check.py`. No file under `agents/`, `scripts/` or `docs/maintenance/` calls it.
- The investigate skill's Stage 0 coverage predicate counts only an entry's `Origins:` line or a backlog `plan:` value. An answered question that lists the row is not coverage.
- The investigate skill's Stage 2 searches the plans root for an open plan task. It does not search the answered folder.
- The Question-answer consumption arm (`agents/skills/maintenance/survey-arms.md`) promises one routed prompt entry per consumed answer, with a `Source:` line. No entry named the 2026-12-14 file before the 2026-12-18 repair. The file moved to `answered/` in the bulk move commit `5c218141c` ("Keep arm of the question-file closeout"). That move skipped the arm's routing.
- A sweep of `docs/history/questions/answered/` found six answered files that list a still-open backlog row. Three of them have a plan that names the row. Three have no plan and no entry: `2026-12-05-memory-index-consolidation-pass-authorization.md`, `2026-12-15-command-rewrite-hook-voids-auto-mode-review.md`, `2026-12-17-exec-count-above-one.md`. Not verified: whether the approved work was done in a session with no record.
- The answer skill (`agents/skills/answer/SKILL.md`) Stage 2 records the operator's reply in the file the run wrote. It has no step that compares the reply with an earlier answer on the same `for:` target.

## Why it keeps happening

Inferred (not verified): the lookup exists as a script and as one sentence of policy. No stage of investigate calls it, and the closeout of the consumption arm does not call it. Each side assumes the other routes the answer.

## Candidate repair

Name the lookup in investigate Stage 2, with the A1 bind as the stated result. Add the same lookup to the Stage 0 coverage predicate, so a row with a standing answer is routed, not asked. Decide in the investigate entry whether the bulk Keep-arm move should leave a routing record. That record would cover the three possibly orphaned answers. Any new check needs the admission fields of the Machinery admission protocol. The cheapest arm calls the existing `answered` subcommand and adds no new script.
