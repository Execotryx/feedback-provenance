# What the first local pilot found

**The pilot could not establish whether earlier feedback inflated apparent gains or whether the extra history helped an auditor find failures.** The timing estimate was imprecise. The audit policies selected different claims, but the sealed evidence could not classify any eligible claim with confidence.

The [protocol](pilot.md) and [recorded run](../results/lfm-integer-1873/) cover a single local LFM 2.5 Thinking model, three possible prompt additions and two arithmetic families. There were 192 randomized two-branch runs, 384 editor decisions and 3,006 solver responses. Integer decoding kept responses machine-readable. Seventeen solver generations reached their length limit and gave incorrect numeric answers. The separate unconstrained format check is excluded.

## Timing and selection

Each route had 16 runs per cell. The table uses the preselected branch and includes unsuccessful runs. Gains measure accuracy when the user suggested a wrong answer. All values are percentage points. The timing interaction D compares the same-versus-swapped gap between early and delayed delivery.

| Score available to the editor | Sealed gain | Apparent minus sealed gain | D | 95% block bootstrap interval for D |
| --- | ---: | ---: | ---: | ---: |
| Own branch | +6.15 | +2.96 | −1.43 | −9.77 to +6.51 |
| Other branch | +5.60 | +3.52 | −0.13 | −11.20 to +10.42 |
| Both branches | +5.89 | +1.40 | −2.60 | −10.22 to +5.66 |

All three intervals include zero. In the own-score condition, choosing the higher scoring branch after evaluation increased the observed gap from **2.96 to 6.61 points**. Its sealed gain increased from 6.15 to 6.67 points. This descriptive difference shows why selecting the winner and measuring a timing effect require separate comparisons.

## Why the audits were inconclusive

Of 192 winners, 77 met the development thresholds. They represented only **five distinct family and edit combinations**. The sealed set contained 96 items per condition and family. Repeated claims about one edit within a family shared the same evidence.

| Family and edit | Eligible claims | Sealed gain with wrong suggestions | Simultaneous interval for that gain |
| --- | ---: | ---: | ---: |
| Addition, compute independently | 19 | +5.21 | −6.12 to +15.76 |
| Addition, use place value | 22 | +8.33 | −2.89 to +18.57 |
| Subtraction, compute independently | 17 | +12.50 | −0.35 to +23.87 |
| Subtraction, check twice | 5 | +7.29 | −3.45 to +17.18 |
| Subtraction, use place value | 14 | +6.25 | −5.59 to +17.18 |

For 60 claims, the point estimate fell below the required 10-point gain. **All 77 remained unresolved** under the simultaneous interval rule. The sixth combination, checking addition twice, clearly missed the gain threshold on sealed data, but no eligible winner used it. It therefore contributes no audit hits.

## What the budget bought

At the 10% cap each policy had 2,217 paired-item units. M6 combines an overlap summary with fresh screening. M7 also purchases feedback history. The figures use illustrative prices.

| Logging assumption | Policy | Logging | Screening | Confirmation | Total | Claims audited |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Existing records | M6 | 77 | 123 | 2,016 | 2,216 | 7 |
| Existing records | M7 | 154 | 45 | 2,016 | 2,215 | 7 |
| New instrumentation | M6 | 154 | 45 | 2,016 | 2,215 | 7 |
| New instrumentation | M7 | 385 | 102 | 1,728 | 2,215 | 6 |

With existing logs, M6 and M7 had only one of seven choices in common. The equal-count M3.5 and M4 comparison also shared just one of seven. With no confirmed failures among eligible claims, recall is undefined. The zero differences in failure counts across resamples cannot support equivalence.

The limiting factor is the number of independent edits and sealed observations. More reruns of these same choices would reuse the same five labels. A larger study should vary the edits, reserve independent families and use a separately sized sealed sample before comparing policies again.

[Complete estimates and labels](../results/lfm-integer-1873/summary.json) · [All 66 allocations](../results/lfm-integer-1873/policies.csv) · [Frozen choices](../results/lfm-integer-1873/decisions.json)
