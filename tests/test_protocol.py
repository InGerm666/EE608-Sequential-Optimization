"""Use a small synthetic grid. These checks do not evaluate a search algorithm."""

import pytest

from ee608.protocol import Measurement, SearchState


@pytest.fixture
def start():
    return SearchState(
        (1.0, 2.0, 3.0, 4.0, 5.0),
        (Measurement(2.0, 9.0), Measurement(4.0, 5.0), Measurement(1.0, 10.0)),
    )


def test_one_new_result_preserves_prior_history(start):
    new = Measurement(5.0, 12.0)
    updated = start.after_query(new)
    assert start.remaining_w == (3.0, 5.0)
    assert updated.observed == start.observed + (new,)
    assert updated.remaining_w == (3.0,)


@pytest.mark.parametrize("power", [2.0, 2.5])
def test_repeated_or_off_grid_power_is_rejected(start, power):
    with pytest.raises(ValueError):
        start.after_query(Measurement(power, 8.0))


def test_missing_score_is_rejected():
    with pytest.raises(ValueError):
        Measurement(3.0, float("nan"))


def test_appending_to_source_list_cannot_change_logged_history(start):
    history = list(start.observed)
    snapshot = SearchState(start.grid_w, history)
    history.append(Measurement(5.0, 7.0))
    assert snapshot.observed == start.observed
    assert snapshot.remaining_w == (3.0, 5.0)
