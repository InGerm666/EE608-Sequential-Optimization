"""All figures of the deck, drawn at final size (points) in the deck's fonts and palette.
Reads facts.json (written by facts.py) and refits the GP with the team's own code. Needs Arial installed.
Run:  python work/yingjie-ma/report/figs.py [name ...]   -> figs/*.pdf"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
X = ROOT / "work/xinhai-liu"
sys.path[:0] = [str(X / "04_algorithms"), str(X / "03_simulation"), str(ROOT / "work/yingjie-ma")]
from run_batch import measurements, EXAMPLE
from replay import GRID
from local_core import gpr

INK, SEA, CLAY, DUST, FOG, LINE = "#102D40", "#00776A", "#B44321", "#5A7080", "#EEF4F3", "#C9D6DA"
BAND, PLUM, LILAC, AMBER, SAND = "#CFEBE5", "#6F5AA8", "#9A4C8F", "#94670A", "#F6E3DA"
RULE_COLOR = {"GP-LCB": SEA, "GP-Mean": DUST, "EI": PLUM, "Two-step EI": LILAC, "Highest power": CLAY, "Bisection": AMBER}
RULE_NAME = {"GP-LCB": "GP-LCB", "GP-Mean": "GP-Mean", "EI": "EI", "Two-step EI": "Two-step EI",
             "Highest power": "Descending power", "Bisection": "Bisection"}
plt.rcParams.update({
    "font.family": "Arial", "font.size": 9, "text.color": INK, "axes.labelcolor": INK, "axes.labelsize": 9,
    "axes.edgecolor": LINE, "axes.linewidth": .8, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": DUST, "ytick.color": DUST, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 4, "ytick.major.pad": 4,
    "axes.axisbelow": True, "pdf.fonttype": 42, "axes.titlesize": 9.5, "axes.titleweight": "bold",
    "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold",
    "mathtext.fallback": "stixsans", "legend.frameon": False, "legend.fontsize": 8.5, "figure.dpi": 100})
F = json.loads((HERE / "facts.json").read_text())
P = np.array(GRID)
SWEEPS = ["40/125", "60/125", "80/125", "40/140", "40/160", "40/200"]
SWEEP_LABEL = {s: f"{s.split('/')[0]} kHz, {s.split('/')[1]} µm" for s in SWEEPS}
data = measurements(1)
A = data[(40, 125)]
OUT = HERE / "figs"; OUT.mkdir(exist_ok=True)


def fig(w, h):
    return plt.figure(figsize=(w / 72, h / 72))


def axes(f, w, h, l, b, r, t):
    """Axes with margins given in points."""
    return f.add_axes([l / w, b / h, (w - l - r) / w, (h - b - t) / h])


def grid(a, axis="y"):
    a.grid(axis=axis, color="#E3EBEE", lw=.7)


def save(f, name):
    f.savefig(OUT / f"{name}.pdf"); plt.close(f); print("wrote", name)


def seen_of(powers):
    return {p: (A[p].score_nm, A[p].se_nm) for p in powers}


def fit_curve(seen, q):
    mu, sd = gpr(seen, q)
    return mu, sd


# ---------------------------------------------------------------- 06 fit after three trials
def draw_fit(a, seen, q, band=True, lcb=False, lw=2.2):
    mu, sd = fit_curve(seen, q)
    if band:
        a.fill_between(q, mu - 2 * sd, mu + 2 * sd, color=BAND, lw=0)
    a.plot(q, mu, color=SEA, lw=lw)
    xs = list(seen); ys = [v[0] for v in seen.values()]
    a.scatter(xs, ys, s=44, color=INK, edgecolors="white", linewidths=1, zorder=5)
    return mu, sd


def f06():
    """Only the three initial observations enter this fit."""
    w, h = 356, 225
    f = fig(w, h)
    a = axes(f, w, h, 40, 33, 12, 11)
    grid(a)
    q = np.linspace(P[0], P[-1], 600)
    draw_fit(a, seen_of(EXAMPLE), q)
    a.set(xlim=(8, 34), ylim=(0, 100), xticks=[10, 15, 20, 25, 30],
          yticks=range(0, 101, 20), xlabel="Laser power (W)", ylabel="Surface score (nm)")
    a.text(13.2, 82, "Three measured scores", color=INK, fontsize=9.4,
           ha="left", va="center", weight="bold")
    a.text(27.1, 59, "Predicted score", color=SEA, fontsize=9.5, weight="bold", ha="center")
    a.axhline(min(value[0] for value in seen_of(EXAMPLE).values()), color=DUST,
              lw=.95, ls=(0, (3, 3)), zorder=1.1)
    a.text(33.4, 40.2, "Best measured score  37.63", color=INK, fontsize=8.7,
           ha="right", va="bottom")
    a.text(26.9, 26.5, r"$\mu_3 \pm 2\sigma_3$", color="#17594F",
           fontsize=9.4, ha="center")
    save(f, "f06_fit")


# ---------------------------------------------------------------- 07 observed change after the decision
def f07():
    """Select the fourth trial before revealing it. Compare fits at a still-hidden power."""
    w, h = 360, 217
    f = fig(w, h)
    a = axes(f, w, h, 40, 32, 12, 10)
    grid(a)
    known = seen_of(EXAMPLE)
    remaining = [p for p in P if p not in known]
    m, sd = gpr(known, remaining)
    chosen = remaining[np.argmin(m - 2 * sd)]
    assert np.isclose(chosen, 20.135)
    target = 21.970
    q = np.linspace(P[0], P[-1], 600)
    before = gpr(known, q)[0]
    measured = A[chosen]
    updated = {**known, chosen: (measured.score_nm, measured.se_nm)}
    after = gpr(updated, q)[0]
    assert target not in updated
    v3, v4 = [gpr(obs, [target])[0][0] for obs in (known, updated)]
    assert (round(v3, 2), round(v4, 2)) == (52.11, 29.78)
    a.plot(q, before, lw=1.9, ls=(0, (4, 2)), color=DUST)
    a.plot(q, after, lw=2.2, color=SEA)
    a.scatter(list(known), [v[0] for v in known.values()], s=43, color=INK,
              edgecolor="white", linewidth=1, zorder=5)
    a.scatter([chosen], [measured.score_nm], marker="D", s=54, color=CLAY,
              edgecolor="white", linewidth=1, zorder=6)
    a.annotate(f"Trial 4 at {chosen:.3f} W", xy=(chosen, measured.score_nm),
               xytext=(10.0, 11.2), ha="left", va="center", color=CLAY, fontsize=9.3, weight="bold",
               arrowprops=dict(arrowstyle="-", color=CLAY, lw=.9, shrinkA=1, shrinkB=5))
    a.plot([target, target], [v4, v3], color=DUST, lw=.9, ls=":", zorder=1)
    for v, color in [(v3, DUST), (v4, SEA)]:
        a.plot(target, v, "o", ms=5.5, markerfacecolor="white",
               markeredgecolor=color, markeredgewidth=1.4, zorder=5)
    a.text(target, 66, f"{target:.3f} W", va="bottom", ha="center",
           color=INK, fontsize=9.4, weight="bold")
    a.plot([target, target], [v3+3, 64], color=DUST, lw=.9, ls=":")
    a.text(29.1, 60, "Before trial 4", ha="center", va="center",
           color=DUST, fontsize=9.5, weight="bold")
    a.text(29.1, 38, "After trial 4", ha="center", va="center",
           color=SEA, fontsize=9.5, weight="bold")
    a.set(xlim=(8, 34), ylim=(0, 90), xticks=[10, 15, 20, 25, 30],
          yticks=range(0, 81, 20), xlabel="Laser power (W)", ylabel="Surface score (nm)")
    save(f, "f07_picks")


# ---------------------------------------------------------------- 09 the loop, five panels
def f09():
    w, h = 720, 196
    f = fig(w, h)
    path = F["example_A"]["GP-LCB"]["path"]; Js = F["example_A"]["GP-LCB"]["J"]
    q = np.linspace(P[0], P[-1], 400)
    l0, gap, pw = 34, 9, (720 - 34 - 4 - 4 * 9) / 5
    for k in range(5):
        n = 3 + k
        a = f.add_axes([(l0 + k * (pw + gap)) / w, 30 / h, pw / w, (h - 30 - 36) / h]); grid(a)
        seen = seen_of(path[:n]); nxt = path[n]
        draw_fit(a, seen, q, lw=1.9)
        a.plot([nxt, nxt], [-22, 152], color=CLAY, lw=1.1, ls=(0, (3, 2)), zorder=1)
        a.scatter([nxt], [Js[n]], s=44, facecolors="white", edgecolors=CLAY, linewidths=1.4, zorder=6)
        a.set(xlim=(8.2, 33.9), ylim=(-22, 152), xticks=[10, 20, 30], yticks=[0, 50, 100, 150])
        if k:
            a.set_yticklabels([])
        else:
            a.set_ylabel("Score (nm)")
        a.set_xlabel("Laser power (W)" if k == 2 else "")
        a.text(0, 1.155, f"After {n} trials", transform=a.transAxes, fontsize=9.5, weight="bold", color=INK, va="bottom")
        a.text(0, 1.045, f"next trial at {nxt:.3f} W", transform=a.transAxes, fontsize=8.5, color=CLAY, weight="bold", va="bottom")
    save(f, "f09_loop")


# ---------------------------------------------------------------- 10 six sweeps
def f10():
    w, h = 452, 256
    f = fig(w, h)
    l0, b0, gx, gy = 36, 30, 10, 26
    pw = (w - l0 - 6 - 2 * gx) / 3; ph = (h - b0 - 16 - gy) / 2
    for k, s in enumerate(SWEEPS):
        r, c = divmod(k, 3)
        a = f.add_axes([(l0 + c * (pw + gx)) / w, (b0 + (1 - r) * (ph + gy)) / h, pw / w, ph / h]); grid(a)
        rows = F["sweeps"][s]; y = [x["J"] for x in rows]
        main = s == "40/125"
        if main:
            a.set_facecolor(FOG)
        a.plot(P, y, "-", color=INK, lw=1.5)
        a.plot(P, y, "o", color=INK, ms=3)
        o = F["optimum"][s]
        a.scatter([o["power"]], [o["J"]], s=58, marker="D", color=SEA, edgecolors="white", linewidths=1, zorder=5)
        a.text(o["power"] - (0.2 if o["power"] > 28 else 0), -0.5 + o["J"] - 14, f'{o["power"]:.3f} W', color=SEA, fontsize=8.5, weight="bold",
               ha="right" if o["power"] > 28 else "center", va="top")
        a.set(xlim=(8, 34.2), ylim=(-22, 150), xticks=[10, 20, 30], yticks=[0, 50, 100, 150])
        if c:
            a.set_yticklabels([])
        if r == 0:
            a.set_xticklabels([])
        a.text(0, 1.04, SWEEP_LABEL[s] + ("  (example)" if main else ""), transform=a.transAxes, fontsize=9,
               weight="bold", color=INK, va="bottom")
    f.text(8 / w, (b0 + ph + gy / 2) / h, "Score J (nm)", rotation=90, va="center", ha="center", fontsize=9)
    f.text((l0 + (w - l0 - 6) / 2) / w, 5 / h, "Laser power (W)", ha="center", va="bottom", fontsize=9)
    save(f, "f10_sweeps")


# ---------------------------------------------------------------- 12 convergence, six rules
def f12():
    w, h = 452, 262
    f = fig(w, h); a = axes(f, w, h, 42, 34, 96, 10); grid(a)
    N = F["N_starts"]; t = np.arange(3, 11)
    a.axvspan(6.5, 8.5, color=FOG, lw=0, zorder=0)
    a.axhline(90, color=INK, lw=.9, ls=(0, (2, 2)))
    a.text(3.05, 91.2, "90% of starts", fontsize=8.5, color=INK, va="bottom")
    order = ["GP-Mean", "Bisection", "Two-step EI", "Highest power", "EI", "GP-LCB"]
    ends = {}
    for m in order:
        y = [100 * F["reference"][m]["hits_by_trial"][str(b)] / N for b in t]
        highlight = m == "GP-LCB"
        a.plot(t, y, "-o", color=RULE_COLOR[m], lw=2.6 if highlight else 1.5, ms=4.6 if highlight else 3.2, zorder=5 if highlight else 3)
        ends[m] = y[-1]
    # direct labels on the right, in the order of the values at B = 10 so leaders never cross
    ranked = sorted(order, key=lambda m: (-ends[m], m != "GP-LCB"))
    for i, m in enumerate(ranked):
        yl = 101.0 - 6.2 * i
        a.plot([10.12, 10.5], [ends[m], yl], color=RULE_COLOR[m], lw=.7, clip_on=False, solid_capstyle="round")
        a.text(10.62, yl, RULE_NAME[m], fontsize=8.5, color=RULE_COLOR[m], weight="bold" if m == "GP-LCB" else "normal",
               va="center", ha="left", clip_on=False)
    a.set(xlim=(2.8, 10.25), ylim=(18, 103), xticks=t, yticks=[20, 40, 60, 80, 100],
          xlabel="Total trials B (three starting trials included)", ylabel="Hit rate (%)")
    a.set_yticklabels(["20", "40", "60", "80", "100"])
    save(f, "f12_convergence")


# ---------------------------------------------------------------- 13 heat table rule x sweep at eight trials
def f13():
    w, h = 470, 232
    f = fig(w, h); a = f.add_axes([0, 0, 1, 1]); a.set_axis_off(); a.set(xlim=(0, w), ylim=(0, h))
    order = ["GP-LCB", "EI", "Highest power", "Bisection", "Two-step EI", "GP-Mean"]
    x0, cw, ch, ytop = 112, 46, 27, h - 44
    xe = x0 + 6 * cw + 16
    for j, s in enumerate(SWEEPS):
        a.text(x0 + j * cw + cw / 2, ytop + 21, s.split("/")[0] + " kHz", ha="center", va="center", fontsize=8.5, color=DUST)
        a.text(x0 + j * cw + cw / 2, ytop + 9, s.split("/")[1] + " µm", ha="center", va="center", fontsize=8.5, color=DUST)
    a.text(xe + 28, ytop + 21, "Budget for 90%", ha="center", va="center", fontsize=8.5, color=DUST)
    a.text(xe + 28, ytop + 9, "in every sweep", ha="center", va="center", fontsize=8.5, color=DUST)
    for i, m in enumerate(order):
        y = ytop - (i + 1) * ch
        highlight = m == "GP-LCB"
        a.text(4, y + ch / 2, RULE_NAME[m], ha="left", va="center", fontsize=9.5, weight="bold" if highlight else "normal",
               color=SEA if highlight else INK)
        for j, s in enumerate(SWEEPS):
            v = 100 * F["reference"][m]["hits8_by_sweep"][j] / 364
            ok = v >= 90
            if ok:
                col = "#DDEFEB"
            else:
                tt = min(1, (90 - v) / 36); col = mpl.colors.to_hex((1 - tt) * np.array(mpl.colors.to_rgb("#F6E3DA")) + tt * np.array(mpl.colors.to_rgb("#DE9C82")))
            a.add_patch(Rectangle((x0 + j * cw + 1.5, y + 1.5), cw - 3, ch - 3, facecolor=col, edgecolor="none"))
            a.text(x0 + j * cw + cw / 2, y + ch / 2, f"{v:.1f}", ha="center", va="center", fontsize=9,
                   color=INK if ok else "#7A2A12", weight="normal" if ok else "bold")
        b = F["reference"][m]["b90_all"]
        a.add_patch(Rectangle((xe + 4, y + 1.5), 48, ch - 3, facecolor=SEA if b == 8 else "white", edgecolor=SEA if b == 8 else LINE, lw=.8))
        a.text(xe + 28, y + ch / 2, f"{b} trials", ha="center", va="center", fontsize=9.5, weight="bold", color="white" if b == 8 else INK)
    yb = ytop - 6 * ch - 13
    a.add_patch(Rectangle((x0 + 1.5, yb - 5), 10, 10, facecolor="#DDEFEB", edgecolor="none"))
    a.text(x0 + 16, yb, "at least 90% of 364 starts", fontsize=8.5, va="center", color=DUST)
    a.add_patch(Rectangle((x0 + 150, yb - 5), 10, 10, facecolor="#E9B9A4", edgecolor="none"))
    a.text(x0 + 165, yb, "below 90%", fontsize=8.5, va="center", color=DUST)
    a.text(4, ytop + 15, "Hit rate at eight\ntrials (%)", fontsize=8.5, color=DUST, va="center", ha="left")
    save(f, "f13_heat")


# ---------------------------------------------------------------- 14 sensitivity to GP settings
def f14():
    w, h = 720, 176
    f = fig(w, h)
    panels = [("kappa", ["0", "1", "2", "4"], r"Exploration weight $\kappa$", "2", ["0", "1", "2", "4"]),
              ("length", ["1", "2", "4"], r"Length scale $\ell$ (grid steps)", "2", ["1", "2", "4"]),
              ("weight", ["0", "0.1", "0.25", "0.5"], "Precision of interpolated points", "0", ["none", "0.10", "0.25", "0.50"])]
    l0, gap = 40, 26; pw = (w - l0 - 8 - 2 * gap) / 3
    for k, (fam, vals, xl, ref, labs) in enumerate(panels):
        a = f.add_axes([(l0 + k * (pw + gap)) / w, 40 / h, pw / w, (h - 40 - 24) / h]); grid(a)
        xs = np.arange(len(vals))
        pooled = [F["variants"][fam][v]["b90_pooled"] for v in vals]
        every = [F["variants"][fam][v]["b90_all"] for v in vals]
        ir = vals.index(ref)
        a.axvspan(ir - .42, ir + .42, color=FOG, lw=0, zorder=0)
        for x, p_, e_ in zip(xs, pooled, every):
            a.plot([x, x], [p_, e_], color=LINE, lw=3, zorder=2, solid_capstyle="round")
        a.scatter(xs, every, s=62, facecolors="white", edgecolors=CLAY, linewidths=1.6, zorder=4)
        a.scatter(xs, pooled, s=62, color=SEA, edgecolors="white", linewidths=1, zorder=5)
        for x, p_, e_ in zip(xs, pooled, every):
            a.text(x + .17, p_ - .02, str(p_), fontsize=9, color=SEA, weight="bold", va="center")
            if e_ != p_:
                a.text(x + .17, e_ + .02, str(e_), fontsize=9, color=CLAY, weight="bold", va="center")
        a.set(xlim=(-.6, len(vals) - .35), ylim=(6.3, 10.7), xticks=xs, yticks=[7, 8, 9, 10], xlabel=xl)
        a.set_xticklabels(labs)
        if k:
            a.set_yticklabels([])
        else:
            a.set_ylabel("Trials to reach 90%")
        a.text(ir, 10.56, "reference", fontsize=8, color=DUST, ha="center", va="center")
    f.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=SEA, mec="white", ms=7.5, label="pooled over 2,184 starts"),
                      plt.Line2D([], [], marker="o", ls="", mfc="white", mec=CLAY, mew=1.6, ms=7, label="in every sweep")],
             loc="upper right", bbox_to_anchor=(1 - 6 / w, 1.0), ncol=2, handletextpad=.3, columnspacing=1.4, borderaxespad=0)
    save(f, "f14_knobs")


# ---------------------------------------------------------------- 15 descending power vs GP-LCB, two groups of sweeps
def f15():
    w, h = 452, 252
    f = fig(w, h)
    t = np.arange(3, 11)
    H = F["ref_hits_by_sweep_by_trial"]
    groups = [("Optimum in the four highest powers", [1, 2, 3, 4, 5]), ("Interior optimum at 21.970 W", [0])]
    l0, gap = 40, 14; pw = (w - l0 - 8 - gap) / 2
    for k, (title, idx) in enumerate(groups):
        a = f.add_axes([(l0 + k * (pw + gap)) / w, 34 / h, pw / w, (h - 34 - 40) / h]); grid(a)
        n = 364 * len(idx)
        a.axhline(90, color=INK, lw=.9, ls=(0, (2, 2)))
        for m in ("Highest power", "GP-LCB"):
            y = [100 * sum(H[m][i][b - 3] for i in idx) / n for b in t]
            a.plot(t, y, "-o", color=RULE_COLOR[m], lw=2.2, ms=4)
            if k == 0:
                if m == "GP-LCB":
                    a.text(7.15, 62, RULE_NAME[m], color=RULE_COLOR[m], fontsize=9, weight="bold", ha="left")
                else:
                    a.text(3.15, 97, "Descending\npower", color=RULE_COLOR[m], fontsize=9, weight="bold", ha="left", va="center", linespacing=1.15)
            else:
                a.text(10.05, y[-1] + (-9 if m == "Highest power" else -9), "", fontsize=8)
        a.set(xlim=(2.7, 10.3), ylim=(15, 104), xticks=t, yticks=[20, 40, 60, 80, 100])
        if k:
            a.set_yticklabels([])
            a.text(8.3, 38, "203 of 364\nat eight trials", color=CLAY, fontsize=8.5, ha="left", va="center", weight="bold", linespacing=1.2)
            a.annotate("363 of 364\nat eight trials", xy=(8, 99.7), xytext=(3.2, 84), color=SEA, fontsize=8.5, ha="left", va="center", weight="bold",
                       linespacing=1.2, arrowprops=dict(arrowstyle="-", color=SEA, lw=.7, shrinkA=2, shrinkB=4))
            a.plot([8], [100 * 203 / 364], "o", ms=7, mfc="none", mec=CLAY, mew=1.2)
        else:
            a.set_ylabel("Hit rate (%)")
        a.text(0, 1.14, title, transform=a.transAxes, fontsize=9.5, weight="bold", va="bottom")
        a.text(0, 1.04, f"{n:,} starts" + ("" if k else " · best power 27.475 W or above") if k == 0 else "364 starts · 40 kHz, 125 µm · best power 21.970 W",
               transform=a.transAxes, fontsize=8.5, color=DUST, va="bottom")
    f.text((l0 + (w - l0 - 8) / 2) / w, 5 / h, "Total trials B", ha="center", va="bottom", fontsize=9)
    save(f, "f15_descending")


# ---------------------------------------------------------------- 16 LCB minus Mean by trial
def f16():
    w, h = 452, 252
    f = fig(w, h); a = axes(f, w, h, 46, 36, 10, 16); grid(a)
    t = np.arange(4, 11)
    d = [F["reference"]["GP-LCB"]["hits_by_trial"][str(b)] - F["reference"]["GP-Mean"]["hits_by_trial"][str(b)] for b in t]
    cols = [DUST if v < 0 else SEA for v in d]
    a.bar(t, d, width=.62, color=cols, zorder=3)
    a.axhline(0, color=INK, lw=.9)
    for x, v in zip(t, d):
        a.text(x, v + (9 if v > 0 else -9), f"{v:+,d}".replace("-", "−"), ha="center", va="bottom" if v > 0 else "top", fontsize=9.5,
               weight="bold", color=SEA if v > 0 else DUST)
    a.text(4.55, 150, "GP-LCB ahead", color=SEA, fontsize=9.5, weight="bold", ha="center")
    a.text(8.0, -205, "GP-Mean ahead", color=DUST, fontsize=9.5, weight="bold", ha="center")
    a.set(xlim=(3.4, 10.6), ylim=(-330, 330), xticks=t, yticks=[-300, -150, 0, 150, 300],
          xlabel="Total trials B", ylabel="Difference in hits, GP-LCB − GP-Mean (of 2,184)")
    a.set_yticklabels(["−300", "−150", "0", "+150", "+300"])
    save(f, "f16_explore")


# ---------------------------------------------------------------- 17 local vs global per sweep
def f17():
    w, h = 452, 252
    f = fig(w, h); a = axes(f, w, h, 118, 34, 44, 26)
    a.grid(axis="x", color="#E3EBEE", lw=.7)
    order = sorted(SWEEPS, key=lambda s: F["optimum_index"][s])
    yy = np.arange(len(order))[::-1]
    for y, s in zip(yy, order):
        r = F["local_global_all_at8"][s]
        a.barh(y + .19, 100 * r["glob"] / 364, height=.34, color=SEA, zorder=3)
        a.barh(y - .19, 100 * r["local"] / 364, height=.34, color=CLAY, zorder=3)
        a.text(100 * r["glob"] / 364 + 1.2, y + .19, f'{100 * r["glob"] / 364:.1f}', va="center", fontsize=8.5, color=SEA, weight="bold")
        lv = 100 * r["local"] / 364
        if lv > 75:
            a.text(lv - 1.2, y - .19, f"{lv:.1f}", va="center", ha="right", fontsize=8.5, color="white", weight="bold", zorder=5)
        else:
            a.text(lv + 1.2, y - .19, f"{lv:.1f}", va="center", fontsize=8.5, color=CLAY, weight="bold")
        a.text(-3, y + .13, SWEEP_LABEL[s], ha="right", va="center", fontsize=9)
        a.text(-3, y - .22, f'best at {r["best_W"]:.3f} W', ha="right", va="center", fontsize=8, color=DUST)
    a.axvline(90, color=INK, lw=.9, ls=(0, (2, 2)), zorder=4)
    a.text(90, len(order) - .38, "90%", ha="center", va="bottom", fontsize=8.5)
    a.set(xlim=(0, 100), ylim=(-.6, len(order) - .4), yticks=[], xticks=[0, 25, 50, 75, 100], xlabel="Starts that hit the best power by trial 8 (%)")
    a.spines["left"].set_visible(False)
    f.legend(handles=[Rectangle((0, 0), 1, 1, color=SEA, label="Global: any untested power"),
                      Rectangle((0, 0), 1, 1, color=CLAY, label="Local: inside the starting interval")],
             loc="upper left", bbox_to_anchor=(118 / w, 1.0), ncol=2, handlelength=1, handleheight=.8, columnspacing=1.2, borderaxespad=0)
    save(f, "f17_local")


# ---------------------------------------------------------------- 20 continuous side fit
def f20():
    w, h = 214, 150
    f = fig(w, h); a = axes(f, w, h, 34, 30, 6, 8); grid(a)
    pts = [16.465, 20.135, 23.805, 21.970, 18.300]; seen = seen_of(pts)
    q = np.linspace(16.465, 23.805, 7341)
    mu, sd = draw_fit(a, seen, q, lw=1.9)
    i = int(np.argmin(mu))
    a.scatter([q[i]], [mu[i]], s=46, marker="D", color=CLAY, edgecolors="white", linewidths=1, zorder=6)
    a.annotate(f"Predicted minimum\n{q[i]:.3f} W", xy=(q[i], mu[i]), xytext=(19.6, 8.5), fontsize=8.5, color=CLAY, weight="bold", ha="center", va="center",
               arrowprops=dict(arrowstyle="-", color=CLAY, lw=.7, shrinkB=3))
    a.annotate("SE = 11.06 nm", xy=(18.3, 51.93), xytext=(19.15, 51.5), fontsize=8, color=DUST, ha="left", va="center",
               linespacing=1.15)
    a.set(xlim=(15.9, 24.4), ylim=(0, 62), xticks=[16.465, 18.3, 20.135, 21.97, 23.805], yticks=[0, 20, 40, 60], xlabel="Laser power (W)", ylabel="Score (nm)")
    a.set_xticklabels(["16.465", "18.300", "20.135", "21.970", "23.805"], fontsize=7.5)
    assert abs(q[i] - 21.265) < 1e-9 and abs(mu[i] - 24.5775) < 1e-3, (q[i], mu[i])
    save(f, "f20_offgrid")


ALL = dict(f06=f06, f07=f07, f09=f09, f10=f10, f12=f12, f13=f13, f14=f14, f15=f15, f16=f16, f17=f17, f20=f20)
if __name__ == "__main__":
    for name in (sys.argv[1:] or ALL):
        ALL[name]()
