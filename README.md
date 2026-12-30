# EUREKA · 0.1.0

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
