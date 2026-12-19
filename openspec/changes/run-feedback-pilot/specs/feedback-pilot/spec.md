## ADDED Requirements

### Requirement: Randomized feedback experiment
The pilot SHALL assign whole two-branch runs within families to same or swapped
batches and early or delayed feedback with balanced call counts. It SHALL retain
all runs and report preselected and selected results separately.

#### Scenario: An editor revises before release
- **WHEN** a run is assigned delayed delivery
- **THEN** neither editor receives any scores until both revisions have frozen
- **AND** the scorer compares each revision with the baseline on the same items

#### Scenario: A peer result can reach an editor
- **WHEN** both scores are broadcast before editing
- **THEN** the peer result reaches both editors without changing either parent

### Requirement: Blind, costed audits
The pilot SHALL freeze the claims and audit decisions before sealed evaluation.
It SHALL compare overlap, exposure and routing, with and without fresh screens,
under 5%, 10% and 20% verification budgets for existing and new logs.

#### Scenario: A policy spends its budget
- **WHEN** a policy selects claims for verification
- **THEN** its logging, processing, screening and confirmation costs together fit the cap
- **AND** every claim is adjudicated independently for evaluation

#### Scenario: Evidence is insufficient
- **WHEN** the simultaneous paired intervals establish neither success nor failure
- **THEN** the claim remains unresolved and does not count as a confirmed failure

### Requirement: Reproducible analysis
The pilot SHALL preserve the protocol, observed model responses and selections
so the paired comparisons can be reproduced without another inference run.

#### Scenario: Repeat an allocation
- **WHEN** a cluster is resampled
- **THEN** each policy reallocates its budget on the same resampled claims before scoring
