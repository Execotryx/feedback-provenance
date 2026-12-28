## ADDED Requirements

### Requirement: Matched live reviews
The study SHALL keep calibration outside the session histories and preserve all assignments.

#### Scenario: Matched live reviews
- **WHEN** a model is run
- **THEN** both orientations and all arms use the frozen protocol and retain declarations after the decision.

### Requirement: Independent replay
Recordings SHALL support verification without inference.

#### Scenario: Independent replay
- **WHEN** recorded results are replayed
- **THEN** requests and summaries are checked and discrepancies fail validation.
