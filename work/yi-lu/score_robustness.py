"""Does the best power depend on how we score an area?

Exploration for figures 01 and 07 (not a final figure). For each operating
condition, report the lowest-score power under several scoring rules and
roughness bands, and the bootstrap probability that each power is the best.

Run from the repository root:
    .venv\\Scripts\\python.exe work\\yi-lu\\score_robustness.py
"""

import csv
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
BANDS = ["Sa_2.5_5_um", "Sa_5_10_um", "Sa_10_20_um"]
N_BOOT = 5000
SEED = 0

SCORES = {
    "mean only (lambda=0)": lambda a: a.mean(),
    "mean + 0.5 SD": lambda a: a.mean() + 0.5 * a.std(ddof=1),
    "mean + 1 SD (default)": lambda a: a.mean() + a.std(ddof=1),
    "mean + 2 SD": lambda a: a.mean() + 2 * a.std(ddof=1),
    "median": lambda a: np.median(a),
    "mean + SE (SD/sqrt n)": lambda a: a.mean() + a.std(ddof=1) / np.sqrt(len(a)),
    "RMS (Taguchi S/N)": lambda a: np.sqrt((a**2).mean()),
    "max reading (worst)": lambda a: a.max(),
}


def load():
    """Return conditions and {band: {condition: (powers, [readings in nm per area])}}."""
    meta = {}
    with open(REPO / "data/candidates.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            meta[r["field"]] = ((int(r["frequency_kHz"]), int(r["spot_um"])), float(r["power_W"]))
    reads = {b: {} for b in BANDS}
    with open(REPO / "data/hidden_wli.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for b in BANDS:
                if r[b]:
                    reads[b].setdefault(r["field"], []).append(float(r[b]) * 1000)
    conds = sorted({c for c, _ in meta.values()})
    tables = {}
    for b in BANDS:
        tables[b] = {}
        for c in conds:
            items = sorted((p, np.array(reads[b][f])) for f, (cc, p) in meta.items() if cc == c)
            tables[b][c] = (np.array([p for p, _ in items]), [a for _, a in items])
    return conds, tables


def best_power(table, cond, score):
    powers, arrays = table[cond]
    return powers[int(np.argmin([score(a) for a in arrays]))]


def main():
    conds, tables = load()
    head = "".join(f"{c[0]}k/{c[1]}".rjust(10) for c in conds)
    default = tables["Sa_5_10_um"]

    print("Best power (W) per condition, band 5-10 um, by scoring rule")
    print(f"{'score':24s}{head}")
    for name, fn in SCORES.items():
        print(f"{name:24s}" + "".join(f"{best_power(default, c, fn):10.3f}" for c in conds))

    print("\nBest power (W) per condition, score mean + 1 SD, by band")
    for b in BANDS:
        fn = SCORES["mean + 1 SD (default)"]
        print(f"{b:24s}" + "".join(f"{best_power(tables[b], c, fn):10.3f}" for c in conds))

    print(f"\nBootstrap ({N_BOOT} resamples of the scans within each area): P(power is best)")
    rng = np.random.default_rng(SEED)
    for c in conds:
        powers, arrays = default[c]
        J = np.empty((N_BOOT, len(arrays)))
        for k, a in enumerate(arrays):
            s = a[rng.integers(0, len(a), size=(N_BOOT, len(a)))]
            J[:, k] = s.mean(axis=1) + s.std(axis=1, ddof=1)
        p_best = np.bincount(J.argmin(axis=1), minlength=len(arrays)) / N_BOOT
        top = np.argsort(p_best)[::-1][:3]
        print(f"{c[0]}k/{c[1]:<5d}" + "  ".join(f"{powers[i]:.3f} W: {p_best[i]:.0%}" for i in top))


if __name__ == "__main__":
    main()
