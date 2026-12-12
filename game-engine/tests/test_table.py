import pytest

from engine.table import blind_seats, split_pot


@pytest.mark.parametrize(
    "num_players, button, expected",
    [
        (2, 0, (0, 1, 0, 1)),
        (2, 1, (1, 0, 1, 0)),
        (3, 0, (1, 2, 0, 1)),
        (6, 4, (5, 0, 1, 5)),
    ],
)
def test_blind_seats(num_players, button, expected):
    assert blind_seats(num_players, button) == expected


def test_split_pot_single_winner():
    assert split_pot(300, ["b"], ["a", "b", "c"], 0) == [{"bot_id": "b", "amount": 300}]


def test_split_pot_odd_chip_goes_left_of_button():
    assert split_pot(25, ["b", "c"], ["a", "b", "c"], 1) == [
        {"bot_id": "c", "amount": 13},
        {"bot_id": "b", "amount": 12},
    ]