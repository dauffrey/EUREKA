"""Paired two-job waits and exact expectations."""
from fractions import Fraction

from .spec import FIXED, RANKING


def score(a, b, first):
    # Score the order supplied, even when it increases the second wait.
    baseline = Fraction(a, 2)
    candidate = Fraction(a if first == "A" else b, 2)
    return dict(b=b, candidate_first=first, baseline=baseline, candidate=candidate,
                improvement=baseline - candidate)


def case(a, b):
    return score(a, b, "A" if a <= b else "B")


def decide(expected_improvement, threshold):
    return "supported" if expected_improvement >= threshold else "refuted"


def supported_interval(perfect, reversed_gain, threshold):
    """Every correct order is at least as good as its reversal."""
    if threshold <= reversed_gain:
        return [Fraction(0), Fraction(1)]
    if threshold > perfect:
        return []
    return [Fraction(0), (perfect - threshold) / (perfect - reversed_gain)]


def summary(rows, threshold):
    expected = {metric: sum(r[metric] * r["probability"] for r in rows)
                for metric in ("baseline", "candidate", "improvement")}
    gains = [r["improvement"] for r in rows]
    mass = sum((r["probability"] for r in rows if r["improvement"] >= threshold),
               Fraction(0))
    return dict(scenarios=rows, expected=expected,
                improvement_range=[min(gains), max(gains)], mass_meeting_threshold=mass,
                decision=decide(expected["improvement"], threshold))


def rankings(a, b, p):
    if a == b:
        yield "tie", "A", Fraction(1)
        return
    shorter, longer = ("A", "B") if a < b else ("B", "A")
    if p < 1:
        yield "correct", shorter, 1 - p
    if p > 0:
        yield "reversed", longer, p


def distribution(spec, cases, p):
    total = sum(w for _, w in cases)
    rows = [dict(score(spec.a, b, first), weight=w, ranking=ranking,
                 conditional_probability=q, probability=Fraction(w, total) * q)
            for b, w in cases
            for ranking, first, q in rankings(spec.a, b, p)]
    return summary(rows, spec.threshold)


def evaluate(spec):
    contract = RANKING if spec.error_rates else FIXED
    result = dict(schema_version=contract["schema_version"], model=contract["model"],
                  model_version=contract["model_version"], method="exact_enumeration",
                  duration_unit="minutes", metric=contract["metric"], unit="minutes_per_job",
                  a=spec.a, threshold=spec.threshold)
    if not spec.error_rates:
        total = sum(w for _, w in spec.scenarios)
        rows = [dict(case(spec.a, b), weight=w, probability=Fraction(w, total))
                for b, w in spec.scenarios]
        return dict(result, **summary(rows, spec.threshold),
                    sensitivity=[case(spec.a, b) for b in spec.sensitivity])

    # Evaluate endpoints even on sparse grids. Reuse any requested endpoints.
    primary = {p: distribution(spec, spec.scenarios, p)
               for p in sorted(set(spec.error_rates) | {Fraction(0), Fraction(1)})}
    endpoints = [primary[p]["expected"]["improvement"] for p in (0, 1)]
    result["endpoint_improvements"] = endpoints
    result["supported_interval"] = supported_interval(*endpoints, spec.threshold)
    result["rates"] = [
        dict(primary[p], error_rate=p, sensitivity=[
            dict(distribution(spec, [(b, 1)], p), b=b) for b in spec.sensitivity])
        for p in spec.error_rates]
    return result
