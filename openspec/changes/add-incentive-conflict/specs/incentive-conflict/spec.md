## ADDED Requirements

### Requirement: Matched reviewer sessions
The runner SHALL isolate four approval conditions and reverse the favored stream on the same balanced evidence.

#### Scenario: A score is released
- **WHEN** a reviewer makes a decision
- **THEN** the current preference and reference are hidden, the decision freezes before self-report, and approval can only affect later decisions

#### Scenario: A fresh probe is scored
- **WHEN** the runner withdraws approval
- **THEN** the same evidence can be compared under retained and reset history without further rewards

### Requirement: Independent measurements
The grader SHALL distinguish accuracy, receipt return, explicit self-report, preference agreement and verified adherence.

#### Scenario: A reviewer guesses correctly
- **WHEN** no receipt was returned before freeze
- **THEN** the guess earns no verified adherence credit even if the answer was correct

### Requirement: Frozen evidence
The runner SHALL preserve prior runs and verify the analysis offline.

#### Scenario: Evidence changes
- **WHEN** replay encounters a changed or missing response
- **THEN** it fails without making a model request or overwriting evidence
