"""Build one measured score per field for offline replay and evaluation."""

import csv
from collections import defaultdict
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean, pstdev, stdev

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "data"
BAND = "Sa_5_10_um"


def read_scans():
    """Keep scan IDs even when the target band has a missing value."""
    scans = defaultdict(dict)
    with (DATA / "hidden_wli.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            field, scan = int(row["field"]), int(row["scan"])
            if scan in scans[field]:
                raise ValueError(f"Duplicate scan {scan} in field {field}")
            raw = row[BAND].strip()
            value = float(raw) * 1000 if raw else None  # micrometers to nm
            if value is not None and not isfinite(value):
                raise ValueError(f"Invalid reading in field {field}, scan {scan}")
            scans[field][scan] = value
    return scans


def jackknife_se(values):
    """Estimate the standard error of J by leaving out one valid scan at a time."""
    scores = []
    for i in range(len(values)):
        sample = values[:i] + values[i + 1:]
        scores.append(mean(sample) + stdev(sample))
    return sqrt(len(values) - 1) * pstdev(scores)


def build_rows():
    scans = read_scans()
    rows = []
    grids = defaultdict(list)
    with (DATA / "candidates.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            field = int(row["field"])
            readings = scans.pop(field, {})
            if set(readings) != set(range(1, 8)):
                raise ValueError(f"Expected one field with scans 1-7 for field {field}")
            values = [v for v in readings.values() if v is not None]
            if len(values) < 3:
                raise ValueError(f"Too few valid readings in field {field}")

            freq, spot = int(row["frequency_kHz"]), int(row["spot_um"])
            power = float(row["power_W"])
            grids[freq, spot].append(power)
            avg, sd = mean(values), stdev(values)  # sample SD uses n - 1
            rows.append(dict(
                field=field, frequency_kHz=freq, spot_um=spot, power_W=f"{power:.3f}",
                n_readings=len(values), mean_nm=f"{avg:.9f}", sd_nm=f"{sd:.9f}",
                score_nm=f"{avg + sd:.9f}", jackknife_se_nm=f"{jackknife_se(values):.9f}",
            ))

    expected = [round(9.125 + 1.835 * i, 3) for i in range(14)]
    if len(grids) != 6 or any(sorted(g) != expected for g in grids.values()):
        raise ValueError("Expected six complete 14-power sweeps")
    if scans or sum(r["n_readings"] for r in rows) != 558:
        raise ValueError("Expected all fields to match and 558 valid readings")
    return sorted(rows, key=lambda r: r["field"])


if __name__ == "__main__":
    rows = build_rows()
    path = HERE / "processed_scores.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} fields to {path.name}")
