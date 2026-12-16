"""Run one GP-LCB replay and export its decisions and retrospective results."""

import argparse
import csv

import numpy as np

from replay import GRID, WORK, evaluate, load_sweeps, replay, validate_start

STARTS = (10.960, 12.795, 14.630)


def kernel(a, b):
    """Matern 5/2 with length scale two grid steps."""
    r = np.sqrt(5) * np.abs(np.subtract.outer(a, b)) / 2
    return (1 + r + r**2 / 3) * np.exp(-r)


def gp_lcb(seen, remaining, log=None):
    """Team rule C. Fit only the observed scores and their jackknife errors."""
    x = [GRID.index(p) for p in seen]
    candidates = [GRID.index(p) for p in remaining]
    y, errors = np.array(list(seen.values())).T
    center, scale = y.mean(), max(y.std(), 1e-8)
    covariance = kernel(x, x) + np.diag((errors / scale)**2 + 1e-6)
    cross = kernel(x, candidates)
    weights = np.linalg.solve(covariance, cross)
    mean = center + (y - center) @ weights
    variance = np.maximum(0, 1 - np.sum(cross * weights, axis=0))
    sd = scale * np.sqrt(variance)
    lcb = mean - 2 * sd
    # Remaining powers are sorted, so the lower power wins an exact tie.
    chosen = remaining[int(np.argmin(lcb))]
    if log is not None:
        for p, m, s, criterion in zip(remaining, mean, sd, lcb):
            log.writerow([len(seen) + 1, p, m, s, criterion, p == chosen])
    return chosen


def main():
    sweeps = load_sweeps()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--condition", type=int, nargs=2, default=(40, 125), metavar=("KHZ", "UM"))
    parser.add_argument("--starts", type=float, nargs=3, default=STARTS, help="Starting powers in W")
    parser.add_argument("--additional", type=int, default=5, choices=range(12))
    args = parser.parse_args()
    condition = tuple(args.condition)
    if condition not in sweeps:
        parser.error(f"Available conditions (kHz, um): {sorted(sweeps)}")
    try:
        validate_start(args.starts)
    except ValueError as exc:
        parser.error(str(exc))
    sweep = sweeps[condition]
    out = WORK / "out/03_simulation"
    out.mkdir(parents=True, exist_ok=True)

    with (out / "decisions.csv").open("w", newline="", encoding="utf-8") as f:
        log = csv.writer(f)
        log.writerow(["trial", "candidate_W", "gp_mean_nm", "gp_sd_nm", "lcb_nm", "selected"])

        def choose(seen, remaining):
            power = gp_lcb(seen, remaining, log)
            f.flush()  # Save predictions before replay reveals the selected score.
            return power

        path = replay(sweep, args.starts, choose, args.additional)

    rows = evaluate(sweep, path)
    freq, spot = condition
    print(f"GP-LCB | {freq} kHz, {spot} um | starting powers and scores")
    for p in path[:3]:
        print(f"  {p:.3f} W   {sweep[p].score_nm:.4f} nm")
    print("Total  Extra   New W    New J (nm)   Best W    Gap (%)   Hit")
    with (out / "trace.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["frequency_kHz", "spot_um", *rows[0]])
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(frequency_kHz=freq, spot_um=spot, **row))
            p, j = row["new_power_W"], row["new_score_nm"]
            new = f"{p:7.3f}    {j:8.4f}" if p is not None else "      -           -"
            print(f"{row['total_trials']:5}  {row['additional_trials']:5} {new}  "
                  f"{row['recommended_power_W']:7.3f}  {row['gap_pct']:8.3f}   {row['hit']}")
    print(f"Retrospective results and pre-query predictions saved in {out}")


if __name__ == "__main__":
    main()
