# Xinhai Liu | Sequential optimization experiments

## Measured scores

[Processed scores](01_data_processing/processed_scores.csv) contains one row per field.
Rebuild it from the [two input tables](../../data/README.md) from the repository root.

```bash
python work/xinhai-liu/01_data_processing/build_scores.py
```

The script joins the tables by `field` and converts valid `Sa_5_10_um` heights to nm.
It checks all 588 scan IDs and counts 558 valid readings across 84 areas.
For example, field 45 has six valid scans. Its mean of 39.5162 nm and sample
SD of 5.0001 nm give a score of 44.5163 nm.

- `n_readings` counts valid scans within one area. Each area costs one trial.
- `score_nm` is the mean plus the sample SD at the default weight of 1.
- `jackknife_se_nm` estimates the standard error of that score by leaving
  out one valid scan at a time. Recompute it from the scans if the weight changes.

Keep this full table with the replay evaluator. Only reveal a queried score
and its error to the search policy. Determine hits after fixing the search path.

## Check the six measured sweeps

Run `python work/xinhai-liu/01_data_processing/plot_scores.py` after building the CSV.
Each diamond marks the lowest measured score among the 14 powers in that condition.
The connecting lines only guide the eye. The main case minimum is field 50 at
21.970 W, with a score of 25.0373 nm.

![Measured scores and within-area spread for six conditions](01_data_processing/measured_response.png)

## Starting triples

All six conditions share the same 14 power settings. Choosing three distinct powers gives 364 starting triples per condition.

Run the following command from the repository root to generate the triples.

```bash
python work/xinhai-liu/05_convergence/starts.py
```

The script checks the power grids and writes one triple per row to `out/starts.csv`. Git ignores the output directory.

## Sequential replay

Run one search and check the protocol from the repository root with the project environment active.

```bash
python work/xinhai-liu/03_simulation/demo.py
python work/xinhai-liu/03_simulation/test_replay.py -v
```

[The demo](03_simulation/demo.py) starts at 10.960, 12.795 and 14.630 W for
40 kHz and 125 µm. It uses five additional trials by default. To change the run,
append options such as `--condition 60 125 --starts 9.125 20.135 32.980 --additional 11`.
Choose a budget from 0 to 11 before starting.

[The simulator](03_simulation/replay.py) gives each policy a fresh copy of the
measured history and the remaining powers in ascending order. A policy implements
`choose(seen, remaining)`. Each entry `seen[power_W]` holds the measured score and
its jackknife standard error in nm. Return one untested power in watts.

The example follows the team's GP-LCB rule. It uses a Matern 5/2 kernel with a
length scale of two grid steps, standardizes only observed scores, and adds the
squared standardized errors plus 1e-6 to the covariance diagonal. The lowest
predicted mean minus twice the model SD wins. Exact ties favor lower power.

Each run replaces two local files under `out/03_simulation/`.

- `decisions.csv` records all remaining candidates and the selection before each
  measurement. Filter by `trial` to compare the GP predictions and LCB values.
- `trace.csv` reports the recommendation, hit and relative gap at each budget
  after replay. The initial row summarizes all three starting measurements.
  A hit means the best measured score so far equals the full sweep minimum.
  The simulator runs until the specified budget even if it reaches that minimum early.

In the default run, trial 4 selects 20.135 W. The full trace first reaches
21.970 W on trial 8. This example checks a single trajectory. Method comparisons
require paired runs from all starting triples.

## Draft results

[Experiment settings, checks and reproduction commands](04_algorithms/README.md)

| Draft | Data |
|---|---|
| [05 Convergence](05_convergence/05_convergence.png) and [per-condition curves](05_convergence/05_by_condition.png) | [Budget table](05_convergence/05_convergence.csv) |
| [06 Interpolation](06_interpolation/06_interpolation.png) | [Paired counts](06_interpolation/06_interpolation.csv) and [example path](06_interpolation/06_example.csv) |
| [07 Sensitivity](07_sensitivity/07_sensitivity.png) | [Parameter sweep](07_sensitivity/07_sensitivity.csv) |

## Experiment plan

Before running the full comparison, check the scoring rule, GP settings, tie-breaking rule, and first selection against Yi's implementation for one shared starting triple.

1. [Convergence](05_convergence/) compares six search policies on identical starts.
2. [Interpolation](06_interpolation/) tests whether adding virtual observations before trial 4 reduces the number of trials.
3. [Sensitivity](07_sensitivity/) tests how the results change when one parameter varies.

Review each figure against the [shared checks](../../prompts/_common.md) before opening a separate pull request for it.
