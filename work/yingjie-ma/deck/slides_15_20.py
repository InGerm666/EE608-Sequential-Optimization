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
    s = S.new_slide(prs)
    S.header(s, "Major conclusions", "Conclusions")
    items = [
        ("01   Minimum budget",
         [[m("B"), " = 8 total trials (three starts and five selections) is the smallest budget at which any of the six "
           "policies reaches ", m("H"), " ≥ 0.90 over 2,184 starts."]]),
        ("02   Policy",
         [["GP-LCB (", m("κ"), " = 2, ", m("ℓ"), " = 3.67 W, jackknife noise) hits 2,151 of 2,184 starts (98.49%) and "
           "is the only policy with ≥ 90% in all six conditions at ", m("B"), " = 8."]]),
        ("03   Feasible set",
         [["The search must cover all 14 powers. In 1,067 starts ", m("p"), sup("*"), " lies outside the start interval, "
           "and local search is capped at 1,117 hits (51.1%)."]]),
    ]
    y = 1.70
    for i, (label, runs) in enumerate(items):
        S.column(s, 0.60, y, 6.30, label, i + 1)
        S.text(s, 0.60, y + 0.42, 6.30, 0.85, runs, size=15, name=f"Conclusion {i + 1}")
        y += 1.45
    S.column(s, 7.25, 1.70, 5.48, "04   Fixed budget and adaptive stopping", 4)
    S.table(s, 7.25, 2.12, [2.18, 1.65, 1.65], [
        ["GP-LCB", "Fixed B = 8", "Adaptive stop"],
        ["Mean trials", "8.00", "8.92"],
        ["Hits", "2,151", "2,044"],
        ["Hit rate", "98.49%", "93.59%"],
        ["Worst condition", "95.60%", "61.54%"],
    ], size=15, highlight={(1, 1), (2, 1), (3, 1), (4, 1)}, row_h=0.40, name="Stopping table")
    S.text(s, 7.25, 4.30, 5.48, 0.95, [
        ["Adaptive rule: stop when min", S.subs("p∈U"), ms("t"), " [", m("μ"), ms("t"), " − 2", m("σ"), ms("t"),
         "] ≥ min", S.subs("p∈S"), ms("t"), " ", m("J"), ", with ", m("U"), ms("t"), " the untested powers."],
        [("All 140 adaptive misses occur at 40 kHz, 200 µm.", {"color": S.MUTED})],
    ], size=14, after=4, name="Stop rule")
    S.result(s, 6.05, 0.75, ["Recommended procedure: three starting trials, five GP-LCB selections over all 14 powers, "
                             "then the tested power with the lowest measured ", m("J"), "."], size=16)
    S.footnote(s, "Source: 09_performance.csv, 08_local_global.csv, facts.json (stop_rule). All counts at B = 8 total trials.")


def limitations(prs):
    s = S.new_slide(prs)
    S.header(s, "Major conclusions", "Limitations of the benchmark")
    w = 5.88
    S.column(s, 0.60, 1.70, w, "01   Misses at B = 8", 1)
    S.stat(s, 0.60, 2.12, 1.70, "33", "starts (1.51%)", color=S.CORAL, size=34)
    S.stat(s, 2.35, 2.12, 2.05, "11.59%", "mean relative gap", color=S.CORAL, size=34)
    S.stat(s, 4.50, 2.12, 1.98, "44.6%", "largest gap", color=S.CORAL, size=34)
    S.text(s, 0.60, 3.55, w, 0.80, [["Gap = [", m("J"), "(", m("p̂"), ms("B"), ") − ", m("J"), sup("*"), "] / ",
                                     m("J"), sup("*"), " for the recommended tested power ", m("p̂"), ms("B"), "."]],
           size=14, color=S.MUTED, name="Gap definition")
    S.column(s, 0.60, 4.45, w, "02   Objective", 2)
    S.text(s, 0.60, 4.87, w, 1.00, "J = mean + SD of Sa readings measures roughness and within-area variation only. "
                                   "Pores, burrs and subsurface defects are not measured.", size=14, name="Objective")
    S.column(s, 6.85, 1.70, w, "03   Data", 3)
    S.text(s, 6.85, 2.12, w, 1.60, [
        "One steel plate, 84 areas, one area per power. Overlapping starts reuse the same measurements.",
        [m("p"), sup("*"), " is the best of 14 recorded powers. At 40 kHz, 125 µm the runner-up is 0.79 nm worse, "
         "below the 1.05 nm standard error of ", m("J"), "(", m("p"), sup("*"), ")."],
    ], size=14, after=6, name="Data limits")
    S.column(s, 6.85, 4.45, w, "04   Tuning", 4)
    S.text(s, 6.85, 4.87, w, 1.00, [["The reference ℓ = 2 steps follows the proposal. κ and ℓ were varied on the same plate, so the ℓ = 4 "
                                     "result (", m("B"), sup("90"), " = 7) is in-sample."]],
           size=14, name="Tuning")
    S.result(s, 6.10, 0.65, "The results hold for this plate and this 14-power grid; transfer to new parts needs independent "
                            "measurements.", size=16)
    S.footnote(s, "Source: facts.json (reference GP-LCB: misses8, mean_gap8_of_misses, max_gap8; runner_up_margin_nm; optimum).")


def future(prs):
    s = S.new_slide(prs)
    S.header(s, "Future work", "Future work")
    S.picture(s, "f20_offgrid", 0.60, 1.75, w=4.40)
    S.text(s, 0.60, 4.95, 4.40, 0.70, "Five-point local fit: predicted minimum at 21.265 W (not measured).",
           size=13, color=S.MUTED, name="Figure note")
    x, w = 5.45, 7.28
    S.column(s, x, 1.70, w, "01   Independent plates", 1)
    S.text(s, x, 2.12, w, 0.70, "Repeat the replay on new plates, with repeated areas per power to estimate "
                                "trial-to-trial variance.", size=15, name="Future 1")
    S.column(s, x, 2.95, w, "02   Off-grid recommendation", 2)
    S.text(s, x, 3.37, w, 0.70, "Paired physical trials at 21.265 W (model minimum) and 21.970 W (recorded optimum) "
                                "at 40 kHz, 125 µm.", size=15, name="Future 2")
    S.column(s, x, 4.20, w, "03   FFF parts", 3)
    S.text(s, x, 4.62, w, 0.90, "Apply the same sequential procedure to 3D-printed (FFF) surfaces at several angles, "
                                "with burr and pore metrics added to J.", size=15, name="Future 3")
    S.rect(s, 0.60, 5.98, S.WIDTH, 0.01, S.RULE, "Closing rule")
    S.text(s, 0.60, 6.20, S.WIDTH, 0.55, "Thank you", size=30, bold=True, color=S.GOLD, name="Thank you")


def build(prs):
    descending(prs)
    exploration(prs)
    local_global(prs)
    conclusions(prs)
    limitations(prs)
    future(prs)
