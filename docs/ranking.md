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
