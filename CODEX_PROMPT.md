# EUREKA v0.3.0 — Uncertainty and Robustness Engine

## Assignment

Implement, test and document **exact uncertainty enumeration** for the synthetic
two-job queue. Answer one question for a dispatcher who must act on a fallible
ranking. How often can the ranking be wrong before expected savings fall below
1.25 minutes per job?

Deliver the exact method in one focused implementation PR. Complete the
scientific checks and mandatory review below before introducing Monte Carlo.
The final section specifies the conditions for a separate sampling proposal.
Do not start that work automatically.

## Establish the baseline

Read [AGENTS.md](AGENTS.md), this file, [README.md](README.md), the
[queue protocol](docs/queue.md), generator, validation package and tests in
full. Check narrower instructions, Git status and history. Preserve unrelated
work. Start a feature branch from the current default branch. Give a short
plan, then build the working implementation.

Before editing, run the following from a clean checkout with a fresh output
path. Record the revision, Python version, results and any existing failures.
Keep this original run locally for cross-version replay testing.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/baseline-020
python3 -m validation replay runs/baseline-020
```

Keep Python 3.10+ and the standard library sufficient offline. Keep experiments
synthetic. No network services, new jobs, deployment, tags, paid dependencies
or changes to the morning task. Keep generated runs and private research out
of Git and public logs.

## Predeclared experiment

Freeze the example and a hand calculation before running the new engine.
Preserve the original protocol if later exploration changes a parameter.

- Both jobs arrive at zero. One server works without interruption or switching
  costs. Actual A takes 6 minutes. Actual B takes 2 or 4 minutes with equal
  probability. The baseline always serves A first.
- The candidate acts only on the supplied ranking. For unequal durations the
  ranking puts the shorter job first with probability `1 − p` and the longer
  first with probability `p`. Apply the same conditional error rate to each
  duration case. For equal durations always choose A. No error flips a tie.
  Use actual durations to score both policies on the same case. Never let
  the candidate correct a mistaken ranking using the true durations.
- Measure mean wait **before service starts**, in minutes per job. The first
  wait is zero and the second equals the first job's actual service time.
  Improvement is baseline mean minus candidate mean. Retain negative values.
- Treat each specified `p` as a separate assumption. For each rate enumerate
  every primary duration and ranking outcome exactly once. Multiply normalized
  duration weight by conditional ranking probability. Combine ties into one
  outcome. Include every positive-mass outcome and stop after the full grid.
  Exclude zero-mass outcomes from extrema. Never average across error rates
  or mix sensitivity cases into primary probabilities.
- At each rate **support** when exact expected improvement is at least the
  declared threshold and **refute** otherwise. Either decision is a successful
  execution. Execution failures are errors. This method has no inconclusive
  region, sampling uncertainty, confidence interval or random seed.

## Scientific acceptance criteria

The following are calculated reference values for the fixture. Implement the
general weighted enumeration and test it against a separate derivation.
For B = 2 and 4, correct rankings save 2 and 1 minutes per job respectively.
A reversal saves zero in either case. Hence the baseline mean is 3,
expected savings are `3(1 − p)/2` and candidate mean is `3 − expected savings`.
Only a correct ranking at B = 2 reaches the threshold individually.

| Error rate p | Candidate mean (min/job) | Expected savings (min/job) | Mass meeting threshold | Decision |
| --- | --- | --- | --- | --- |
| 0 | 3/2 | 3/2 | 1/2 | supported |
| 1/10 | 33/20 | 27/20 | 9/20 | supported |
| 1/6 | 7/4 | 5/4 | 5/12 | supported |
| 1/4 | 15/8 | 9/8 | 3/8 | refuted |
| 1/3 | 2 | 1 | 1/3 | refuted |
| 1/2 | 9/4 | 3/4 | 1/4 | refuted |
| 1 | 3 | 0 | 0 | refuted |

Require automated tests for every row and the following properties.

- [ ] Probabilities are nonnegative and sum to exactly one per rate. The
  duration marginals match the input weights. Weighted branch improvements
  equal the difference of expected waits. The baseline stays fixed.
- [ ] Derive the supported interval from the weighted expectations at
  `p = 0` and `p = 1` by linear interpolation. Handle constant effects,
  all rates supported and no rates supported. For this example the interval
  is exactly `[0, 1/6]`. Test `1666/10000`, `1/6` and `1667/10000`.
  Rounding the boundary to 16.67% changes the decision. Never decide on
  display values or infer the boundary from the last passing grid point.
- [ ] Sensitivity B = 6 gives zero at every rate. At B = 8 a reversal
  serves B first and loses 1 minute per job, giving expected improvement
  `−p`. Also test B > A in the primary distribution to catch clipped losses.
- [ ] At zero error reproduce v0.2.0 scientific values. Test nonuniform
  weights (B = 2 and 4 weighted 1 and 2 give savings `4(1 − p)/3`),
  reordered inputs, changed A, changed threshold and a grid omitting 1/6.
  Compare exact values with zero tolerance.

## Implementation and reporting

1. Extend the existing run and replay CLI. Add `examples/queue-ranking.json`
   with the seven rates above and both sensitivity cases. Define a distinct,
   versioned model contract with explicit ranking uncertainty, units,
   assumptions, claim, decision rule and synthetic provenance. Preserve
   `examples/queue.json` and its known-duration semantics.
2. Use exact rational arithmetic. Accept each rate as an object with integer
   `numerator` and `denominator`, with `0 ≤ numerator ≤ denominator ≤ 1000000`
   and positive denominator. Reject equivalent duplicates, empty lists,
   booleans, non-integers, invalid probabilities, duplicate JSON keys,
   unsupported fields, units, versions and contradictory assumptions.
   Retain bounded input parsing and exact decimal thresholds. Bound the
   expanded outcome count and artifact sizes. Test that the largest accepted
   run can replay. Reject oversized requests before publication.
3. Separate parsing, pure calculation, decisions, reporting and storage.
   Record the original bytes in `spec.json`, exact values in `result.json`,
   a readable `report.md` and reproducibility metadata in `manifest.json`.
   Include versions, method, provenance, UUID, UTC time, source revision
   when known, runtime, dependencies, payload digests and replay command.
4. Show the claim, policy information, assumptions and units. For each rate
   report branch weights, actual order, waits, improvement, positive-mass
   range, expectations, mass meeting threshold, decision and separate
   sensitivity results. Include the exact supported interval. Explain why
   branch mass differs from the decision on expectation. Label rates as
   hypothetical inputs. No empirical error frequency has been measured.
5. Link claim-specific evidence and hand calculation. Explain how errors
   correlated with duration, different arrivals or setup costs could overturn
   the conclusion. Propose a falsifiable next test. Follow AGENTS.md evidence
   levels. For L4 rerun in a separate clean checkout and record environment,
   commands, revision and comparison of scientific payloads. Exclude volatile
   metadata. A self-check establishes neither independent replication nor
   real-world performance.

## Regression and delivery checks

Run all checks offline from clean checkouts using fresh paths. Use temporary
directories for automated writes. Record observed results, failures and skips.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/legacy-030
python3 -m validation replay runs/legacy-030
python3 -m validation run examples/queue-ranking.json --out runs/ranking-030
python3 -m validation replay runs/ranking-030
```

- [ ] All 17 original tests and all new tests pass without weakening prior
  assertions. Verify seed-42 preview, history isolation, saved JSON fields,
  order-independent triple exclusion and overwrite refusal. An unrelated
  dated draw must remain byte-for-byte unchanged.
- [ ] The original fixture still yields 1.5 minutes per job, mass 1/2 and
  zero savings in both sensitivity cases. Threshold 1.75 still refutes.
  Run and replay exit 0 for valid findings, including mixed decisions across
  rates. Usage, validation, storage and replay errors exit 2.
- [ ] Replay the actual saved v0.2.0 baseline with the upgraded CLI. Verify
  original bytes and modification times remain unchanged. Explicitly support
  compatible engine, model and schema combinations. Reject unknown versions.
  Keep the original report format reproducible for legacy runs.
- [ ] Test existing destinations, interrupted writes, missing or damaged
  files and altered scientific results even after updating digests. Check
  rate, probability, unit, interval and decision mismatches. Replay must
  recompute from saved inputs. Failed runs publish no partial result.
- [ ] Update README, version references and protocol documentation. Include
  runnable examples, numeric limits, artifact formats, exit codes, legacy
  replay, rollback and the hand derivation. Inspect staged files and diff
  for secrets, private paths, generated records and unrelated work.

## Mandatory pull-request review

Open a focused PR against the current default branch. Never push directly
to the default branch, enable auto-merge or merge the implementation yourself.
Verify the link. If remote access is blocked, preserve the branch and state
the exact outstanding steps.

Include a checklist mapping each criterion to its test or evidence, the
reference and observed results side by side, commands, environments, regression
outcomes, known limitations, privacy review and rollback. Request review of
both the science and software. A reviewer must check the derivation, boundary,
negative sensitivity case, fairness of the comparison, legacy replay and
failure handling.

**Merge requires recorded approval from at least one human reviewer other
than the PR author on the final revision**, resolution of blocking feedback
and passing required checks. Re-run affected tests and request fresh approval
after changes. A self-review or green test suite cannot substitute for approval.
If review is unavailable, leave the PR open and report review pending.
The owner retains the merge decision.

## Later Monte Carlo work

Keep sampling outside the v0.3.0 exact-method PR. Only after that PR passes
the above checks, receives approval and is merged may the owner authorize a
separate Monte Carlo assignment. First identify a concrete case where exact
enumeration becomes impractical. Preserve exact enumeration as the reference.

Before sampling, preregister the estimator, paired inputs, generator and seed
policy, sample size, stopping rule, uncertainty method, numerical tolerances
and decision boundaries including an inconclusive region. Require reproducible
seeded replay and comparisons against the exact table across multiple fixed
seeds. Distinguish sampling error from assumed ranking error and model bias.
Subject the sampling PR to the same mandatory review.
