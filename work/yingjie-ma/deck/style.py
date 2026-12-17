"""Shared look for the EE 608 deck, copied from the ME650 final presentation.
Dark background, Segoe UI, gold accent; kicker + title + rule header; numbered columns; key line; footnote.
All units are inches on a 13.333 x 7.5 slide. No speaker notes."""
import re
import shutil
import zipfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

BG, TEXT, GOLD, MUTED, RULE = "0B0E14", "ECEFF4", "F0C850", "969EAC", "2A3140"
CORAL, PANEL = "E8836B", "141922"          # second accent (descending power, misses); card tint
FONT = "Segoe UI"
REPO = "https://github.com/InGerm666/EE608-Sequential-Optimization"
FIGS = Path(__file__).resolve().parent / "figs_dark"
LEFT, WIDTH = 0.60, 12.13                   # content frame: x from 0.60 to 12.73
TOP, BOTTOM = 1.70, 6.80                    # content area below the header, above the footnote


def rgb(h):
    return RGBColor.from_string(h)


def new_presentation():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    return prs


def new_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(BG)
    return s


def rect(s, x, y, w, h, color, name):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid()
    r.fill.fore_color.rgb = rgb(color)
    r.line.fill.background()
    r.shadow.inherit = False
    r.name = name
    return r


def text(s, x, y, w, h, paras, size=18, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
         name="Text", anchor=MSO_ANCHOR.TOP, spacing=None, after=0):
    """paras: a str, or a list of paragraphs; each paragraph is a str or a list of runs.
    A run is a str or (str, dict) with keys bold, italic, color, size, sub, sup, link, font."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.line_spacing = spacing
        if after and i < len(paras) - 1:
            p.space_after = Pt(after)
        runs = [para] if isinstance(para, (str, tuple)) else para
        for run in runs:
            t, o = (run, {}) if isinstance(run, str) else run
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = o.get("font", FONT)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", False)
            f.color.rgb = rgb(o.get("color", color))
            if o.get("sub"):
                r._r.get_or_add_rPr().set("baseline", "-25000")
            if o.get("sup"):
                r._r.get_or_add_rPr().set("baseline", "30000")
            if o.get("link"):
                r.hyperlink.address = o["link"]
    return tb


def it(t, **k):
    """Italic run, for math symbols."""
    return (t, {"italic": True, **k})


def sub(t, **k):
    """Italic subscript run."""
    return (t, {"italic": True, "sub": True, **k})


def b(t, **k):
    """Bold run; pass color=GOLD to highlight a number."""
    return (t, {"bold": True, **k})


def _caps(label):
    return label.upper().replace("ΜM", "µm").replace("KHZ", "kHz").replace(" NM", " nm").replace("(NM)", "(nm)")


def header(s, kicker, title, size=28):
    """Gold kicker, white bold title, grey rule with a short gold accent (ME650 header)."""
    text(s, LEFT, 0.46, WIDTH, 0.22, _caps(kicker), size=12, color=GOLD, bold=True, name="Kicker")
    text(s, LEFT, 0.74, WIDTH, 0.55, title, size=size, bold=True, name="Title", anchor=MSO_ANCHOR.BOTTOM)
    rect(s, LEFT, 1.43, WIDTH, 0.01, RULE, "Header rule")
    rect(s, LEFT, 1.42, 0.62, 0.03, GOLD, "Header accent")


def column(s, x, y, w, label, n=1):
    """Grey rule plus a gold numbered label such as '01   Design'. Body text goes at y + 0.55."""
    rect(s, x, y, w, 0.01, RULE, f"Column {n} rule")
    text(s, x, y + 0.18, w, 0.22, _caps(label), size=12, color=GOLD, bold=True, name=f"Column {n} label")


def key_line(s, y, h, msg, size=22, x=LEFT, w=WIDTH):
    """Takeaway sentence with a gold bar on its left."""
    rect(s, x, y + 0.06, 0.06, h - 0.06, GOLD, "Key line bar")
    text(s, x + 0.30, y, w - 0.30, h, msg, size=size, name="Key line", anchor=MSO_ANCHOR.MIDDLE)


def footnote(s, runs):
    """Small grey source line at the bottom. runs: str or list of runs."""
    text(s, LEFT, 6.92, WIDTH, 0.35, [runs if isinstance(runs, list) else [runs]], size=10.5,
         color=MUTED, name="Footnote")


def stat(s, x, y, w, value, label, color=GOLD, size=40):
    """Big number with a small grey label under it."""
    text(s, x, y, w, 0.70, value, size=size, bold=True, color=color, name=f"Stat {value}")
    text(s, x, y + 0.75, w, 0.60, label, size=14, color=MUTED, name=f"Stat label {value}")


def picture(s, name, x, y, w=None, h=None, crop_right=0.0, crop_left=0.0):
    """Insert figs_dark/<name>.png. Give w or h (inches) of the visible picture; the other keeps the
    aspect ratio. crop_left/crop_right are fractions of the image width to hide."""
    keep = 1 - crop_right - crop_left
    pic = s.shapes.add_picture(str(FIGS / f"{name}.png"), Inches(x), Inches(y),
                               Inches(w / keep) if w else None, Inches(h) if h else None)
    if keep < 1:
        pic.crop_right, pic.crop_left = crop_right, crop_left
        pic.width = int(pic.width * keep)
    pic.name = name
    return pic


def _border(cell, side, color, width):
    tcPr = cell._tc.get_or_add_tcPr()
    ln = etree.SubElement(tcPr, qn(f"a:{side}"), w=str(width))
    if width:
        sf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr"), val=color)
    else:
        etree.SubElement(ln, qn("a:noFill"))


def table(s, x, y, widths, rows, size=16, highlight=(), row_h=0.42, name="Table", align=None):
    """Native, editable table: header row in grey, thin rules, no fills.
    highlight: set of (row, col) printed bold gold. align: list of 'l'/'r' per column."""
    gt = s.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * len(rows)))
    gt.name = name
    tbl = gt.table
    tbl._tbl.tblPr.set("firstRow", "0")
    tbl._tbl.tblPr.set("bandRow", "0")
    align = align or ["l"] + ["r"] * (len(widths) - 1)
    for c, w in enumerate(widths):
        tbl.columns[c].width = Inches(w)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(row_h)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if align[c] == "l" else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = str(val)
            f = run.font
            f.name, f.size = FONT, Pt(size - 3 if r == 0 else size)
            hi = (r, c) in highlight
            f.bold = r == 0 or hi
            f.color.rgb = rgb(GOLD if hi else (MUTED if r == 0 else TEXT))
            for side in ("lnL", "lnR", "lnT"):
                _border(cell, side, BG, 0)
            _border(cell, "lnB", RULE, 9525 if r < len(rows) - 1 else 0)
            tcPr = cell._tc.tcPr
            etree.SubElement(tcPr, qn("a:noFill"))
    return gt


def save(prs, out):
    """Save, then recolour hyperlinks in the theme from Office blue to the muted grey."""
    out = str(out)
    cp = prs.core_properties
    cp.title = "Sequential Optimization of Laser Polishing Parameters under Experimental Budget Constraints"
    cp.author = "Yi Lu, Yingjie Ma, Xinhai Liu"
    cp.last_modified_by = "Yingjie Ma"
    cp.subject = "EE 608 final project"
    cp.keywords = cp.comments = cp.category = ""
    prs.save(out)
    tmp = out + ".tmp"
    with zipfile.ZipFile(out) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("ppt/theme/theme"):
                xml = data.decode("utf-8")
                for tag in ("hlink", "folHlink"):
                    xml = re.sub(rf"<a:{tag}>.*?</a:{tag}>", f'<a:{tag}><a:srgbClr val="{MUTED}"/></a:{tag}>', xml, flags=re.S)
                data = xml.encode("utf-8")
            zout.writestr(item, data)
    shutil.move(tmp, out)


# ---- math runs: Latin/Greek letters in Cambria italic; operators stay in the body font
MATH = {"font": "Cambria", "italic": True}


def m(t, **k):
    """Math variable, e.g. m("p")."""
    return (t, {**MATH, **k})


def ms(t, **k):
    """Math subscript (Cambria italic)."""
    return (t, {**MATH, "sub": True, **k})


def sup(t, **k):
    """Superscript in the body font, e.g. sup("*"), sup("T"), sup("−1")."""
    return (t, {"sup": True, **k})


def subs(t, **k):
    """Subscript in the body font, for operators such as '∈' that Cambria lacks."""
    return (t, {"italic": True, "sub": True, **k})


def result(s, y, h, runs, size=17):
    """One-sentence technical result with the gold bar (replaces slogan key lines)."""
    rect(s, LEFT, y + 0.06, 0.06, h - 0.06, GOLD, "Result bar")
    text(s, LEFT + 0.30, y, WIDTH - 0.30, h, [runs if isinstance(runs, list) else [runs]], size=size,
         name="Result", anchor=MSO_ANCHOR.MIDDLE)
