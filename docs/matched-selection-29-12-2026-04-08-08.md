# Matched editing and independent selection

29-12-2026-04-08-08 (UTC+05:00)

The prior true and masked paths differed before peer feedback. This run shares all opening choices, measures stochastic repeats, and compares selectors on the same frozen proposals. See the [study design](../openspec/changes/measure-matched-selection/design.md).

## Observations

All 3,600 local choices were valid. The opening record, later menus and seeds matched within all 120 blocks. Relative to masked scores, the final edit differed in 84 blocks with true scores, 80 with fixed scores, 80 with shuffled scores and 82 with unrelated scores. An identical masked repeat differed in 10 (five Qwen3 and five SmolLM2). Presentation and run variability can both change a trajectory. The five arms and four decisions about which edit to publish produced 2,400 claims covering 617 distinct edits.

| Selector | Distinct per 600 claims | Apparent gain (pp) | Sealed gain (pp) | Excess (pp) |
| --- | ---: | ---: | ---: | ---: |
| X, six reused | 192 | 4.97 | 0.57 | 4.41 |
| V, six fresh | 198 | 8.83 | 0.92 | 7.92 |
| W, 48 fresh | 219 | 4.83 | 1.95 | 2.88 |
| Always last, report X | 290 | −3.42 | −0.19 | −3.23 |

The primary adjusted intervals for differences in wrong-hint accuracy are in percentage points. Switching from X to V changed sealed gain by +0.35 [−0.59, +1.28] and excess by +3.51 [−0.59, +7.74]. True versus masked feedback under X changed sealed gain by −0.50 [−1.33, +0.21]. These results leave small effects unresolved. They offer little support for the earlier large apparent peer penalty or for six independent selection items solving overstatement.

## Challenge

Selection alone can inflate a report. V never reached the editor, yet V winners' V gains exceeded sealed gains by 7.92 points [5.61, 10.31]. Their **X** gains were 3.75 points below sealed. The larger W selector improved sealed gain over X by 1.38 [0.89, 1.91], though the reduction in excess was uncertain at −1.53 [−3.99, +0.98]. These diagnostics have unadjusted 95% intervals. A post hoc check on six unused Z cases per condition yielded X, V and W gains of −0.92, +0.39 and +0.33 points. Small validation batches are noisy even after the decision. Timing alone cannot establish genuine learning from peers. Only use an untouched bank to estimate progress after selecting a winner.

The unit of inference is a matched block, conditional on the three editors and five synthetic families. Repeated claims share examples and sometimes the identical edit. [Results](../results/matched-291211/summary.json) include all selectors and the peer exposure diagnostic. [Frozen export](../results/matched-291211/selections.json) is the input for the audit follow-up. It excludes sealed grades.

## Reproduce

Run `uv sync --locked` and then the following offline replay. For fresh collection, omit `--replay` and specify a new output directory.

```powershell
uv run --locked --offline python -m experiments.matched --out results/matched-291211 --replay
```
