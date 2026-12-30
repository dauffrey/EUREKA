# Synthetic ranking protocol · model 1

## Prediction and stopping rule

A dispatcher can follow a fallible ranking or always serve A first.
For the [fixed synthetic experiment](../examples/queue-ranking.json),
test whether the ranking saves at least 1.25 minutes per job in expectation.
Use the [original paired queue](queue.md) with simultaneous arrivals,
one uninterrupted server and no switching cost. Use the actual durations
to score each order. The dispatcher sees only the supplied order.
For unequal durations the shorter job ranks first with probability 1 − p,
the longer with probability p, conditional on each B. Ties always put A first.

At each hypothetical p in the table, enumerate all positive branches once,
then stop. Multiply conditional probabilities by normalized case weights.
Evaluate B = 6 and 8 separately with unit case mass. Never pool rates or
include sensitivity cases in the primary result. Support on equality or
above and refute below. No measurements, sampling or fitted parameters.

## Hand calculation

The first job waits zero and the second waits the actual duration of
the first. Divide by two to get mean wait before service in minutes per job.
With A = 6 the baseline mean is 3. Serving B first saves (6 − B)/2,
so for equiprobable B = 2 and 4 the correct savings are 2 and 1.
A reversal restores baseline order. Expected savings are 3(1 − p)/2.
Only the correct B = 2 branch clears 5/4 individually, with mass (1 − p)/2.

| p | Candidate mean | Expected savings | Mass ≥ 5/4 | Exact decision |
|---|---|---|---|---|
| 0 | 3/2 | 3/2 | 1/2 | supported |
| 1/10 | 33/20 | 27/20 | 9/20 | supported |
| 1/6 | 7/4 | 5/4 | 5/12 | supported |
| 1/4 | 15/8 | 9/8 | 3/8 | refuted |
| 1/3 | 2 | 1 | 1/3 | refuted |
| 1/2 | 9/4 | 3/4 | 1/4 | refuted |
| 1 | 3 | 0 | 0 | refuted |

Solving 3(1 − p)/2 ≥ 5/4 gives **[0, 1/6]**. At 1666/10000
savings are 1.2501, while 1667/10000 (16.67%) gives 1.24995 and fails.
A tie at B = 6 saves zero. At B = 8 the correct order saves zero
and reversal loses one minute per job, giving −p.

Generally sum w × max(A − B, 0)/2 for perfect rankings and
w × min(A − B, 0)/2 for reversed rankings using normalized weights w.
Call these endpoints G and H. Since G ≥ H and the same p applies in
each case, expected savings G + p(H − G) never increase. For threshold T,
support all rates if T ≤ H, none if T > G, otherwise [0, (G − T)/(G − H)].
This covers constant effects without dividing by zero.

## Input contract

Run from the repository root with Python 3.10+ and the standard library.

```sh
python3 -m validation run examples/queue-ranking.json --out runs/ranking-030
python3 -m validation replay runs/ranking-030
```

The [fixture](../examples/queue-ranking.json) lists every required field.
Keep the exact strings shown, including schema "1", model
`two_job_queue_ranking`, model version "1", synthetic provenance, units,
assumptions and policies. Apply the [queue numeric rules](queue.md#json-contract)
to A, primary scenarios, sensitivity and threshold. Use 1–100 primary cases
and 1–100 sensitivity cases with distinct B values across both lists.
Durations and primary weights are integers in 1..1,000,000. Use a signed
plain JSON number with at most 12 digits per part for the threshold.

Supply 1–100 distinct `error_rates`, each with only integer `numerator`
and `denominator`. Require 0 ≤ numerator ≤ denominator ≤ 1,000,000
and denominator ≥ 1. Equivalent fractions count as duplicates. No
booleans, expressions, unknown fields or duplicate keys are allowed.
Results sort by exact rate then B. To bound work, reserve two branches
per rate per B including sensitivity, even for ties and endpoints.
The product 2 × rates × (primary count + sensitivity count) must be
at most 4,096. The engine also calculates any missing primary endpoints
for interpolation without adding them to the reported grid.

## Records and replay

Use a fresh destination under `runs/`. The [local storage precautions](queue.md#records-and-verification)
apply. Exit 0 means successful calculation or matching replay, including
mixed or entirely refuted decisions. Usage, validation, storage and replay
errors exit 2. Oversize payloads fail before publication.

| File | Maximum bytes | Contents |
|---|---:|---|
| spec.json | 65,536 | Original UTF-8 input bytes |
| result.json | 4,194,304 | Exact scientific payload |
| report.md | 1,048,576 | Primary summary, branches, sensitivity, evidence and limits |
| manifest.json | 65,536 | Versions, UUID, UTC creation time, Git revision when available, runtime, dependencies, method, provenance, replay command and SHA-256 payload digests |

In the ranking result, `endpoint_improvements` lists savings at 0 and 1.
`supported_interval` is a closed pair or an empty array for no support.
Each entry of `rates` has an `error_rate`, primary `scenarios`, `expected`
waits and gain, `improvement_range`, `mass_meeting_threshold`, `decision`
and one separate summary per sensitivity B. Each branch records raw
case weight, conditional and joint probability, ranking outcome, first
job (the other goes second), mean waits and improvement. Durations and
weights are integers. Other scientific numbers are reduced fraction
strings, including whole numbers. Display decimals never enter decisions.

Schema 1 accepts engine 0.2.0 manifests only for `two_job_queue` version 1,
implicit in that manifest format. Engine 0.3.0 records explicit model and
model version for either queue model, both version 1. Replay checks
digests, validates the saved input and compares recalculated fields and
report without changing the originals. No migration is needed. To roll
back, revert this PR and retain the 0.3.0 checkout to replay its runs.
Older software cannot replay new manifests. Keep local backups separately.

## Evidence and next test

L0 applies to the [prediction](#prediction-and-stopping-rule), L2 to the
[derivation](#hand-calculation) and L3 to the synthetic grid executed below.
Neither real performance nor independent replication has been established.
Different arrivals may remove the choice of job. Setup costs may consume
the gain. The same average error frequency can be more costly when errors
concentrate on large gaps.

For a separate offline challenge, keep the fixture and total error mass
1/6 fixed. Compare uniform errors against conditional error 1/3 at B = 2
and zero at B = 4. Enumerate all positive branches under each policy and
stop. Predict that the concentrated case falls below 5/4. A value at or
above 5/4 would refute this prediction. The current input contract only
models a common conditional rate.

## L4 computational reproduction

At clean baseline `177321178bef9742563d9ceefbdae82d3c53fd4f` on CPython
3.12.14 all 17 tests passed and the seed-42 preview returned paper folding,
acoustics, accessibility design and No electricity. The original run and
replay supported the claim at 1.5 minutes per job.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/baseline-020
python3 -m validation replay runs/baseline-020
```

The implementing agent then checked revision
`0945413a0a1fa04ac0612e994431c1bc4a584d8b` in two fresh
`git clone --no-local` checkouts (first and second) on one Linux x86_64
host. Each used `env -i`, separate HOME, PYTHONNOUSERSITE=1 and PATH
selecting CPython 3.12.14 and 3.13.5 respectively. Python 3.10 was
unavailable. This was a self-check. BASE denotes the original checkout.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/legacy-030
python3 -m validation replay runs/legacy-030
python3 -m validation run examples/queue-ranking.json --out runs/ranking-030
python3 -m validation replay runs/ranking-030
python3 -m validation replay "$BASE/runs/baseline-020"
```

Both passed all 32 tests with no skips, matched the preview and reproduced
every table row exactly. Both also ran and replayed the README's stricter
1.75 example with a refuted decision. The saved 0.2.0 files retained all
four SHA-256 digests and modification times. New legacy scientific files
matched the baseline byte for byte. From the parent of both new checkouts,
all comparisons below passed with zero tolerance. Manifest metadata was
excluded from cross-run comparisons.

```sh
for run in legacy-030 ranking-030 demo-002; do
  for f in spec.json result.json report.md; do
    cmp "first/runs/$run/$f" "second/runs/$run/$f"
  done
done
```

The ranking result SHA-256 was
`8fd8c88f915adcef824db6bd6670bc46217afa1675c107472855d0688665946b`.
The legacy result retained
`1f99a44d11f92ddec66432ca0be5085218e003ebc6920937146928f3ec62268a`.
