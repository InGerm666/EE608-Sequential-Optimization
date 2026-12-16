"""Figure 04. Continue Figure 03 on all 14 powers, with one new measurement."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from local_bo import load_sweep
from local_core import gpr

OUT = Path(__file__).resolve().parent / "out" / "slides"
START = (10.960, 12.795, 14.630)


def decide(seen, grid):
    remaining = [p for p in grid if p not in seen]
    mu, sd = gpr(seen, remaining)
    return remaining[np.argmin(mu - 2 * sd)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    grid, read = load_sweep()
    before = {p: read(p) for p in START}
    fourth = decide(before, grid)
    after = {**before, fourth: read(fourth)}
    fifth = decide(after, grid)
    best = min(after, key=lambda p: after[p][0])
    assert (fourth, fifth, best) == (20.135, 23.805, 20.135)
    x = np.linspace(grid[0], grid[-1], 1301)
    m3, _ = gpr(before, x)
    m4, sd = gpr(after, x)
    with (OUT / "04_update.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["power_W","observed_J_nm","mean_3","mean_4","sd_4","lcb_4","trial_4","trial_5"])
        for p, a, b, s in zip(grid, gpr(before, grid)[0], *gpr(after, grid)):
            writer.writerow([p, after[p][0] if p in after else "", a,b,s,b-2*s,p==fourth,p==fifth])

    ink,teal,rust,gray="#132F46","#00776C","#B94A1B","#50687F"
    fig, ax = plt.subplots(figsize=(14,7.5))
    fig.subplots_adjust(left=.09, right=.963, top=.73, bottom=.19)
    fig.text(.041,.90,"A fourth measurement moves the search to 23.805 W",weight="bold",size=23,color=ink)
    fig.text(.042,.834,"Global GP-LCB   /   40 kHz   /   125 µm spot   /   Three initial trials plus one new measurement",size=14,color=gray)
    ax.fill_between(x,m4-2*sd,m4+2*sd,color="#DBEFEC",label="Updated mean ± 2 SD")
    ax.plot(x,m3,"--",lw=2.4,color=gray,label="Mean after 3 trials")
    ax.plot(x,m4,lw=3,color=teal,label="Mean after 4 trials")
    ax.scatter(START,[v[0] for v in before.values()],s=85,color=ink,edgecolors="white",zorder=5,label="Initial measurements")
    ax.scatter(fourth,after[fourth][0],s=125,color=teal,edgecolors="white",zorder=5)
    ax.axvline(fifth,color=rust,ls=":",lw=2)
    ax.text(fifth+.45,78,"Trial 5   /   23.805 W\nLowest remaining bound",color=rust,size=14,weight="bold")
    ax.annotate("Trial 4   /   20.135 W\nNew best   25.83 nm",xy=(fourth,after[fourth][0]),xytext=(15.2,0),fontsize=14,color=teal,weight="bold",arrowprops=dict(arrowstyle="-",color=teal,lw=1.4,shrinkB=6))
    ax.set(xlim=(8.8,33.4),ylim=(-12,102),xticks=[10,15,20,25,30,33])
    ax.set_xlabel("Laser power (W)",fontsize=13,color=gray)
    ax.set_ylabel("Score J (nm)",fontsize=13,color=gray)
    ax.tick_params(length=0,labelsize=12,colors=gray,pad=6)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y",color="#DEE7EA")
    ax.set_axisbelow(True)
    ax.legend(loc="lower center",bbox_to_anchor=(.5,1.01),ncol=4,frameon=False,fontsize=12,labelcolor=ink)
    fig.text(.09,.043,"The best observed score fell from 37.63 to 25.83 nm. Trial 5 is a proposal with its score still hidden.",color=ink,size=14)
    fig.savefig(OUT/"04_update.png",dpi=180)
    fig.savefig(OUT/"04_update.svg")
    plt.close(fig)


if __name__ == "__main__":
    main()
