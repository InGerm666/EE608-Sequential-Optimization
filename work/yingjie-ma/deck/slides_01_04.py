"""Slides 1-4: title, contributions with AI contribution, motivation, optimization model."""
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from style import (GOLD, LEFT, MUTED, REPO, RULE, WIDTH, column, footnote, header, it, key_line, new_slide,
                   rect, sub, table, text, b)

TEMMLER = ["A. Temmler et al. (2020), ",
           ("Applied Surface Science 510, 145272", {"link": "https://doi.org/10.1016/j.apsusc.2020.145272"}),
           ", ", ("Mendeley Data V1", {"link": "https://doi.org/10.17632/mk4jhv3h7k.1"}),
           ", CC BY 4.0. FFF parts and surface angles are not tested in this project."]


def title(prs):
    s = new_slide(prs)
    text(s, 0.56, 1.55, 12.22, 1.50, ["Sequential Optimization of", "Laser Polishing Parameters"],
         size=40, bold=True, align=PP_ALIGN.CENTER, name="Title", anchor=MSO_ANCHOR.BOTTOM)
    text(s, 0.56, 3.18, 12.22, 0.55, "under Experimental Budget Constraints", size=28, color=MUTED,
         align=PP_ALIGN.CENTER, name="Subtitle")
    text(s, 0.56, 4.44, 12.22, 0.50, "Yi Lu  ·  Yingjie Ma  ·  Xinhai Liu", size=24, color=GOLD, bold=True,
         align=PP_ALIGN.CENTER, name="Authors")
    text(s, 0.56, 5.07, 12.22, 0.40,
         "EE 608 Applied Modeling and Optimization  ·  Stevens Institute of Technology  ·  December 2026",
         size=16, color=MUTED, align=PP_ALIGN.CENTER, name="Course")
    text(s, 0.56, 5.62, 12.22, 0.35, [[("github.com/InGerm666/EE608-Sequential-Optimization", {"link": REPO})]],
         size=14, color=MUTED, align=PP_ALIGN.CENTER, name="Repository link")


def contributions(prs):
    s = new_slide(prs)
    # One gold heading in place of the usual kicker and title (edited by hand in the deck, kept verbatim).
    text(s, LEFT, 0.46, WIDTH, 0.47, "CONTRIBUTIONS And AI StateMent", size=28, color=GOLD, bold=True, name="Kicker")
    rect(s, LEFT, 1.43, WIDTH, 0.01, RULE, "Header rule")
    rect(s, LEFT, 1.42, 0.62, 0.03, GOLD, "Header accent")
    people = [
        ("01   Yi Lu", "Power sweeps and trial choices",
         "I plotted six power sweeps and checked how often resampling changed the best power. "
         "I compared how each rule chose the fourth trial after the same three starts."),
        ("02   Yingjie Ma", "Feasibility and the report",
         "Showed which optima stay reachable inside the starting range. Integrated the results and organize(merge) the report."),
        ("03   Xinhai Liu", "Experimental evaluation",
         "Scored 84 areas and compared six policies across 2,184 starts. Tested how GP settings affected the number of trials needed for a 90% hit rate."),
    ]
    for i, (label, role, body) in enumerate(people):
        x = LEFT + i * 4.18
        column(s, x, 1.70, 3.77, label, i + 1)
        text(s, x, 2.22, 3.77, 0.40, role, size=18, bold=True, name=f"Role {i + 1}")
        text(s, x, 2.68, 3.77, 1.30, body, size=14, name=f"Work {i + 1}", spacing=1.05)
    column(s, LEFT, 4.15, WIDTH, "04   AI contribution", 4)
    text(s, LEFT, 4.62, WIDTH, 0.45,
         "The task comes from a real project, laser finishing of 3D-printed parts. Real-world optimization is hard, "
         "and we did not know at the start whether it could be solved in time.",
         size=15, color=MUTED, name="AI context")
    text(s, LEFT, 5.35, 5.87, 1.45, [
        [b("What agentic AI did", color=GOLD)],
        "Scaled the search. The replay loops over all 2,184 starts, six methods and every budget are too "
        "large to write and run by hand, so agentic AI generated and ran this batch code and helped merge "
        "our work on GitHub.",
    ], size=15, after=4, name="AI did")
    text(s, 6.87, 5.35, 5.87, 1.45, [
        [b("What we did", color=GOLD)],
        "Every innovation, the key derivations and the core code: the score J, the GP model, the selection "
        "rule and the hit-rate budget, each written and worked through by ourselves.",
    ], size=15, after=4, name="We did")
    footnote(s, ["Code and each member's experiments: ",
                 ("github.com/InGerm666/EE608-Sequential-Optimization/tree/main/work", {"link": REPO + "/tree/main/work"})])


def motivation(prs):
    s = new_slide(prs)
    header(s, "Problem description", "Three improving trials do not tell us where to go next")
    column(s, LEFT, 1.70, 6.30, "01   Every trial costs a fresh surface", 1)
    text(s, LEFT, 2.22, 6.30, 1.30, [
        "Each trial polishes and scans a new area, so testing all 14 powers exceeds the budget.",
        [("Roughness is nonlinear in power: remelting levels peaks, excess heat leaves ripples.", {"color": MUTED, "size": 14})],
    ], size=17, after=6, name="Cost")
    column(s, LEFT, 3.62, 6.30, "02   The real goal", 2)
    text(s, LEFT, 4.14, 6.30, 1.20,
         "Laser finishing of 3D-printed (FFF) parts, where every surface angle needs its own best power. "
         "Public steel data are our testbed.", size=17, name="Goal")
    column(s, 7.35, 1.70, 5.38, "03   The trap at 40 kHz, 125 µm", 3)
    table(s, 7.35, 2.22, [2.00, 1.55, 1.83], [
        ("Trial", "Power (W)", "Score J (nm)"),
        ("1", "10.960", "80.68"),
        ("2", "12.795", "44.52"),
        ("3", "14.630", "37.63"),
        ("Best recorded", "21.970", "25.04"),
    ], size=16, highlight={(4, 0), (4, 1), (4, 2)}, row_h=0.42, name="Trap table")
    text(s, 7.35, 4.45, 5.38, 0.90,
         "Scores keep improving, but the best power lies far outside the three tested settings.",
         size=15, color=MUTED, name="Trap note")
    key_line(s, 5.55, 0.95, "Which power should trial 4 test, and how many trials are enough to trust the answer?",
             size=22)
    footnote(s, TEMMLER)


def model(prs):
    s = new_slide(prs)
    header(s, "Optimization model", "Choosing laser power for a smooth, uniform finish")
    w = 3.77
    column(s, LEFT, 1.70, w, "01   Objective", 1)
    text(s, LEFT, 2.20, w, 0.50, [[it("J"), "(", it("p"), ") = ", ("ā", {"italic": True}), sub("p"), " + λ ",
                                   it("s"), sub("p")]], size=24, name="Score formula")
    text(s, LEFT, 2.80, w, 1.20, [[it("p"), ("*", {"sup": True}), " = argmin ", it("J"), "(", it("p"),
                                   ") over 14 powers. Mean = roughness, SD = uniformity, λ = 1. Lower is better."]],
         size=15, color=MUTED, name="Objective note")
    x2 = LEFT + 4.18
    column(s, x2, 1.70, w, "02   Budget constraint", 2)
    text(s, x2, 2.20, w, 0.50, [["min ", it("B"), "  s.t.  ", it("H"), sub("π"), "(", it("B"), ") ≥ 0.90"]],
         size=24, name="Budget formula")
    text(s, x2, 2.80, w, 1.20, [[it("B"), " = total trials, three starts included. ", it("H"), sub("π"), "(", it("B"),
                                 ") = share of starts in which rule π hits within ", it("B"), "."]],
         size=15, color=MUTED, name="Budget note")
    x3 = LEFT + 8.36
    column(s, x3, 1.70, w, "03   Hit and tie-break", 3)
    text(s, x3, 2.20, w, 1.80, [
        [b("Hit", color=GOLD), ": the search has measured ", it("p"), ("*", {"sup": True}), ", the best of the 14 recorded powers."],
        [b("Tie-break", color=GOLD), ": among rules with the same ", it("B"), ", prefer the best worst condition."],
    ], size=15, after=8, name="Hit definition")
    column(s, LEFT, 4.20, WIDTH, "04   Why the SD term matters  ·  60 kHz, 125 µm, seven scans per area", 4)
    table(s, LEFT, 4.70, [1.65, 1.65, 1.45, 1.55], [
        ("Power (W)", "Mean (nm)", "SD (nm)", "Score J (nm)"),
        ("18.300", "30.42", "3.74", "34.16"),
        ("23.805", "30.16", "13.34", "43.50"),
    ], size=16, highlight={(1, 3), (2, 1)}, row_h=0.42, name="Mean versus score table")
    text(s, 7.35, 4.72, 5.38, 1.30, [
        ["Nearly equal means, but one reading at 23.805 W reaches ", b("60.17 nm", color=GOLD), "."],
        "Adding the SD ranks 18.300 W first. It changes the optimum in two of six conditions.",
    ], size=16, after=6, name="Table takeaway")
    footnote(s, ["Each scan reports ", it("S"), sub("a"), ", the mean absolute height deviation (nm) in the "
                 "5–10 µm wavelength band; ", it("J"), " uses the 3–7 valid scans of each area."])


def build(prs):
    title(prs)
    contributions(prs)
    motivation(prs)
    model(prs)
