import pytest

from engine.cards import full_deck, is_card, rank_value, suit_of


def test_full_deck_has_52_unique_cards():
    deck = full_deck()
    assert len(deck) == 52
    assert len(set(deck)) == 52
    assert all(is_card(card) for card in deck)


@pytest.mark.parametrize("card, expected", [("2c", 2), ("Td", 10), ("Ks", 13), ("Ah", 14)])
def test_rank_value(card, expected):
    assert rank_value(card) == expected


def test_suit_of():
    assert suit_of("Qh") == "h"


@pytest.mark.parametrize("card", ["", "A", "1s", "Ax", "as", "Ahh", 14, None])
def test_is_card_rejects_bad_values(card):
    assert not is_card(card)