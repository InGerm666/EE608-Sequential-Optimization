# How many trials find the valley, and where is its bottom?

> **Exploratory model.** This study uses a small diagonal regularizer alone. The [final benchmark](../../../final/slides/EE608_final_presentation.pdf) also uses the jackknife error of each score, which changes the trial sequence. Paths under `../out/` refer to files generated locally by the command below.

EE 608 · Exploratory analysis · Yingjie Ma

**The original three-power opening first reaches the grid minimum at trial 7. Search on the 14 existing powers stops after trial 9. Those nine measurements suggest testing the interval between 20.135 W and 21.970 W.** The best observed power remains 21.970 W. Its registered score is 25.037 nm. No physical experiment has measured our continuous proposal.

Run from the repository root with Python 3.12 and the existing [project dependencies](../../../requirements.txt).

```bash
.venv/bin/python -B work/yingjie-ma/continuous/run.py
```

The runner uses [the earlier GP model](../stopping/model.py), reads only the two project data CSVs for measurements and writes to the local output folder (`../out/continuous/`). The [protocol](protocol.md) separates the original comparisons from follow-up analyses. Check the manifest (`../out/continuous/run.json`) and verification log (`../out/continuous/checks.txt`) after running.

## 1. Find the best measured setting

Start with 10.960, 12.795 and 14.630 W at 40 kHz, 125 µm. At each step, select the available unmeasured power with the lowest GP mean minus twice the model standard deviation. Stop when this lower bound reaches the current best score or the available grid is exhausted.

| Total trials | Newly measured power | Current best power | Lowest remaining grid bound | Next decision |
|---:|---:|---:|---:|---|
| 3 | 14.630 W | 14.630 W | 16.51 nm | Test 32.980 W |
| 4 | 32.980 W | 14.630 W | 7.13 nm | Test 20.135 W |
| 5 | 20.135 W | 20.135 W | −9.17 nm | Test 23.805 W |
| 6 | 23.805 W | 20.135 W | 6.07 nm | Test 21.970 W |
| 7 | 21.970 W | 21.970 W | 10.03 nm | Test 18.300 W |
| 8 | 18.300 W | 21.970 W | 13.67 nm | Test 27.475 W |
| 9 | 27.475 W | 21.970 W | 39.92 nm | End the grid search |

Only an evaluator with access to the entire table can identify the first hit. The adaptive rule averaged 8.34 total trials across 2,184 starts. It returned the exact best measured power in 2,015 cases (92.26%), falling to 53.85% at 40 kHz and 200 µm.

Fixed budget comparison (`../out/continuous/trial_budget.png`)

For a separate fixed-budget search, the first total budget with at least 90% exact grid hits in each of the six conditions was 10. At nine trials, the weakest condition had 313/364 hits. At ten, it had 336/364. At 5% relative tolerance, the required budget dropped to eight. These are retrospective values for the default GP-LCB policy, with all 364 starts in each condition. They include the three starting trials. All six sweeps come from one steel plate.

Decisions (`../out/continuous/classic_search.csv`) · Budget curves (`../out/continuous/budgets.csv`) · All starts and initial misses (`../out/continuous/search_summary.csv`)

## 2. Optimize the fitted mean over continuous power

The global and local GP fits (`../out/continuous/continuous_fit.png`)

The fit uses the measurements available at the observable stop. It receives no interpolated labels. The global fit minimizes the estimated score over 9.125 to 32.980 W. A local alternative fits only the nearest lower power, the current best and the nearest higher power. Only 1,654 of the 2,184 histories have both neighbors.

| Measured inputs | Predicted minimizer | Predicted score | Model SD |
|---|---:|---:|---:|
| All nine measured powers | 20.916 W | 22.67 nm | 2.15 nm |
| 20.135, 21.970 and 23.805 W | 21.358 W | 24.48 nm | 0.21 nm |

Length scales of one, two and four power steps move the nine-point recommendation from 20.859 through 20.916 to 20.937 W. Restricting the training data changes the prediction more in this example. A small model SD does not establish physical accuracy.

The domain matters. At trial 9 the lowest remaining grid bound is 39.92 nm. On a fine continuous mesh, a lower bound of 18.30 nm occurs near 21.001 W, below the measured best of 25.04 nm. Extending the same exploration rule would therefore call for another measurement. The mean-minimizing candidate and the exploration query answer different questions.

All recommendations (`../out/continuous/frozen_recommendations.csv`) · Length sensitivity (`../out/continuous/classic_continuous.csv`) · Mean and exploration (`../out/continuous/domain_change.csv`)

## 3. What can we prove?

Write the fitted score in nm as m(p) = c + Σ αᵢ k(p,pᵢ). For Matérn 5/2, let u = √5 |p−pᵢ|/ℓ. Then the second derivative of the kernel with respect to p is −5(1+u−u²) exp(−u)/(3ℓ²). Its magnitude is at most 5/(3ℓ²). Hence |m″| ≤ M = 5 Σ |αᵢ|/(3ℓ²).

On each mesh interval of width h the error of linear interpolation is at most Mh²/8. Since the linear interpolant attains its minimum at an endpoint, the true minimum of the fitted mean is between the smallest mesh value minus Mh²/8 and the value at the refined candidate. This bound applies even with multiple local minima. We cover the full range with h = 1.835/2048 W. In the example the resulting interval, rounded outwards, is **[22.665414, 22.665426] nm**. The bound concerns the model objective. It excludes floating-point rounding, model error, location error and measurement noise. A finer scan and derivative checks agree. See the numerical certificate (`../out/continuous/classic_certificate.csv`).

Counterexample with identical measured values (`../out/continuous/identifiability.png`)

Both hypothetical responses pass through all 14 measured powers. Curve A uses monotone quintic segments, and curve B adds a hypothetical knot at 21.100 W with score 21.000 nm. Each segment blends its endpoint values with s(t) = 6t⁵ − 15t⁴ + 10t³. Its derivative 30t²(1−t)² is nonnegative. The first two derivatives vanish at both ends. The curves are twice continuously differentiable and their minima occur at their respective lowest knots. At 20.916 W one curve yields 25.54 nm and the other 21.25 nm. They even disagree about whether the candidate improves on 21.970 W. Synthetic scores (`../out/continuous/counterexample_at_proposal.csv`)

## 4. Does the proposal point toward a better measurement?

Matched-cost checks (`../out/continuous/heldout_comparison.png`)

The two alternating holdouts gave 672 of 672 exact grid hits after one confirmation, including 392 starts that already succeeded. We expanded to all 924 choices of six interior powers plus the two endpoints. Each of the six conditions has 56 triple starts per mask. The 310,464 overlapping replays reuse the same 84 recorded areas. The search has access only to eight powers, and stops after 6.19 tests on average. Each follow-up uses the reserved grid. We retain the best power measured so far.

| Anchor for the checks | One extra test | Two extra tests |
|---|---:|---:|
| All-observation fitted minimum | 86.36% | 93.11% |
| Best measured power, lower tie break | 88.16% | 95.62% |

On average the first reserved test lay 2.08 W from the continuous proposal. These percentages measure recovery of the grid minimum. The unrestricted continuous method did not outperform the simpler neighbor check. One-check results (`../out/continuous/mask_summary.csv`) · Two-check results (`../out/continuous/figure_checks.csv`)

Local refinement (`../out/continuous/local_comparison.png`)

A separate diagnostic restricts every method to exactly the same observed bracket. Of 310,464 histories, 176,702 have a measured neighbor on both sides of the incumbent, and 139,173 also have at least one reserved power inside. For 47,147 of these histories, the true grid minimum was among those reserved interior powers. This last condition can only be checked after the search. Only the 40 kHz sweeps at 125 and 140 µm contribute.

One extra test recovered that hidden optimum in 37,740/47,147 cases (80.05%) for the local GP, 72.24% for the convex quadratic vertex, and 71.15% for the full-history GP restricted to the same bracket. The local GP did not win either condition individually. The relative ranking changes across conditions. The quadratic has lower mean distance to the tested candidate, and the highest rate within 5% on this diagnostic. Same-interval results (`../out/continuous/same_interval.csv`) · Per condition (`../out/continuous/same_interval_conditions.csv`)

## 5. What would establish a physical result?

For the fixed steel condition, measure the proposed candidate on new areas, repeat the incumbent on matched areas, and test both sides of the candidate. Randomize measurement order and estimate variability from independent processing trials. Predefine the tolerable score difference and required precision. These checks test improvement and local shape. Repeating a scan within one processed area cannot establish process repeatability.

For a global tolerance claim, one sufficient assumption is an independently justified bound B on the magnitude of the true response's second derivative throughout the feasible interval. Cover both endpoints and establish simultaneous score error bounds eᵢ. In each interval of width hᵢ a physical lower bound is min(yᵢ−eᵢ,yᵢ₊₁−eᵢ₊₁) − B hᵢ²/8. For a positive score, certify relative tolerance ε only when the confirmed candidate's upper bound is at most (1+ε) times the lowest interval bound. Otherwise refine the intervals with the smallest bounds. No such physical B or simultaneous measurement bounds are supplied here. The GP curvature calculation cannot replace them.
