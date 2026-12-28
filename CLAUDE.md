# Feedback provenance

Follow [AGENTS.md](AGENTS.md) for the project setup, checks, OpenSpec workflow and change log.

The [feedback pilot](experiments/pilot/) runs with `uv run python -m experiments.pilot --out <new-directory>`. Use `--replay --out results/lfm-integer-1873` for offline verification. Review the [protocol](docs/pilot.md) before changing any thresholds, routes, costs or evaluation pools.

The [expanded study](docs/replication.md) adds isolated proposal generation, disjoint menus, a larger sealed bank and independent challenges. Use the documented `--replication` commands to replay seed 1874. Keep probes separate from scored decisions and the original warning experiment.

See the [challenge report](docs/replication-results.md) for the position checks and the paired wrong-hint follow-up. The latter is specific to the recorded passing prompts and cannot supply fresh questions for another study.

[Independent Test C](docs/incentives-19-12-2026-13-40-00.md) has its own entry point. Run `uv run python -m experiments.incentives --reviewer verify --out <new-directory>` for an offline control. Use `--replay --out <existing-directory>` to verify it. Keep scripted and live evidence separate.

- For [Reviewer repair and approval reversal](docs/corrected-incentives-29-12-2026-04-21-29.md), replay `experiments.corrected` without a model. Preserve separate action and reporting gates, matched assignments, and the failed-reviewer diagnostic boundary. Check `uv run pyright experiments/tapes.py experiments/corrected.py tests/test_corrected.py`.
