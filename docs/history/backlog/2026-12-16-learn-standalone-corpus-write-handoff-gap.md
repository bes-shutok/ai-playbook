---
seen: 2026-12-16
level: Medium
where: agents/skills/learn/step-1-extract.md (Step 1.8 commit rule) and the learn-to-done handoff in agents/skills/done/SKILL.md
driving_force: correctness
---

# Standalone learn turn leaves its tracked corpus edits uncommitted

## Observed vs expected

A standalone learn run (invoked after a finished task, not by `done`) edited the project-tracked lessons file `projects/.ai-playbook/development_lessons.md`. The user-level path `~/Projects/.ai-playbook/` is a symlink into that tracked directory. Three edits landed in the tracked file: witness notes on lessons 56 and 219, and new lesson 599. The run reported them as appended and validated. It did not say they were uncommitted, and it did not commit them. The user had to ask for the commit.

Expected: the run either commits its tracked corpus hunks in the same bounded span as the write, or it records the write and names the uncommitted state in its report. The next closeout then lands it.

## Witness

Witnessed 2026-12-16 in this repository. The learn run wrote three hunks to the tracked lessons file. It ran no closeout and checked no `git status` afterwards. The working tree then showed exactly those hunks as modified. The user asked why they were not committed. The commit landed as `1fb1d4eff` only after that question. The same run also left a heading directly after a paragraph, with no blank line. A diff review caught it at commit time.

## Related rows (weigh, do not duplicate)

- `docs/history/backlog/rejected/2026-11-20-learn-corpus-writes-stranded-uncommitted-primary.md`: the same family, with a 2026-11-21 standalone-turn witness. It was declined 2026-11-23 as machinery without a consumer-project witness. This row adds a second standalone-turn witness in the same repository. It does not yet add a second project.
- `docs/history/backlog/2026-11-26-learn-tail-strand-no-post-stop-harvest.md` (open, seen 9): stranded tails after a quota wall or interrupt. This row covers a completed turn with no stop, so the post-stop harvest surface does not apply.

## Suspected root area

Step 1.8's commit rule names two sanctioned arms. One commits the hunks in the same bounded span as the gated write. The other records each written path's blob id at the write. Neither arm is required for a corpus write outside `done`. No step after the write checks `git status` for tracked paths. The `done` closeout owns the commit, but a standalone run never reaches it.
