"""Figure 01 - Response: where does more power stop helping?

Plots the measured score J against laser power for all six operating
conditions (full sweep). This figure only describes the problem; no search
policy ever sees these values.

Self-contained: reads only data/, so it can later be promoted to
final/code/01_response.py by changing OUT.

Run from the repository root:
    .venv\\Scripts\\python.exe work\\yi-lu\\fig01_response.py
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data"
OUT = REPO / "work/yi-lu/out"          # later: final/figures and final/tables
STEM = "01_response"

LAMBDA = 1.0                           # J = mean + LAMBDA * sample SD
BAND = "Sa_5_10_um"                    # 5-10 um spatial wavelength band, in um
MAIN = (40, 125)                       # main case: 40 kHz, 125 um
N_BOOT = 5000                          # bootstrap resamples for P(best)
SEED = 0
P_LABEL_MIN = 0.10                     # label powers that are best in >= 10% of resamples

# Colours: reference palette slots 1-2 (validated pair), text and grid inks.
SERIES = "#257de0"
BEST = "#f47230"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"


def load_areas():
    """One record per processed area: settings plus mean, SD and score in nm."""
    areas = {}
    with open(DATA / "candidates.csv", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            areas[row["field"]] = {
                "field": int(row["field"]),
                "frequency_kHz": int(row["frequency_kHz"]),
                "spot_um": int(row["spot_um"]),
                "power_W": float(row["power_W"]),
                "readings": [],
            }
    with open(DATA / "hidden_wli.csv", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row[BAND]:                                   # skip empty readings
                areas[row["field"]]["readings"].append(float(row[BAND]) * 1000)  # um -> nm
    for a in areas.values():
        r = np.array(a["readings"])
        a["n_readings"] = len(r)
        a["mean_nm"] = r.mean()
        a["sd_nm"] = r.std(ddof=1)                          # sample SD (n - 1)
        a["score_nm"] = a["mean_nm"] + LAMBDA * a["sd_nm"]
    return sorted(areas.values(), key=lambda a: (a["frequency_kHz"], a["spot_um"], a["power_W"]))


def by_condition(areas):
    groups = {}
    for a in areas:
        groups.setdefault((a["frequency_kHz"], a["spot_um"]), []).append(a)
    return groups


def add_p_best(groups, rng):
    """Bootstrap: resample the scans of every area with replacement, recompute J,
    and record how often each power has the lowest J in its condition."""
    for rows in groups.values():
        J = np.empty((N_BOOT, len(rows)))
        for k, a in enumerate(rows):
            r = np.array(a["readings"])
            s = r[rng.integers(0, len(r), size=(N_BOOT, len(r)))]
            J[:, k] = s.mean(axis=1) + LAMBDA * s.std(axis=1, ddof=1)
        p_best = np.bincount(J.argmin(axis=1), minlength=len(rows)) / N_BOOT
        for a, p in zip(rows, p_best):
            a["p_best"] = p


def write_table(groups, path):
    cols = ["frequency_kHz", "spot_um", "field", "power_W", "n_readings",
            "mean_nm", "sd_nm", "score_nm", "lowest_in_condition", "p_best_bootstrap"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for rows in groups.values():
            best = min(rows, key=lambda a: a["score_nm"])
            for a in rows:
                w.writerow([a["frequency_kHz"], a["spot_um"], a["field"], f"{a['power_W']:.3f}",
                            a["n_readings"], f"{a['mean_nm']:.2f}", f"{a['sd_nm']:.2f}",
                            f"{a['score_nm']:.2f}", int(a is best), f"{a['p_best']:.4f}"])


def plot(groups, png, svg):
    plt.rcParams.update({"font.size": 11, "axes.edgecolor": TEXT_2, "axes.labelcolor": TEXT,
                         "xtick.color": TEXT_2, "ytick.color": TEXT_2, "text.color": TEXT})
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.2), sharex=True, sharey=True)
    for ax, (cond, rows) in zip(axes.flat, groups.items()):
        p = np.array([a["power_W"] for a in rows])
        j = np.array([a["score_nm"] for a in rows])
        s = np.array([a["sd_nm"] for a in rows])
        ax.errorbar(p, j, yerr=s, color=SERIES, lw=1.6, marker="o", ms=5,
                    elinewidth=1, ecolor=SERIES, alpha=0.9, capsize=2.5, zorder=2)
        k = int(j.argmin())
        ax.plot(p[k], j[k], marker="D", ms=10, color=BEST, mec="white", mew=1.5, zorder=3)
        pb = np.array([a["p_best"] for a in rows])
        for i in np.flatnonzero(pb >= P_LABEL_MIN):
            above = i == k                                  # best: label above; contender: below
            if not above:                                   # close contender: hollow ring
                ax.plot(p[i], j[i], marker="o", ms=11, mfc="none", mec=BEST, mew=2, zorder=3)
            ax.annotate(f"{pb[i]:.0%}", (p[i], j[i] + s[i] if above else j[i] - s[i]),
                        xytext=(0, 4 if above else -5), textcoords="offset points",
                        ha="center", va="bottom" if above else "top",
                        fontsize=10, fontweight="bold", color=TEXT, zorder=4)
        title = f"{cond[0]} kHz, {cond[1]} µm"
        if cond == MAIN:
            title += "  (main case)"
        ax.set_title(title, fontsize=12, fontweight="bold" if cond == MAIN else "normal", loc="left")
        ax.set_title(f"best {p[k]:.3f} W\nJ = {j[k]:.1f} nm", fontsize=10, color=TEXT, loc="right")
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    for ax in axes[1]:
        ax.set_xlabel("Laser power (W)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Score J (nm), lower is better")
    axes[0, 0].set_ylim(0, None)
    fig.suptitle("Where does more power stop helping?  Measured score vs laser power, six conditions",
                 x=0.01, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.01, 0.012,
             "Each point is one processed area: J = mean + 1 sample SD of its 3-7 Sa readings "
             "(5-10 µm band), in nm. Error bars: ±1 sample SD. Orange diamond: lowest J in each "
             "condition.\nPercent: share of 5,000 bootstrap resamples (scans resampled within each "
             "area) in which that power has the lowest J; shown when at least 10%. Orange ring: "
             "close contender.\nFull sweep, never shown to a search policy.",
             fontsize=9, color=TEXT_2, ha="left", linespacing=1.5)
    fig.tight_layout(rect=(0, 0.075, 1, 0.97))
    fig.savefig(png, dpi=200)
    fig.savefig(svg)
    return fig, axes


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    areas = load_areas()
    groups = by_condition(areas)
    add_p_best(groups, np.random.default_rng(SEED))
    write_table(groups, OUT / f"{STEM}.csv")
    fig, axes = plot(groups, OUT / f"{STEM}.png", OUT / f"{STEM}.svg")

    # Checks from prompts/01_response.md
    main_rows = groups[MAIN]
    main_best = min(main_rows, key=lambda a: a["score_nm"])
    ylims = {ax.get_ylim() for ax in axes.flat}
    checks = {
        "6 conditions x 14 powers = 84 points": len(groups) == 6
        and all(len(r) == 14 for r in groups.values()) and len(areas) == 84,
        "Main case lowest score at 21.970 W": round(main_best["power_W"], 3) == 21.970,
        "Same y-axis for all panels": len(ylims) == 1,
        "Bootstrap P(best) sums to 1 in every condition": all(
            abs(sum(a["p_best"] for a in r) - 1) < 1e-9 for r in groups.values()),
    }
    for name, ok in checks.items():
        print(f"[{'pass' if ok else 'FAIL'}] {name}")
    for cond, rows in groups.items():
        top = sorted(rows, key=lambda a: -a["p_best"])[:2]
        print(f"  P(best) {cond[0]} kHz/{cond[1]} um: "
              + ", ".join(f"{a['power_W']:.3f} W {a['p_best']:.0%}" for a in top))
    print(f"Total valid readings: {sum(a['n_readings'] for a in areas)}")
    print(f"Saved {STEM}.png, .svg and .csv to {OUT}")


if __name__ == "__main__":
    main()
