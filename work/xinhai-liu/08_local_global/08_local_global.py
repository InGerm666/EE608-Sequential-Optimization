"""Compare local and full-grid GP-LCB on paired starts using only the two input CSVs."""

import csv
from itertools import combinations
from math import comb
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "data"
CONDITIONS = [(40, 125), (60, 125), (80, 125), (40, 140), (40, 160), (40, 200)]
POWERS = tuple(round(9.125 + 1.835 * i, 3) for i in range(14))
STARTS = tuple(combinations(range(14), 3))
STEM = "08_local_global"
BUDGET = 5  # 3 initial trials plus 5 additional, matching the team's 8-trial example.


def load():
    scans = {}
    with (DATA / "hidden_wli.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["Sa_5_10_um"]:
                scans.setdefault(int(row["field"]), []).append(1000 * float(row["Sa_5_10_um"]))

    def score(values):
        return values.mean() + values.std(ddof=1)

    data = {c: {} for c in CONDITIONS}
    with (DATA / "candidates.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            c = int(row["frequency_kHz"]), int(row["spot_um"])
            p, field = float(row["power_W"]), int(row["field"])
            a = np.array(scans[field])
            loo = [score(np.delete(a, i)) for i in range(len(a))]
            se = np.sqrt(len(a) - 1) * np.std(loo)
            assert p not in data[c] and len(a) >= 3
            data[c][p] = (score(a), se, field)
    assert all(tuple(sorted(group)) == POWERS for group in data.values())
    return {c: tuple(group[p] for p in POWERS) for c, group in data.items()}


# Matern 5/2 with a length scale of two grid steps. This matrix uses no labels.
grid = np.arange(len(POWERS))
distance = np.sqrt(5) * np.abs(np.subtract.outer(grid, grid)) / 2
KERNEL = (1 + distance + distance**2 / 3) * np.exp(-distance)


def choose(seen, candidates):
    """Both policies fit the same GP using only revealed scores and jackknife errors."""
    x = list(seen)
    y, se = np.array(list(seen.values())).T
    scale = max(y.std(), 1e-8)
    K = KERNEL[np.ix_(x, x)] + np.diag((se / scale)**2 + 1e-6)
    cross = KERNEL[np.ix_(x, candidates)]
    weights = np.linalg.solve(K, cross)
    mean = y.mean() + (y - y.mean()) @ weights
    sd = scale * np.sqrt(np.maximum(0, 1 - (cross * weights).sum(axis=0)))
    return candidates[int(np.argmin(mean - 2 * sd))]


def replay(sweep, start, local):
    """Stop on exhaustion. The starting interval stays fixed throughout local search."""
    domain = range(min(start), max(start) + 1) if local else range(len(POWERS))
    seen = {i: sweep[i][:2] for i in start}
    while remaining := [i for i in domain if i not in seen]:
        nxt = choose(seen, remaining)
        seen[nxt] = sweep[nxt][:2]
    return tuple(seen)


def compare(condition, sweep):
    paths = [[replay(sweep, start, local) for start in STARTS] for local in (True, False)]
    # Compute targets, subsets and first hits only after fixing all search paths.
    y = np.array([row[0] for row in sweep])
    target = int(y.argmin())
    assert np.sum(y == y.min()) == 1
    inside = np.array([min(s) <= target <= max(s) for s in STARTS])
    missed = np.array([target not in s for s in STARTS])
    excluded = comb(target, 3) + comb(len(POWERS) - target - 1, 3)
    assert inside.sum() == len(STARTS) - excluded and missed.sum() == 286
    assert all(set(p) == set(range(min(s), max(s)+1)) for p, s in zip(paths[0], STARTS))
    assert all(sorted(p) == list(range(14)) for p in paths[1])
    rows = []
    for subset, mask in (("all", np.ones(len(STARTS), bool)), ("initial_miss", missed),
                         ("bracketed_miss", missed & inside), ("excluded", ~inside)):
        if not mask.any():
            continue
        for b in range(12):
            row = dict(frequency_kHz=condition[0], spot_um=condition[1], subset=subset,
                       starts=int(mask.sum()), best_W=POWERS[target], best_field=sweep[target][2],
                       additional_budget=b, total_budget=b+3, reachable=int(inside[mask].sum()),
                       local_ceiling_pct=100 * inside[mask].mean())
            for name, group in zip(("local", "global"), paths):
                # A stopped path retains the best real measurement without new queries.
                prefixes = [p[:3+b] for p, keep in zip(group, mask) if keep]
                hits = sum(target in p for p in prefixes)
                row[name + "_hits"] = hits
                row[name + "_pct"] = 100 * hits / len(prefixes)
                row[name + "_mean_trials_used"] = np.mean([len(p) for p in prefixes])
                row[name + "_mean_gap_pct"] = 100 * np.mean([min(y[i] for i in p)/y[target]-1
                                                              for p in prefixes])
            if b == 11:
                assert row["local_hits"] == row["reachable"] and row["global_hits"] == row["starts"]
            rows.append(row)
    return rows


def draw(rows):
    ink, muted, gridline = "#102f43", "#475e70", "#dde6eb"
    local, global_ = "#b64b1a", "#00736e"
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink,
                         "svg.hashsalt": STEM, "svg.fonttype": "none"})
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    fig.text(.045, .945, "08    /    LOCAL VS GLOBAL SEARCH", size=12, weight="bold", color=global_)
    fig.text(.045, .88, "Global search exceeds 95% hits in every condition by trial 8",
             size=23, weight="bold")
    fig.text(.045, .828, "Each comparison uses the same 364 starting triples. A hit means measuring the best of 14 recorded powers.",
             color=muted, size=13)
    handles = [
        Line2D([], [], color=global_, marker="o", lw=2.8, label="Global GP-LCB   /   All 14 powers"),
        Line2D([], [], color=local, marker="s", lw=2.8, label="Local GP-LCB   /   Initial interval only"),
        Line2D([], [], color=local, ls=(0, (2, 3)), lw=1.7, label="Local ceiling   /   Starts covering the optimum"),
    ]
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(.04, .768),
               frameon=False, fontsize=12, ncol=3, handlelength=2.7, columnspacing=2.4)
    for i, c in enumerate(CONDITIONS):
        data = [r for r in rows if r["subset"] == "all" and
                (r["frequency_kHz"], r["spot_um"]) == c and r["additional_budget"] <= BUDGET]
        last = data[-1]
        left = .071 + .307*(i % 3)
        bottom = .453 if i < 3 else .137
        ax = fig.add_axes((left, bottom, .226, .209))
        ax.set_title(f"{c[0]} kHz / {c[1]} µm", loc="left", size=14, color=ink, pad=10, weight="bold")
        ax.set_title(f"Best   {last['best_W']:.3f} W", loc="right", size=11.5, color=muted, pad=10)
        ax.spines[:].set_visible(False)
        ax.set(xticks=range(6), xlim=(-.10, 5.08), yticks=range(0, 101, 25), ylim=(0, 105))
        ax.tick_params(length=0, labelsize=11, colors=muted, pad=5)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=gridline, lw=.85)
        ax.axhline(last["local_ceiling_pct"], color=local, ls=(0,(2,3)), lw=1.5, alpha=.85)
        if i % 3 == 0:
            ax.set_ylabel("Hit rate (%)", size=12, color=muted, labelpad=9)
        for name, color, marker in [("local", local, "s"), ("global", global_, "o")]:
            y = [r[name + "_pct"] for r in data]
            ax.plot(range(len(data)), y, marker=marker, color=color, markersize=6.8, lw=2.6,
                    markeredgecolor="white", markeredgewidth=.9, clip_on=False)
            ax.annotate(f"{y[-1]:.1f}%", (BUDGET, y[-1]), xytext=(9, 0), textcoords="offset points",
                        color=color, size=11.7, weight="bold", va="center", annotation_clip=False)
    fig.text(.5, .067, "Additional trials allowed  (total budget = 3 initial measurements + additional trials)",
             color=ink, size=13, ha="center")
    fig.text(.5, .021, "If the interval runs out of candidates, local search keeps its best measurement. Both methods use κ = 2 and the same GP fit.",
             color=muted, size=11.5, ha="center")
    for ext in ("png", "svg"):
        fig.savefig(HERE / f"{STEM}.{ext}", dpi=135, metadata={"Date": None})
    plt.close(fig)


def experiment():
    data = load()
    rows = [r for c in CONDITIONS for r in compare(c, data[c])]
    with (HERE / (STEM + ".csv")).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    draw(experiment())
