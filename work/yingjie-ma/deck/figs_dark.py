"""Dark versions of the report figures for the PPTX deck (ME650 look: near-black background, gold accent).
Loads ../report/figs.py, swaps its light palette for the dark one and writes PNGs to figs_dark/.
Run from the repository root:  .venv/bin/python work/yingjie-ma/deck/figs_dark.py [f06 f07 ...]"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "report" / "figs.py"
BG = "#0B0E14"

# light colour in the report -> dark-deck colour
SWAP = {
    '"#102D40"': '"#ECEFF4"',  # INK: text and measured points
    '"#00776A"': '"#F0C850"',  # SEA: GP-LCB and the main curve -> gold
    '"#B44321"': '"#E8836B"',  # CLAY: descending power, next pick
    '"#5A7080"': '"#969EAC"',  # DUST: secondary text
    '"#EEF4F3"': '"#141922"',  # FOG: panel tint
    '"#C9D6DA"': '"#2A3140"',  # LINE: axes and rules
    '"#CFEBE5"': '"#3A3524"',  # BAND: GP +/- 2 sigma band
    '"#6F5AA8"': '"#9D8CF0"',  # PLUM: EI
    '"#9A4C8F"': '"#D78BD0"',  # LILAC: two-step EI
    '"#94670A"': '"#5FB3D9"',  # AMBER: bisection
    '"#F6E3DA"': '"#2A1C18"',  # SAND
    '"#E3EBEE"': '"#1C222D"',  # grid lines
    '"#17594F"': '"#F0C850"',  # band label
    '"#DDEFEB"': '"#1D3A33"',  # heat table: >= 90 %
    '"#DE9C82"': '"#8A3F2A"',  # heat table: far below 90 %
    '"#E9B9A4"': '"#6A3326"',  # heat legend: below 90 %
    '"#7A2A12"': '"#FFB39A"',  # heat table: text below 90 %
    '"white"': f'"{BG}"',      # hollow markers and boxes take the background
}

code = SRC.read_text(encoding="utf-8")
for old, new in SWAP.items():
    code = code.replace(old, new)
code = code.replace('OUT = HERE / "figs"', 'OUT = Path(__OUT__)')
code = code.replace('f.savefig(OUT / f"{name}.pdf")',
                    'f.savefig(OUT / f"{name}.png", dpi=300, facecolor="' + BG + '")')
code = code.replace('if __name__ == "__main__":', 'if False:')

ns = {"__file__": str(SRC), "__name__": "figs_dark", "__OUT__": str(HERE / "figs_dark")}
exec(compile(code, str(SRC), "exec"), ns)
ns["plt"].rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG})
for name in (sys.argv[1:] or ns["ALL"]):
    ns["ALL"][name]()
