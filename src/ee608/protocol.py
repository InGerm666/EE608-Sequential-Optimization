"""The visible state of a single power sweep. No file access or hidden scores."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class Measurement:
    power_w: float
    score_nm: float

    def __post_init__(self) -> None:
        if not isfinite(self.power_w) or not isfinite(self.score_nm):
            raise ValueError("Each measurement needs a finite power and score.")


@dataclass(frozen=True, slots=True)
class SearchState:
    """Pass only the public grid and the real observations in query order."""

    grid_w: tuple[float, ...]
    observed: tuple[Measurement, ...]

    def __post_init__(self) -> None:
        # Freeze the caller's data even if it came from mutable CSV row lists.
        object.__setattr__(self, "grid_w", tuple(self.grid_w))
        object.__setattr__(self, "observed", tuple(self.observed))
        if not self.grid_w or not all(map(isfinite, self.grid_w)):
            raise ValueError("The candidate grid needs finite powers.")
        if len(set(self.grid_w)) != len(self.grid_w):
            raise ValueError("Candidate powers must be distinct.")
        measured = [point.power_w for point in self.observed]
        if len(set(measured)) != len(measured) or not set(measured).issubset(self.grid_w):
            raise ValueError("Only distinct powers on the grid may enter the history.")

    @property
    def remaining_w(self) -> tuple[float, ...]:
        measured = {point.power_w for point in self.observed}
        return tuple(power for power in self.grid_w if power not in measured)

    def after_query(self, result: Measurement) -> "SearchState":
        return SearchState(self.grid_w, self.observed + (result,))
