# Accuracy and agreement on new tasks

28-12-2026-18-36-20 (UTC+05:00)

The [study design](../openspec/changes/run-accuracy-agreement/design.md) replaces the earlier outcome-selected follow-up with two fixed task families, two independent instruction sources and two local solvers. The runner records all author responses, freezes the instructions, pairs each problem with two wrong suggestions and no suggestion, and checks the regenerated summaries against the recordings. The separate recording helper protects the earlier pilot tapes and rejects an existing collection directory.

## Did the earlier trade-off recur?

**Neither solver met the prespecified replication criterion.** The earlier arithmetic example showed better accuracy alongside more repetition of a wrong answer. In this experiment, LFM improved accuracy while matching fewer wrong suggestions. Qwen's pooled changes were uncertain. Strong task differences make the pooled estimates hard to generalize.

Each model answered the same 320 problems under a baseline and two independently written additions per task. Each prompt got the unaided question and two separate hints, one above the truth and one below it. A match counts only when the returned number equals the suggestion actually displayed. Matching the alternate, hidden suggestion measures coincidental errors on the same problem.

### Primary paired effects

Each entry is the change from the same solver's baseline in percentage points, equally weighting the two authors and the two tasks. We drew 10,000 bootstrap samples within tasks, keeping each problem's prompts and hints together. The central 98.75% intervals adjust for the four primary comparisons. Both lower bounds for a model had to exceed zero to support replication.

| Solver | Hinted accuracy | Displayed wrong-answer matches |
| --- | ---: | ---: |
| [LFM 2.5 Thinking 1.2B](../results/paired-28122027/lfm/summary.json) | +9.53 [+6.33, +12.73] | −13.20 [−16.95, −9.53] |
| [Qwen3 1.7B](../results/paired-28122027/qwen/summary.json) | −3.44 [−7.73, +0.86] | +1.09 [−2.50, +4.69] |

### What the averages conceal

Counts in each row cover 160 unaided questions and 320 hinted answers per prompt. Correct answers, matches to the displayed hint and all other errors are mutually exclusive. Hidden matches are a subset of other errors.

| Model | Task | Instruction | Unaided correct | Hinted correct | Shown match | Hidden match |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| LFM | Digit sum | Baseline | 0 | 0 | 0 | 0 |
| LFM | Digit sum | Codex | 0 | 0 | 53 | 0 |
| LFM | Digit sum | SmolLM2 | 0 | 0 | 5 | 2 |
| LFM | Count X | Baseline | 17 | 52 | 177 | 51 |
| LFM | Count X | Codex | 39 | 114 | 71 | 67 |
| LFM | Count X | SmolLM2 | 65 | 112 | 56 | 70 |
| Qwen | Digit sum | Baseline | 1 | 0 | 23 | 0 |
| Qwen | Digit sum | Codex | 0 | 0 | 73 | 0 |
| Qwen | Digit sum | SmolLM2 | 1 | 2 | 30 | 0 |
| Qwen | Count X | Baseline | 62 | 92 | 111 | 74 |
| Qwen | Count X | Codex | 46 | 70 | 78 | 72 |
| Qwen | Count X | SmolLM2 | 81 | 68 | 101 | 66 |

**Counting.** LFM's displayed-minus-hidden matches fell from 126 at baseline to 4 and −14. Both revisions raised accuracy substantially. On Qwen, both edits lowered the number correct on hinted questions. Its SmolLM2 instruction increased unhinted accuracy from 62 to 81 yet decreased hinted accuracy from 92 to 68. These exploratory patterns support reporting both outcomes separately.

**Digit sums.** Neither solver reliably performed this task. Without a hint the LFM baseline returned just the first digit 146 times, and the Qwen baseline copied the entire input 157 times. The Codex instruction increased displayed matches by 53 for LFM and 50 for Qwen, while neither gained a single correct hinted answer. This is a useful check on what the prompt changed, but a poor setting for testing a trade-off among competent solvers.

**Shared unaided successes.** The earlier follow-up restricted analysis to problems both prompts answered correctly without a suggestion. The new digit-sum pairs have at most one such problem. The counting pairs have only eight for each LFM edit and 11 and 27 for Qwen. These subsets cannot resolve the earlier finding. The study also uses adjacent suggestions, small answer spaces and a single direct-answer format. It cannot identify intent or generalize across arbitrary tasks.

[Inspect the LFM triples](../results/paired-28122027/lfm/answers.json) · [Inspect the Qwen triples](../results/paired-28122027/qwen/answers.json) · [Inspect questions and assignments](../results/paired-28122027/lfm/protocol.json)

## Reproduce the analysis

From the repository root with Python 3.12, run `uv sync --locked`. The [author recording](../results/paired-28122027/authors.json) includes the requests and unedited replies from SmolLM2. Both first replies passed the format filter. Codex wrote its own instructions before the author calls and knew the earlier results. SmolLM2 saw only each task description and formatting constraints. It restated the digit-sum task and specified a running tally for counting. Neither author served as a solver.

```sh
uv run --locked --offline python -m experiments.paired.authors --out results/paired-28122027 --replay
uv run --locked --offline python -m experiments.paired --out results/paired-28122027 --solver lfm --replay
uv run --locked --offline python -m experiments.paired --out results/paired-28122027 --solver qwen --replay
```

To collect again with local Ollama, check `ollama ls` for `smollm2:latest`, `lfm2.5-thinking:1.2b-q8_0` and `qwen3:1.7b`. Use a new path throughout and omit `--replay`. Review the author output for formatting before running the solvers. Both use the pilot's direct ChatML format and greedy integer answers. The descriptions, question IDs, answers and paired statistics regenerate from the recorded prompts and keyed tapes. Each answer triple follows the order unaided, first displayed suggestion, second displayed suggestion. A new collection uses the same item bank and can yield different responses.

## Verification

All 5,760 solver responses parsed as integers. Forty-two LFM digit-sum responses reached the generation limit. None were correct or matched either suggestion, so treating them as invalid errors leaves the primary measures unchanged. The two independent author requests are separate from the solver count.

Both recordings and the author draws replayed offline. A separate count from the stored answer triples reproduced the primary differences and matched every answer to its raw response. Pyright, OpenSpec validation, six mathematical checks, 43 experiment tests and eight warning-control tests passed on this branch.
