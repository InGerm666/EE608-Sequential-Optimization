# Sequential power selection for laser polishing

[Home](../README.md) · [Input data](../data/README.md) · [Deliverables](../final/README.md) · [中文版](project.zh-CN.md)

**Proposed study** — Yi Lu, Yingjie Ma and Xinhai Liu · EE 608

## 1. Research question

Processing and measuring a new surface costs time. Three improving trials cannot establish whether a higher power will continue to improve the surface. Given a fixed trial budget, which setting should we test next, and which measured setting should we ultimately recommend? Across the same starting triples, how many additional trials does each strategy need to find the best measured setting in at least 90% of cases?

The long-term motivation is finishing fused filament fabrication (FFF) parts at different surface angles. This project tests the search strategy on a public stainless steel data set. Frequency and spot diameter define six operating conditions. We select power separately within each condition.

We chose 40 kHz and 125 µm after inspecting the curves because quality deteriorates at higher power. Report that selection and show the other five conditions separately. All six come from the same plate. The experiment cannot establish performance on new parts, at new angles or for defects such as burrs, pores or excessive melting.

## 2. Objective and constraints

Each condition has 14 power settings, $P_i=9.125+1.835i$ W for $i=0,\ldots,13$. Let $a_{ij}$ be the valid roughness readings for area $i$ in the 5–10 µm spatial wavelength band, converted to nm. Lower scores are better. We propose $\lambda=1$ as the initial weight.

$$
J_c(i)=\bar a_i+\lambda s_i,\qquad
s_i=\sqrt{\frac{\sum_{j=1}^{m_i}(a_{ij}-\bar a_i)^2}{m_i-1}}.
$$

The mean measures average roughness. The sample standard deviation reflects variation across readings within an area, including measurement error. Estimating repeatability across separate processing trials would require additional data.

Let $S_t$ contain the settings already measured and $D_t$ their observed power–score pairs, in query order. Begin with three distinct settings. A policy $\pi$ selects one untested setting per round. After $b$ additional trials it recommends the lowest measured score in its history.

$$
i_{t+1}=\pi(D_t)\in\{0,\ldots,13\}\setminus S_t,
\quad S_{t+1}=S_t\cup\{i_{t+1}\},
\qquad \hat i_b\in\arg\min_{i\in S_{3+b}} J_c(i),\quad 0\le b\le11.
$$

The discrete feasible set is finite. Each nonempty set has a minimum. No convexity or single minimum is assumed for the physical response. Record a tie rule before the comparison. A recommendation must identify an actual measured area.

## 3. Predict, select and update

1. Standardize the observed scores using only the measured history. Fit Gaussian process regression (GPR) with a Matérn 5/2 kernel. Start with a length scale of two grid steps. Predict a mean $\mu_t$ and model standard deviation $\sigma_t$ for each remaining power. This uncertainty is separate from the measured within-area spread $s_i$.
2. Save the candidate predictions, the selection criterion and the chosen power **before** revealing its measurement. Query that power once, update the history and refit. Log the best measured candidate at each budget.
3. When the search history is fixed, compare it with exhaustive scoring of all 14 settings. Only this evaluation step can identify when the policy first found the best score.

For standardized scores $z$, kernel matrix $K$ and $\eta>0$, regression weights solve the strictly convex quadratic subproblem

$$
\min_{\alpha\in\mathbb R^n}\ \tfrac12\alpha^\top(K+\eta I)\alpha-z^\top\alpha,
\qquad (K+\eta I)\alpha=z.
$$

The positive diagonal term makes the positive semidefinite kernel matrix positive definite, so the weights are unique. Solve the linear system numerically. The next experimental decision uses a discrete comparison of acquisition scores.

## 4. Comparisons

| Question | Paired methods | What to hold fixed |
|---|---|---|
| Does accounting for uncertainty help? | GP-Mean minimizes $\mu_t$. GP-LCB minimizes $\mu_t-\kappa\sigma_t$ for $\kappa\in\{0,1,2,4\}$. Include highest-power-first and adaptive subdivision as simple baselines | Starting powers, budget and, for GP comparisons, the regression model |
| Is planning an extra step worth the computation? | One-step expected improvement (EI) versus two-step lookahead | Same model and starts. Report both quality and runtime |
| Does initial interpolation save physical trials? | GP-LCB with and without low-weight virtual observations | Same real observations at the start, kernel, acquisition rule and budget |

The two-step policy scores a first query by its expected improvement plus the expected best next EI after a simulated observation. Execute only the first choice. Simulated values never enter the real history.

**Interpolation protocol.** Before trial four, use the three real starting measurements to linearly interpolate $J$ at half-grid locations strictly inside their power range. Freeze those virtual powers and raw values. Later rounds add real measurements only. Retain the original virtual set with a documented lower weight. Real measurements alone determine standardization, trial counts, recommendations and hits. Compare faster, tied and slower searches on paired starts.

## 5. Verification and budgets

Enumerate all $\binom{14}{3}=364$ starts per condition and use the same starts for every method. Report all starts and separately those that missed the optimum initially. With a unique minimum, 286 starts miss it. Identify that subset only after replay. These histories reuse measurements from the same plate.

For an initial triple $a$, let $T_{\pi,c}(a)$ count additional queries up to the first observed minimum in the full sweep. For a specified set of starts $A$, compute

$$
H_{\pi,c}(b)=\frac{1}{|A|}\sum_{a\in A}\mathbf{1}\{T_{\pi,c}(a)\le b\},
\qquad B_{90}=\min\{b:H_{\pi,c}(b)\ge0.90\}.
$$

Report $3+B_{90}$ total trials, average additional trials and the relative quality gap $100[J_c(\hat i_b)-J_c^*]/J_c^*$, where $J_c^*$ is the minimum over the full sweep. This threshold describes the tested starts and strategies. A practitioner still needs a predetermined budget or an independently validated stopping rule.

Before batch runs, record the grid, hyperparameters, tie rule and interpolation settings. Change every unrevealed label while keeping the visible history and random seed fixed. The next decision must stay unchanged. Separately perturb the visible scores to check that the model responds. Identify any tuning performed after inspecting results.

## 6. Planned implementation

The [visible history](../src/ee608/protocol.py) is the shared interface. Pass a `SearchState` to each policy. A policy returns one power from `remaining_w` and a record of its decision. The replay driver reveals that measurement and calls `after_query` to build the next state. Add modules with their first working tests. Keep the workbook extractor at [src/prepare.py](../src/prepare.py).

| Planned module under `src/ee608/` | Responsibility |
|---|---|
| `oracle.py` | Join scans to the requested area and return its score. Keep the hidden measurements here |
| `gp.py` and `policies.py` | Fit on visible values, score candidate powers and return one choice. Keep interpolated values inside the model |
| `replay.py` | Execute queries, log choices and save histories before evaluating them |
| `evaluate.py` | Use the full sweep after replay to calculate exact hits, gaps and budgets |
| `plots.py` | Read saved outputs and generate English figures from the same run |

Start with 10.960, 12.795 and 14.630 W at 40 kHz and 125 µm. Test that trial four sees only those scores. Show how the fourth measurement changes the prediction and decision for trial five. Expand to all starts after checking this trace.
