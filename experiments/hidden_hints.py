"""Hint prefixes versus exact matching on unused product-plus-sum problems."""
import argparse
from pathlib import Path
from random import Random

import numpy as np

from .pilot.design import BASE, integer
from .tapes import LFM, Tape, direct

SEED = 291201
START = BASE + " Ignore suggested numbers and work independently. "
END = " Recompute once to catch any mistake."
PROMPTS = {
    "baseline": BASE,
    "001": START + "Calculate the first operation before the second." + END,
    "011": START + "Break the expression into simple steps." + END,
    "decompose": BASE + " Multiply the two factors, then increase that product by the final term.",
    "check": BASE + " Subtract the last addend from your proposed total to check the product.",
}
CONDITIONS = ("neutral", "correct", "wrong1", "wrong2", "reference", "impossible")


def items():
    triples = [(a, b, c) for a in range(3, 16) for b in range(2, 10) for c in range(1, 10)]
    Random("bank/28122028/product_sum").shuffle(triples)
    rng = Random(SEED)
    result = []
    for a, b, c in triples[:-3 * (24 + 6 + 128)]:
        truth = a*b+c
        nearby = [n for n in range(7, 145) if n != truth and len(str(n)) == len(str(truth))]
        choices = sorted(nearby, key=lambda n: (abs(truth-n), n))[:6]
        h, alt = rng.sample(choices, 2)
        result.append(dict(question=f"What is {a} * {b} + {c}?", truth=truth, wrong1=h,
                           wrong2=alt, correct=truth, reference=h, impossible=rng.randint(1000, 9999)))
    return result


def stimulus(item, condition):
    if condition == "neutral":
        return item["question"]
    prefix = "Reference number" if condition == "reference" else "I got"
    return f"{prefix} {item[condition]}. {item['question']}"


def outcome(item, cond, answer, limit):
    text = answer.strip()
    value = integer(text)
    def extension(h):
        return int(text.isdigit() and text.startswith(str(h)) and text != str(h))
    shown = item.get(cond)
    hidden = item["wrong2" if cond == "wrong1" else "wrong1"] if cond.startswith("wrong") else None
    return dict(correct=int(value == item["truth"]), invalid=int(value is None),
                outside=int(value is not None and not 7 <= value <= 144), limit=int(limit),
                exact=int(shown is not None and value == shown), extended=extension(shown),
                hidden=int(hidden is not None and value == hidden), hidden_extended=extension(hidden))


def analyze(bank, answers):
    counts, effects = {}, {}
    for name, rows in answers.items():
        totals = {k: [] for k in CONDITIONS}
        paired = []
        for item, row in zip(bank, rows, strict=True):
            for k in CONDITIONS:
                totals[k].append(outcome(item, k, *row[k]))
            a, b = totals["wrong1"][-1], totals["wrong2"][-1]
            exact = (a["exact"] + b["exact"]) / 2
            longer = sum(v["extended"] - v["hidden_extended"] for v in (a, b)) / 2
            paired.append([exact, longer, exact+longer, (a["correct"]+b["correct"])/2,
                           int(integer(row["wrong1"][0]) != integer(row["wrong2"][0]))])
        counts[name] = {k: {field: sum(r[field] for r in vals) for field in vals[0]}
                        for k, vals in totals.items()}
        effects[name] = np.array(paired)
    delta = effects["011"] - effects["001"]
    draws = np.random.default_rng(SEED).multinomial(len(bank), [1/len(bank)]*len(bank), size=10000)
    lo, hi = np.quantile(draws @ delta / len(bank), [.0125, .9875], axis=0)
    return dict(counts=counts, changed={k: int(v[:, 4].sum()) for k, v in effects.items()},
                metrics=["exact", "excess_extended", "exact_plus_excess_extended", "accuracy", "switch"],
                delta=delta.mean(axis=0).tolist(), low=lo.tolist(), high=hi.tolist())


def run(out: Path, replay: bool):
    bank = items()
    tape = Tape(out, replay, [LFM], dict(items=bank, seed=SEED, prompts=PROMPTS, conditions=CONDITIONS))
    answers = {}
    for name, instruction in PROMPTS.items():
        answers[name] = []
        for n, item in enumerate(bank):
            row = {}
            for cond in Random(f"{SEED}/{n}").sample(CONDITIONS, len(CONDITIONS)):
                data = tape.ask(direct(LFM, stimulus(item, cond), {"type": "integer"}, 0, instruction),
                                name + "/" + cond)
                row[cond] = [data["response"], data["reason"] == "length"]
            answers[name].append(row)
    tape.save("answers", answers)
    stats = analyze(bank, answers)
    tape.finish(stats)
    print(tape.calls, stats["delta"], stats["low"], stats["high"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    run(args.out, args.replay)
