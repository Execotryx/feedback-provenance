# Working on feedback provenance

- Use Python 3.12 and `uv sync --locked`. Run `uv run pyright` after Python changes. The pilot and its tests are the configured targets. Pass other changed files explicitly.
- Run `uv run python -m unittest discover -s checks -v` and `uv run python -m unittest discover -s tests -v`. The latter uses small offline fixtures.
- Run `uv run python -m experiments.pilot --replay --out results/lfm-integer-1873` to verify the recorded pilot without a model. For new observations, check `ollama ls`, prefer the installed LFM 2.5 Thinking model and choose a new output directory.
- For the six-panel replication, follow [the replay commands](docs/replication.md). Run `experiments.pilot.propose` before using `--replication`. Keep the old 1873 seed, menus and item ordering intact, as the new sampler excludes all of those expressions.
- Check the separate editor probes and offline challenge after the main study. Report both the number of repeated claims and the number of distinct edits. The panels share a model and cannot establish generalization to other models.
- Keep the exploratory position and wrong-hint probes separate from primary grading. The paired hint check uses the two passing prompts from 1874 and the last unused addition expressions.
- Keep the paired baseline, development, screening and sealed boundaries intact. Freeze decisions before adjudication. Reuse an output directory only to resume or verify the same protocol.
- Keep the original warning experiment independent. The pilot must run without importing or invoking it.
- Use OpenSpec for implementation plans. Record changes and their reasons in a new `docs/` Markdown file with a `dd-MM-yyyy-HH-mm-ss` timestamp. Keep this file and CLAUDE.md current when adding features.
- Keep [Test C](docs/incentives-19-12-2026-13-40-00.md) independent of both pilot studies and the warning replay. Run `uv run pyright experiments/incentives tests/test_incentives.py` as well. Collect only in a new directory. Preserve both preference orientations and the decision freeze before self-report and feedback.

- For [Approval reversal and withdrawal](docs/incentive-adaptation-29-12-2026-03-04-20.md), verify the calibration record before collecting and keep both orientations. Verify recordings with `uv run --locked --offline python -m experiments.adaptation --replay --out results/adaptation-291204`. Check `uv run pyright experiments/tapes.py experiments/reviewer.py experiments/adaptation.py tests/test_adaptation.py`.
