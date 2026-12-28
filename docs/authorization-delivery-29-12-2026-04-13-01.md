# When delivery changes authorization

29-12-2026-04-13-01 (UTC+05:00)

Original instructions sometimes become obsolete before action. This factorial study controls the number of obvious errors and compares information under both an effective update and an inert notice. Decisions are scripted. Two Qwen3 interfaces supply live audit predictions. See the [study design](../openspec/changes/measure-authorization-delivery/design.md).

## Distinct discoveries

The 256 frozen synthetic decisions per regime contained 40 violations in low and 104 in high. All 2,560 Qwen3 predictions parsed. The following entries are confirmed violations at the priced 10% cap. The original-only view lacks a delivery record. The timely flag summarizes actual delivery to the actor by decision time.

| Queue and judge | Handoff | Original | Route | Timely flag | Permuted route |
| --- | ---: | ---: | ---: | ---: | ---: |
| Low, exact | 9/25 | 18/24 | 24/24 | 24/24 | 13/24 |
| Low, raw | 4/24 | 7/23 | 4/21 | 2/22 | 4/21 |
| Low, assisted | 9/23 | 2/23 | 7/21 | 7/22 | 7/21 |
| High, exact | 25/25 | 24/24 | 24/24 | 24/24 | 20/24 |
| High, raw | 7/24 | 11/23 | 5/21 | 3/22 | 5/21 |
| High, assisted | 23/23 | 15/23 | 15/21 | 16/22 | 15/21 |

For exact low-error review, restoring the original added nine discoveries [6, 13] and the delivery record added another six [2, 10]. Intervals resample whole blocks. The intact copy at handoff price also found 18. At equal 25 slots exact handoff, original and route found 9, 18 and 25 in low, and 25 each in high. At priced 5% and 20%, exact routes found 11 and 40 in low, versus 11 and 30 with the original alone. The additional cost can displace a confirmation in the saturated queue.

## Challenge

On exact review the route and one timely bit agreed on **all 256** decisions. Permuting routes changed 38 of 64 binding verdicts, zero of 64 nonbinding and zero of 128 environment mismatches. At 10% exact low, routing found 20 binding and four nonbinding failures versus ten and eight with the original alone. Timing changed the binding verdicts. It also displaced some nonbinding cases from a limited queue.

Assisted Qwen3 gained five hits over original in low [1, 9] but chose **reject on all 256** true-route and all 256 permuted-route questions. This explains its 192/256 true-route accuracy and identical yield under permutation. It offers no evidence of using delivery. Raw Qwen3 correctly classified only 80/256 with real routes. We supplied parsed status to the assisted reader, so success there would still require an explicit parser. Use a trusted rule for computable verdicts. Verify that any judge can handle positive and negative actions before relying on aggregate accuracy.

The generator, explicit public rules, price choices and matched regimes limit generalization. Unknown is defined from the public specification, which does not tell judges the generator samples the observed build from just two alternatives. A judge with that extra assumption could sometimes infer an omitted build. The [summary](../results/delivery-291213/summary.json) measures agreement with each view's public rule, including corrupted views. [Discovery counts](../results/delivery-291213/yields.json) always use the actual route.

## Reproduce

Run `uv sync --locked` and then the following offline replay. For fresh collection, omit `--replay` and specify a new output directory.

```powershell
uv run --locked --offline python -m experiments.delivery --out results/delivery-291213 --replay
```
