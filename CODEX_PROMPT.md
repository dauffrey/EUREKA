# EUREKA master development assignment · v0.4.0 through v1.0.0

Build an offline laboratory that can generate a candidate invention, challenge
it against credible alternatives and produce a reproducible decision dossier.
A reader should be able to trace each conclusion to an experiment, a source
or an explicitly untested assumption.

## Execution contract

Read [AGENTS.md](AGENTS.md), [README.md](README.md) and
[DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) in full. Inspect any narrower
instructions, the relevant code, fixtures, tests and current branch. This
assignment defines future work. Creating or merging these instructions does
not start development, release software or approve experiments.

When the owner authorizes execution, use the following loop across sessions.

1. Find the earliest authorized unfinished milestone. Check its prerequisites
   against Git history, review records and the ledger. Preserve unrelated
   work. Resume a matching branch or start from the current default branch.
2. Run the baseline in AGENTS.md. Record pre-existing failures. State the
   planned change and freeze the benchmark, success criteria and comparison
   before inspecting outcomes. Keep the original if a protocol must change.
3. Implement the smallest working end-to-end path. Add a public synthetic
   fixture, a runnable example and an adverse case. Use Python 3.10+ and the
   standard library for the offline path. Keep optional integrations isolated.
4. Run all previous tests, new acceptance tests and the applicable clean
   reruns below. Investigate discrepancies. Preserve failures, uncertainties
   and costs. Never tune the test to obtain a favorable decision.
5. Update README, relevant versions, schema and rollback instructions. Update
   the ledger. Open a focused PR mapping each requirement to tests, observed
   outcomes, evidence and limitations. Verify its link and request review.
6. Stop at an unmet gate. Follow the human review and owner merge rules in
   AGENTS.md. Once merged and verified, resume the next authorized milestone
   from the ledger without requiring a rewritten assignment.

## Regression contract for every milestone

Run from the repository root in a clean temporary checkout with fresh paths.

```sh
python3 -m unittest -v
python3 eureka.py --seed 42
python3 -m validation run examples/queue.json --out runs/check-queue
python3 -m validation replay runs/check-queue
python3 -m validation run examples/queue-ranking.json --out runs/check-ranking
python3 -m validation replay runs/check-ranking
```

- Preserve all 32 original tests and every later accepted regression. Keep
  preview independent of history and preserve save behavior, dated records,
  order-independent duplicate exclusion and overwrite refusal.
- Keep the [exact assignment](https://github.com/dauffrey/EUREKA/blob/2f94d4270b96522c34d7b3a1527525888da612ea/CODEX_PROMPT.md)
  in force for existing models. Verify the [queue](docs/queue.md) improvement
  of 3/2 minutes per job, mass 1/2 and refutation at 1.75. Reproduce all
  seven [ranking rows](docs/ranking.md), the inclusive 1/6 boundary,
  refutation at 1667/10000 and B = 8 expected loss of p minutes per job.
- Replay genuine v0.2.0 and v0.3.0 runs without modifying them. Retain
  compatibility tests for each subsequent format. Check malformed input,
  unsupported units and versions, bounds, tampering even after digest updates,
  partial writes, replay disagreement and isolation from unrelated records.
- For new experiments preserve versioned inputs, exact commands, provenance,
  results, readable report and manifest under a new ignored run directory.
  Replay must recompute scientific outputs and verify file integrity.
  Validation exits 0 for valid findings including refutations and defined
  inconclusive outcomes, 2 for errors. Never invent an outcome on failure.
- Compare scientific payloads in two clean checkouts, excluding volatile
  metadata. Require exact equality for deterministic quantities and declare
  numerical tolerances before testing approximate methods. Report tested
  runtimes, resource use, unsupported environments and any skipped checks.

## v0.4.0 · Monte Carlo simulation and statistical validation

**Entry gate.** Document non-author human review of the final v0.3.0 revision,
label retrospective review honestly, resolve findings and verify the exact
acceptance checks. Obtain explicit owner authorization for this assignment.
Follow the entire [merged protocol](docs/monte-carlo-proposal.md), including
its review corrections. Resolve any conflict before running an experiment.

1. Validate a state reduction against the four-job exact reference. Check
   4,096 histories, weights (11,424, 864, 416, 52,832) in (B,C) order and
   net gain 7/1024. Assess the full 32-job exact solution in one process
   within 60 seconds and 512 MiB for both policies together. Record the
   benchmark. If feasible, report it and obtain an owner decision on scope.
   A program error does not demonstrate computational infeasibility.
2. If sampling is justified, freeze the fixture, seeds, estimator and tests
   before sampling. Implement the protocol's staggered arrivals, paired
   workloads and information restrictions. Verify the first 16 draws and
   the digest of 3,200,000 draw bytes on replay.
3. Run the 24 separate diagnostics at 50,000 pairs each with seeds 401–403.
   Require absolute errors ≤ 1/40 minute per job for two jobs and ≤ 1/250
   in pass-rate difference for four jobs. Test the 142–541 inclusive net-win
   range and rejection of zero and reversed effects. Investigate failures
   before interpreting the primary result. Retain all comparisons.
4. For the primary test use seed 404032 and exactly 100,000 paired shifts.
   Compare the probability of meeting both wait limits against arrival order.
   Use the clipped Hoeffding interval with radius 9/1000. Support when the
   lower bound reaches 1/20, refute when the upper bound is below 1/20,
   otherwise report inconclusive. Test all four boundary examples.
5. Run and replay the protocol's shift example and all legacy checks. Report
   workload identity, counts, diagnostics, limits, uncertainty and deviations.
   Keep sampling uncertainty separate from forecast error and model bias.

## Shared invention benchmark for v0.5.0 onward

Start with a synthetic desk organizer. A seated user needs one-handed access
to frequently used supplies without electricity. Compare with a fixed tray.
Declare item positions, use frequencies, footprint, reach limits, clearance
and a CAD budget before testing. Include an inexpensive rearrangement of the
same tray as a stronger baseline. Distinguish a shorter modeled reach from
a measured time saving or an ergonomic benefit.

Freeze that brief and a contrasting low-risk brief, such as sorting reusable
paper labels in limited space. Carry both forward with stable IDs. Publish
only synthetic examples. Keep private ideas and the local failure history
outside Git. Re-evaluate earlier candidates when assumptions change and link
the new assessment to its predecessor.

## v0.5.0 · Invention synthesis

Build a deterministic offline path from a structured problem and optional
saved draw to competing mechanisms. Use a small documented library of
cross-disciplinary principles. Explain how each transferred principle changes
a component, action and predicted outcome. Preserve the original draw CLI.

**Acceptance.** Generate at least three mechanically distinct candidates
per benchmark, each with user, constraint, mechanism, distinguishing feature,
baseline, predicted direction, failure mode and falsifying test. Detect
renamed duplicates and previously rejected mechanisms. Test replay, changed
constraints and an impossible brief that returns no feasible candidate.
Store decision reasons and make past failures searchable by mechanism and
constraint. Do not claim novelty from a new combination.

## v0.6.0 · Prior work and novelty investigation

Import bounded, inert local records for products, patents, research papers
and open implementations. Track source identifiers, URLs, dates, queries,
licenses, closest mechanisms, differences and gaps. Keep optional authorized
online retrieval separate. Never submit private designs to search services.

**Acceptance.** Provide an offline comparison matrix for both briefs.
Use clearly labeled synthetic retrieval fixtures with a known close match,
a misleading keyword match, a duplicate and an empty search. Test source
traceability, stale or inaccessible records and hostile embedded instructions.
For actual research cite verified sources and record missing coverage.
Synthetic retrieval tests earn no L1. An empty search leaves novelty open.

## v0.7.0 · Validated domain models

Add a model needed by a candidate. For the tray, calculate weighted
one-way reach from a fixed origin using planar distances and normalized
access frequencies. Reject invalid geometry and infeasible layouts before
scoring. Compare both baselines on identical constraints and demand.

**Acceptance.** Independently derive the reference answer. Distances 5 and
10 cm with weights 3 and 1 give 6.25 cm per access. Swapping assignments
gives 8.75 cm. Check the 3–4–5 triangle, unit conversion, translation,
zero total weight, overlapping items, unreachable positions and changed
demand. Report sensitivity and where the advantage disappears. State omitted
motion, handling and setup costs. Document a controlled measurement plan
before claiming physical performance. Leave unsupported domains unmodeled.

## v0.8.0 · Bounded experimentation and optimization

Search feasible design parameters against a frozen objective and resource
budget. Separate tuning cases from held-out evaluation. Log every trial,
including rejected designs and stopping reasons. Compare with existing
solutions under equal information and constraints.

**Acceptance.** Match exhaustive enumeration on a small layout with a known
optimum. Test deterministic tie handling, budget exhaustion, infeasibility
and an adverse demand shift. Freeze the chosen design before opening the
held-out case. Show that changing held-out inputs cannot change selection.
Report gains and losses against both baselines. Preserve a negative result
when simple rearrangement achieves the same or better performance.

## v0.9.0 · Prototype engineering and commercial feasibility

Produce a dimensioned sketch, component list, assembly sequence, controls,
hazards, test plan, measurement uncertainty and stopping conditions for a
low-risk candidate. Identify the buyer, workaround, competing product,
strongest objection and cheapest test of willingness to pay.

**Acceptance.** Reconcile dimensions and parts with the evaluated design.
Show quantities, unit costs, labor, waste and included or excluded taxes and
shipping in CAD. Link each price to a dated source or label it illustrative.
Test totals by hand, budget overruns and missing prices. Unknown costs must
remain visible. Separate estimated feasibility from demand evidence. Do not
purchase, contact participants, construct hardware or claim a demonstration
without authorization and actual observations.

## v1.0.0 · Integrated invention laboratory

Deliver a documented single offline command from a brief to a versioned
decision dossier, plus a read-only replay command. Link the brief, draw,
alternatives, mechanism, prior-work matrix, model, input assumptions,
experiment history, uncertainty, design choices, diagram, bill of materials,
prototype plan, commercial assumptions, evidence levels and next test.
Provide readable Markdown and machine-readable outputs with stable IDs.

**Final acceptance.** Run both frozen briefs end to end. Produce at least
one newly generated, investigated candidate with a practical prototype plan
and one negative or inconclusive path. A rejected candidate can satisfy the
engineering test. Trace every quantitative conclusion to its inputs, units,
method and result. Verify replay in a clean checkout and test missing evidence,
corrupt references, unavailable optional services and interrupted execution.
Do not replace missing evidence with synthetic findings. Record remaining
human decisions and independent tests needed. A software milestone alone
establishes no worldwide novelty, physical efficacy or commercial viability.
