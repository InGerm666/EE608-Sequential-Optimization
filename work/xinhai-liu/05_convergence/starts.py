"""Export shared starting triples without reading hidden scores."""

import csv
from itertools import combinations
from pathlib import Path


def main():
    work = Path(__file__).resolve().parents[1]
    grids = {}
    with (work.parents[1] / "data/candidates.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            condition = row["frequency_kHz"], row["spot_um"]
            grids.setdefault(condition, []).append(float(row["power_W"]))

    expected = [round(9.125 + 1.835 * i, 3) for i in range(14)]
    if len(grids) != 6 or any(sorted(grid) != expected for grid in grids.values()):
        raise ValueError("Expected six conditions with the same 14 powers each")

    output = work / "out/starts.csv"
    output.parent.mkdir(exist_ok=True)
    triples = list(combinations(expected, 3))
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["power_1_W", "power_2_W", "power_3_W"])
        writer.writerows(triples)
    print(f"{len(triples)} triples per condition saved to {output}")


if __name__ == "__main__":
    main()
