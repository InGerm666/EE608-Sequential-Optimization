"""Slides 10-14: Validation (six sweeps, matched replay, main result, every condition, robustness)."""
from style import *

TT = "total trials (three starting trials included)"


def build(prs):
    # 10 Six sweeps
    s = new_slide(prs)
    header(s, "Validation", "Six sweeps on one steel plate: the optimum sits at high power")
    picture(s, "f10_sweeps", LEFT, 1.75, w=7.5)
    x, w = 8.50, 4.23
    column(s, x, 1.75, w, "01   Dataset")
    text(s, x, 2.30, w, 1.0, "84 areas: 6 conditions × 14 powers.", size=18)
    stat(s, x, 3.30, w, "5 of 6", "sweeps have their optimum at high power")
    key_line(s, 5.20, 1.3, "Maximum power is not always best: one sweep rises from 25.04 to 113.49 nm.", size=18, x=x, w=w)
    footnote(s, "A. Temmler (2020), Mendeley Data V1, CC BY 4.0. 558 valid white-light interferometry readings; diamonds mark the minima.")

    # 11 Matched replay
    s = new_slide(prs)
    header(s, "Validation", "Matched replay: every policy sees the same starts")
    cw, gap = 3.85, 0.29
    xs = [LEFT + i * (cw + gap) for i in range(3)]
    column(s, xs[0], 1.75, cw, "01   Starts", 1)
    stat(s, xs[0], 2.35, cw, "2,184", "starts = 364 triples × 6 conditions")
    text(s, xs[0], 3.85, cw, 1.4, [[b("468", color=GOLD), " already contain the optimum"],
                                   [b("1,716", color=GOLD), " need more trials"]], size=18, after=6)
    column(s, xs[1], 1.75, cw, "02   Fair test", 2)
    stat(s, xs[1], 2.35, cw, "144,144", "hidden-label checks, 0 decisions changed")
    text(s, xs[1], 3.85, cw, 1.4, "Each policy sees only the scores it queries.", size=18)
    column(s, xs[2], 1.75, cw, "03   Metric", 3)
    stat(s, xs[2], 2.35, cw, "H(B)", "hit rate after B " + TT, color=TEXT)
    text(s, xs[2], 3.85, cw, 1.4, [[b("90%", color=GOLD), " target = 1,966 pooled hits"]], size=18)
    key_line(s, 5.55, 0.9, "Same starts, same scores: any difference comes from the policy.")
    footnote(s, "A hit: the search measured the best of the 14 recorded powers in that condition. Budgets count " + TT + ".")

    # 12 Main result
    s = new_slide(prs)
    header(s, "Validation", "Main result: GP-LCB hits 98.49% at 8 total trials")
    picture(s, "f12_convergence", LEFT, 1.70, w=8.4)
    x, w = 9.30, 3.43
    stat(s, x, 1.85, w, "2,151", "of 2,184 hits (98.49%) at 8 total trials")
    text(s, x, 3.55, w, 1.4, [[b("8", color=GOLD), " is the smallest budget at which any policy reaches 90%"]], size=18)
    text(s, x, 4.95, w, 0.8, [[b("9", color=CORAL), " for GP-Mean"]], size=18)
    key_line(s, 5.85, 0.85, "One extra trial lifts GP-LCB from 89.19% to 98.49%.", size=16, x=x, w=w)
    footnote(s, "Budget = " + TT + ". Hit: best of the 14 recorded powers measured. Descending power is the high-to-low baseline.")

    # 13 Every condition
    s = new_slide(prs)
    header(s, "Validation", "GP-LCB is the only policy at 90% or more in all six conditions")
    picture(s, "f13_heat", LEFT, 1.75, w=7.9)
    x, w = 8.85, 3.88
    stat(s, x, 1.85, w, "95.6%", "GP-LCB worst case: 40 kHz, 200 µm")
    table(s, x, 3.55, [2.4, 1.48], [["Worst condition", "Hit rate"], ["GP-LCB", "95.6%"], ["EI", "71.7%"],
                                    ["Descending power", "55.8%"]], size=16, highlight={(1, 1)}, row_h=0.42)
    key_line(s, 5.45, 1.2, "Only GP-LCB passes 90% in every condition at 8 total trials.", size=18, x=x, w=w)
    footnote(s, "Hit rate at 8 total trials (three starting trials included); 364 starts per condition.")

    # 14 Robustness
    s = new_slide(prs)
    header(s, "Validation", "Robustness: the result survives model changes")
    picture(s, "f14_knobs", LEFT, 1.80, w=8.2, crop_right=0.36)
    x, w = 9.20, 3.53
    stat(s, x, 1.85, w, "2,085", "hits without the jackknife error, vs 2,151 with it")
    text(s, LEFT, 5.10, 8.2, 0.8, [[b("Length scale 4", color=GOLD), " reaches 90% in 7 total trials."]], size=18)
    key_line(s, 5.75, 0.95, "Caveat: length scale 4 was tuned on the same plate.", size=20, x=LEFT, w=WIDTH)
    text(s, x, 3.55, w, 1.2, "Noise estimates matter: dropping them loses 66 hits.", size=18)
    footnote(s, "Panels: exploration weight and length scale. Budgets count " + TT + ". One setting varied at a time; hit counts out of 2,184.")
