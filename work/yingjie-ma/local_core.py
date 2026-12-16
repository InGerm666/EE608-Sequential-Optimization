"""Local Bayesian optimization. Each entry in seen maps power (W) to (J, error) in nm."""
import numpy as np


def J(scans):
    """Reward low roughness and uniformity within one processed area."""
    return np.mean(scans) + np.std(scans, ddof=1)


def recommend(seen, mesh):
    """Where does the fitted curve reach its minimum?"""
    mean, sd = gpr(seen, mesh)
    return mesh[np.argmin(mean)], mean, sd


def next_test(seen, powers):
    """Which unmeasured power inside the starting interval should we test?"""
    low, high = min(seen), max(seen)
    choices = [p for p in powers if low < p < high and p not in seen]
    if not choices:
        return None
    mean, sd = gpr(seen, choices)
    return choices[np.argmin(mean - 2 * sd)]


def kernel(x, p):
    """Matérn 5/2 covariance with a length scale of two power steps (3.67 W)."""
    r = np.sqrt(5) * np.abs(np.subtract.outer(x, p)) / 3.67
    return (1 + r + r**2 / 3) * np.exp(-r)


def gpr(seen, powers):
    """Fit only the observed scores. Larger measurement errors give less weight."""
    x = np.array(list(seen))
    scores, errors = np.array(list(seen.values())).T
    scale = max(scores.std(), 1e-8)
    covariance = kernel(x, x) + np.diag((errors / scale)**2 + 1e-6)
    cross = kernel(x, powers)
    weights = np.linalg.solve(covariance, cross)
    mean = scores.mean() + (scores - scores.mean()) @ weights
    variance = 1 - (cross * weights).sum(axis=0)
    return mean, scale * np.sqrt(np.maximum(variance, 0))
