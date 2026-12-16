"""Visual check of all 84 measured scores before running the replay."""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
CONDITIONS = [(40, 125), (60, 125), (80, 125), (40, 140), (40, 160), (40, 200)]
INK, MUTED, BLUE, RUST = "#142e43", "#465f73", "#146d94", "#b54416"


def main():
    groups = defaultdict(list)
    with (HERE / "processed_scores.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            key = int(r["frequency_kHz"]), int(r["spot_um"])
            groups[key].append((float(r["power_W"]), float(r["score_nm"]), float(r["sd_nm"])))
    if set(groups) != set(CONDITIONS) or any(len(g) != 14 for g in groups.values()):
        raise ValueError("Rebuild the score table before plotting")

    fig, axes = plt.subplots(2, 3, figsize=(14, 8), sharex=True, sharey=True)
    fig.subplots_adjust(left=.077, right=.98, top=.754, bottom=.119, wspace=.15, hspace=.58)
    fig.text(.037, .924, "Surface quality across 14 laser powers", size=23, weight="bold", color=INK)
    fig.text(.038, .872, "Lower scores are better. Bars show one sample SD across scans of the same area.",
             color=MUTED, size=13)
    fig.supylabel("Measured score J (nm)", x=.018, y=.432, size=13, color=INK)
    fig.supxlabel("Laser power (W)", y=.033, size=13, color=INK)

    for ax, (freq, spot) in zip(axes.flat, CONDITIONS):
        rows = sorted(groups[freq, spot])
        power, score, sd = zip(*rows)
        best_power, best_score, _ = min(rows, key=lambda row: row[1])
        ax.set_title(f"{freq} kHz  /  {spot} µm", loc="left", pad=26, size=14, color=INK, weight="bold")
        ax.text(0, 1.044, f"Minimum   {best_power:.3f} W   ·   {best_score:.2f} nm",
                transform=ax.transAxes, color=RUST, size=11)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dfe7eb", linewidth=.8)
        ax.errorbar(power, score, yerr=sd, fmt="o-", lw=1.8, ms=4.8, color=BLUE,
                    ecolor="#7d9eae", elinewidth=1.2, capsize=2.4)
        ax.scatter(best_power, best_score, marker="D", s=83, color=RUST,
                   edgecolors="white", linewidths=1.3, zorder=4)
        ax.set(xlim=(8, 34), ylim=(0, 155), xticks=range(10, 31, 5), yticks=range(0, 151, 30))
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, length=0, pad=5, labelsize=10, labelbottom=True)

    fig.savefig(HERE / "measured_response.png", dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
