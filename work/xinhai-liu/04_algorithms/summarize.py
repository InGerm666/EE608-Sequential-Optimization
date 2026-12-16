"""Audit the paths and export the numbers behind each draft."""

import csv
from collections import defaultdict
from typing import NamedTuple

import numpy as np

from run_batch import (BASE, CONDITIONS, EXAMPLE, GRID, INTERP, METHODS, OUT,
                       ROOT, STARTS, VARIANTS, Setting, configs, measurements)

FIVE = ROOT / "05_convergence"
SIX = ROOT / "06_interpolation"
SEVEN = ROOT / "07_sensitivity"


class Runs(NamedTuple):
    paths: np.ndarray
    hits: np.ndarray
    gaps: np.ndarray
    times: np.ndarray


def read_runs():
    groups = defaultdict(list)
    with (OUT / "paths.csv").open() as f:
        for r in csv.DictReader(f):
            cond = int(r["frequency_kHz"]), int(r["spot_um"])
            s = Setting(r["method"], *(float(r[k]) for k in Setting._fields[1:]))
            groups[cond, s].append([*map(float, r["path_W"].split()), float(r["best_W"]),
                                    int(r["first_hit_extra"]), float(r["ms"]),
                                    *(float(r[f"gap_{i}_pct"]) for i in range(12))])
    assert set(groups) == {(c, s) for c in CONDITIONS for s in configs()}
    data = {lam: measurements(lam) for lam in VARIANTS["lam"]}
    results = {}
    for (c, s), rows in groups.items():
        a = np.array(rows)
        paths, hits, gaps = a[:, :14], a[:, 15].astype(int), a[:, 17:]
        assert np.array_equal(paths[:, :3], STARTS) and np.all(np.sort(paths) == GRID)
        # Reconstruct all prefix scores from the raw readings independent of the log.
        table = data[s.lam][c]
        scores = np.array([table[p].score_nm for p in GRID])
        best = scores.min()
        assert np.all(a[:, 14] == GRID[scores.argmin()])
        observed = scores[np.searchsorted(GRID, paths)]
        np.testing.assert_array_equal(hits, np.maximum(0, observed.argmin(axis=1) - 2))
        np.testing.assert_allclose(gaps, (np.minimum.accumulate(observed, axis=1)[:, 2:] / best - 1) * 100,
                                   atol=1e-10)
        assert sum(hits == 0) == 78
        results[c, s] = Runs(paths, hits, gaps, a[:, 16])
    return results, data


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def b90(hits):
    # Exact integer threshold: 328 of 364 starts, or 258 of 286 initial misses.
    return int(np.sort(hits)[(9 * len(hits) - 1) // 10])


def summarize(runs, data):
    curves, paired, sensitivity, example = [], [], [], []
    for c in CONDITIONS:
        label = dict(frequency_kHz=c[0], spot_um=c[1])
        for subset in ("all", "initial_miss"):
            for method in METHODS:
                r = runs[c, Setting(method)]
                mask = r.hits >= (subset == "initial_miss")
                hits = r.hits[mask]
                for b in range(12):
                    count = int((hits <= b).sum())
                    curves.append(dict(**label, method=method, subset=subset, starts=len(hits),
                                       additional_trials=b, total_trials=b+3, hit_count=count,
                                       hit_pct=100 * count / len(hits), mean_gap_pct=r.gaps[mask,b].mean(),
                                       b90_extra=b90(hits), mean_first_hit_extra=hits.mean(),
                                       median_full_replay_ms=np.median(r.times[mask])))
            raw, interp = runs[c, BASE].hits, runs[c, INTERP].hits
            mask = raw >= (subset == "initial_miss")
            assert np.array_equal(raw == 0, interp == 0)
            delta = interp[mask] - raw[mask]
            paired.append(dict(**label, subset=subset, starts=len(delta), precision_fraction=INTERP.weight,
                               faster=sum(delta < 0), tied=sum(delta == 0), slower=sum(delta > 0),
                               mean_extra_change=delta.mean(), plain_b90=b90(raw[mask]),
                               interp_b90=b90(interp[mask])))
            for key, values in VARIANTS.items():
                for v in values:
                    s = BASE._replace(**{key: v})
                    y = data[s.lam][c]
                    best = min(GRID, key=lambda p: y[p].score_nm)
                    def budget(config):
                        h = runs[c, config].hits
                        return b90(h[h >= (subset == "initial_miss")])
                    sensitivity.append(dict(**label, subset=subset, starts=int(mask.sum()),
                                            parameter=key, value=v, best_power_W=best,
                                            best_field=y[best].field, lcb_b90=budget(s),
                                            highest_b90=budget(Setting(METHODS[0], lam=s.lam)),
                                            bisection_b90=budget(Setting(METHODS[1], lam=s.lam))))
        assert np.array_equal(runs[c, Setting("GP-Mean")].paths, runs[c, Setting(kappa=0)].paths)
    for s in (BASE, INTERP):
        c = CONDITIONS[0]
        idx = STARTS.index(EXAMPLE)
        r = runs[c, s]
        for t, p in enumerate(r.paths[idx], 1):
            example.append(dict(precision_fraction=s.weight, total_trial=t, power_W=p,
                                score_nm=data[1][c][p].score_nm, first_hit=(t == r.hits[idx]+3)))
    write(FIVE / "05_convergence.csv", curves)
    write(SIX / "06_interpolation.csv", paired)
    write(SIX / "06_example.csv", example)
    write(SEVEN / "07_sensitivity.csv", sensitivity)


if __name__ == "__main__":
    summarize(*read_runs())
