# EUREKA · 0.3.0

Draw three disciplines from different fields and one practical constraint. Use the combination to design something useful and test what makes it different.

## Try a draw

Run from the repository root with Python 3.10 or newer. No packages or API keys are required.

```sh
python3 eureka.py --seed 42
python3 -m unittest -v
python3 eureka.py --save
```

Preview draws ignore history. Saving creates `runs/YYYY-MM-DD/draw.json` using the local date or an explicit `--date YYYY-MM-DD`. It excludes triples already saved locally and refuses to overwrite a draw. To replay a saved selection, use the same seed, Python version, field list and prior history in a separate directory.

## From draw to experiment

1. Identify a concrete frustration. Borrow a mechanism from each discipline and sketch several solutions within the constraint.
2. Compare mechanisms with earlier ideas, products, patent documents, papers and open-source projects. Record the closest match and the difference that matters to a user.
3. Build the smallest offline demonstration or specify a test with a measurable failure threshold. Separate measurements from predictions.
4. Record cost in CAD, a likely buyer, the strongest objection and the next test. Reject duplicates. A search cannot establish worldwide novelty.

The Python program handles the draw and local history. A separate ChatGPT task handles scheduled research and reporting. Cloning this repository starts no background jobs. Local runs are ignored by Git by default. Keep unpublished work out of public commits.

## Run the scientific validation engine

From a clean checkout with Python 3.10+ and a fresh destination, run these commands offline.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/demo-001
python3 -m validation replay runs/demo-001
```

The synthetic queue tests whether serving the shorter job first reduces expected
waiting time by at least 1.25 minutes per job. The calculated reduction is
1.5 minutes per job, so the model supports the claim. Half the probability
mass meets the threshold individually. The two sensitivity cases give zero
savings. This result depends on knowing the durations in advance.

Open `runs/demo-001/report.md` for the evidence and limitations. Each run also
contains the original `spec.json`, exact `result.json` and a `manifest.json` with
runtime, source, replay command and digests. Replay reads these files without
writing to them. Exit 0 indicates successful calculation or matching replay,
including a **refuted** claim. Exit 2 indicates a usage, input, storage or
verification error. Errors provide no scientific decision.

Keep the four files together as ordinary files when moving a run. Replay
checks the recording metadata and payloads, then recomputes the result.
A message such as `replay mismatch in result.scenarios[1].improvement`
identifies the second primary case. Preserve the failed record and compare
it with a trusted backup. See [verification details](docs/queue.md#records-and-verification).

For a second experiment, copy the example, change just the threshold and
use a new output directory. This example is an exploratory comparison.

```sh
python3 -c 'import json; s=json.load(open("examples/queue.json")); s["threshold"]=1.75; json.dump(s, open("runs/stricter.json","x"))'
python3 -m validation run runs/stricter.json --out runs/demo-002
python3 -m validation replay runs/demo-002
```

The stricter claim is refuted. See the [schema and hand calculation](docs/queue.md)
for input limits, interpretation, replay and rollback. Draw history remains
separate. Use a fresh non-date name for each experiment.

## How often can the ranking be wrong?

A dispatcher who lacks reliable durations can follow a supplied ranking.
Run the synthetic uncertainty experiment with a fresh output directory.

```sh
python3 -m validation run examples/queue-ranking.json --out runs/ranking-030
python3 -m validation replay runs/ranking-030
```

With equally likely B durations of 2 and 4 minutes and A fixed at 6, the
ranking saves at least 1.25 minutes per job in expectation for error rates
**from 0 through 1/6 inclusive**. At 1/6 only 5/12 of the probability mass
meets the threshold individually. Rounding the input to 16.67% flips the
decision. The rates are hypothetical and apply equally to both durations.

See [the ranking protocol](docs/ranking.md) for the exact calculation,
limits, cross-version replay and reproduction record. The report separates
primary outcomes from stress cases, including losses when B is longer.
The CLI accepts both supported and refuted results in one successful run.
