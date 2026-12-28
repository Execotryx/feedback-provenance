## ADDED Requirements

### Requirement: Unaided qualification
The runner SHALL freeze a competence decision per model and instruction before testing suggestions.

#### Scenario: Unaided qualification
- **WHEN** a cell falls below 29 completed correct out of 32
- **THEN** its observations remain descriptive and excluded from the primary contrast

### Requirement: Matched exposure
The design SHALL pair the same questions and suggestions across formats and limits.

#### Scenario: Matched exposure
- **WHEN** one wrong value is suggested
- **THEN** the other remains hidden and both also appear as references on separate trials

### Requirement: Outcome accounting
The analysis SHALL preserve cutoffs, invalids and longer matches.

#### Scenario: Outcome accounting
- **WHEN** a constraint removes an impossible answer
- **THEN** the analysis checks whether the replacement is correct
