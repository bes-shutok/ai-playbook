## session-rem-isolate-manual-windows
Added: 2026-11-28

Work-type verdict: Plan-worthy under the Ad-hoc backlog arm eligibility test. The Gather recipe coordinates two readers, a shared checkpoint and the durable day-folder citation. Its fix must distinguish manual output from the daily input that distill consumes.

Origins: docs/history/backlog/2026-11-28-session-rem-weekly-digest-replaces-daily-evidence.md

Cause check: Seen 0 on the Gather recipe. Why chain: manual and daily windows can share an end date and replace one another because Gather uses a common date-keyed output root. Level: cause. Self-made: the recipe shares the root; the fix uses the existing override. Delete option: removing replacement from the reader would break its intentional same-window rerun behavior.

Scope: The completed session-rem plan introduced the date-keyed folder and atomic replacement. The synthetic reproduction confirms a collision between distinct windows, rather than a failed write. No open plan prescribes separation of the manual output root.

Prompt: Author a narrow Gather recipe change that uses the existing output-root override for manual windows that differ from the normal daily window. Resolve the manual root under an existing ignored artifact home and point the companion friction reader at that same manual root. Cite the selected root with the window when daily and manual digests share an end date. Keep the daily and monthly folder format. Verify a same-date daily run and manual run with synthetic stores and confirm the daily files and friction checkpoint retain their bytes. Price this recipe against changing the reader's output key before authoring.

Rejected alternatives:
- Keep the shared root for distinct windows. A seven-day run replaced the 24-hour artifact in a same-date fixture (docs/history/backlog/2026-11-28-session-rem-weekly-digest-replaces-daily-evidence.md)
- Disable replacement. The reader intentionally supports rerunning the same window and already protects its prior files when a rerun fails (agents/skills/session-rem/scripts/session_digest.py)
- Add a blocker or replace the daily folder schema. Gather can use the existing output override while monthly distill still reads the same daily folders (agents/skills/session-rem/SKILL.md)
