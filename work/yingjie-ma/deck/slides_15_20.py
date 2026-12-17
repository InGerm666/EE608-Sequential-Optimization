"""Slides 15-20: key insights, conclusions, future work."""
from style import *


def side(s, fig, items, w=7.3):
    picture(s, fig, LEFT, 1.70, w=w)
    x, cw = LEFT + w + 0.45, WIDTH - w - 0.45
    for n, (label, body, y) in enumerate(items, 1):
        column(s, x, y, cw, f"{n:02d}   {label}", n)
        text(s, x, y + 0.55, cw, 1.3, body, size=17, name=f"Column {n} body")


def build(prs):
    # 15
    s = new_slide(prs)
    header(s, "Key insights", "Descending power wins only when the optimum is high")
    side(s, "f15_descending", [
        ("Optima at the top", "5 of 6 optima are among the top 4 powers.", 1.70),
        ("Early lead", "Descending power finds them quickly, so it leads at 5 total trials.", 3.20)])
    key_line(s, 6.00, 0.70, "With the optimum at the top, a fixed order is enough; elsewhere it fails.", size=20)
    footnote(s, "Six sweeps, 2,184 starts; total trials counted including the 3 starts.")

    # 16
    s = new_slide(prs)
    header(s, "Key insights", "Exploration costs early and pays by trial 8")
    side(s, "f16_explore", [
        ("At trial 8", [[("270", {"bold": True, "color": GOLD}), " starts hit by LCB-only"],
                        [("28", {"bold": True, "color": CORAL}), " starts hit by Mean-only"]], 1.70),
        ("Net gain", [[("+242", {"bold": True, "color": GOLD}), " hits for GP-LCB after 8 total trials."]], 3.20)])
    key_line(s, 6.00, 0.70, "Exploration is a loss at 5 total trials and a clear win at 8.", size=20)
    footnote(s, "Same 2,184 starts, same fitting; LCB-only and Mean-only count hits only one policy makes.")

    # 17
    s = new_slide(prs)
    header(s, "Key insights", "The search range matters more than the rule")
    side(s, "f17_local", [
        ("Local cap", [[("1,117", {"bold": True, "color": GOLD}), " of 2,184 (", ("51.1%", {"bold": True, "color": GOLD}),
                        ") is the best a search inside the starting interval can do."]], 1.70),
        ("1,716 initial misses", "649 bracket the optimum; 1,067 do not. Local search recovers 0 of those 1,067; global search recovers 1,683 by trial 8.", 3.10)])
    key_line(s, 6.00, 0.70, "Choose the range first, then the acquisition rule.", size=20)
    footnote(s, "Both searches use GP-LCB; counts are total trials = 8 unless noted.")

    # 18
    s = new_slide(prs)
    header(s, "Major conclusions", "Recommendation: 3 starts + 5 GP-LCB trials, full range")
    column(s, LEFT, 1.70, WIDTH, "01   Fixed budget of 8 total trials", 1)
    stat(s, LEFT, 2.45, 3.6, "98.49%", "hit rate, 2,151 of 2,184 starts at 8 total trials")
    stat(s, LEFT + 4.1, 2.45, 3.6, "93.59%", "adaptive stopping: 2,044 hits, mean 8.92 total trials", color=CORAL)
    stat(s, LEFT + 8.2, 2.45, 3.9, "≥ 95.6%", "worst condition, fixed budget")
    column(s, LEFT, 4.15, WIDTH, "02   Why fixed", 2)
    text(s, LEFT, 4.70, WIDTH, 0.9,
         "Three starts, then five GP-LCB trials over the full range. The fixed budget beats adaptive stopping and costs fewer trials on average.",
         size=18, name="Why fixed")
    key_line(s, 5.95, 0.75, "Fix the budget at 8 total trials; do not stop adaptively.", size=22)
    footnote(s, "Reference settings: kappa = 2, length scale 3.670 W; 2,184 starts across six sweeps.")

    # 19
    s = new_slide(prs)
    header(s, "Major conclusions", "Limits: what the 98.49% does not show")
    half = 5.8
    column(s, LEFT, 1.70, half, "01   Cost of a miss", 1)
    stat(s, LEFT, 2.45, 2.8, "11.59%", "mean score gap over the 33 misses", color=CORAL)
    stat(s, LEFT + 3.0, 2.45, 2.8, "44.6%", "worst gap", color=CORAL)
    text(s, LEFT, 4.05, half, 1.0, "The 33 misses at 8 total trials are rare but can cost much.", size=17, name="Miss body")
    x2 = LEFT + half + 0.53
    column(s, x2, 1.70, half, "02   Scope of the data", 2)
    text(s, x2, 2.25, half, 3.2,
         ["All data come from one steel plate.", "The length scale was tuned on the same plate.",
          "The optimum means the best recorded power of 14, not the true optimum."],
         size=17, name="Scope body", after=10)
    key_line(s, 5.95, 0.75, "The result is a benchmark on recorded data, not a guarantee.", size=22)
    footnote(s, "Score gap = relative excess of the chosen power's score over the sweep minimum.")

    # 20
    s = new_slide(prs)
    header(s, "Future work", "Next: independent plates and real FFF parts")
    picture(s, "f20_offgrid", LEFT, 1.75, w=4.3)
    text(s, LEFT, 4.85, 4.3, 0.9, "Model prediction 21.265 W vs recorded best 21.970 W: untested.", size=14, color=MUTED, name="Figure note")
    x, cw = 5.45, 7.28
    items = [("Independent plates", "Repeat the study on plates other than the one used here.", 1.70),
             ("Off-grid test", "Compare 21.265 W with 21.970 W in paired physical trials.", 2.85),
             ("The real goal", "FFF 3D-printed parts at different surface angles, adding burrs and pores.", 4.00)]
    for n, (label, body, y) in enumerate(items, 1):
        column(s, x, y, cw, f"{n:02d}   {label}", n)
        text(s, x, y + 0.50, cw, 0.6, body, size=17, name=f"Column {n} body")
    rect(s, LEFT, 5.98, WIDTH, 0.01, RULE, "Thank-you rule")
    text(s, LEFT, 6.12, WIDTH, 0.6, "Thank you", size=30, bold=True, color=GOLD, name="Thank you")
