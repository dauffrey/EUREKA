"""Render exact values for human review."""
from decimal import Decimal, localcontext


def display(value):
    # For this bounded model 40 digits suffice for any terminating result.
    with localcontext() as context:
        context.prec = 40
        decimal = Decimal(value.numerator) / Decimal(value.denominator)
        return format(decimal, "f") if decimal == value else str(value)


def metrics(row):
    return " | ".join(display(row[k]) for k in ("baseline", "candidate", "improvement"))


def render(result):
    threshold = display(result["threshold"])
    low, high = map(display, result["improvement_range"])
    primary = "\n".join(
        f"| {r['b']} | {r['weight']} | {display(r['probability'])} | "
        f"{r['candidate_first']} | {metrics(r)} |" for r in result["scenarios"])
    sensitivity = "\n".join(
        f"| {r['b']} | {r['candidate_first']} | {metrics(r)} |"
        for r in result["sensitivity"])
    return f"""# Synthetic queue experiment

**{result['decision'].capitalize()}** under the specified distribution. The claim is that
expected improvement is at least {threshold} minutes per job.

## Method and assumptions

Both jobs arrive at time zero. One server works without interruption.
Durations are known, A takes {result['a']} minutes and switching costs zero.
The baseline serves A then B. The candidate serves the shorter job first,
choosing A on ties. Both face the same B in each row.

Wait ends at service start. Average the two waits in minutes per job.
Improvement is baseline minus candidate. Enumerate all primary cases once,
weight by their share of total weight and support on equality or above.
A smaller expectation refutes the claim.

| B (min) | Weight | Probability | Candidate first | Baseline | Candidate | Improvement |
|---|---|---|---|---|---|---|
{primary}
| Expected | | 1 | | {metrics(result['expected'])} |

Improvement ranges from {low} to {high} minutes per job. Probability mass
meeting the threshold is {display(result['mass_meeting_threshold'])}.
This describes individual cases. The decision uses the expectation.
Exhaustive enumeration has no sampling error here. The mass gives no
confidence level or assurance that the assumed weights are realistic.

## Sensitivity outside the distribution

| B (min) | Candidate first | Baseline | Candidate | Improvement |
|---|---|---|---|---|
{sensitivity}

When B takes at least as long as A, the policies coincide.

## Limitations and challenge

Unknown durations can reverse the ranking. Staggered arrivals can make
the preferred job unavailable. Setup costs can consume the savings.
No measurements or real-world benefit have been established.

As a follow-up, keep actual durations fixed and give the candidate
reversed rankings on a predeclared fraction of trials. Recompute mean
savings including mistakes and check whether they fall below {threshold}.

## Evidence for this range

- L0 · [Prediction](spec.json) — serving a shorter job reduces the second wait.
- L2 · [Calculation](#method-and-assumptions) — the first wait is zero, the
  second is the first duration, so the mean equals half that duration.
- L3 · [Calculated model outputs](result.json) for the [synthetic inputs](spec.json).

See the [manifest](manifest.json) for runtime and replay details.
"""
