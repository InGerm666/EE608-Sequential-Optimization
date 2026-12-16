"""Run the recorded-power replay and save tables. No plotting dependencies."""
import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from local_core import J, next_test, recommend

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" if (HERE / "data").is_dir() else HERE.parents[1] / "data"
OUT = HERE / "out" / "local_bo"
START = (16.465, 20.135, 23.805)
BUDGET = 8  # Total trials, including the three known powers.


def replay(start, powers, measure, budget=BUDGET):
    """Freeze the next decision before revealing its score."""
    seen = {p: measure(p) for p in start}
    while True:
        p = next_test(seen, powers) if len(seen) < budget else None
        yield seen.copy(), p
        if p is None:
            return
        seen[p] = measure(p)


def load_sweep():
    with (DATA / "candidates.csv").open() as f:
        fields = {float(r["power_W"]): r["field"] for r in csv.DictReader(f)
                  if int(r["frequency_kHz"]) == 40 and int(r["spot_um"]) == 125}
    scans = defaultdict(list)
    with (DATA / "hidden_wli.csv").open() as f:
        for row in csv.DictReader(f):
            if row["Sa_5_10_um"]:
                scans[row["field"]].append(1000 * float(row["Sa_5_10_um"]))

    def measure(p):
        a = np.array(scans[fields[p]])
        # Jackknife error of the score within one area, estimated by omitting each scan.
        leave_one_out = [J(np.delete(a, i)) for i in range(len(a))]
        return J(a), np.sqrt(len(a) - 1) * np.std(leave_one_out)

    return sorted(fields), measure


def example(powers, measure):
    mesh = np.arange(round(1000 * min(START)), round(1000 * max(START)) + 1) / 1000
    with (OUT / "trace.csv").open("w", newline="") as trace, (OUT / "curves.csv").open("w") as curves:
        rows = csv.writer(trace, lineterminator="\n")
        rows.writerow(["trials", "observed_W", "observed_J_nm", "best_measured_W", "best_J_nm",
                       "gp_min_W", "gp_min_nm", "continuous_lcb_W", "next_recorded_W"])
        curves.write("trials,power_W,mean_nm,sd_nm,lower_nm,upper_nm\n")
        for seen, next_p in replay(START, powers, measure):
            optimum, mean, sd = recommend(seen, mesh)
            best = min(seen, key=lambda p: seen[p][0])
            lower, upper = mean - 2 * sd, mean + 2 * sd
            rows.writerow([len(seen), " ".join(map(str, seen)), " ".join(f"{v[0]:.6f}" for v in seen.values()),
                           best, seen[best][0], optimum, mean.min(), mesh[lower.argmin()], next_p])
            lines = np.column_stack((np.full(len(mesh), len(seen)), mesh, mean, sd, lower, upper))
            np.savetxt(curves, lines, fmt="%d,%.3f,%.8f,%.8f,%.8f,%.8f")
            action = f"test {next_p:.3f} W" if next_p is not None else "end of replay"
            print(f"{len(seen)} trials | predicted {optimum:.3f} W | measured best {best:.3f} W"
                  f" (J = {seen[best][0]:.3f} nm) | {action}")


def validate(powers, measure):
    """Evaluate all histories only after the search decisions have been made."""
    paths = {s: [q for _, q in replay(s, powers, measure) if q is not None]
             for s in combinations(powers, 3)}
    best = min(powers, key=lambda p: measure(p)[0])
    # Include only starts that bracketed the minimum without measuring it initially.
    hits = [path.index(best) + 4 if best in path else np.inf for s, path in paths.items()
            if s[0] < best < s[-1] and best not in s]
    with (OUT / "hits.csv").open("w", newline="") as f:
        rows = csv.writer(f, lineterminator="\n")
        rows.writerow(["total_budget", "eligible_starts", "measured_hits", "hit_pct"])
        for n in range(4, BUDGET + 1):
            count = sum(t <= n for t in hits)
            rows.writerow([n, len(hits), count, 100 * count / len(hits)])
            print(f"By trial {n}: {count}/{len(hits)} eligible starts measured {best:.3f} W")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    powers, measure = load_sweep()
    example(powers, measure)
    validate(powers, measure)
