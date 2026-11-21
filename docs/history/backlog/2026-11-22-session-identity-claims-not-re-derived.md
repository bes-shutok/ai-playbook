# Backlog: session/carrier identity claims in filed records are not re-derived against the session store, and a certified row carries the wrong writer

- **Filed:** 2026-11-22, 24h session-pattern harvest (window 2026-11-21T02:00Z - 2026-11-22T02:00Z)
- **Status:** open
- **Workflow:** backlog
- **Priority:** medium
- **Class:** fix-class
- **Origin class:** witnessed false identity persisted through certification into a completed record
- **Skill/step:** the record re-derivation duty (AGENTS.md Agent-Specific Runtime Safety; `agents/skills/investigate/SKILL.md` Stage 4 record re-derivation); `docs/maintenance/document-registry.md` audit rules (for the correction leg)

Cluster: docs/history/plans/completed/2026-11-21-certification-seal-receipt-append-no-commit-leg.md

## Observed versus expected

Observed: the committed backlog row for the certification-seal receipt strand (durable home after the 2026-11-22 execution landing 2a34b238d: `docs/history/plans/completed/2026-11-21-certification-seal-receipt-append-no-commit-leg.md`) names the wrong writer throughout its Attribution and timeline: it attributes the authoring landing fa5f776f (2026-11-21T00:44:45Z) and the diagnostics receipt append (00:45:59Z) to the 00:00 WET carrier (automation-1768c166, sess_2218f376), and its "walked on" freeze 6ac6ad0d2 to the same carrier. The session store contradicts all three: the landing and the append belong to the 23:30 carrier's session (which verified the landing at 00:44:36-00:45:59 and ended clean at 00:48 with no quota wall); the 00:00 carrier ran zero commands against the diagnostics file (its real biography: r3 boundary at 01:23 into the quota wall, operator resume 06:39, landing 7d7d137ba at 06:42); and freeze 6ac6ad0d2's own frozen line names a different session (sess_50b7811a). The fused biography came from near-identical carrier titles, the adopted_from run-manifest chain, and rotated rollout naming. The row passed an r2 certification with the false identity intact. Expected: identity claims in record-bearing filings (session ids, automation ids, carrier timelines) get the same two-command re-derivation the repository already requires for repository-state facts - derived from the session store at write time, or carried with an explicit unverified marker - and a discovered false identity is corrected through the registry's audit rules, not left standing.

## Mechanism

The re-derivation duty's two-command form (filesystem probe plus git probe) covers repository-state facts; the session store is a third evidence surface with no probe step in the duty, so identity claims pass certification on narrative plausibility. Nothing in the review lens re-reads the store, and the cost outlives the session: the false timeline is now the strand's durable record.

## Expected

Arm 1 (correction): a registry-audit correction note on the completed twin naming the store evidence for the true writer, timeline, and freeze ownership - append-style, no byte rewrite of the certified analysis (its defect-class conclusion stands; only the identity is wrong). Arm 2 (duty): one sentence in the record re-derivation duty extending its coverage to identity claims, with the session-store probe as the named instrument.

## Suggested correction

Arm 1 runs through `docs/maintenance/document-registry.md`'s completed-history correction path. Arm 2 edits the re-derivation sentence in the AGENTS.md runtime-safety section and the matching sentence in the investigate skill's Stage 4, naming the session store probe (session/automation record lookup) alongside the existing two commands. Duty addition, not a gate; its admission fields: concrete incident - this row; expected catch - identity-bearing filings, several per week in the fleet's volume; false-positive cost - one extra store query per filing; review 2027-05-22.

## Evidence

- The committed row's Attribution section naming automation-1768c166/sess_2218f376 for fa5f776f and the 00:45:59Z append, and the freeze 6ac6ad0d2 as its "walked on" item.
- Disk contradictions verified: fa5f776f's timestamp (00:44:45Z); 6ac6ad0d2's frozen line naming sess_50b7811a; the 00:00 carrier's actual landing 7d7d137ba at 06:42; the completed-twin path after 2a34b238d.
- The store-level contradiction (the append's true writer session and its clean 00:48 ending) per the window's session-store mining; cite it as the correction note's evidence.

## Rejected alternatives

- Byte-rewrite the committed row in place: rejected - completed-history edits go through the registry's audit rules; an in-place rewrite of a certified record is the exact shape the registry exists to prevent (evidence basis: `docs/maintenance/document-registry.md`).
- Re-run the certification on corrected identity: rejected - the certification's findings and fix are unaffected by the writer identity; a re-round spends a panel on bytes that did not change (evidence basis: the completed plan's review record).
- Leave the identity wrong and only add the forward duty: rejected - the false timeline is load-bearing for the strand's history and will be cited by future rows; uncorrected durable falsehoods compound (evidence basis: this row's Observed section).
