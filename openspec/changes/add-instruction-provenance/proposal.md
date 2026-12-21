## Why

A worker can repeat the same wrong decision across samples. A judge that sees only a delegated summary may lack the requirement needed to recognize the mistake. The project needs a way to price access to the original instruction separately from access to feedback history.

## What Changes

- Plan independent Test E using synthetic receipt decisions, matched handoffs and controlled advisory delivery.
- Compare random review, decision entropy and three views of the same frozen action. Include exact and low-cost controls.
- Specify a local pilot, evidence boundaries, spending rules, competing explanations and read-only replay in the [research plan](../../../docs/test-e-instruction-provenance-21-12-2026-19-20-39.md).

This change is planning only. Implementation tasks remain open. It collects no new responses.

## Capabilities

### New Capabilities

- `instruction-provenance` measures whether restoring authorization scope or adding delivery history improves detection of violations under a fixed audit budget.

### Modified Capabilities

None. The earlier studies, claims, grades and recordings retain their existing meaning.

## Impact

The plan adds an OpenSpec change, a dated protocol and a README link. Future implementation will use a separate Python package, new tests and new output directories. No existing experiment, data file or dependency needs to change.
