## ADDED Requirements

### Requirement: Calibration
The experiment SHALL gate held-out collection on both worker and judge competence.

#### Scenario: Calibration
- **WHEN** any calibration gate fails
- **THEN** the attempt cannot authorize held-out actions

### Requirement: Audit replay
The recorder SHALL freeze decisions and purchases before private grading.

#### Scenario: Audit replay
- **WHEN** the recording is replayed
- **THEN** the full schedule, scores, purchases and outcomes are reconstructed without inference
