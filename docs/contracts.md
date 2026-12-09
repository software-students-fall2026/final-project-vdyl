# Data contracts

Shared formats between game-engine, arena and web. Change this file before changing any of them.

## Cards
Two-character strings: rank then suit.
- Ranks: `23456789TJQKA`
- Suits: `s h d c`
- Examples: `"As"`, `"Td"`, `"2c"`

## Bot
| field | type | notes |
|---|---|---|
| name | string | 1-30 chars, unique per owner |
| owner | string | username |
| sliders | object | all 8 keys required, each a float in [0, 1], default 0.5 |

Slider keys:
| key | 0 means | 1 means |
|---|---|---|
| tightness | plays almost any hand | plays only premium hands |
| aggression | checks and calls | bets and raises |
| bluff | never bluffs | bluffs often |
| bet_size | small bets | large bets |
| stubbornness | folds to pressure | rarely folds once in |
| tilt | unaffected by losses | plays looser after big losses |
| position | ignores seat | much looser in late position |
| adapt | ignores opponents | exploits opponent tendencies |

Example: [examples/bot.json](examples/bot.json)

## Game engine API

### GET /health
`200 {"status": "ok"}`

### POST /play
Plays `hands` hands of no-limit hold'em with one table of bots. Stacks reset to `starting_stack` every hand, so there are no side pots. Small blind is `big_blind / 2`. The button moves one seat each hand. The same request with the same seed always gives the same response.

Request:
| field | type | rules |
|---|---|---|
| bots | list of `{id, sliders}` | 2-6 bots, unique ids |
| hands | int | 1-10000 |
| seed | int | required |
| starting_stack | int | default 1000 |
| big_blind | int | even, default 20 |
| history_sample | int | 0 to `hands`, default 0; how many hand histories to return, starting from the first |

Response `200`:
| field | type | notes |
|---|---|---|
| seed | int | echoed back |
| hands_played | int | |
| results | list of `{bot_id, net_chips, hands_won}` | net_chips across all bots sums to 0 |
| histories | list of hand histories | first `history_sample` hands |

Invalid request: `400 {"error": "<message>"}`

Examples: [examples/play-request.json](examples/play-request.json), [examples/play-response.json](examples/play-response.json)