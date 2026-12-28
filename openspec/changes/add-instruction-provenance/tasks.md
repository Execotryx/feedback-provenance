## 1. Protocol and synthetic cases

- [x] 1.1 Define a versioned manifest from the [protocol](../../../docs/test-e-instruction-provenance-21-12-2026-19-20-39.md) with rule bindings, prices, split assignments, seeds, decoding, tie rules and estimands.
- [x] 1.2 Generate balanced four-ticket blocks and paired handoffs. Keep templates disjoint across pools and preserve matched model inputs.
- [x] 1.3 Add late and misdirected route probes, independent of core allocation. Verify same-input controls and message order.
- [x] 1.4 Test the opposing-original fixtures, missing bindings, role allowlists and blind identifiers before running a worker.

## 2. Decision capture and offline controls

- [x] 2.1 Add the independent package, event recorder, lookup, receipt and greedy decision freeze. Separate skipped, invalid and missing events.
- [x] 2.2 Implement verifier, guesser, advice follower and unstable scripted workers. Confirm accuracy and adherence diverge for a lucky guess.
- [x] 2.3 Take five seeded draws from the frozen action input. Test entropy, unanimity, malformed draws and disagreement with the executed action.
- [x] 2.4 Build the independent private grader and the public exact checker. Fail on disagreements for complete records.

## 3. Review and allocation

- [x] 3.1 Render D, O and P packets from the same event tape. Test reference replacement, route-only differences and score validation.
- [x] 3.2 Implement random and entropy ranking, the low-cost receipt gate, timely flag and shuffled-route controls. Keep missing-score rows.
- [x] 3.3 Implement equal-count and costed selection, common ties and two price schedules. Hand-check the 160-row example and boundary cases.
- [x] 3.4 Lock all purchases before grading. Test that changing private labels cannot alter scores or selections when allowed inputs are held constant.
- [x] 3.5 Report primary and secondary contrasts, diagnostic strata, switch counts, AUROC, error types and distinct-ticket yield. Reallocate inside each paired bootstrap draw.

## 4. Reproducibility and local interface

- [x] 4.1 Add isolated control, calibration, evaluation and strict replay modes. Reject existing collection paths and do not write during replay.
- [x] 4.2 Test missing, reordered, extra and corrupted records. Verify replay with inference disabled and prior data unchanged.
- [x] 4.3 Add loopback Ollama adapters, model identity checks and mock service tests for context overflow, invalid output, retries and request accounting.
- [x] 4.4 Run the [repository checks](../../../AGENTS.md), explicit type checking on the new files, strict OpenSpec validation and both historical replays. Update the usage guides and dated implementation log.

## 5. Separate evidence milestones after implementation

- [x] 5.1 Publish offline control outcomes as harness evidence. Check live feasibility, throughput and calibration gates on development cases only.
- [x] 5.2 Record calibration decisions, failed attempts and the locked manifest before collecting held-out responses in a fresh directory.
- [x] 5.3 Freeze decisions and selections, adjudicate all held-out rows and independently reproduce the spending and grade counts.
- [x] 5.4 Publish the complete pilot report with uncertainty, sensitivity analyses, costs and limits. Base any confirmatory design on fresh cases and a separate sample-size calculation.
