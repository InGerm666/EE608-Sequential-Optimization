"""Two positive C² responses through every measured power have different minima.

On each interval [x0,x1], set t=(x-x0)/(x1-x0). Interpolate endpoints
using the weight s(t)=6t^5-15t^4+10t^3. Since s'(t)=30t²(1-t)² > 0
in the interior, each segment stays between its endpoint values. Both s'
and s'' vanish at both ends, so joins are C². The minimum is exactly the
smallest knot value. The added knot is hypothetical and used only to
exhibit non-identifiability, never as a training or evaluation measurement.
"""
import csv
import os
import sys
from pathlib import Path

import numpy as np

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK / "stopping"))
from model import CONDITIONS, P, load

OUT = WORK / "out" / "continuous"
os.environ.setdefault("MPLCONFIGDIR", str(WORK / "out" / "stopping" / "mpl"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

INK = "#132F46"
MUTED = "#4E6576"
TEAL = "#00786F"
ORANGE = "#BF471D"
EXTRA_POWER = 21.100
EXTRA_SCORE = 21.000


def smooth(x, knots, values):
    assert np.all(np.diff(knots) > 0)
    assert np.all((x >= knots[0]) & (x <= knots[-1]))
    i = np.clip(np.searchsorted(knots, x, side="right") - 1, 0, len(knots) - 2)
    t = (x - knots[i]) / (knots[i + 1] - knots[i])
    s = t**3 * (10 + t * (-15 + 6 * t))
    return (1 - s) * values[i] + s * values[i + 1]


def chart(x, a, b, y, j):
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11.5, "text.color": INK,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.bottom": False, "axes.spines.left": False,
        "xtick.major.size": 0, "ytick.major.size": 0, "svg.fonttype": "none",
    })
    fig = plt.figure(figsize=(13.5, 6.5), facecolor="white")
    fig.text(.059, .933, "EE 608    /    CONTINUOUS POWER SELECTION        •        40 kHz, 125 µm",
             color=TEAL, weight="bold", fontsize=10.5)
    fig.text(.058, .847, "Two smooth curves fit all 14 measurements and disagree on the minimum",
             fontsize=19.1, weight="bold")
    labels = [
        Line2D([], [], color=INK, marker="o", ms=7, lw=0, label="Measured score"),
        Line2D([], [], color=TEAL, lw=3, label="Hypothetical curve A"),
        Line2D([], [], color=ORANGE, lw=2.2, ls=(0, (4, 3)), label="Hypothetical curve B"),
        Line2D([], [], color=ORANGE, marker="D", ms=7, lw=0, label="Synthetic value"),
    ]
    fig.legend(handles=labels, loc="center", bbox_to_anchor=(.5, .77), ncol=4,
               frameon=False, columnspacing=1.8)
    left, right = P[j - 1], P[j]
    for zoom, bounds in enumerate([[.073,.198,.395,.435],[.548,.198,.399,.435]]):
        ax = fig.add_axes(bounds)
        ax.set_axisbelow(True)
        ax.grid(axis="y", lw=.8, color="#DBE5E9")
        ax.plot(x, a, color=TEAL, lw=2.8)
        ax.plot(x, b, color=ORANGE, lw=1.9, ls=(0, (4, 3)))
        ax.scatter(P, y, c=INK, edgecolors="white", lw=1, s=68, zorder=4)
        ax.scatter(EXTRA_POWER, EXTRA_SCORE, marker="D", s=64 if not zoom else 88,
                   c=ORANGE, edgecolors="white", lw=1.2, zorder=5)
        ax.set_xlabel("Laser power (W)", labelpad=8)
        ax.set_ylabel("Surface score J (nm)", labelpad=6)
        if not zoom:
            ax.set_title("The full power range", loc="left", fontsize=14, weight="bold", pad=16)
            ax.set(xlim=(8.45,33.7), ylim=(0,132), xticks=[10,15,20,25,30], yticks=[0,30,60,90,120])
            ax.axvspan(left, right, facecolor="#DFEFED", zorder=-1)
            ax.annotate("Enlarged at right", xy=(EXTRA_POWER,70), xytext=(14,101),
                        arrowprops=dict(arrowstyle="-", color=MUTED), color=MUTED)
        else:
            ax.set_title("Between two adjacent powers", loc="left", fontsize=14, weight="bold", pad=16)
            ax.set(xlim=(left-.08,right+.08), ylim=(19.9,27.5), yticks=[20,22,24,26])
            ax.set_xticks([left,EXTRA_POWER,right], [f"{p:.3f}" for p in [left,EXTRA_POWER,right]])
            ax.annotate(f"A     {P[j]:.3f} W, {y[j]:.2f} nm", xy=(P[j],y[j]),
                        xytext=(21.858,26.5), ha="right", color=TEAL, weight="bold",
                        arrowprops=dict(arrowstyle="-",color=TEAL,shrinkB=6,lw=1.25))
            ax.annotate(f"B     {EXTRA_POWER:.3f} W, {EXTRA_SCORE:.2f} nm",
                        xy=(EXTRA_POWER,EXTRA_SCORE), xytext=(20.115,19.99+0.42),
                        color=ORANGE, weight="bold",
                        arrowprops=dict(arrowstyle="-",color=ORANGE,shrinkB=6,lw=1.25))
    fig.text(.059,.043, "Curve B includes a synthetic dip at 21.100 W. Both curves match every measured score exactly. No trial was run at the diamond.",
             fontsize=10.8, color=MUTED)
    for ext in ["png", "svg"]:
        fig.savefig(OUT / f"identifiability.{ext}", dpi=150, facecolor="white")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    y = load()[0]
    j = int(np.argmin(y))
    assert CONDITIONS[0] == (40, 125) and len(y) == 14 and P[j] == 21.97
    assert P[j-1] < EXTRA_POWER < P[j] and 0 < EXTRA_SCORE < y.min()
    assert np.count_nonzero(y == y.min()) == 1
    xb = np.insert(P, j, EXTRA_POWER)
    yb = np.insert(y, j, EXTRA_SCORE)
    x = np.unique(np.r_[np.linspace(P[0],P[-1],2601), xb].round(8))
    a, b = smooth(x, P, y), smooth(x, xb, yb)
    measured = np.searchsorted(x, P)
    assert np.array_equal(x[measured], P)
    assert np.array_equal(a[measured], y) and np.array_equal(b[measured], y)
    assert x[a.argmin()] == P[j] and x[b.argmin()] == EXTRA_POWER
    assert a.min() == y.min() and b.min() == EXTRA_SCORE
    assert np.array_equal(a[(x<=P[j-1]) | (x>=P[j])], b[(x<=P[j-1]) | (x>=P[j])])
    scores = dict(zip(P, y))
    with (OUT / "identifiability.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["power_W","measured_J_nm","hypothetical_A_nm","hypothetical_B_nm","synthetic_knot_B"])
        writer.writerows((p, scores.get(p, ""), ya, yb_, int(p==EXTRA_POWER)) for p,ya,yb_ in zip(x,a,b))
    chart(x, a, b, y, j)
    print(f"PASS. Both curves match 14/14 readings. Minima A ({P[j]:.3f}, {y[j]:.6f}) and B ({EXTRA_POWER:.3f}, {EXTRA_SCORE:.6f}).")


if __name__ == "__main__":
    main()
