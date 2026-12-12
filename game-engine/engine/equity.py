import math

from engine.cards import rank_value, suit_of

HIGH_CARD_POINTS = {14: 10, 13: 8, 12: 7, 11: 6}
GAP_PENALTY = (0, 1, 2, 4)


def chen_score(hole_cards):
    high, low = sorted((rank_value(card) for card in hole_cards), reverse=True)
    points = HIGH_CARD_POINTS.get(high, high / 2)
    if high == low:
        return math.ceil(max(points * 2, 5))
    if suit_of(hole_cards[0]) == suit_of(hole_cards[1]):
        points += 2
    gap = high - low - 1
    points -= GAP_PENALTY[gap] if gap < len(GAP_PENALTY) else 5
    if gap <= 1 and high < 12:
        points += 1
    return math.ceil(points)


def preflop_strength(hole_cards):
    return min(max((chen_score(hole_cards) + 1) / 21, 0.0), 1.0)