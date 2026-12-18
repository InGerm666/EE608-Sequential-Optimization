# Yingjie Ma · Report and feasibility analysis

**[Team report](../../final/slides/EE608_final_presentation.pdf)** · [Reproduction instructions](report/README.md) · [Verified results](report/facts.json)

The report evaluates six policies over the full power grid. The example below illustrates a separate search restricted to the starting interval. The early [slide outline](REPORT_PLAN.md) records the original plan.

## Local power search

[Model and feasibility analysis](LOCAL_BO.md) · [Figure 04](results/04_update.png) · [Figure 04 data](results/04_update.csv)

Run `python work/yingjie-ma/plot_update.py` to recreate Figure 04 in `out/slides/`. This example searches all 14 powers. The local example below uses a different starting triple.

The `stopping/`, `continuous/` and `smoothing/` directories contain exploratory studies. The separate `search.py` heuristic compares power and frequency at a fixed spot size. Its scores do not enter the six-policy comparison. For the separate 42-setting study, run the scripts under `smoothing/` in order, starting with `joint_budget.py`, followed by `joint_compare.py` and `eight_trials.py`.

[Trial history](results/trace.csv) · [Hit rates](results/hits.csv)

At 40 kHz with a 125 µm spot, the best recorded power was **21.970 W**. The example reached it on trial 4. After trial 5 the fitted curve predicted **21.265 W**, which has no measurement in this dataset.

![Three successive fits and the fraction of searches that measured the best power](results/local_bo.png)

## What the team can report

Each search stayed between the lowest and highest of its three initial powers. Of 364 starts, 78 already included the best power. Among the remaining 286, the interval excluded it in 55 cases.

| By trial 7, including the three initial trials | Measured 21.970 W |
|---|---:|
| Starts that could reach the best power | 228 of 231 (98.7%) |
| All starts that initially missed it | 228 of 286 (79.7%) |

Use the same starting sets and trial counts when comparing methods. A hit means the experiment sampled the best recorded power. The continuous prediction still needs a physical test.

## Reproduce from the repository root

```bash
python -m pip install -r requirements.txt
python work/yingjie-ma/local_bo.py
python work/yingjie-ma/check_feasibility.py
python work/yingjie-ma/plot_local_bo.py
```

[Core model](local_core.py) scores the scans, fits the model and selects the next test. [Replay](local_bo.py) reads the two project CSVs. [Feasibility checks](check_feasibility.py) verify each search and the convexity counterexample. [Plotting](plot_local_bo.py) reads only the generated tables.

The committed figure and small tables live in [results](results/). Reruns write to `work/yingjie-ma/out/local_bo/`.
