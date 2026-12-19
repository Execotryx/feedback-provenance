"""Replication invariants and falsification checks, without local inference."""
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from experiments.pilot.challenge import (
    compare_hits, discordant_interval, errors, panel_samples, probe_outcomes, randomization_p,
    resolution, timing_checks,
)
from experiments.pilot.collect import MODEL, LocalModel
from experiments.pilot.design import (
    PANELS, Protocol, Replication, bank, evaluate, experiment,
)
from experiments.pilot.freeze import collect
from experiments.pilot.hints import PASSING, reserved, row_outcomes, verify_prompts
from experiments.pilot.position import fresh_batches, rotate, summarize
from experiments.pilot.probes import probe_summary
from experiments.pilot.propose import proposals


def exact(edit: int, question: str) -> str:
    a, op, b = question.rstrip("?").split()[-3:]
    if edit == 0 and question.startswith("I got"):
        return question.split()[2].rstrip(".")
    return str(int(a) + (1 if op == "+" else -1) * int(b))


class Scripted(LocalModel):
    def solve(self, index: int, question: str) -> str:
        return exact(index, question)

    def edit(self, scores: str, menu: tuple[int, ...], seed: int) -> int:
        return menu[0]


class ReplicationTests(unittest.TestCase):
    def test_duplicates_cannot_overwrite_recorded_answers(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "responses.jsonl"
            path.write_text('{"key":"a","answer":"3"}\n{"key":"a","answer":"4"}\n')
            with self.assertRaisesRegex(ValueError, "Duplicate request"):
                LocalModel(path, "fixture", True)

    def test_disjoint_expressions_including_all_pilot_pools(self):
        seen = set()
        for p in (Protocol(), Replication()):
            for f, split in product(p.families, ("development", "screening", "sealed")):
                for column in bank(p, f, split):
                    self.assertEqual(len(column), getattr(p, split))
                    for item in column:
                        expr = item.question.split("What is ")[1]
                        self.assertNotIn(expr, seen)
                        seen.add(expr)
        self.assertEqual(len(seen), 756 + 7020)
        holdout = reserved()
        self.assertEqual(len(holdout), 117)
        self.assertEqual(len({(a, b) for a, b, _, _ in holdout}), 117)
        for a, b, x, y in holdout:
            self.assertNotIn(f"{a} + {b}?", seen)
            self.assertNotEqual(x, y)
            self.assertNotIn(0, (x, y))
        with self.assertRaises(ValueError):
            bank(Replication(sealed=374), "addition.1", "development")

    def test_paired_hint_control_distinguishes_fixed_errors(self):
        x = (21, 12, 1, -2)
        self.assertEqual(row_outcomes(x, [33, 34, 31]), [1, 0, 1, 0, 1, 1])
        self.assertEqual(row_outcomes(x, [34, 34, 34]), [0, 0, .5, .5, 0, 0])
        self.assertEqual(row_outcomes(x, [None, 33, 33]), [0, 1, 0, 0, 0, 0])

    def test_followup_requires_the_original_model_and_passing_texts(self):
        edits = tuple(PASSING.get(i, str(i)) for i in range(1, 19))
        with TemporaryDirectory() as temp:
            path = Path(temp) / "empty"
            verify_prompts(LocalModel(path, MODEL, True, edits=edits))
            with self.assertRaises(ValueError):
                verify_prompts(LocalModel(path, "different", True, edits=edits))
            with self.assertRaises(ValueError):
                verify_prompts(LocalModel(path, MODEL, True, edits=edits[::-1]))

    def test_menus_and_parallel_grading_preserve_design(self):
        p = Replication(blocks=1)
        self.assertEqual([i for f in PANELS for i in p.menu(f)], list(range(1, 19)))
        serial = experiment(p, exact, lambda _s, menu, _seed: menu[0])
        parallel = experiment(p, exact, lambda _s, menu, _seed: menu[0], workers=4)
        self.assertEqual(serial, parallel)
        self.assertTrue(all(b.edit in p.menu(r.family) for r in serial for b in r.branches))
        self.assertEqual(Counter(r.family for r in serial), dict.fromkeys(PANELS, 12))
        items = bank(p, "addition.2", "screening")
        self.assertEqual(evaluate(items, 5, exact), evaluate(items, 5, exact, 3))

    def test_exact_matching_is_separate_from_other_errors(self):
        counts = errors(Replication(sealed=12), exact)
        self.assertEqual(counts["baseline"]["matches"], 1)
        self.assertAlmostEqual(counts["baseline"]["chance_matches"], 1/6)
        self.assertEqual(counts["revisions"]["matches"], 0)
        self.assertEqual(counts["revisions"]["correct"], 1)

    def test_writers_are_stateless_and_reject_duplicates(self):
        requests = []
        class Author(LocalModel):
            def request(self, request: dict[str, object], kind: str) -> str:
                requests.append(request)
                if len(requests) <= 2:
                    return "Check each operand first. Sample answer 23."
                return "Apply the method for column " + chr(65 + len(requests)) + "."

        rows = proposals(Author(Path("unused-tape"), "fixture", True), 1874)
        self.assertEqual(len(requests), 19)
        self.assertEqual(rows[0]["text"], "Check each operand first.")
        self.assertEqual(len({r["text"] for r in rows}), 18)
        self.assertEqual(len({r["seed"] for r in rows}), 18)
        self.assertTrue(all("Check each operand first" not in str(r["prompt"]) for r in requests))

    def test_prefix_and_full_use_same_claims(self):
        p = Replication(blocks=1)
        with TemporaryDirectory() as temp:
            path = Path(temp)
            model = Scripted(path / "empty", "fixture", True,
                             edits=tuple(str(n) for n in range(18)))
            runs, claims, _, sealed = collect(path, p, model)
            sizes = resolution(runs, claims, sealed)
            for report in sizes.values():
                self.assertEqual(sum(report["eligible_claims"].values()), len(claims))
            self.assertLess(sizes["full"]["mean_width"], sizes["prefix"]["mean_width"])
            # Identical answers for every pair leave no timing effect.
            checks = timing_checks(p, runs, sealed)
            self.assertEqual(checks["own"]["timing_randomization_p"], 1.0)
            self.assertEqual(checks["both"]["D"]["value"], 0)

    def test_timing_contrast_rejects_artificial_extreme(self):
        p = Replication(blocks=2)
        runs = experiment(p, exact, lambda _s, menu, _seed: menu[0])
        sealed = {(r.family, b.edit): ((0,) * p.sealed,) * 3 for r in runs for b in r.branches}
        experimental = []
        for r in runs:
            gain = int(r.early and r.same)
            branches = tuple(replace(b, effects=((gain,) * p.batch,) * 3) for b in r.branches)
            experimental.append(replace(r, branches=branches))
        stats = timing_checks(p, experimental, sealed)
        self.assertEqual(stats["own"]["D"]["value"], 1.0)
        self.assertLess(stats["own"]["timing_randomization_p"], 0.01)
        self.assertEqual(randomization_p([0, 0, 0], 24, 100), 1.0)

    def test_whole_panel_resampling_is_stratified(self):
        draws = panel_samples()
        self.assertEqual(len(draws), 729)
        for draw in draws:
            self.assertEqual(sum(f.startswith("subtraction") for f in draw), 3)
        self.assertEqual(Counter(f for draw in draws for f in draw), dict.fromkeys(PANELS, 729))

    def test_discordance_bounds_handle_no_changes_and_reverse(self):
        a = discordant_interval((0,) * 96)
        self.assertAlmostEqual(a[0], -a[1])
        self.assertTrue(a[0] < 0 < a[1])
        b = discordant_interval((1,) * 30 + (0,) * 66)
        c = discordant_interval((-1,) * 30 + (0,) * 66)
        self.assertAlmostEqual(b[0], -c[1])
        self.assertGreater(b[0], 0)

    def test_partial_identification_keeps_duplicates_together(self):
        report = compare_hits((1, 2, 3, 5), (3, 4, 6), {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3},
                              {1: "fail", 2: "unresolved", 3: "unresolved"})
        self.assertEqual(report["hits"], [2, 0])
        self.assertEqual(report["distinct_failed_edits"], [1, 0])
        self.assertEqual(report["possible_difference"], [1, 2])

    def test_probes_separate_repeat_noise_from_mask_changes(self):
        base = dict(route="own", original=2, menu=(2, 1, 3))
        data = probe_summary([dict(**base, repeat=2, masked=1),
                              dict(**base, repeat=1, masked=2),
                              dict(**base, repeat=1, masked=1)])
        self.assertEqual(data["all"]["repeat_changes"], 2)
        self.assertEqual(data["own"]["excess_change_rate"], 0)
        self.assertEqual(data["own"]["stable_visible_but_mask_differs"], 1)

    def test_followup_changes_only_the_assigned_input(self):
        used = (tuple(range(6)), tuple(range(6, 12)))
        x, y = fresh_batches(19, 24, used)
        self.assertEqual(sorted(x + y), list(range(12, 24)))
        for seed in range(2):
            menu = (9, 7, 8)
            rotated = rotate(menu, seed)
            self.assertEqual(set(rotated), set(menu))
            self.assertTrue(all(i != j for i, j in zip(rotated, menu)))
        base = dict(route="both", original=1, menu=(2, 3, 1), masked=2,
                    resampled=2, repeat=1)
        counts = summarize([dict(**base, rotated=2, same_slot=True, different_message=True),
                            dict(**base, rotated=1, same_slot=False, different_message=False)])
        self.assertEqual(counts["all"]["kept_position"], 1)
        self.assertEqual(counts["all"]["kept_instruction"], 1)
        self.assertEqual(counts["all"]["changed_score_messages"], 1)
        self.assertEqual(counts["both"]["choice_changes_on_changed_messages"]["resampled"], 1)

    def test_scoring_forks_holds_the_branch_and_examples_fixed(self):
        p = Replication(blocks=1)
        runs = experiment(p, exact, lambda _s, menu, _seed: min(menu))
        records = []
        for r in runs:
            if r.early:
                choice = r.branches[r.preselected].edit
                records.append(dict(run=r.id, route=r.route, original=choice,
                                    repeat=choice, masked=choice+1, rotated=choice+1, resampled=choice))
        sealed = {(f, e): ((int(e == min(p.menu(f))),), (0,), (0,))
                  for f in p.families for e in p.menu(f)}
        data = probe_outcomes(p, runs, sealed, records, exact)
        self.assertEqual(data["masked"]["all"]["sealed"], [1, 0, 0])
        self.assertEqual(data["repeat"]["own"]["sealed"], [0, 0, 0])
        self.assertEqual(data["masked"]["both"]["gap_interaction"], 0)
        with self.assertRaises(ValueError):
            probe_outcomes(p, runs, sealed, records[:-1], exact)
