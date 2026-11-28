# Plan: Answer-side operator-question flow skill

Backlog origin: docs/history/backlog/2026-11-28-answer-skill-operator-question-flow.md
Driving force: simplicity + efficiency
Surface: agents/skills/answer/SKILL.md, agents/skills/answer/LICENSE.txt, agents/skills/root-cause/SKILL.md, agents/skills/root-cause/question-standard.md, docs/history/questions/README.md, agents/skills/plans/integration-points.md, README.md, scripts/skill_text_budget_caps.json
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/2026-11-28-answer-skill-net-growth-approval.md
Plan review record: the review series .ai-playbook/reviews/2026-11-28-plan-review-answer-skill-authoring-r*.md (the highest rN is authoritative, including any residual-findings list)
Execution budget: 2.5h total, largest task 1h
Executed: yes (83b1d0e5b05a6018c1183d2b5a897642623c5225 pre-squash tip)

## Terms

- answer side: what happens after a question file exists: presenting it to the operator, recording the answer, routing the adjudication, and disposing the served file. The new skill owns it.
- intake side: when a question replaces a fix, what the question file must carry, and the mechanical checks. `agents/skills/root-cause/SKILL.md` keeps it.
- question file: a dated file under `docs/history/questions/` recording one operator decision, in the Question standard's shape.
- answer field: the `answer:` front-matter field holding the operator's words in double quotes.
- verbatim recording: copying the operator's reply word for word into the answer field; no paraphrase, no default.
- adjudication routing: sending an answer that decides blocked work to the record that needs it: the archived plan's rider section and the same-landing question-file deletion.
- rider section: the `## Disposition of question file` section an archived plan carries when its answer was recorded outside that plan's own archive step.
- disposal arm: the step that takes a served question file out of the open folder by the disposition rule.
- keep arm: the disposition that moves the file to `docs/history/questions/answered/`; standing approvals and policy answers take it.
- remove arm: the disposition that deletes the file; used only when the question made sense only inside the completed work and the answer stands verbatim in the archived plan, never for a file that approves machinery or that a surviving document cites; when unsure, keep.
- served: every document on the file's `for:` list either got what it needed or no longer exists.
- answered residue: an answered question file still standing in the open folder.
- dictionary first: a chat presentation opens with one plain line per project term, coined phrase, and identifier, before the document text.
- worked example: the six-question 2026-11-28 session, reconstructed from git history, that the skill text is validated against.
- corpus files: the six question files named in Task 6.
- byte-budget gate: `scripts/skill_text_budget.py`; the blocking single-read ceiling and the advisory per-file caps over every skill file.
- caps seed: the per-file cap entry the gate's ratchet mode writes for a new file: current bytes plus the larger of 25 percent or 8192 bytes, clamped to the single-read ceiling.
- tool-agnostic: describing behavior by intent ("ask the operator", "write to the file"), never naming an agent tool or agent type.
- work order: the operator-issued authoring prompt record this plan was authored from.
- lean check: the landing check that judges a `Resolution: lean` plan against the real diff.
- lint-question: `scripts/cause_check.py lint-question`, the mechanical question-file shape check.
- scattered homes: the six separate files that today carry the answer-side contract pieces.

## Why

The operator's answer-side question flow repeats in every question-bearing session, but no skill owns its stages: the presentation contract, the verbatim recording rule, the adjudication routing, and the disposal step each live in a different home, so sessions re-derive them every time. The disposal step is owned by no runtime surface at all, which is why answered files keep standing in the open folder (11 answered-residue files at this plan's commit, per `scripts/cause_check.py digest --repo .`; the eleventh is this plan's own approval question file, standing until its landing disposes it). One skill packages the flow the 2026-11-28 question session practiced end to end.

## Gist & Examples

TLDR: one skill owns the answer side of operator questions, so sessions stop re-deriving the presentation, recording, adjudication, and disposal contract from scattered homes; driving force simplicity + efficiency.

Before (today): a session reaches an ask condition, writes the question file per the intake standard, and then re-derives the answer-side contract from six scattered homes: the presentation layout from `agents/skills/root-cause/question-standard.md`, the dictionary-first and show-the-document rules from `docs/AGENTS.md` and the root `AGENTS.md` output bullet, the verbatim-recording convention from the question files themselves, the adjudication routing from the governor precedent, a compressed lifecycle summary in `docs/history/questions/README.md`, and the disposal from no home at all. The residue census of 2026-11-28 found answered files standing with unreachable disposal conditions; 11 answered-residue files stand today at this plan's commit.

After (this plan): the same session reads `agents/skills/answer/SKILL.md` and runs the four stages. Stage 1 presents the question dictionary-first, shows the full file text in the chat message, and keeps every option's cost or risk with one recommendation. Stage 2 records the operator's reply verbatim in the answer field. Stage 3 routes an answer that decides blocked work to the archived plan's rider section and the same-landing deletion. Stage 4 disposes the served file by the disposition rule the closeout duties own, and checks the digest view for answered residue. A session that wrote the file and ended unattended still ends with the file standing; when a later session presents it and the operator answers, Stages 2 to 4 run from the same skill.

Edge cases: an unattended session never presents a question and never fills the answer field; a file whose `for:` list still holds live entries stays open even though its answer is recorded (the plain-english corpus file); a file whose list emptied without disposal stands as answered residue the digest view reports and the next Stage-4 run disposes (the done-skill corpus file); a landing-blocked branch whose answer arrives after archive takes the rider route (the governor corpus file); the remove arm never deletes a file that approves machinery or that a surviving document cites.

## Outcome

A question-bearing session runs the operator's answer-side flow from one owned instruction file.

- The presentation, recording, adjudication, and disposal contract lives in one tool-agnostic skill file, and the scattered homes keep their own roles with pointers instead of duplicated duty text.
- Answered-file disposal runs as a named stage with a mechanical residue view, instead of being rediscovered each session.
- The new file's growth is priced at authoring: the byte-budget gate seeds its cap and the check stays clean.

Gate delta: none. The plan adds guidance text only: no new refusal class, hard gate, fence, protocol layer, or schema field, and no task condition that pauses dispatch or later work. The byte-budget caps table gains one seeded advisory entry for the new skill file; the Task-2 ratchet run is fleet-wide by design, so the same commit also carries its other SEEDED and LOWERED advisory rows on files outside this plan's surfaces, each recorded beside the task. The growth is priced by the operator's approval recorded in the Operator decision file and by that advisory seed; root-cause's interactive answer-side sentence is deleted in the same change as deduplication, not as an offset (the own-words sentence survives in root-cause by design, per the approval file's recorded rejection of the equal-byte branch). Removed refusals, checks, or fields: none.

Follow-up disposition: this plan's landing disposes its own approval question file at the archive (the Question-file closeout's keep arm); the ten remaining standing answered-residue files (11 at authoring) are disposed by the skill's own Stage-4 routing at its first live runs; no separate backlog item is filed, because the digest view reports any file the disposal arm misses and the skill owns the flow after landing.

## Assumptions

- assume the operator's work order approves the skill's net corpus growth; basis: the work order's work-type verdict and prompt (docs/history/prompts/plan/2026-11-28-answer-skill-authoring.md, admitted by ee95a352c on 2026-11-28 and delivered live to this authoring session), quoted verbatim in the Operator decision question file
- assume the four stages' content is the work order's scope paragraph (the flow the 2026-11-28 session practiced), not a redesign; basis: the origin row's Observed versus expected section
- assume root-cause keeps the intake side and the answer skill starts where a question file exists; basis: the origin row's scope paragraph and the work order's boundary verdict quoted in docs/history/questions/2026-11-28-answer-skill-net-growth-approval.md (its What happened framing of the work order: the new skill's boundary against the root-cause question standard; root-cause keeps the intake side); the operator's 2026-11-26 clean-separation answer (docs/history/questions/2026-11-26-investigate-stage2-seen-span-recurrence.md) is the analogous separation evidence for the investigate/root-cause pairing
- assume the worked-example corpus is the six question files verified in git history during this authoring session; basis: the creation, answer-recording, and disposition commits named in Task 6, each checked on disk
- Decision points requiring a grill: answer-skill net-growth routing: resolved by the operator's already-issued work order (source: docs/history/prompts/plan/2026-11-28-answer-skill-authoring.md, admitted ee95a352c, 2026-11-28; affected sections: the header Resolution and Operator decision lines, Assumptions, and the approval question file this plan lands with)

## Standing constraints

- Tool-agnostic skill text: the new SKILL.md describes behavior by intent and never names an agent tool, tool invocation, or agent type (the tool-agnostic design bullet in the root `AGENTS.md` Skill Design Guidelines).
- Repository-relative citations only: every path the skill text teaches is repo-relative; no absolute filesystem paths in any file this plan creates or edits.
- One-home mechanics: the skill cites the closeout and answer-recording duties in `agents/skills/plans/plan-lifecycle.md` and never restates their steps; `plan-lifecycle.md` is not edited.
- Land the rule, not the story: the skill text cites the origin row in at most one line and carries no incident narrative (the skill text anti-growth rules in the root `AGENTS.md`).
- Clear technical English: the skill text follows the hard rule in `docs/AGENTS.md` (ASD-STE100, Issue 9).

## Evaluation Criteria

**Quality dimensions:**
- correctness: the four stages match the practiced flow; the worked-example walk (Task 6) verifies each stage against its corpus files' git history
- consistency: every taught citation resolves to an existing repository path (V4); the skill text carries no tool-specific reference (V5); the approval question file passes lint-question (V3)
- growth: `python3 scripts/skill_text_budget.py --check` exits 0 with the caps seed recorded (V2); no ceiling-class breach, and no file this plan edits breaches its cap (the two pre-existing advisory breach rows the gate prints at authoring stay recorded, never blocking)
- catalog integrity: the README row matches the on-disk skill (V8); the hygiene scan exits 0 (V7)

**Done when:**
- `agents/skills/answer/SKILL.md` and `agents/skills/answer/LICENSE.txt` exist with the prescribed headings and carried lines (V1)
- The caps entry for `agents/skills/answer/SKILL.md` exists and the budget check passes (V2)
- root-cause hands off the answer side and question-standard points at the owner (V9); the README row is present (V8)
- The approval question file exists, names this plan in its `for:` list (V12), passes lint-question (V3), and carries the operator's directive verbatim
- The full Validation Commands block passes with `agents/skills/plans/plan-lifecycle.md` untouched (V10)

**Ship when:**
- The skill's first live question session confirms the taught flow needs no re-derivation. That evidence is reported by the session that runs the flow after landing; it is runtime evidence, not a repository checkable.

## Review Scope

**Explicit must-fix:** findings on these paths are always in scope (review and fix if valid):

**Production code:**
- `agents/skills/answer/SKILL.md` (Task 1) *(new)*
- `agents/skills/answer/LICENSE.txt` (Task 1) *(new)*
- `agents/skills/plans/integration-points.md` (Task 1)
- `scripts/skill_text_budget_caps.json` (Task 2)
- `agents/skills/root-cause/SKILL.md` (Task 3)
- `agents/skills/root-cause/question-standard.md` (Task 4)
- `docs/history/questions/README.md` (Task 4)
- `README.md` (Task 5)

**Landing artifacts (authored by this session, land with the plan, review-only):**
- `docs/history/questions/2026-11-28-answer-skill-net-growth-approval.md` *(new)*
- `docs/history/plans/2026-11-28-answer-skill-authoring.md` *(new, this file)*

**Plan-related extension:** implementation and review may change files not listed above. Treat a finding as in scope when it is **causally related to this plan**: it implements or completes a plan task, fixes a regression introduced by plan work, closes wiring or docs implied by an explicit must-fix change, or contradicts a contract the plan changed. If the link to the plan is weak or speculative, drop as out of scope with a one-line reason.

**Out of scope; reject unless plan-related:**
- `agents/skills/plans/plan-lifecycle.md`; reason: the disposal mechanics home; the skill cites it and Task 6 gates that it stays untouched (V10)
- `docs/history/questions/` files other than the approval question file and `docs/history/questions/README.md`; reason: the standing answered-residue files are disposed by the skill's Stage-4 routing after landing, not by this plan
- `agents/skills/maintenance/` templates; reason: the work order's scope names the four stages and their consumers, not the maintenance blueprints

## Validation Commands

Authoring-time record (rule 29): every pinned command below ran over the plan bytes before round 1. Results: `bash scripts/check-no-em-dash.sh touched` passed (exit 0) over the authoring tree including this plan file; `bash scripts/scan-public-hygiene.sh` passed (exit 0, OUTCOME: pass); `bash -n` over this block passed; `python3 scripts/plan_readiness.py --pre-round docs/history/plans/2026-11-28-answer-skill-authoring.md` passed (exit 0, OUTCOME: pass). RED at authoring by design: V1, V5, V6, V8, and V9 (their target files are created or edited by the tasks: the skill files, the README row, and the hand-off wiring; the block's own V6 line exits 2 at authoring because the two answer/ files do not exist yet, and the `touched` invocation is the authoring evidence for that gate). GREEN at authoring: V2 and V3 pass on the current tree (V2 is the Task-1/Task-2 boundary gate: once the skill file exists without a caps entry, V2 reports the caps gap until Task 2 seeds it); V4 passes vacuously (the skill file does not exist yet, so its sweep runs over an empty path list); V10 passes with `BASE` at the authoring head because no task has committed yet; V11 and V12 pass on the landing artifacts and corpus pins that already exist; V7 passes. The seed value pinned in Task 2 is derived at seed time from the on-disk byte count of `agents/skills/answer/SKILL.md` (margin rule: bytes plus the larger of 25 percent or 8192, clamped to the single-read ceiling); an execution-time mismatch is source drift, re-pinned through a plan correction, never by editing landed text.

Run from the repository root (the placement root this plan lands in). `BASE` is the commit recorded at execution start, before the first task commit.

```bash
REPO="$(git rev-parse --show-toplevel)" || exit 1
cd "$REPO" || exit 1

# V1: the skill files exist with the prescribed skeleton and carried lines.
test -f agents/skills/answer/SKILL.md || { echo "FAIL V1: missing agents/skills/answer/SKILL.md"; exit 1; }
test -f agents/skills/answer/LICENSE.txt || { echo "FAIL V1: missing agents/skills/answer/LICENSE.txt"; exit 1; }
grep -q "^name: answer" agents/skills/answer/SKILL.md || { echo "FAIL V1: frontmatter name"; exit 1; }
for h in "## When this skill runs" "## Stage 1: Present the question" "## Stage 2: Record the answer" "## Stage 3: Route the adjudication" "## Stage 4: Dispose the served file" "## Integration Points"; do
  grep -qF "$h" agents/skills/answer/SKILL.md || { echo "FAIL V1: missing heading: $h"; exit 1; }
done
v1flat="$(tr '\n' ' ' < agents/skills/answer/SKILL.md | tr -s ' ')"
for s in \
  "Open the message with the dictionary: every project term, coined phrase, and identifier gets one plain line before the question text." \
  "Show the full question file in the chat message; a path alone is not a presentation." \
  "Only the operator's own words fill the answer field, in double quotes." \
  "An unattended session never presents a question and never fills the answer field." \
  "The deletion mechanics live in agents/skills/plans/plan-lifecycle.md; this skill routes and never restates them." \
; do
  n="$(printf '%s' "$v1flat" | grep -oF "$s" | wc -l)"
  test "$n" -eq 1 || { echo "FAIL V1: carried line count $n for: $s"; exit 1; }
done
for s in \
  "ask the operator" \
  "operator question" \
  "record the answer" \
  "dispose the question file" \
; do
  grep -qF "$s" agents/skills/answer/SKILL.md || { echo "FAIL V1: missing trigger phrase: $s"; exit 1; }
done
v1desc="$(awk 'c==1 && /^description: /{sub(/^description: /,""); print; exit} /^---$/{c++}' agents/skills/answer/SKILL.md)"
test -n "$v1desc" || { echo "FAIL V1: empty description line"; exit 1; }
test "${#v1desc}" -le 1024 || { echo "FAIL V1: description exceeds 1024 characters"; exit 1; }
printf '%s' "$v1desc" | grep -q 'adjudicate' || { echo "FAIL V1: description missing the adjudicate stage"; exit 1; }
printf '%s' "$v1desc" | grep -q 'dispose' || { echo "FAIL V1: description missing the dispose stage"; exit 1; }
printf '%s' "$v1desc" | grep -q 'question file' || { echo "FAIL V1: description missing the entry condition"; exit 1; }
grep -qE '^description: [^>]' agents/skills/answer/SKILL.md || { echo "FAIL V1: folded description shape"; exit 1; }

# V2: the byte-budget gate is clean and the new file's cap is seeded.
v2out="$(python3 scripts/skill_text_budget.py --check)"; v2rc=$?
printf '%s\n' "$v2out"
test "$v2rc" -eq 0 || { echo "FAIL V2: budget check exit $v2rc"; exit 1; }
printf '%s\n' "$v2out" | tail -1 | grep -q "OUTCOME: pass" || { echo "FAIL V2: no pass outcome line"; exit 1; }
if printf '%s\n' "$v2out" | grep -q "answer/SKILL.md has no caps entry"; then echo "FAIL V2: caps entry missing"; exit 1; fi

# V3: the approval question file passes the mechanical shape check.
python3 scripts/cause_check.py lint-question docs/history/questions/2026-11-28-answer-skill-net-growth-approval.md || { echo "FAIL V3: lint-question"; exit 1; }

# V4: every taught repository path in the skill text exists.
v4tmp="$(mktemp -d)"
grep -oE '`[^`]+`' agents/skills/answer/SKILL.md | tr -d '`' | sort -u > "$v4tmp/paths.txt"
v4fail=0
while IFS= read -r p; do
  case "$p" in
    *" "*|*$'\t'*) continue ;; # a command or phrase span, not a path
    docs/*|agents/*|scripts/*|projects/*)
      test -e "$REPO/$p" || { echo "FAIL V4: taught path missing: $p"; v4fail=1; } ;;
  esac
done < "$v4tmp/paths.txt"
rm -rf "$v4tmp"
test "$v4fail" -eq 0 || exit 1

# V5: the skill text is tool-agnostic (three-way exit split per rule 10).
v5rc=0
grep -nE 'AskUserQuestion|general-purpose|claude-code-guide|the Write tool|the Edit tool|the Bash tool|the Task tool|the Grep tool|the Glob tool|the Read tool' agents/skills/answer/SKILL.md || v5rc=$?
if [ "$v5rc" -eq 0 ]; then echo "FAIL V5: tool-specific reference found"; exit 1; fi
if [ "$v5rc" -ge 2 ]; then echo "FAIL V5: sweep tool error rc $v5rc"; exit 1; fi

# V6: no em dash in any file this plan creates or edits (baselines verified clean at authoring: the six edited files carry zero em dashes on the authoring head; the created answer files are new bytes, and their copy source agents/skills/plans/LICENSE.txt carries zero).
CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file agents/skills/answer/SKILL.md agents/skills/answer/LICENSE.txt agents/skills/root-cause/SKILL.md agents/skills/root-cause/question-standard.md docs/history/questions/README.md agents/skills/plans/integration-points.md scripts/skill_text_budget_caps.json README.md docs/history/questions/2026-11-28-answer-skill-net-growth-approval.md || { echo "FAIL V6: em dash found"; exit 1; }

# V7: public hygiene.
bash scripts/scan-public-hygiene.sh || { echo "FAIL V7: hygiene"; exit 1; }

# V8: the README catalog row exists.
grep -qF '| `answer` | `agents/skills/answer/SKILL.md` |' README.md || { echo "FAIL V8: README row"; exit 1; }
grep -A1 '^| `root-cause` |' README.md | sed -n '2p' | grep -qF '| `answer` |' || { echo "FAIL V8: answer row not directly after the root-cause row"; exit 1; }

# V9: the handoff wiring exists.
grep -qF '**answer:**' agents/skills/root-cause/SKILL.md || { echo "FAIL V9: root-cause bullet"; exit 1; }
grep -qF 'agents/skills/answer/SKILL.md' agents/skills/root-cause/SKILL.md || { echo "FAIL V9: root-cause pointer"; exit 1; }
grep -qF 'agents/skills/answer/SKILL.md' agents/skills/root-cause/question-standard.md || { echo "FAIL V9: question-standard pointer"; exit 1; }
grep -qF 'agents/skills/answer/SKILL.md' docs/history/questions/README.md || { echo "FAIL V9: questions README pointer"; exit 1; }
grep -qF 'agents/skills/answer/SKILL.md' agents/skills/plans/integration-points.md || { echo "FAIL V9: integration-points consumer entry"; exit 1; }
v9flat="$(tr '\n' ' ' < agents/skills/root-cause/SKILL.md | tr -s ' ')"
v9qflat="$(tr '\n' ' ' < agents/skills/root-cause/question-standard.md | tr -s ' ')"
# The negative pin greps an in-memory variable over stdin, so rule 10's tool-error class cannot arise here; a missing or unreadable target file still fails the survivor pins below.
printf '%s' "$v9flat" | grep -qF 'In an interactive session, ask in chat with the same layout' && { echo 'FAIL V9: the old interactive how-to-ask sentence still stands'; exit 1; }
printf '%s' "$v9flat" | grep -qF 'In an unattended session, write the question file' || { echo 'FAIL V9: unattended-session survivor missing'; exit 1; }
printf '%s' "$v9flat" | grep -qF "Only the operator's own words fill" || { echo 'FAIL V9: own-words survivor missing'; exit 1; }
printf '%s' "$v9flat" | grep -qF 'An unattended run never writes it, and never fills it with a default.' || { echo 'FAIL V9: never-write-default survivor missing'; exit 1; }
printf '%s' "$v9qflat" | grep -qF '(prune dead entries; dispose when the list holds no entries)' || { echo 'FAIL V9: question-standard duty sentence not intact'; exit 1; }

# V10: the disposal mechanics home is untouched by this change (BASE recorded at execution start).
: "${BASE:?FAIL V10: BASE is not set (record it at execution start)}"
git rev-parse --verify --quiet "${BASE}^{commit}" || { echo "FAIL V10: BASE does not resolve: $BASE"; exit 1; }
v10diff="$(git diff --name-only "$BASE"..HEAD -- agents/skills/plans/plan-lifecycle.md)" || { echo "FAIL V10: git diff failed"; exit 1; }
if printf '%s\n' "$v10diff" | grep -q .; then echo "FAIL V10: plan-lifecycle.md changed"; exit 1; fi

# V11: the worked-example corpus, pinned to immutable git-history and archived bytes.
grep -qF '## Disposition of question file' docs/history/plans/completed/2026-11-26-governor-constrained-defer-doctrine-conflict-completed.md || { echo "FAIL V11: governor rider"; exit 1; }
grep -qF '"Keep the fourth file (Recommended)"' docs/history/plans/completed/2026-11-26-governor-constrained-defer-doctrine-conflict-completed.md || { echo "FAIL V11: governor answer"; exit 1; }
test ! -e docs/history/questions/2026-11-28-governor-constrained-lean-check-fourth-file.md || { echo "FAIL V11: governor file standing"; exit 1; }
test -f docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md || { echo "FAIL V11: work-conservation move"; exit 1; }
grep -q 'answer: "Indefinite operation approved' docs/history/questions/answered/2026-11-28-indefinite-carrier-work-conservation.md || { echo "FAIL V11: work-conservation answer"; exit 1; }
test -f docs/history/questions/answered/2026-11-28-question-file-disposal-net-growth.md || { echo "FAIL V11: disposal move"; exit 1; }
grep -qF 'answer: "All three (Recommended)"' docs/history/questions/answered/2026-11-28-question-file-disposal-net-growth.md || { echo "FAIL V11: disposal answer"; exit 1; }
test ! -e docs/history/questions/2026-11-28-execute-plan-long-command-liveness.md || { echo "FAIL V11: liveness file standing"; exit 1; }
grep -qF '"sure"' docs/history/plans/completed/2026-11-28-execute-plan-implement-template-long-command-liveness.md || { echo "FAIL V11: liveness answer verbatim"; exit 1; }
git show 0df6ec30f:docs/history/questions/2026-11-28-plain-english-checks-net-growth.md | grep -q 'answer: "Two checks' || { echo "FAIL V11: plain-english answer"; exit 1; }
git show 360cde4c1:docs/history/questions/2026-11-28-done-skill-recurrence-adjudication.md | grep -qF 'answer: "Change one sentence (Recommended)"' || { echo "FAIL V11: done-skill answer"; exit 1; }

# V12: the approval question file names this plan.
grep -qF 'docs/history/plans/2026-11-28-answer-skill-authoring.md' docs/history/questions/2026-11-28-answer-skill-net-growth-approval.md || { echo "FAIL V12: for-list entry"; exit 1; }

echo "VALIDATION: all gates pass"
```

### Task 1: Create the answer skill

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/answer/SKILL.md` *(new)*
- `agents/skills/answer/LICENSE.txt` *(new)*
- `agents/skills/plans/integration-points.md`

- [x] Create `agents/skills/answer/SKILL.md` with front matter `name: answer` and a description of at most 1024 characters on one front-matter line that names the four stages (present, record, adjudicate, dispose), the entry condition (a question file exists for the operator), and the trigger phrases ("ask the operator", "operator question", "record the answer", "dispose the question file"), followed by these headings as exact lines: `## When this skill runs`, `## Stage 1: Present the question`, `## Stage 2: Record the answer`, `## Stage 3: Route the adjudication`, `## Stage 4: Dispose the served file`, `## Integration Points` [class: IMPLEMENTATION_REQUIRED]
- [x] Carry these exact lines, each exactly once in the file (the V1 carried-line gate counts them):

```text
Open the message with the dictionary: every project term, coined phrase, and identifier gets one plain line before the question text.
Show the full question file in the chat message; a path alone is not a presentation.
Only the operator's own words fill the answer field, in double quotes.
An unattended session never presents a question and never fills the answer field.
The deletion mechanics live in agents/skills/plans/plan-lifecycle.md; this skill routes and never restates them.
```

- [x] Write `## When this skill runs` as the entry condition: a question file exists for the operator and the session is about to present it, or an answer was just recorded; an unattended session never presents and never fills the answer field, and Stages 3 and 4 still route when the answer already exists; the intro cites the origin row in one line (docs/history/backlog/2026-11-28-answer-skill-operator-question-flow.md) and states that root-cause keeps the intake side [class: IMPLEMENTATION_REQUIRED]
- [x] Write Stage 1 as the presentation contract: read the question file whole and follow the Question standard's section order (cite `agents/skills/root-cause/question-standard.md`); the dictionary-first carried line; the show-the-document carried line, citing the root `AGENTS.md` output bullet that names agent_workflow_guidelines.md section 69; follow the Clear technical English hard rule citing `docs/AGENTS.md`; every option keeps its cost or risk with the recommendation first and one reason; ask for the choice one question at a time [class: IMPLEMENTATION_REQUIRED]
- [x] Write Stage 2 as the recording contract: the verbatim-recording carried line; copy the operator's chat reply into the answer field word for word, never paraphrased, never a default; state that recording carries the Answer-recording disposition duty of `agents/skills/plans/plan-lifecycle.md` by reference, which Stage 4 routes [class: IMPLEMENTATION_REQUIRED]
- [x] Write Stage 3 as the adjudication routing: when the operator's answer decides work a landing or review blocked (for example a refused lean check), route the answer to the rider section and the same-landing disposal the Question-file closeout bullet of `agents/skills/plans/plan-lifecycle.md` owns (route, never restate what the section carries or when the disposal fires); cite the governor precedent in one line (docs/history/plans/completed/2026-11-26-governor-constrained-defer-doctrine-conflict-completed.md) [class: IMPLEMENTATION_REQUIRED]
- [x] Write Stage 4 as the disposal routing: the mechanics carried line; cite the Question-file closeout bullet of `agents/skills/plans/plan-lifecycle.md` as the mechanics owner and run whichever disposition arm it selects for the served file (route, never restate the arms' conditions); check `scripts/cause_check.py digest --repo .` for answered residue standing in the open folder and route each standing file through the disposal condition the closeout and answer-recording duties carry [class: IMPLEMENTATION_REQUIRED]
- [x] Write `## Integration Points` naming root-cause (provider of the intake side; hands the answered question over to this skill), the Question-file closeout and Answer-recording disposition duties in `agents/skills/plans/plan-lifecycle.md` (mechanics owner; this skill routes and never restates), and the digest view of `scripts/cause_check.py` (the answered-residue report), each with the hand-off direction [class: IMPLEMENTATION_REQUIRED]
- [x] Copy `agents/skills/plans/LICENSE.txt` to `agents/skills/answer/LICENSE.txt` unchanged [class: IMPLEMENTATION_REQUIRED]
- [x] Add one consumer entry to `agents/skills/plans/integration-points.md` naming `agents/skills/answer/SKILL.md` as the consumer of the Question-file closeout and Answer-recording disposition duties: the answer skill routes and never restates them, and edits to either side carry the sync obligation [class: IMPLEMENTATION_REQUIRED]
- [x] Run V1's checks (frontmatter name, the six headings, the carried-line counts, the trigger phrases, the description line) → a faithful Task 1 satisfies V1; the full block stays red at this stage by design: V2 reports the caps gap until Task 2 seeds the cap, V8 and V9 wait for Tasks 3 to 5 (stage-scoped interim validation, rule 16) [class: REPOSITORY_TEST]
- [x] Commit: `skills: add the answer skill for the operator question flow` [class: IMPLEMENTATION_REQUIRED]

### Task 2: Seed the byte-budget cap for the new skill file

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `scripts/skill_text_budget_caps.json`

- [x] Run `python3 scripts/skill_text_budget.py --ratchet` → expect `SEEDED: agents/skills/answer/SKILL.md cap <N>` where N is the file's on-disk byte count plus the larger of 25 percent or 8192, clamped to the single-read ceiling; record N beside this item with its derivation (bytes measured, margin rule); the ratchet runs fleet-wide, so record every other `SEEDED` and `LOWERED` row it prints beside this item too, and let them ride this task's commit [class: IMPLEMENTATION_REQUIRED]
- [x] Run `python3 scripts/skill_text_budget.py --check` → expect exit 0, a final `OUTCOME: pass` line, no ceiling-class breach, no `CAPS GAP` line naming `agents/skills/answer/SKILL.md`, and no `BREACH (advisory)` row naming a file this plan edits [class: REPOSITORY_TEST]
- [x] Commit: `chore: seed and ratchet the byte-budget caps` [class: IMPLEMENTATION_REQUIRED]

### Task 3: root-cause hands the answer side over

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/root-cause/SKILL.md`

- [x] Add one Integration Points bullet for the answer skill, after the existing `plans:` bullet, in the exact shape of the file's other bullets: the answer skill is the consumer of the intake side this skill provides; when a question file exists, the presentation, the verbatim answer recording, the adjudication routing, and the disposal are owned by `agents/skills/answer/SKILL.md`; this skill keeps the Question standard, the recurrence rule, and the mechanical checks [class: IMPLEMENTATION_REQUIRED]
- [x] Replace the How-to-ask interactive sentence with the hand-off pointer: the sentence beginning "In an interactive session, ask in chat with the same layout" becomes one sentence directing the interactive presentation and recording to `agents/skills/answer/SKILL.md`; these three sentences survive verbatim: "In an unattended session, write the question file...", "Only the operator's own words fill `answer:`.", and "An unattended run never writes it, and never fills it with a default." [class: IMPLEMENTATION_REQUIRED]
- [x] Run the V9 checks scoped to this task's file (the `**answer:**` bullet, the root-cause pointer, the old-sentence absence pin, and the survivor pins) plus the V2 budget check directly → both pass; V9's question-standard checks wait for Task 4 and the full block still exits at FAIL V8 until Task 5 (stage-scoped interim validation, rule 16) [class: REPOSITORY_TEST]
- [x] Commit: `skills: root-cause hands the answer side to the answer skill` [class: IMPLEMENTATION_REQUIRED]

### Task 4: question-standard and the questions README point at the answer-side owner

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `agents/skills/root-cause/question-standard.md`
- `docs/history/questions/README.md`

- [x] Extend the `answer:` bullet's last sentence: after the duty sentence that ends "dispose when the list holds no entries)." and its closing parenthesis, add one sentence directing the presentation, the recording, the adjudication routing, and the disposal to `agents/skills/answer/SKILL.md`, keeping the existing duty sentence intact [class: IMPLEMENTATION_REQUIRED]
- [x] Extend the `## Lifecycle` section of `docs/history/questions/README.md` with one sentence directing the presentation, the recording, the adjudication routing, and the disposal to `agents/skills/answer/SKILL.md` (the same hand-off the question-standard bullet teaches) [class: IMPLEMENTATION_REQUIRED]
- [x] Run V9's question-standard checks (the pointer and the preserved duty-sentence pin), the questions-README pointer check, and the V2 budget check directly → pass; the full block still exits at FAIL V8 until Task 5 (stage-scoped interim validation, rule 16) [class: REPOSITORY_TEST]
- [x] Commit: `skills: question-standard and the questions README point at the answer skill` [class: IMPLEMENTATION_REQUIRED]

### Task 5: README catalog row

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:
- `README.md`

- [x] Add one row to the README skill catalog table, directly after the `root-cause` row, matching that table's column shape: the skill name `answer`, the path `agents/skills/answer/SKILL.md`, a one-line description of the four stages, and a notes cell naming the dictionary-first presentation, the verbatim recording, the closeout-duty routing, and the digest residue check; the row's opening two cells match the literal the V8 gate pins [class: IMPLEMENTATION_REQUIRED]
- [x] Run the full Validation block → expect every gate pass [class: REPOSITORY_TEST]
- [x] Commit: `docs: add the answer skill to the README catalog` [class: IMPLEMENTATION_REQUIRED]

### Task 6: Worked-example validation walk

Context surface: the plan's Terms, this task, and `## Standing constraints`; referenced, never restated.

Files:

- (review-only; the walk reads corpus files and runs the block; it changes nothing)

- [x] Walk Stage 1 against the corpus: each corpus file's `## Options` section carries every option's cost or risk with the recommended option first and one reason, and the section order matches the Question standard; the skill's dictionary-first and show-the-document carried lines match the presentation contract the session practiced [class: REPOSITORY_TEST]
- [x] Walk Stage 2 against the corpus: all six corpus files' answer fields hold the operator's words in double quotes, including the work-conservation answer and the one-word liveness answer; the skill's verbatim-recording line matches that practice [class: REPOSITORY_TEST]
- [x] Walk Stage 3 against the corpus: the governor corpus file's answer routed a landing-blocked branch; the archived governor plan carries the rider section with the verbatim answer and the deciding commit (V11 pins both), and landing e84730423 deleted the question file in the same change as the governor class edit [class: REPOSITORY_TEST]
- [x] Walk Stage 4 against the corpus: the two keep-arm moves sit in `docs/history/questions/answered/` (work-conservation, disposal); the liveness file's answer stands verbatim in its archived plan (remove arm, V11 pins it); the plain-english file stands because its `for:` list still holds live entries; the done-skill file stands as answered residue with an emptied list; `python3 scripts/cause_check.py digest --repo .` reports the answered residue (11 files at authoring time, 2026-11-28, this plan's own approval file included; at execution, list the delta against the authoring count and confirm each changed file is one of: disposed since authoring, newly answered since authoring, or the approval file itself); the skill's Stage-4 text routes each case to the same disposition rule the closeout duties own [class: REPOSITORY_TEST]
- [x] Run the full Validation Commands block → expect every gate pass, including V10 with the BASE recorded at execution start [class: REPOSITORY_TEST]
- [x] Record the walk outcome and the digest line observed beside this task in the execution record [class: REPOSITORY_TEST]

The six corpus files and their anchors: 2026-11-28-governor-constrained-lean-check-fourth-file.md (created 56b7642ac, answered 487337e1a, deleted in landing e84730423 with the rider in the archived governor plan), 2026-11-28-indefinite-carrier-work-conservation.md (created 475bcb36e, answered interactively, keep-arm move 367f4d7fc), 2026-11-28-question-file-disposal-net-growth.md (created with the answer in 12816eeae, keep-arm move), 2026-11-28-execute-plan-long-command-liveness.md (created with the answer "sure" in 17a5ec6ff, deleted at plan archive 78dd8aecd with the answer verbatim in the archived plan), 2026-11-28-plain-english-checks-net-growth.md (created with the answer in 0df6ec30f, still standing with a live `for:` list), 2026-11-28-done-skill-recurrence-adjudication.md (created e5385edf4, answered 360cde4c1, standing as answered residue with an emptied list).

## Disposition of migrated backlog items

- docs/history/backlog/2026-11-28-answer-skill-operator-question-flow.md: completed by this plan (deleted in this plan's execution landing rider, 2026-11-29); the answer-side flow this row observed is owned by agents/skills/answer/SKILL.md, landed by this plan.
- docs/history/backlog/2026-11-28-answer-skill-authoring-entry-checker-violations.md: stranded and disposed in the same rider (its repair target, the work-order prompt entry, was consumed at authoring commit 4b65c0b62; the underlying entry-shape concern was validated by the r1-r3 plan-review chain and the operator's recorded approval), so the row could never execute as written.

## Disposition of question file

- Resolution: operator
- Operator decision file: docs/history/questions/answered/2026-11-28-answer-skill-net-growth-approval.md (keep arm at this plan's archive; it approves machinery, so the keep arm applies)
- Operator's answer (verbatim from the answer field): "Author a plan for the new `agents/skills/answer/` directory: SKILL.md with the four stages above plus LICENSE.txt per the guidelines; keep the main SKILL.md tool-agnostic (describe asking the operator, never name specific agent tools); verify the skill text against the byte-budget gate and price the growth; validate with the six-question 2026-11-28 session as the worked example (the six question files in git history are the corpus); keep every taught citation repository-relative."
- Deciding commit: 4b65c0b62 (created the approval question file carrying the operator's verbatim answer)
