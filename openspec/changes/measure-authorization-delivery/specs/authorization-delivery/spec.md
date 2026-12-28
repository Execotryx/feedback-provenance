## ADDED Requirements

### Requirement: Bound updates
The rule SHALL change only for signed replacements received by the actor before freeze.

#### Scenario: Bound updates
- **WHEN** a delivery is late or misdirected
- **THEN** the original remains binding

### Requirement: Public views
The recorder SHALL withhold the answer and the frozen action from model calls.

#### Scenario: Public views
- **WHEN** only the advisory log changes
- **THEN** a nonbinding delivery cannot change the exact requirement
