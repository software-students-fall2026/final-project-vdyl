def blind_seats(num_players, button):
    if num_players == 2:
        other = (button + 1) % 2
        return button, other, button, other
    return (
        (button + 1) % num_players,
        (button + 2) % num_players,
        (button + 3) % num_players,
        (button + 1) % num_players,
    )


def split_pot(pot, winners, players, button):
    first = (button + 1) % len(players)
    ordered = [player for player in players[first:] + players[:first] if player in winners]
    share, odd = divmod(pot, len(ordered))
    return [
        {"bot_id": player, "amount": share + (1 if i < odd else 0)}
        for i, player in enumerate(ordered)
    ]