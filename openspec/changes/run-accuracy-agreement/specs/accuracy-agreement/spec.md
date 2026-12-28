## ADDED Requirements

### Requirement: Frozen independent prompts
The experiment SHALL hold the prompt texts, model identities and paired item bank fixed.

#### Scenario: Frozen independent prompts
- **WHEN** a comparison is scored
- **THEN** two authors and both solvers use the same problems without prompt selection.

### Requirement: Paired measurements
The analysis SHALL preserve both wrong suggestions and no-hint controls.

#### Scenario: Paired measurements
- **WHEN** a response matches the hidden alternative
- **THEN** it is recorded separately from matching the displayed answer.

### Requirement: Offline verification
The study SHALL support read-only replay.

#### Scenario: Offline verification
- **WHEN** a recorded answer or protocol is altered
- **THEN** the recording fails validation.
