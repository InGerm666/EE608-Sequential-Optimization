"""Replay a measured sweep. Only the evaluator can score the completed path."""

import csv
from math import isfinite
from pathlib import Path
from typing import NamedTuple

WORK = Path(__file__).resolve().parents[1]
SCORES = WORK / "01_data_processing/processed_scores.csv"
GRID = tuple(round(9.125 + 1.835 * i, 3) for i in range(14))


class Reading(NamedTuple):
    field: int
    score_nm: float
    se_nm: float


def load_sweeps(path=SCORES):
    """Group the answer table by (frequency in kHz, spot diameter in um)."""
    sweeps = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            condition = int(row["frequency_kHz"]), int(row["spot_um"])
            sweep = sweeps.setdefault(condition, {})
            power = float(row["power_W"])
            score = float(row["score_nm"])
            error = float(row["jackknife_se_nm"])
            if power in sweep:
                raise ValueError(f"Duplicate power {power} W for {condition}")
            if not (isfinite(score) and score > 0 and isfinite(error) and error >= 0):
                raise ValueError(f"Invalid score or error for field {row['field']}")
            sweep[power] = Reading(int(row["field"]), score, error)
    if len(sweeps) != 6 or any(tuple(sorted(s)) != GRID for s in sweeps.values()):
        raise ValueError("Expected six conditions with the same 14 powers")
    return sweeps


def validate_start(starts):
    if len(starts) != 3 or len(set(starts)) != 3 or not set(starts) <= set(GRID):
        raise ValueError("Choose three distinct starting powers on the grid")


def replay(sweep, starts, choose, additional=11):
    """Return the query order in watts. Each new run has a fresh history.

    choose(seen, remaining) receives a snapshot mapping measured powers to
    (score_nm, se_nm) pairs and a sorted tuple of untested powers in W.
    """
    validate_start(starts)
    if type(additional) is not int or not 0 <= additional <= 11:
        raise ValueError("Additional trials must be an integer from 0 to 11")

    def reveal(power):
        reading = sweep[power]
        return reading.score_nm, reading.se_nm

    seen = {p: reveal(p) for p in starts}
    for _ in range(additional):
        remaining = tuple(p for p in GRID if p not in seen)
        choice = choose(seen.copy(), remaining)
        if choice not in remaining:
            raise ValueError(f"Expected an untested grid power, got {choice!r}")
        seen[choice] = reveal(choice)
    return tuple(seen)


def evaluate(sweep, path):
    """Score the fixed path for every budget, including the three starts."""
    optimum = min(r.score_nm for r in sweep.values())
    rows = []
    for total in range(3, len(path) + 1):
        best = min(path[:total], key=lambda p: (sweep[p].score_nm, p))
        current = sweep[path[total - 1]]
        score = sweep[best].score_nm
        rows.append(dict(
            additional_trials=total - 3,
            total_trials=total,
            measured_powers_W=" ".join(f"{p:.3f}" for p in path[:total]),
            new_power_W=path[total - 1] if total > 3 else None,
            new_score_nm=current.score_nm if total > 3 else None,
            recommended_power_W=best,
            recommended_field=sweep[best].field,
            recommended_score_nm=score,
            hit=score == optimum,
            gap_pct=100 * (score - optimum) / optimum,
        ))
    return rows
