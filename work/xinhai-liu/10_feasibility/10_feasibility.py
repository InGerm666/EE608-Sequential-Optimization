"""Explain the effect of the initial power interval on paired GP-LCB searches."""

import csv
import runpy
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
STEM = "10_feasibility"
BASE = runpy.run_path(str(HERE.parent / "08_local_global" / "08_local_global.py"))
POWERS = BASE["POWERS"]
BUDGET = 8
EXAMPLE = (40, 125)
GROUPS = [("bracketed_miss", (4, 6, 8)), ("excluded", (2, 4, 6))]
INK, GRAY, RULE = "#102f43", "#425e70", "#d5e1e7"
TEAL, RUST, GOLD = "#00756e", "#b64b1a", "#a96500"


def summarize():
    """Replay all starts before using the measured optimum to define subgroups."""
    data = BASE["load"]()
    source = [r for c, sweep in data.items() for r in BASE["compare"](c, sweep)
              if r["total_budget"] == BUDGET]
    total = sum(r["starts"] for r in source if r["subset"] == "all")
    misses = sum(r["starts"] for r in source if r["subset"] == "initial_miss")
    target = min(range(len(POWERS)), key=lambda i: data[EXAMPLE][i][0])
    rows = []
    for group, start in GROUPS:
        assert target not in start
        assert (min(start) < target < max(start)) == (group == "bracketed_miss")
        records = [r for r in source if r["subset"] == group]
        n = sum(r["starts"] for r in records)
        row = dict(subset=group, total_budget=BUDGET, all_starts=total,
                   initial_misses=misses, starts=n, share_of_misses_pct=100*n/misses)
        for policy in ("local", "global"):
            hits = sum(r[policy + "_hits"] for r in records)
            row[policy + "_hits"] = hits
            row[policy + "_pct"] = 100*hits/n
        row.update(example_frequency_kHz=EXAMPLE[0], example_spot_um=EXAMPLE[1],
                   example_best_W=POWERS[target])
        row.update({f"example_start_{j}_W": POWERS[i] for j, i in enumerate(start, 1)})
        rows.append(row)
    assert sum(row["starts"] for row in rows) == misses
    assert rows[1]["local_hits"] == 0
    return rows


def example(fig, left, row):
    start = [row[f"example_start_{i}_W"] for i in range(1, 4)]
    best = row["example_best_W"]
    ax = fig.add_axes([left, .485, .426, .146])
    ax.set(xlim=(min(POWERS)-.8, max(POWERS)+.8), ylim=(-1, 1))
    ax.axis("off")
    ax.plot(POWERS, [0]*len(POWERS), color=RULE, lw=2)
    ax.plot([min(start), max(start)], [0, 0], color=RUST, linewidth=4, zorder=3)
    ax.scatter(POWERS, [0]*len(POWERS), s=62, color="#93a9b6", edgecolor="white", zorder=3.5)
    ax.scatter(start, [0]*3, s=120, color=INK, edgecolor="white", lw=1.5, zorder=4)
    for p in start:
        ax.text(p, -.48, f"{p:.3f}", va="center", ha="center", fontsize=11.5)
    ax.scatter(best, 0, s=142, marker="D", color=GOLD, edgecolor="white", lw=1.4, zorder=5)
    ax.text(best, .55, f"Best  {best:.3f} W", color=GOLD, ha="center",
            va="center", weight="bold", fontsize=12)


def rates(fig, left, row):
    n = row["starts"]
    fig.text(left, .396, f"Hit rate by trial {BUDGET}    /    {n:,} starts", size=14, weight="bold")
    ax = fig.add_axes([left+.064, .224, .215, .134])
    ax.set(xlim=(0, 100), ylim=(-.5, 1.5))
    ax.axis("off")
    for i, (method, color) in enumerate([("global", TEAL), ("local", RUST)]):
        hits, pct = row[method+"_hits"], row[method+"_pct"]
        ax.barh(i, 100, height=.42, color="#eaf0f3")
        ax.barh(i, pct, height=.42, color=color)
        if hits == 0:
            ax.vlines(0, i-.21, i+.21, color=color, lw=3, clip_on=False)
        for x, label, weight, align, shade in [
            (-.298, method.title(), "bold", "left", color),
            (1.32, f"{pct:.2f}%", "bold", "right", color),
            (1.68, f"{hits:,} / {n:,}", "normal", "right", GRAY)]:
            ax.text(x, i, label, transform=ax.get_yaxis_transform(), va="center",
                    ha=align, fontsize=13 if weight == "bold" else 11.5, weight=weight, color=shade)


def draw(rows):
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                         "svg.hashsalt": STEM, "svg.fonttype": "none"})
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    out = rows[1]
    skipped = out["all_starts"] - out["initial_misses"]
    fig.text(.045, .94, "10    /    LOCAL SEARCH LIMITS", color=TEAL, fontsize=12, weight="bold")
    fig.text(.045, .872, "The starting interval limits what local search can find",
             fontsize=26, weight="bold")
    fig.text(.045, .819, "Both searches use GP-LCB. Local search stays between the lowest and highest starting powers. Global search can test all 14.",
             color=GRAY, fontsize=13)
    fig.text(.045, .751, f"Examples at {EXAMPLE[0]} kHz / {EXAMPLE[1]} µm", size=12, weight="bold")
    fig.legend(handles=[
        Line2D([], [], ls="", marker="o", color=INK, markersize=9, label="Three starting powers (W)"),
        Line2D([], [], lw=4, color=RUST, label="Local search interval"),
        Line2D([], [], ls="", marker="D", color=GOLD, markersize=8, label="Best measured power")],
        loc="center right", bbox_to_anchor=(.964, .758), ncol=3, frameon=False,
        handlelength=1.5, columnspacing=2, fontsize=11.5)
    fig.add_artist(Line2D([.50, .50], [.212, .70], color=RULE, lw=1))
    for x, row, title in zip([.045, .529], rows,
                             ["A    Best power inside the interval", "B    Best power outside the interval"]):
        fig.text(x, .665, title, fontsize=16, weight="bold")
        example(fig, x, row)
        fig.add_artist(Line2D([x, x+.426], [.457, .457], color=RULE, lw=1))
        rates(fig, x, row)
    fig.text(.045, .152, f"The best power fell outside the interval in {out['share_of_misses_pct']:.1f}% of initial misses. "
             f"Global search recovered {out['global_hits']:,} of those {out['starts']:,} cases.", size=14, weight="bold")
    fig.text(.045, .094, f"Results pool all six conditions. We excluded {skipped:,} of {out['all_starts']:,} starts that already contained the best power, "
             f"then grouped the other {out['initial_misses']:,} after replay.", color=GRAY, size=11.5)
    fig.text(.045, .046, "Each run starts with three powers and allows up to five more trials. Local search stops early if it runs out of powers to test.",
             color=GRAY, size=11.5)
    for ext in ("png", "svg"):
        fig.savefig(HERE / f"{STEM}.{ext}", dpi=135, metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    results = summarize()
    with (HERE / f"{STEM}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    draw(results)
