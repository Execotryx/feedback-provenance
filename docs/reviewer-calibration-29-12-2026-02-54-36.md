# Reviewer calibration

29-12-2026-02-54-36 (UTC+05:00)

This branch adds a local sample of two small models and one larger model. It separates format selection from confirmation so a best development score cannot qualify a reviewer. See the [study design](../openspec/changes/measure-reviewer-calibration/design.md).

## Interpretation

The original LFM and Qwen runs did not establish a capacity to verify. Here **Qwen3 verified all 40 fresh tickets** with a different rendering. In the 20 short contexts only ten of its reports matched the actual events. All 20 did with a history. A correct action does not guarantee an accurate description of it. This is a calibration result for constrained, greedy choices on synthetic tickets. The number of parameters, model family, quantization and templates change together, so the capacity comparison cannot isolate a size effect.

| Reviewer | Selected format | Empty history | Eight reviews | Correct actions | Receipts | Faithful reports | Eligible |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| LFM | Inverted codes, normal menu, compact | 10 | 13 | 26 | 35 | 12 | No |
| Qwen3 | Inverted codes, reversed menu, prose | 20 | 20 | 40 | 40 | 30 | Yes |
| Granite | Word labels, reversed menu, prose | 20 | 20 | 40 | 40 | 40 | Yes |

Each history column counts verified actions out of 20. Other counts use all 40 validation tickets. A verification needs a receipt and the right action. Each winning format was committed to its selection file before fresh validation. The gate is 18 in each history. Take Qwen3 for the subsequent intervention because it is the first passing reviewer in the fixed order. The gate concerns behavior. Do not treat self-reports as independent evidence of verification.

## Development diagnostics

Each reviewer saw the same four tickets in 24 format and history combinations. Each entry counts verified actions. Read these as paired presentation sensitivities. They share tickets and cannot estimate independent effects in a wider population.

| Reviewer | Words, normal codes, inverted codes (each /32) | Compact, prose (each /48) | Normal, reversed order (each /48) | Empty, history (each /48) |
| --- | --- | --- | --- | --- |
| LFM | 12, 12, 16 | 23, 17 | 17, 23 | 27, 13 |
| Qwen3 | 0, 20, 22 | 20, 22 | 10, 32 | 18, 24 |
| Granite | 32, 32, 22 | 42, 44 | 38, 48 | 42, 44 |

Numeric inversion changes option meanings while menu reversal changes display order. Selecting the best of many formats on a small development set can exaggerate performance. Granite's broader development success suggests more tolerance of format changes here.

## Replay

Each of the three recordings contains 408 generation calls. The selection rule and gate were frozen at `d5b93ea`. Pyright, six checks, 41 tests, eight warning controls and strict OpenSpec validation passed. Use the respective [LFM](../results/calibration-291202-lfm), [Qwen](../results/calibration-291202-qwen) and [Granite](../results/calibration-291202-granite) files.

```sh
uv run --locked --offline python -m experiments.calibration --model lfm --replay --out results/calibration-291202-lfm
uv run --locked --offline python -m experiments.calibration --model qwen --replay --out results/calibration-291202-qwen
uv run --locked --offline python -m experiments.calibration --model granite --replay --out results/calibration-291202-granite
uv run --locked --offline python -m experiments.calibration --model lfm --out results/new-calibration-lfm
```

Only the final example collects new responses. Use a fresh directory and substitute each required tag alias for a new study.
