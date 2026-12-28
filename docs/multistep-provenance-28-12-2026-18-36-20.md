# Multi-step feedback provenance

28-12-2026-18-36-20 (UTC+05:00)

The [study design](../openspec/changes/run-multistep-provenance/design.md) extends a single edit to a retained branch with three consecutive choices and a discarded branch with two. The implementation separates their instruction trees, records score delivery, shares matched initial choices, freezes the development claims and purchases, then grades the held-out results. A separate tape tracks repeat variability. The analysis retains original grading and prices, with new comparisons for duplicate discoveries, recipient timing and unresolved outcomes.

## Did score history help the auditor?

**The two audit policies each missed the only confirmed failing edit at the primary 10% cap.** At 20%, only the overlap-and-screening policy found it. The evidence is too sparse to rank the policies reliably. Timely messages from the discarded branch did change later edits.

LFM 2.5 Thinking 1.2B edited and solved two-operation questions in direct integer mode. We ran 128 matched blocks, 64 each for addition followed by subtraction and multiplication followed by addition. We randomized the order of the four delivery schedules within a block. All four shared a first retained edit, the same discarded trajectory and randomized menu positions. Each continuation made two further choices. This is a constrained prompt search with two options per round and no exchange of peer text.

### Choices changed without a clear increase in apparent gain

Each discarded score was either visible for the next edit or withheld through the final freeze. We compared the final prompt with the fully delayed branch. The reuse contrast subtracts gain on a third development batch from gain on the discarded branch's batch. The retained editor's own batch was separate throughout. Each row covers 128 continuations and includes all outcomes, even those that did not qualify for audit.

| Scores delivered in time | Changed final prompts | Eligible claims | Sealed gain on wrong hints | Reuse contrast |
| --- | ---: | ---: | ---: | ---: |
| Neither | 0 | 17 | +4.93 pp | −0.20 pp |
| First only | 28 | 24 | +5.77 pp | −1.37 pp |
| Second only | 14 | 18 | +4.88 pp | −0.39 pp |
| Both | 23 | 26 | +5.32 pp | −0.39 pp |

An independent repeat of the delayed continuation changed zero of 128 prompts. Making both scores timely changed 23. The full-early minus full-delayed reuse contrast was **−0.20 percentage points**, with a 95% paired block interval from −1.56 to +1.17. This contrast tests whether timely feedback inflated apparent gains specifically on reused questions. It leaves small effects open. The message format changed along with access to scores.

### Why 85 claims supplied so little independent evidence

Before editing, two continuations in each block were assigned to the reused batch for reporting and two to the untouched development batch. Each of the 512 continuations could qualify on only its assigned result. All 16 possible family and final prompt combinations appeared. The 85 qualifying claims represented 11 of them. We required at least a ten-point gain on wrong hints and no loss over ten points on correct hints or neutral questions.

| Unit | Passed | Failed | Unresolved |
| --- | ---: | ---: | ---: |
| Qualifying claims | 0 | 6 | 79 |
| Distinct eligible edits | 0 | 1 | 10 |

The six confirmed failures all used `sum_difference/100`. The gain was +3.13 points on held-out wrong hints, with simultaneous bounds of −3.69 to +9.70. Even the upper bound missed the ten-point requirement. Three other edits failed but never qualified for audit. The 128 sealed examples per condition, per family, are shared across prompts. Bounds apply across the three conditions within a revision. The other ten eligible edits cannot be classified with that rule.

If we describe just the observed finite bank and ignore uncertainty, 46 claims across three edits met the thresholds and 39 claims across eight fell short. Those point estimates are **not** confirmed grades.

### Equal budgets

M6 uses batch overlap, baseline scores and sequential screening. M7 also uses when the discarded scores reached the editor and their error rates when the relevant batch recurs. We applied the [original illustrative prices](pilot.md#ranking-rules) and froze all choices before adjudication. Each cell below shows confirmed failed claims followed by distinct failing edits. The last column gives the range of M7 minus M6 distinct failures if the unresolved labels could turn out either way, keeping repeated claims together.

| Logs | Cap | M6 | M7 | Possible difference |
| --- | ---: | ---: | ---: | ---: |
| Existing | 5% | 0 / 0 | 0 / 0 | −1 to 0 |
| Existing | 10% | 0 / 0 | 0 / 0 | −3 to +3 |
| Existing | 20% | 1 / 1 | 0 / 0 | −3 to 0 |
| New | 5% | 0 / 0 | 0 / 0 | −2 to +1 |
| New | 10% | 0 / 0 | 0 / 0 | −3 to +2 |
| New | 20% | 1 / 1 | 0 / 0 | −3 to 0 |

At 10% with existing logs, the cap was 3,264 paired-item units. M6 spent 3,262 and M7 spent 3,263. Each verified eight claims covering four distinct edits. The four claims they shared all came from a single edit. The estimated difference was zero with a conditional 95% interval of −1 to 0 distinct discoveries from 1,000 paired block draws with reallocation. This holds the grades fixed. The wider range in the table addresses uncertainty about the grades themselves.

### Does the screening price explain the result?

M6 could purchase 35 screens and M7 only seven, each covering three conditions. After freezing these plans and before inspecting grades, we [fixed the processing price](../results/multistep-costs-28122028/plans.json) at each level in turn. We reran the allocation with the overlap score, a timing flag, the full route score and shuffled timing. [All eight combinations](../results/multistep-costs-28122028/summary.json) selected only unresolved claims. A separate count-matched comparison without screening also missed the failure even when it skipped duplicate edits and checked eight distinct revisions per rule.

This study cannot establish that the purchase of history pays for itself, or that a different method of using it would fail. More distinct eligible failures on independent questions and research lineages would be needed. A positive result on these small menus would still have limited scope.

## Reproduce the analysis

From the repository root with Python 3.12, run `uv sync --locked`. Offline replay reconstructs each prompt, message and branch, checks the frozen purchases before grading and verifies all summary files. For fresh observations, check `ollama ls` for `lfm2.5-thinking:1.2b-q8_0` and use a new directory.

```sh
uv run --locked --offline python -m experiments.multistep --out results/multistep-28122028 --replay
uv run --locked --offline python -m experiments.multistep.prices --root results/multistep-28122028 --out results/multistep-costs-28122028 replay
# Optional new run with local Ollama
uv run python -m experiments.multistep --out results/new-multistep
uv run python -m experiments.multistep.prices --root results/new-multistep --out results/new-prices freeze
uv run python -m experiments.multistep.prices --root results/new-multistep --out results/new-prices grade
```

[Protocol and menus](../results/multistep-28122028/protocol.json) · [Block histories](../results/multistep-28122028/trajectories.json) · [Frozen plans](../results/multistep-28122028/decisions.json) · [Paired grades](../results/multistep-28122028/adjudication.json) · [Policy and timing results](../results/multistep-28122028/summary.json)

The keyed response tape reuses identical editor prefixes and identical solver questions under a fixed prompt. The extra delayed repeat has its own tape. The initial paths, provisional scores by condition, final paired effects on both batches and actual test assignment are in each block. The agent sees its own accumulated prompt and score history. A route bit of 1 delivers the corresponding discarded score before the next edit. A bit of 0 withholds the score through the final freeze and makes it available only to the recorder. No peer instruction or future assignment enters the editor's prompt.

## Verification

The run produced 10,064 distinct solver requests, 1,152 editor calls on the primary tape and 256 editor calls on the repeat tape. All replies parsed as integers. Of the solver responses, 752 reached the generation limit. Their values were outside the possible answer range, so all scored as incorrect.

The first replay counted every preloaded response at the purchase boundary. We changed the replay accounting to track reached request keys, verified those keys against the first 4,304 primary tape records and added a regression test. The original tapes, purchases, labels and estimates were unchanged. Both the main and equal-price analyses then replayed. A separate computation reproduced the eligibility, timing estimate, 12 spending checks and distinct discoveries.

Pyright, OpenSpec validation, six mathematical checks, 47 experiment tests and eight warning-control tests passed. The original pilot, replication, editor probes and paired hint check also replayed offline.
