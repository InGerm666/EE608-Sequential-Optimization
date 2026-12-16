"""Check how stable the measured optimum is within each power sweep.

These are offline sensitivity checks. Dropping one scan of an area does not
simulate an independent processing trial. Flip counts are not probabilities.
"""

import csv
from collections import defaultdict
from math import isfinite
from pathlib import Path
from statistics import mean, stdev


WORK = Path(__file__).resolve().parents[1]
DATA = WORK.parents[1] / "data"
OUT = WORK / "out" / "stopping"
WEIGHTS = (0, 0.5, 1, 2)


def rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def load():
    scans = defaultdict(dict)
    for r in rows("hidden_wli.csv"):
        field, scan = int(r["field"]), int(r["scan"])
        assert scan not in scans[field]
        raw = r["Sa_5_10_um"].strip()
        scans[field][scan] = float(raw) * 1000 if raw else None

    sweeps = defaultdict(dict)
    for r in rows("candidates.csv"):
        key = int(r["frequency_kHz"]), int(r["spot_um"])
        power, field = float(r["power_W"]), int(r["field"])
        readings = scans.pop(field)
        assert power not in sweeps[key] and sorted(readings) == list(range(1, 8))
        valid = {i: v for i, v in readings.items() if v is not None}
        assert len(valid) >= 3 and all(isfinite(v) and v >= 0 for v in valid.values())
        sweeps[key][power] = field, valid
    assert not scans and len(sweeps) == 6
    assert all(len(sweep) == 14 for sweep in sweeps.values())
    return sweeps


def score(values, weight=1):
    return mean(values) + weight * stdev(values)


def rank(scores):
    # In case of equal measured scores, prefer the lower power.
    return sorted(scores, key=lambda p: (scores[p], p))[:2]


def write(name, records):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"measurement_{name}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main():
    summary, deletions, weights = [], [], []
    for (freq, spot), sweep in sorted(load().items(), key=lambda item: item[0][::-1]):
        key = dict(frequency_kHz=freq, spot_um=spot)
        scores = {p: score(v.values()) for p, (_, v) in sweep.items()}
        best, second = rank(scores)
        assert scores[best] < scores[second]

        for weight in WEIGHTS:
            changed = {p: score(v.values(), weight) for p, (_, v) in sweep.items()}
            first, other = rank(changed)
            weights.append(dict(**key, lambda_sd=weight, best_W=first, best_nm=changed[first],
                                second_W=other, second_nm=changed[other],
                                changed_vs_lambda1=int(first != best)))

        checks = flips = 0
        for power, (field, values) in sorted(sweep.items()):
            for scan, value in sorted(values.items()):
                reduced = score([v for i, v in values.items() if i != scan])
                changed = {**scores, power: reduced}
                first, _ = rank(changed)
                flip = int(first != best)
                checks += 1
                flips += flip
                deletions.append(dict(**key, field=field, power_W=power, omitted_scan=scan,
                                      omitted_nm=value, original_n=len(values),
                                      original_nm=scores[power], reduced_nm=reduced,
                                      best_W=best, new_best_W=first,
                                      new_best_nm=changed[first], flip=flip))
        summary.append(dict(**key, best_W=best, best_nm=scores[best], second_W=second,
                            second_nm=scores[second], margin_nm=scores[second] - scores[best],
                            gap_pct=100 * (scores[second] / scores[best] - 1),
                            deletions=checks, flips=flips))
        print(f"{freq} kHz / {spot} um: {best:.3f} W, next {second:.3f} W, "
              f"margin {scores[second] - scores[best]:.3f} nm, flips {flips}/{checks}")

    assert len(deletions) == 558 and len(weights) == 6 * len(WEIGHTS)
    assert sum(r["flips"] for r in summary) == sum(r["flip"] for r in deletions)
    write("summary", summary)
    write("deletions", deletions)
    write("weights", weights)


if __name__ == "__main__":
    main()
