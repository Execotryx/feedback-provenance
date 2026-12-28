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
