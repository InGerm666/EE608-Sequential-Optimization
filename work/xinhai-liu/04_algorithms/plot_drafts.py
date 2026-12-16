"""Render the three exploratory figures and an appendix from their small CSV tables."""

import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap

from summarize import FIVE, SIX, SEVEN, CONDITIONS, METHODS, VARIANTS

INK, MUTED, GRID = "#122f43", "#435f73", "#dbe4ea"
TEAL, RUST = "#00786f", "#b6461b"
COLORS = ["#b2491f", "#62727e", "#9065ab", "#00756c", "#2355b6", "#bc3870"]
MARKS = ["s", "v", "^", "o", "D", "P"]
LINES = ["-", "--", "-.", "-", "--", "-"]
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":12, "text.color":INK,
                     "axes.labelcolor":MUTED, "xtick.color":MUTED, "ytick.color":MUTED,
                     "svg.fonttype":"none", "svg.hashsalt":"ee608"})


def table(path):
    with path.open(encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("subset", "all") == "all"]


def condition(row):
    return int(row["frequency_kHz"]), int(row["spot_um"])


def canvas(number, title, sub, size=(16, 9)):
    fig = plt.figure(figsize=size, facecolor="white")
    fig.text(.047, .943, number, color=TEAL, fontsize=12, weight="bold")
    fig.text(.047, .886, title, fontsize=24, weight="bold")
    fig.text(.047, .839, sub, fontsize=13, color=MUTED)
    return fig


def save(fig, folder, stem):
    fig.savefig(folder / (stem + ".png"), dpi=135)
    fig.savefig(folder / (stem + ".svg"), metadata={"Date":None})
    plt.close(fig)


def legend(fig):
    handles = [Line2D([], [], color=c, marker=m, lw=2.3, ls=l, markersize=6)
               for c, m, l in zip(COLORS, MARKS, LINES)]
    fig.legend(handles, METHODS, ncol=6, loc="center", bbox_to_anchor=(.5,.788),
               frameon=False, fontsize=12, columnspacing=2.1)


def convergence(ax, rows, key, ymax, cutoff=False):
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID)
    ax.tick_params(length=0, pad=6, labelsize=10)
    ax.set(xticks=range(12), xlim=(-.18, 11.18), ylim=(-ymax*.03, ymax*1.04))
    if cutoff:
        ax.axhline(90, color=MUTED, ls=(0, (3, 3)), lw=1.1)
        ax.text(10.95, 86, "90%", color=MUTED, ha="right", va="top", fontsize=10)
    for i, name in enumerate(METHODS):
        vals = np.array([float(r[key]) for r in rows if r["method"] == name]).reshape(-1, 12)
        ax.plot(range(12), vals.mean(axis=0), color=COLORS[i], lw=2 if i != 3 else 2.7,
                ls=LINES[i], marker=MARKS[i], ms=4.8, zorder=5 if i == 3 else 3)


def figure05():
    rows = table(FIVE / "05_convergence.csv")
    main = [r for r in rows if condition(r) == CONDITIONS[0]]
    fig = canvas("05    /    CONVERGENCE", "GP-LCB, EI and two-step EI reach 90% in five extra trials",
                 "Each run starts with three real measurements. A hit means finding the lowest measured score among 14 powers.")
    legend(fig)
    for x, subset, label in [(.085, main, "40 kHz / 125 µm    ·    364 starts"),
                             (.566, rows, "All six conditions    ·    2,184 runs per method")]:
        fig.text(x, .724, label, fontsize=14, weight="bold")
        for y, key, metric, limit in [(.438, "hit_pct", "Hit rate (%)", 100),
                                      (.118, "mean_gap_pct", "Mean quality gap (%)", 50)]:
            ax = fig.add_axes((x,y,.389,.251))
            convergence(ax, subset, key, limit, limit == 100)
            ax.set_ylabel(metric, labelpad=8)
            if limit == 50:
                ax.set_xlabel("Additional trials", labelpad=6)
    fig.text(.047, .016, "Total trials = 3 + additional trials.   Gap = 100 × (recommended score − minimum score) / minimum score.   Lower gap is better.",
             color=MUTED, fontsize=11)
    save(fig, FIVE, "05_convergence")

    fig = canvas("05    /    CONDITION DETAIL", "Highest power first leads in four conditions and ties in one",
                 "Each condition uses the same 364 starts per method. Dashed horizontal lines mark the 90% hit threshold.", (17, 13))
    legend(fig)
    for i, c in enumerate(CONDITIONS):
        subset = [r for r in rows if condition(r) == c]
        x, top = .074 + (i % 3)*.318, .738 - (i // 3)*.376
        fig.text(x, top, f"{c[0]} kHz / {c[1]} µm", size=14, weight="bold")
        budgets = [int(r["b90_extra"]) for r in subset if r["additional_trials"] == "0"]
        fig.text(x+.265, top, f"Fastest to 90%: +{min(budgets)}", ha="right", color=MUTED, size=10.5)
        for offset, key, metric, limit in [(.15, "hit_pct", "Hit rate (%)", 100),
                                            (.303, "mean_gap_pct", "Mean gap (%)", 90)]:
            ax = fig.add_axes((x,top-offset,.265,.128))
            convergence(ax, subset, key, limit, limit == 100)
            if i % 3 == 0:
                ax.set_ylabel(metric, size=11)
            if limit == 100:
                ax.set_xticklabels([])
            else:
                ax.set_xlabel("Additional trials", size=11)
    save(fig, FIVE, "05_by_condition")


def figure06():
    paired = table(SIX / "06_interpolation.csv")
    fig = canvas("06    /    ONE-TIME INTERPOLATION", "Interpolation costs 0.64 extra trials on average in the main case",
                 "Each bar groups 364 paired starts by whether GP-LCB with virtual points found the minimum earlier, at the same trial or later.")
    ax = fig.add_axes((.047, .371, .91, .415))
    ax.set(xlim=(0, 100), ylim=(-.6, 6.25))
    ax.axis("off")
    colors = [TEAL, "#dce5ea", RUST]
    for x, label in [(0,"Frequency / spot"), (18,"Paired outcomes"), (78,"Faster"), (84,"Tied"), (90,"Slower"), (99,"Δ trials")]:
        ax.text(x, 5.82, label, weight="bold", fontsize=11.5, ha="left" if x < 70 else "right")
    for i, r in enumerate(paired):
        y = 5 - i
        freq, spot = condition(r)
        ax.text(0, y, f"{freq} kHz / {spot} µm", va="center", weight="bold" if i == 0 else "normal")
        left = 18
        for j, k in enumerate(("faster","tied","slower")):
            n = int(r[k])
            width = 52*n/364
            ax.barh(y, width, left=left, height=.64, color=colors[j])
            left += width
            ax.text(78+6*j, y, str(n), ha="right", va="center", color=[TEAL,MUTED,RUST][j], weight="bold")
        diff = float(r["mean_extra_change"])
        ax.text(99, y, f"{diff:+.2f}", ha="right", va="center", color=TEAL if diff < 0 else RUST, weight="bold")
    fig.text(.047,.337,"Δ trials = mean additional trials with interpolation minus baseline. Negative values indicate fewer trials.",
             color=MUTED, size=11.5)
    ex = table(SIX / "06_example.csv")
    seqs = [[r for r in ex if float(r["precision_fraction"]) == w] for w in (0,.25)]
    assert [r["power_W"] for r in seqs[0]] == [r["power_W"] for r in seqs[1]]
    fig.text(.047,.268,"Example of a tie    /    40 kHz, 125 µm", weight="bold", size=15)
    fig.text(.047,.227,"Both searches follow the same path. The first eight measurements are shown below.", color=MUTED)
    row = fig.add_axes((.047,.079,.91,.122))
    row.set(xlim=(0,8), ylim=(0,1))
    row.axis("off")
    for i, r in enumerate(seqs[0][:8]):
        fill = "#ebf0f4" if i < 3 else "#eef6f6" if i < 7 else TEAL
        row.add_patch(Rectangle((i,0),.966,1,color=fill, lw=0))
        label = f"Start {i+1}" if i < 3 else f"Trial {i+1}" if i < 7 else "Trial 8  /  Hit"
        row.text(i+.483,.69,label, color=MUTED if i<7 else "white", ha="center", size=11)
        row.text(i+.483,.25,f"{float(r['power_W']):.3f} W",weight="bold",ha="center",color=INK if i<7 else "white")
    fig.text(.047,.028,"Virtual midpoints use 25% of the lowest starting precision. They stay fixed after trial 3 and never count as measurements.",color=MUTED, size=11)
    save(fig, SIX, "06_interpolation")


def figure07():
    rows = table(SEVEN / "07_sensitivity.csv")
    lookup = {(condition(r),r["parameter"],float(r["value"])):r for r in rows}
    fig = canvas("07    /    SENSITIVITY", "Increasing the GP length scale from 2 to 4 saves trials in five conditions",
                 "Cells show additional trials to reach 90% hits across 364 starts. Fewer is better. Each group varies one GP-LCB setting.")
    ax = fig.add_axes((.04, .142, .922, .657))
    ax.set(xlim=(0, 11), ylim=(-.4, 17.5))
    ax.axis("off")
    cmap = LinearSegmentedColormap.from_list("cost",["#006e66","#70bbb0","#e2f1ef","#f3f4f5","#f4ddc9","#eaa57e","#d57146"])
    x0 = 3.76
    for i, c in enumerate(CONDITIONS):
        ax.text(x0+i*1.21+.585,17.02,f"{c[0]} / {c[1]}",ha="center",weight="bold",size=12)
    ax.text(.08,17.02,"Frequency (kHz) / spot (µm)", weight="bold")
    labels = ["Exploration   κ", "Length (steps)", "Virtual precision", "Score weight   λ"]
    defaults = [2,2,0,1]
    top = 16.4
    for j, (key, values) in enumerate(VARIANTS.items()):
        ax.text(.08, top-.56, labels[j], va="center", weight="bold")
        for value in values:
            default = value == defaults[j]
            label = f"{value:.0%}" if key == "weight" else str(value)
            if default:
                label += "   default"
            ax.text(2.30,top-.51,label,va="center",weight="bold" if default else "normal", color=INK if default else MUTED)
            for i, c in enumerate(CONDITIONS):
                rec = lookup[c,key,value]
                cost = int(rec["lcb_b90"])
                changed = rec["best_power_W"] != lookup[c,"lam",1]["best_power_W"]
                simple = min(int(rec["highest_b90"]),int(rec["bisection_b90"])) < cost
                x = x0+i*1.21
                ax.add_patch(Rectangle((x,top-.96),1.175,.922, color=cmap((cost-1)/6), lw=0))
                ax.text(x+.587,top-.51,str(cost)+(" †" if simple else "")+(" *" if changed else ""),
                        va="center",ha="center",color="white" if cost==1 else INK,weight="bold",size=12)
            top -= 1
        top -= .4
    fig.text(.047,.103,"†  A simple rule reaches 90% earlier at the same λ. Highest power first and adaptive bisection are the two baselines.",
             color=MUTED, size=11.5)
    fig.text(.047,.064,"*  At λ = 0, the minimum moves to 32.980 W from 31.145 W (80 / 125) or 29.310 W (40 / 200).",color=MUTED, size=11.5)
    fig.text(.047,.025,"Defaults    κ = 2    ·    length = 2 grid steps    ·    no interpolation    ·    λ = 1    ·    total trials = 3 + cell value",color=MUTED,size=11.5)
    save(fig, SEVEN, "07_sensitivity")


if __name__ == "__main__":
    figure05()
    figure06()
    figure07()
