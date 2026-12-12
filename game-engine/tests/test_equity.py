import pytest

from engine.equity import chen_score, preflop_strength


@pytest.mark.parametrize(
    "hole, expected",
    [
        (["As", "Ah"], 20),
        (["2s", "2h"], 5),
        (["9s", "9h"], 9),
        (["As", "Ks"], 12),
        (["Ah", "Kd"], 10),
        (["Js", "Ts"], 9),
        (["7h", "2d"], -1),
    ],
)
def test_chen_score(hole, expected):
    assert chen_score(hole) == expected


def test_preflop_strength_is_between_0_and_1():
    assert preflop_strength(["As", "Ah"]) == 1.0
    assert preflop_strength(["7h", "2d"]) == 0.0


def test_better_hands_are_stronger():
    assert preflop_strength(["As", "Ks"]) > preflop_strength(["Ah", "Kd"]) > preflop_strength(["9h", "4c"])