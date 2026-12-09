class BettingRound:
    def __init__(self, order, stacks, big_blind, bets=None):
        self.order = list(order)
        self.stacks = stacks
        self.big_blind = big_blind
        self.bets = {player: 0 for player in self.order}
        self.bets.update(bets or {})
        self.current_bet = max(self.bets.values())
        self.min_raise = big_blind
        self.folded = set()
        self.to_act = [player for player in self.order if stacks[player] > 0]

    def remaining(self):
        return [player for player in self.order if player not in self.folded]

    def next_player(self):
        if len(self.remaining()) < 2 or not self.to_act:
            return None
        return self.to_act[0]

    def to_call(self, player):
        return min(self.current_bet - self.bets[player], self.stacks[player])

    def act(self, player, action, raise_to=0):
        if player != self.next_player():
            raise ValueError(f"it is not {player}'s turn")
        owed = self.to_call(player)
        if action == "fold":
            self.folded.add(player)
            added = 0
        elif action == "check":
            if owed:
                raise ValueError("cannot check facing a bet")
            added = 0
        elif action == "call":
            if not owed:
                raise ValueError("nothing to call")
            added = self._pay(player, owed)
        else:
            raise ValueError(f"unknown action: {action}")
        self.to_act.pop(0)
        return action, added

    def _pay(self, player, amount):
        self.stacks[player] -= amount
        self.bets[player] += amount
        return amount