from itertools import combinations

MAX_TABLE = 6


def check_bot_ids(bot_ids):
    """Raise ValueError unless there are at least two bots and no repeats."""
    if len(bot_ids) < 2:
        raise ValueError("a tournament needs at least 2 bots")
    if len(set(bot_ids)) != len(bot_ids):
        raise ValueError("bot_ids must be unique")


def schedule(bot_ids, seed, table=False):
    """Return one match per pair of bots (seed = tournament seed + pair index), or one match with every bot."""
    check_bot_ids(bot_ids)
    if table:
        if len(bot_ids) > MAX_TABLE:
            raise ValueError(f"a table holds at most {MAX_TABLE} bots")
        return [{"bot_ids": list(bot_ids), "seed": seed}]
    return [
        {"bot_ids": list(pair), "seed": seed + index} for index, pair in enumerate(combinations(bot_ids, 2))
    ]