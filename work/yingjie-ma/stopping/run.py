"""Rebuild the experiment in order, using one numerical thread and no worker pool."""
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "stopping"
ROOT = HERE.parents[2]
STEPS = ("measurements", "search", "stress", "retest", "confirm", "shortlist", "verify", "figures")
LIMITS = {"VECLIB_MAXIMUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
          "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
          "MPLCONFIGDIR": str(OUT / "mpl"), "MPLBACKEND": "Agg"}


def hashes(paths):
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, **LIMITS}
    inputs = hashes((ROOT / "data").glob("*.csv"))
    before = hashes(p for p in OUT.glob("*.csv") if p.name != "stress_partial.csv")
    start = time.perf_counter()
    info = {"python": sys.version, "data": inputs, "code": hashes(HERE.glob("*.py")),
            "seconds": {}, "complete": False}
    manifest = OUT / "run.json"
    for step in STEPS:
        print(f"Running {step}", flush=True)
        manifest.write_text(json.dumps(info, indent=2))
        then = time.perf_counter()
        subprocess.run([sys.executable, "-B", HERE / f"{step}.py"], cwd=ROOT, env=env, check=True)
        info["seconds"][step] = round(time.perf_counter()-then, 3)
        time.sleep(.25)
    assert inputs == hashes((ROOT / "data").glob("*.csv"))
    info["csv"] = hashes(OUT.glob("*.csv"))
    info["same_as_previous"] = info["csv"] == before if before else None
    info["wall_seconds"] = round(time.perf_counter()-start, 2)
    info["child_peak_rss_MiB"] = round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss /
                                     (1048576 if sys.platform == "darwin" else 1024), 1)
    info["complete"] = True
    manifest.write_text(json.dumps(info, indent=2))
    print("Finished", info["wall_seconds"],"s. Peak child RSS",info["child_peak_rss_MiB"],"MiB.")
    print("CSV results match prior run",info["same_as_previous"])


if __name__ == "__main__":
    main()
