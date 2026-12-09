# Plan: Name the codex unrecognized-shape skip in the coverage line

Backlog origins (scope of record):
- docs/history/backlog/2026-12-07-session-rem-codex-adapter-residual-skip.md

Driving force: automation
Surface: agents/skills/session-rem/scripts/session_digest.py and agents/skills/session-rem/tests/test_codex_adapter.py.
Fix level: cause
Triggers: T1 yes, T2 no, T3 no, T4 no
Resolution: operator
Operator decision: docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md
Cause evidence: the origin row above
Machinery admission: witness docs/history/questions/answered/2026-12-04-operator-question-frequency-standing-defaults.md. The standing default settles the small priced net growth ask. Expected catch frequency: each unrecognized-shape skip the daily pass records. False-positive cost: one longer coverage line per run. Review date 2027-03-08.
Gate delta: none. The enrichment is report-only output text. No gate, validator posture change, receipt, seal, pin, or ledger is added or promoted.
Plan review record: the review series .ai-playbook/reviews/2026-12-09-plan-review-session-rem-codex-adapter-residual-skip-r*.md. The highest rN is authoritative, including any residual-findings list.
Execution budget: 0.5h total, largest task 0.5h
Executed: yes (6a73d1ceffc94b068c7582383d98d0e655ecf6ff)

## Terms

- Notes channel: the optional notes list read_store passes into an adapter. Its items land in StoreOutcome.degraded and ride the coverage line.
- Unrecognized-shape skip: a session dropped because its records no longer match the adapter shape, counted in the skipped field.
- Coverage line: the per-store line() text in digest.md, mirrored in coverage.json through the line field.
- Citation convention: the pass names a Codex session by its rollout file name inside the store.

## Why

The 2026-12-05 adapter fix ended the all-sessions-skipped state (landing b3b020686). Each later window still skips exactly one Codex session on unrecognized shape. The coverage line carries a bare count with no identifier or deviating field. The skip site increments a counter and discards the `_CodexShapeError`. That message already names the rollout file and the first mismatching field or record kind. Naming the residual kind needs a raw-store read the skill's hard gates forbid. The fix therefore surfaces what the reader already saw inside its own gates.

## Gist & Examples

TLDR: the codex adapter's unrecognized-shape skip note rides the existing notes channel into the coverage line. The note names the rollout file and the first mismatching field, so the next diagnosis runs inside the reader's gates (driving force: automation).

Before: the codex skip site increments a counter and discards the exception. The line reads `codex: N sessions skipped on unrecognized shape` with no identifier or field, so the residual record kind cannot be followed.

After: the skip site appends the exception message to the notes channel when the caller passes one. The runner passes a fresh list for codex beside zcode. The line keeps the count phrase and adds the note text naming the rollout file and the mismatching field. The same text rides the existing line field in `coverage.json`. The notes=None default keeps every existing call byte-identical.

Edge cases: several skips in one window record one note per skipped session, in store scan order. An all-clean window leaves the notes list empty and the line unchanged. A caller passing no notes keeps the bare-count behavior byte-identical. The note text is the adapter's own raise text, never a raw-store read.

## Outcome

The daily pass names what it skips. The next diagnosis runs inside the reader's gates.

## Assumptions

- Every `_CodexShapeError` raise site already embeds the rollout file name in its message. The eleven raise sites at lines 689 through 802 of session_digest.py were verified to carry `{path_name}`.
- The notes-to-degraded flow in read_store and line() is existing behavior, so no StoreOutcome schema change is needed.
- as_coverage() needs no new key, because the enriched text rides the existing line field.

Decision points requiring a grill: none remain.

## Standing constraints

- The raw-store read gates stay unchanged.
- The zcode and claude-code adapters keep their current signatures and behavior.
- No new gate, validator posture change, receipt, seal, pin, or ledger.
- Never push to origin.

## Evaluation Criteria

**Quality dimensions:** exact line replacements. The note text is the adapter's own raise text. The pins cover the skip path, the multi-skip path, the clean path, and the default path.

**Done when:**

- read_codex accepts an optional notes list and the skip site appends the exception message to it when the caller passes one.
- The runner passes a fresh notes list for codex beside zcode, and the comment names both channels.
- New fixture tests pin the enriched line on the skip path. They also pin the untouched notes list on the clean path and the bare line under the notes=None default. A fifth test pins one note per skipped session in store scan order.
- The full focused suite for the digest and adapters passes, and the validation commands pass.

**Ship when:** none; every condition above is repository-verifiable at landing.

## Review Scope

- agents/skills/session-rem/scripts/session_digest.py
- agents/skills/session-rem/tests/test_codex_adapter.py

## Tasks

### Task 1: route the codex shape-skip note through the notes channel (0.5h)

Replacement 1, `agents/skills/session-rem/scripts/session_digest.py:823`, the signature line:

- old: `def read_codex(path: Path, start: datetime, end: datetime) -> tuple[list, int, int, int, int]:`
- new: `def read_codex(path: Path, start: datetime, end: datetime, notes: list | None = None) -> tuple[list, int, int, int, int]:`

Replacement 2, the same function's docstring, after the `_StoreUnreadable` sentence (currently line 833):

- new sentence appended inside the docstring: `An optional notes list receives one message per skipped session, naming the rollout file and the first mismatching field or record kind; each note rides the store's coverage line.`

Replacement 3, `agents/skills/session-rem/scripts/session_digest.py:856-860`, the skip site:

- old:

```python
        except _CodexShapeError:
            # the session is skipped on shape, but its oversize lines still count
            skipped += 1
            oversize += oversize_box[0]
            continue
```

- new:

```python
        except _CodexShapeError as exc:
            # the session is skipped on shape, but its oversize lines still count
            if notes is not None:
                notes.append(str(exc))
            skipped += 1
            oversize += oversize_box[0]
            continue
```

Replacement 4, `agents/skills/session-rem/scripts/session_digest.py:2038-2040`, the runner:

- old:

```python
            # The zcode adapter's tool_usage degradation note flows to the
            # coverage line; other adapters take no notes channel.
            notes: list = [] if agent == "zcode" else None
```

- new:

```python
            # The zcode adapter's tool_usage degradation note and the codex
            # adapter's unrecognized-shape skip note flow to the coverage line;
            # the claude-code adapter takes no notes channel.
            notes: list = [] if agent in ("zcode", "codex") else None
```

Replacement 5, `agents/skills/session-rem/tests/test_codex_adapter.py`, a new `CoverageNoteTests(CodexFixtureCase)` class inserted after the `FailOpenTests` class ends, with five tests:

1. `test_shape_skip_note_names_rollout_and_field`: one good rollout and one rollout whose line is not JSON. Read through `sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END, notes)` with a fresh list. Assert the list holds one note containing the bad rollout's file name and `rollout line is not JSON`. Assert `outcome.line()` contains that note text after the count phrase. Assert the skipped count stays 1.
2. `test_notes_channel_empty_on_clean_store`: two good rollouts; the notes list passed through the same read stays empty, and the line carries no note text.
3. `test_notes_none_default_keeps_line_bare`: the same shape-broken fixture as test 1. Read without a notes argument. Assert the line equals the bare count phrase exactly, byte-identical to today's expectation.
4. `test_runner_digest_line_carries_the_note`: the same shape-broken fixture; run `run_main(self.digest_argv())`; assert exit 0 and that `self.digest_text()` contains the note text naming the bad rollout's file name.
5. `test_multi_skip_notes_one_per_session_in_scan_order`: two shape-broken rollouts, one whose line is not JSON and one whose first record is not `session_meta`. Read through `sd.read_store("codex", self.sessions, sd.read_codex, WINDOW_START, WINDOW_END, notes)` with one fresh list. Assert the list holds exactly two notes in store scan order (sorted rollout paths), the first naming the rollout that sorts first. Assert `outcome.line()` contains both note texts. Assert the skipped count stays 2.

No other file changes. The existing assertions in `test_unrecognized_shapes_counted_with_exit_zero` and `test_session_digest.py` coverage-line tests stay green. Every direct call site keeps `notes=None`. The one call site that changes (the runner, for codex) only appends note text after the count phrase. Exact-equality assertions are built without notes or from hand-built outcomes, so they never evaluate that changed text.

## Validation Commands

- `PATH="$HOME/.agents/venvs/ai-playbook-test/bin:$PATH" scripts/py_guard.sh python3 -m pytest agents/skills/session-rem/tests/test_codex_adapter.py agents/skills/session-rem/tests/test_session_digest.py -q`
- `python3 scripts/skill_text_budget.py --check`
- `CHECK_NO_EM_DASH_ALL=1 bash scripts/check-no-em-dash.sh file docs/history/plans/2026-12-09-session-rem-codex-adapter-residual-skip.md`
- `python3 scripts/check_sentence_length.py docs/history/plans/2026-12-09-session-rem-codex-adapter-residual-skip.md`
- `bash ~/.ai-playbook/scripts/scan-public-hygiene.sh`
