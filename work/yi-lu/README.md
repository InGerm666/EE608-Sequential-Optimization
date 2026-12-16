# Yi Lu | Working folder

Scratch space for Yi Lu's code, drafts and notes. Anything goes.

Large batch outputs go in `out/`, which Git ignores. Run every script from the repository root, for example `python work/yi-lu/fig01_response.py`.

| File | What it does |
|---|---|
| [fig01_response.py](fig01_response.py) | Figure 01 draft. Score J against power for all six conditions, with bootstrap P(best). Writes `out/01_response.png`, `.svg` and `.csv` |
| [fig02_starts.py](fig02_starts.py) | Figure 02 draft. GP fitted to three starting measurements for three starts, with the GP-LCB next choice. Writes `out/02_starts.*` |
| [fig03_selection.py](fig03_selection.py) | Figure 03 draft. GP mean, GP SD, and GP-Mean, GP-LCB and EI values for the 11 untested powers after the low-power start. Writes `out/03_selection.*` |
| [score_robustness.py](score_robustness.py) | Best power under other scoring rules and roughness bands, and bootstrap P(best) per condition |
| [method_scan.py](method_scan.py) | Preview for figure 05. Replays ten search policies from all 364 starts in each condition, with a no-peek check |
| [compare_local_bo.py](compare_local_bo.py) | Head-to-head with Yingjie's local Bayesian optimization: local or global search, with or without her noise model |

## Figure 01: two ways to name the best power

| | Lowest measured J (argmin) | Bootstrap P(best) |
|---|---|---|
| Question it answers | Which power scored lowest in this data set? | How sure are we that it is the lowest? |
| How | Take the minimum of the 14 scores | Resample the scans within each area 5,000 times, recompute J, count how often each power wins |
| Strengths | Simple, exact and deterministic. Serves as the answer key for scoring search policies | Shows near-ties and measurement noise. Needs no new data |
| Weaknesses | Ignores noise. A 0.8 nm gap counts as decisive | Uses 3-7 scans per area, so resampling is coarse. Captures spatial variation and measurement error within one area, not independent process repeats. Gives a probability, not a single answer |

We keep argmin as the answer key and report the bootstrap as its uncertainty. In the main case (40 kHz, 125 µm), 21.970 W wins 71% of resamples and 20.135 W wins 28%, so an exact hit is a strict criterion. Figure 05 may also report a near-best hit rate.

Scoring choices (`score_robustness.py`):

- The main case keeps 21.970 W for every lambda tested (0, 0.5, 1, 2), for RMS, max reading and mean + SE, and in the 2.5-5 and 10-20 µm bands. Only the median moves it to 20.135 W.
- At 40 kHz, 200 µm and 80 kHz, 125 µm, lambda = 0 changes the best power, and so does the 10-20 µm band. Figure 07 should report this.

## Default search rule for figures 02-04: rule C

Decided on 2026-12-15 after the comparison below: global search over all untested powers, GP-LCB with kappa = 2, and each measured score's jackknife standard error on the GP diagonal (Yingjie's noise model). Exact ties go to the lower power. `method_scan.py` still runs its policies without the noise model.

## Figure 02: what three starts do to the GP (rule C)

- Low-power cluster (10.960, 12.795, 14.630 W): away from the data the GP returns to the mean of the three scores, 54.27 nm, with SD 18.88 nm. The 10.960 W score has a large error (80.68 ± 12.76 nm), so the GP mean passes 20 nm below it. GP-LCB picks 20.135 W, 0.79 nm ahead of 21.970 W.
- Widely spread (9.125, 20.135, 32.980 W): GP-LCB picks 16.465 W. The ±2 SD band falls below J = 0, which a Gaussian model allows but roughness cannot do.
- High-power cluster (29.310, 31.145, 32.980 W): the three scores have SD 1.87 nm, smaller than their own errors (3.5-6.3 nm). Standardizing with them makes the GP claim 115 ± 4 nm everywhere, while the true scores below 25 W are up to 90 nm lower. Mean - 2 SD varies by 0.003 nm from 9 to 22 W, so the pick, 20.135 W, is nearly a tie.
- Lesson: with three points, standardization sets the prior scale, and the noise model does not fix that. Similar starting scores give an overconfident model.
- The earlier noise-free draft (rule D) picked 32.980, 16.465 and 25.640 W.

Checks: only three measured points are used and drawn; every next choice is one of the 11 untested powers; panels share axes; changing every hidden score and error leaves each choice unchanged. Scores and errors match Yingjie's `load_sweep` exactly, and her `local_core.gpr` gives the same criterion to within 1e-13 nm and the same three choices.

## Figure 03: why test this power next? (rule C GP)

Start 10.960 / 12.795 / 14.630 W. One GP, three rules, three different picks for trial 4:

| Rule | Direction | Pick | Value at pick | Why there |
|---|---|---|---:|---|
| GP-Mean | minimise mu | 16.465 W | 40.60 nm | Lowest predicted score, right next to the best start. No credit for uncertainty |
| EI | maximise expected improvement over 37.63 nm | 18.300 W | 2.90 nm | Balances a low mean against a wide SD; EI is near zero where the GP is sure |
| GP-LCB, kappa = 2 | minimise mu - 2 sd | 20.135 W | 14.07 nm | Gives most weight to uncertainty, so it moves furthest from the data |

- The ordering GP-Mean < EI < GP-LCB in distance from the data is the exploitation-exploration trade-off in one picture.
- Known only afterwards (printed, not drawn): the picks score 36.02, 51.93 and 25.83 nm. EI's pick happens to land on a noisy, poor area (± 11.06 nm). One step says nothing about which rule is better; figure 05 compares them over all 364 starts.

Checks: every value is written to the CSV while only the three starts are revealed (the script's `Lab` logs every reveal); each pick matches the min or max of its own CSV column; the CSV holds the 11 untested powers only; changing every hidden score and error leaves the CSV unchanged. By hand: the EI incumbent 37.6335 nm equals mean + SD of the seven raw readings of field 46 (14.630 W), and EI at 18.300 W recomputed from the CSV's mu and sd gives 2.9044 nm. Yingjie's `gpr` reproduces mu and sd to within 5e-5 nm, and `compare_local_bo.py`'s rule C and EI pick the same powers.

## Local vs global search (compare_local_bo.py)

The script first reproduces `work/yingjie-ma/results/hits.csv` exactly (61, 133, 195, 228, 231 hits out of 231). All rules below use GP-LCB with kappa = 2 and the same GP.

| Rule | Main case, all 286 misses, hit by 8 trials | Six conditions, mean hit by 8 trials | Mean gap after 8 trials |
|---|---:|---:|---:|
| A. Local + jackknife noise (Yingjie) | 81% | 38% | 42.4% |
| B. Local, no noise | 81% | 37% | 42.6% |
| C. Global + jackknife noise | 100% | 98% | 0.2% |
| D. Global, no noise (Yi) | 99% | 94% | 0.7% |

- Inside the starting interval, local search is faster: 84-87% of bracketing main-case starts hit by 6 trials, against 52-56% for global search.
- It can never test outside the interval, nor either end of the grid. In five of six conditions the best power sits at or near the top power, so 42-100% of initial misses can never succeed.
- The jackknife noise model helps global search, most on the jagged 40 kHz, 200 µm curve (94% against 79% by 8 trials).
- Adopted: global search with the jackknife noise model (rule C) is the default from figure 02 on.

## Settings used in method_scan.py (to align with Xinhai)

- Score: mean + 1 sample SD of the valid `Sa_5_10_um` readings, in nm.
- GP: Matérn 5/2 on grid index 0-13, length scale 2 grid steps, signal variance 1 after standardizing the measured scores, diagonal term eta = 1e-6.
- Ties go to the lower power. EI uses no improvement margin (xi = 0).
- Two-step EI: one-step EI plus the expected best second-step EI, with 7-point Gauss-Hermite quadrature over the simulated outcome. Only the first choice is executed.
- Adaptive bisection: query the middle of the larger untested gap next to the best measured power. If both neighbours are measured, use the largest untested run.

Preliminary result, main case, all 364 starts: GP-EI needs 4 additional trials for a 90% hit rate, GP-LCB (kappa 1, 2, 4) 5, two-step EI 5, GP-Mean 6, random order 10. Across the six conditions, highest-power-first has the lowest average (3.0), because five conditions have their best power at or near the top of the grid.
