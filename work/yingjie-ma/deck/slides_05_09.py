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
    S.header(s, K, "Feasible set of the trial-selection problem: global and local search")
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
    S.result(s, 6.22, 0.55, ["Local feasible set: P(hit) = 0 for 1,067 of 2,184 starts (48.9%), for every rule and every budget ",
                             m("B"), "."], size=17)
    S.footnote(s, [m("a", color=S.MUTED), ms("t"), (": the rule's acquisition score, e.g. GP-LCB ", {}),
                   ("μ", {**M, "color": S.MUTED}), ("t", {**M, "sub": True}), (" − 2", {}),
                   ("σ", {**M, "color": S.MUTED}), ("t", {**M, "sub": True}),
                   (". Counts: work/xinhai-liu/08_local_global/08_local_global.csv.", {})])


def posterior(prs):
    """Slide 6: GP posterior after S3, uniqueness of the fit, conditioning."""
    from style import m, ms, sup, subs
    s = S.new_slide(prs)
    S.header(s, K, "Gaussian-process posterior after three trials at 40 kHz, 125 µm")
    S.column(s, 0.60, 1.70, 6.0, "01   Posterior from the three measured scores", 1)
    S.text(s, 0.60, 2.15, 6.0, 1.75, [
        ["Kernel  ", m("k"), "(", m("r"), ") = (1 + √5", m("r"), "/", m("ℓ"), " + 5", m("r"), sup("2"), "/3", m("ℓ"), sup("2"),
         ") exp(−√5", m("r"), "/", m("ℓ"), "),  ", m("ℓ"), " = 3.67 W"],
        ["Data  ", m("z"), ms("i"), " = (", m("J"), ms("i"), " − ", m("J̄"), ")/", m("s"), ",  noise variance ", m("e"), ms("i"),
         sup("2"), "/", m("s"), sup("2"), ",  ", m("e"), ms("i"), " = jackknife SE of ", m("J"), ms("i")],
        [m("A"), " = ", m("K"), " + diag(", m("e"), ms("i"), sup("2"), "/", m("s"), sup("2"), ")"],
        [m("μ"), ms("3"), "(", m("p"), ") = ", m("J̄"), " + ", m("s"), " ", m("k"), "(", m("p"), ")", sup("T"), m("A"), sup("−1"),
         m("z"), "      ", m("σ"), ms("3"), sup("2"), "(", m("p"), ") = ", m("s"), sup("2"), "[1 − ", m("k"), "(", m("p"), ")",
         sup("T"), m("A"), sup("−1"), m("k"), "(", m("p"), ")]"],
    ], size=15, after=5, name="Posterior")
    S.column(s, 0.60, 4.05, 6.0, "02   Unique, well-conditioned fit", 2)
    S.text(s, 0.60, 4.50, 6.0, 1.50, [
        [m("α"), " = ", m("A"), sup("−1"), m("z"), " minimises ½", m("α"), sup("T"), m("A"), m("α"), " − ", m("z"), sup("T"), m("α"),
         ". ", m("K"), " ⪰ 0 and ", m("e"), ms("i"), sup("2"), "/", m("s"), sup("2"), " > 0 give ", m("A"),
         " ≻ 0, so the problem is strictly convex and ", m("α"), " is unique."],
        ["We solve ", m("A"), m("α"), " = ", m("z"), " directly: cond(", m("A"), ") = 20.8 here and at most 158.1 on any replay path."],
    ], size=15, after=6, name="Uniqueness")
    S.picture(s, "f06_fit", 6.85, 1.70, w=5.88)
    S.result(s, 6.12, 0.62, ["Lowest mean ", m("μ"), ms("3"), " = 40.60 nm at 16.465 W, above the best measured 37.63 nm; ",
                             m("μ"), ms("3"), " − 2", m("σ"), ms("3"), " < 37.63 nm at 10 of 11 candidates."], size=16)
    S.footnote(s, ["Measured ", m("J", color=S.MUTED), " = 80.68, 44.52, 37.63 nm with ", m("e", color=S.MUTED),
                   ms("i", color=S.MUTED), " = 12.76, 2.01, 2.54 nm. Away from the data ", m("μ", color=S.MUTED),
                   ms("3", color=S.MUTED), " → ", m("J̄", color=S.MUTED), " = 54.3 nm and ", m("σ", color=S.MUTED),
                   ms("3", color=S.MUTED), " → ", m("s", color=S.MUTED), " = 18.9 nm."])


def policies(prs):
    """Slide 7: acquisition rules and the trial-4 choice of each policy at 40 kHz, 125 µm."""
    from style import m, ms
    s = S.new_slide(prs)
    S.header(s, K, "Acquisition rules of the six policies and their trial-4 choices")
    S.table(s, 0.60, 1.70, [2.35, 6.18, 1.70, 1.90], [
        ["Policy", "Next power pₜ₊₁, chosen over the feasible set Fₜ", "Trial 4 (W)", "First hit (trial)"],
        ["GP-Mean", "argmin μₜ(p)", "16.465", "7"],
        ["GP-LCB", "argmin μₜ(p) − 2σₜ(p)", "20.135", "8"],
        ["EI", "argmax E[max(J_best − f(p), 0)]", "18.300", "7"],
        ["Two-step EI", "argmax EI(p) + E[best EI after a simulated result at p]", "18.300", "8"],
        ["Descending power", "highest untested power", "32.980", "10"],
        ["Bisection", "midpoint of the widest untested gap", "25.640", "9"],
    ], size=16, highlight={(2, 0), (2, 1), (2, 2), (2, 3)}, row_h=0.52, align=["l", "l", "r", "r"], name="Policy table")
    S.result(s, 5.62, 0.75, ["From the same three starts, trial 4 ranges from 16.465 to 32.980 W and the first hit of ",
                             m("p"), S.sup("*"), " = 21.970 W from trial 7 to trial 10."], size=17)
    S.footnote(s, ["Each policy recommends the tested power with the lowest measured ", m("J", color=S.MUTED),
                   ". GP rules use the posterior of slide 6. Start: 10.960, 12.795, 14.630 W at 40 kHz, 125 µm "
                   "(facts.json, example_A)."])


def trial4(prs):
    """Slide 8: GP-LCB values for the candidates, the choice of 20.135 W and the update."""
    from style import m, ms
    s = S.new_slide(prs)
    S.header(s, K, "GP-LCB choice of trial 4 and the posterior after it")
    S.column(s, 0.60, 1.70, 5.40, "01   Lower confidence bound before trial 4, in nm", 1)
    S.table(s, 0.60, 2.15, [1.50, 1.25, 1.25, 1.40], [
        ["Power (W)", "μ₃", "σ₃", "μ₃ − 2σ₃"],
        ["16.465", "40.60", "9.56", "21.48"],
        ["18.300", "45.83", "15.42", "14.98"],
        ["20.135", "49.80", "17.86", "14.07"],
        ["21.970", "52.11", "18.63", "14.85"],
        ["23.805", "53.30", "18.83", "15.64"],
        ["32.980", "54.27", "18.88", "16.50"],
    ], size=16, highlight={(3, 0), (3, 3)}, row_h=0.42, name="LCB table")
    S.text(s, 0.60, 5.20, 5.40, 0.50, "Six of the 11 candidates shown; 9.125 W has the highest bound, 40.32 nm.",
           size=13, color=S.MUTED, name="Table note")
    S.picture(s, "f07_picks", 6.35, 1.70, w=6.38)
    S.result(s, 5.95, 0.80, ["Trial 4 at 20.135 W measures ", m("J"), " = 25.83 nm. The best measured score falls from 37.63 to "
                             "25.83 nm and ", m("μ"), "(21.970 W) falls from 52.11 to 29.78 nm."], size=16)
    S.footnote(s, "Source: facts.json, trial4_table and trial5_table. Open circles in the figure: predictions at 21.970 W.")


def sequence(prs):
    """Slide 9: the GP-LCB path for the worked example, trials 4 to 8."""
    from style import m
    s = S.new_slide(prs)
    S.header(s, K, "GP-LCB sequence at 40 kHz, 125 µm, trials 4 to 8")
    S.picture(s, "f09_loop", 0.60, 1.62, w=12.13)
    S.table(s, 0.60, 5.05, [2.63, 1.90, 1.90, 1.90, 1.90, 1.90], [
        ["Trial", "4", "5", "6", "7", "8"],
        ["Power (W)", "20.135", "23.805", "31.145", "18.300", "21.970"],
        ["J (nm)", "25.83", "31.45", "117.93", "51.93", "25.04"],
        ["Best measured J (nm)", "25.83", "25.83", "25.83", "25.83", "25.04"],
    ], size=15, highlight={(1, 5), (2, 5), (3, 5)}, row_h=0.36, name="Sequence table")
    S.footnote(s, ["Trials 5–7 do not lower the best score. Trial 8 measures ", m("p", color=S.MUTED), S.sup("*"),
                   " = 21.970 W, so this start is a hit at ", m("B", color=S.MUTED),
                   " = 8. From the same start, GP-Mean and EI reach 21.970 W at trial 7."])


def build(prs):
    feasible_set(prs)
    posterior(prs)
    policies(prs)
    trial4(prs)
    sequence(prs)
