import pytest

from engine.betting import BettingRound


def new_round(order=("a", "b", "c"), bets=None):
    stacks = {player: 1000 for player in order}
    for player, amount in (bets or {}).items():
        stacks[player] -= amount
    return BettingRound(order, stacks, big_blind=20, bets=bets), stacks


def preflop():
    return new_round(order=("c", "a", "b"), bets={"a": 10, "b": 20})


def test_everyone_checks():
    rnd, _ = new_round()
    for player in ("a", "b", "c"):
        assert rnd.next_player() == player
        assert rnd.act(player, "check") == ("check", 0)
    assert rnd.next_player() is None


def test_big_blind_gets_option():
    rnd, stacks = preflop()
    assert rnd.act("c", "call") == ("call", 20)
    assert rnd.act("a", "call") == ("call", 10)
    assert rnd.next_player() == "b"
    assert rnd.act("b", "check") == ("check", 0)
    assert rnd.next_player() is None
    assert stacks == {"a": 980, "b": 980, "c": 980}


def test_round_ends_when_one_player_left():
    rnd, _ = preflop()
    rnd.act("c", "fold")
    rnd.act("a", "fold")
    assert rnd.next_player() is None
    assert rnd.remaining() == ["b"]


def test_short_stack_call_goes_all_in():
    rnd, stacks = preflop()
    stacks["c"] = 15
    assert rnd.act("c", "call") == ("call", 15)
    assert stacks["c"] == 0


def test_wrong_player_cannot_act():
    rnd, _ = new_round()
    with pytest.raises(ValueError, match="turn"):
        rnd.act("b", "check")


def test_cannot_check_facing_bet():
    rnd, _ = preflop()
    with pytest.raises(ValueError, match="cannot check"):
        rnd.act("c", "check")


def test_cannot_call_nothing():
    rnd, _ = new_round()
    with pytest.raises(ValueError, match="nothing to call"):
        rnd.act("a", "call")


def test_unknown_action():
    rnd, _ = new_round()
    with pytest.raises(ValueError, match="unknown action"):
        rnd.act("a", "shove")