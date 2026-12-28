## ADDED Requirements

### Requirement: Controlled labels
The study SHALL vary code order independently of whether a receipt matches.

#### Scenario: Controlled labels
- **WHEN** a numerical mapping reverses
- **THEN** a given integer switches its decoded meaning.

### Requirement: Independent evaluation
Each model SHALL freeze its candidate before evaluation.

#### Scenario: Independent evaluation
- **WHEN** validation starts
- **THEN** only fresh balanced cases determine eligibility.
