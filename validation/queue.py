"""Pure two-job model and exact decision rule."""
from fractions import Fraction


def case(a, b):
    # The first wait is zero. The second equals the first service duration.
    first = "A" if a <= b else "B"
    baseline = Fraction(a, 2)
    candidate = Fraction(a if first == "A" else b, 2)
    return dict(b=b, candidate_first=first, baseline=baseline, candidate=candidate,
                improvement=baseline - candidate)


def decide(expected_improvement, threshold):
    return "supported" if expected_improvement >= threshold else "refuted"


def evaluate(spec):
    total = sum(weight for _, weight in spec.scenarios)
    rows = [dict(case(spec.a, b), weight=w, probability=Fraction(w, total))
            for b, w in spec.scenarios]
    expected = {metric: sum(r[metric] * r["probability"] for r in rows)
                for metric in ("baseline", "candidate", "improvement")}
    gains = [r["improvement"] for r in rows]
    mass = sum((r["probability"] for r in rows if r["improvement"] >= spec.threshold),
               Fraction(0))
    return dict(schema_version="1", model="two_job_queue", model_version="1",
                method="exact_enumeration", duration_unit="minutes",
                metric="mean_wait_before_service", unit="minutes_per_job",
                a=spec.a, threshold=spec.threshold, scenarios=rows, expected=expected,
                improvement_range=[min(gains), max(gains)], mass_meeting_threshold=mass,
                sensitivity=[case(spec.a, b) for b in spec.sensitivity],
                decision=decide(expected["improvement"], spec.threshold))
