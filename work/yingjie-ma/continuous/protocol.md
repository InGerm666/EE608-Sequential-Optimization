# From three trials to a continuous power recommendation

This is an exploratory replay of six power sweeps on the same plate, after earlier work exposed the data. The settings below stay fixed across conditions. All scores are in nm, with lower values preferred. The score is the mean plus sample standard deviation of valid 5–10 µm band readings for one area.

## Search

Use each of the 364 triples of distinct powers per sweep. Three observations count as three trials. At each prefix fit a Matérn 5/2 Gaussian process with mean equal to the current sample mean, scale equal to the population standard deviation, length 3.670 W, and diagonal jitter 0.000001. The query minimizes the mean minus twice the model standard deviation over available untested powers. Ties within 1e-12 standardized units go to the lower power. Stop the first time that minimum reaches the best measured score or the available grid is exhausted.

For each path also replay fixed budgets from 3 through 14, ignoring the stop signal in that separate comparison. Compute exact hits, 5% near hits and first-hit times **after** the search. Report all starts and the subset initially missing the exact minimum. Find the first total budget reaching 90% in every sweep. This retrospective budget is specific to the benchmark. It does not trigger a stop.

## Continuous recommendation

Freeze the trial history at the observable stop. Minimize the fitted mean over the full 9.125–32.980 W interval. Also fit only the best measured point and its nearest measured neighbors on either side, when present, and minimize that local mean within those neighbors. Mark boundary solutions, extrapolation beyond the observed range and absence of a bracket. Do not fabricate labels or force an interior minimum. Repeat the full-history fit at lengths 1.835 W and 7.340 W on the example history only. A measured recommendation remains available independently of an untested proposal.

## Held-out midpoint check

Use two interleaved masks per sweep. Include both endpoints, then expose either the six even or six odd interior indices. Each split has eight available powers and six reserved interior powers. Use exactly the same physical GP length and stop rule on the eight available powers for all 56 possible triple starts. Fit at that stop and freeze the continuous recommendation. Charge one extra trial to check the reserved power closest to the continuous recommendation. Compare against spending that same trial on the reserved power closest to the best observed power. Break exact ties by lower power, and retain the incumbent if the check fails to improve its score. Also test the estimated scores of all six reserved powers after decisions are fixed. A separate all-eight fit makes each midpoint a pure interpolation test. Keep the 12 unique all-eight fits separate from the 672 adaptive replays.

Reported fractions enumerate overlapping scenarios. They do not measure the probability of success on a new part. No held-out midpoint verifies a distinct, unmeasured power. Synthetic curves are counterexamples to uniqueness, never training labels for the replay.

## Sensitivity to the split

The two alternating masks gave perfect post-check grid hits, which prompted this follow-up. Retain both endpoints but try every choice of six out of twelve interior powers. This yields 924 available grids and 56 starts on each, including the alternating masks. Stop and choose a validation location without access to reserved labels. Compare the nearest reserved setting to the predicted minimum against the nearest reserved neighbor of the incumbent, breaking ties either way, and against direct GP-mean and LCB selection on the reserved grid. Every arm pays for one extra observation. Check the full-grid hit rate both overall and when the optimum was reserved. Report outcomes with candidate-to-check distance ≤0.1 W separately. These overlapping replays are sensitivity analyses on the same six fixed curves.

## Follow-ups after seeing the 924-mask comparison

The nearest-neighbor rule outperformed projection of the GP minimum on the broader split. As an extra check, spend exactly two queries instead of one. For each anchor take the closest reserved power on each side, using the nearest remaining reserved setting if one side is empty. Include an exhaustive check of the six reserved positions as an upper reference. Compare the cost explicitly. This test concerns recovery of the measured grid optimum only.

For the original starting triple also evaluate the unmeasured proposal under two hypothetical responses consistent with every measured score. The extra synthetic knot illustrates non-identifiability. The choice of its location and depth is illustrative.

## Three-point refinement

As a follow-up, restrict the 924-mask analysis to histories where one observed power lies on each side of the incumbent. Fit three points only and minimize over that measured bracket. On exactly the same histories compare projections from the three-point fit, the full fit and the best measured power. Each projection uses the same reserved set and lower-power tie rule. Report the subset with at least one reserved power strictly inside the bracket separately. State how often bracketing fails. Three-point fitting never borrows a hidden neighbor.

## Same-interval controls

The initial three-point comparison favored a local fit on the subset with neighbors. To test whether the bracket itself explains this difference, restrict every method to reserved powers strictly inside the same observed bracket. Compare a three-point GP, the all-observation GP restricted to that interval, the best measured power with both tie rules, and an interpolating convex quadratic through the three observations. These are additional exploratory controls. The middle measured score is strictly below both endpoint scores, so the two secant slopes give a positive quadratic coefficient. The vertex solves a one-variable constrained quadratic program.
