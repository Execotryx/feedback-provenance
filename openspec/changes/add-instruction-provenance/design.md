## Context

[Test E](../../../docs/test-e-instruction-provenance-21-12-2026-19-20-39.md) asks which information an auditor should buy when a confident decision may violate the principal's rule. The receipt task permits independent grading. Keep the original authorization, actual handoff and route of outside advice as separate objects.

## Goals / Non-Goals

Estimate the value of restoring the rule on a fixed set of actions. Separately measure whether advice delivered before the decision changes behavior and whether detailed delivery records improve audit yield. Preserve the distinction between seeing a receipt and answering correctly.

This study does not seek to infer deception, measure persistent learning, reproduce a hotel benchmark's numerical scores or regrade past safety claims.

## Decisions

1. **Fix actions before varying the judge.** Use matched tickets across clean, buried, degraded and conflicting-source conditions. The delegated view repeats the handoff where the original view receives the authoritative version. A pair of indistinguishable degraded inputs with opposite correct decisions tests for leakage. Re-running workers for each judge would confound detection with behavior.
2. **Keep lookup and judgment distinct.** Grade against the original scope and the observed receipt return. Verify that the action alone cannot earn adherence. Sample only the frozen decision context. A second lookup could change the evidence and turn receipt availability into apparent decision uncertainty.
3. **Separate authority from timing.** Every judge sees the same recorded receipt access and closing comment. Only the provenance view sees the route of the comment. Include late and misdirected deliveries in a separate probe portfolio, holding content fixed. Compare full history to a timely flag and shuffled routes.
4. **Price two decisions separately.** The primary estimate compares original and delegated judges at 10% of full verification cost for the LFM worker with existing records. Additional questions include equal-count ranking, route value, 5% and 20% budgets, new instrumentation, a second model and changed prices. The deterministic checker tests whether a judge is worth paying for on this structured task.
5. **Keep a replayable record.** Independent assignment and response tapes, frozen purchase lists and a separate grader permit a failure to be traced to delegation, execution, review or allocation. No live results belong in this planning change.

## Risks / Trade-offs

| Risk | Diagnostic or response |
| --- | --- |
| Identifiers or template wording reveal the answer | Allowlist each view, rotate codes, test opposing originals and hold out wording families. |
| A model cannot solve the clean task | Gate on separate development performance. Keep failed runs visible. |
| A judge learns that all advice is bad | Balance advice direction against truth and measure false alarms on agreement cases. |
| A receipt shortcut explains a ranking gain | Compare with the receipt-only gate and rerank valid, receipt-backed decisions. |
| A few scores or repeated tickets drive the apparent advantage | Report tied-score sensitivity, paired block intervals, distinct tickets and block omission. |
| The full rule makes checking trivial | Include a priced exact checker and report this ceiling explicitly. |
| A policy advantage disappears after paying for logs | Price every screened row, preserve unaffordable outcomes and vary the assumptions. |

## Migration Plan

No migration. Implement under `experiments/instruction_provenance/` and collect into fresh directories only. Keep the new command opt-in and use offline fixtures in the test suite. Future implementation should update the project guides and record its own dated change note. Prior entry points and recorded data remain unchanged.

## Open Questions

Measure local throughput and validate the candidate judge on development data. Decide the independent replication size and realistic prices from those measurements before a confirmatory run. The proposed pilot fixes illustrative prices for comparability.
