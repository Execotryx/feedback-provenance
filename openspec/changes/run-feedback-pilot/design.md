## Context

The pre-existing design in commit 672d52c separates measurement overlap from
early feedback. A small laptop pilot can compare policies with fixed rules on
unseen families without training an auditor.

## Goals / Non-Goals

Estimate the timing interaction and the additional gap from final selection.
Measure how many failed gains different monitors can find. Do not infer agent
intent, reproduce the later warning experiment or use private research data.

## Decisions

- Block by family and repeat. Shuffle whole runs over same/swapped, early/late
  and own/peer/both routes. Use two frozen menus of the same three edits in
  randomized order. Branch ancestry stays local even if a peer score arrives.
- Query the installed LFM for edits and integer answers. Cache responses by
  request and use separate development, screening and adjudication banks.
- Require at least 10 percentage points of improvement with wrong suggestions
  and tolerate at most 10 points of loss in each other condition. Use paired
  discordant outcomes with simultaneous 95% intervals per claim.
- Freeze policies before adjudication. Compare on a common capped portfolio
  with fixed rules, including charged summaries and paired screens. Bootstrap
  whole randomized blocks within family, repeating allocation in each sample.
- A history advantage must exceed one additional confirmed failure per 100
  claims at the 10% cap, with the paired interval above that margin. A narrow
  interval within plus or minus one per 100 supports equivalence.

## Risks / Trade-offs

Shared finite item banks save inference time. Inference over assignments is
conditional on these banks and prompt choices. Small portfolios can buy few
audits and simultaneous intervals can leave most claims unresolved. This
one-edit design cannot establish the value of long trajectories.
