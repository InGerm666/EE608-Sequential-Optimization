"""Draw the slide figure from the three saved tables. No model fitting or data queries."""
import csv
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "local_bo"
os.environ.setdefault("MPLCONFIGDIR", str(OUT / ".mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

INK, GRAY, TEAL = "#112D45", "#415F72", "#006C65"
BAND, ORANGE, RULE = "#D1EEE8", "#B84913", "#DCE6EB"


def panel(ax, row, curves):
    curve = curves[curves["trials"] == int(row["trials"])]
    x = curve["power_W"]
    measured = np.fromstring(row["observed_W"], sep=" ")
    scores = np.fromstring(row["observed_J_nm"], sep=" ")
    ax.fill_between(x, curve["lower_nm"], curve["upper_nm"], color=BAND)
    ax.plot(x, curve["mean_nm"], color=TEAL, lw=2.4)
    ax.plot(x, curve["lower_nm"], color=TEAL, ls="--", lw=1.3)
    ax.scatter(measured, scores, s=68, color=INK, edgecolor="white", zorder=4)
    ax.scatter(float(row["gp_min_W"]), float(row["gp_min_nm"]), s=130,
               facecolor="white", edgecolor=TEAL, lw=2.4, zorder=5)
    if row["next_recorded_W"]:
        q = float(row["next_recorded_W"])
        ax.axvline(q, color=ORANGE, lw=1.5, ls=":")
        ax.scatter(q, curve["lower_nm"][x == q], marker="D", color=ORANGE, s=48, zorder=5)
        ax.text(q, 48.5, f"Next test\n{q:.3f} W", ha="center", color=ORANGE,
                fontsize=12, weight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=3))
    else:
        ax.annotate(f"{scores[-1]:.2f} nm", (measured[-1], scores[-1]), xytext=(9, -4),
                    textcoords="offset points", color=INK, weight="bold", fontsize=11)

    ax.set_title(f"{row['trials']} trials", loc="left", fontsize=16, weight="bold", color=INK, pad=14)
    ax.set_title(f"Predicted best  {float(row['gp_min_W']):.3f} W", loc="right",
                 fontsize=12.5, color=TEAL, pad=14)
    ax.set(xlim=(x.min()-.38, x.max()+.38), ylim=(20,55), xticks=range(17,24,2))
    ax.set_xlabel("Power (W)", color=GRAY, fontsize=11.5)
    ax.grid(axis="y", color=RULE)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=GRAY, pad=5, labelsize=11)
    ax.spines[:].set_visible(False)
    best = float(row["best_measured_W"])
    value = float(row["best_J_nm"])
    ax.text(.5, -.294, f"Best measured   {best:.3f} W  ·  {value:.2f} nm",
            transform=ax.transAxes, ha="center", color=INK, fontsize=12, weight="bold")


def budget_chart(fig, rows):
    trial7 = next(row for row in rows if row["total_budget"] == "7")
    count, n = trial7["measured_hits"], trial7["eligible_starts"]
    fig.text(.044, .208, f"By trial 7, {count} of {n} searches had tested 21.970 W",
             color=INK, weight="bold", size=14.5)
    fig.text(.044, .155, "We counted starts that spanned the best recorded power and left it",
             color=GRAY, size=12)
    fig.text(.044, .122, "untested. All searches used the same 14 areas on one steel plate.",
             color=GRAY, size=12)
    fig.text(.044, .060, "Counts include the first three trials.", size=11, color=GRAY)
    ax = fig.add_axes([.55, .083, .43, .122])
    ax.set(xlim=(-.55, len(rows)-.45), ylim=(0, 1))
    ax.set_axis_off()
    for i, row in enumerate(rows):
        fraction = float(row["hit_pct"]) / 100
        ax.bar(i, 1, width=.64, color="#EBF1F3")
        ax.bar(i, fraction, width=.64, color=TEAL)
        ax.text(i, 1.08, f"{fraction:.1%}", fontsize=12, weight="bold", color=INK, ha="center")
        ax.text(i, -.30, f"By trial {row['total_budget']}", fontsize=11, color=GRAY, ha="center")


def main():
    with (OUT / "trace.csv").open() as f:
        trace = list(csv.DictReader(f))
    with (OUT / "hits.csv").open() as f:
        hits = list(csv.DictReader(f))
    curves = np.genfromtxt(OUT / "curves.csv", names=True, delimiter=",")
    plt.rcParams.update({"svg.hashsalt": "local-bo", "font.family": "DejaVu Sans"})
    fig, axes = plt.subplots(1, len(trace), figsize=(16, 9), sharey=True)
    fig.subplots_adjust(left=.06, right=.98, bottom=.405, top=.746, wspace=.14)
    fig.text(.036, .93, "Local Bayesian optimization of laser power", size=22, weight="bold", color=INK)
    fig.text(.037, .874, "40 kHz   ·   125 µm spot   ·   Lower scores are better",
             color=GRAY, fontsize=13)
    symbols = [Line2D([], [], marker="o", ls="none", ms=8, color=INK, label="Measured score"),
               Line2D([], [], color=TEAL, lw=2.4, label="GPR mean"),
               Line2D([], [], marker="o", ms=9, lw=0, mfc="white", mec=TEAL, mew=2, label="Predicted minimum"),
               Patch(color=BAND, label="Mean ± 2 SD"),
               Line2D([], [], color=TEAL, ls="--", lw=1.5, label="Lower bound"),
               Line2D([], [], marker="D", ls="none", ms=7, color=ORANGE, label="Next grid test")]
    fig.legend(handles=symbols, ncol=3, loc="upper right", bbox_to_anchor=(.985, .965),
               frameon=False, labelcolor=INK, columnspacing=1.5, labelspacing=.85, fontsize=11.5)
    for ax, row in zip(axes, trace):
        panel(ax, row, curves)
    axes[0].set_ylabel("Score J (nm)", color=GRAY, fontsize=12)
    fig.add_artist(Line2D([.038,.98], [.264,.264], lw=1.4, color=RULE, transform=fig.transFigure))
    budget_chart(fig, hits)
    fig.savefig(OUT / "local_bo.png", dpi=180)
    fig.savefig(OUT / "local_bo.svg", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
