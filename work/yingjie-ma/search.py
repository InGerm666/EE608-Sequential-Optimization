"""Choose the measured pair with the lowest J = mean + sample SD in at most 8 trials."""
import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean, stdev


def J(a):
    return mean(a) + stdev(a)


def search(start, measure, powers, frequencies):
    """Start with three pairs, compare three frequencies, then refine the best two."""
    high, lower = powers[-1], powers[-2]
    seen = {x: measure(x) for x in start}
    for f in frequencies:
        if (high, f) not in seen:
            seen[high, f] = measure((high, f))
    for f in sorted(frequencies, key=lambda f: seen[high, f])[:2]:
        if (lower, f) not in seen:
            seen[lower, f] = measure((lower, f))
    return min(seen, key=seen.get), len(seen)


def load_scores():
    data = Path(__file__).resolve().parents[2] / "data"
    scans = defaultdict(list)
    with (data / "hidden_wli.csv").open() as file:
        for row in csv.DictReader(file):
            if row["Sa_5_10_um"]:
                scans[row["field"]].append(1000 * float(row["Sa_5_10_um"]))
    scores = {}
    with (data / "candidates.csv").open() as file:
        for row in csv.DictReader(file):
            if int(row["spot_um"]) == 125:
                x = float(row["power_W"]), int(row["frequency_kHz"])
                scores[x] = J(scans[row["field"]])
    return scores


if __name__ == "__main__":
    scores = load_scores()
    powers = sorted({p for p, f in scores})
    frequencies = sorted({f for p, f in scores})
    start = [(16.465, 40), (20.135, 40), (23.805, 40)]
    pair, n = search(start, scores.__getitem__, powers, frequencies)
    print(f"{n} trials: {pair[0]:.3f} W, {pair[1]} kHz, J = {scores[pair]:.3f} nm")

    # Only the evaluator compares each search with the full-grid minimum.
    best = min(scores, key=scores.get)
    trials, hits = [], 0
    for start in combinations(scores, 3):
        pair, n = search(start, scores.__getitem__, powers, frequencies)
        if best not in start:
            trials.append(n)
            hits += int(pair == best)
    print(f"Initial misses: {hits}/{len(trials)} recovered, {mean(trials):.2f} trials on average, {max(trials)} max")
