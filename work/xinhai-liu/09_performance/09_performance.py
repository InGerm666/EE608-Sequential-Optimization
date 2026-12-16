"""Compare six full-grid policies at eight total trials on the same starting triples."""

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "04_algorithms"))
from run_batch import CONDITIONS, GRID, METHODS, STARTS, Setting, make_policy, measurements, replay

STEM = "09_performance"
EXTRA = 5
INK, GRAY, RULE = "#102f43", "#425e70", "#d5e1e7"
TEAL, BLUE = "#00756e", "#577b98"


def compare():
    """Run each strategy with real measurements only. Score the path after replay."""
    sweeps = measurements(lam=1)
    rows = []
    for method in METHODS:
        hits, gaps = [], []
        for condition in CONDITIONS:
            sweep = sweeps[condition]
            paths = [replay(sweep, start, make_policy(GRID, Setting(method)), EXTRA)
                     for start in STARTS]
            assert all(len(set(path)) == 3 + EXTRA for path in paths)
            target = min(r.score_nm for r in sweep.values())
            best = np.array([min(sweep[p].score_nm for p in path) for path in paths])
            hits.append(int(np.sum(best == target)))
            gaps.extend(100 * (best - target) / target)

        worst = int(np.argmin(hits))
        freq, spot = CONDITIONS[worst]
        rows.append(dict(method=method, initial_trials=3, additional_trials=EXTRA,
                         total_trials=3 + EXTRA, conditions=len(CONDITIONS),
                         starts_per_condition=len(STARTS), runs=len(gaps),
                         hits=sum(hits), hit_pct=100 * sum(hits) / len(gaps),
                         mean_gap_pct=float(np.mean(gaps)), worst_frequency_kHz=freq,
                         worst_spot_um=spot, worst_hits=hits[worst],
                         worst_hit_pct=100 * hits[worst] / len(STARTS)))
    return sorted(rows, key=lambda row: -row["hit_pct"])


def draw(rows):
    leader = rows[0]
    assert leader["method"] == "GP-LCB"
    assert leader["worst_hit_pct"] == max(r["worst_hit_pct"] for r in rows)
    assert leader["mean_gap_pct"] == min(r["mean_gap_pct"] for r in rows)
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                         "svg.hashsalt": STEM, "svg.fonttype": "none"})
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    fig.text(.045, .94, "09    /    ALGORITHM PERFORMANCE", color=TEAL, fontsize=12, weight="bold")
    fig.text(.045, .872, "GP-LCB leads on all three measures after eight trials",
             fontsize=26, weight="bold")
    fig.text(.045, .819, "Six conditions, 364 starting triples each. Every method uses the same 2,184 starts and gets five additional trials.",
             color=GRAY, fontsize=13)
    fields = [("hit_pct", "Overall hit rate", "Higher is better", 100, 2),
              ("mean_gap_pct", "Mean quality gap", "Lower is better", 4, 3),
              ("worst_hit_pct", "Lowest hit rate", "Worst of six conditions", 100, 2)]
    names = {"Highest power": "Highest power first", "Bisection": "Adaptive bisection"}
    for j, (key, title, note, limit, digits) in enumerate(fields):
        x0 = .222 + j * .261
        fig.text(x0, .72, title, weight="bold", size=15)
        fig.text(x0, .682, note, color=GRAY, size=11.5)
        ax = fig.add_axes([x0, .198, .175, .45])
        ax.set(ylim=(5.5, -.5), xlim=(0, limit))
        ax.spines[:].set_visible(False)
        ax.set_yticks([])
        ax.set_xticks([0, limit/2, limit], ["0", f"{limit/2:g}%", f"{limit}%"])
        ax.tick_params(length=0, colors=GRAY, pad=7, labelsize=10.5)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color=RULE, lw=.9)
        for i, row in enumerate(rows):
            color = TEAL if i == 0 else BLUE
            value = row[key]
            if i == 0:
                ax.axhspan(-.42, .42, xmin=-1.04 if j == 0 else -.15,
                           xmax=1.38, color="#e4f4ef", lw=0, zorder=-1, clip_on=False)
            ax.barh(i, value, height=.36, color=color)
            ax.text(1.324, i, f"{value:.{digits}f}%", transform=ax.get_yaxis_transform(),
                    ha="right", va="center", size=12.7, weight="bold" if i == 0 else "normal",
                    color=TEAL if i == 0 else INK)
            if j == 0:
                ax.text(-1.01, i, names.get(row["method"], row["method"]),
                        transform=ax.get_yaxis_transform(), va="center", size=13,
                        color=TEAL if i == 0 else INK, weight="bold" if i == 0 else "normal")
    fig.text(.045, .72, "Search method", size=15, weight="bold")
    fig.text(.045, .682, "Ranked by hit rate", color=GRAY, size=11.5)
    fig.text(.045, .099, f"GP-LCB found the best measured power in {leader['hits']:,} of {leader['runs']:,} runs. "
             f"Its lowest hit rate was {leader['worst_hit_pct']:.2f}% at {leader['worst_frequency_kHz']} kHz / {leader['worst_spot_um']} µm.",
             size=13, weight="bold")
    fig.text(.045, .044, "A hit means finding the lowest of 14 measured scores. The gap is the percentage by which the best score found exceeds that minimum.",
             color=GRAY, size=11.5)
    for ext in ("png", "svg"):
        fig.savefig(HERE / f"{STEM}.{ext}", dpi=135, metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    results = compare()
    with (HERE / f"{STEM}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    draw(results)
