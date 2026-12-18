# Sequential Optimization of Laser Polishing Parameters under Experimental Budget Constraints

EE 608 · Applied Modeling and Optimization · Stevens Institute of Technology
<br>Yi Lu · Yingjie Ma · Xinhai Liu

**[Read the 20-slide deck](final/slides/EE608_final_presentation.pdf)** · [Editable PowerPoint](final/slides/EE608_final_presentation.pptx) · [Results table](work/xinhai-liu/09_performance/09_performance.csv) · [Reproduce the analysis](work/yingjie-ma/report/README.md)

Each laser polishing trial requires processing and scanning a fresh area. We studied how to choose the next power after three initial measurements and how many trials it takes to find the best recorded power. We replayed six policies on all 364 starting triples in each of six operating conditions.

## Main result

**Eight total trials** was the smallest budget at which any of the six reference policies reached a pooled hit rate of 90%. Five policies tied at that budget. GP-LCB recovered the recorded optimum in **2,151 of 2,184 starts (98.49%)**. In a secondary comparison, it was the only reference policy to reach 90% in each condition.

| Policy | Hits by trial 7 | Hits by trial 8 | Minimum total trials for 90% pooled |
|---|---:|---:|---:|
| GP-LCB | 1,948 | 2,151 | 8 |
| Expected improvement | 1,807 | 2,033 | 8 |
| Descending power | 1,918 | 2,023 | 8 |
| Bisection | 1,825 | 2,021 | 8 |
| Two-step expected improvement | 1,816 | 1,997 | 8 |
| GP-Mean | 1,691 | 1,909 | 9 |

A hit means the search measured the best of 14 recorded powers for its condition. Of 2,184 starts, 468 already contained that optimum. GP-LCB recovered 1,683 of the remaining 1,716 by trial eight. A longer length scale reached 90% pooled in seven trials during sensitivity analysis on the same plate. That result needs independent validation.

## A sequence of five decisions

At 40 kHz and a spot diameter of 125 µm, the initial powers were 10.960, 12.795 and 14.630 W. At every step, GP-LCB tested the unmeasured power with the lowest predicted mean minus two model standard deviations. The final recommendation was the tested power with the lowest measured score.

[![Five successive model updates showing the choice of 20.135 W at trial four and recovery of 21.970 W at trial eight](final/slides/trial-updates.png)](final/slides/EE608_final_presentation.pdf)

The score adds the mean and sample standard deviation of the 5–10 µm band roughness readings in each polished area. All six sweeps share one steel plate. The replays reuse those measurements. The model prediction at 21.265 W on page 20 comes from a separate five-point study and has no experimental measurement.

## Code and evidence

| Question | Source |
|---|---|
| How were the fields scored? | [Data and units](data/README.md) · [84 measured scores](work/xinhai-liu/01_data_processing/processed_scores.csv) |
| How do initial measurements affect the next choice? | [Yi Lu's starting designs](work/yi-lu/fig02_starts.py) · [Acquisition criteria](work/yi-lu/fig03_selection.py) |
| How were the six policies compared? | [Replay](work/xinhai-liu/03_simulation/replay.py) · [Policies](work/xinhai-liu/04_algorithms/policies.py) · [Batch experiments](work/xinhai-liu/04_algorithms/run_batch.py) |
| When is the optimum reachable? | [Local and global results](work/xinhai-liu/08_local_global/08_local_global.csv) · [Feasibility](work/yingjie-ma/check_feasibility.py) |
| How were the results verified? | [Checks and calculations](work/yingjie-ma/report/facts.py) · [Numerical results](work/yingjie-ma/report/facts.json) · [Deck source](work/yingjie-ma/deck/README.md) |

The [original proposal](docs/project.md) documents the planning stage. The [prompt](docs/prompt.md) we gave to AI tools for every figure is recorded as well. The [report guide](final/README.md) maps the final analysis to the slide sections.

## Data attribution

Adapted from Andre Temmler (2020), [Mendeley Data V1](https://doi.org/10.17632/mk4jhv3h7k.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected six complete power sweeps, removed duplicate records and converted the workbook to two CSV files.

## License

The code is released under the [MIT License](LICENSE). The data keep the CC BY 4.0 terms of the original data set.
