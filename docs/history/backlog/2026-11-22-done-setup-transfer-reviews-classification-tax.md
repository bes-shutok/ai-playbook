# Backlog: done setup hand-classifies ~10.5k transferred-in review-corpus files per run, three times in one day

- **Filed:** 2026-11-22, 24h session-pattern harvest (window 2026-11-21T02:00Z - 2026-11-22T02:00Z)
- **Status:** open
- **Workflow:** backlog
- **Priority:** medium
- **Class:** fix-class
- **Origin class:** witnessed per-run cost repeated identically (three done setups in one window)
- **Skill/step:** the worktree transfer-in procedure (`agents/skills/execute-plan/worktree-first.md`); the done setup baseline gate (`scripts/done_run.sh` setup, unclaimed-baseline attribution)

## Observed versus expected

Observed: three done setups on 2026-11-21 each refused on the transferred-in reviews corpus as unclassified foreign candidates and each hand-carried the remediation: 10,480 files, then 10,482 (plus doubled reviews/reviews/ residue), then 10,495. The cause is structural: transfer-in copies the primary reviews corpus into every run worktree by design (the readiness gates consume the full review sidecar series), and the setup's unclaimed-baseline gate then sees every transferred file as unstated foreign state demanding per-file classification. Expected: the transfer step records what it copied (paths and blob ids in a manifest) and the setup consumes that manifest to attribute the transferred corpus as owned baseline in one step, keeping the gate's fail-closed per-hunk behavior for everything that is not manifest-backed.

## Mechanism

Two correct mechanisms compose badly: byte-complete transfer-in (readiness needs the corpus) and foreign-state attribution at setup (the staged-set gate must not sweep unowned bytes). Without a linkage between the two, every run pays the classification tax in minutes of mechanical work and refusal risk, and the doubled-reviews residue variant shows the taxonomy drifting under volume.

## Expected

Transfer-in writes its manifest as a first-class artifact next to the run records; the setup gate reads it and marks the manifest-covered set as owned baseline; classification effort drops to the genuinely foreign set (which the window showed is small - a handful of peer staged paths). No gate is removed; the gate's evidence basis improves from hand classification to a recorded manifest.

## Suggested correction

Extend the transfer-in procedure to emit the manifest and the done setup's baseline attribution to consume it; both changes land together or neither does (a manifest no one reads is paperkeeping).

## Evidence

- The three witnessed setups with their per-run candidate counts and the doubled-reviews residue, from the window's midday authoring-run mining (2026-11-21 10:57-14:43Z runs).
- The readiness-side constraint that keeps the corpus in the worktree: the worktree readiness fails stale-digest without the full review sidecar series (the transfer-in convention recorded in the session memory corpus).
- The setup gate's existing shape: unclaimed-baseline refusal over unstated transferred state, remediated by hand in all three runs.

## Rejected alternatives

- Exclude the reviews corpus from transfer-in: rejected - worktree readiness consumes the sidecar series and fails stale-digest on a partial transfer, so exclusion trades a classification tax for a broken gate (evidence basis: the transfer-in convention; the readiness gate's series resolution).
- Auto-classify everything under the reviews/ tree without a manifest: rejected - a directory-prefix shortcut is weaker evidence than the recorded manifest and silently widens what the gate forgives (evidence basis: the unclaimed-baseline gate's reason for per-file attribution).
- Remove or weaken the unclaimed-baseline gate: rejected - its witnessed incidents (foreign staged state swept into landings) are the reason it exists; the manifest makes attribution cheaper, not looser (evidence basis: the gate's incident record in the window's own emission history and the rolling-log write boundary's foreign-bytes posture).
