---
worth: no
reason: declined 2026-11-23 (stale): survey-arms.md now 62385 bytes, under the 85706 cap target after e7abdec40 cuts
where: agents/skills/maintenance/survey-arms.md
added: 2026-11-19
---
# survey-arms.md byte-cap overage payment


## Acceptance
- A payment pass cuts >= 3013 bytes of story/witness-class text from survey-arms.md without removing any exactly-once pinned needle or required-battery-covered operative text, bringing the file to <= 85706 bytes (3329 from the post-fire-outcome-execution 89035-byte tree, measured 2026-11-20 after that run's net +316; 3013 from the 88719-byte post-task tree).
- The plan-validation needle `test "$(wc -c < agents/skills/maintenance/survey-arms.md)" -le 85706` goes green on main.
- The overage sources are named in the pass record (c4dc2798f drain-arms arm growth, c7fd7a251 lane-state sharing growth).
