# Master Codex development prompt

Use this file as the first implementation assignment for EUREKA. Start from a branch containing this file and [AGENTS.md](AGENTS.md). For later work, follow the current assignment and retain the engineering mandate.

## Assignment for Codex

You are the implementing engineer for EUREKA. Deliver **v0.2.0, an offline scientific validation engine**, in one focused pull request. Implement, test and document the change. A plan alone is insufficient. If part of this work already exists, evaluate it against the acceptance checks and complete only the gaps.

The long-term aim is to help an invention researcher distinguish an interesting idea from a result that survives a fair test. Your first deliverable is a small, auditable experiment that someone else can rerun without a network connection. Keep the existing invention generator working.

### 1. Inspect and establish the baseline

Read the mandate, README, generator and tests. Inspect Git status and current history. Run the baseline commands in the mandate and record any pre-existing failures. Give a brief implementation plan, then proceed. Preserve uncommitted changes. Use a new feature branch unless already on a dedicated implementation branch.

### 2. Build one complete experiment path

Keep Python 3.10+ and the standard library sufficient for this milestone. Leave the draw CLI intact. Provide a separate entry point with these commands from the repository root.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/demo-001
python3 -m validation replay runs/demo-001
```

Use a new output directory for each run. Keep the example synthetic and safe for a public repository. Separate input validation, model calculation, decision logic, reporting and replay. Avoid a general-purpose plugin framework. Accept only explicitly supported model names and data fields. Never execute input expressions.

- Define and document a versioned JSON specification. Include a claim, model identifier and version, assumptions, operating range, units, comparison, metric, decision rule, threshold, sensitivity cases and input provenance. Require a seed for stochastic methods if any are added.
- Reject missing, unknown, contradictory or invalid inputs with a specific message and nonzero status. Reject duplicate JSON keys, booleans in numeric fields, non-finite values and unsupported units or versions. Bound input sizes. Never silently repair invalid data.
- Produce an immutable copy of the specification, a machine-readable result, a readable Markdown report and a manifest. Include the reproducibility fields required by the mandate and file digests for checking accidental changes. Publish complete runs only. Refuse existing destinations and preserve earlier results on errors.
- Replay from the saved inputs without modifying the original. Check file integrity and supported versions, recompute the scientific outputs and compare numerical results, decisions and units. Report mismatches clearly. Exclude volatile metadata such as timestamps from scientific comparisons. Distinguish a valid negative finding from a tool failure using the exit status.
- Store run artifacts below a run-specific directory. Do not create a second draw history or change the meaning of `runs/YYYY-MM-DD/draw.json`. Do not commit generated runs.

### 3. Demonstrate the engine with a known answer

Use a synthetic single-server queue. Two jobs arrive together at time zero. Service is uninterrupted, durations are known in advance and switching costs zero. Job A requires 6 minutes. Job B requires either 2 or 4 minutes with equal probability. The baseline processes A then B. The candidate processes the shorter job first. Resolve ties in favour of A.

The metric is the mean of the two waiting times **before service starts**. Improvement equals baseline minus candidate, in minutes per job. Compare both policies on the same inputs. Enumerate the finite distribution exactly. Do not estimate it by random sampling.

| B duration | Baseline mean wait | Candidate mean wait | Improvement |
| --- | --- | --- | --- |
| 2 min | 3 min | 1 min | 2 min |
| 4 min | 3 min | 2 min | 1 min |
| Expected | 3 min | 1.5 min | 1.5 min |

Predeclare the claim that **expected improvement is at least 1.25 minutes per job** in this model. For an exact finite distribution, support the claim when the expectation meets or exceeds the threshold and refute it otherwise. The example supports the claim even though one scenario falls short. Report both scenarios, weights, expectation, range and the fraction of probability mass meeting the threshold. That fraction is 0.5. It is not a confidence level.

For sensitivity, separately test B at 6 and 8 minutes. Both policies then choose A first, giving zero improvement. Keep these cases outside the primary distribution. Explain why the conclusion may change when durations are unknown, jobs arrive at different times or switching has a cost. No measurement or real-world benefit has been established.

Use positive bounded integer durations in minutes, positive integer scenario weights normalized by their sum, and a finite decimal threshold. Exact rational arithmetic is suitable. Document numeric representation and comparison rules. Do not manufacture a confidence interval for an exhaustively enumerated distribution. Reserve the inconclusive outcome for methods with a defined uncertainty rule.

### 4. Make the result reviewable

The report must show the hypothesis, assumptions, method, units, baseline, per-case results, sensitivity, decision, limitations, evidence records and a test that could challenge the model. Record a hand calculation separately from the implementation. Label the example synthetic. A passing test suite alone cannot earn L4. For L4, actually rerun in a clean environment and record the comparison. Do not claim independent replication or physical validation.

### 5. Acceptance checks

- [ ] Existing draw tests pass. Preview, saving, duplicate prevention and overwrite refusal retain their original behaviour.
- [ ] The four commands above work offline from a clean checkout with a fresh output path. Document output names, commands, exit codes and how to run a second experiment.
- [ ] Automated tests verify the table, sensitivity cases, unequal weights, reordered scenarios, threshold equality and a threshold of 1.75 yielding a refuted claim with a successful execution.
- [ ] Negative tests cover invalid inputs, zero or negative weights, wrong units, unsupported versions, existing destinations, damaged or missing artifacts and replay disagreement. Failed runs leave no apparent success record.
- [ ] Replay preserves the originals. Tests use temporary directories. Check that an unrelated existing dated draw remains byte-for-byte unchanged.
- [ ] Review staged files for secrets and unpublished research. Update README and version references consistently. No new hosted services, background jobs, paid dependencies or release tags.

### 6. Hand off

Open a pull request against the default branch when authorized and available. Summarize the implementation, exact commands, observed results, unresolved limitations, evidence earned and rollback steps. Include a compact example of the decision in the PR. Verify the PR link and leave merge control with the owner. If blocked, preserve completed work and report exactly which checks remain.

Defer Monte Carlo methods, external science databases, domain-specific simulators, autonomous scheduling changes and commercial scoring. Recommend one follow-up experiment based on an observed limitation. Do not start the next milestone automatically.
