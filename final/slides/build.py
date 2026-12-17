"""Build a local preview. Use --publish to refresh the tracked submission PDF."""
import argparse
from pathlib import Path
import shutil
import subprocess

slides = Path(__file__).resolve().parent
report = slides.parents[1] / "work" / "yingjie-ma" / "report"
source = report / "Yingjie_Ma-Project.tex"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--publish", action="store_true", help="also replace the PDF in final/slides")
parser.add_argument("--offline", action="store_true", help="use only cached Tectonic packages")
args = parser.parse_args()

command = ["tectonic"]
if args.offline:
    command.append("--only-cached")
subprocess.run([*command, source.name], cwd=report, check=True)
preview = source.with_suffix(".pdf")
print("Preview", preview)
if args.publish:
    shutil.copyfile(preview, slides / preview.name)
    print("Submission", slides / preview.name)
