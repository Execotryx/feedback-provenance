# SPAR Arcadia • Why an audit can succeed without adaptive editing

These deterministic examples test an inference in the proposal. They do not measure real agent behavior. No calls to any model, network, or project repository are required.

## Run

Use Python 3.10+ and NumPy. Tested on Python 3.12.16 with NumPy 2.3.5. If needed, install the dependency with `python -m pip install numpy`. From the extracted folder run

```sh
python check.py
python test_check.py
```

The first command recreates the CSV files next to the script. The second runs six checks. The captured test run is in tests.txt.

## One fixed candidate or the best of 50?

The first check assumes 50 independent scores distributed as Binomial(100, 0.83), where every candidate has the same true accuracy. Let q be the probability that a single score reaches 92. A predesignated final candidate has probability q = 0.0076189. The maximum reaches 92 with probability 1 - (1 - q)^50 = 0.317781. No choices depend on feedback until final selection. This is a tail probability under a hypothetical null, unconditional on the observed mean. It is not the posterior probability of failure given a score of 92. Correlated candidates need a different calculation.

## Two matched histories

The second check uses a different model. Candidate i has independent true accuracy p_i equal to 0.83 or 0.89 with equal probabilities. The reference accuracy is 0.83 and known. Each of 25 independent batches contains 100 distinct examples. Each batch has a hidden, equiprobable difficulty shift d = -0.03 or +0.03. A candidate receives a binomial score with probability p_i + d. Conditional on the batch shift and candidate types all outcomes are independent. Shared batch difficulty is the only dependence. Integrating out d gives the target mean p_i. A fresh screen samples a new independent example with a new independent shift on every draw.

All 50 artifacts are fixed before any scores are seen. Both schedules in schedules.csv give the same ordered 50 scores, mean 83, maximum 92, final 92, 5,000 observations, 2,500 distinct examples, two uses per example, and the same cumulative unique-example counts. Only the pairing in the last four rows changes. For each history condition on the complete score vector and its schedule. The winner is a deterministic function of the vector. Selection introduces no additional likelihood factor here.

Let f(k,p) denote the binomial mass for k of 100 at rate p. For peer score s, each possible winner quality p has weight

    w(p,s) = sum over d and u of f(92,p+d) f(s,u+d)

where u is the peer quality. The uniform prior factors cancel, as do the other independent groups. Then

    q(s) = w(.83,s) / [w(.83,s) + w(.89,s)]

The posterior no-gain probabilities are h = q(90) = 0.1433171 and l = q(74) = 0.0363051. The test script also integrates all four candidates and both relevant shifts directly with exact fractions. If the common shift is zero the two risks coincide. If the true batch shift is observed, the peer score adds no further information conditional on that shift. No special claim is made for these parameter choices or this constructed score vector. Its probability in real runs is unknown. A measured baseline on the same batch could explain some of the difficulty and should be included in a real audit.

## The cost of the missing information

Condition on one independent winner of each history, shuffled uniformly, without disclosing the order. The blind policy knows this design and its model. Either policy must choose one for a perfect final audit at the same fixed cost. A hit means the chosen claim has true accuracy 0.83. One cost unit buys one fresh binary observation of either candidate. The baseline is known. Costs for measuring an unknown baseline or noisy adjudication are absent in this example. The comparison is conditional on the matched pair, not a population return estimate.

Both winners are low with probability h*l and exactly one is low with probability r = h(1-l) + l(1-h). Neither policy can change the payoff when qualities coincide. Conditional on a single low winner the probability that it is the left claim is 1/2 for the blind policy. It is h(1-l)/r after buying the pairing and putting the 90-peer claim on the left. Hence expected hits are

    h*l + r * V(b, prior)

where V is the optimal probability of identifying the low winner when exactly one is low and b fresh outcomes remain. Conditioning here works because the two equal-quality states contribute a constant to the unconditional objective for every policy. A policy does not need to observe whether the qualities coincide.

For state (a,b), the left-minus-right success and failure counts, the log odds of left being low conditional on one low are

    logit(prior) + a log(.83/.89) + b log(.17/.11).

With zero samples left choose the larger posterior probability. Otherwise compute expected value for sampling the left and right claim separately, update (a,b) by +1 on the left or -1 on the right in the appropriate coordinate, and take the better action. This finite recursion uses no sampling approximation. The tests compare it with a brute-force recursion retaining all four quality states through six draws, and a feasible even-split policy for 0 to 140 draws.

- frontier.csv gives the total number of fresh outcomes across the two winners, the optimal fresh-only hit probability, the hit probability for only buying the pairing, a hybrid where the pairing costs 40 units and the remainder buys fresh outcomes, and the even-split fresh policy when applicable. Empty cells mean infeasible or an odd total count. A different price of the pairing for every row is implicit only for the pairing-only comparison. The hybrid has one fixed illustrative price.
- sensitivity.csv changes the absolute common batch shift, leaving the rest fixed. It reports the first integer total of adaptive fresh observations strictly beating the pairing alone. With no shift, there is a tie before buying any fresh data. With a three-point shift the values at 98 and 99 draws are 0.1431544 and 0.1433535, straddling 0.1433171. These finely separated values have no empirical precision.
- The cheap feature here is the score of the other artifact evaluated on the winner's batch. It requires the co-evaluation link. If obtaining it requires full logging, charge that cost. It never uses a parent relation, feedback time, or trajectory.

## Limits

The examples only disprove the inference that a win for a rich monitor must reflect adaptive editing. A monitor exposing only live feedback edges would have no such edges in the constructed histories. Its overlap-aware comparison arm would still be useful. Real screening can have correlated or shifted outcomes, uncertain baselines and an option to buy more final audits. The companion note describes a two-branch experiment and a separate portfolio evaluation for these questions.
