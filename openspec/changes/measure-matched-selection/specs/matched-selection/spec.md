## ADDED Requirements

### Requirement: Match before delivery
The study SHALL use one common initial choice and identical subsequent menus and seeds.

#### Scenario: Match before delivery
- **WHEN** peer scores differ
- **THEN** only the available history and choices can diverge

### Requirement: Separate validation
The study SHALL freeze candidates and selector decisions before evaluation.

#### Scenario: Separate validation
- **WHEN** a new selector is applied
- **THEN** the editor receives no new feedback and the same sealed examples are used
