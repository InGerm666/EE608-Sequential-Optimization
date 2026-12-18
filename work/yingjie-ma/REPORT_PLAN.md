# Earlier slide outline

> This plan predates the final analysis. Use the [20-page report](../../final/slides/EE608_final_presentation.pdf) for the title, page order and conclusions. The [report guide](report/README.md) documents the final trial budgets and scoring rules.

EE 608 · Yi Lu, Yingjie Ma, Xinhai Liu · [Project code](https://github.com/InGerm666/EE608-Sequential-Optimization)

**Slide plan** · 20 slides · Based on main at `da32b38`. One slide per row. The reference answer is the lowest recorded score within a fixed 14-power sweep. Total trials include the three starting measurements.

## Opening and model

| Slide | Heading | Evidence or talking point |
|---|---|---|
| 1 | How many laser polishing trials are enough? | Include all three names and the GitHub link above. |
| 2 | Team contributions | Yi Lu developed the starting-point and acquisition comparisons. Xinhai Liu processed the measurements and benchmarked six methods. Yingjie Ma studied local search, feasibility, and continuous recommendations and integrated the results. |
| 3 | Which power should we test fourth? | A new surface costs time. At 40 kHz and 125 µm, three improving scores give no guarantee that raising power will help. Show only the initial measurements. |
| 4 | Minimize roughness and spatial variation | Score each area by J = mean + sample SD of its 5–10 µm band readings in nm. Lower is better. With a fixed budget, return the lowest measured J. Each new query must be an untested power. |

## Proposed solution

| Slide | Heading | Evidence or talking point |
|---|---|---|
| 5 | The search range determines what we can find | Global search allows all 14 powers. Local search stays inside the starting interval. Both remove measured settings. A nonempty finite set has a minimum. Stop when the budget or candidates run out. |
| 6 | A convex interval can contain a nonconvex curve | The fitted mean is continuous on a compact interval. In the five-point fit, μ(18.300) = 32.631 exceeds the average of μ(16.465) and μ(20.135), 31.135 nm. A 0.001 W mesh approximates the continuous minimum. [Analysis](https://github.com/InGerm666/EE608-Sequential-Optimization/blob/main/work/yingjie-ma/LOCAL_BO.md) |
| 7 | Three measurements shape the prediction | [Figure 02](../yi-lu/fig02_starts.py). Matérn 5/2 GPR uses a two-step length scale and jackknife errors. Only queried areas inform the fit. |
| 8 | Three rules choose different fourth trials | [Figure 03](../yi-lu/fig03_selection.py). GP-Mean minimizes μ, GP-LCB minimizes μ − 2σ, and EI maximizes expected improvement. Compare their picks with 10.960, 12.795 and 14.630 W already measured. |
| 9 | Update the model after one new result | [Figure 04](results/04_update.png). Trial 4 at 20.135 W gives J = 25.83 nm. The next choice is 23.805 W. Keep that measurement hidden here. |

## Validation

| Slide | Heading | Evidence or talking point |
|---|---|---|
| 10 | Six sweeps share one steel plate | [Figure 01](../yi-lu/fig01_response.py). 84 areas, six conditions, 14 powers each. Identify the selected main case and its measured minimum. Credit [Temmler, 2020](https://doi.org/10.17632/mk4jhv3h7k.1), CC BY 4.0. |
| 11 | Test all 364 starting triples per condition | Six methods, identical starts. Compare the percentage that measured the minimum by each budget and the relative score gap. Score after replay. Each condition has 78 initial hits and 286 misses. |
| 12 | Three methods cross 90% after five more trials | [Figure 05](../xinhai-liu/05_convergence/05_convergence.png). In the main case after eight total trials, GP-LCB hit 363/364, EI 354/364 and two-step EI 341/364. Two-step EI fixes the scale for hypothetical outcomes. |
| 13 | Interpolation helped in five conditions | [Figure 06](../xinhai-liu/06_interpolation/06_interpolation.png). In the main case, fixed virtual points added 0.64 trials on average. The assumed precision was 25% of the lowest initial precision. Virtual points never count as trials. |
| 14 | Length scale changes the required budget | [Figure 07](../xinhai-liu/07_sensitivity/07_sensitivity.png). Changing two steps to four reduced the 90% threshold by one trial in five conditions and left the main case unchanged. This is a retrospective sensitivity check. |

## Key insights

| Slide | Heading | Evidence or talking point |
|---|---|---|
| 15 | Search range changes the hit rate | [Figure 08](../xinhai-liu/08_local_global/08_local_global.png). By trial eight global GP-LCB reached at least 348/364 hits in every condition. Both policies used the same starting triples and model. |
| 16 | GP-LCB led six policies at eight trials | [Figure 09](../xinhai-liu/09_performance/09_performance.png). Across 2,184 starts GP-LCB hit 2,151 (98.49%), compared with 87.41% for GP-Mean. Its mean relative gap was 0.175%. These totals include 468 initial hits. |
| 17 | A fixed interval can exclude the best power | [Figure 10](../xinhai-liu/10_feasibility/10_feasibility.png). Of 1,716 initial misses, 649 bracketed the best power. Local search recovered 649 and global search 637. Outside that interval, local search recovered 0 of 1,067 and global search 1,046. Membership was known only after replay. |

## Major conclusions and future work

| Slide | Heading | Evidence or talking point |
|---|---|---|
| 18 | Choose the search range before the algorithm | Use global GP-LCB when the location is uncertain. In this six-sweep replay it found the recorded minimum by eight trials in 1,683/1,716 initial misses (98.08%). A credible restricted interval can save early trials. |
| 19 | A predicted minimum still needs a measurement | The best recorded power was 21.970 W in the main case. The [five-point local fit](results/local_bo.png) with a different starting triple proposed 21.265 W. No measurement verifies that continuous proposal. The budget to first hit is known only after replay. |
| 20 | Validate on independent surfaces | Compare the proposed power with the best recorded power on fresh specimens. For FFF, repeat at different angles and measure edge defects and pores separately. |

## Reporting checks

- Each replay starts with three measurements. Trial eight includes at most five additional queries. The first hit is visible to the evaluator only. Eight trials are a comparison budget, with no claim of a universal minimum.
- For a tested set S, return the power with the smallest observed J in S. The next test minimizes μ(P) − 2σ(P) over eligible untested powers. The relative gap is 100 × (best measured J in S − grid minimum J) / grid minimum J.
- Keep the 14-power benchmark separate from the exploratory 42-setting power and frequency study. All six sweeps share one plate. Overlapping starting triples reuse measurements. Within-area roughness variation cannot quantify repeat-run variation or subsurface porosity.
