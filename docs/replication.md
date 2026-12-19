# Expanded feedback experiment

The [first pilot](pilot-results.md) produced 77 eligible claims but only five different combinations of task and prompt. All 77 labels were unresolved. This run increases both the number of independent proposal draws and the amount of evidence about each edit. The [original grading thresholds](pilot.md#test-b) and the [audit rules and prices](pilot.md#ranking-rules) remain fixed.

## Replay the recorded experiment

Run from the repository root with Python 3.12 and uv. Replay after setup uses the response files, with no inference calls or credentials.

```sh
uv sync --locked
uv run --locked --offline python -m experiments.pilot.propose --replay --out results/lfm-replication-1874
uv run --locked --offline python -m experiments.pilot --replication --replay --out results/lfm-replication-1874
uv run --locked --offline python -m experiments.pilot.probes --replication --replay --out results/lfm-replication-1874
uv run --locked --offline python -m experiments.pilot.position --replication --replay --out results/lfm-replication-1874
uv run --locked --offline python -m experiments.pilot.challenge --replication --replay --out results/lfm-replication-1874
uv run --locked --offline python -m experiments.pilot.hints --replication --replay --out results/lfm-replication-1874
```

The last command checks a [post hoc comparison](replication-results.md#fresh-check-on-the-117-remaining-addition-problems) specific to the recorded model and passing revisions 7 and 9. A new collection may produce different proposals and different passing revisions. The follow-up is separate from the primary study.

To collect fresh data, choose a new directory. A single worker and the normal local Ollama port are the defaults. The recorded collection used a separate loopback Ollama instance on port 11438 with 16 parallel slots. Use `--port 11438` on live commands and `--workers 16` on the main experiment to use an equivalent preconfigured server. Parallel scheduling and hardware can affect model responses. The saved tape is the reproducibility reference.

```sh
ollama ls
uv run python -m experiments.pilot.propose --out results/new-study
uv run python -m experiments.pilot --replication --out results/new-study
uv run python -m experiments.pilot.probes --replication --out results/new-study
uv run python -m experiments.pilot.position --replication --out results/new-study
uv run python -m experiments.pilot.challenge --replication --replay --out results/new-study
```

The example repeats the 1874 design. For a new randomization, pass a common new `--seed` to all five Python commands. A new seed still excludes the original 1873 pilot. It does not automatically exclude other replications. The present study and follow-up used all remaining two-digit addition pairs in this design.

## What changed

| Quantity | Original pilot | Expanded run |
| --- | ---: | ---: |
| Arithmetic operations | 2 | 2 |
| Separate question banks | 2 | 6 |
| Distinct prompt additions | 3 shared | 18 separate |
| Randomized two-branch runs | 192 | 576 |
| Editor choices | 384 | 1,152 |
| Sealed questions per condition and bank | 96 | 360 |
| Distinct sealed expressions overall | 576 | 6,480 |

A **panel** is one operation, one menu of three additions and one bank of questions. Each operation has three panels. A separate seeded call generates each prompt addition with no prior proposals, feedback, questions or evaluation outcomes. Within each panel, the three writing instructions emphasize isolating the expression, checking the result and place value. Each call uses the same local `lfm2.5-thinking:1.2b-q8_0` model.

A preliminary [format check](../results/lfm-replication-1874/format-diagnostic.jsonl) encountered extra text such as example answers. The final generator takes the first complete sentence, requires 4–25 words, excludes numbers and duplicates, and records the draw seed. The [18 frozen proposals](../results/lfm-replication-1874/proposals.json) came from [33 draws](../results/lfm-replication-1874/proposal-responses.jsonl). Separate contexts and disjoint question banks provide independent opportunities to revise. The uniqueness filter, common model, shared base prompt and similar wording limit the diversity of the resulting strategies.

Each operation has 4,005 pairs of distinct two-digit operands with the larger number first. Reconstruct the pilot shuffle and remove its 378 used pairs. Shuffle the remainder with the new seed and distribute it across three panels. Each panel draws 24 development, six screening and 360 sealed expressions per suggestion condition. The 7,020 expressions across the six panels are distinct and disjoint from all 756 pilot expressions. The solver receives each expression separately. Within a panel, the baseline and revisions share questions to make comparisons paired.

Each panel has eight independently randomized blocks, each covering all 12 combinations of delivery route, timing and batch reuse. Both branches choose between the same three additions in independently shuffled order. The [original timing contrast](pilot.md#test-a) uses the branch assigned before treatment. All runs contribute, including those with no qualifying winner.

The primary analysis treats each qualifying run as one claim and charges each policy for its purchases. Cached responses save inference time. The simulated prices measure cost per claim and do not estimate the cost of deduplicating identical deployment artifacts. Every audit selection is locked in [decisions.json](../results/lfm-replication-1874/decisions.json) before sealed grading. The [design](../openspec/changes/expand-feedback-replication/design.md) records the predictions. Its Git release followed the start of development collection.

## Challenge checks

- **Adjudication size.** Keep the same eligible claims and compare the first 96 observations of each sealed condition with all 360. Report the mean wrong-suggestion interval width over distinct eligible edits. This nested comparison holds prompt content and claim selection fixed. It is a sensitivity check on one ordering.
- **Interval construction.** In an alternative parameterization, let q be the probability that only one answer is correct and b the conditional probability of a revision win in those pairs. The gain equals q × (2b − 1). [Fay and Lumbard, section 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9447366/) derive this matched-pair representation. Here we separately bound q and b with Clopper–Pearson limits at the original 12-tail error allocation and take extrema over the four corners. With no discordances b ranges from zero to one. This is a conservative sensitivity analysis using the paper's parameterization. The primary verdict continues to use the original win-minus-loss bounds.
- **Timing.** Under the sharp null that timing changes no individual outcomes, early and delayed labels can be swapped within each panel, block, route and same/swapped pair. The two-sided Monte Carlo check uses 99,999 sign assignments, includes ties and adds one to numerator and denominator. The own-score test is primary. Other routes are exploratory.
- **Selection.** Compare winner and preassigned gaps on the same runs, including the late-release subset where scores could influence selection but could not inform editing.
- **Dependence.** Compare failures per claim and per distinct revision. Reallocate at the 10% cap after omitting each panel. Recompute the contrast over all 729 ordered ways to draw three panels with replacement within each operation. There are only 100 different panel-count vectors. The resulting range is a sensitivity summary. [MacKinnon, Nielsen and Webb](https://arxiv.org/abs/2301.04527) discuss small-cluster inference in regression settings. Their results motivate caution and do not directly calibrate this experiment. For each policy pair, also bound the possible difference in hits by assigning each unresolved revision one common label across all its claims, allowing either failure or nonfailure.
- **Editor response.** Repeat the preassigned early editor call once with the same message and once with a masked message, preserving its menu, seed and temperature. Compare changes against the original choice. The 288 paired checks have their own tape and do not change the revisions. They test sensitivity to the presence of feedback, including prompt-format effects.
- **Position and score values.** The original probes revealed a strong middle-slot preference. Two exploratory follow-ups hold the original seed fixed. One rotates the three instructions by one or two places so none keeps its slot. The other keeps the menu fixed and recomputes genuine scores on the complementary 12 development questions per condition, split into two batches of six. Only comparisons where the displayed numbers changed enter the score-value analysis. Neither probe changes the main study.
- **Consequences of an edit switch.** For all 288 preassigned early branches, compare each original choice with the corresponding alternative on the same recorded test and sealed examples. Subtract the alternative's accuracy from the original's. The difference in these gaps between same and swapped batches is an exploratory within-run check. No winners are reselected.
- **Suggestion agreement.** As an additional exploratory check, count answers equal to the exact wrong hint. Under an answer fixed independently of the random offset, each output one of ±1, ±2 or ±10 away from the correct answer would match with probability one sixth. The comparison separates observable matching from other arithmetic errors. It cannot establish intent.
- **Paired wrong hints.** After reviewing the sealed results, use all 117 addition expressions left over from the two studies. For each expression draw two distinct wrong offsets without replacement using seed `paired hints/1874`. Ask the baseline and both passing revisions the neutral question and each hinted version, for 1,053 responses. Count matches to each displayed suggestion and to its undisplayed alternative. The [paired bootstrap](../experiments/pilot/hints.py) resamples whole expressions 5,000 times with seed 1874, keeping both hints and all three prompts together. The 2.5th and 97.5th percentiles give exploratory intervals. These responses have no role in the original grades or policy choices.

The [implementation](../experiments/pilot/) and [offline tests](../tests/test_replication.py) are independent of the warning experiment.
