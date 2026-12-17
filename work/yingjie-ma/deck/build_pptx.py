"""Build the editable EE 608 deck.
Each slides_*.py module has build(prs) that appends its slides in order.
Run from the repository root:
  python work/yingjie-ma/deck/build_pptx.py                      -> final/slides/EE608_final_presentation.pptx
  python work/yingjie-ma/deck/build_pptx.py --only slides_05_09 out.pptx   (one part, for checking)"""
import argparse
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from style import new_presentation, save  # noqa: E402

PARTS = ["slides_01_04", "slides_05_09", "slides_10_14", "slides_15_20"]
parser = argparse.ArgumentParser()
parser.add_argument("out", nargs="?", default=str(HERE.parents[2] / "final/slides/EE608_final_presentation.pptx"))
parser.add_argument("--only", default=None, help="comma-separated module names, e.g. slides_05_09")
args = parser.parse_args()

prs = new_presentation()
for part in (args.only.split(",") if args.only else PARTS):
    importlib.import_module(part).build(prs)
save(prs, args.out)
print(f"saved {args.out} ({len(prs.slides)} slides)")
