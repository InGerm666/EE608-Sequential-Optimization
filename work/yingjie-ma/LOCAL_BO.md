# Local Bayesian optimization of laser power

EE 608 · Yi Lu, Yingjie Ma, Xinhai Liu · [Team summary and figure](README.md)

Given three measurements, which power should we try next, and which power does the model predict will give the smoothest surface? We fix the frequency at 40 kHz and the spot diameter at 125 µm.

## Score and observation noise

For one processed area, let $a$ contain its valid roughness readings in nm in the 5–10 µm spatial wavelength band. We give the mean and within-area sample standard deviation equal weight.

$$
J(P)=\bar a(P)+s_a(P)=f(P)+\varepsilon_P,
\qquad \varepsilon_P\sim\mathcal N(0,\tau_P^2).
$$

The target $f(P)$ is the expected score. We estimate the observation error $\tau_P$ by leaving out one scan at a time. Each power has one processed area, so we cannot estimate variation across independent processing runs.

## Optimization model

Minimize $f(P)$ within the interval spanned by three starting powers. Restricting the search reduces the number of candidate powers but can exclude a better setting. Let $G$ be the 14 recorded powers and $S_t$ the powers measured by trial $t$. We allow at most eight trials including the first three. A recorded area can supply only one observation.

$$
I=[\min S_3,\max S_3],\qquad U_t=(G\cap I)\setminus S_t,\qquad 3\le t\le 8.
$$

Fit Gaussian process regression to the measured scores. Let $\mu_t$ and $\sigma_t$ be the predicted mean and model standard deviation. Select a next test only if $t<8$ and $U_t\ne\varnothing$.

$$
\underbrace{\hat P_t\in\arg\min_{P\in I}\mu_t(P)}_{\text{Predicted optimum}}
\qquad
\underbrace{P_{t+1}\in\arg\min_{P\in U_t}\left[\mu_t(P)-2\sigma_t(P)\right]}_{\text{Next test in the replay}}
$$

## Feasible sets and solution

**Continuous recommendation.** In the example, $I=[16.465,23.805]$ W is nonempty, compact and convex. The Matérn 5/2 kernel is continuous, so the fitted mean attains a minimum on $I$. A unique minimum is not guaranteed. The [solver](local_core.py) compares 7,341 powers at 0.001 W spacing. This solves the mesh problem exactly and approximates the continuous minimum.

**Convexity check.** The five-trial mean violates the midpoint inequality for convex functions. The following values come from the fitted curve in nm.

$$
\mu_5(18.300)=32.631 >
\frac{\mu_5(16.465)+\mu_5(20.135)}{2}=31.135.
$$

This establishes nonconvexity of this fitted mean. The physical response between measurements remains unknown. The [feasibility script](check_feasibility.py) recomputes the midpoint test and checks the budget, interval and distinct measurements for every starting triple.

**Next experiment.** $U_3=\{18.300,21.970\}$ W is nonconvex because its midpoint, 20.135 W, has already been measured. Every nonempty $U_t$ is finite, so direct comparison finds a minimum. The lower bounds are 24.746 and 23.793 nm, respectively. Trial 4 selects 21.970 W. Only 18.300 W remains for trial 5. Then $U_5=\varnothing$ and the replay stops with three trials unused.

**Numerical fit.** The kernel matrix is positive semidefinite. Adding the diagonal of scaled observation variances plus $10^{-6}$ makes the matrix positive definite. The linear solve has a unique solution at each fit. We fix the length scale at 3.67 W.

## Result

Starting at 16.465, 20.135 and 23.805 W, trial 4 found the best recorded power, **21.970 W** with $J=25.037$ nm. After five trials the model predicted **21.265 W**. This power remains untested.

We replayed 364 starting triples on one steel plate. Of these, 78 already included the best recorded power. Of the other 286, 55 excluded it from the feasible interval. Even with unlimited trials, the local rule can reach the best recorded power in at most **231/286 (80.8%)** of initial misses. By trial 7, the measured hit rate was **228/231 (98.7%)** among starts that bracketed it and **228/286 (79.7%)** among all initial misses. We assigned these groups after replay.

## Reproduce

Run these commands from this folder with Python 3.12.

```bash
python -m pip install numpy matplotlib
python local_bo.py
python check_feasibility.py
python plot_local_bo.py
```

[Replay](local_bo.py) writes the decisions, fitted curves and counts under `out/local_bo/`. [Plotting](plot_local_bo.py) reads just these tables and exports PNG and SVG. See the published [decisions](results/trace.csv), [counts](results/hits.csv) and [figure](results/local_bo.png).

Adapted from [A. Temmler, Mendeley Data V1 (2020)](https://doi.org/10.17632/mk4jhv3h7k.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The team selected, deduplicated and rearranged the measurements from plate 130724-A1.
