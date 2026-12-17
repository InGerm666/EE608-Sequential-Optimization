# When can the search stop?

> **Exploratory model.** This study uses a small diagonal regularizer alone. The [final benchmark](../../../final/slides/EE608_final_presentation.pdf) also uses the jackknife error of each score, which changes the trial sequence. Paths under `../out/` refer to files generated locally by the command below.

EE 608 · Yingjie Ma · Exploratory work, 14 December 2026

**A search can find the best power before it has enough evidence to stop.** With the three starting powers in our proposal, GP-LCB first visits 21.970 W on trial 7. Its stopping rule runs through trial 9. We can verify trial 7 only after comparing the path with all 14 measurements.

The [protocol](protocol.md) records the design, including which follow-ups came after we saw the outcomes. The four English figures and result tables are local outputs. To rebuild them from the repository root with the project environment, run

```bash
.venv/bin/python -B work/yingjie-ma/stopping/run.py
```

Use Python 3.12 with the [project dependencies](../../../requirements.txt). The runner processes one script at a time and requests one thread per numerical library. It reads the two project CSVs and writes only to the ignored output folder (`../out/stopping/`). It requires no earlier pilot files. Check `../out/stopping/run.json` for completion, hashes, elapsed time and memory. A repeat run compares its CSV hashes with the previous run.

## First hit and stopping time

The decisions after trials three, seven and nine (`../out/stopping/04_gp_trace.png`)

Start at 10.960, 12.795 and 14.630 W under 40 kHz and 125 µm. Let the best measured score be b. Fit the GP using measured values only. Query the power with the lowest predicted mean minus twice its model standard deviation. At each round compare that lower bound with b. All scores below are in nm.

| Trials completed | Best measured | Lowest bound among untested powers | Decision |
|---|---:|---:|---|
| 3 | 37.63 | 16.51 | Test 32.980 W |
| 4 | 37.63 | 7.13 | Test 20.135 W |
| 5 | 25.83 | −9.17 | Test 23.805 W |
| 6 | 25.83 | 6.07 | Test 21.970 W |
| 7 | 25.04 | 10.03 | Test 18.300 W |
| 8 | 25.04 | 13.67 | Test 27.475 W |
| 9 | 25.04 | 39.92 | Stop and return 21.970 W |

The negative bound is an acquisition score. It does not describe a physically negative roughness. The rule above fixes both multipliers at 2. It illustrates the decision process independently of cross-validation. See the candidate-level predictions (`../out/stopping/figure_04.csv`).

For relative tolerance ε, the more general rule stops when the minimum untested lower bound reaches b/(1+ε), subject to the minimum trial count. If every bound is valid and measurements are exact, the grid minimum must then be at least b/(1+ε). That implies relative regret at most ε. The model provides no verified simultaneous coverage for those bounds. The replay tests the rule empirically.

## Can a rule transfer to another condition?

Success in each held-out condition (`../out/stopping/02_holdout.png`)

The six sweeps share one steel plate. Each uses the same 14 powers and all 364 possible three-power starts. The grid contains 45 query configurations, 98,280 model-start replays, and 6,920 query and stopping configurations for each of two success definitions. Reusing the same paths gives 30,226,560 rule-start comparisons. The underlying sample still contains 84 processed areas.

For each family we select the smallest mean total trial count subject to at least 90% success on **each of the five training conditions**. The sixth condition tests that choice. We rotate through all six and report the lowest held-out rate along with the pooled rate. Each mean includes the starting three. The grid definition and the choice of main curve benefited from prior inspection.

| Success definition | Method | Mean total | Pooled rate | Lowest rate | Conditions ≥90% |
|---|---|---:|---:|---:|---:|
| Exact | Tuned GP, fixed budget | 8.83 | 90.29% | 60.99% | 5/6 |
| Exact | Tuned GP, adaptive stopping | 8.40 | 90.11% | 43.96% | 5/6 |
| Exact | Default GP, fixed budget | 9.67 | 97.07% | 83.24% | 5/6 |
| Exact | GP with initial interpolation, adaptive stopping | 8.60 | 95.56% | 79.67% | 5/6 |
| Within 5% | Default GP, fixed budget | 8.00 | 98.35% | 93.96% | 6/6 |
| Within 5% | Simple search, adaptive stopping | 6.04 | 99.95% | 99.73% | 6/6 |

The default GP uses a length scale of two grid steps and an exploration weight of 2. Every fold selected eight trials for the 5% fixed-budget comparison. At 40 kHz and 200 µm, the tuned adaptive GP returned the exact best power in only 160 of 364 starts. A 90% pooled result conceals that failure.

For default GP-LCB, seven total trials gave only 303/364 successes at 60 kHz and 125 µm under the 5% tolerance. Eight gave 342/364 there and at least that many in every other condition. Removing starts that already met the 5% target still gave at least 264/286 (92.31%) in the worst condition. With exact hits, nine total trials yielded just 313/364 at 40 kHz and 200 µm. Ten yielded 336/364 there. These are descriptive minimum fixed budgets on the six known curves for this specific policy. The exact-budget holdout shown above did not consistently choose ten.

Rule grid (`../out/stopping/grid.csv`) · Selected rules per fold (`../out/stopping/folds.csv`) · Summary (`../out/stopping/overview.csv`) · Separate opening groups (`../out/stopping/subgroups.csv`) · Fits using all six conditions (`../out/stopping/descriptive_all_six.csv`)

The exact optimum is already present in 78 of 364 starts per condition. Excluding those leaves 286. For 5% tolerance, three conditions have two acceptable powers, so only 220 starts miss both. These groups are evaluated after replay. For the main curve the policy can identify 46 descending starts, but only an evaluator with the full curve can identify the 18 that also lie below the optimal power.

## How one early stop failed

The high-power opening and the extra-trial guard (`../out/stopping/01_stop.png`)

A simple policy tests the highest untested power. It stops once it has measured the entire high end of the grid down through two powers below the best observed power, or exhausted the grid. Its fixed two-neighbor rule hit 2,183 of 2,184 starts. The failure arose at 29.310, 31.145 and 32.980 W in the main condition. It stopped immediately at 32.980 W, yielding 113.49 nm against 25.04 nm at 21.970 W. That one error cost 353.28% in relative regret.

After inspecting that failure, we required at least four trials. The amended rule averaged 7.06 total trials and hit all 2,184 starts. The main condition alone averaged 10.07. With the original low opening it took 12 trials, compared with 9 under the illustrative GP rule. The high-first rule benefits from five curves with minima among the four highest powers. It still needs a new specimen for independent validation. The unmodified three-neighbor control also hit every start, averaging 7.85 trials.

All simple-rule decisions (`../out/stopping/direct_checks.csv`) · Two example trajectories (`../out/stopping/example_steps.csv`)

## How much does confirmation cost?

Costs and lowest exact hit rates with simulated noise (`../out/stopping/03_repeats.png`)

We added independent Gaussian errors to the stored field scores and treated the original table as the reference. These noise levels are hypothetical. For the repeat experiments we froze the amended high-first screen, tuned on five conditions, and used independent noise draws on the held-out condition. Each reported scenario uses 100 simulations per start, or 218,400 evaluations. Every repeated reading costs one trial. The 95% training requirement leaves a margin above the 90% evaluation target.

| Assumed noise SD | Strategy | Mean total | Exact hit rate | Lowest condition |
|---:|---|---:|---:|---:|
| 0.5 nm | Sequential, top two | 7.37 | 97.96% | 93.26% |
| 1 nm | Screen alone, sequential test stream | 7.00 | 84.93% | 71.24% |
| 1 nm | One batch of repeats | 19.03 | 97.51% | 92.54% |
| 1 nm | Sequential, top two | 13.13 | 98.32% | 94.72% |
| 2 nm | Sequential, top two, paired shortlist study | 69.79 | 96.00% | 86.15% |
| 2 nm | Sequential, top three, paired shortlist study | 46.35 | 97.52% | 92.40% |

With sequential repeats, each finalist has n readings including its initial one. Stop when the gap between the two lowest averages is at least c times the assumed noise SD times sqrt(2/n), or at the cap. Otherwise remeasure every finalist once. The rule treats c as a tuning parameter. It has no nominal confidence interpretation after selection and repeated looks.

At 1 nm the sequential top-two rule saved 5.90 trials on average versus batch repeats in separate simulations. Its mean cost on the main condition was 23.95 trials. At 2 nm, the paired shortlist study found only 86.95% inclusion of the optimum among the first two finalists in the worst condition. No further comparison restricted to these two can exceed that ceiling. The top-two 95% training constraint failed in every fold, so the table shows the fallback. A third finalist raised worst inclusion to 98.84% at substantial cost. The shortlist study followed inspection of the earlier failures.

At a fixed budget of eight, default GP-LCB with eight distinct tests attained 82.24% exact hits under 1 nm noise. Using six distinct tests plus two repeats achieved 63.66%. Repeats can consume the budget before search locates the right area.

Noise stress test (`../out/stopping/stress_overview.csv`) · Batch repeats (`../out/stopping/retest_folds.csv`) · Sequential repeats (`../out/stopping/confirm_folds.csv`) · Paired shortlist study (`../out/stopping/shortlist_folds.csv`)

## Limits and checks

- At 40 kHz and 125 µm the best and second-best scores differ by 0.790 nm. Omitting scan 5 at 20.135 W changes the winner. Four of the 558 single-scan omissions change a winner. These scans describe within-area variation. They cannot estimate repeatability across independently processed parts. Measurement sensitivity (`../out/stopping/measurement_summary.csv`)
- A deterministic policy cannot certify a global optimum for every arbitrary curve while a power remains untested. Give one unseen power half the observed minimum. The same observed history leads to the same stop, but the recommendation fails. The verification script checks this construction on a separate synthetic copy.
- A randomized uniform 13-power sample from 14 includes any particular optimum with probability 13/14. If the first three already missed, ten random additional tests hit with probability 10/11. On a flat table, lowering only one power leaves all observations unchanged until that power is queried. A 90% guarantee for every possible table would require each power to be queried with probability at least 0.9. Summing these probabilities gives at least 12.6 distinct trials in expectation on that flat table. The short average budgets above rely on the observed curves.
- The automated checks (`../out/stopping/checks.txt`) replace all hidden scores at a random prefix of each replay, replace each held-out score column during tuning, and independently execute the simple stop rules one query at a time.
- Before using this design on FFF, define surface defects and a meaningful quality tolerance, estimate test-to-test variation on separate parts, and freeze a search and confirmation policy before measuring new surfaces. No result here establishes a safe laser setting, a continuous optimum, or a guarantee for FFF.
