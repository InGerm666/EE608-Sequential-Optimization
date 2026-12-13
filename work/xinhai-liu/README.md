# Xinhai Liu | Sequential optimization experiments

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
