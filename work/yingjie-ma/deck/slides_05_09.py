"""Slides 5-9: feasible decisions, regression, six policies, trial selection, worked example."""
import style as S
from style import b, it, sub

K = "Proposed solution"


def build(prs):
    # 5 Feasible decisions
    s = S.new_slide(prs)
    S.header(s, K, "Three starts leave 11 feasible powers for trial 4")
    S.column(s, 0.60, 1.75, 5.6, "01   Initial measurements, 40 kHz, 125 µm")
    S.table(s, 0.60, 2.45, [1.4, 2.1, 2.1],
            [["Trial", "Power (W)", "Score (nm)"],
             ["1", "10.960", "80.68"], ["2", "12.795", "44.52"], ["3", "14.630", "37.63"]],
            size=18, highlight={(3, 2)}, row_h=0.55)
    S.column(s, 7.00, 1.75, 5.73, "02   Feasible set")
    S.text(s, 7.00, 2.45, 5.73, 2.4,
           [["11 untested powers remain. The set is finite, so a minimum exists."],
            ["The response is not convex, so we enumerate every candidate."]],
           size=18, after=14, name="Body")
    S.key_line(s, 5.45, 0.9, "No convexity to exploit: compare all 11 candidates directly.", size=22)
    S.footnote(s, "Worked example: 40 kHz, 125 µm. Scores are the roughness-plus-spread score J (nm).")

    # 6 Regression
    s = S.new_slide(prs)
    S.header(s, K, "A Gaussian process scores the 11 untested powers")
    S.column(s, 0.60, 1.75, 4.6, "01   The model")
    S.text(s, 0.60, 2.45, 4.6, 3.2,
           [["Matérn 5/2 kernel, length scale of 2 grid steps."],
            ["Jackknife error on the diagonal."],
            ["Output: predicted mean and SD at each untested power."],
            ["The fit is strictly convex, solved as a linear system."]],
           size=17, after=10, name="Body")
    S.picture(s, "f06_fit", 5.60, 1.70, w=7.13)
    S.footnote(s, "Predictions before trial 4 (Gaussian process fit to the first three measurements).")

    # 7 Six policies
    s = S.new_slide(prs)
    S.header(s, K, "Six policies choose the fourth power")
    S.table(s, 0.60, 1.75, [2.7, 7.4, 2.03],
            [["Policy", "Selection rule", "Trial 4 (W)"],
             ["GP-Mean", "Lowest predicted mean", "16.465"],
             ["GP-LCB", "Lowest μ − 2σ", "20.135"],
             ["EI", "Highest expected improvement", "18.300"],
             ["Two-step EI", "EI now plus best EI next trial", "18.300"],
             ["Descending power", "Highest untested power", "32.980"],
             ["Bisection", "Split the widest open interval", "25.640"]],
            size=18, highlight={(2, 0), (2, 2)}, row_h=0.56, align=["l", "l", "r"])
    S.key_line(s, 5.85, 0.7, "Same three starts, six different fourth trials.", size=22)
    S.footnote(s, "Each policy then recommends the tested power with the lowest measured score.")

    # 8 Trial selection
    s = S.new_slide(prs)
    S.header(s, K, "GP-LCB tests 20.135 W; trial 4 reshapes the prediction")
    S.column(s, 0.60, 1.75, 4.6, "01   Selection and update")
    S.text(s, 0.60, 2.45, 4.6, 3.0,
           [[b("20.135 W", color=S.GOLD), " has the lowest bound."],
            [b("25.83 nm", color=S.GOLD), " measured at trial 4."],
            ["The prediction at 21.970 W falls from 52.11 to 29.78 nm."]],
           size=18, after=14, name="Body")
    S.picture(s, "f07_picks", 5.60, 1.75, w=7.13)
    S.footnote(s, "Open circles at 21.970 W are predictions before and after trial 4.")

    # 9 Worked example
    s = S.new_slide(prs)
    S.header(s, K, "Trials 4 to 8: the search reaches 21.970 W")
    S.picture(s, "f09_loop", 0.60, 1.70, w=12.13)
    S.key_line(s, 5.30, 0.9, "Trial 8 scores 25.04 nm at 21.970 W, down from 25.83 nm.", size=22)
    S.footnote(s, "Each panel: fit before selection (μ ± 2σ) and the new measurement (open circle).")
