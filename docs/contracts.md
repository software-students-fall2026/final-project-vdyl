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

