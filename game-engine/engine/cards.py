RANKS = "23456789TJQKA"
SUITS = "shdc"
RANK_VALUES = {rank: value for value, rank in enumerate(RANKS, start=2)}


def full_deck():
    return [rank + suit for rank in RANKS for suit in SUITS]


def is_card(card):
    return isinstance(card, str) and len(card) == 2 and card[0] in RANKS and card[1] in SUITS


def rank_value(card):
    return RANK_VALUES[card[0]]


def suit_of(card):
    return card[1]