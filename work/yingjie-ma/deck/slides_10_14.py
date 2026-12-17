"""Slides 10-14: data set, replay protocol, pooled result, per-condition result, sensitivity.
Every number comes from work/yingjie-ma/report/facts.json or the CSVs named in the footnotes."""
import style as S
from style import b, m, ms, sup

K = "Validation"


def data_set(prs):
    s = S.new_slide(prs)
    S.header(s, K, "Data set: Temmler et al. (2020), six power sweeps")
    S.picture(s, "f10_sweeps", 0.60, 1.70, w=7.25)
    S.column(s, 8.20, 1.70, 4.53, "01   Measurements", 1)
    S.text(s, 8.20, 2.12, 4.53, 1.25, [
        "84 areas: 6 conditions (frequency, spot diameter) × 14 powers, 9.125–32.980 W in 1.835 W steps.",
        "3–7 valid scans per area (558 of 588); Sa in the 5–10 µm band.",
    ], size=14, after=4, name="Measurements")
    S.column(s, 8.20, 3.55, 4.53, "02   Recorded optimum per condition", 2)
    S.table(s, 8.20, 3.95, [1.45, 1.05, 0.95, 1.08], [
        ["Condition", "p* (W)", "J (nm)", "Margin (nm)"],
        ["40 kHz, 125 µm", "21.970", "25.04", "0.79"],
        ["60 kHz, 125 µm", "31.145", "20.14", "2.35"],
        ["80 kHz, 125 µm", "31.145", "20.64", "0.91"],
        ["40 kHz, 140 µm", "27.475", "21.42", "7.63"],
        ["40 kHz, 160 µm", "32.980", "20.41", "2.72"],
        ["40 kHz, 200 µm", "29.310", "24.88", "0.93"],
    ], size=13, highlight={(1, 0), (1, 1)}, row_h=0.30, name="Optimum table")
    S.result(s, 6.20, 0.60, [m("p"), sup("*"), " lies among the four highest powers in five conditions; "
                             "at 40 kHz, 125 µm it is interior (21.970 W, index 7 of 0–13)."], size=16)
    S.footnote(s, "A. Temmler et al. (2020), Mendeley Data V1, CC BY 4.0. Margin: J of the second-best power minus J(p*). "
                  "Diamonds in the figure mark p*.")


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
    S.header(s, K, "Pooled hit rate H(B) of the six policies over 2,184 starts")
    S.picture(s, "f12_convergence", 0.60, 1.70, w=6.95)
    S.column(s, 7.85, 1.70, 4.88, "01   Hits at B = 7 and B = 8", 1)
    S.table(s, 7.85, 2.12, [1.95, 0.95, 0.95, 1.03], [
        ["Policy", "B = 7", "B = 8", "B₉₀"],
        ["GP-LCB", "1,948", "2,151", "8"],
        ["EI", "1,807", "2,033", "8"],
        ["Descending power", "1,918", "2,023", "8"],
        ["Bisection", "1,825", "2,021", "8"],
        ["Two-step EI", "1,816", "1,997", "8"],
        ["GP-Mean", "1,691", "1,909", "9"],
    ], size=15, highlight={(1, 0), (1, 2)}, row_h=0.40, name="Pooled table")
    S.text(s, 7.85, 5.05, 4.88, 0.50, "90% pooled = 1,966 hits.", size=13, color=S.MUTED, name="Target note")
    S.result(s, 6.05, 0.70, ["The minimum budget with ", m("H"), " ≥ 0.90 pooled is ", m("B"), " = 8 (five policies; "
                             "GP-Mean needs 9). At ", m("B"), " = 8 GP-LCB has 2,151 hits (98.49%); at ", m("B"),
                             " = 7 it has 1,948 (89.19%)."], size=16)
    S.footnote(s, "Source: work/xinhai-liu/09_performance/09_performance.csv. B counts total trials, the three starts included.")


def by_condition(prs):
    s = S.new_slide(prs)
    S.header(s, K, "Hit rate at B = 8 in each of the six conditions")
    S.picture(s, "f13_heat", 0.60, 1.75, w=7.90)
    S.column(s, 8.85, 1.70, 3.88, "01   Worst condition at B = 8", 1)
    S.table(s, 8.85, 2.12, [1.80, 1.00, 1.08], [
        ["Policy", "Worst %", "B₉₀ all"],
        ["GP-LCB", "95.6", "8"],
        ["EI", "71.7", "9"],
        ["Descending", "55.8", "9"],
        ["Bisection", "87.1", "9"],
        ["Two-step EI", "82.7", "10"],
        ["GP-Mean", "78.3", "10"],
    ], size=15, highlight={(1, 0), (1, 1), (1, 2)}, row_h=0.40, name="Worst table")
    S.text(s, 8.85, 5.05, 3.88, 0.60, "B₉₀ all: smallest B with ≥ 90% in every condition.", size=13,
           color=S.MUTED, name="B90 note")
    S.result(s, 6.05, 0.70, ["Among the five policies with pooled ", m("B"), sup("90"), " = 8, GP-LCB has the highest worst-"
                             "condition rate: ≥ 90% in all six conditions, minimum 95.6% (348/364) at 40 kHz, 200 µm."],
             size=16)
    S.footnote(s, "Source: 09_performance.csv and facts.json (hits8_by_sweep). Each cell: hits of 364 starts at B = 8.")


def sensitivity(prs):
    s = S.new_slide(prs)
    S.header(s, K, "Sensitivity of GP-LCB to κ, the length scale ℓ and the noise model")
    S.picture(s, "f14_knobs", 0.60, 1.75, w=6.40, crop_right=0.36)
    S.text(s, 0.60, 4.40, 6.40, 1.40, [
        [m("κ"), " weights the uncertainty in ", m("μ"), ms("t"), " − ", m("κ"), m("σ"), ms("t"), "; ", m("κ"),
         " = 0 is GP-Mean."],
        [m("ℓ"), " is the Matérn length scale in grid steps (1 step = 1.835 W)."],
        ["Noise model: ", m("e"), ms("i"), sup("2"), "/", m("s"), sup("2"), " on the diagonal of ", m("A"),
         ", or a 10", sup("−6"), " nugget only."],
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
    S.result(s, 6.00, 0.78, ["Removing the jackknife noise lowers hits at ", m("B"), " = 8 from 2,151 to 2,085. ", m("ℓ"),
                             " = 4 steps gives pooled ", m("B"), sup("90"), " = 7 (2,046 hits at ", m("B"),
                             " = 7), but it was selected on the same plate."], size=16)
    S.footnote(s, "Source: facts.json (variants, noise_free_lcb). Figure: trials to reach 90%, pooled (filled) and in every "
                  "condition (open).")


def build(prs):
    data_set(prs)
    replay(prs)
    pooled(prs)
    by_condition(prs)
    sensitivity(prs)
