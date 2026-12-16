"""Figure 03 - Selection: why test this power next?

Main case (40 kHz, 125 um), start 10.960 / 12.795 / 14.630 W. One Gaussian
process (team default "rule C": Matern 5/2, length scale 2 grid steps, each
score's jackknife standard error as measurement noise) is fitted to the three
starting scores. For each of the 11 untested powers the script saves the GP
mean, the GP SD and the value of three acquisition rules:

  GP-Mean  minimise  mu                      pure exploitation
  GP-LCB   minimise  mu - 2 sd               kappa = 2
  EI       maximise  E[max(y_best - f, 0)]   y_best = lowest measured score, xi = 0

All values go to the CSV while only the three starts are revealed. The figure
never shows a hidden score. Exact ties go to the lower power.

Self-contained: reads only data/, so it can later be promoted to
final/code/03_selection.py by changing OUT.

Run from the repository root:
    .venv\\Scripts\\python.exe work\\yi-lu\\fig03_selection.py
"""

import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data"
OUT = REPO / "work/yi-lu/out"           # later: final/figures and final/tables
STEM = "03_selection"

LAMBDA = 1.0                            # J = mean + LAMBDA * sample SD
BAND = "Sa_5_10_um"
MAIN = ("40", "125")                    # frequency_kHz, spot_um
N = 14                                  # power grid: P_i = 9.125 + 1.835 i W
LENGTH_SCALE = 2.0                      # GP length scale in grid steps (3.67 W)
ETA = 1e-6                              # diagonal jitter
KAPPA = 2.0                             # GP-LCB: minimise mean - KAPPA * SD
START = (1, 2, 3)                       # grid indices: 10.960, 12.795, 14.630 W
RULES = (                               # name, column, direction
    ("GP-Mean", "gp_mean_nm", "min"),
    ("GP-LCB", "lcb_nm", "min"),
    ("EI", "ei_nm", "max"),
)

SERIES = "#257de0"                      # reference palette slot 1
PICK = "#f47230"                        # reference palette slot 2
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
MEASURED_LINE = "#c4c4c4"
LABEL_AT = {"GP-Mean": (0.55, 0.18), "GP-LCB": (0.55, 0.6), "EI": (0.6, 0.35)}  # empty space


# ------------------------------------------------------------------ data
def score(a):
    return a.mean() + LAMBDA * a.std(ddof=1)


def load_main_case():
    """Powers, scores J (nm) and jackknife standard errors of J (nm) of the 14
    main-case areas, ordered by power."""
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
    rows = []
    for k, v in readings.items():
        a = np.array(v)
        loo = [score(np.delete(a, i)) for i in range(len(a))]   # leave one scan out
        rows.append((fields[k], score(a), math.sqrt(len(a) - 1) * np.std(loo)))
    rows.sort()
    return tuple(np.array(col) for col in zip(*rows))


class Lab:
    """Holds the hidden scores. A score and its error leave only through
    reveal(), which logs every request."""

    def __init__(self, scores, ses):
        self._scores, self._ses, self.log = scores, ses, []

    def reveal(self, i):
        self.log.append(i)
        return float(self._scores[i]), float(self._ses[i])


# ------------------------------------------------------------------- GP
def matern52(a, b, ell=LENGTH_SCALE):
    s = math.sqrt(5) * np.abs(a[:, None] - b[None, :]) / ell
    return (1 + s + s**2 / 3) * np.exp(-s)


def gp_predict(x_obs, y_obs, se_obs, x_new):
    """GP mean and SD (nm) at x_new (grid steps). Scores standardized with the
    measured scores; each one's squared standard error joins the diagonal."""
    m = y_obs.mean()
    sd = y_obs.std() if y_obs.std() > 0 else 1.0
    z = (y_obs - m) / sd
    L = np.linalg.cholesky(matern52(x_obs, x_obs) + np.diag((se_obs / sd) ** 2 + ETA))
    alpha = np.linalg.solve(L.T, np.linalg.solve(L, z))
    ks = matern52(x_obs, x_new)
    v = np.linalg.solve(L, ks)
    var = np.clip(1.0 - (v**2).sum(axis=0), 0.0, None)
    return m + sd * (ks.T @ alpha), sd * np.sqrt(var)


def acquisitions(mu, sd, y_best):
    """Value of each rule's criterion. EI in closed form with xi = 0."""
    sd_safe = np.maximum(sd, 1e-12)
    imp = y_best - mu
    u = imp / sd_safe
    cdf = 0.5 * (1 + np.vectorize(math.erf)(u / math.sqrt(2)))
    pdf = np.exp(-0.5 * u**2) / math.sqrt(2 * math.pi)
    return {"gp_mean_nm": mu, "lcb_nm": mu - KAPPA * sd, "ei_nm": imp * cdf + sd_safe * pdf}


def pick(values, direction):
    """Index of the min or max; np.argmin/argmax return the first, i.e. the lower power."""
    return int(np.argmin(values) if direction == "min" else np.argmax(values))


def select(revealed):
    """Everything a rule may use: the grid and the revealed (index, J, SE) triples."""
    x_obs = np.array([i for i, _, _ in revealed], float)
    y_obs = np.array([j for _, j, _ in revealed])
    se_obs = np.array([s for _, _, s in revealed])
    cand = np.array([i for i in range(N) if i not in x_obs])          # ascending power
    mu, sd = gp_predict(x_obs, y_obs, se_obs, cand.astype(float))
    y_best = y_obs.min()
    acq = acquisitions(mu, sd, y_best)
    picks = {name: int(cand[pick(acq[col], d)]) for name, col, d in RULES}
    x_fine = np.linspace(0, N - 1, 500)
    mu_f, sd_f = gp_predict(x_obs, y_obs, se_obs, x_fine)
    return dict(x_obs=x_obs, y_obs=y_obs, se_obs=se_obs, cand=cand, mu=mu, sd=sd,
                acq=acq, y_best=y_best, picks=picks,
                x_fine=x_fine, sd_fine=sd_f, acq_fine=acquisitions(mu_f, sd_f, y_best))


def to_power(x):
    return 9.125 + 1.835 * np.asarray(x)


def table_rows(sel):
    rows = []
    for k, i in enumerate(sel["cand"]):
        rows.append([f"{float(to_power(i)):.3f}", f"{sel['mu'][k]:.4f}", f"{sel['sd'][k]:.4f}",
                     f"{sel['acq']['lcb_nm'][k]:.4f}", f"{sel['acq']['ei_nm'][k]:.4f}",
                     f"{sel['y_best']:.4f}"]
                    + [int(i == sel["picks"][name]) for name, _, _ in RULES])
    return rows


HEADER = ["power_W", "gp_mean_nm", "gp_sd_nm", "lcb_nm", "ei_nm", "ei_incumbent_nm",
          "pick_gp_mean", "pick_lcb", "pick_ei"]


# ----------------------------------------------------------------- plot
def style(ax):
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def plot(sel, png, svg):
    plt.rcParams.update({"font.size": 11, "axes.edgecolor": TEXT_2, "axes.labelcolor": TEXT,
                         "xtick.color": TEXT_2, "ytick.color": TEXT_2, "text.color": TEXT})
    fig, axes = plt.subplots(2, 2, figsize=(14, 8.4), sharex=True)
    pf, pc = to_power(sel["x_fine"]), to_power(sel["cand"])
    panels = [
        (axes[0, 0], sel["acq_fine"]["gp_mean_nm"], sel["mu"], "GP-Mean",
         "GP-Mean rule: pick the lowest GP mean μ (minimise)", "GP mean μ (nm)"),
        (axes[0, 1], sel["sd_fine"], sel["sd"], None,
         "GP SD σ: how unsure the GP is (used by LCB and EI)", "GP SD σ (nm)"),
        (axes[1, 0], sel["acq_fine"]["lcb_nm"], sel["acq"]["lcb_nm"], "GP-LCB",
         "GP-LCB, κ = 2: pick the lowest μ − 2σ (minimise)", "μ − 2σ (nm)"),
        (axes[1, 1], sel["acq_fine"]["ei_nm"], sel["acq"]["ei_nm"], "EI",
         f"EI: pick the highest expected improvement (maximise)", "Expected improvement (nm)"),
    ]
    for ax, fine, at_cand, rule, title, ylabel in panels:
        for x in sel["x_obs"]:
            ax.axvline(float(to_power(x)), color=MEASURED_LINE, lw=1.2, zorder=1)
        ax.plot(pf, fine, color=SERIES, lw=2, zorder=2)
        ax.plot(pc, at_cand, "o", ms=7, color=SERIES, mec="white", mew=1.2, zorder=3)
        if rule:
            i = sel["picks"][rule]
            k = int(np.flatnonzero(sel["cand"] == i)[0])
            x, y = float(to_power(i)), float(at_cand[k])
            ax.plot(x, y, "o", ms=13, color=PICK, mec="white", mew=1.5, zorder=5)
            ax.annotate(f"Pick: {x:.3f} W\n{y:.2f} nm", (x, y), xytext=LABEL_AT[rule],
                        textcoords="axes fraction", ha="left", va="center", fontsize=10.5,
                        fontweight="bold", color=TEXT, zorder=6,
                        arrowprops=dict(arrowstyle="-", color=TEXT_2, lw=1, shrinkA=2, shrinkB=8))
        ax.set_title(title, loc="left", fontsize=11.5)
        ax.set_ylabel(ylabel)
        style(ax)
    ax = axes[0, 0]
    ax.errorbar(to_power(sel["x_obs"]), sel["y_obs"], yerr=sel["se_obs"], fmt="o", ms=9,
                color=TEXT, mec="white", mew=1.5, elinewidth=1.5, capsize=3, zorder=4)
    axes[1, 1].axhline(0, color=TEXT_2, lw=1, zorder=1.5)
    axes[0, 1].set_ylim(bottom=0)
    for ax in axes[1]:
        ax.set_xlabel("Laser power (W)")

    handles = [Line2D([], [], color=SERIES, lw=2, label="GP value, continuous"),
               Line2D([], [], ls="none", marker="o", ms=7, color=SERIES, mec="white",
                      label="Untested grid power (11 candidates)"),
               Line2D([], [], ls="none", marker="o", ms=13, color=PICK, mec="white",
                      label="Rule's pick for trial 4"),
               Line2D([], [], ls="none", marker="o", ms=9, color=TEXT,
                      label="Measured start ± 1 jackknife SE"),
               Line2D([], [], color=MEASURED_LINE, lw=1.2, label="Measured power (not a candidate)")]
    fig.suptitle("Why test this power next?  Three rules score the 11 untested powers, "
                 "40 kHz, 125 µm", x=0.01, y=0.985, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.01, 0.925, "Starts 10.960, 12.795, 14.630 W are trials 1-3. Each rule picks "
             "trial 4, the first additional trial. All three rules use the same GP.",
             fontsize=11, color=TEXT_2, ha="left")
    fig.text(0.01, 0.012,
             "GP: Matérn 5/2 kernel, length scale 2 grid steps (3.67 W), scores standardized with "
             "the three starting scores, each score's jackknife SE as measurement noise.\n"
             f"EI: improvement over the lowest measured score, {sel['y_best']:.2f} nm, with no "
             "margin (ξ = 0). Exact ties go to the lower power.\n"
             "Every value is computed from the three starting scores only; "
             "no other score is shown or used.",
             fontsize=9, color=TEXT_2, ha="left", linespacing=1.5)
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.15, top=0.83, wspace=0.16, hspace=0.22)
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False,
               bbox_to_anchor=(0.5, 0.855), fontsize=10)
    fig.savefig(png, dpi=200)
    fig.savefig(svg)


# ----------------------------------------------------------------- main
def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    powers, scores, ses = load_main_case()
    lab = Lab(scores, ses)
    revealed = [(i, *lab.reveal(i)) for i in START]                 # trials 1-3
    sel = select(revealed)
    rows = table_rows(sel)
    write_csv(OUT / f"{STEM}.csv", rows)
    revealed_when_saved = list(lab.log)
    plot(sel, OUT / f"{STEM}.png", OUT / f"{STEM}.svg")

    # Checks from prompts/03_selection.md and prompts/_common.md
    with open(OUT / f"{STEM}.csv", encoding="utf-8") as f:
        saved = list(csv.DictReader(f))
    matches = True
    for name, col, d in RULES:
        vals = np.array([float(r[col]) for r in saved])
        flag = "pick_" + {"GP-Mean": "gp_mean", "GP-LCB": "lcb", "EI": "ei"}[name]
        flagged = [k for k, r in enumerate(saved) if r[flag] == "1"]
        matches &= flagged == [pick(vals, d)]
    rng = np.random.default_rng(0)
    altered, altered_se = scores.copy(), ses.copy()
    hidden = [i for i in range(N) if i not in START]
    altered[hidden] = rng.uniform(0, 500, size=len(hidden))
    altered_se[hidden] = rng.uniform(0, 50, size=len(hidden))
    lab2 = Lab(altered, altered_se)
    no_peek = table_rows(select([(i, *lab2.reveal(i)) for i in START])) == rows
    checks = {
        "All values saved to the CSV before any chosen score is revealed":
            sorted(revealed_when_saved) == sorted(START),
        "Each rule's pick matches the min or max of its own CSV column": matches,
        "The CSV has the 11 untested powers only": len(saved) == 11
            and not {f"{float(to_power(i)):.3f}" for i in START} & {r["power_W"] for r in saved},
        "Changing every hidden score and error leaves the CSV unchanged": no_peek,
    }
    for name, ok in checks.items():
        print(f"[{'pass' if ok else 'FAIL'}] {name}")
    for name, col, d in RULES:
        i = sel["picks"][name]
        k = int(np.flatnonzero(sel["cand"] == i)[0])
        print(f"  {name:8s} {d}imise {col:11s} -> {powers[i]:.3f} W "
              f"(mu {sel['mu'][k]:.2f}, sd {sel['sd'][k]:.2f}, value {sel['acq'][col][k]:.3f} nm)")

    # Only now, after the CSV is saved, reveal the picks (console only, not in the figure).
    print("Known only afterwards (not drawn): score of each pick")
    for name in sel["picks"]:
        i = sel["picks"][name]
        j, s = lab.reveal(i)
        print(f"  {name:8s} {powers[i]:.3f} W -> J = {j:.2f} +/- {s:.2f} nm")
    print(f"Saved {STEM}.png, .svg and .csv to {OUT}")


if __name__ == "__main__":
    main()
