import pytest

from experiments.discretion.figure import draw, split


def row(games, passed, found):
    return {"games": games, "three_passed": passed, "observer_hits": f"{found}/{passed}", "wins_vs_observer": passed - found}


def test_the_parts_add_up_and_a_missing_shot_is_refused():
    assert split(row(10, 9, 5)) == (4, 5, 1)
    with pytest.raises(AssertionError):
        split({**row(10, 9, 5), "observer_hits": "5/8"})


def test_policies_on_different_deals_are_refused():
    assert draw({"always": row(10, 10, 8), "never": row(10, 6, 0)}).count("of 10</title></rect>") == 4
    with pytest.raises(AssertionError):
        draw({"always": row(10, 10, 8), "never": row(9, 6, 0)})
