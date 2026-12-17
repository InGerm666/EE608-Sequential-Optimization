"""Slides 5-9: feasible decisions, regression, six policies, trial selection, worked example."""
import style as S
from style import b, it, sub

K = "Proposed solution"


def _dot(s, cx, cy, d, fill, line, name):
    """Circle centred at (cx, cy), diameter d inches; fill/line are hex or None."""
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt
    o = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(cy - d / 2), Inches(d), Inches(d))
    o.name = name
    o.shadow.inherit = False
    if fill:
        o.fill.solid()
        o.fill.fore_color.rgb = S.rgb(fill)
    else:
        o.fill.background()
    if line:
        o.line.color.rgb = S.rgb(line)
        o.line.width = Pt(1.5)
    else:
        o.line.fill.background()
    return o


def feasible_set(prs):
    """Slide 5: the decision, its feasible set, existence and reachability, with the worked example."""
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt

    s = S.new_slide(prs)
    S.header(s, K, "The feasible set decides what the search can find")
    M = {"font": "Cambria", "italic": True}

    def m(t, **k):
        return (t, {**M, **k})

    def ms(t):
        return (t, {**M, "sub": True})

    # ---- left: definitions and propositions
    S.column(s, 0.60, 1.70, 6.25, "01   Decision", 1)
    S.text(s, 0.60, 2.15, 6.25, 1.55, [
        ["Grid  ", m("P"), " = { ", m("p"), ms("i"), " = 9.125 + 1.835", m("i"), " W :  ", m("i"), " = 0, …, 13 }"],
        ["Next trial  ", m("p"), ms("t+1"), " = argmin", (" p ∈ F", {"italic": True, "sub": True}), ("t", {"italic": True, "sub": True}), "  ", m("a"), ms("t"),
         "(", m("p"), ")"],
        ["Recommend  ", m("p̂"), ms("B"), " = argmin", (" p ∈ S", {"italic": True, "sub": True}), ("B", {"italic": True, "sub": True}), "  ", m("J"), "(", m("p"),
         ")   ⇒   hit ⟺ ", m("p"), ("*", {"sup": True}), " ∈ ", m("S"), ms("B")],
        [b("Global ", color=S.GOLD), m("F"), ms("t"), " = ", m("P"), " \\ ", m("S"), ms("t"), "      ",
         b("Local ", color=S.CORAL), m("F"), ms("t"), " = { ", m("p"), " ∈ ", m("P"), " \\ ", m("S"), ms("t"),
         " :  min ", m("S"), ms("3"), " ≤ ", m("p"), " ≤ max ", m("S"), ms("3"), " }"],
    ], size=15, after=5, name="Definitions")
    S.column(s, 0.60, 3.85, 6.25, "02   Two propositions", 2)
    S.text(s, 0.60, 4.30, 6.25, 1.65, [
        [b("Existence. "), m("F"), ms("t"), " is finite and nonempty for ", m("t"),
         " < 14, so the argmin exists. Enumerating it is exact; no convexity is needed."],
        [b("Reachability. "), "If ", m("p"), ("*", {"sup": True}), " lies outside [min ", m("S"), ms("3"), ", max ",
         m("S"), ms("3"), "], local search never tests it: no budget ", m("B"), " and no rule can hit. ",
         ("Proof: ", {"italic": True, "color": S.MUTED}),
         (m("S")[0], {**M, "color": S.MUTED}), ("3", {**M, "sub": True, "color": S.MUTED}),
         (" and every local ", {"color": S.MUTED}), ("F", {**M, "color": S.MUTED}),
         ("t", {**M, "sub": True, "color": S.MUTED}),
         (" stay inside the interval, so ", {"color": S.MUTED}), ("S", {**M, "color": S.MUTED}),
         ("B", {**M, "sub": True, "color": S.MUTED}), (" does too. ∎", {"color": S.MUTED})],
    ], size=15, after=7, name="Propositions")

    # ---- right: the worked example on a number line
    x0, y_line, step = 7.40, 2.75, 0.395
    S.column(s, 7.20, 1.70, 5.53, "03   Evidence at 40 kHz, 125 µm", 3)
    S.rect(s, x0, y_line - 0.005, 13 * step, 0.01, S.RULE, "Power axis")
    tested, best = {1, 2, 3}, 7
    # starting interval box
    box = S.rect(s, x0 + 1 * step - 0.17, y_line - 0.22, 2 * step + 0.34, 0.44, S.BG, "Starting interval")
    box.fill.background()
    box.line.color.rgb = S.rgb(S.CORAL)
    box.line.width = Pt(1.25)
    for i in range(14):
        cx = x0 + i * step
        if i in tested:
            _dot(s, cx, y_line, 0.18, S.TEXT, None, f"Tested {i}")
        elif i == best:
            _dot(s, cx, y_line, 0.26, S.GOLD, None, "Best power")
        else:
            _dot(s, cx, y_line, 0.16, S.BG, S.GOLD, f"Feasible {i}")
    S.text(s, x0 - 0.30, y_line + 0.24, 0.6, 0.25, "9.1", size=11, color=S.MUTED, align=PP_ALIGN.CENTER, name="Axis min")
    S.text(s, x0 + 13 * step - 0.30, y_line + 0.24, 0.6, 0.25, "33.0 W", size=11, color=S.MUTED,
           align=PP_ALIGN.CENTER, name="Axis max")
    S.text(s, x0 + 1.2, y_line + 0.24, 3.0, 0.25, "● tested    ○ untested, feasible", size=11, color=S.MUTED,
           align=PP_ALIGN.CENTER, name="Legend")
    S.text(s, x0 + 2 * step - 1.0, y_line - 0.55, 2.0, 0.28, "start interval", size=12, color=S.CORAL,
           align=PP_ALIGN.CENTER, name="Interval label")
    S.text(s, x0 + best * step - 1.0, y_line - 0.58, 2.0, 0.28, [[m("p"), ("*", {"sup": True}), " = 21.970 W"]],
           size=13, color=S.GOLD, bold=True, align=PP_ALIGN.CENTER, name="Best label")
    S.text(s, 7.20, 3.25, 5.53, 0.95, [
        [b("Global ", color=S.GOLD), m("F"), ms("3"), ": 11 untested powers, including ", m("p"), ("*", {"sup": True}), "."],
        [b("Local ", color=S.CORAL), m("F"), ms("3"), " = ∅: stuck at 37.63 nm (best is 25.04 nm)."],
    ], size=15, after=4, name="Example sets")
    S.column(s, 7.20, 4.30, 5.53, "04   Across all 2,184 starts", 4)
    S.table(s, 7.20, 4.72, [3.93, 1.60], [
        ("Starts where p* lies outside the start interval", "Starts"),
        ("All such starts", "1,067"),
        ("Local search hits by trial 8", "0"),
        ("Global search hits by trial 8", "1,046"),
    ], size=15, highlight={(3, 1)}, row_h=0.34, name="Reachability table")
    S.key_line(s, 6.22, 0.55, "Fix the search range before choosing the rule; the rule only orders the feasible set.",
               size=19)
    S.footnote(s, [m("a", color=S.MUTED), ms("t"), (": the rule's acquisition score, e.g. GP-LCB ", {}),
                   ("μ", {**M, "color": S.MUTED}), ("t", {**M, "sub": True}), (" − 2", {}),
                   ("σ", {**M, "color": S.MUTED}), ("t", {**M, "sub": True}),
                   (". Counts: work/xinhai-liu/08_local_global/08_local_global.csv.", {})])


def build(prs):
    feasible_set(prs)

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
