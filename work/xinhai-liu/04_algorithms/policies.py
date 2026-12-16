"""Policies for the Stage 03 replay interface. Each policy sees only revealed data."""

from math import erf
from typing import NamedTuple

import numpy as np

METHODS = ("Highest power", "Bisection", "GP-Mean", "GP-LCB", "EI", "Two-step EI")
NODES, WEIGHTS = np.polynomial.hermite.hermgauss(7)
Z = NODES * np.sqrt(2)
PROB = WEIGHTS / np.sqrt(np.pi)
ERF = np.vectorize(erf, otypes=[float])


class Setting(NamedTuple):
    method: str = "GP-LCB"
    kappa: float = 2
    length: float = 2
    weight: float = 0
    lam: float = 1


def bisect(x, scores, size):
    """Choose the midpoint of an open run, preferring runs adjacent to the best."""
    best = min(zip(scores, x))[1]
    boundaries = [-1, *sorted(x), size]
    runs = [(a, b) for a, b in zip(boundaries, boundaries[1:]) if b - a > 1]
    adjacent = [pair for pair in runs if best in pair]
    a, b = max(adjacent or runs, key=lambda pair: pair[1] - pair[0])
    return (a + b + int(a >= best)) // 2


def kernel(a, b, length):
    r = np.sqrt(5) * np.abs(np.subtract.outer(a, b)) / length
    return (1 + r + r**2 / 3) * np.exp(-r)


def interpolate(x, y, se, weight):
    order = np.argsort(x)
    half = np.arange(min(x) + 0.5, max(x), 1)
    values = np.interp(half, np.array(x)[order], y[order])
    return half, values, np.full(len(half), max(se) / np.sqrt(weight))


def posterior(x, y, errors, candidates, length, virtual):
    center, scale = y.mean(), max(y.std(), 1e-8)
    if virtual is not None:
        vx, vy, ve = virtual
        x, y, errors = np.r_[x, vx], np.r_[y, vy], np.r_[errors, ve]
    K = kernel(x, x, length) + np.diag((errors / scale)**2 + 1e-6)
    cross = kernel(x, candidates, length)
    weights = np.linalg.solve(K, cross)
    mu = center + (y - center) @ weights
    cov = (kernel(candidates, candidates, length) - cross.T @ weights) * scale**2
    return mu, cov


def ei(mu, sd, best):
    improvement = best - mu
    z = improvement / np.maximum(sd, 1e-12)
    cdf = 0.5 * (1 + ERF(z / np.sqrt(2)))
    density = np.exp(-0.5 * z**2) / np.sqrt(2 * np.pi)
    return np.maximum(improvement * cdf + sd * density, 0)


def future_ei(mu, cov, sd, best):
    """Rows are hypothetical first choices, columns are possible second choices."""
    gain = cov / np.maximum(sd[:, None], 1e-12)
    conditional_sd = np.sqrt(np.maximum(sd[None, :]**2 - gain**2, 0))
    # Last dimension integrates over seven possible outcomes of each first query.
    predicted = mu[None, :, None] + gain[:, :, None] * Z
    incumbent = np.minimum(best, mu[:, None] + sd[:, None] * Z)
    values = ei(predicted, conditional_sd[:, :, None], incumbent[:, None, :])
    i = np.arange(len(mu))
    values[i, i, :] = 0
    return values.max(axis=1) @ PROB


def make_policy(grid, setting, record=None):
    """Create a new policy per start so virtual data cannot leak between runs."""
    index = {p: i for i, p in enumerate(grid)}
    virtual = None

    def choose(seen, remaining):
        nonlocal virtual
        if setting.method == "Highest power":
            return remaining[-1]
        x = [index[p] for p in seen]
        if setting.method == "Bisection":
            i = bisect(x, [v[0] for v in seen.values()], len(grid))
            return grid[i]

        y, errors = np.array(list(seen.values())).T
        cand = [index[p] for p in remaining]
        if setting.weight and len(seen) == 3:
            virtual = interpolate(x, y, errors, setting.weight)
        mu, cov = posterior(x, y, errors, cand, setting.length, virtual)
        sd = np.sqrt(np.maximum(np.diag(cov), 0))
        if setting.method in ("GP-Mean", "GP-LCB"):
            k = 0 if setting.method == "GP-Mean" else setting.kappa
            criterion = mu - k * sd
            pick = np.argmin(criterion)
        elif setting.method in ("EI", "Two-step EI"):
            criterion = ei(mu, sd, min(y))
            if setting.method == "Two-step EI" and len(cand) > 1:
                criterion += future_ei(mu, cov, sd, min(y))
            pick = np.argmax(criterion)
        else:
            raise ValueError(setting.method)
        if record is not None:
            record(len(seen) + 1, remaining, mu, sd, criterion, pick)
        return remaining[pick]

    return choose
