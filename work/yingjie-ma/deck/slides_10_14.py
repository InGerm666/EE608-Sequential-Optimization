"""Slides 10-14: data set, replay protocol, pooled result, per-condition result, sensitivity.
Every number comes from work/yingjie-ma/report/facts.json or the CSVs named in the footnotes."""
import style as S
from style import b, m, ms, sup

K = "Validation"


def data_set(prs):
    s = S.new_slide(prs)
    S.header(s, K, "Five of six sweeps favor the upper end of the power range")
    S.picture(s, "f10_sweeps", 0.60, 1.70, w=7.05)
    S.column(s, 7.95, 1.70, 4.78, "01   Measurements", 1)
    S.text(s, 7.95, 2.12, 4.78, 1.25, [
        "The 84 areas cover 6 combinations of frequency and spot diameter, each at 14 powers from 9.125 to 32.980 W in 1.835 W steps.",
        "We used 558 of 588 Sa scans in the 5–10 µm band (3–7 per area).",
    ], size=14, after=4, name="Measurements")
    S.column(s, 7.95, 3.55, 4.78, "02   Recorded optimum per condition", 2)
    # P(best): bootstrap of each area's scans, 5,000 resamples, seed 0 (work/yi-lu/fig01_response.py).
    S.table(s, 7.95, 3.95, [1.40, 0.82, 0.80, 0.93, 0.83], [
        ["Condition", "p* (W)", "J (nm)", "Margin (nm)", "P(best)"],
        ["40 kHz, 125 µm", "21.970", "25.04", "0.79", "71.3%"],
        ["60 kHz, 125 µm", "31.145", "20.14", "2.35", "78.2%"],
        ["80 kHz, 125 µm", "31.145", "20.64", "0.91", "62.7%"],
        ["40 kHz, 140 µm", "27.475", "21.42", "7.63", "99.7%"],
        ["40 kHz, 160 µm", "32.980", "20.41", "2.72", "81.5%"],
        ["40 kHz, 200 µm", "29.310", "24.88", "0.93", "62.5%"],
    ], size=12, highlight={(1, 0), (1, 1)}, row_h=0.30, name="Optimum table")
    S.result(s, 6.20, 0.60,
             "In five sweeps, one of the four highest powers scored best. In our example, 21.970 W beat "
             "20.135 W by just 0.79 nm. If 20.135 W is the best a search finds, we count a miss.", size=16)
    S.footnote(s, "A. Temmler et al. (2020), Mendeley Data V1, CC BY 4.0. Diamonds mark the best recorded power (p*). "
                  "Margin is the gap to the next lowest score. P(best) shows how often p* ranked first "
                  "in 5,000 bootstrap resamples of scans within each area.")


def replay(prs):
    s = S.new_slide(prs)
    S.header(s, K, "Replay protocol: all starting triples and the hit-rate metric")
    w = 3.77
    S.column(s, 0.60, 1.70, w, "01   Starts", 1)
    S.stat(s, 0.60, 2.15, w, "2,184", "C(14, 3) = 364 triples × 6 conditions")
    S.text(s, 0.60, 3.40, w, 1.0, [[b("468", color=S.GOLD), " starts already contain p*"],
                                   [b("1,716", color=S.GOLD), " starts need further trials"]],
           size=15, after=3, name="Start split")
    x2 = 0.60 + 4.18
    S.column(s, x2, 1.70, w, "02   Hidden labels", 2)
    S.stat(s, x2, 2.15, w, "144,144", "decisions re-run with altered hidden scores")
    S.text(s, x2, 3.40, w, 1.0, "A policy sees J only at the powers it has tested. Altering the untested scores "
                                "changed none of the checked decisions.", size=15, name="Leakage check")
    x3 = 0.60 + 8.36
    S.column(s, x3, 1.70, w, "03   Target", 3)
    S.stat(s, x3, 2.15, w, "1,966", "pooled hits for H ≥ 0.90 (328 per condition)")
    S.text(s, x3, 3.40, w, 1.0, [[m("B"), " counts all trials, the three starts included. Ties in "
                                  "minimum ", m("B"), " are broken by the worst condition."]], size=15, name="Target")
    S.column(s, 0.60, 4.55, S.WIDTH, "04   Hit-rate metric", 4)
    S.text(s, 0.60, 5.00, S.WIDTH, 0.55, [[m("H"), ms("π"), "(", m("B"), ") = (1/|", m("A"), "|) Σ", S.subs("a∈A"),
                                          " 1{ ", m("p"), sup("*"), " ∈ ", m("S"), ms("B"), "(", m("a"), ") },      ",
                                          m("B"), sup("90"), " = min { ", m("B"), " : ", m("H"), ms("π"), "(", m("B"),
                                          ") ≥ 0.90 }"]], size=20, name="Metric")
    S.result(s, 6.05, 0.62, "All six policies run on the same 2,184 starts and the same recorded scores, so hit counts "
                            "are paired comparisons.", size=16)
    S.footnote(s, "Sources: work/xinhai-liu/03_simulation/replay.py, test_replay.py; facts.json (N_starts, "
                  "hidden_label_checks, need_90_pooled).")


def pooled(prs):
    s = S.new_slide(prs)
    S.header(s, K, "Comparing six search policies across trial budgets")
    S.picture(s, "f12_convergence", 0.60, 1.70, w=6.95)
    S.column(s, 7.85, 1.70, 4.88, "01   Hit rates across 2,184 starts", 1)
    S.table(s, 7.85, 2.12, [1.95, 0.95, 0.95, 1.03], [
        ["Policy", "B = 7", "B = 8", "B₉₀"],
        ["GP-LCB", "89.19%", "98.49%", "8"],
        ["EI", "82.74%", "93.09%", "8"],
        ["Descending power", "87.82%", "92.63%", "8"],
        ["Bisection", "83.56%", "92.54%", "8"],
        ["Two-step EI", "83.15%", "91.44%", "8"],
        ["GP-Mean", "77.43%", "87.41%", "9"],
    ], size=15, highlight={(1, 0), (1, 2)}, row_h=0.40, name="Pooled table")
    S.text(s, 7.85, 5.05, 4.88, 0.50, "B₉₀ is the first trial count to reach a 90% hit rate.",
           size=13, color=S.MUTED, name="Target note")
    # Trial eight adds 203 hits. The gap averages 11.59% over the 33 misses alone.
    S.result(s, 6.05, 0.70, "GP-LCB found the best measured power in 2,151 of 2,184 runs. Testing 8 of 14 powers "
             "cut the trial count by 42.9%. The best score found averaged 0.175% above the measured minimum.", size=16)
    S.footnote(s, "EE 608 convergence and performance results (Figures 05 and 09). Each run starts with three powers. "
               "The score gap is relative to each condition’s minimum.")


def by_condition(prs):
    s = S.new_slide(prs)
    S.header(s, K, "Evaluating reliability across six operating conditions")
    S.picture(s, "f13_heat", 0.60, 1.75, w=7.90)
    S.column(s, 8.85, 1.70, 3.88, "01   Reliability at eight trials", 1)
    # All 161 misses for descending power occur in the 40 kHz, 125 µm sweep.
    S.table(s, 8.85, 2.12, [1.80, 1.00, 1.08], [
        ["Policy", "Lowest", "≥90%"],
        ["GP-LCB", "95.6%", "6/6"],
        ["EI", "71.7%", "5/6"],
        ["Descending", "55.8%", "5/6"],
        ["Bisection", "87.1%", "5/6"],
        ["Two-step EI", "82.7%", "4/6"],
        ["GP-Mean", "78.3%", "3/6"],
    ], size=15, highlight={(1, 0), (1, 1), (1, 2)}, row_h=0.40, name="Worst table")
    S.text(s, 8.85, 5.05, 3.88, 0.60, "The last column counts conditions with at least 328 hits in 364 starts.",
           size=13, color=S.MUTED, name="B90 note")
    S.result(s, 6.05, 0.70, "Descending power reached 92.63% overall but only 55.8% at 40 kHz and 125 µm. "
             "We favor GP-LCB because its lowest hit rate was 95.6% (348 of 364 starts at 40 kHz and 200 µm).", size=16)
    S.footnote(s, "EE 608 replay results, Figures 05 and 09. Each heatmap cell shows the hit rate for one policy "
               "and one condition at eight total trials.")


def sensitivity(prs):
    s = S.new_slide(prs)
    S.header(s, K, "Testing how model settings affect GP-LCB performance")
    S.picture(s, "f14_knobs", 0.60, 1.75, w=6.40, crop_right=0.36)
    S.text(s, 0.60, 4.40, 6.40, 1.40, [
        "Higher κ favors uncertain powers. At eight trials, κ = 2 gave more hits than either extreme (κ = 0 or 4).",
        "Using jackknife estimates of measurement noise raised the lowest hit rate from 83.2% to 95.6%.",
    ], size=14, after=4, name="Definitions")
    S.column(s, 7.30, 1.70, 5.43, "01   One setting changed at a time", 1)
    S.table(s, 7.30, 2.12, [2.30, 1.00, 1.05, 1.08], [
        ["Setting", "Hits B = 8", "B₉₀ pooled", "Worst %"],
        ["κ = 0 (GP-Mean)", "1,909", "9", "78.3"],
        ["κ = 1", "2,050", "8", "88.5"],
        ["κ = 2, ℓ = 2 (reference)", "2,151", "8", "95.6"],
        ["κ = 4", "1,870", "9", "53.6"],
        ["ℓ = 1 step", "1,952", "9", "67.0"],
        ["ℓ = 4 steps", "2,159", "7", "94.0"],
        ["No jackknife noise", "2,085", "8", "83.2"],
    ], size=14, highlight={(3, 0), (3, 1), (3, 2), (3, 3)}, row_h=0.40, name="Sensitivity table")
    # Length 4 gains eight hits overall but loses 21 at 40 kHz and 125 µm.
    S.result(s, 6.00, 0.78, "Increasing ℓ from 2 to 4 cut the pooled 90% budget from eight trials to seven. Both settings needed "
             "eight trials to reach 90% in every condition. We retain ℓ = 2 for its higher minimum hit rate (95.6% vs. 94.0%).", size=16)
    S.footnote(s, "EE 608 GP sensitivity results on one plate. Filled dots show the pooled budget and open circles show "
               "the budget for all six conditions. One grid step equals 1.835 W.")


def build(prs):
    data_set(prs)
    replay(prs)
    pooled(prs)
    by_condition(prs)
    sensitivity(prs)
