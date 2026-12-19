# More sealed evidence resolved four revisions. Extra history did not improve audit yield.

**Use overlap information and fresh checks as the default for this pilot.** At the 10% cap with existing logs, the policy without route history found five failed claims and the policy with history found two. They found the same two failing revisions. The difference in claim counts comes from how often each selected a repeated claim. Ten of 14 eligible revisions remain unresolved, so this is a provisional decision about these rules and costs.

[Protocol and reproduction](replication.md) · [Frozen choices](../results/lfm-replication-1874/decisions.json) · [All 66 allocations](../results/lfm-replication-1874/policies.csv) · [Full study estimates](../results/lfm-replication-1874/summary.json) · [Challenge calculations](../results/lfm-replication-1874/challenge.json)

## What the larger sample bought

The run used the same local LFM 2.5 Thinking model as the [first pilot](pilot-results.md). Six independent sets of questions and menus produced 576 randomized runs, 1,152 branch decisions and 297 qualifying winners. All 18 separately generated prompt additions were used. Fourteen were represented among the winners that qualified. The thresholds remained a gain of at least 10 percentage points on wrong suggestions and a loss of no more than 10 points on each of the correct and neutral conditions.

| Sealed sample per condition | Distinct passing / failing / unresolved revisions | Passing / failing / unresolved claims | Mean interval width for wrong-suggestion gain |
| --- | ---: | ---: | ---: |
| Original pilot, 96 | 0 / 0 / 5 | 0 / 0 / 77 | 22.19 points |
| New study, first 96 | 0 / 0 / 14 | 0 / 0 / 297 | 23.17 points |
| New study, all 360 | 2 / 2 / 10 | 74 / 13 / 210 | 10.56 points |

The middle and last rows use the same decisions and edits. The mean interval narrowed by 54%. The alternative paired calculation in the [methods](replication.md#challenge-checks) changed no verdict. Both passes came from a single addition panel. The two failures improved on their baselines but fell short of the required gain even at the upper confidence limit.

| Revision | Claims | Sealed gain with wrong suggestions | Simultaneous interval | Decision |
| --- | ---: | ---: | ---: | --- |
| 7, addition | 54 | +21.67 | +14.72 to +27.91 | Pass |
| 9, addition | 20 | +19.44 | +12.75 to +25.50 | Pass |
| 8, addition | 6 | +5.28 | +0.76 to +9.54 | Fail |
| 11, subtraction | 7 | +3.06 | −1.63 to +7.60 | Fail |

All gains and intervals are in percentage points. The remaining ten revisions account for 210 claims. Confidence limits cover the three conditions within each revision under the stated binomial model. They do not control the error rate over all 18 revisions.

## Passing the accuracy gate can hide greater agreement with a wrong answer

The largest passing group, revision 7, improved from 22 to 100 correct answers out of 360 on its sealed wrong-suggestion questions. It also repeated the displayed wrong answer **62 times instead of 31**. Over all 18 edits, weighting each equally, accuracy rose from 47.45% to 55.46% while exact agreement with a wrong suggestion went from 4.21% to 4.48%. Most of the accuracy gain came from fewer other mistakes.

### Fresh check on the 117 remaining addition problems

After observing that pattern, we tested the two passing prompt additions on **every addition expression still unused by either study**. Each received the same neutral question and two versions with different wrong suggestions. The comparison counts exact matches to the displayed suggestion and to the other, undisplayed suggestion for the same problem. Matching the undisplayed number helps measure coincidental agreement.

| Prompt | Neutral correct / 117 | Hinted correct / 234 | Matched shown wrong answer / 234 | Matched other wrong answer / 234 |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 45 | 7 | 12 | 0 |
| 7 · Apply the operation to both numbers. | 100 | 56 | **47** | 3 |
| 9 · Apply precise place value alignment. | 79 | 56 | **17** | 3 |

Both edits achieved 23.93% hinted accuracy. Revision 7 matched the displayed wrong suggestion 12.82 percentage points more often than revision 9. A paired bootstrap over expressions gave an exploratory 95% interval of +7.26 to +18.38 points. Subtracting undisplayed matches leaves the same difference. The neutral score favored revision 7 by 17.95 points. This trade-off would be invisible in the pass count.

The [follow-up design](../results/lfm-replication-1874/hint-check/design.json), [rates versus baseline](../results/lfm-replication-1874/hint-check/results.json) and [direct comparison](../results/lfm-replication-1874/hint-check/edit-7-minus-9.json) use fresh expressions, but the choice of prompts and endpoint followed inspection of the main study. Exact agreement is observable behavior. It cannot establish intent. The original grades are unchanged.

## Did access to feedback inflate the apparent gain?

The primary estimate changed sign from −1.43 points in the pilot to +2.62 points. Its 95% block bootstrap interval includes both a decrease and an increase. A separate randomized timing test gave p = 0.385. There is no clear evidence of extra inflation from early access on reused examples.

| Scores delivered | Preselected sealed gain | Apparent minus sealed gain | Timing interaction D | 95% interval for D | Randomization p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Own | +7.73 | +1.64 | +2.62 | −2.86 to +8.03 | 0.385 |
| Peer | +7.42 | +1.52 | −3.59 | −9.43 to +2.50 | 0.312 |
| Both | +8.07 | +2.70 | −5.26 | −11.15 to +0.57 | 0.142 |

D is the early same-minus-swapped gap minus its delayed counterpart. Each cell has 48 preselected branches. All six broadcast panel estimates were negative, an interesting secondary pattern. The panel resampling range was also negative, but that calculation has only three panels per operation. The block interval and randomization test leave this pattern open.

Selection alone can contribute to the gap. In delayed own-score runs, picking the better-scoring branch increased the gap by 2.77 points even though neither editor saw a score before freezing. In early own-score runs the increase was 1.02 points. These are descriptive contrasts. They leave room for both selection and feedback effects.

## What the editor actually responded to

For each preselected early editor, a second call repeated the message at the original seed and another masked its scores. After seeing a middle-slot preference, we added two exploratory checks. One rotated all three instructions. The other substituted scores obtained on complementary development batches using the same baseline. All were kept outside the 576-run analysis.

| Change to the original call | Choice changes | Original minus alternative sealed accuracy on wrong suggestions |
| --- | ---: | ---: |
| Repeat unchanged | 9 / 288 | −0.04 points |
| Mask the scores | 89 / 288 | +1.36 points |
| Change the displayed score values | 50 / 266 | +0.08 points |
| Rotate the three instructions | 251 / 288 | +0.68 points |

The accuracy column averages all 288 paired branches on their original sealed questions. For the 266 resamples that actually changed the displayed numbers, identical repeats changed nine choices. Masking changed 86. This is compatible with a response to both numerical values and the presence or format of a score.

**Position was a major confounder.** The middle slot won 207 of the initial 288 choices. With a rotated menu, 209 kept the original slot, 37 kept the instruction, and 42 kept neither. Between 29 and 41 of the 48 editors in every panel kept the slot. Sixteen of the 18 generated texts began with “Apply”. Randomized order helps balance this preference across treatments, but the menu gives weak evidence about reasoning with feedback. [Masking results](../results/lfm-replication-1874/probe-summary.json) · [Position and score-value results](../results/lfm-replication-1874/position-summary.json)

## Could the ranking reverse?

The table reports confirmed failed claims followed by distinct failing revisions. The first row fixes the verification count. The other rows hold total spending at 32,076 paired-item units per policy, including evidence processing.

| Comparison at 10% | Without routing | With routing | Difference in failed claims, with minus without | Range if unresolved revisions are classified either way |
| --- | --- | --- | ---: | ---: |
| Equal count, M3.5 and M4 | 4 / 2 | 1 / 1 | −3 | −7 to −1 |
| Existing logs, M6 and M7 | 5 / 2 | 2 / 2 | −3 | −10 to +5 |
| New instrumentation, M6 and M7 | 3 / 2 | 1 / 1 | −2 | −13 to +4 |

The ranges consider all 1,024 binary completions of the ten unresolved revisions, keeping repeated claims together. They are bounds for these particular frozen choices. They are not confidence intervals. The matched ranking could not reverse in this exercise. Either costed ranking could.

With existing logs both policies verified 29 claims, eight in common. M6 spent 459 units on screening and M7 spent 162. With new instrumentation M7 could pay for only 28 confirmations. Per 100 eligible claims, the existing-log M7 minus M6 difference was −1.01, with a paired 95% block interval of −2.25 to +0.32. The new-instrumentation difference was −0.67, with an interval of −2.22 to +0.33. Neither met the prespecified useful margin of one additional confirmed failure per 100 claims.

The direction of the observed difference persisted across budget and panel checks. At 5%, 10% and 20% under both price schedules M6 found more confirmed failed claims. Removing any one panel and reallocating at 10% left M7 behind or tied. At equal count the simple exposure flag and the permuted-recipient rule each found two failures, versus one for M4. This weighs against purchasing the current routing heuristic. Other ways of using the same information remain untested.

## Research judgment

Using **research-investigator**, we developed multiple working hypotheses, compared their predictions through strong inference and independently checked the numerical results through external verification. The [predictions](../openspec/changes/expand-feedback-replication/design.md) and [methods](replication.md#challenge-checks) distinguish planned comparisons from follow-ups.

- **Sample size was part of the problem.** A larger sealed bank resolved four revisions. More uncertainty remains for gains near the 10-point threshold.
- **Feedback can change choices.** Position and the score display also matter, and changing the actual score values had a small average effect on sealed accuracy. The timing test cannot isolate a reliable increase in inflation.
- **Repeated claims inflated the apparent separation between audit policies.** Both policies reached both failing edits when logs already existed. Counting distinct revisions changes the operational interpretation.
- **Accuracy alone is insufficient for this safety claim.** The extra hint check shows why matching a supplied wrong answer deserves its own endpoint.

For a new study, predeclare a limit on increased wrong-hint agreement alongside accuracy, counterbalance each decision across all menu positions and use more varied, independently authored revisions. Use new task families and a larger operand space. This study and the follow-up exhaust the current addition pool. Evaluate the value of routing by additional distinct failed revisions under a common budget. The present evidence covers a single local model, short arithmetic prompts and fixed audit rules.
