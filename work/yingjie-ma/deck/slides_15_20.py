"""Slides 15-20: key insights, conclusions, limitations, future work.
Every number comes from work/yingjie-ma/report/facts.json or the CSVs named in the footnotes."""
from pptx.enum.text import PP_ALIGN

import style as S
from style import b, m, ms, sup


def descending(prs):
    s = S.new_slide(prs)
    S.header(s, "Key insights", "The hit rate of a fixed test order depends on where the best power lies", size=26)
    S.picture(s, "f15_descending", 0.60, 1.70, w=5.60)
    S.text(s, 0.60, 4.90, 5.60, 0.45,
           "Hit rate against total trials. Left panel: best power among the four highest levels. "
           "Right panel: best power in the middle of the range.", size=12, color=S.MUTED, name="Caption")
    S.table(s, 0.60, 5.45, [3.50, 1.30, 0.80], [
        ["Starts grouped by position of the best power", "Descending power", "GP-LCB"],
        ["Among the four highest levels (1,820 starts)", "100%", "98.2%"],
        ["In the middle of the range (364 starts)", "55.8%", "99.7%"],
    ], size=12, highlight={(1, 2), (2, 2)}, row_h=0.34, name="Group table")
    S.text(s, 0.60, 6.60, 5.60, 0.22, "Hit rate at 8 total trials.", size=11, color=S.MUTED, name="Table note")
    S.text(s, 6.55, 1.75, 6.18, 5.05, [
        "Descending power is the simplest of the six methods. It builds no model and ignores the results "
        "already measured; it tests the powers from high to low in a fixed order. Its pooled hit rate also "
        "exceeds 90%, so we need to ask whether it can replace GP-LCB.",
        "The difference appears once the starts are split by the position of the best power. When the best "
        "power is among the four highest levels, the fixed order begins next to it and hits every time. When "
        "the best power lies in the middle of the range, its hit rate falls to 55.8%, because it must first "
        "work through the high-power region, where the surface quality is poor.",
        "The reason is how each method uses information. A fixed order assumes in advance that the best power "
        "is high, and no measurement changes its next step. A Gaussian process re-estimates the predicted score "
        "and its uncertainty at every untested power after each trial; where the uncertainty is large, "
        "information is missing. GP-LCB uses this to decide where to collect information next, so its hit rate "
        "stays above 98% whether the best power is high or in the middle.",
        "For a new condition we do not know in advance which part of the information is missing. That is the "
        "reason for using a Gaussian process.",
    ], size=14, after=9, name="Argument")
    S.footnote(s, "Source: facts.json (reference, hits8_by_sweep, optimum_index). 2,184 starts across six conditions.")


def exploration(prs):
    """Slide 16: effect of the uncertainty term, as one short account (text agreed with the team)."""
    s = S.new_slide(prs)
    S.header(s, "Key insights", "The uncertainty term lowers early hits and raises hits from trial 7", size=26)
    S.picture(s, "f16_explore", 0.60, 1.70, w=6.40)
    S.text(s, 0.60, 5.32, 6.40, 0.45,
           "GP-LCB hits minus GP-Mean hits over the 2,184 starts, at each total number of trials.",
           size=12, color=S.MUTED, name="Caption")
    S.table(s, 0.60, 5.72, [3.40, 0.60, 0.60, 0.60, 0.60, 0.60], [
        ["Total trials", "4", "5", "6", "7", "8"],
        ["GP-LCB hits minus GP-Mean hits", "−145", "−264", "−37", "+257", "+242"],
    ], size=13, highlight={(1, 4), (1, 5)}, row_h=0.36, name="Difference table")
    S.text(s, 7.40, 1.75, 5.33, 4.60, [
        "GP-LCB and GP-Mean use the same model. GP-LCB considers one more piece of information: at which powers "
        "the model still lacks data.",
        "It therefore tests these poorly known powers first, and its first few trials hit less often. Once this "
        "information is in, the model judges the whole power range more accurately, and by trial 8 it hits "
        "clearly more often.",
        "Collecting information has a cost in the early trials and pays back when the budget reaches 8.",
    ], size=17, after=12, name="Argument", spacing=1.08)
    S.footnote(s, "Source: facts.json (reference, lcb_vs_mean_at8). GP-Mean selects by the predicted score alone; "
                  "same model and starts.")


def local_global(prs):
    """Slide 17: the two questions answered by local and global search (text agreed with the team)."""
    s = S.new_slide(prs)
    S.header(s, "Key insights", "Prior knowledge decides between a local and a full-range search", size=26)
    S.picture(s, "f17_local", 0.60, 1.70, w=5.45)
    S.text(s, 0.60, 4.80, 5.60, 0.45,
           "Starts that hit the best power by trial 8, in each condition. Gold: search over the full range. "
           "Coral: search inside the range of the first three trials.", size=12, color=S.MUTED, name="Caption")
    S.table(s, 0.60, 5.33, [3.90, 0.85, 0.85], [
        ["Hits, grouped by position of the best power", "Local", "Global"],
        ["Inside the initial range (649 starts), by trial 6", "550", "354"],
        ["Inside the initial range (649 starts), by trial 8", "649", "637"],
        ["Outside the initial range (1,067 starts), by trial 8", "0", "1,046"],
    ], size=12, highlight={(1, 1), (3, 2)}, row_h=0.33, name="Local global table")
    S.text(s, 6.55, 1.75, 6.18, 5.00, [
        "We compare local and global search because they answer two different questions.",
        "If earlier experience already tells us that the range of the first three trials contains the best "
        "power, that is prior knowledge. The question is then where the best parameter lies, and restricting "
        "the search to this range finds it with fewer trials: on starts whose best power really lies inside "
        "the range, local search hits earlier than global search.",
        "Without such prior knowledge, the question becomes how to design the next experimental point. The "
        "search then has to cover the full power range, with the model choosing points by how much information "
        "is missing at each power. For starts whose best power lies outside the initial range, only global "
        "search can find it.",
    ], size=15, after=11, name="Argument", spacing=1.06)
    S.footnote(s, "Source: work/xinhai-liu/08_local_global/08_local_global.csv; facts.json (lg_bracketed_miss_at6, "
                  "lg_bracketed_miss_at8, lg_excluded_at8). Both searches use GP-LCB.")


def conclusions(prs):
    """Slide 18: replay results, choice of policy and search range."""
    s = S.new_slide(prs)
    S.header(s, "Major conclusions", "Conclusions of the Optimization Method")
    items = [
        ("Eight trials met the 90% target",
         "In replay, GP-LCB found the best measured power in 2,151 of 2,184 runs (98.49%). Testing eight "
         "of the 14 powers reduced the trial count by 42.9%. The mean score gap was 0.175%."),
        ("GP-LCB was reliable across all six conditions",
         "Five policies reached 90% overall by trial eight. Only GP-LCB reached that target in every "
         "condition. Its lowest hit rate was 95.6%, compared with 55.8% for descending power."),
        ("Two grid steps gave a higher minimum hit rate",
         "A length scale of four steps reached 90% overall in seven trials, one trial sooner than two "
         "steps. Both needed eight trials to reach 90% in every condition. We favor two steps because the "
         "lowest hit rate was 95.6%, versus 94.0% with four steps."),
        ("The starting range can exclude the best power",
         "The best power lay outside the starting range in 1,067 runs. Local search missed it every time. "
         "Full-range GP-LCB found it in 1,046 of those runs by trial eight. We would narrow the range only "
         "with prior evidence."),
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
    """Slide 19: the team's four conclusions and the limitations, on one page, in words only."""
    s = S.new_slide(prs)
    S.header(s, "Major conclusions", "Conclusions and limitations")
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
    S.column(s, 0.60, 1.70, 6.50, "01   Conclusions", 1)
    S.text(s, 0.60, 2.15, 6.50, 4.65,
           [[(claim + " ", {"bold": True}), body] for claim, body in items],
           size=12.5, after=9, name="Conclusions", spacing=1.05)
    S.column(s, 7.45, 1.70, 5.28, "02   Limitations", 2)
    S.text(s, 7.45, 2.15, 5.28, 4.65, [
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
    ], size=12.5, after=9, name="Limitations", spacing=1.05)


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
