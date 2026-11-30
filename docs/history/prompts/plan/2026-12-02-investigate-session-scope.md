## investigate-session-scope

Added: 2026-12-02

Work-type verdict: Plan-worthy. The maintenance Ad-hoc backlog arm excludes this shared skill contract edit. The remedy changes how investigate chooses between the session and corpus scopes. The recurrence count independently sends the item to the plan lane.

Origins: docs/history/backlog/2026-11-27-investigate-no-anchor-invocation.md

Cause check: Seen 19 on the investigate skill, excluding the origin. Why chain: an explicit current-session request supplies scope but may supply no backlog path. The skill describes a corpus entry and anchored work, but never maps the current-session scope to the inputs the anchored path accepts. The caller must choose between stopping and considering unrelated backlog items. Level: cause. Self-made: the skill's corpus and Boundary paragraphs set the branching contract. Delete option: delete the implied whole-backlog fallback for this request, while retaining the explicit corpus path. Triggers: T1 yes, T2 no, T3 no, T4 no. Resolution: lean. Cause evidence: agents/skills/investigate/SKILL.md:10, agents/skills/investigate/SKILL.md:25, and cf91f1061. Lean claim: no new machinery, harness non-test line delta <= 0.

Roster: the origin stands alone. The prompt-entry word-rule item shares a file but concerns emitted prose. The recurrence concerns which inputs can enter the workflow. No open plan or prompt covers this origin.

Scope and alternatives considered: keeping an implicit whole-backlog fallback allows unrelated writes. Stopping every time would discard eligible captures from the requested session. A transcript scanner or new session ledger has no demonstrated benefit here because learn already captures eligible issues. Narrowing the existing entry-scope language distinguishes the two intended modes and uses the existing anchored path.

Prompt:

Use the plans skill to author a small text replacement for the existing Corpus-level invocation and Boundary paragraphs in `agents/skills/investigate/SKILL.md`. Bind the corpus path to an explicit backlog-wide request. An explicit current-session request uses only eligible backlog rows captured or substantively updated from that session by the existing learn workflow. Apply the existing anchored investigation to those rows. If none are available, report that there is no eligible session item and finish without routing anything. Leave explicit named items, the explicitly requested corpus census, and maintenance's existing anchored invocation with their current semantics.

Reuse the existing learn capture and deduplication steps. Replace ambiguous routing prose rather than adding a section, check, transcript reader, or record. Before authoring, measure the proposed replacement against the existing text. Replay an explicitly named item, an explicitly requested corpus pass, a current session with fresh and deduplicated capture, and a current session with no eligible capture. The last case must produce no unrelated entries, and the explicit corpus case must still use the same Stage 0 workflow. Check both the investigate Boundary and its learn integration for consistent wording.

Rejected alternatives:
- Use the corpus workflow for any request with no pathname. A current-session invocation has narrower scope and would route unrelated work (docs/history/backlog/2026-11-27-investigate-no-anchor-invocation.md)
- Stop after every current-session invocation. The existing way to investigate a freshly captured or refreshed item already provides a useful route (agents/skills/learn/step-1-extract.md)
- Add a transcript scanner, validator, or ledger before routing. No witnessed incident shows that the existing capture and anchored paths fail to identify material from the session when the caller uses them (docs/history/backlog/2026-11-27-investigate-no-anchor-invocation.md)
