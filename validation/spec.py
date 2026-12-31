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
    error_rates: tuple[Fraction, ...] = ()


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


RANKING = {
    **FIXED,
    "model": "two_job_queue_ranking",
    "candidate": "supplied_ranking_ties_A",
    "assumptions": {
        **FIXED["assumptions"],
        "durations": "scoring_only",
        "ranking_error": "common_conditional_rate_for_unequal_durations",
    },
}

MAX_BRANCH_SLOTS = 4096


def _key_label(key):
    # Bound diagnostic size before escaping a potentially long input key.
    return ascii(key[:32]) + ("..." if len(key) > 32 else "")


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {_key_label(key)}")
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
        raise ValueError(f"{path} unknown field {_key_label(min(extra))}")


def _integer(value, path):
    if type(value) is not int or not 1 <= value <= 1_000_000:
        raise ValueError(f"{path} must be an integer in 1..1000000")
    return value


def _cases(values, path):
    if not isinstance(values, list) or not 1 <= len(values) <= 100:
        raise ValueError(f"{path} must be an array of 1..100 cases")
    return values


def _rates(values, case_count):
    rates = set()
    for i, pair in enumerate(_cases(values, "error_rates")):
        path = f"error_rates[{i}]"
        fields(pair, ("numerator", "denominator"), path)
        denominator = _integer(pair["denominator"], path + ".denominator")
        numerator = pair["numerator"]
        if type(numerator) is not int or not 0 <= numerator <= denominator:
            raise ValueError(f"{path}.numerator must be an integer in 0..denominator")
        rate = Fraction(numerator, denominator)
        if rate in rates:
            raise ValueError(f"duplicate error rate {rate}")
        rates.add(rate)
    if 2 * len(rates) * case_count > MAX_BRANCH_SLOTS:
        raise ValueError(f"grid exceeds {MAX_BRANCH_SLOTS} branch slots")
    return tuple(sorted(rates))


def parse_spec(data):
    if len(data) > 65536:
        raise ValueError("specification exceeds 65536 bytes")
    obj = decode(data)
    ranking = isinstance(obj, dict) and obj.get("model") == RANKING["model"]
    contract = RANKING if ranking else FIXED
    keys = [*contract, "threshold", "operating_range", "sensitivity"]
    if ranking:
        keys.append("error_rates")
    fields(obj, keys, "spec")
    for key, expected in contract.items():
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
    rates = _rates(obj["error_rates"], len(durations)) if ranking else ()
    return Experiment(a, tuple(sorted(scenarios)), tuple(sorted(sensitivity)),
                      Fraction(threshold), rates)
