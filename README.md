# How many laser polishing trials are enough?

**EE 608 · Applied Modeling and Optimization**

Yi Lu · Yingjie Ma · Xinhai Liu

[Study design](docs/project.md) · [Data](data/README.md) · [Team workflow](CONTRIBUTING.md) · [Deliverables](final/README.md) · [中文版](README.zh-CN.md)

Three tests at increasing laser powers have produced progressively smoother surfaces. Should the next test use the adjacent power setting, or jump farther to check where the trend changes?

We study that decision using 84 measured areas on one AISI 410 stainless steel plate. Each of six operating conditions has 14 power settings. A search starts with three measured scores and can request one more at a time. We will compare how often each strategy recommends the best measured setting at a given budget, and how much quality it loses when it misses.

**Status** — Study design and input checks. The search algorithms, formal comparisons and final slides are pending. Exploratory results are excluded.

## Start with a figure

![Claim a figure issue, submit the plot with code and a CSV, then check the finding for the report.](docs/figure-workflow.png)

[Copy a prompt for Codex or Claude Code](CONTRIBUTING.md#give-your-agent-one-task) · [Choose a figure](CONTRIBUTING.md#pick-a-question) · [Agent instructions](AGENTS.md)

Each pull request opens with the plot and one finding. Use the included code, CSV and rerun command to check the evidence before adding the figure to the slides.

## Run the initial checks

Use Python 3.12 from the repository root. The two input CSV files are included.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The tests check the power grid, scan coverage and the state passed between trials. The first experimental milestone is a reproducible fourth decision and a fifth decision after revealing one new measurement.

## What the team will build

| Stage | Input and output | Evidence |
|---|---|---|
| Measure | Convert scans of one queried area into one surface score | Area ID, valid scans, mean and within-area variation |
| Decide | Predict scores for untested powers and choose one | Predictions, uncertainty and acquisition scores saved before the query |
| Recommend | Choose the best observed power at the specified budget | Measured score and original area ID |
| Evaluate | Compare each frozen search history with its full 14-setting sweep | Hit rate, quality gap and budget to reach a 90% hit rate |

The [study design](docs/project.md) defines the comparisons. The [submission guide](final/README.md) maps results to the slides. Keep intermediate runs in the ignored `runs/` directory.

## Team responsibilities

Yi Lu and Xinhai Liu jointly develop and check exhaustive scoring, search policies, batch experiments and figures. Yingjie Ma integrates the results, checks the evidence behind reported claims and prepares the slide report. The contributions slide will describe the work each member actually completed.

## Data credit

Adapted from [Andre Temmler, Mendeley Data, V1 (2020)](https://doi.org/10.17632/mk4jhv3h7k.1), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [data notes](data/README.md) for changes and limitations.
