# Yi Lu | Working folder

Scratch space for Yi Lu's code, drafts and notes. Anything goes.

Large batch outputs go in `out/`, which Git ignores. Run every script from the repository root, for example `python work/yi-lu/fig01_response.py`.

| File | What it does |
|---|---|
| [fig01_response.py](fig01_response.py) | Figure 01 draft. Score J against power for all six conditions, with bootstrap P(best). Writes `out/01_response.png`, `.svg` and `.csv` |
| [score_robustness.py](score_robustness.py) | Best power under other scoring rules and roughness bands, and bootstrap P(best) per condition |
| [method_scan.py](method_scan.py) | Preview for figure 05. Replays ten search policies from all 364 starts in each condition, with a no-peek check |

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

## Settings used in method_scan.py (to align with Xinhai)

- Score: mean + 1 sample SD of the valid `Sa_5_10_um` readings, in nm.
- GP: Matérn 5/2 on grid index 0-13, length scale 2 grid steps, signal variance 1 after standardizing the measured scores, diagonal term eta = 1e-6.
- Ties go to the lower power. EI uses no improvement margin (xi = 0).
- Two-step EI: one-step EI plus the expected best second-step EI, with 7-point Gauss-Hermite quadrature over the simulated outcome. Only the first choice is executed.
- Adaptive bisection: query the middle of the larger untested gap next to the best measured power. If both neighbours are measured, use the largest untested run.

Preliminary result, main case, all 364 starts: GP-EI needs 4 additional trials for a 90% hit rate, GP-LCB (kappa 1, 2, 4) 5, two-step EI 5, GP-Mean 6, random order 10. Across the six conditions, highest-power-first has the lowest average (3.0), because five conditions have their best power at or near the top of the grid.
