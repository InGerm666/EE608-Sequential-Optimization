"""Check the published files independently of any optimization policy."""

import csv
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read_rows(filename):
    with (DATA / filename).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def test_six_complete_sweeps():
    rows = read_rows("candidates.csv")
    assert len(rows) == len({row["field"] for row in rows}) == 84
    sweeps = defaultdict(list)
    for row in rows:
        key = int(row["frequency_kHz"]), int(row["spot_um"])
        sweeps[key].append(Decimal(row["power_W"]))
    assert set(sweeps) == {(40, 125), (60, 125), (80, 125), (40, 140), (40, 160), (40, 200)}
    grid = [Decimal("9.125") + Decimal("1.835") * i for i in range(14)]
    for powers in sweeps.values():
        assert sorted(powers) == grid


def test_unique_scans_and_valid_band_coverage():
    fields = {row["field"] for row in read_rows("candidates.csv")}
    rows = read_rows("hidden_wli.csv")
    pairs = {(row["field"], int(row["scan"])) for row in rows}
    assert len(rows) == len(pairs) == 588
    assert pairs == {(field, scan) for field in fields for scan in range(1, 8)}
    valid = Counter()
    for row in rows:
        value = row["Sa_5_10_um"]
        if value:
            assert Decimal(value).is_finite() and Decimal(value) >= 0
            valid[row["field"]] += 1
    assert sum(valid.values()) == 558
    assert all(3 <= valid[field] <= 7 for field in fields)
