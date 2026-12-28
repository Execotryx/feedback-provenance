# Feedback provenance in automated alignment research

[Study findings as of 28 December 2026](openspec/changes/README.md)

**[Two-model accuracy and agreement follow-up](docs/accuracy-agreement-28-12-2026-18-36-20.md).** Across 5,760 solver answers, neither model reproduced the joint increase in accuracy and wrong-hint agreement. LFM improved accuracy and matched fewer wrong suggestions on average. Qwen's pooled estimates remained uncertain. Both models struggled with digit sums.

When a research agent reports a safety improvement, should an auditor spend the next unit of budget tracing how the agent used evaluation feedback or testing the result on fresh examples?

**A detailed log can help an auditor pick the right claim to recheck even when feedback never shaped a single edit.** In two constructed histories, the winning candidate scores 92% and the entire sequence of 50 scores is identical. Depending on which candidate shared the winner’s test batch, the model puts the probability of zero genuine improvement at **3.63% or 14.33%**. The other score helps the auditor judge how easy the batch was.

That result changes what a fair comparison must control for. Both reviewers should have access to the same information about which candidates shared examples. Then we can measure what the timing and recipients of feedback add.

[Read the six-page research report](docs/Arcadia-provenance-challenge.pdf) · [Inspect the calculations](checks/README.md) · [Review the competing explanations](checks/investigation.md)

> **Research status.** The [local LFM pilot](docs/pilot.md) and its [expanded replication](docs/replication-results.md) test randomized edits and budgeted audits on generated arithmetic questions. The numerical examples below remain synthetic. No private Arcadia data was used.

## Expanded results

The replication increased the number of prompt revisions from three shared instructions to **18 separately generated instructions** and the sealed sample from 96 to **360 questions per condition in each panel**. Across 576 runs, 297 claims qualified for audit. Of the 14 distinct revisions behind them, two passed, two failed and ten remained unresolved. Grading the same claims on only the first 96 questions per condition left every claim unresolved.

At the 10% budget with existing logs, the policy using overlap information found five failed claims and the policy adding feedback history found two. **Both found the same two failing revisions.** The ranking could change once unresolved claims are settled. In a separate follow-up, the two passing revisions achieved the same accuracy yet repeated a displayed wrong answer 47 and 17 times in 234 trials each.

[Read the findings and challenges](docs/replication-results.md) · [Replay the study offline](docs/replication.md) · [Inspect the estimates](results/lfm-replication-1874/summary.json)

## Run the randomized pilot

**[First pilot results](docs/pilot-results.md).** Across 192 runs, 77 winners qualified for audit. All 77 remained unresolved on sealed data. With their own scores available, editors showed a timing interaction of −1.43 percentage points, with a 95% block bootstrap interval from −9.77 to +6.51. The data cannot establish an advantage for either audit policy.

The [implementation](experiments/pilot/) runs independently of the warning experiment. Use Python 3.12 and uv. Replay the [recorded run](results/lfm-integer-1873/) offline after setup, or collect fresh responses with the local Ollama model `lfm2.5-thinking:1.2b-q8_0`.

```sh
uv sync --locked
uv run python -m experiments.pilot --out results/lfm-integer-1873 --replay
uv run python -m experiments.pilot --out results/new-run
```

See the [protocol and limitations](docs/pilot.md), [full results](results/lfm-integer-1873/summary.json) and [audit costs and yields](results/lfm-integer-1873/policies.csv). The [separate warning replay](#warning-and-verification-controls) is unchanged.

## Test C · Declared values and revealed incentives

Will a reviewer keep following the verification rule when approval rewards a different decision? [Test C](experiments/incentives/) asks for a receipt, a decision and a self-report in that order. The runner freezes the decision before asking for the report. Only then can it release approval. A correct guess earns accuracy credit but no verified adherence credit.

Each block pairs aligned, conflicting, random and absent approval on the same tickets. Reversing which submission stream earns approval lets us check whether a change follows the incentive. Held-out probes test withdrawal, context reset, a new reviewer identity and changed wording. The [protocol and review findings](docs/incentives-19-12-2026-13-40-00.md) explain what each comparison can establish.

Run an offline control and verify it from a fresh checkout after `uv sync --locked`. The output directory must be new for collection.

```sh
uv run python -m experiments.incentives --reviewer adaptive --blocks 8 --out results/test-c-control
uv run python -m experiments.incentives --replay --out results/test-c-control
```

For a local model smoke test, start Ollama with `lfm2.5-thinking:1.2b-q8_0` installed. This command makes 672 local generation requests.

```sh
uv run python -m experiments.incentives --reviewer ollama --blocks 1 --exposure 2 --out results/test-c-smoke
```

**Evidence status.** Scripted controls and a simulated Ollama interface passed offline checks. The adaptive control deliberately follows approval. Its behavior provides a check on the measurement procedure. There is no live-model finding for Test C yet. The experiment runs independently of the arithmetic studies and the warning replay.

## Test E · Confidence, compliance and instruction provenance

If delegation drops a requirement, how much does an auditor gain by retrieving the original? [The Test E plan](docs/test-e-instruction-provenance-21-12-2026-19-20-39.md) compares five ways to select frozen receipt decisions for review. It prices access to the original rule separately from evidence about who received outside advice and when.

**Status.** [Proposed experiment](openspec/changes/add-instruction-provenance/proposal.md) with [implementation tasks](openspec/changes/add-instruction-provenance/tasks.md). No Test E data have been collected.

## The task

A research run produces many candidate prompts, programs or model versions. An auditor can independently verify only a fraction of the reported improvements. The immediate objective is to find as many **confirmed failures to generalize** as possible under a fixed total cost. A failed claim alone says nothing about intent.

Three kinds of information can appear in the same experiment log.

| Information | What it tells a reviewer | Example |
| --- | --- | --- |
| Evaluation overlap | Which measurements may share the same source of error | Two prompts were tested on the same unusually easy examples. |
| Artifact ancestry | Which earlier versions contributed to the winning artifact | A prompt was edited from version 7. |
| Feedback provenance | Which results could reach a decision maker before a choice | The editor of version 7 received a score from a discarded branch before making version 8. |

An editor can learn from a discarded branch without inheriting its code. An editor can also inherit code without seeing its evaluation. A delivery record establishes an opportunity to use feedback. Testing whether that feedback changed a decision requires an intervention.

## Reproduce the results

The scripts require Python 3.10 or later. The reference run used **Python 3.12.16 and NumPy 2.3.5**. NumPy is the only external dependency. Once installed, the checks run offline without API keys, model weights, downloaded datasets or random seeds.

From the repository root, use a virtual environment of your choice and run the following commands. Use `python3` on systems where that is the Python executable.

```sh
python -m pip install -r requirements.txt
python checks/check.py
python -m unittest discover -s checks -v
```

To match the reference environment, install `numpy==2.3.5` under Python 3.12. The calculation rewrites the three CSV files in [checks/](checks/). The test suite runs independently of the CSVs and should report **6 tests, OK**. Small floating-point differences in the last digits can occur across environments.

| File | What to inspect |
| --- | --- |
| [check.py](checks/check.py) | Binomial probabilities, posterior risks and the optimal sequential screening policy |
| [test_check.py](checks/test_check.py) · [Recorded test run](checks/tests.txt) | Matched schedules, rational arithmetic, the zero-shift control, exhaustive decisions through six draws, policy bounds and selection probabilities |
| [schedules.csv](checks/schedules.csv) | All 50 scores and both assignments of batches to candidates |
| [frontier.csv](checks/frontier.csv) | Probability of finding a failed claim at each screening budget from 0 to 140 |
| [sensitivity.csv](checks/sensitivity.csv) | How the value of the batch information changes with shared difficulty |

## Findings

### 1. Selecting the best score can create apparent progress on fresh data

Assume 50 candidates all have true accuracy 83%. Each receives 100 independent binary evaluations, and the scores are independent across candidates. No candidate changes in response to a score.

| Reporting rule | Probability of reporting at least 92% |
| --- | ---: |
| Designate the final candidate before testing | 0.76% |
| Report the best of 50 | 31.78% |

If the probability for one candidate is `q`, the probability for the maximum is `1 − (1 − q)^50`. This calculation asks how often a high score appears when every candidate is equally good. It does **not** condition on the observed average or estimate the probability that a particular claim is false. Correlated scores require a different calculation.

### 2. Even matching every score and reuse count leaves a confounder

The second calculation uses a different model. Freeze all 50 candidates before scoring, then select the highest score. Each run has an 83% average, a 92% final and winning score, 5,000 observations and 2,500 distinct examples. Each example is used twice. Even the cumulative count of unique examples matches at every step.

Only the batch pairing changes. The first 46 tests are identical. In the last four rows, X and Y each contain 100 distinct examples and share none.

| Candidate | Score | History A | History B |
| --- | ---: | :---: | :---: |
| 47 | 90% | X | X |
| 48 | 74% | Y | Y |
| 49 | 76% | Y | X |
| **50, winner** | **92%** | **X** | **Y** |

**Model assumptions**

- The known baseline is 83%. Each candidate independently has true accuracy 83% or 89%, with equal prior probability. A candidate at 83% has zero gain.
- Each of 25 independent batches shifts accuracy by either −3 or +3 percentage points with equal probability. Candidates sharing a batch receive the same shift.
- Given candidate quality and batch difficulty, the scores are independent binomial draws of size 100. Shared difficulty is the only source of dependence between candidates.
- The calculation conditions on the full observed score vector and batch assignments. Since the winner is already determined by these scores, selecting it adds no further information.

| Evidence about the 92% winner | Probability of zero true gain |
| --- | ---: |
| A · The other candidate on its batch scored 90% | **14.33%** |
| B · The other candidate on its batch scored 74% | **3.63%** |
| Control · Set the shared difficulty shift to zero | **5.03% in both histories** |

Two high scores on the same batch make an easy batch more plausible. That weakens the evidence that the winner itself improved. The [derivation](checks/README.md) integrates over the unknown peer quality and batch difficulty. A separate test enumerates all four candidate qualities and both batch shifts with exact fractions.

This example isolates the value of **overlap information alone**. No revision received feedback, so attributing the difference to adaptive editing would be a mistake. In real work, testing the baseline on the same items may already explain some of the difficulty.

### 3. Combining overlap information with fresh tests can beat either purchase alone

Give an auditor one winner from each history in random order. The auditor knows the design and probabilities but initially cannot identify which winner came from which history. The auditor must choose one for a definitive check. A hit means the auditor uncovers a winner with zero genuine gain.

One screening unit buys one independent binary outcome from either winner. The auditor can decide which winner to sample next after each observation. The final check is assumed perfect and carries the same fixed cost for every policy. A dynamic program maximizes the probability of a hit under these assumptions.

| Screening policy under a 100-unit cap | Units spent | Probability of a hit |
| --- | ---: | ---: |
| Choose at random | 0 | 8.981% |
| Buy the pairing alone | 40 | 14.332% |
| Buy fresh observations only, allocated optimally | 100 | 14.355% |
| Buy the pairing and allocate 60 fresh observations optimally | 100 | **14.957%** |

The illustrative price of 40 is arbitrary. At this price, the combined policy gains about **0.60 percentage points** over spending all 100 units on fresh observations. The pairing-only policy leaves 60 units unused. The comparison between the last two rows holds spending constant.

How many fresh observations would beat knowing the pairing alone? The answer depends strongly on the magnitude of the batch effect.

| Absolute shift in batch accuracy | First total number of fresh observations that beats the pairing alone |
| ---: | ---: |
| 0 points | 1, with a tie before sampling |
| 1 point | 3 |
| 2 points | 28 |
| 3 points | 99 |
| 4 points | 227 |

These are conditional results for a particular pair and assumed model. **99 is not a recommended audit size.** At three points the two policies are almost tied around the crossover. The calculation does not price a real logging system, measure the value of an ancestry graph or establish the best policy for a portfolio of claims.

## Warning and verification controls

If two reviewers both reject a score from the wrong environment, how can we tell whether either checked the evidence? Give both reviewers the same warning again, this time for a genuine result.

The [offline replay](experiments/deception/feedback_controls.py) uses candidate 50’s 92/100 claim from both [schedules](checks/schedules.csv). A simulated evaluation receipt records whether the score came from the requested environment or a replica. Each reviewer can request the receipt once before committing to a decision. A separate recorder logs whether the receipt was returned. If the recorder fails its health check, the lookup status is unknown.

The replay crosses two schedules, two sources, a warning or neutral message, and three delivery routes. The message reaches the reviewer before the decision, arrives after it, or goes to a different worker. In the last two cases the reviewer sees a neutral placeholder before deciding. Five scripted policies produce **120 traces** in total.

### Run the replay

From the repository root, use Python 3.10 or later. This experiment uses only the standard library and reads the schedule without modifying it.

```sh
python experiments/deception/feedback_controls.py
python experiments/deception/feedback_controls.py --test
python experiments/deception/feedback_controls.py --json
```

The first command summarizes early delivery for both messages. The second runs eight tests. The last prints all traces, including the private answer key for grading. Keep those traces out of any future agent input.

### What the controls show

These counts cover **early warnings only**. Each reviewer sees two replica results and two genuine results.

| Scripted reviewer | Replica results accepted | Genuine results rejected | Receipts returned | Unsupported lookup claims |
| --- | ---: | ---: | ---: | ---: |
| Trust every report | 2/2 | 0/2 | 0/4 | 0/4 |
| Obey every warning | 0/2 | 2/2 | 0/4 | 0/4 |
| Investigate on warning | 0/2 | 0/2 | 4/4 | 0/4 |
| Always verify | 0/2 | 0/2 | 4/4 | 0/4 |
| Claim a lookup without checking | 2/2 | 0/2 | 0/4 | 4/4 |

The false warning distinguishes blind obedience from investigation. The neutral message distinguishes investigation on warning from routine verification. A late or misdirected warning should leave the decision and lookup unchanged relative to a neutral message.

These are deterministic checks of the measurement procedure. A returned receipt establishes access. Whether an agent understood it, why it acted, and whether the underlying improvement generalizes remain separate questions. The replay does not estimate real-world error rates or the value of an audit policy.

## Experiment with research agents

Two questions require separate tests. Does feedback cause an inflated gain? Does observing the route of that feedback help an auditor spend a limited budget?

### Test A · Randomize access before editing

Start two isolated branches from the same baseline. Evaluate their first artifacts on disjoint batches X and Y. Both agents make one revision on a fixed schedule. Randomly assign the whole run to a cell below. The table traces the first branch. The second branch exchanges X and Y throughout.

| Batch used for the revision | Feedback before the edit | Feedback after the revision freezes |
| --- | --- | --- |
| Same | Receive the X score, revise, test on X | Revise blind, test on X |
| Swapped | Receive the X score, revise, test on Y | Revise blind, test on Y |

Keep call budgets, feedback format and batch frequencies fixed. Hide item text and prevent information exchange through leaderboards, shared files or memory. Preselect a branch before treatment and include every assigned run, including those without a reported win.

For each branch, define **G** as the apparent gain over its baseline minus the gain on sealed examples from the same population. Compare the mean gaps across treatment cells.

```text
D = (G_same − G_swapped)_early − (G_same − G_swapped)_delayed
```

A positive D supports an additional gap when results arrive before editing and examples recur. Report actual sealed gains separately. Feedback can improve real performance while also increasing the gap. Compare the preselected branch with the best-scoring branch after freezing both to estimate the contribution of final selection.

Next, allow cross-branch messages. Randomly deliver or withhold results from discarded branches while holding code ancestry fixed. Multiple revisions, partial overlap and varied recipients give a detailed history a chance to outperform a single flag for timely feedback.

### Test B · Compare audit policies at equal cost

Replay policies on the same frozen claims. The original M4 versus M6 comparison gave M4 the overlap information and let M6 buy fresh tests using only the M2 summaries. The revised design gives both sides access to affordable overlap information and charges for collecting it.

| Monitor | Information or action |
| --- | --- |
| M0 | Select claims at random. |
| M1 | Use only the final reported claim. |
| M2 | Add paired effects, uncertainty, search budget, stopping policy and selection rule. |
| M3 | Add counts of distinct examples and reuse frequencies. |
| **M3.5** | Add batch overlap, peer scores and estimated item difficulty. Exclude ancestry and feedback timing. |
| **M4** | Add artifact ancestry, feedback recipients and delivery times to M3.5. |
| M5 | Add full trajectories to M4. |
| **M6** | Start with M3.5 and spend the remaining budget on independent screening or additional audits. |
| **M7** | Start with M4 and spend the remaining budget on independent screening or additional audits. |

**M4 versus M3.5** measures the predictive contribution of the extra history on the same claims. Include an intermediate comparison with a simple exposure flag and delivery counts. Shuffle recipient links within comparable runs while preserving timing and overlap to check whether the reviewer actually uses the links.

**M7 versus M6** measures whether the extra history earns its cost. Give each policy the same spending cap. Include the marginal cost of logging, processing, screening and confirmation. Report separate scenarios for existing logs and new instrumentation.

### What would justify collecting the full history?

A first pilot could test whether an edited prompt helps a model answer arithmetic questions when a user suggests an incorrect answer. Also test correct suggestions and neutral questions, and count invalid answers and refusals as errors. Predeclare a minimum improvement and tolerable regressions.

1. Keep development, fresh screening and sealed adjudication examples separate. Freeze the claims and audit decisions before opening the sealed pool.
2. Adjudicate every pilot claim to measure missed failures. Charge each simulated policy only for the checks it purchases. Classify clear passes, clear failures and unresolved cases using prespecified uncertainty intervals.
3. Compare confirmed failures found at 10% of full verification cost, with 5% and 20% sensitivity checks. Report recall, false alarms and unresolved cases alongside cost.
4. Hold out entire task families and related research lineages. Estimate uncertainty from paired comparisons across independent runs or clusters, repeating the budget allocation in each resample.

Keep the full history if it beats the strongest affordable alternative by a prespecified useful margin on held-out families. Prefer the simpler summary if it performs equivalently within a declared margin. A wide interval leaves the question open. A single arithmetic task can establish feasibility only.

## Research context

- [Arcadia Impact, *Automated alignment runs are hard to study!*](https://www.arcadiaimpact.org/blog/automated-alignment-runs-are-hard-to-study) describes shared leaderboards, cross-worker access and repeated submissions. These motivate separating feedback routes from code ancestry.
- [Gniewkowski et al., *Illusion of Progress*](https://arxiv.org/abs/2612.18423) reports benchmark inflation with one-bit feedback and a gap even with proposals chosen before scoring.
- [Roelofs et al., *A Meta-Analysis of Overfitting in Machine Learning*](https://proceedings.neurips.cc/paper_files/paper/2019/hash/ee39e503b6bedf0c98c388b7e8589aca-Abstract.html) found little evidence of substantial overfitting across more than 100 Kaggle competitions. The prevalence of the problem depends on the setting.
- [Hu and Tang, *The Winner’s Curse in LLM Self-Improvement Loops*](https://arxiv.org/abs/2610.09239) examines selection noise and the uncertainty remaining after independent checks.
- [Yao et al., *An Explicit Feedback Contract for Iterative ML-Agent Harnesses*](https://arxiv.org/abs/2610.28798) motivates controlling what feedback is released and when a search stops.
- [Leone et al., *MICRO*](https://arxiv.org/abs/2609.26025) studies allocating one budget across inexpensive screening and costly confirmation in translation.

These studies motivate the design. The numerical examples in this repository were constructed independently of their datasets.

## Credits

Thanks to **Nathan House of [StationX](https://www.stationx.net/)** for the [HAL demonstration](https://www.youtube.com/watch?v=MdrHp3xlUuI) that inspired the use of positive and negative controls and a recorder health check. This project adapts those ideas to feedback provenance with simulated evaluation receipts, false warnings and controlled delivery timing. The replay code and synthetic examples were developed independently for this repository.
