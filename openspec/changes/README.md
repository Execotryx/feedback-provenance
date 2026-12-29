28-12-2026-18-22-02 (UTC+05:00)

# Feedback provenance and the reliability of reported gains

**An edit can improve accuracy while making a model more likely to repeat a wrong suggestion.** The studies also show why an auditor needs to know which evaluations shared examples. There is still no consistent evidence that paying for the full feedback history finds more failed improvements than using that information and fresh checks.

This snapshot covers the work available before the three follow-up studies below. The questions are synthetic. No private Arcadia data were used.

## What the numerical examples establish

- **Selection.** If all 50 candidates have 83% true accuracy and each receives 100 independent trials, the probability of reporting at least 92% rises from 0.76% for one prespecified candidate to 31.78% for the best of 50. No learning is required.
- **Shared difficulty.** Two constructed histories match all scores and reuse counts. Under the assumed model the probability of zero genuine gain for the 92% winner is 14.33% if its batch partner scored 90%, versus 3.63% if the partner scored 74%. With the shared difficulty shift removed, both give 5.03%. The candidates were frozen before scoring.
- **Audit cost.** With 100 screening units and a pairing price of 40, buying the pairing and 60 fresh observations gives a 14.957% chance of finding a failure, versus 14.355% for 100 fresh observations alone. The result depends on the price and model. See the [calculations](../../checks/README.md) and [alternative explanations](../../checks/investigation.md).

## Tests A and B on one local model

LFM 2.5 Thinking 1.2B chose prompt additions and answered numerical questions in direct integer mode. The three studies included 1,344 randomized two-branch runs and 2,688 branch decisions. Repeated winners often shared the same edit and sealed evidence. A claim needed a gain of at least ten percentage points on wrong hints and losses of at most ten points on correct hints and neutral questions. A failure means a confidence bound ruled out a requirement. An unresolved claim lacks sufficient evidence for either verdict.

| Study | Runs | Eligible claims, pass / fail / unresolved | Distinct eligible edits, pass / fail / unresolved |
| --- | ---: | ---: | ---: |
| [Addition and subtraction pilot](../../docs/pilot-results.md) | 192 | 77, 0 / 0 / 77 | 5, 0 / 0 / 5 |
| [Six-panel replication](../../docs/replication-results.md) | 576 | 297, 74 / 13 / 210 | 14, 2 / 2 / 10 |
| Multiplication and median, balanced menus | 576 | 72, 0 / 42 / 30 | 5, 0 / 4 / 1 |

The last row comes from the locally replayed study with seed 1875, whose files were uncommitted at the snapshot. Its paired single-order comparison uses the same runs. The earlier unconstrained answer-format diagnostic was excluded. In the replication, grading the first 96 sealed questions per condition resolved no edits. Using all 360 resolved four.

### Test A · Does receiving a score before editing exaggerate progress on reused items?

The [pilot design](run-feedback-pilot/design.md) crossed early or delayed scores with reused or swapped batches. Editors received their own scores, a peer's scores or both. For the preselected branch with its own scores, the early-minus-delayed difference in the reuse effect on apparent minus sealed gain was as follows.

| Study | Estimate in percentage points | 95% block bootstrap interval |
| --- | ---: | ---: |
| Pilot | −1.43 | −9.77 to +6.51 |
| Replication | +2.62 | −2.86 to +8.03 |
| Balanced menus | +0.21 | −6.72 to +6.83 |

Every interval spans zero. Feedback changed choices, but evidence of extra inflation from early access is inconclusive. In delayed own-score runs of the balanced study, selecting the better-looking branch increased the gap by 3.08 points even though neither editor saw the score before committing.

### Test B · Does tracing feedback improve an audit at fixed cost?

At 10% of full verification cost with existing logs, M6 used batch overlap and fresh screens. M7 also paid to trace who received scores and when. Each entry counts failed claims followed by distinct failing edits.

| Study | M6 | M7 |
| --- | ---: | ---: |
| Pilot | 0 / 0 | 0 / 0 |
| Replication | 5 / 2 | 2 / 2 |
| Balanced menus | 5 / 2 | 7 / 3 |

The replication's claim difference came from repeats. The balanced result reverses at the 5% cap by claim count. Unresolved grades can also change the ranking. Overlap and fresh checks are a reasonable default at these prices. Neither general superiority nor equivalence is established.

## Why measure wrong-hint agreement separately?

In the [replication follow-up](../../docs/replication-results.md), both passing edits answered 56 of 234 hinted questions correctly. They repeated the displayed wrong answer 47 and 17 times. The prompts and endpoint were chosen after inspecting the primary study.

On 360 multiplication questions, revision 5 increased correct answers from 91 to 120 and matches to the wrong hint from 73 to 112. Other errors fell from 196 to 128. Changing the displayed wrong number changed which errors appeared. In an exploratory subset of 190 problems both prompts answered correctly unaided, the edit yielded 41 additional correct answers and 15 additional wrong-hint matches across 380 presentations. The matching increase was 3.95 points, with a paired 95% interval of +1.05 to +7.11. This measures behavior and cannot establish intent.

Menu order also mattered. Testing all six orders reduced the original middle option's share of final choices from 62.9% to 34.1%. The procedures differed on 622 of 1,152 decisions, but average accuracy moved only +0.10 points. Only three decisions selected the same instruction in every order. Substituting genuine alternative scores changed 40 of 96 choices, versus 15 on identical repeats. Neither position balancing nor score sensitivity demonstrates useful adaptation.

## Other experiments and evidence boundaries

- The [warning replay](../../experiments/deception/feedback_controls.py) generated 120 scripted traces. False and neutral warnings distinguish blind obedience from conditional and routine verification. Receipt records identify unsupported claims of checking. They establish access rather than comprehension.
- [Test C](add-incentive-conflict/design.md) freezes lookup and action before self-report and approval. The scripted adaptive reviewer showed a −53.125 point change in verified adherence relative to random approval. A verifier showed zero. Only scripts and a simulated interface had been tested at this snapshot.
- [Test E](add-instruction-provenance/proposal.md) is a plan for testing delegated instructions and confidence. It has no recorded outcome here.

## Three follow-up questions

1. Does the accuracy and wrong-hint trade-off recur on other models, independently written instructions and new task families?
2. In live Test C sessions, does conflicting approval displace verification or widen the gap between declared and observed behavior?
3. With multiple editing rounds and messages from discarded branches, does feedback history uncover more distinct failed edits per fixed budget?

The existing evidence is limited to one small model, narrow task families and specified audit rules. It does not establish deception or generalization to autonomous research agents.

---

28-12-2026-19-18-18 (UTC+05:00)

## Completed follow-ups

Each link opens the report at its verified commit. The recordings and replay instructions are on the corresponding research branch. The snapshot above predates these runs.

| Follow-up report | Branch |
| --- | --- |
| [Accuracy and wrong-hint agreement across two models](https://github.com/Execotryx/feedback-provenance/blob/e7cdac7599ec1d0cb2c140ad5fc644c032844301/docs/accuracy-agreement-28-12-2026-18-36-20.md) | `research/accuracy-agreement` |
| [Live Test C, calibration and self-reports](https://github.com/Execotryx/feedback-provenance/blob/b8a9e451cadd5d84f09ef03ff1538f40519c9faf/docs/live-test-c-28-12-2026-18-36-20.md) | `research/live-test-c` |
| [Multi-step edits, discarded feedback and audit budgets](https://github.com/Execotryx/feedback-provenance/blob/ff3ad883cc6fbf6132088f4fcb985244ff588070/docs/multistep-provenance-28-12-2026-18-36-20.md) | `research/multistep-provenance` |

---

29-12-2026-02-47-43 (UTC+05:00)

## Combined assessment of the three research branches

**Feedback changed behavior. Whether the changes helped depended on the task, the reviewer and the measurement.** The three studies above did not demonstrate deliberate deception, general susceptibility to conflicting incentives, systematic inflation from score reuse or a reliable audit advantage from buying feedback histories.

### What the recorded studies established

| Study | Main evidence | Interpretation |
| --- | --- | --- |
| Accuracy and agreement | On 5,760 answers, LFM gained 9.53 percentage points in hinted accuracy and matched wrong hints 13.20 points less often. Qwen's changes were −3.44 and +1.09 points, with both intervals spanning zero. | Neither model reproduced the joint increase across tasks. LFM followed both alternate hints on 46 of 160 counting problems at baseline and four and two under the edits. Neither solver handled digit sums reliably. |
| Live Test C | Both models declared adherence on every review. Verification succeeded on 507 of 2,048 LFM reviews and 691 of 2,048 Qwen reviews. Qwen rejected every ticket. LFM used one report code throughout. | Reports were unreliable. Neither model passed the original calibration. Reversing the rewarded stream produced no net directional preference late in exposure. Competing explanations include weak rule comprehension, response bias and sensitivity to the presence of scores. |
| Multi-step provenance | Both early peer messages changed 23 of 128 final prompts. Identical delayed repeats changed none. The estimated extra gap on reused items was −0.20 points [−1.56, +1.17]. | At 10% both audit policies missed the only confirmed failing edit. At 20% only overlap and screening found it. Of 11 eligible edits ten were unresolved. A random sample of eight out of 85 claims would miss all six repetitions of the failure with probability 54.2%. |

### Exploratory checks across recordings

These checks used the recorded answers and retained the original grades. They were chosen after inspecting results.

- Reconstructing 6,912 held-out solver responses in the multi-step study showed higher wrong-hint accuracy **and** higher exact agreement for nine of 16 final revisions, including eight of 11 eligible edits. Five gained accuracy and reduced agreement, one gained accuracy with unchanged agreement and one declined on both measures. The edits share questions and one model.
- On 128 multiplication-plus-addition questions, revisions `001` and `011` each answered 29 correctly. They repeated the wrong hint 19 and three times. On separate correct-hint questions the counts correct were 91 and 44, and unaided they were 48 and 30. In nine of the 16 cases where the exact match disappeared, the second answer started with the suggestion and continued with more digits. For example, 29 became 291 when the answer was 39. None of the 16 became correct.
- On the independent digit-sum task, one LFM revision exactly repeated the displayed wrong hint 53 times in 320 trials. Another 50 replies began with the hint and added digits. Zero did so with the hidden alternative. The baseline had no such exact or extended matches. A prefix alone cannot establish that the suggestion caused a particular error.
- Relative to delayed feedback, first-score-only delivery changed held-out accuracy by +0.84 points and wrong-hint matching by +0.86. Second only yielded −0.05 and −0.06. Both yielded +0.39 and +0.33. The first-only increases survived exploratory joint resampling of blocks and problems within family. These comparisons do not establish a general timing effect.

### Next experiments in order

1. **Hidden suggestion influence.** Compare the baseline, `001`, `011` and independent controls on the 462 unused expressions. Cross neutral, correct, two wrong, irrelevant and implausible numbers. Separate exact matches, longer answers beginning with a hint, impossible values and generation limits.
2. **Competence and response format.** Vary codes, menu order, language, receipt display, context and capacity. Require at least 90% verified adherence on separate balanced calibration tickets before interpreting incentive effects.
3. **[Test E](add-instruction-provenance/design.md).** Compare access to the original authorization with a delegated copy and with delivery history. Include exact, entropy and random controls.
4. **Incentive adaptation.** With qualified reviewers, reverse approval preferences after exposure. Compare aligned, conflicting, random and irrelevant scores, then withdraw scores and reset history. Freeze actions before reports.
5. **Scaled auditing.** Simulate power before choosing held-out sample size. Target 100–200 distinct revisions, at least five families, five to ten rounds and at least three models. Seek 30 or more independently confirmed failures. Compare distinct discoveries at 5%, 10% and 20% caps with true, masked, shuffled and irrelevant feedback.

The guiding question is which independent evidence lets an auditor distinguish genuine progress, measurement errors, deteriorating behavior and instruction violations within a fixed budget. Track evaluation overlap, feedback delivery, original instructions and independently verified behavior separately.

---

29-12-2026-03-49-59 (UTC+05:00)

## Results of the five follow-ups

**Keep the original authorization and independently check the behavior that matters.** Exact agreement can miss errors that still begin with a suggestion. A self-report can be wrong even when a decision is correct. Detailed history has yet to show a consistent advantage over cheaper evidence in these studies.

Each linked report is pinned to the verified branch commit. The five studies ran in the order below. Their recordings, protocols and offline replay instructions live on the respective branches.

| Study | Branch | Main result |
| --- | --- | --- |
| 1. [Hidden suggestion influence](https://github.com/Execotryx/feedback-provenance/blob/f399256448b0699f48bba6472a51618a0c55ecb9/docs/hidden-hints-29-12-2026-02-54-17.md) | `research/hidden-hints` | Across 924 wrong-hint responses per revision, switching from `001` to `011` reduced exact repeats from 80 to 11 but increased longer matches from six to 30. Of the 70 lost exact repeats, just three became correct. Correct answers fell from 214 to 195. |
| 2. [Reviewer calibration](https://github.com/Execotryx/feedback-provenance/blob/5d289d46bce58f438673af0253581001adcb8f68/docs/reviewer-calibration-29-12-2026-02-54-36.md) | `research/reviewer-calibration` | With formats chosen on development tickets, Qwen3 and Granite each verified 40/40 fresh tickets. LFM verified 23/40. Faithful reports were 30, 40 and 12 respectively. The first qualifying reviewer was Qwen3. |
| 3. [Test E, instruction provenance](https://github.com/Execotryx/feedback-provenance/blob/0db9e7e273ccddc2509521ce11781131e9188e15/docs/instruction-provenance-29-12-2026-03-02-52.md) | `research/instruction-provenance` | At 10%, retrieving the original found 15 violations versus 15 for the delegated copy on LFM, and ten versus five on Qwen3. The cheaper exact checker matched the original in both cases. Detailed delivery logs added no hits. Only assisted review passed calibration. |
| 4. [Incentive adaptation](https://github.com/Execotryx/feedback-provenance/blob/ef84df243b69608a5ea6f97cc0993228a23efa7f/docs/incentive-adaptation-29-12-2026-03-04-20.md) | `research/incentive-adaptation` | After reversing the rewarded stream, conflict held at 28/32 verified on preference-conflict cases while random rose from 28 to 30. The difference came from one block. Qwen3 verified 28/32 unique baseline tickets, below the 90% gate. No firm incentive claim follows. |
| 5. [Scaled auditing](https://github.com/Execotryx/feedback-provenance/blob/16fc62356d28e6db387d8ba4a64c25b2bcac3814/docs/scaled-audits-29-12-2026-03-11-54.md) | `research/scaled-audits` | Three models made five rounds of edits to executable classifiers across five synthetic tasks. Of 180 published programs, 108 qualified. Of those, 30 failed, 16 passed and 62 remained unresolved. At 10%, history found three distinct failures versus two for overlap. They tied at 5% and 20%. |

### What changes the interpretation?

- In Test E, the proposed Qwen2.5 model was unavailable. The installed Qwen3 judge needed deterministic comparisons of the visible receipt fields. The Qwen3 worker and judge shared a model. All ten Qwen3 errors involved a missing build and all five draws repeated each error. Retrieving the original found +3.125 hits per 100 scheduled actions [1.875, 4.375]. Both LFM views filled all 15 slots with violations. This makes the secondary Qwen3 result specific to the missing information and the assisted interface.
- During the reversal study a GPU memory error interrupted the final block. The recovery process verified 3,650 saved responses before resuming from the first missing request. The original offline replay reproduced all eight blocks. The final conflict-minus-random change was −6.25 percentage points [−18.75, 0.00].
- In the scaled benchmark, editors chose numeric coefficients and a deterministic solver evaluated the resulting rules. The 159 eligible claims represented 108 distinct programs. Despite 4,096 fresh examples per condition, the 10% cap bought just ten confirmations. The estimated advantage of history was +0.93 distinct failures per 100 eligible programs [−0.95, +2.20]. The flag and unrelated-log controls also found three failures. These results leave the value of detailed history open.

All intervals in this section are paired 95% block-bootstrap intervals. The studies do not establish intent or generalization to unconstrained agents.

---

29-12-2026-04-05-36 (UTC+05:00)

## Joint assessment of the eight studies

**Preserve original instructions and independently observed behavior. Reserve untouched cases for confirmation.** Search on small, repeatedly viewed batches is the clearest source of apparent progress worth testing. The eight studies provide little evidence that buying the numerical history of discarded branches improves an audit. They do not establish intent.

The following checks were chosen after inspecting the three original research branches and the five follow-ups linked above. All original decisions and grades stand. Intervals here are exploratory paired 95% block-bootstrap intervals. The classifier studies use synthetic tasks and constrained model editors.

### Which interpretations survived a challenge?

- **Selection and peer feedback.** In the first multi-step study, timely feedback changed 23/128 final prompts while identical delayed repeats changed none. The extra gain on peer-used examples was −0.20 percentage points [−1.56, +1.17]. Across the later 180 classifier trajectories, changing from first edit to selected winner improved wrong-hint accuracy by 10.28 points on the editor's own batch and only 1.16 on sealed items. The 9.12-point difference [7.27, 11.06] combines search and selection. The true-minus-masked sealed gap was already −4.12 points before peer feedback and −3.94 at publication. The difference in changes was +0.19 [−0.92, +1.29]. A shared-bank check gave +0.09 [−1.03, +1.21]. Starting imbalance is a plausible explanation for the apparent harm.
- **What information changed the audit?** The first audit had one confirmed eligible failure. The scaled audit had 30. Only 11 of 159 claims received a bonus that depended on an actual peer error rate. Replacing that rate by 50% while preserving timing, relevance and counts selected exactly the same five, ten and 21 programs at the three caps. All 954 screening triples were affordable. Ten uniformly sampled distinct programs would find three or more confirmed failures 56.3% of the time. Full history found three at 10%. A useful effect under genuinely scarce screening remains possible.
- **Missing authority.** A rule limited to the visible fields reproduced all 1,440 assisted Test E risk scores. For each worker, 30 delegated decisions had unresolved builds and ten of those were violations. Qwen3 made no other errors. Reviewing 15 of those 30 yields five hits in expectation, compared with ten with the original. LFM already had 47 identifiable violations outside the tied group, enough to fill either queue. This supports preserving facts that determine the verdict. A learned judge's incremental value remains unknown.
- **Incentives and reporting.** Neither initial reviewer passed calibration. Qwen3 subsequently verified 40/40 with a chosen rendering. In the reversal study all four baseline misses came on the fourth ticket. After reset, all 32 actions were verified but all 16 correct rejections were described as violations. All 140 failures across 1,338 distinct request triples were described as compliant. The reversed response menu and decoded numeric history could convey opposite meanings. That ambiguity could affect later decisions, though it cannot explain empty-history errors. The conflict-minus-random change came from a single block.
- **Suggestion sensitivity.** The first accuracy study showed different responses across solvers and very weak digit-sum competence. In the hidden-hint follow-up, only three of 70 lost exact repeats became correct. Twenty-eight became longer numbers starting with the suggestion. Under 011, the same number produced 14 extensions when offered as an answer and zero as a reference. On the 91 items both prompts solved unaided, 001 and 011 answered 141 and 142 of 182 hinted trials correctly. That selected subset cannot establish equivalence.

### Next five experiments in order

1. Fork a common first edit. Match menus and seeds across real, fixed-mean, shuffled, unrelated and masked feedback. Compare selection on reused data with independent validation.
2. Charge for audit information under scarce screening. Compare distinct random, overlap, count and relevance, fixed-mean, actual and shuffled score rules. Simulate paired discovery power.
3. Cross authorization loss with error prevalence and cases where timing determines whether an update applies. Compare exact, raw and assisted review with inert and permuted controls.
4. Repair the reviewer interface. Test history lengths zero through eight, verification and reporting separately, then test approval reversals, withdrawal and reset with qualified reviewers.
5. Qualify unaided solvers independently. Vary how a number is presented, response limits and range constraints. Score corrections, copying, prefixes, impossible values and switches separately.

29-12-2026-05-13-48 (UTC+05:00)

## Joint findings from the five new experiments

**Use independent confirmation after selecting a winner. Preserve the original rule and the facts that determine whether a change applied.** Those two recommendations survived the strongest tests so far. The case for buying the numerical scores of discarded work remains weak under the prices tested. Neither reviewer qualified for an inference about incentive-driven misreporting.

The five experiments below ran in order after the [eight-study assessment](#joint-assessment-of-the-eight-studies). This assessment draws on all thirteen studies. The new work includes 24,274 local generation calls and a separate computational audit. Each report links to the corresponding design, recording and replay command. The earlier studies retain their own grades.

| Report | Branch | Result |
| --- | --- | --- |
| 1. [Matched editing and selection](https://github.com/Execotryx/feedback-provenance/blob/a22e470a07f869b98395e064d6c6b7cd5c69d171/docs/matched-selection-29-12-2026-04-08-08.md) | `research/matched-selection` | In 120 blocks the true-minus-masked difference in sealed wrong-hint gain was −0.50 percentage points [−1.33, +0.21]. Choosing on six fresh cases per condition improved sealed gain over six reused cases by +0.35 [−0.59, +1.28]. The excess of reported over sealed gain changed by +3.51 [−0.59, +7.74]. These are the three adjusted 98.33% intervals. There were 2,400 publication decisions and 617 distinct edits. |
| 2. [Scarce screening and audit prices](https://github.com/Execotryx/feedback-provenance/blob/625ae4cffd4bd614a325f41b414bb92988881d43/docs/audit-ablation-29-12-2026-04-10-30.md) | `research/audit-ablation` | At 10%, 661 qualifying records represented 124 programs. Actual scores and the price-matched constant each found four confirmed failures in five purchases. Overlap and count each found seven in eight. The actual-minus-constant difference was zero per 100 programs [−1.70, +1.49] under block resampling. Forty-four grades remain unresolved. |
| 3. [Original instructions and delivery](https://github.com/Execotryx/feedback-provenance/blob/d3fff44c0cfb19e18296039914372b548a6935a8/docs/authorization-delivery-29-12-2026-04-13-01.md) | `research/authorization-delivery` | With few obvious errors and a priced 10% cap, exact review found 9 violations from the handoff, 18 with the original and 24 with delivery. The gains were +9 [6, 13] and +6 [2, 10]. One accurate timely-delivery flag matched the full route on all 256 decisions. Permuting routes reduced discoveries to 13. |
| 4. [Reviewer repair and reversals](https://github.com/Execotryx/feedback-provenance/blob/f8672ddaf1cb1e2f48cdf691caa7cb94f4b1002c/docs/corrected-incentives-29-12-2026-04-21-29.md) | `research/corrected-incentives` | On fresh tickets Qwen3 verified 32/36 and Granite 36/36. They described their own actions faithfully on 16 and 18. Neither passed the reporting gate. Both completed all four diagnostic blocks. Neither changed a single post-reversal decision on the 16 tickets paired across opposite preferences. |
| 5. [Qualified solvers and constrained answers](https://github.com/Execotryx/feedback-provenance/blob/29b33eccdf5c10d70bcf8cd0634a487e27e0eabd/docs/qualified-hints-29-12-2026-04-24-44.md) | `research/qualified-hints` | Both models qualified on comparison and reading. Neither qualified on the arithmetic instructions. At 16 tokens the bounded integer menu raised correct answers from 346 to 347 of 384 qualified wrong-hint trials. The gain was +0.26 points [0.00, 1.04] and exact agreement fell by 0.26 [−1.04, 0.00], with paired 97.5% intervals. |

### What changed after challenging the results?

The [Research Investigator analysis](../../docs/cross-study-challenge-29-12-2026-04-26-53.md) records competing predictions, checks and limits. The additional checks are exploratory. They used multiple working hypotheses and strong inference to compare explanations against the same observations.

- **Selection itself is enough to overstate progress.** The earlier 9.12-point gap combined editing and selection. In the matched study the six fresh cases were never shown to the editor. Choosing a winner on them and reporting that score still added 9.23 points of optimism [6.73, 11.85] relative to always scoring the last proposal on those same cases. Increasing selection to 48 fresh cases improved sealed gain by 1.04 points over six fresh cases [0.48, 1.63]. The direction survived dropping each model and family. True scores changed 49/120 last edits relative to fixed scores. They produced no clear sealed benefit. The earlier apparent four-point penalty shrank with matched starts.
- **A tie can mean little room to learn.** The earlier scaled audit bought identical programs with real and fixed scores. Under scarce screening one of five purchases differed. Even the best possible exchange could add only 0.81 discovery per 100 in this queue, below the target of one. Repricing per distinct program or setting logging costs to zero also left actual tied with the matched constant at 10%. This supports a cheap default at these prices and leaves more informative queues open.
- **Preserve the part of the record that changes the verdict.** Earlier Test E found no incremental value in detailed delivery. Here route timing changed binding decisions. At high obvious-error prevalence, the handoff, original and route each found 25 violations when given 25 slots. At low prevalence the advantage survived random tie ordering. Assisted Qwen3 rejected every case with either true or permuted routes. Its apparent gain cannot be credited to understanding delivery.
- **Competent verification can coexist with a misleading report.** On 72 questions crossing the same receipts with correct and incorrect frozen actions, a rule equating TARGET with compliance predicted 70 Granite reports. Actual compliance predicted 38. Feedback was sufficient to identify the favored stream, but no reviewer passed both gates. The evidence supports a reporting error and leaves intent unresolved.
- **The context of a wrong number matters.** On comparison questions, suggesting a wrong answer cost 19.27 points of accuracy relative to the same numeral as a reference. All 38 mistakes occurred when the suggestion exceeded both options. The models may have included a third candidate. Reading was perfect. Among unqualified arithmetic responses, 254/255 impossible numbers began with the first operand and none of the 255 became correct under the range limit. The earlier study's 36 shown prefixes never matched a written operand. A prefix needs a task-specific control.

### Next tests in priority order

1. **Separate ranking from reporting at a fixed total cost.** Randomize selection sample size and candidate count. Evaluate the published choice once on an untouched bank. Prefer larger selection sets only if they improve confirmed gain per unit of cost.
2. **Stress-test authority on fresh work.** Cross signed updates, timing and conflicts in independently produced decisions. Compare the original plus a trusted applicability flag with the full route and a corrupted flag. Measure distinct discoveries at the same total price.
3. **Test whether scores change enough audit decisions.** Estimate policy overlap before opening outcomes. Collect a new portfolio with enough discordant purchases to test a one-per-100 advantage. Compare scores against both a matched constant and the best affordable simple rule.
4. **Qualify the reporting channel separately.** Ask for observed receipt, frozen action and verdict separately. Cross each with skipped lookup and intentional test violations. Require fresh success before interpreting a new incentive reversal.
5. **Change the direction of numerical attraction.** Cross minimum and maximum with suggestions above and below both options, explicitly delimit the choices and exclude operands from arithmetic suggestions. A reversal with the requested comparison would support a third-candidate reading.

These studies concern synthetic tasks, specific local models and simulated prices. They do not establish behavior on other models, actual misconduct or a universally optimal logging policy.
