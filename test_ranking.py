"""Exact acceptance checks against the preregistered synthetic table."""
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.queue import evaluate
from validation.spec import parse_spec

EXAMPLES = Path(__file__).resolve().parent / "examples"
RAW = (EXAMPLES / "queue-ranking.json").read_bytes()


def ratio(n, d):
    return {"numerator": n, "denominator": d}


def calculate(obj):
    return evaluate(parse_spec(json.dumps(obj).encode()))


class RankingTests(unittest.TestCase):
    def setUp(self):
        self.obj = json.loads(RAW)
        self.domain = self.obj["operating_range"]
        self.result = calculate(self.obj)

    def test_reference_grid(self):
        observed = [(r["error_rate"], r["expected"]["candidate"],
                     r["expected"]["improvement"], r["mass_meeting_threshold"],
                     r["decision"]) for r in self.result["rates"]]
        self.assertEqual(observed, [
            (0, F(3, 2), F(3, 2), F(1, 2), "supported"),
            (F(1, 10), F(33, 20), F(27, 20), F(9, 20), "supported"),
            (F(1, 6), F(7, 4), F(5, 4), F(5, 12), "supported"),
            (F(1, 4), F(15, 8), F(9, 8), F(3, 8), "refuted"),
            (F(1, 3), 2, 1, F(1, 3), "refuted"),
            (F(1, 2), F(9, 4), F(3, 4), F(1, 4), "refuted"),
            (1, 3, 0, 0, "refuted"),
        ])
        self.assertEqual(self.result["supported_interval"], [0, F(1, 6)])

    def check_distribution(self, group, marginals):
        rows = group["scenarios"]
        self.assertTrue(all(row["probability"] > 0 for row in rows))
        self.assertEqual(sum(row["probability"] for row in rows), 1)
        self.assertEqual(len({(r["b"], r["ranking"]) for r in rows}), len(rows))
        for b, mass in marginals.items():
            self.assertEqual(sum(r["probability"] for r in rows if r["b"] == b), mass)
        self.assertTrue(all(r["baseline"] == 3 for r in rows))
        expected = group["expected"]
        self.assertEqual(expected["baseline"], 3)
        gain = sum(r["probability"] * r["improvement"] for r in rows)
        self.assertEqual(gain, expected["baseline"] - expected["candidate"])
        self.assertEqual(gain, expected["improvement"])

    def test_branches_and_sensitivity(self):
        for rate in self.result["rates"]:
            p = rate["error_rate"]
            self.check_distribution(rate, {2: F(1, 2), 4: F(1, 2)})
            self.assertEqual(rate["improvement_range"], [1 if p == 0 else 0,
                                                         0 if p == 1 else 2])
            tie, longer = rate["sensitivity"]
            self.check_distribution(tie, {6: 1})
            self.check_distribution(longer, {8: 1})
            self.assertEqual(tie["expected"]["improvement"], 0)
            self.assertEqual(len(tie["scenarios"]), 1)
            self.assertEqual(tie["scenarios"][0]["candidate_first"], "A")
            self.assertEqual(longer["expected"]["improvement"], -p)
            for group in (rate, longer):
                for row in group["scenarios"]:
                    wrong = row["ranking"] == "reversed"
                    self.assertEqual(row["conditional_probability"], p if wrong else 1 - p)
                    self.assertEqual(row["probability"], (p if wrong else 1 - p)
                                     * (1 if row["b"] == 8 else F(1, 2)))
                    b_first = (row["b"] < 6) != wrong
                    self.assertEqual(row["candidate_first"], "B" if b_first else "A")
                    self.assertEqual(row["candidate"], F(row["b"], 2) if b_first else 3)

    def test_zero_error_matches_known_durations(self):
        legacy = evaluate(parse_spec((EXAMPLES / "queue.json").read_bytes()))
        zero = self.result["rates"][0]
        for key in ("expected", "decision", "improvement_range", "mass_meeting_threshold"):
            self.assertEqual(zero[key], legacy[key])
        for old, new in zip(legacy["scenarios"], zero["scenarios"], strict=True):
            self.assertEqual(old, {k: new[k] for k in old})
        for old, new in zip(legacy["sensitivity"], zero["sensitivity"], strict=True):
            self.assertEqual(old, {k: new["scenarios"][0][k] for k in old})

    def test_boundary_and_sparse_grid(self):
        self.obj["error_rates"] = [ratio(1666, 10000), ratio(1667, 10000)]
        result = calculate(self.obj)
        self.assertEqual(result["supported_interval"], [0, F(1, 6)])
        self.assertEqual([(r["expected"]["improvement"], r["decision"])
                          for r in result["rates"]],
                         [(F("1.2501"), "supported"), (F("1.24995"), "refuted")])
        stricter = evaluate(parse_spec(RAW.replace(b"1.25", b"1.250000000001")))
        self.assertEqual(stricter["rates"][2]["decision"], "refuted")

    def test_weighting_and_permutations(self):
        self.domain["scenarios"][1]["weight"] = 2
        result = calculate(self.obj)
        for rate in result["rates"]:
            self.check_distribution(rate, {2: F(1, 3), 4: F(2, 3)})
            self.assertEqual(rate["expected"]["improvement"], 4 * (1 - rate["error_rate"]) / 3)
        self.assertEqual(result["supported_interval"], [0, F(1, 16)])
        self.domain["scenarios"].reverse()
        self.obj["error_rates"].reverse()
        self.obj["sensitivity"].reverse()
        self.assertEqual(calculate(self.obj), result)

    def test_changed_a_and_primary_losses(self):
        self.domain["a"] = 3
        self.obj["threshold"] = 0
        result = calculate(self.obj)
        self.assertEqual(result["supported_interval"], [0, F(1, 2)])
        for rate in result["rates"]:
            self.assertEqual(rate["expected"]["baseline"], F(3, 2))
            self.assertEqual(rate["expected"]["improvement"], (1 - 2 * rate["error_rate"]) / 4)
        self.assertEqual(result["rates"][-1]["improvement_range"], [F(-1, 2), 0])

    def test_interval_extremes(self):
        for threshold, bounds in [(0, [0, 1]), (1.5, [0, 0]), (1.75, [])]:
            self.obj["threshold"] = threshold
            self.assertEqual(calculate(self.obj)["supported_interval"], bounds)
        self.domain.update(a=2, scenarios=[{"b": 2, "weight": 1}])
        for threshold, bounds in [(0, [0, 1]), (1, [])]:
            self.obj["threshold"] = threshold
            self.assertEqual(calculate(self.obj)["supported_interval"], bounds)

    def test_invalid_rates(self):
        for rates in [[], None, [0], [False], [{}], [ratio(1, 2), ratio(2, 4)],
                      [dict(ratio(1, 2), extra=1)], [ratio(1, 2)] * 101,
                      *[[ratio(n, d)] for n, d in [
                          (0, 0), (0, -1), (-1, 2), (3, 2), (1, 1000001),
                          (False, 1), (0, True), (0.0, 1), (0, 1.0), ("1", 2)]]]:
            with self.subTest(rates=rates), self.assertRaises(ValueError):
                calculate(dict(self.obj, error_rates=rates))

    def test_closed_contract(self):
        for before, after in [
            (b'"numerator": 0', b'"numerator": 0, "numerator": 1'),
            (b'"error_rates"', b'"rates"'),
            (b'scoring_only', b'known'),
            (b'common_conditional_rate_for_unequal_durations', b'varies'),
            (b'supplied_ranking_ties_A', b'shorter_first_ties_A'),
            (b'two_job_queue_ranking', b'two_job_queue'),
            (b'minutes_per_job', b'seconds'),
            (b'"schema_version": "1"', b'"schema_version": "2"'),
            (b'"model_version": "1"', b'"model_version": "2"'),
        ]:
            with self.subTest(before=before), self.assertRaises(ValueError):
                parse_spec(RAW.replace(before, after))
