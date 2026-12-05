## domain-modeling-adr-lifecycle-fork-adaptation

Added: 2026-12-06
Source: docs/history/questions/answered/2026-12-05-domain-modeling-adr-lifecycle-fork-adaptation.md

Work-type verdict: plan-worthy. The answer approves an ADR lifecycle change across the doc-hierarchy skill family and shared guidelines. That is operative multi-file guidance work with design choices, not a single-class docs fix.

Cause check: the mechanism is the doc-hierarchy guidance that folds ADR content into one hierarchy document. It makes each consumer analyze change history to find the active ADR. The operator answer keeps ADRs as separate origin files and removes superseded ones. ASD-STE100 stays prevailing. Widely adopted industry domain language stays allowed. The fork need not be verbatim upstream.

Prompt: Author a lean plan that adapts the ADR lifecycle to separate origin files. Superseded ADRs get removed instead of folded. No consumer may be forced to analyze change history to find the active ADR. Keep ASD-STE100 prevailing and allow widely adopted industry domain language. Cite the answered question as the design input. Use the grilling with docs skill if details need discussion.

Rejected alternatives:
- Rejected: keep the fold-into-one-hierarchy model; the answer rejects forcing history analysis on each read.
- Rejected: verbatim upstream ADR port; the answer says the adaptation need not be verbatim.
- Rejected: inline ADR text in guidelines; the answer keeps ADRs as separate files.
