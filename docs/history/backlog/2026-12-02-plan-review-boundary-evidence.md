---
worth: yes
reason: Two clean authoring reviews missed readiness defects that a later plan-only review found on the same plan bytes.
where: agents/skills/review-plan/SKILL.md:43
added: 2026-12-02
seen: 24
level: cause
---

# Verify direct contract consumers during plan review

On 2026-12-01, two reviews marked plans ready. A later plan-only review used the same plan revision in each case and found one blocker per plan. The relevant source was already on the plans' shared base.

| Review records | Observed result |
| --- | --- |
| Stored-field plan, authoring r1 F3 and r2 summary. Branch review r1 F1. | The authoring review traced two SQL readers and added a quiescence step. It did not establish that the stop control disabled both scheduler entry points. Disabling claims left the fallback expiry scheduler active. An overdue snapshot could lose partial members and fail while its build job stayed active. The same exposure applied during rollback. |
| Stored-field plan, branch review r1 F2 and F3. | Positive assertions could pass with both old and new field names. Idempotent inserts could hide replay of a committed page from assertions about final membership. These were nonblocking witness improvements. |
| Stored-identifier plan, authoring r3 summary. Branch review r1 F1 through F3. | The fold checked two changed witnesses. The inventory missed a required integration test that queries the old stored key while sending the unchanged public request. It also missed an architecture-linked live contract reference and a copied operator example. The exact-key test would fail in the required suite. The two documentation findings were nonblocking. |
| Stored-field plan, branch review r1 F4 and subsequent authoring r3 F1 and F2. | The command repetition finding was rejected under the existing validation rule. A later fixture conflict became concrete when the parallel plan specified edits to the same test. A nonempty nested fixture became necessary after the fold strengthened the raw-key assertion. Neither was a same-revision miss. |

**Why it keeps happening.** The expected behavior is a readiness judgment supported by direct consumers of each material contract change and by witnesses that can fail. The authoring loop starts with the plan's own file list and verifies closure against that inventory. In these records, the ordinary rounds checked the paths and scenarios they had found. The records do not show evidence for the missing scheduler entry, existing suite consumer, or dependent references. The inference is that the plan's inventory served as the effective boundary for those checks. Family H applies because the declared stop control and named tests stood in for their observed effects. Family A also applies to the alternate scheduler state and the false-green tests.

| Explanation | Disproof check and result |
| --- | --- |
| The later findings required newer plan text or source. | Compare the cited heads and read the dependencies on the shared base. The two blockers and the supporting findings were available at the earlier review. The later fixture conflict is a separate case. |
| The ordinary review had no relevant workers. | Inspect the round records. Both plans had full early panels. The records include risk and test review for the stored-field plan and test and documentation review for the stored-identifier plan. The focused rounds help explain what was carried forward. Panel size alone does not explain the omissions. |
| The missing work was deferred by the readiness boundary. | Test the stated stop control and the required suite dependency. A stop that leaves a destructive fallback active and a required test that must fail are existing feasibility failures. Exact commands and optional fixture detail can still wait. |
| The plan's inventory became the working boundary. | Observed: Step 1 names the plan's files and checks them against its scope. The tests catalog already requires a failing assertion when a test-quality finding is made. Inferred: the ordinary reviewers used the named scope to close these checks. A record showing an independent search for the omitted consumers or a counterexample for either weak witness would weaken this explanation. |

The harness set this review boundary when it simplified the workflow in commit `e7abdec40`. That change removed shared coordination and proof machinery. Keep that simplification. The completed public-contract review plan covers directly dependent documentation during diff review. The completed published-stack review plan covers the later code and PR stage. Those checks do not close this earlier review of proposed stored contracts. The Seen count measures references to the review skill, including work on unrelated record and round mechanics. It does not measure incidents with this cause.

Replace the existing scope-read wording so it follows direct consumers of a changed contract on the pinned base. Apply the existing test evidence rule to each decisive witness. Use the existing summary to state the checked behavior and the source or counterexample that supports the result. The authoring quality gate already has an advisory shared-overlap check. When a named parallel revision is available, apply that check to the shared methods, fixtures, and assertions against their common base. A sibling that is not yet available does not block review. Keep the existing readiness threshold and focused folds.

Backward check. Following the runtime caller and flag states finds the fallback expiry entry. Following exact storage lookups and live links finds the required test and the two references. Trying retained aliases and a replay masked by deduplication distinguishes each false-green assertion. Comparing available sibling revisions exposes the later same-test edit when it becomes concrete. Removing the focused rounds or adding more workers leaves the search boundary unspecified.

Sources. Sanitized local review records identified by round and finding above. Workflow references are `agents/skills/review-plan/SKILL.md:21-63`, `agents/skills/plans/plan-quality-gate.md:85-95,205-227`, `agents/skills/review-agents/testing.md:76-83`, and `agents/skills/review-agents/documentation.md:101-115`. Prior changes are in `docs/history/plans/completed/2026-10-05-review-cross-artifact-contract-change-coverage.md` and `docs/history/plans/completed/2026-11-10-published-stack-review-coverage-gap.md`. Capture hygiene: `scan-public-hygiene --files` pass.

This capture leaves the skill wording for the planned follow-up.
