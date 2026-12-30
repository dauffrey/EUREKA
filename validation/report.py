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
    if "rates" in result:
        return ranking_report(result)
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


def interval_text(result):
    bounds = result["supported_interval"]
    return f"[{bounds[0]}, {bounds[1]}]" if bounds else "empty"


def branch_table(distributions):
    lines = [
        "| B (min) | Weight | Ranking | Conditional mass | Branch mass | Order | "
        "Baseline | Candidate | Improvement |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for group in distributions:
        for row in group["scenarios"]:
            order = "A then B" if row["candidate_first"] == "A" else "B then A"
            lines.append(f"| {row['b']} | {row['weight']} | {row['ranking']} | "
                         f"{row['conditional_probability']} | {row['probability']} | "
                         f"{order} | {metrics(row)} |")
    return "\n".join(lines)


def expectation_table(groups):
    lines = [
        "| Case | Baseline | Candidate | Improvement | Range | Mass ≥ threshold | Decision |",
        "|---|---|---|---|---|---|---|",
    ]
    for label, group in groups:
        low, high = group["improvement_range"]
        lines.append(f"| {label} | {metrics(group['expected'])} | [{low}, {high}] | "
                     f"{group['mass_meeting_threshold']} | {group['decision']} |")
    return "\n".join(lines)


def ranking_report(result):
    perfect, reversed_gain = result["endpoint_improvements"]
    sections = [f"""# Synthetic queue with fallible rankings

**Supported error rates: {interval_text(result)}**. The claim requires
expected savings of at least {display(result['threshold'])} minutes per job.
Equality supports the claim. A lower expectation refutes it.

## Primary expectations by hypothetical error rate

{expectation_table((f"p = {r['error_rate']}", r) for r in result['rates'])}

Mass counts individual outcomes meeting the threshold. The decision uses
the weighted mean, including losses. The range covers positive mass only.
Each rate is a separate assumption. No empirical frequency has been
measured. Exact enumeration involves no sampling or confidence interval.

## Hand calculation and assumptions

Both jobs arrive at zero. One uninterrupted server has zero switching cost.
A takes {result['a']} minutes. Baseline order is A then B. The candidate
obeys the supplied ranking without seeing actual times. For each unequal
pair the shorter job ranks first with probability 1 − p and the longer
with p. Ties always put A first. Score both orders on the same actual pair.

Before service starts the first job waits zero and the second waits the
first duration. All wait means and savings are in minutes per job.
Serving B first saves (A − B)/2 relative to A first. Serving A first saves
zero. Multiply each conditional mass by the B weight divided by total
weight. Summing branch savings times branch mass gives {perfect} at p = 0
and {reversed_gain} at p = 1. Linear interpolation between those values
determines the full interval, including rates outside the grid.

## Outcomes

Each sensitivity B forms its own distribution of weight one, excluded
from the primary expectations."""]
    for rate in result["rates"]:
        cases = rate["sensitivity"]
        sections.append(f"""### p = {rate['error_rate']} · {rate['decision']}

Primary branches

{branch_table([rate])}

Sensitivity branches and separate expectations

{branch_table(cases)}

{expectation_table((f"B = {c['b']}", c) for c in cases)}""")
    sections.append("""## Limits and challenge

If errors concentrate where the gap is largest, losses can exceed the
common-rate prediction. Different arrival times can prevent a choice and
setup costs can erase savings. No real-world benefit has been established.
Test the common-rate assumption by concentrating the same total error mass
on the largest gaps first and checking for a change in decision.

## Evidence for this synthetic claim

- L0 · [Prediction and operating range](spec.json)
- L2 · [Paired wait derivation](#hand-calculation-and-assumptions)
- L3 · [Exact outcomes](result.json) and [run record](manifest.json)
""")
    return "\n\n".join(sections)
