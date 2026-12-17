# Sequential Optimization of Laser Polishing Parameters under Experimental Budget Constraints

Open **[the 20-page report](../../../final/slides/Yingjie_Ma-Project.pdf)**. The PDF bookmarks follow the EE 608 grading sections.

## Main result

The six reference policies start with three measured powers. Five reach the pooled 90% target in eight total trials. GP-LCB finds the best recorded power in 2,151 of 2,184 starts (98.49%). It is the only reference policy above 90% in each of the six sweeps at that budget.

These are retrospective replays of overlapping starts on one steel plate. The optimum is defined over 14 recorded powers per condition. The four-step length scale reached the pooled target in seven trials in a sensitivity analysis on the same plate. The predicted minimum at 21.265 W comes from a separate fit and needs an experiment.

## Reading the results

All budgets in the report include three initial trials. In the replay files, `first_hit_extra` counts only additional trials. The column `gap_5_pct` gives the relative score gap at eight total trials. The two-step length scale is 3.670 W.

For the 40 kHz, 125 µm sweep, GP-LCB hit the optimum in 363 of 364 starts. Excluding the 78 initial hits leaves 285 recoveries in 286 starts (99.65%, rounded to 100% in the preliminary comparison). For the three low starting powers, the mean score is 54.28 nm and the fitted mean at 32.980 W is 54.27 nm.

## Report structure

| Pages | Section | Evidence |
|---|---|---|
| 1–2 | Title and contributions | Team members and repository |
| 3–4 | Problem and model | Surface score, power recommendation, budget constraint |
| 5–9 | Proposed solution | Feasibility, GP regression, acquisition criteria, five sequential updates |
| 10–14 | Validation | Six sweeps, hidden-score checks, pooled and per-sweep results, sensitivity |
| 15–17 | Key insights | High-power search, exploration, restricted search intervals |
| 18–19 | Major conclusions | Stopping decisions, missed optima, measurement uncertainty |
| 20 | Future work | Paired tests at a predicted power and a recorded optimum |

## Build the PDF

From the repository root run `python3 final/slides/build.py`. The preview appears in this folder. The build uses Tectonic, system fonts Arial and Georgia, the bundled Lete Sans Math font and the vector figures in `figs/`. Use `--offline` with an existing Tectonic cache.

The [review guide](../../../final/slides/README.md) covers the shared LaTeX files for pages 10 and 12. The other pages are in the main source. The LaTeX build creates the section bookmarks. Yingjie can refresh the submission copy with `python3 final/slides/build.py --publish`.

## Reproduce the analysis

Use Python 3.12 from the repository root. The analysis runs with NumPy. Rendering the plots also requires Matplotlib and Arial. The batch script creates the trial sequences. The local search comparison uses the existing `work/xinhai-liu/08_local_global/08_local_global.csv` produced by the adjacent script.

```sh
python -m pip install -r requirements.txt
python work/xinhai-liu/04_algorithms/run_batch.py
python work/xinhai-liu/03_simulation/test_replay.py
python work/xinhai-liu/04_algorithms/test_batch.py
python work/yingjie-ma/report/facts.py
python work/yingjie-ma/report/figs.py
```

- [facts.py](facts.py) reads both data tables and the team results. It writes [facts.json](facts.json). The additional checks cover 144,144 decisions, the adaptive stopping rule, the effect of setting score errors to zero, and conditioning of the GP linear systems.
- [figs.py](figs.py) draws the vector plots and verifies the five-point prediction on a 0.001 W mesh. [local_core.py](../local_core.py) supplies the GP fit used to draw the curves.
- [Yingjie_Ma-Project.tex](Yingjie_Ma-Project.tex) contains the text, equations and tables. Recheck those values against the fact sheet whenever the data or policies change.

Data from A. Temmler (2020), [Mendeley Data V1](https://doi.org/10.17632/mk4jhv3h7k.1), CC BY 4.0. Lete Sans Math is distributed under the [SIL Open Font License](fonts/OFL.txt).
