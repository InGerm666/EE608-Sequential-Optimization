"""Rebuild the final deck from work/yingjie-ma/deck/.
  python final/slides/build.py          -> EE608_final_presentation.pptx (needs python-pptx)
  python final/slides/build.py --pdf    -> also EE608_final_presentation.pdf and trial-updates.png
                                           (macOS with Microsoft PowerPoint; uses deck/render.sh)
Team members can also edit the .pptx directly in PowerPoint and export the PDF from there."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

slides = Path(__file__).resolve().parent
deck = slides.parents[1] / "work" / "yingjie-ma" / "deck"
pptx = slides / "EE608_final_presentation.pptx"
parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--pdf", action="store_true", help="also export the PDF and the page 9 preview")
args = parser.parse_args()

subprocess.run([sys.executable, str(deck / "build_pptx.py"), str(pptx)], check=True)
if args.pdf:
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["sh", str(deck / "render.sh"), str(pptx), tmp], check=True)
        shutil.copyfile(Path(tmp) / "preview.pdf", slides / "EE608_final_presentation.pdf")
        shutil.copyfile(Path(tmp) / "p09.png", slides / "trial-updates.png")
    print("PDF", slides / "EE608_final_presentation.pdf")
