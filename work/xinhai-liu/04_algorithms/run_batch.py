"""Generate paired paths, example predictions and per-setting runtime logs."""

import csv
import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numpy as np

from policies import METHODS, Setting, make_policy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "03_simulation"))
from replay import GRID, Reading, load_sweeps, replay

OUT = ROOT / "out/experiments"
DATA = ROOT.parents[1] / "data"
CONDITIONS = [(40, 125), (60, 125), (80, 125), (40, 140), (40, 160), (40, 200)]
EXAMPLE = (10.96, 12.795, 14.63)
STARTS = list(combinations(GRID, 3))
BASE = Setting()
INTERP = Setting(weight=.25)
VARIANTS = {
    "kappa": [0, 1, 2, 4],
    "length": [1, 2, 4],
    "weight": [0, .10, .25, .50],
    "lam": [0, .5, 1, 2],
}


def configs():
    defaults = [Setting(m) for m in METHODS]
    variants = [BASE._replace(**{key: val}) for key, vals in VARIANTS.items() for val in vals]
    controls = [Setting(m, lam=lam) for m in METHODS[:2] for lam in VARIANTS["lam"]]
    return list(dict.fromkeys(defaults + variants + controls))


def measurements(lam):
    """Recompute both the score and its SE from raw scans at every lambda."""
    scans = {}
    with (DATA / "hidden_wli.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["Sa_5_10_um"]:
                scans.setdefault(int(row["field"]), []).append(float(row["Sa_5_10_um"]) * 1000)

    def score(a):
        return a.mean() + lam * a.std(ddof=1)

    sweeps = {c: {} for c in CONDITIONS}
    with (DATA / "candidates.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            c = int(row["frequency_kHz"]), int(row["spot_um"])
            field, p = int(row["field"]), float(row["power_W"])
            a = np.array(scans[field])
            loo = [score(np.delete(a, i)) for i in range(len(a))]
            se = np.std(loo) * np.sqrt(len(a) - 1)
            sweeps[c][p] = Reading(field, float(score(a)), float(se))
    assert all(tuple(sorted(s)) == GRID for s in sweeps.values())
    return sweeps


def check_inputs(sweeps):
    for c, saved in load_sweeps().items():
        for p, r in saved.items():
            np.testing.assert_allclose(sweeps[c][p], r, rtol=0, atol=1e-9)


def check_protocol(sweep):
    from demo import gp_lcb
    assert replay(sweep, EXAMPLE, gp_lcb) == replay(sweep, EXAMPLE, make_policy(GRID, BASE))
    for config in configs():
        path = replay(sweep, EXAMPLE, make_policy(GRID, config))
        for n in range(3, 14):
            altered = {p: r if p in path[:n] else Reading(r.field, p + 200, 99)
                       for p, r in sweep.items()}
            again = replay(altered, EXAMPLE, make_policy(GRID, config), n - 2)
            assert again == path[:n + 1], (config, n)
    altered = sweep.copy()
    altered[EXAMPLE[0]] = altered[EXAMPLE[0]]._replace(score_nm=180)
    assert replay(altered, EXAMPLE, make_policy(GRID, BASE), 1)[-1] != 20.135


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = {lam: measurements(lam) for lam in VARIANTS["lam"]}
    check_inputs(data[1])
    check_protocol(data[1][CONDITIONS[0]])
    print("Checked default scores, hidden-label invariance and visible-score response.", flush=True)
    with (OUT / "paths.csv").open("w", newline="") as f, (OUT / "predictions.csv").open("w", newline="") as g:
        paths, predictions = csv.writer(f), csv.writer(g)
        header = ["frequency_kHz", "spot_um", *Setting._fields]
        paths.writerow(header + ["path_W", "best_W", "first_hit_extra", "ms"] +
                       [f"gap_{b}_pct" for b in range(12)])
        predictions.writerow(header + ["trial", "power_W", "mean_nm", "sd_nm", "criterion", "chosen"])
        for c in CONDITIONS:
            for setting in configs():
                sweep = data[setting.lam][c]
                def log(trial, powers, mu, sd, criteria, chosen):
                    for i, power in enumerate(powers):
                        predictions.writerow([*c, *setting, trial, power, mu[i], sd[i], criteria[i], i == chosen])

                for start in STARTS:
                    callback = log if start == EXAMPLE else None
                    t0 = perf_counter()
                    path = replay(sweep, start, make_policy(GRID, setting, callback))
                    elapsed = 1000 * (perf_counter() - t0)
                    # Only a fixed, complete path can be evaluated.
                    assert tuple(sorted(path)) == GRID
                    scores = [sweep[p].score_nm for p in path]
                    best = min(scores)
                    assert best > 0 and scores.count(best) == 1
                    gaps = 100 * (np.minimum.accumulate(scores)[2:] - best) / best
                    hit = max(0, scores.index(best) - 2)
                    paths.writerow([*c, *setting, " ".join(f"{p:.3f}" for p in path),
                                    path[scores.index(best)], hit, round(elapsed, 6), *gaps])
            f.flush()
            print(f"{c}: {len(configs()) * len(STARTS)} paths complete", flush=True)


if __name__ == "__main__":
    main()
