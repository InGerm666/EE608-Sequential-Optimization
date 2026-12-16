# Stopping and recommendation experiment

This exploratory study reuses all six published curves. The team already saw the pilot, including the default GP results. We also inspected a simple high-to-low search before the grid comparison. The results are internal sensitivity checks. No independent specimen is available.

## What counts as success?

For each frequency and spot size, choose three distinct starting powers uniformly from 14. Evaluate all 364 combinations. A trial reveals one stored area score in nm, the mean plus sample standard deviation of its valid 5–10 µm band readings. Smaller is better. Return the tested power with the lowest observed score. Ties favor the lower power.

Run two separate experiments. One requires the exact grid minimum. The other accepts a score within 5% of the minimum. This tolerance is illustrative. Count the three starting trials in every total. We report all starts and also exclude starts that already meet the target in a separate diagnostic. The policy cannot see these groups.

## Which rules do we compare?

- Fix the budget at 3 through 14 trials. Compare high first, ascending with wraparound, adaptive subdivision, GP selection and one-time interpolation. Test GP-LCB with exploration weights 0, 0.5, 1, 1.5, 2, 3, 4 and one-step expected improvement at Matérn 5/2 lengths 1, 1.5, 2, 3, 4 grid steps. Include two-step EI at length 2 with 21 Gaussian quadrature nodes. Its simulated updates hold model scaling fixed. Refit after every real query.
- For GP searches, allow stopping once the total reaches a floor of 3 through 13. Stop if every untested lower bound, mean minus beta times model standard deviation, reaches the best measured score divided by one plus the tolerance. Sweep beta from 0 to 6 by 0.5. Stop at 14 regardless. Beta controls stopping independently of exploration. This is an empirical rule with no assumed coverage.
- For the interpolation comparison, keep length 2, exploration 2 and virtual variance 0.25. Insert half-grid values once inside the starting range and freeze them. Only real readings set the center, scale and recommendation.
- For simple search, test patience of 1 to 11 successive queries without a new best, subject to the same floors. Also test high first until all powers from k grid steps below the best measured power through the maximum have been observed, for k from 1 to 11. A missing lower neighbor beyond the grid leads to a full sweep.

## How do we select a rule?

Within each family and tolerance, hold out one entire condition. On the other five minimize the total number of trials across all starts, subject to at least 90% success in each training condition. Break ties by highest minimum hit count, then highest total hit count, then a stable rule identifier. A 14-trial search is always available. Evaluate once on the omitted condition and rotate through all six. Report failures. A fit on all six is descriptive only. Compare a default GP with and without an adaptive stop to separate selection from stopping.

## What happens with measurement error?

Freeze the selected rules. Perturb each field score with independent Gaussian errors of 0, 0.25, 0.5, 1 or 2 nm. Pair the draws across policies. Use 100 replicates per start for nonzero noise and one deterministic pass for zero. Evaluate the recommended power against the unperturbed table. Separate visiting the optimum from returning it. Charge both tests when remeasuring the two leading candidates, then rank those two by their two-reading means. Compare six distinct trials plus two repeats to eight distinct trials using default GP-LCB. These errors are hypothetical, not calibrated to manufacturing repeatability.

## Follow-up after inspecting errors

Two checks below are exploratory additions. The original grid and held-out comparisons above stay intact.

1. The three highest powers on the main curve exposed a severe endpoint error. Repeat the descending two-neighbor check with a floor of four total trials. Call it the guarded rule. A fourth trial alone cannot certify an arbitrary response curve.
2. After the initial noise stress test, freeze that screen and test selective repeats at assumed noise SDs of 0.5, 1 and 2 nm. If the observed runner-up is within h times the assumed noise SD of the leader, repeat each of the top K candidates r more times. Rank the K by the mean including the first observation. Sweep K = 2, 3, 4 and h = 0.5, 1, 1.5, 2, 2.5, 3, 4, infinity, with 1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 24, 32, 48 additional readings each. Include no repeats. The simulated costs charge one full trial per extra reading. Use independent random streams for tuning and assessment. Tune on five conditions at two prespecified training thresholds (90% and 95%) for exact hits. Select minimum aggregate cost, breaking ties by worst rate, aggregate hits, and rule ID. If no rule passes, return the best worst rate and flag infeasibility. Evaluate against 90% on the omitted condition. These folds test repeat allocation conditional on an already explored search rule. They do not validate the guard on fresh parts.

## Exploratory sequential confirmation

The batch retest analysis showed that many repeated measurements can be expensive. Freeze the same four-trial-minimum high-first screen. Consider only its top two measured powers. For n readings of each, including their first, stop when their absolute mean gap reaches c times the assumed noise SD times sqrt(2/n), or when n reaches the cap. Otherwise remeasure both once. Compare c = 0.5 to 3 in increments of 0.25 and caps of 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64 and 96, plus no repeats. Charge two trials per additional round. Select and assess like the batch retest study, with new random streams. Training thresholds and the 5% tolerance are research choices. Repeated looks and screening invalidate a nominal confidence interpretation of c. This method can never recover an optimum missing from its shortlist.

## Shortlist sensitivity at 2 nm

The two-candidate simulation exposed a ceiling below 90% for one condition. As a separate post hoc diagnostic, repeat the sequential test with K = 2, 3 or 4 on the same simulated observations. Remeasure all K candidates whenever the two lowest running averages are too close. The leader may change each round. At the cap take the lowest average. Use c in {1, 1.5, 1.75, 2, 2.25, 2.5, 3}, caps in {4, 8, 16, 24, 32, 48, 64, 96}, and the earlier two training thresholds. Use fresh noise for both selection and assessment. This sensitivity test emphasizes cost and shortlist failures, with no claim that hundreds of repeats are practical.
