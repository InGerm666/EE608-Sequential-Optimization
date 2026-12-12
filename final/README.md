# Submission guide

[Home](../README.md) · [Study design](../docs/project.md) · [中文版](README.zh-CN.md)

**Planned outputs.** This directory is reserved for reviewed work. Exploratory figures and trial runs stay in the ignored `runs/<run_id>/` directory.

## Files and review

Yi Lu and Xinhai Liu jointly implement and verify the experiments, tables and figures. Yingjie Ma checks the reported claims against the evidence, integrates the results and prepares the slide report.

- [figures/](figures/) — Selected English figures in PNG and editable SVG, using the same base name.
- [tables/](tables/) — Reviewed CSV files and a verification record. Record which code revision and run produced each figure.
- [slides/](slides/) — Editable English slide source and the submitted PDF.

## Figure plan

| Prefix | Question | Show |
|---|---|---|
| `01_response` | Where does high power stop helping? | Six measured sweeps on common axes with area variation and measured minima. Keep full labels outside the policy |
| `02_starts` | How do starting powers affect predictions? | Low, spread and high starts, three observed scores, predicted means, uncertainty and proposed next power |
| `03_selection` | Why test this power? | All remaining candidates, criterion values, ranking and direction of optimization |
| `04_update` | What changes after one query? | A before-and-after prediction, the new measurement, next query and current recommendation |
| `05_convergence` | How many trials does each policy need? | Hit rate and quality gap by budget for matched starts. Mark total and additional trials |
| `06_interpolation` | Does one-time interpolation help? | Frozen virtual values, changes in decisions, and paired counts of faster, tied and slower searches |
| `07_sensitivity` | Which conclusions depend on the settings? | Exploration weight, kernel length scale or interpolation weight and performance across conditions |

## Evidence for the slides

| Target in `tables/` | Required content for reproduction |
|---|---|
| `recommendations.csv` | Condition, method, start, budget, measured power, area ID, valid scan count, mean, sample deviation, score and gap |
| `decisions.csv` | Visible history, round, each candidate's predictions and acquisition score, selection flag and revealed result for the selected row only |
| `convergence.csv` | Condition, configuration, starting subset, denominator, additional and total trials, hit rate and mean relative gap |
| `comparison.csv` | Average additional trials, 90% budget, paired comparisons and runtime |
| `verification.md` | Input version, code revision, configuration, command, run ID, tie rule, leakage tests, evidence for each reported result, limitations and reviewers |

For each quantitative claim, record the slide number, figure, table and filter, run ID, code revision and person who checked it. Include the actual values needed to reproduce the claim.

## EE 608 slide order

| Section | Slides | Focus |
|---|---:|---|
| Title | 1 | Title, full names and a working GitHub link |
| Contributions | 1 | Each person's completed work, with links to relevant evidence where useful |
| Problem description | 1 | Experimental cost and the next decision in plain English |
| Optimization model | 1 | Objective, budget, constraints and rationale |
| Proposed solution | Up to 5 | Feasibility, existence, convexity, numerical solution and decision rules |
| Validation | Up to 5 | Data, replay design, at least two methods, parameter variation and convergence |
| Key insights | Up to 3 | What changes decisions and when simple methods compete |
| Major conclusions | 2 | Viability, limitations and unexpected results |
| Future work | 1 | Independent repeated trials and validation on new surfaces |

Submit one PDF per team using one member's name in the format `<first-name>_<last-name>-Project.pdf`. Check the links, section limits and access to the source repository before submitting.
