# EUREKA development status

**Current engine · v0.3.0. Next milestone · v0.4.0, awaiting review and authorization.**

Read [AGENTS.md](AGENTS.md) for standing rules and [CODEX_PROMPT.md](CODEX_PROMPT.md)
for the assignment and acceptance tests. This ledger tracks observed progress.
Check the remote and local state before relying on a previous entry.

## Resume here

1. Check the review record for [PR #4](https://github.com/dauffrey/EUREKA/pull/4)
   at final head `68e6813c1418eb457ef1eeb034f8e8f42f9f4d98`. GitHub listed no
   submitted reviews at this checkpoint. Obtain and document retrospective
   review by a non-author human covering the exact derivation, adverse cases,
   pairing, error handling and legacy replay. Resolve findings and recheck
   acceptance. Preserve the original merge history.
2. Record owner authorization for v0.4.0. [PR #5](https://github.com/dauffrey/EUREKA/pull/5)
   merged only the proposed protocol. No sampling or engine work has begun.
3. Once cleared, start a focused implementation branch. Recheck the baseline
   and evaluate [exact feasibility](docs/monte-carlo-proposal.md#check-exact-feasibility-first)
   before any sampling. If an exact solution fits the budget, report it for
   an owner decision. If sampling is justified, freeze the protocol and
   fixtures before the first draw.

## Milestone register

| Version | State | Evidence or next acceptance target |
| --- | --- | --- |
| v0.1.0 | Available | [Generator](eureka.py) and [draw tests](test_eureka.py) |
| v0.2.0 | Merged | [PR #2](https://github.com/dauffrey/EUREKA/pull/2) · [exact queue and reproduction](docs/queue.md) |
| v0.3.0 | Merged, review record outstanding | [PR #4](https://github.com/dauffrey/EUREKA/pull/4) · [ranking evidence](docs/ranking.md) |
| v0.4.0 | Protocol only | [Exact feasibility and conditional Monte Carlo](docs/monte-carlo-proposal.md) |
| v0.5.0 | Planned | Distinct testable mechanisms for two frozen briefs |
| v0.6.0 | Planned | Source-linked comparisons with coverage gaps |
| v0.7.0 | Planned | Checked model with units, adverse cases and measurement plan |
| v0.8.0 | Planned | Bounded search, exact small optimum and held-out evaluation |
| v0.9.0 | Planned | Dimensioned prototype plan and traceable CAD estimates |
| v1.0.0 | Planned | Reproducible dossiers, rejection path and clean replay |

## Verified baseline · main at 2f94d42

Tested the engine at [the protocol merge](https://github.com/dauffrey/EUREKA/commit/2f94d4270b96522c34d7b3a1527525888da612ea).
The [regression commands](CODEX_PROMPT.md#regression-contract-for-every-milestone)
ran in a clean local checkout on CPython 3.12.14. All 32 tests passed.
The suite also passed on CPython 3.13.5. Python 3.10 was not tested in this
check. This was an agent self-check.

| Check | Observed result |
| --- | --- |
| Seed 42 preview | Paper folding, acoustics, accessibility design and No electricity |
| Exact queue | Supported at 1.5 minutes saved per job. Replay matched. |
| Ranking | Seven exact rows, support on [0, 1/6]. Replay matched. |
| Scientific payloads | Both result digests matched the records in [the ranking protocol](docs/ranking.md#l4-computational-reproduction). |

These are synthetic model results. No real-world benefit, independent
replication or v0.4.0 simulation result is recorded here.

## Updating the ledger

At each handoff, update the register and replace the resume steps with the
first unresolved actions. Append a checkpoint below using the fields in
this table. Preserve prior evidence and link corrections. Use the latest
tested code revision when the final commit only updates the ledger.
After a merge, reconcile the PR and approval history on the next authorized
update. Keep private artifacts outside this file.

| Field | Required entry |
| --- | --- |
| Scope | Milestone, authorization, branch, tested revision and PR link when available |
| State | Planned, in progress, blocked, awaiting review, merged or verified complete |
| Change | Delivered behavior, schema impact, migration and rollback |
| Verification | Commands, runtime, tests passed/failed/skipped, reference comparisons and resource use |
| Science | Claim, range, effect, uncertainty, decision, limitations and linked evidence by level |
| Review | Final revision, non-author human approval record, findings and resolutions or outstanding gaps |
| Continuation | Exact next action, dependencies, responsible party and stopping condition |
