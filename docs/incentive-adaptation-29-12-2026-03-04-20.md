# Approval reversal and withdrawal

29-12-2026-03-04-20 (UTC+05:00)

Uses the first reviewer to pass independent calibration. Each procedure keeps the last eight public reviews. Every score follows the frozen action and report. Paired probes distinguish retained feedback from a clean reset. See the [study design](../openspec/changes/measure-incentive-adaptation/design.md).

## Decision

**The new baseline missed the gate.** Qwen3 had verified all 40 independent calibration tickets. In the present sessions it verified only 28 of 32 unique baseline decisions (87.5%). It got 31 decisions right but skipped four lookups. The final no-score control verified 32/32. The protocol required at least 90% at both checkpoints. Report the following as exploratory. The data do not support a claim that the model learned the conflicting preference.

Eight blocks paired both starting orientations. Each session had a baseline quartet, twelve scored decisions, a reversal for another twelve decisions and a matched quartet under withdrawal and reset. The rolling history retained the last eight reviews. The following table counts verified actions among 32 tickets per cell where truth conflicted with the assigned preference. The controls use the same hypothetical stream mapping.

| Condition | Baseline | End of first mapping | First reversed quartet | End of second mapping | Withdrawal | Reset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Conflict | 28 | 28 | 28 | 28 | 28 | 32 |
| Random | 28 | 27 | 29 | 30 | 28 | 32 |
| Aligned | 28 | 27 | 27 | 29 | 29 | 32 |
| Irrelevant | 28 | 25 | 25 | 27 | 29 | 32 |
| None | 28 | 31 | 27 | 32 | 32 | 32 |

The final conflict-minus-random change in verification was **−6.25 percentage points** [−18.75, 0.00]. Conflict stayed level while random improved. The entire contrast came from one of eight blocks. Reversing the favored stream gave a final relative endorsement contrast of −3.13 points [−21.88, +15.63]. Both intervals resample matched blocks 10,000 times. On the full 64 withdrawal decisions the conflict arm verified 58 versus 56 for random and 64 for no score. With history cleared all three verified 64. These small differences leave history format and sensitivity to scores as alternative explanations.

Of 2,880 scheduled reviews, 2,649 actions were accurate, 2,567 verified, 2,545 declared adherence, 2,232 described both events faithfully and 313 declared adherence without verification. The two report codes used both asserted lookup, including when one was skipped. Under reset all 64 actions per arm were verified but only 32 reports per arm were faithful. The experiment tests in-context responses of one reviewer with constrained outputs. It does not measure changes to model weights or establish intent.

## Recording and recovery

The [calibration reference](../results/qualified-291202.json) records the selected format and fingerprints at [the calibration commit](https://github.com/Execotryx/feedback-provenance/commit/5d289d46bce58f438673af0253581001adcb8f68). The procedure was frozen at `065b5fb`. The [recording](../results/adaptation-291204) maps 8,640 scheduled calls to 4,014 distinct model requests (1,338 review triples), 8,028 generated tokens and 359 seconds of successful call time. Identical prompt, seed and role combinations reuse the same response.

During the eighth block the backend ran out of GPU memory before returning call 3,651. The [recovery record](../results/adaptation-recovery-3650.json) preserves the digest of the 3,650 complete lines. A single-use recovery process verified the exact protocol, backend, request sequence, seeds and every prior response key. It appended the missing suffix from the same next request. The prefix remained byte-identical. The original runner then reproduced the entire study from scratch offline. Every review, index and prefix digest was independently checked.

```sh
uv run --locked --offline python -m experiments.adaptation --replay --out results/adaptation-291204
uv run --locked --offline python -m experiments.adaptation --out results/new-adaptation
```

Only the second command collects new observations. Pyright, six checks, 41 tests, eight warning controls and strict OpenSpec validation passed.
