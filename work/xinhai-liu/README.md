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

## Experiment plan

Before running the full comparison, check the scoring rule, GP settings, tie-breaking rule, and first selection against Yi's implementation for one shared starting triple.

1. [Convergence](05_convergence/) compares six search policies on identical starts.
2. [Interpolation](06_interpolation/) tests whether adding virtual observations before trial 4 reduces the number of trials.
3. [Sensitivity](07_sensitivity/) tests how the results change when one parameter varies.

Review each figure against the [shared checks](../../prompts/_common.md) before opening a separate pull request for it.
