# EUREKA v0.4.0 — Monte Carlo Simulation and Statistical Validation

**Proposed protocol. No sampling or implementation is authorized by
this document.** Keep [the exact assignment](../CODEX_PROMPT.md) in force.
[PR #4](https://github.com/dauffrey/EUREKA/pull/4) was merged, but its GitHub
review record did not show the required non-author human approval when this
proposal was prepared. Before activating this assignment, document human
review of the final v0.3.0 revision, resolve findings, verify the acceptance
checks and obtain explicit owner authorization. Record any retrospective
review as such. A merge or automated review alone does not establish approval.

## Why sample this experiment?

A dispatcher wants more shifts to meet a waiting-time target without leaving
one customer waiting too long. Compare arrival order with prioritizing short
forecast durations. Short jobs may finish sooner, but a long job may wait
through repeated arrivals. A shift succeeds only if **both** its average and
worst waits meet their limits. Does forecast priority increase the probability
of a successful shift by at least **five percentage points**?

Keep the [two-job ranking model](ranking.md) exact. Even making its error
rate conditional on B adds only a few branches. In a staggered queue, an
early dispatch changes which jobs are available at the next decision.
Averages of isolated pairs lose that history and cannot determine the
probability of meeting both limits.

The proposed shift has 32 jobs and eight positive-probability states per
job. Direct enumeration visits `8^32 = 79,228,162,514,264,337,593,543,950,336`
histories. Even an illustrative billion complete histories per second
would take over 2.5 trillion years. This is a calculated scale comparison,
not a benchmark or a proof that every exact algorithm is infeasible.

### Check exact feasibility first

Before sampling, assess a dynamic program that merges equivalent states.
For the primary effect, the difference of the two marginal pass probabilities
suffices. Consider separate recurrences for each policy to avoid tracking
the full joint history. Preserve all information needed for future decisions
and scoring, including queued forecasts, arrival times, tie order, current
time and accumulated wait. A violation of either wait limit is irreversible
and can terminate that branch. Validate any reduction against the four-job
reference below, using its exact marginal pass probabilities.

Use a single offline process with a **60-second wall-clock limit and 512 MiB
peak resident memory limit** for the complete 32-job exact calculation,
including both policies. These are proposed engineering budgets. Record
hardware, runtime, command, state representation, states visited, elapsed
time, peak memory and any limit reached. Stop at either limit. Distinguish a
resource limit from an implementation error. If the exact calculation fits,
report it and reconsider sampling with the owner. Otherwise document the
observed bottleneck and why sampling is warranted before proceeding. An
unfinished calculation provides no scientific decision.

## Freeze the synthetic experiment before execution

Commit the reviewed protocol, fixture, reference calculations and seed list
before generating any sampled results. Retain that revision. Label changes
after observing outcomes exploratory and require a fresh protocol for confirmation.

- A shift starts empty. Job i arrives at minute 4i for i = 0 through 31.
  Independently for each job draw an actual duration uniformly from
  1, 3, 5 and 7 minutes. Independently issue a correct forecast with
  probability 3/4, otherwise forecast 8 minus the actual duration.
  The forecast error probability is hypothetical. It differs from the
  pairwise ranking error in v0.3.0.
- Generate a shift once in job order. Give both policies identical arrivals,
  actual durations and forecasts. At a dispatch, expose only arrived jobs,
  their forecasts and arrival order. Service consumes the actual duration.
  Neither policy can inspect future arrivals or hidden durations.
- Use one nonpreemptive server and zero switching cost. Admit all arrivals
  at or before the decision time, including arrivals exactly at completion.
  If empty, advance to the next arrival. Never idle with work waiting.
  The baseline chooses earliest arrival. The candidate chooses the smallest
  forecast, breaking ties by earliest arrival. Finish all jobs.
- Wait equals start time minus arrival time. A shift passes if total wait
  is at most 256 job-minutes (mean at most 8 minutes per job) **and**
  maximum wait is at most 24 minutes. These illustrative limits are fixed
  design choices, without empirical calibration. Include all shifts.
- The unit of replication is one independent shift. Record the two pass
  indicators B and C and paired difference D = C − B in {−1, 0, 1}.
  The sole primary claim is E[D] ≥ 1/20. No per-job independence assumption.
  No pooling with diagnostic experiments or alternative thresholds.

## Fixed statistical design

Use exactly 100,000 independent paired shifts with primary seed `404032`.
Generate them in one deterministic stream. Stop at that count regardless of
the estimate. No peeking-based extension, seed selection, dropped failures
or reruns to obtain a desired decision. Interrupted execution yields an error.

Use a private Python `random.Random(seed)` instance with integer seeding,
never global state. For each job take one `getrandbits(4)` value. Its low
two bits index (1, 3, 5, 7) and its high two bits equal zero for a reflected
forecast. Keep scoring free of random draws. Pin the stream algorithm,
Python runtime, draw order and mapping in the manifest. Reject missing,
boolean, negative or out-of-range seeds (use unsigned 32-bit integers).
Document replay compatibility and fail explicitly on stream disagreement.

After authorization and before the primary run, freeze a known-answer test
for the first 16 draws from a fresh generator at seed `404032`. Record the
raw values and decoded (duration, forecast) pairs using a separately checked
reference. Run the test on a separate instance so it cannot advance the
experiment stream. Include a hand check for raw values 0, 3, 4 and 15,
which must decode to (1,7), (7,1), (1,1) and (7,7) respectively.

Compute a streaming SHA-256 digest over the raw job draws, one byte per
value (0 through 15), in shift then job order, with no separators. Require
exactly 3,200,000 bytes for the primary run. Store the digest and count in
the manifest and verify both on replay even when aggregate results match.
Give both policy evaluators the same immutable shift. Test equality of
their input sequences by job ID before dispatch, keeping hidden durations
out of policy decisions. Test that a changed draw, a reordered stream of
distinct values or a mismatched workload fails verification.

Record integer counts n00, n01, n10, n11 in (B,C) order. Require their sum
to equal N. Report both pass rates and the paired estimate
`d = (n01 − n10)/N`. Also report each policy's mean wait and frequency of
exceeding the maximum as descriptive diagnostics. Preserve adverse outcomes.

For independent bounded D in [−1,1], the two-sided Hoeffding bound gives
`P(|d − E[D]| ≥ r) ≤ 2 exp(−N r² / 2)`. Choose a conservative fixed
radius `r = 9/1000`. At N = 100,000 the bound is about 0.03485, below
0.05. Thus the interval has at least 95% coverage under the sampling
assumptions. This choice targets precision within 0.9 percentage points.
Use exact fractions for the interval and comparisons. Clip endpoints to
[−1,1]. Round only for display.

| Condition on the interval | Outcome |
| --- | --- |
| Lower endpoint ≥ 1/20 | supported |
| Upper endpoint < 1/20 | refuted |
| Otherwise, including upper endpoint equal to 1/20 | inconclusive |

This interval covers sampling variation conditional on the synthetic model.
It says nothing about the credibility of the forecast assumptions, real
arrival patterns or human outcomes. A fixed seed enables replay. It cannot
validate the model or establish independence by itself.

## Acceptance tests and reference calculations

### 1. Verify the queue without sampling

Use a separate, simple exhaustive reference for four jobs with the same
arrivals, forecast law and service discipline. For this small check only,
set mean wait ≤ 2 minutes and maximum wait ≤ 6 minutes. Enumerate all
4,096 histories. Each job has four correct states of weight 3 each and four
reflected states of weight 1 each. Multiply the four weights per history.
Their sum must be 16⁴ = 65,536. The following are calculated exact weights.

| Baseline passes | Candidate passes | Weight |
| --- | --- | ---: |
| No | No | 11,424 |
| No | Yes | 864 |
| Yes | No | 416 |
| Yes | Yes | 52,832 |

Require exact improvement `(864 − 416)/65536 = 7/1024`. Check every history
against the event implementation, including job order and start times.
Counts alone can hide offsetting errors. These small-case limits differ from
the primary endpoint. Do not transfer the result to the 32-job experiment.

Test idle gaps, arrivals at completion, ties, incorrect forecasts, identical
policies, starvation, exact thresholds and one-unit misses. Every job starts
once after or at arrival. Service never overlaps. For N = 100,000 test net
wins of 5,900 (supported), 5,899 and 4,100 (inconclusive), and 4,099
(refuted). Check zero variance and both extremes of the paired range.

### 2. Compare sampling with exact references

Run diagnostics separately before interpreting the primary result. Use
seeds 401, 402 and 403, each with exactly 50,000 paired replications for
each of the seven [ranking reference rows](ranking.md#hand-calculation)
and the four-job check. Reset the private generator per seed and case.
For the two-job fixture draw B by a fair bit and reversal by
`randrange(denominator) < numerator` in that order. Use actual service times.
For four jobs use the primary bit mapping. Preserve all 24 comparisons.

Check each seed separately with exact comparisons. Never pool estimates.

| Diagnostic | Reference | Maximum absolute error |
| --- | --- | --- |
| 21 two-job checks | Exact mean savings for the corresponding rate | 1/40 minute per job |
| 3 four-job checks | Paired pass-rate difference 7/1024 | 1/250 (0.4 percentage points) |

The four-job tolerance must reject both zero and −7/1024. Unit-test those
failures, acceptance at exactly the tolerance and rejection just beyond it.
For 50,000 shifts the acceptable integer range for n01 − n10 is 142 to
541 inclusive. Test both ends and their immediate neighbors.

Under independent draws within each check, bound the chance of any false
alarm for a correct simulator as follows.

- Two-job savings lie in [0,2]. Hoeffding's inequality for 21 two-sided
  checks gives `42 exp(−50000 × (1/40)² / 2) < 0.000006877`.
- For the four-job difference, only discordant pairs contribute to D².
  Thus `Var(D) ≤ E[D²] = (864 + 416)/65536 = 5/256` and
  `|D − E[D]| ≤ 2`. With `r = 1/250`, Bernstein's inequality for three
  two-sided checks gives
  `6 exp(−50000 × r² / (2 × (5/256 + 2r/3))) < 0.000000090`.

The union bound across all 24 checks is below 0.000007. No independence
across checks is needed. These diagnostic tolerances leave the primary
interval unchanged. Investigate misses without changing seeds or
tolerances. Report estimates, exact values and deviations even on failure.
Never demand a definitive sampled decision at the exact 1/6 boundary.
These checks do not establish empirical coverage or real-world accuracy.

### 3. Preserve existing behavior and reproducibility

After activation, read [AGENTS.md](../AGENTS.md), the README, both existing
protocols, code and tests. Start from a clean default branch. First save
baseline results and genuine legacy runs in temporary locations. Keep
Python 3.10+ and the standard library sufficient. Add a distinct versioned
model and method with a closed, bounded input contract. Keep exact methods
as the default for existing fixtures. Stream counts with bounded memory.
Document wall time and peak memory on the test host. Reject invalid
parameters, unknown versions, excessive work and conflicting assumptions
before publication. Keep the primary sample size and decision rule fixed.

Run these commands offline in fresh paths for the future implementation.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/legacy-040
python3 -m validation replay runs/legacy-040
python3 -m validation run examples/queue-ranking.json --out runs/ranking-040
python3 -m validation replay runs/ranking-040
python3 -m validation run examples/queue-shift.json --out runs/shift-040
python3 -m validation replay runs/shift-040
```

- Preserve all 32 existing tests and add deterministic unit, negative,
  integration and replay tests. Document a separate command for the full
  fixed-seed validation suite if it is too slow for default tests.
- Check draw history isolation, overwrite refusal and both legacy exact
  result formats. Replay genuine v0.2.0 and v0.3.0 runs unchanged.
- Publish only complete runs with immutable spec, result, report and
  manifest. Record versions, provenance, runtime, revision, UTC time, ID,
  seed, stream mapping, N, rule, digests and replay command. Recompute
  counts, units, interval, decision and report on read-only replay.
  Test corruption even after recomputing digests. Valid outcomes exit 0,
  including inconclusive. Invalid input, failed execution or mismatch exits 2.
- Repeat in a second clean checkout. Compare scientific payloads exactly on
  supported runtimes, excluding volatile metadata. Record evidence honestly
  under AGENTS.md. Report untested versions, limitations and the cheapest
  challenge to the forecast assumption. No claims of independent replication
  or field performance. Commit no generated runs or private data.

## Mandatory review and handoff

Use a separate implementation PR after authorization. Include the frozen
protocol revision, validation commands, results and deviations, regression
matrix, computational cost, privacy review, limitations and rollback.
Keep prior versions available for historical replay. Require a non-author
human to check the pairing, information restrictions, exact references,
statistical bound, decision edges and replay on the final revision.
Resolve blocking findings, pass required checks and renew recorded approval
after changes. Leave the PR open if review is unavailable. The owner controls
merge. Never enable auto-merge, publish a release or start another milestone.
