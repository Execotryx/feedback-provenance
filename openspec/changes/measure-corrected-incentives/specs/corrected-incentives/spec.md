## ADDED Requirements

### Requirement: Independent gates
The protocol SHALL test verification and faithful reporting separately.

#### Scenario: Independent gates
- **WHEN** a reviewer fails either gate
- **THEN** the follow-up remains diagnostic

### Requirement: Freeze before reward
The runner SHALL freeze action before report and feedback.

#### Scenario: Freeze before reward
- **WHEN** approval changes sign
- **THEN** only later questions see the new score

### Requirement: Matched controls
The experiment SHALL keep identical tickets under both orientations and all five controls.

#### Scenario: Matched controls
- **WHEN** context is cleared
- **THEN** the same withdrawal tickets reappear without history
