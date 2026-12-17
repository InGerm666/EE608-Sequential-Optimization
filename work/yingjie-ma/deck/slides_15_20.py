"""Slides 15-20: key insights, conclusions, limitations, future work.
Every number comes from work/yingjie-ma/report/facts.json or the CSVs named in the footnotes."""
from pptx.enum.text import PP_ALIGN

import style as S
from style import b, m, ms, sup


def descending(prs):
    s = S.new_slide(prs)
    S.header(s, "Key insights", "Descending power versus GP-LCB by location of p*")
    S.picture(s, "f15_descending", 0.60, 1.70, w=7.00)
    S.column(s, 7.95, 1.70, 4.78, "01   Two groups of starts", 1)
    S.text(s, 7.95, 2.12, 4.78, 1.15, [
        [m("p"), sup("*"), " among the four highest powers: five conditions, 1,820 starts."],
        ["Interior ", m("p"), sup("*"), " = 21.970 W: 40 kHz, 125 µm, 364 starts."],
    ], size=14, after=4, name="Groups")
    S.column(s, 7.95, 3.45, 4.78, "02   Hits at B = 8", 2)
    S.table(s, 7.95, 3.87, [1.80, 1.42, 1.56], [
        ["Group", "Descending", "GP-LCB"],
        ["Top-four optimum", "1,820 (100%)", "1,788 (98.2%)"],
        ["Interior optimum", "203 (55.8%)", "363 (99.7%)"],
        ["All starts", "2,023 (92.6%)", "2,151 (98.5%)"],
    ], size=14, highlight={(2, 2), (3, 2)}, row_h=0.40, name="Group table")
    S.result(s, 6.05, 0.70, ["Descending power tests the highest untested power first, so its hit rate depends on ",
                             m("p"), sup("*"), " lying at the top of the grid: 100% there and 55.8% at the interior "
                             "optimum."], size=16)
    S.footnote(s, "Source: facts.json (reference, hits8_by_sweep, optimum_index). B counts total trials.")


def exploration(prs):
    s = S.new_slide(prs)
    S.header(s, "Key insights", "GP-LCB minus GP-Mean hits by budget B")
    S.picture(s, "f16_explore", 0.60, 1.70, w=7.00)
    S.column(s, 7.95, 1.70, 4.78, "01   Paired difference", 1)
    S.text(s, 7.95, 2.12, 4.78, 0.55, [[m("Δ"), "(", m("B"), ") = hits", S.subs("LCB"), "(", m("B"), ") − hits",
                                       S.subs("Mean"), "(", m("B"), ")"]], size=16, name="Delta")
    S.table(s, 7.95, 2.80, [1.60, 1.59, 1.59], [
        ["B", "Δ(B)", "Sign"],
        ["4", "−145", "Mean ahead"],
        ["5", "−264", "Mean ahead"],
        ["6", "−37", "Mean ahead"],
        ["7", "+257", "LCB ahead"],
        ["8", "+242", "LCB ahead"],
    ], size=14, highlight={(5, 0), (5, 1), (5, 2)}, row_h=0.36, name="Delta table")
    S.text(s, 7.95, 5.05, 4.78, 0.50, "At B = 8: 270 starts hit by GP-LCB only, 28 by GP-Mean only.",
           size=13, color=S.MUTED, name="Only counts")
    S.result(s, 6.05, 0.70, ["The 2", m("σ"), ms("t"), " term spends early trials on uncertain powers: hits fall for ",
                             m("B"), " ≤ 6 (−264 at ", m("B"), " = 5) and rise for ", m("B"), " ≥ 7 (+242 at ",
                             m("B"), " = 8)."], size=16)
    S.footnote(s, "Source: facts.json (reference, lcb_vs_mean_at8). GP-Mean is GP-LCB with κ = 0; same GP and starts.")


def local_global(prs):
    s = S.new_slide(prs)
    S.header(s, "Key insights", "Local and global GP-LCB across the 2,184 starts")
    S.picture(s, "f17_local", 0.60, 1.70, w=7.00)
    S.column(s, 7.95, 1.70, 4.78, "01   Starts by position of p*", 1)
    S.table(s, 7.95, 2.12, [1.95, 0.90, 0.93, 1.00], [
        ["Start class", "Starts", "Local", "Global"],
        ["p* in S₃", "468", "468", "468"],
        ["p* inside interval", "649", "649", "637"],
        ["p* outside interval", "1,067", "0", "1,046"],
        ["All", "2,184", "1,117", "2,151"],
    ], size=14, highlight={(3, 2), (4, 2), (4, 3)}, row_h=0.40, name="Partition table")
    S.text(s, 7.95, 4.25, 4.78, 1.20, [
        "Hits at B = 8. Local search: GP-LCB restricted to untested powers inside [min S₃, max S₃].",
        "Inside the interval local search reaches 649/649 and global search 637/649.",
    ], size=14, color=S.MUTED, after=4, name="Notes")
    S.result(s, 6.05, 0.70, ["Local search is capped at 1,117 hits (51.1%) by the reachability result of slide 5; "
                             "global GP-LCB reaches 2,151 (98.5%) at ", m("B"), " = 8."], size=16)
    S.footnote(s, "Source: work/xinhai-liu/08_local_global/08_local_global.csv; facts.json (lg_*_at8, local_ceiling_pooled).")


def conclusions(prs):
    """Slide 18: four high-level conclusions, in words only (text agreed with the team)."""
    s = S.new_slide(prs)
    S.header(s, "Major conclusions", "Conclusions")
    items = [
        ("Intuition about the next trial can be turned into a computable criterion.",
         "We express the practical judgment of which power to test next as a quantitative trade-off between the "
         "model's prediction and its uncertainty, and use it as the selection criterion. Every choice then has a "
         "theoretical basis, and replaying existing data can check whether the criterion itself is meaningful."),
        ("Uncertainty should enter the selection criterion.",
         "We include the model's prediction error for each untested power together with its predicted value, and "
         "test the criterion on conditions whose optima lie at different positions. The resulting policy stays "
         "stable across conditions and does not rely on assumptions about the shape of the response curve."),
        ("The search range should be decided as part of the problem.",
         "We write the powers allowed for testing as an explicit feasible set, and compare a full-range search with "
         "a search confined to the range of the initial trials. This shows, before any algorithm is chosen, whether "
         "the best power is reachable. A loss caused by the range cannot be recovered by the selection criterion."),
        ("The number of trials should be fixed before the experiment.",
         "We compare a fixed budget with a model-based stopping criterion on the same initial combinations. With "
         "few samples the fixed budget is more reliable, because the model's confidence intervals do not yet "
         "support a decision to stop early."),
    ]
    w = 5.87
    for i, (claim, body) in enumerate(items):
        x = 0.60 + (i % 2) * 6.27
        y = 1.70 + (i // 2) * 2.62
        S.column(s, x, y, w, f"0{i + 1}", i + 1)
        S.text(s, x, y + 0.50, w, 2.00, [[(claim, {"bold": True, "size": 17})], body], size=14, after=7,
               name=f"Conclusion {i + 1}", spacing=1.08)


def _essay(s, paragraphs, y=1.85, size=17):
    S.text(s, 0.60, y, 10.60, 4.60, paragraphs, size=size, after=14, name="Essay", spacing=1.12)


def limitations(prs):
    """Slide 19: limitations as a short essay, in words only (text agreed with the team)."""
    s = S.new_slide(prs)
    S.header(s, "Major conclusions", "Limitations")
    _essay(s, [
        "Experimental data from the physical world are expensive, and we could not find a public data set complete "
        "enough to test this method fully. The steel-plate data used here are richer than our own FFF measurements, "
        "but they still contain measurements only at a limited set of discrete power levels. The best power "
        "therefore means the best of the recorded powers. A power recommended by the optimization can fall between "
        "two levels; such a point does not exist in the original data and cannot be verified with it.",
        "The method has also not yet been tested in real processing. Only when selection, processing and "
        "measurement are connected in a closed loop can we confirm whether it can be used to choose trials in "
        "practice.",
        "Finally, this study optimizes a single parameter, laser power, under fixed operating conditions, and has "
        "not been extended to several parameters at once. As the number of parameters grows, the number of points "
        "the algorithm needs to test rises quickly, beyond what real experiments can afford.",
    ])


def future(prs):
    """Slide 20: future work as a short essay, in words only (text agreed with the team)."""
    s = S.new_slide(prs)
    S.header(s, "Future work", "Future work")
    _essay(s, [
        "The next step is to close the loop in a real experiment: the algorithm proposes the next power, the part "
        "is processed and measured, and the result is returned to the model. The first test is to measure the power "
        "that the algorithm recommends but the original data do not contain, and to check whether it improves on "
        "the best recorded power.",
        "We then plan to bring the method back to its original goal, laser polishing of FFF-printed parts: finding "
        "the best parameters for surfaces at different inclination angles, and adding quality measures beyond "
        "roughness, such as burrs and pores, to the score.",
        "Finally, we want to extend the selection from laser power alone to several process parameters. This "
        "requires studying how to search a higher-dimensional parameter space with only a small number of trials.",
    ])
    S.rect(s, 0.60, 5.98, S.WIDTH, 0.01, S.RULE, "Closing rule")
    S.text(s, 0.60, 6.20, S.WIDTH, 0.55, "Thank you", size=30, bold=True, color=S.GOLD, name="Thank you")


def build(prs):
    descending(prs)
    exploration(prs)
    local_global(prs)
    conclusions(prs)
    limitations(prs)
    future(prs)
