"""Quick local scan: replay several search policies from every starting triple.

Exploration only (not a final figure). A policy sees only the power grid and
the scores it has already queried; the full sweep is used only afterwards to
score when each path first reached the best measured power.

Run from the repository root:
    .venv\\Scripts\\python.exe work\\yi-lu\\method_scan.py
"""

import csv
import math
import time
from itertools import combinations
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
N = 14                  # power settings per condition
GRID = np.arange(N)     # policies work on grid indices 0..13
LENGTH_SCALE = 2.0      # GP length scale, in grid steps
ETA = 1e-6              # diagonal term that makes K + eta*I positive definite
LAMBDA = 1.0            # score = mean + LAMBDA * sample std
MAIN = ("40", "125")


# ---------------------------------------------------------------- data layer
def load_scores(lam=LAMBDA):
    """Return {(frequency_kHz, spot_um): (powers, scores)}, both ordered by power."""
    fields = {}
    with open(REPO / "data/candidates.csv", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            cond = (row["frequency_kHz"], row["spot_um"])
            fields[row["field"]] = (cond, float(row["power_W"]))
    readings = {}
    with open(REPO / "data/hidden_wli.csv", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["Sa_5_10_um"]:
                readings.setdefault(row["field"], []).append(float(row["Sa_5_10_um"]) * 1000)
    grouped = {}
    for field, (cond, power) in fields.items():
        a = np.array(readings[field])
        grouped.setdefault(cond, []).append((power, a.mean() + lam * a.std(ddof=1)))
    out = {}
    for cond, pairs in grouped.items():
        pairs.sort()
        out[cond] = (np.array([p for p, _ in pairs]), np.array([j for _, j in pairs]))
    return out


# ------------------------------------------------------------------ GP layer
def matern52(a, b, ell=LENGTH_SCALE):
    s = math.sqrt(5) * np.abs(a[:, None] - b[None, :]) / ell
    return (1 + s + s**2 / 3) * np.exp(-s)


def gp_predict(x_obs, y_obs, x_new):
    """Mean and std at x_new in standardized units, plus the best standardized score."""
    m, sd = y_obs.mean(), y_obs.std()
    sd = sd if sd > 0 else 1.0
    z = (y_obs - m) / sd
    L = np.linalg.cholesky(matern52(x_obs, x_obs) + ETA * np.eye(len(x_obs)))
    alpha = np.linalg.solve(L.T, np.linalg.solve(L, z))   # (K + eta I) alpha = z
    ks = matern52(x_obs, x_new)
    mu = ks.T @ alpha
    v = np.linalg.solve(L, ks)
    sigma = np.sqrt(np.clip(1.0 - (v**2).sum(axis=0), 1e-12, None))
    return mu, sigma, z.min()


def gp_predict_original(x_obs, y_obs, x_new):
    """GP mean and std at x_new in score units (nm)."""
    mu, sigma, _ = gp_predict(x_obs, y_obs, x_new)
    m, sd = y_obs.mean(), y_obs.std()
    sd = sd if sd > 0 else 1.0
    return m + sd * mu, sd * sigma


_erf = np.vectorize(math.erf)


def expected_improvement(mu, sigma, best):
    imp = best - mu                      # minimisation
    u = imp / sigma
    cdf = 0.5 * (1 + _erf(u / math.sqrt(2)))
    pdf = np.exp(-0.5 * u**2) / math.sqrt(2 * math.pi)
    return imp * cdf + sigma * pdf


# ---------------------------------------------------------------- policies
# Each policy maps (measured indices, measured scores, untested indices) to the
# next index. Ties go to the lower power (np.argmin / np.argmax take the first).

def sweep_low_to_high(x, y, cand):
    return cand.min()


def highest_power_first(x, y, cand):
    return cand.max()


def adaptive_bisection(x, y, cand):
    """Split the larger unmeasured gap next to the current best measured power."""
    best = int(x[np.argmin(y)])
    left = x[x < best]
    right = x[x > best]
    lo = int(left.max()) if len(left) else -1
    hi = int(right.min()) if len(right) else N
    gaps = []                                   # (size, first, last) of untested runs
    if best - lo > 1:
        gaps.append((best - lo - 1, lo + 1, best - 1))
    if hi - best > 1:
        gaps.append((hi - best - 1, best + 1, hi - 1))
    if not gaps:                                # both neighbours measured: largest run anywhere
        runs, start = [], None
        for i in range(N + 1):
            free = i < N and i in set(cand.tolist())
            if free and start is None:
                start = i
            if not free and start is not None:
                runs.append((i - start, start, i - 1))
                start = None
        gaps = runs
    size, a, b = max(gaps, key=lambda g: g[0])  # first of equal sizes = lower side
    return int(math.floor((a + b) / 2)) if b < best else int(math.ceil((a + b) / 2))


def quadratic_rsm(x, y, cand):
    """Classical response surface: least-squares parabola, take its lowest prediction."""
    coef = np.polyfit(x, y, deg=2)
    return cand[np.argmin(np.polyval(coef, cand))]


def gp_mean(x, y, cand):
    mu, _, _ = gp_predict(x, y, cand.astype(float))
    return cand[np.argmin(mu)]


def gp_lcb(kappa):
    def policy(x, y, cand):
        mu, sigma, _ = gp_predict(x, y, cand.astype(float))
        return cand[np.argmin(mu - kappa * sigma)]
    policy.__name__ = f"gp_lcb_{kappa}"
    return policy


def gp_ei(x, y, cand):
    mu, sigma, best = gp_predict(x, y, cand.astype(float))
    return cand[np.argmax(expected_improvement(mu, sigma, best))]


GH_NODES, GH_WEIGHTS = np.polynomial.hermite.hermgauss(7)   # quadrature for E[.] over y1


def gp_two_step_ei(x, y, cand):
    """Two-step lookahead: EI of the first query plus the expected best EI of the
    second query after a simulated outcome y1 ~ N(mu, sigma^2) at the first.
    Only the first choice is executed; simulated values never enter the history."""
    xc = cand.astype(float)
    mu, sigma = gp_predict_original(x, y, xc)
    best = y.min()
    ei1 = expected_improvement(mu, sigma, best)
    if len(cand) == 1:
        return cand[0]
    score = np.empty(len(cand))
    for k, x1 in enumerate(xc):
        rest = np.delete(xc, k)
        x_aug = np.append(x, x1)
        future = 0.0
        for t, w in zip(GH_NODES, GH_WEIGHTS):
            y1 = mu[k] + math.sqrt(2) * sigma[k] * t          # simulated, local only
            mu2, sigma2 = gp_predict_original(x_aug, np.append(y, y1), rest)
            future += w * expected_improvement(mu2, sigma2, min(best, y1)).max()
        score[k] = ei1[k] + future / math.sqrt(math.pi)
    return cand[np.argmax(score)]


POLICIES = {
    "Sweep low->high": sweep_low_to_high,
    "Highest power first": highest_power_first,
    "Adaptive bisection": adaptive_bisection,
    "Quadratic RSM": quadratic_rsm,
    "GP-Mean (LCB k=0)": gp_mean,
    "GP-LCB k=1": gp_lcb(1),
    "GP-LCB k=2": gp_lcb(2),
    "GP-LCB k=4": gp_lcb(4),
    "GP-EI": gp_ei,
    "GP two-step EI": gp_two_step_ei,
}


# ------------------------------------------------------------------ replay
def replay(scores, start, policy):
    """Full query path (all 11 extra trials) using only revealed scores."""
    history = list(start)
    while len(history) < N:
        cand = np.array([i for i in GRID if i not in history])
        x = np.array(history, dtype=float)
        y = scores[history]                      # revealed scores only
        nxt = int(policy(x, y, cand))
        assert nxt in cand, "policy chose a measured or invalid power"
        history.append(nxt)
    return history


def evaluate(scores, policy):
    """Additional trials to first reach the best power, and quality gap after 3 extra trials."""
    best = int(np.argmin(scores))
    t, gap3 = [], []
    for start in combinations(range(N), 3):
        path = replay(scores, start, policy)            # path fixed first ...
        t.append(max(0, path.index(best) - 2))          # ... then scored
        rec = min(scores[path[:6]])
        gap3.append(100 * (rec - scores[best]) / scores[best])
    return np.array(t), np.array(gap3)


def b90(t):
    return next(b for b in range(12) if (t <= b).mean() >= 0.9)


def no_peek_check(scores, policy, trials=200, seed=0):
    """Changing unrevealed scores must not change the next choice."""
    rng = np.random.default_rng(seed)
    for _ in range(trials):
        start = sorted(rng.choice(N, size=3, replace=False).tolist())
        cand = np.array([i for i in GRID if i not in start])
        x = np.array(start, dtype=float)
        first = policy(x, scores[start], cand)
        altered = scores.copy()
        altered[cand] = rng.uniform(0, 500, size=len(cand))
        if policy(x, altered[start], cand) != first:
            return False
    return True


def main():
    data = load_scores()
    conds = sorted(data, key=lambda c: (int(c[0]), int(c[1])))
    powers, main_scores = data[MAIN]
    print(f"Main case 40 kHz / 125 um: best index {main_scores.argmin()} -> "
          f"{powers[main_scores.argmin()]:.3f} W, J* = {main_scores.min():.1f} nm\n")

    # Random order, computed exactly: a start that misses the best finds it
    # uniformly at 1..11 extra trials.
    best = int(np.argmin(main_scores))
    miss = np.array([best not in s for s in combinations(range(N), 3)])
    print(f"{'Policy':22s} {'B90 all':>8s} {'B90 miss':>9s} {'mean T miss':>12s} "
          f"{'hit@3':>6s} {'gap@3 %':>8s}  no-peek")
    rand_hit3 = ((~miss).sum() + miss.sum() * 3 / 11) / len(miss)
    print(f"{'Random order (exact)':22s} {10:8d} {10:9d} {6.0:12.2f} {rand_hit3:6.2f} {'-':>8s}  n/a")

    results, ms_per_decision = {}, {}
    decisions = len(conds) * len(miss) * (N - 3)
    for name, policy in POLICIES.items():
        t0 = time.perf_counter()
        results[name] = {cond: evaluate(data[cond][1], policy) for cond in conds}
        ms_per_decision[name] = 1000 * (time.perf_counter() - t0) / decisions
        t, gap3 = results[name][MAIN]
        ok = no_peek_check(main_scores, policy)
        print(f"{name:22s} {b90(t):8d} {b90(t[miss]):9d} {t[miss].mean():12.2f} "
              f"{(t <= 3).mean():6.2f} {gap3.mean():8.1f}  {'pass' if ok else 'FAIL'}")

    print("\nB90 (additional trials for a 90% hit rate, all 364 starts) per condition")
    header = "".join(f"{c[0]}k/{c[1]}um".rjust(11) for c in conds)
    print(f"{'Policy':22s}{header}{'mean':>7s}{'ms/decision':>13s}")
    for name, row in results.items():
        vals = [b90(row[c][0]) for c in conds]
        print(f"{name:22s}" + "".join(f"{v:11d}" for v in vals)
              + f"{np.mean(vals):7.2f}{ms_per_decision[name]:13.3f}")
    print(f"{'Random order (exact)':22s}" + "".join(f"{10:11d}" for _ in conds) + f"{10:7.2f}")

    print("\nTwo-step EI vs one-step EI on identical starts (additional trials to first hit)")
    print(f"{'Condition':12s}{'faster':>8s}{'tied':>6s}{'slower':>8s}{'mean T 2-step':>15s}{'mean T EI':>11s}")
    for cond in conds:
        a, b = results["GP two-step EI"][cond][0], results["GP-EI"][cond][0]
        print(f"{cond[0]}k/{cond[1]}um".ljust(12) + f"{(a < b).sum():8d}{(a == b).sum():6d}"
              f"{(a > b).sum():8d}{a.mean():15.2f}{b.mean():11.2f}")


if __name__ == "__main__":
    main()
