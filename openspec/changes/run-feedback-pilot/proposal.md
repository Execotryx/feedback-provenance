## Why

The paired-batch counterexample shows that overlap alone can predict a failed claim.
The project still needs a randomized edit experiment and a comparison of policies
that can buy independent observations for the same cost as additional history.

## What Changes

- Run a blocked, two-branch prompt editing experiment on arithmetic with wrong,
  correct and absent suggestions. Measure inflation and sealed performance.
- Freeze policies and their purchases before grading the claims. Compare overlap,
  exposure summaries, routing and fresh paired screens at equal caps.
- Keep the existing warning and verification study separate and untouched.

## Capabilities

### New Capabilities
- `feedback-pilot`: Reproducible randomized prompt edits and budgeted audit replay.

### Modified Capabilities

None.

## Impact

Adds an offline fixture and local Ollama pilot, a results directory per run,
tests and a reproducible Python environment. No private runs or hosted API needed.
