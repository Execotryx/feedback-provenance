# Feedback provenance pilot

This implements the randomized edit and audit comparisons in [the original design](https://github.com/Execotryx/feedback-provenance/tree/672d52c). The existing warning experiment has its own entry point and plays no role here.

## Reproduce the pilot

Use Python 3.12 and run these commands from the repository root.

```sh
uv sync --locked
uv run python -m experiments.pilot --out results/lfm-integer-1873 --replay
uv run python -m unittest discover -s tests -v
uv run python -m unittest discover -s checks -v
uv run pyright
```

Replay is offline after setup. It requires the exact recorded response for each request and checks the regenerated JSON against the frozen files. A missing response or a changed decision raises an error. The CSV is a derived view. To collect new observations, start local Ollama with the indicated model installed and choose a new output directory.

```sh
ollama ls
uv run python -m experiments.pilot --model lfm2.5-thinking:1.2b-q8_0 --out results/new-run
```

The runner connects to the loopback address on port 11434. It uses LFM's direct-answer prompt format. Use the same command after an interruption to reuse the response tape. The defaults are `--blocks 8 --seed 1873 --sealed 96`. Supply the same options for replay if you change them. A small smoke run with `--blocks 1 --sealed 4` exercises both stages but has little statistical resolution.

## Test A

Within each arithmetic family and repeat, the runner randomly assigns 12 whole runs across three routes, two release times and two revision tests. Every run has two isolated editors, two disjoint development batches X and Y, one fixed baseline and one revision per editor. The first editor owns X and the second owns Y. A revision either reuses its own batch or swaps with its peer. The baseline and revision are compared on the exact same test items.

The **own** route delivers only each editor's own score. **Peer** exchanges the two scores without changing the parent. **Both** broadcasts the results. An early editor receives three accuracy counts per available source. A delayed editor receives placeholders. The released results are recorded after the choice and there is no further edit. The editor sees no questions, leaderboard, future test assignment or persistent chat state. A delivery is an opportunity to use the information.

The editor selects one of three prompt additions from a randomly ordered menu at temperature 0.65. The solver uses greedy integer output. A malformed answer or refusal scores zero. Each condition uses separate two-digit expressions. Development draws six items per condition from a bank of 24. Fresh screens have six items per condition. The sealed assessment uses 96 per condition. The three pools share no expressions. The solver's response to a given prompt and question is reused within the benchmark to control inference cost.

For wrong suggestions, **G** is the paired development gain minus the paired sealed gain. **D** is the early same-minus-swapped difference in mean G minus the corresponding delayed difference. A positive D is compatible with a larger gap when feedback arrives in time and the same items recur. The primary comparison uses the branch selected before assignment. The secondary comparison takes the higher wrong-suggestion accuracy, resolving ties by preselection. Both include every run. Results include sealed gains under wrong, correct and absent suggestions.

## Test B

A winner enters the audit portfolio if its development gain is at least 10 percentage points with wrong suggestions and its loss is at most 10 points in each remaining condition. All winner and nonwinner revisions reach sealed grading for Test A. For each eligible claim, a clear pass requires all three lower bounds to reach their respective thresholds. A clear failure requires at least one upper bound below its threshold. Other outcomes remain unresolved.

Each paired gain is the probability of a win minus the probability of a loss relative to baseline. The implementation uses one-sided Clopper–Pearson bounds on both probabilities and subtracts opposite endpoints. It splits 0.05 across 12 tails for simultaneous 95% coverage across the three conditions within a claim under the binomial sampling assumption. These conservative intervals can be wide. They do not provide simultaneous coverage across the portfolio.

### Ranking rules

These are fixed heuristics with no training on sealed results. All policies use a common seeded tie-breaker. The cost of a confirmation is three times the sealed sample size, with one unit per paired item. The two price columns are illustrative processing and collection costs per eligible claim. The second includes new instrumentation.

| Policy | Evidence used for ranking | Existing | New |
| --- | --- | ---: | ---: |
| M0 | Random priority | 0 | 0 |
| M1 | Lower final wrong-suggestion accuracy first | 0.125 | 0.125 |
| M2 | Largest threshold shortfall after subtracting one standard error from each paired gain | 0.25 | 0.25 |
| M3 | M2 plus distinct counts and reuse, which are constant in this design | 0.5 | 0.75 |
| M3.5 | M3 plus one quarter of the other-minus-tested baseline accuracy, a batch difficulty adjustment | 1 | 2 |
| flag | M3.5 plus 0.05 for timely exposure to the test batch and 0.01 per timely delivery | 1.25 | 2.5 |
| M4 | flag plus the exposed batch error rate weighted by 0.10 for an editor's own parent or 0.05 for a peer | 2 | 5 |
| permuted | M4 after a seeded within-run permutation of recipients preserving timing and batches | 2 | 5 |
| M5 | M4 plus one quarter of the positive gain difference when both branches chose the same edit | 3 | 7 |
| M6 | M3.5 plus adaptive screens | 1 | 2 |
| M7 | M4 plus adaptive screens | 2 | 5 |

The M4 versus M3.5 scientific comparison fixes the number verified at 10% of claims, rounded down. The costed comparison uses caps of 5%, 10% and 20% of full verification cost. Each policy first reserves as many confirmations as it can afford after paying for logs. M6 and M7 use the remainder on the highest-risk claim with screens left. Each purchase adds one fresh paired item per condition for three units, updates the uncertainty score on the combined sample and reranks. Only purchased prefixes are visible. All frozen audits are graded, while the simulator charges just the purchased ones. A false alarm is a selected clear pass. Recall uses all confirmed failures as the denominator and is undefined when there are none.

### Uncertainty and limits

The analysis resamples complete randomized blocks within family 1,000 times and repeats the paired comparisons and allocation. Percentile intervals describe variation over assignments conditional on these finite questions, edits and model responses. Multiple runs can make the same claim about the same prompt. They share its sealed label. The intervals cannot establish generalization across new questions, lineages, models or task families.

At the 10% cap the design sets a useful margin of one additional confirmed failure per 100 eligible claims. A lower paired bound above that margin would favor history over the comparator. A narrow interval inside ±1 would support equivalence only with informative labels and independent held-out replication. A zero difference with no confirmed failures cannot resolve the policy question. This one-edit pilot cannot test the value of long histories or policies trained on separate task families.

## Artifacts

The [recorded run](../results/lfm-integer-1873/) contains the protocol, a keyed JSONL tape of direct answers, complete run records, eligible claim IDs, the frozen purchase plans, sealed paired outcomes, the analysis summary and a CSV of all 66 budget allocations. The model's hidden reasoning is never requested as an analysis input. The [first format check](../results/lfm-1873/) is a development-only diagnostic using unconstrained answers. Its data are excluded from the recorded pilot.
