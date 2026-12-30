"""Closed schema for synthetic queue experiments."""
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import json
import re


@dataclass(frozen=True)
class Experiment:
    a: int
    scenarios: tuple[tuple[int, int], ...]
    sensitivity: tuple[int, ...]
    threshold: Fraction


FIXED = {
    "schema_version": "1",
    "model": "two_job_queue",
    "model_version": "1",
    "provenance": "synthetic",
    "assumptions": {
        "server": "single_uninterrupted",
        "arrivals": "both_at_zero",
        "durations": "known",
        "switching_cost": "zero",
    },
    "units": {"duration": "minutes", "metric": "minutes_per_job"},
    "baseline": "A_then_B",
    "candidate": "shorter_first_ties_A",
    "metric": "mean_wait_before_service",
    "claim": "expected_baseline_minus_candidate_at_least_threshold",
    "decision_rule": "exact_expectation_gte",
}


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {key!a}")
        obj[key] = value
    return obj


def _number(token):
    if not re.fullmatch(r"-?[0-9]{1,12}(?:\.[0-9]{1,12})?", token):
        raise ValueError("expected finite plain decimal with at most 12 digits per part")
    return Decimal(token) if "." in token else int(token)


def decode(data):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_unique,
                          parse_int=_number, parse_float=_number, parse_constant=_number)
    except RecursionError as exc:
        raise ValueError("JSON nesting too deep") from exc


def fields(obj, expected, path):
    if not isinstance(obj, dict):
        raise ValueError(f"{path} must be an object")
    missing = set(expected) - obj.keys()
    extra = obj.keys() - set(expected)
    if missing:
        raise ValueError(f"{path} missing {min(missing)}")
    if extra:
        raise ValueError(f"{path} unknown field {min(extra)!a}")


def _integer(value, path):
    if type(value) is not int or not 1 <= value <= 1_000_000:
        raise ValueError(f"{path} must be an integer in 1..1000000")
    return value


def _cases(values, path):
    if not isinstance(values, list) or not 1 <= len(values) <= 100:
        raise ValueError(f"{path} must be an array of 1..100 cases")
    return values


def parse_spec(data):
    if len(data) > 65536:
        raise ValueError("specification exceeds 65536 bytes")
    obj = decode(data)
    fields(obj, [*FIXED, "threshold", "operating_range", "sensitivity"], "spec")
    for key, expected in FIXED.items():
        if obj[key] != expected:
            raise ValueError(f"unsupported {key}, expected {expected}")
    threshold = obj["threshold"]
    if type(threshold) not in (int, Decimal):
        raise ValueError("threshold must be a finite decimal number")

    domain = obj["operating_range"]
    fields(domain, ("a", "scenarios"), "operating_range")
    a = _integer(domain["a"], "operating_range.a")
    scenarios = []
    for i, case in enumerate(_cases(domain["scenarios"], "scenarios")):
        path = f"scenarios[{i}]"
        fields(case, ("b", "weight"), path)
        scenarios.append((_integer(case["b"], path + ".b"),
                          _integer(case["weight"], path + ".weight")))
    sensitivity = tuple(_integer(b, f"sensitivity[{i}]") for i, b in
                        enumerate(_cases(obj["sensitivity"], "sensitivity")))
    durations = [b for b, _ in scenarios] + list(sensitivity)
    if len(set(durations)) != len(durations):
        raise ValueError("B durations must be distinct across scenarios and sensitivity")
    return Experiment(a, tuple(sorted(scenarios)), tuple(sorted(sensitivity)), Fraction(threshold))
