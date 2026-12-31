# Synthetic queue protocol · schema 1

## Scope and predeclared test

A dispatcher with two jobs can keep arrival order (A first) or use known
durations to schedule the shorter job first. A wins ties. Both jobs are
available at time zero to one uninterrupted server with no switching cost.
Compare the policies on identical inputs. The endpoint for each job is time
from arrival to service start. Completion time would include service and
answer a different question.

The [public fixture](../examples/queue.json) encodes the assignment's
predeclared claim. At A = 6 minutes and equiprobable B = 2 or 4 minutes,
expected baseline mean wait minus candidate mean wait must be at least
1.25 minutes per job. Larger is better. Enumerate each primary case once,
exclude none and stop after the last case. Evaluate B = 6 and 8 separately.
There is no sampling, fitted parameter, seed or sampling confidence interval.
Weights are assumptions. A change to them defines a different experiment.

## Hand calculation

The first job waits 0 minutes. The second waits for the full duration of
the first job. For example, when B takes 2 minutes, the waits in A,B order
are (0,6) under the baseline and (2,0) under the candidate. Divide each sum
by two jobs. Subtracting means gives (6 − 2) / 2 = 2 minutes per job.

| B in minutes | Primary probability | Baseline mean | Candidate mean | Reduction (min/job) |
|---|---|---|---|---|
| 2 | 1/2 | 3 | 1 | 2 |
| 4 | 1/2 | 3 | 2 | 1 |
| Expected | 1 | 3 | 1.5 | 1.5 |
| 6 (tie) | outside | 3 | 3 | 0 |
| 8 | outside | 3 | 3 | 0 |

The exact expectation is (2 + 1) / 2 = 1.5, above 1.25 by 0.25 minutes per
job. The primary range is [1, 2]. Only B = 2 clears 1.25, giving probability
mass 1/2. This mass describes variation across cases and says nothing about
confidence in the model. Support requires expectation ≥ threshold. Anything
lower refutes the claim. This exact method has no inconclusive region.

The sensitivity cases show the effect disappears when A already goes first.
For another check with primary probability p on B = 2, expected savings
are 2p + (1 − p) = 1 + p. Below p = 1/4 the original threshold is missed.

## JSON contract

Supply one UTF-8 object of at most 65,536 bytes. The
[example](../examples/queue.json) is the complete field list. Every key is
required exactly once at its shown level. Extra keys and expressions are
invalid. Schema and model versions are strings. Keep all fields exactly
as shown except the following numeric inputs and case lists.

| Field | Accepted values |
|---|---|
| `operating_range.a` | Integer minutes, 1 through 1,000,000 |
| `operating_range.scenarios` | Array of 1–100 objects, each containing only `b` and `weight` |
| `b` | Integer minutes, same limits as A |
| `weight` | Integer 1 through 1,000,000. Probability equals weight divided by total primary weight. |
| `sensitivity` | Array of 1–100 B durations with no weights |
| `threshold` | Finite JSON number in minutes per job, optional minus sign, up to 12 digits before and 12 after the decimal point, no exponent |

Use distinct B durations across both lists. A may equal B. Boolean values
and floating-point tokens such as 2.0 are invalid for integers. The fixed
claim and decision rule refer to the single threshold field. The engine
sorts cases by B for comparison while preserving the exact original bytes.
Only synthetic inputs are supported.

## Records and verification

All scientific arithmetic uses exact fractions, including conversion of
the threshold from decimal. The machine result stores durations and weights
as integers, and probabilities, threshold, means, range and reductions as
reduced strings such as `"3"` or `"3/2"`. Reports display terminating decimals
and retain fractions for repeating values. Comparisons have zero tolerance.

A run stages four files on the destination filesystem, marks them read-only
and renames the completed directory into place. Use a trusted local directory
and a separate new name per writer. Never edit a run. Record corrections in a
new directory and reference the original manifest run ID in local notes.
Read-only permissions and SHA-256 checks detect or discourage accidental
changes. Anyone able to replace the files and manifest can rewrite history.
Keep trusted backups. Git ignores `runs/` and provides no backup for it.

The manifest records a UUID, UTC time, engine, Python implementation and
version, standard-library dependency, method, provenance and Git HEAD when
available (`+modified` indicates local engine edits). For destinations outside
the working directory's `runs/`, set the shell variable `RUN_DIR` to the run
path before using the recorded replay command. This keeps absolute private
paths out of the manifest. Replay never executes saved commands.

Engine 0.3.0 replays this schema 1 model from engines 0.2.0 and 0.3.0.
See the [compatibility rules](ranking.md#records-and-replay).
Both publication and replay check the manifest format. The run ID must be
a canonical UUID4. Creation time must use the engine's ISO format with a
`+00:00` offset. The source is a full 40- or 64-digit hexadecimal Git ID
with optional `+modified`, or `unknown`. The manifest records a Python version,
implementation, the standard library and a single replay command using a
quoted path under `runs/` when needed or the external `"$RUN_DIR"` placeholder.
These checks assess format only. They cannot authenticate the recorded
history or prove which environment produced the data.

Replay requires all four files to be regular files within the run directory.
Copy the files themselves when moving a run. Symbolic links in place of any
of the four files cause an error even when the linked bytes match. The old
location need not exist. Replay checks the three payload digests, validates
the saved specification, recalculates every scientific field and checks the
rendered report. Scientific comparisons require exact values and JSON types.
Replay checks object keys and list lengths against the recomputed result
before descending into their contents. It never serializes saved JSON values.
This prevents nested inputs from expanding through indentation during
comparison. The input byte limits still apply during parsing.
An index in a mismatch message starts at zero. For example,
`result.scenarios[1].weight` refers to the weight of the second case in
sorted order. Valid changes in runtime metadata do not affect this comparison.

If verification fails, keep the original for investigation. Restore a trusted
copy separately or start a new run from a verified input. A matching replay
checks computational reproducibility only.
For rollback, retain the original checkout or revision with the local records
for replay, and revert the feature commit(s) for draw-only use. There is no
draw migration. Future schema changes should preserve old runs and write
conversions separately.

## Evidence and next test

The prediction, worked calculation and executed finite model cover L0, L2
and L3 respectively for this fixture. No empirical or independent replication
claim follows. A dispatcher may lack reliable durations. Staggered arrivals
can remove the choice of order, and setup time can offset savings.

The [ranking extension](ranking.md) implements the proposed offline check.
The dispatcher receives a reversed
ranking with probability 0, 1/6, 1/3 or 1. Keep actual durations and the
baseline fixed. Enumerate correct and reversed orders at each error rate,
including all cases. Test the same 1.25 threshold separately at each rate.
This measures sensitivity to bad information without estimating actual
error rates. Real-world claims would still require independent timed trials
with recorded arrivals, service starts, setup times and clock uncertainty.

## L4 computational reproduction record

The implementing agent ran the following commands at revision
`26d7a8563f2feb9f2c81bcccba2e698cde65c46e` in two fresh local
`git clone --no-local` checkouts on the same Linux x86_64 host. Each used
a clean environment (`env -i`, separate HOME, user site disabled, PATH
selecting CPython 3.12.14 and 3.13.5 respectively). Only the standard
library was needed. This is a self-check by one investigator.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/demo-001
python3 -m validation replay runs/demo-001
```

Both passed 17 tests, reproduced the seed-42 preview (paper folding,
acoustics, accessibility design, no electricity), supported the prediction
at 1.5 minutes per job and matched on replay. From the common parent of
the two checkouts, all three byte comparisons succeeded with zero tolerance.

```sh
for f in spec.json result.json report.md; do
  cmp "first/runs/demo-001/$f" "second/runs/demo-001/$f"
done
```

The result SHA-256 was
`1f99a44d11f92ddec66432ca0be5085218e003ebc6920937146928f3ec62268a`
in both runs. UUIDs, timestamps and Python versions differed as expected.
The README's second experiment also ran and replayed successfully on
3.12.14 with a refuted decision. Python 3.10 was unavailable for testing.
