# Protocol for the first drafts of Figures 05 to 07

Use six measured sweeps, 14 powers from 9.125 W in 1.835 W steps, and all 364
three-power starts per condition. Fix all 11 additional queries before scoring.
Report both all starts and the subset that missed the minimum initially.
B90 is the first additional budget with at least 90% exact hits. Break ties
toward lower power. Use the same starts across policies, including initial hits.

## Settings fixed before the first batch

- J is mean plus lambda times sample SD in nm. Use lambda = 1. Recompute
  scores and leave-one-scan-out standard errors for each alternative lambda.
- Rule C uses the full grid, a Matern 5/2 kernel with length 2 grid steps,
  observed-only standardization, jackknife errors and diagonal jitter 1e-6.
  GP-Mean, GP-LCB (kappa 2), EI and two-step EI share this fit.
- EI uses zero margin. For two-step EI, use seven-point Gauss-Hermite
  quadrature and condition on one hypothetical latent score. Keep the current
  normalization fixed within this calculation. Do not look up future errors.
  Refit after each real query. Only execute the first decision.
- The two baselines are descending power and adaptive bisection. Bisect
  the larger open gap beside the current best, falling back to the largest
  open gap anywhere. Round the midpoint away from the current best.
- Before query 4 only, linearly interpolate one midpoint per grid step
  within the three starts. Freeze these values and locations. Assign each
  virtual observation 25% of the precision of the least precise starting
  measurement (variance = largest initial squared SE / 0.25). Use real
  observations alone for normalization, recommendations, hits and cost.
- Example path for Figure 06: 10.960, 12.795, 14.630 W at 40 kHz and 125 um.
- Vary one GP-LCB setting at a time: kappa 0/1/2/4, length 1/2/4 steps,
  virtual precision fraction 0/0.10/0.25/0.50, lambda 0/0.5/1/2.
  The reference has no virtual observations. Evaluate both simple baselines
  for each lambda since the target itself may change.

These are exploratory comparisons on a single plate. The starts share fields.

## Reproduce the drafts

Run these commands from the repository root with the project environment active.
Rebuild the Stage 01 score table first if the raw inputs change.

```bash
python work/xinhai-liu/04_algorithms/run_batch.py
python work/xinhai-liu/04_algorithms/summarize.py
python work/xinhai-liu/04_algorithms/test_batch.py -v
python work/xinhai-liu/04_algorithms/plot_drafts.py
```

The batch writes 23 configurations per condition, including the six main methods
and the control runs for alternative score weights. Full paths, timings and example
candidate predictions stay in the ignored `out/experiments/` directory. Timings
cover a full 11-query path on this computer and can vary across runs.
The summary checks every query order and prefix gap against the scan data.
It exports compact tables in the three figure folders. Charts use the full
364 starts. The CSV rows marked `initial_miss` retain the 286 starts that
missed the minimum initially, selected only after replay.

## First results

- [Convergence](../05_convergence/05_convergence.png) and [six individual sweeps](../05_convergence/05_by_condition.png).
  In the main case GP-LCB first crosses 90% at five additional trials
  (324 hits after four, 363 after five). EI and two-step EI also cross at five.
  The simple descending search wins four other conditions outright and ties in one.
- [Interpolation](../06_interpolation/06_interpolation.png).
  In the main case the paired counts are 51 faster, 168 tied and 145 slower.
  The mean cost increases by 0.64 trials, even though it decreases in each other condition.
- [Sensitivity](../07_sensitivity/07_sensitivity.png).
  With length four instead of two, GP-LCB saves one trial at the 90% threshold
  in five conditions. The main case stays at five. At lambda zero the target
  power changes in two conditions, so these rows evaluate a different objective.

All GP comparisons use the team's observed-error model. The two-step approximation
conditions on a latent draw with a fixed current scale. The preliminary noise-free
scan in Yi's folder uses a different fit, so the numbers need not coincide.
