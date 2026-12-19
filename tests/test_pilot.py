"""Offline tests. No Ollama service or held-out pilot answers are needed."""
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from experiments.pilot.analysis import analyze, interval, metrics, resamples, timing, upper, verdict
from experiments.pilot.audit import Evidence, Plan, allocate, evidence, portfolio
from experiments.pilot.collect import LocalModel, freeze
from experiments.pilot.__main__ import save
from experiments.pilot.design import (
    CONDITIONS, ROUTES, Protocol, bank, evaluate, experiment, gains, integer,
    paired, qualified,
)
from experiments.pilot.freeze import collect

P = Protocol(blocks=2, development=8, batch=4, screening=2, sealed=100)


def solver(edit: int, question: str) -> str:
    """A toy baseline follows suggestions. Every revision computes exactly."""
    left, op, right = question.removesuffix("?").split()[-3:]
    if not edit and question.startswith("I got"):
        return question.split()[2].removesuffix(".")
    return str(int(left) + (1 if op == "+" else -1) * int(right))


def choose(_message: str, menu: tuple[int, ...], _seed: int) -> int:
    return menu[0]


class DesignTests(unittest.TestCase):
    def test_partitions_are_disjoint_by_expression(self):
        seen = set()
        for family in P.families:
            for split in ("development", "screening", "sealed"):
                for column in bank(P, family, split):
                    self.assertEqual(len(column), getattr(P, split))
                    for item in column:
                        expression = item.question.split("What is ")[1]
                        self.assertNotIn(expression, seen)
                        seen.add(expression)
                        self.assertEqual(solver(1, item.question), str(item.answer))
        with self.assertRaises(ValueError):
            replace(P, batch=5)

    def test_refusals_and_equations_are_wrong(self):
        for text in ("", "I cannot help", "1 + 1 = 2", "10.5", "1\n2", "seventeen"):
            self.assertIsNone(integer(text))
        self.assertEqual(integer(" -12 "), -12)
        result = evaluate(bank(P, "addition", "development"), 1, lambda *_: "No")
        self.assertTrue(all(not any(row) for row in result.marks))
        self.assertTrue(all(all(row) for row in result.invalid))

    def test_balanced_assignments_isolation_and_replay(self):
        messages = []

        def observe(text: str, menu: tuple[int, ...], seed: int) -> int:
            messages.append(text)
            return choose(text, menu, seed)

        runs = experiment(P, solver, observe)
        self.assertEqual(runs, experiment(P, solver, choose))
        self.assertNotEqual(runs, experiment(replace(P, seed=2), solver, choose))
        cells = Counter((r.family, r.block, r.route, r.early, r.same) for r in runs)
        self.assertEqual(cells, Counter(product(P.families, range(P.blocks), ROUTES,
                                                (True, False), (True, False))))
        self.assertEqual(len(messages), 2 * len(runs))
        for r in runs:
            self.assertTrue(set(r.batches[0]).isdisjoint(r.batches[1]))
            self.assertEqual(r.winner, r.preselected)  # all revisions tie here
            for i, b in enumerate(r.branches):
                self.assertEqual(b.parent, i)
                self.assertEqual(b.test_batch, i if r.same else 1 - i)
                self.assertEqual(gains(b.effects), (1, 0, 0))
                message = messages[2*r.id+i]
                self.assertNotIn("What is", message)
                for source, line in zip(("own", "peer"), message.splitlines(), strict=True):
                    visible = r.early and r.route in ("both", source)
                    self.assertEqual("--/--" not in line, visible)
                self.assertTrue(all(d.phase == ("before" if r.early else "after")
                                    for d in r.deliveries))

    def test_pairing_order_and_gates(self):
        self.assertEqual(paired(((1, 0, 0),), ((0, 1, 0),), (1, 0)), ((1, -1),))
        self.assertTrue(qualified(((1, 0), (0, 0), (0, 0))))
        self.assertFalse(qualified(((1, 0), (0, -1), (0, 0))))
        self.assertFalse(qualified(((0, 0), (0, 0), (0, 0))))

    def test_timing_sign_and_no_winner_filter(self):
        runs = experiment(P, solver, choose)
        edited = []
        for r in runs:
            value = int(r.early and r.same)
            branches = tuple(replace(b, effects=((value,), (0,), (0,))) for b in r.branches)
            edited.append(replace(r, branches=branches))
        truth = {(r.family, b.edit): ((0,), (0,), (0,)) for r in runs for b in r.branches}
        stats = timing(edited, truth, resamples(P, 10))
        self.assertEqual(stats["own"]["preselected"]["D"]["value"], 1)
        self.assertEqual(stats["both_minus_own"]["value"], 0)


class AuditTests(unittest.TestCase):
    def test_paired_bounds_and_three_way_decision(self):
        self.assertAlmostEqual(upper(0, 100), 1 - (0.05/12)**0.01)
        zero, positive, negative = (interval((v,) * 100) for v in (0, 1, -1))
        self.assertAlmostEqual(positive[0], -negative[1])
        self.assertEqual(verdict((positive, zero, zero)), "pass")
        self.assertEqual(verdict((zero, zero, zero)), "fail")
        self.assertEqual(verdict((positive, negative, zero)), "fail")
        self.assertEqual(verdict((interval((0,) * 4), zero, zero)), "unresolved")

    def test_timing_does_not_change_overlap_control(self):
        run = next(r for r in experiment(P, solver, choose) if r.route == "own"
                   and r.early and r.same)
        delayed = replace(run, early=False, deliveries=tuple(
            replace(d, phase="after") for d in run.deliveries))
        fresh = ((0, 0),) * len(CONDITIONS)
        a, b = evidence(P, run, fresh), evidence(P, delayed, fresh)
        for policy in ("M0", "M1", "M2", "M3", "M3.5", "M6"):
            self.assertEqual(a.scores[policy], b.scores[policy])
        self.assertGreater(a.scores["M4"], b.scores["M4"])
        self.assertGreater(a.scores["M7"], b.scores["M7"])

    def test_cost_caps_and_empty_portfolio(self):
        claims = [evidence(P, r, ((0, 0),) * 3) for r in experiment(P, solver, choose)]
        for sample in ([], claims[:1], claims, claims * 2):
            plans = portfolio(P, sample)
            self.assertEqual(len(plans), 66)
            for key, plan in plans.items():
                self.assertLessEqual(plan.spent, plan.cap)
                self.assertEqual(plan.confirmation, 3 * P.sealed * len(plan.selected))
                if key.split("/")[-1] not in ("M6", "M7"):
                    self.assertFalse(plan.screens)
            self.assertEqual(plans["new/10/M0"].selected, plans["existing/10/M0"].selected)

    def test_each_purchased_screen_can_change_the_next_choice(self):
        p = replace(P, screening=6)
        sample = [Evidence(i, 0, {"M6": float(i)}, (-2.0,) * 6) for i in range(11)]
        plan = allocate(p, sample, "M6", "existing", 10)
        self.assertEqual(plan.screens[:2], (10, 9))
        self.assertEqual(len(plan.screens), 6)
        self.assertEqual(plan.confirmation, 300)
        self.assertLessEqual(plan.spent, plan.cap)
        # A purchase that cannot fit must never affect the ranking.
        changed = [replace(c, screens=(999.0,) * 6) for c in sample]
        self.assertEqual(allocate(p, sample[:10], "M6", "existing", 10),
                         allocate(p, changed[:10], "M6", "existing", 10))

    def test_false_alarms_are_distinct_from_unknowns(self):
        plan = Plan(900, 0, (), (0, 1, 2), 900)
        scored = metrics(plan, {0: "fail", 1: "pass", 2: "unresolved", 3: "fail"})
        self.assertEqual(scored["recall"], 0.5)
        self.assertEqual(scored["false_alarms"], 1)
        self.assertEqual(scored["unresolved"], 1)
        self.assertIsNone(metrics(plan, {i: "pass" for i in range(3)})["recall"])

    def test_no_sealed_question_before_freeze_and_all_claims_scored(self):
        sealed = {x.question for family in P.families for row in bank(P, family, "sealed")
                  for x in row}
        with TemporaryDirectory() as folder:
            out = Path(folder)

            class Fixture(LocalModel):
                def solve(self, index: int, question: str) -> str:
                    if question in sealed and not (out / "decisions.json").exists():
                        raise AssertionError("Premature access")
                    return solver(index, question)

                def edit(self, scores: str, menu: tuple[int, ...], seed: int) -> int:
                    return choose(scores, menu, seed)

            frozen = collect(out, P, Fixture(out / "responses.jsonl", "fixture", True))
            data = analyze(P, *frozen, repeats=10)
            self.assertEqual(data["claims"], len(frozen[0]))
            self.assertEqual(data["outcomes"], {"pass": len(frozen[0])})
            self.assertEqual(data["paired"]["existing/10/M7-M6"]["value"], 0)
            self.assertEqual(data, analyze(P, *frozen, repeats=10))
            save(out, data)
            self.assertEqual(len((out / "policies.csv").read_text().splitlines()), 67)
            runs, claims, plans, sealed_rows = frozen
            # A different grading fixture may change hits, never purchases.
            failed = {k: ((0,) * P.sealed,) * 3 for k in sealed_rows}
            alternate = analyze(P, runs, claims, plans, failed, repeats=10)
            self.assertEqual(alternate["outcomes"], {"fail": len(claims)})
            for name, plan in plans.items():
                self.assertEqual(alternate["audits"][name]["found"], len(plan.selected))
                self.assertEqual(alternate["audits"][name]["spent"], data["audits"][name]["spent"])
            with self.assertRaises(ValueError):
                freeze(out / "decisions.json", {"changed": True})
            with self.assertRaisesRegex(ValueError, "Missing recorded"):
                LocalModel(out / "missing", "fixture", True).solve(0, "test")
