"""Figure 02 - Starts: how do three starting powers change the prediction?

Main case (40 kHz, 125 um). For three starting triples, fit a Gaussian process
to the three measured scores only, and show the GP mean, a +-2 SD band, the
three measurements and the next power chosen by GP-LCB (kappa = 2). Hidden
scores are never drawn and never reach the model.

Self-contained: reads only data/, so it can later be promoted to
final/code/02_starts.py by changing OUT.

Run from the repository root:
    .venv\\Scripts\\python.exe work\\yi-lu\\fig02_starts.py
"""

import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data"
OUT = REPO / "work/yi-lu/out"           # later: final/figures and final/tables
STEM = "02_starts"

LAMBDA = 1.0                            # J = mean + LAMBDA * sample SD
BAND = "Sa_5_10_um"
MAIN = ("40", "125")                    # frequency_kHz, spot_um
N = 14                                  # power grid: P_i = 9.125 + 1.835 i W
LENGTH_SCALE = 2.0                      # GP length scale in grid steps (3.67 W)
ETA = 1e-6                              # diagonal term: K + ETA*I is positive definite
KAPPA = 2.0                             # GP-LCB: minimise mean - KAPPA * SD
STARTS = {                              # grid indices of the three starting powers
    "Low-power cluster": (1, 2, 3),
    "Widely spread": (0, 6, 13),
    "High-power cluster": (11, 12, 13),
}

SERIES = "#257de0"                      # reference palette slot 1
NEXT = "#f47230"                        # reference palette slot 2
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"


# ------------------------------------------------------------------ data
def load_main_case():
    """Powers and scores J (nm) of the 14 main-case areas, ordered by power.
    Only the replay reveals a score, and only for a queried power."""
    fields = {}
    with open(DATA / "candidates.csv", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if (row["frequency_kHz"], row["spot_um"]) == MAIN:
                fields[row["field"]] = float(row["power_W"])
    readings = {k: [] for k in fields}
    with open(DATA / "hidden_wli.csv", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["field"] in fields and row[BAND]:
                readings[row["field"]].append(float(row[BAND]) * 1000)
    pairs = sorted((fields[k], np.mean(v) + LAMBDA * np.std(v, ddof=1)) for k, v in readings.items())
    return np.array([p for p, _ in pairs]), np.array([j for _, j in pairs])


# ------------------------------------------------------------------- GP
def matern52(a, b, ell=LENGTH_SCALE):
    s = math.sqrt(5) * np.abs(a[:, None] - b[None, :]) / ell
    return (1 + s + s**2 / 3) * np.exp(-s)


def gp_predict(x_obs, y_obs, x_new):
    """GP mean and SD (nm) at x_new, fitted to (x_obs, y_obs) only. x in grid steps.
    Scores are standardized with the mean and SD of the measured scores."""
    m = y_obs.mean()
    sd = y_obs.std() if y_obs.std() > 0 else 1.0
    z = (y_obs - m) / sd
    L = np.linalg.cholesky(matern52(x_obs, x_obs) + ETA * np.eye(len(x_obs)))
    alpha = np.linalg.solve(L.T, np.linalg.solve(L, z))      # (K + eta I) alpha = z
    ks = matern52(x_obs, x_new)
    v = np.linalg.solve(L, ks)
    var = np.clip(1.0 - (v**2).sum(axis=0), 0.0, None)
    return m + sd * (ks.T @ alpha), sd * np.sqrt(var)


def next_power_lcb(start, revealed):
    """GP-LCB choice among the 11 untested grid powers, using revealed scores only.
    Ties go to the lower power."""
    cand = np.array([i for i in range(N) if i not in start])
    mu, sd = gp_predict(np.array(start, float), np.asarray(revealed, float), cand.astype(float))
    lcb = mu - KAPPA * sd
    return cand, mu, sd, lcb, int(cand[np.argmin(lcb)])


# --------------------------------------------------------------- output
def build(powers, scores):
    """Fit every start, return table rows and what to draw. Scores enter only
    through the three revealed starting measurements."""
    rows, panels = [], []
    x_fine = np.linspace(0, N - 1, 400)
    for name, start in STARTS.items():
        revealed = scores[list(start)]                         # the only scores used
        cand, mu, sd, lcb, choice = next_power_lcb(start, revealed)
        mu_grid, sd_grid = gp_predict(np.array(start, float), revealed, np.arange(N, dtype=float))
        mu_fine, sd_fine = gp_predict(np.array(start, float), revealed, x_fine)
        for i in range(N):
            measured = i in start
            k = np.flatnonzero(cand == i)
            rows.append([name, f"{powers[i]:.3f}", int(measured),
                         f"{scores[i]:.2f}" if measured else "",
                         f"{mu_grid[i]:.2f}", f"{sd_grid[i]:.2f}",
                         "" if measured else f"{lcb[k[0]]:.2f}", int(i == choice)])
        panels.append(dict(name=name, start=start, revealed=revealed, choice=choice,
                           choice_lcb=float(lcb[cand == choice][0]), cand=cand,
                           x_fine=x_fine, mu=mu_fine, sd=sd_fine))
    return rows, panels


def to_power(x):
    return 9.125 + 1.835 * np.asarray(x)


def plot(panels, png, svg):
    plt.rcParams.update({"font.size": 11, "axes.edgecolor": TEXT_2, "axes.labelcolor": TEXT,
                         "xtick.color": TEXT_2, "ytick.color": TEXT_2, "text.color": TEXT})
    fig, axes = plt.subplots(1, 3, figsize=(14, 5.6), sharex=True, sharey=True)
    for ax, pn in zip(axes, panels):
        pf = to_power(pn["x_fine"])
        ax.fill_between(pf, pn["mu"] - 2 * pn["sd"], pn["mu"] + 2 * pn["sd"],
                        color=SERIES, alpha=0.15, lw=0, zorder=1)
        ax.plot(pf, pn["mu"], color=SERIES, lw=2, zorder=2)
        ax.plot(to_power(pn["start"]), pn["revealed"], "o", ms=9, color=TEXT, mec="white",
                mew=1.5, zorder=4)
        ax.plot(to_power(pn["cand"]), np.full(len(pn["cand"]), 0.03), "|", ms=9, mew=1.5,
                color=TEXT_2, transform=ax.get_xaxis_transform(), zorder=3)
        pc = float(to_power(pn["choice"]))
        ax.axvline(pc, color=NEXT, lw=1.6, ls="--", zorder=2)
        ax.plot(pc, pn["choice_lcb"], "v", ms=11, color=NEXT, mec="white", mew=1.2, zorder=5)
        ax.annotate(f"Next: {pc:.3f} W", (pc, 0.97), xycoords=("data", "axes fraction"),
                    xytext=(-6 if pc > 25 else 6, 0), textcoords="offset points",
                    ha="right" if pc > 25 else "left", va="top", fontsize=10.5,
                    fontweight="bold", color=TEXT)
        starts = ", ".join(f"{p:.3f}" for p in to_power(pn["start"]))
        ax.set_title(f"{pn['name']}\nstarts {starts} W", fontsize=11.5, loc="left")
        ax.axhline(0, color=TEXT_2, lw=1, zorder=1.5)
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.set_xlabel("Laser power (W)")
    axes[0].set_ylabel("Score J (nm), lower is better")
    handles = [Line2D([], [], color=SERIES, lw=2, label="GP mean"),
               Patch(color=SERIES, alpha=0.15, label="GP mean ± 2 SD"),
               Line2D([], [], ls="none", marker="o", ms=9, color=TEXT, label="Measured (3 starts)"),
               Line2D([], [], ls="none", marker="|", ms=9, mew=1.5, color=TEXT_2,
                      label="Untested powers (11)"),
               Line2D([], [], ls="none", marker="v", ms=10, color=NEXT,
                      label="Next power: lowest mean − 2 SD")]
    fig.suptitle("How do three starting powers change the prediction?  "
                 "GP fitted to three measurements, 40 kHz, 125 µm",
                 x=0.01, y=0.985, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.01, 0.012,
             "GP: Matérn 5/2 kernel, length scale 2 grid steps (3.67 W), scores standardized with "
             "the three measurements only. Next power: GP-LCB with κ = 2 among the 11 untested "
             "grid powers.\nOnly the three measured scores are shown and used; the other 11 "
             "scores stay hidden. The Gaussian band can fall below J = 0, which is physically "
             "impossible.",
             fontsize=9, color=TEXT_2, ha="left", linespacing=1.5)
    fig.subplots_adjust(left=0.05, right=0.99, bottom=0.19, top=0.77, wspace=0.06)
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False,
               bbox_to_anchor=(0.5, 0.865), fontsize=10)
    fig.savefig(png, dpi=200)
    fig.savefig(svg)
    return fig, axes


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    powers, scores = load_main_case()
    rows, panels = build(powers, scores)
    with open(OUT / f"{STEM}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["start", "power_W", "measured", "J_measured_nm", "gp_mean_nm",
                    "gp_sd_nm", "lcb_nm", "next_choice"])
        w.writerows(rows)
    fig, axes = plot(panels, OUT / f"{STEM}.png", OUT / f"{STEM}.svg")

    # Checks from prompts/02_starts.md and prompts/_common.md
    rng = np.random.default_rng(0)
    no_peek = True
    for pn in panels:
        altered = scores.copy()
        hidden = [i for i in range(N) if i not in pn["start"]]
        altered[hidden] = rng.uniform(0, 500, size=len(hidden))   # change every hidden score
        if next_power_lcb(pn["start"], altered[list(pn["start"])])[4] != pn["choice"]:
            no_peek = False
    checks = {
        "Only the three measured points appear as data":
            all(sum(int(r[2]) for r in rows if r[0] == n) == 3 for n in STARTS)
            and all(r[3] == "" for r in rows if r[2] == 0),
        "Next choice is one of the 11 untested powers":
            all(pn["choice"] not in pn["start"] and len(pn["cand"]) == 11 for pn in panels),
        "The three panels share axes":
            len({ax.get_ylim() for ax in axes}) == 1 and len({ax.get_xlim() for ax in axes}) == 1,
        "Changing every hidden score leaves each next choice unchanged": no_peek,
    }
    for name, ok in checks.items():
        print(f"[{'pass' if ok else 'FAIL'}] {name}")
    for pn in panels:
        print(f"  {pn['name']:18s} starts {to_power(pn['start'])} W -> next "
              f"{float(to_power(pn['choice'])):.3f} W (mean - 2 SD = {pn['choice_lcb']:.2f} nm)")
    print(f"Saved {STEM}.png, .svg and .csv to {OUT}")


if __name__ == "__main__":
    main()
