# Poker Bot Arena

[![game-engine](https://github.com/software-students-fall2026/final-project-vdyl/actions/workflows/game-engine.yml/badge.svg)](https://github.com/software-students-fall2026/final-project-vdyl/actions/workflows/game-engine.yml) [![web](https://github.com/software-students-fall2026/final-project-vdyl/actions/workflows/web.yml/badge.svg)](https://github.com/software-students-fall2026/final-project-vdyl/actions/workflows/web.yml) [![arena](https://github.com/software-students-fall2026/final-project-vdyl/actions/workflows/arena.yml/badge.svg)](https://github.com/software-students-fall2026/final-project-vdyl/actions/workflows/arena.yml)

Docker Hub:
[Web](https://hub.docker.com/r/thenice28/poker-game-web)
[Engine](https://hub.docker.com/r/thenice28/poker-game-engine)
[Arena](https://hub.docker.com/r/thenice28/poker-arena)

Deployed URL: https://poker.centipedes.me/

Build poker bots from eight personality sliders, put them in tournaments against each other, and see who comes out on top. A game engine plays no-limit Texas hold'em between the bots, an arena worker runs the tournaments in the background, and a web app shows the leaderboard, head-to-head records, match histories and a hand-by-hand replay of sample hands.

## Team

- [Veer Pratap Singh](https://github.com/sing1179)
- [Yusef Moustafa](https://github.com/YusefMoustafa)
- [Denise Koswara](https://github.com/denisekos)
- [Levi Gilbert-Adler](https://github.com/9021007)
- [Monica Lee](https://github.com/monica9482)

## Run Everything

For convenience of development and deployment, we use Docker Compose for this app.

#### **Step 1:** Copy `env.example` to `.env`:
```cp env.example .env```

#### **Step 2:** Create a secret key for `.env`:
Generate a random long key using `openssl rand -hex 32` or `python3 -c 'import secrets; print(secrets.token_hex(32))'`. Your password manager may also have an option to generate one. Set `SECRET_KEY` in `.env` to this value.

#### **Step 3:** Start the app:

If you are deploying to production, run `docker compose up -d`.
For local development, run `docker compose up --watch`. This will watch for code changes and automatically reflect them in the containers. 

Port 80 will now serve the frontend. You can edit `docker-compose.yaml` to change the port.

No starter data is required. There are 6 default bots that autopopulate on startup. Optionally, you can add some sample matches and replays using `docker compose exec web python -m results.demo_data`, followed by `docker compose restart web`. Be aware that doing so will wipe existing bots, tournaments, matches, and ratings.

## CI/CD

Each subsystem has its own GitHub Actions workflow (`game-engine.yml`, `web.yml`, `arena.yml`) that runs `black`, `pylint` and ensures that tests have at least 80% coverage on every merge with `main`. On a push to `main`, it also builds the image and pushes it to Docker Hub. After all image builds complete, `deploy.yml` then automatically deploys the new images on the Digital Ocean droplet. `integration.yml` runs end-to-end tests across the engine, arena and web app.

## Subsystem 1: Game engine

Plays no-limit Texas hold'em between bots and returns the results. A bot is just eight sliders (see [contracts](docs/contracts.md#bot)); the engine turns them into decisions, plays the hands, and reports chips won and how each bot played.

### API

| method | path | returns |
|---|---|---|
| GET | `/health` | `{"status": "ok"}` |
| GET | `/presets` | six ready-made bots |
| POST | `/play` | plays a match; request and response in [contracts](docs/contracts.md#post-play) |

Errors always come back as `{"error": "..."}`. The same request with the same seed always gives the same response.

### How a bot decides

- **Hand strength:** preflop uses the Chen formula; after the flop a seeded Monte Carlo simulation estimates equity against the players still in.
- **Lines from sliders:** tightness and pot odds set the line to continue, aggression sets the line to raise, bet size sets how much.
- **Adjustments:** late position, chips already invested, a chance to bluff, tilt after recent losses, and a read on how often opponents fold or raise.

Every action in a hand history carries a short reason, e.g. `strength 0.71 over raise line 0.49, raising to 120`.

### Run the game engine

Needs Python 3.12+. No environment variables or database.

```
cd game-engine
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
flask --app app run --port 5001
```

With Docker (from the repo root):

```
docker build -t poker-game-engine game-engine
docker run --rm -p 5001:5001 poker-game-engine
```

Try a match (from the repo root):

```
curl -X POST localhost:5001/play -H "Content-Type: application/json" -d @docs/examples/play-request.json
```

A heads-up match of 200 hands takes a few seconds; keep matches to a few hundred hands per call.

### Game engine tests and lint

```
cd game-engine
python -m pytest --cov=app --cov=engine --cov-report=term-missing
black --check .
pylint app.py engine tests
```

CI runs all three on every push and pull request to `main`, then builds the image and pushes it to Docker Hub on merge.

## Subsystem 2: Web app

A Flask app (`web/`) on top of MongoDB. Live at https://poker.centipedes.me/.

- **Accounts:** register and log in (passwords are hashed). Building bots and starting tournaments need an account.
- **Presets** (`/bots`): six ready-made bots: Rock, Maniac, Calling Station, Shark, Hothead and Balanced.
- **Builder** (`/builder`, `/builder/new`, `/builder/mine`): build a bot from the eight sliders with a live radar chart, see every community bot with its Elo, or just your own.
- **Tournaments** (`/tournaments`): pick the bots, the hands per match and a format: a heads-up round robin (2-16 bots, every pair plays once) or one table (2-6 bots at the same table). The tournament is queued for the arena worker, and the list shows it as queued, running, done or failed, with a link to its matches.
- **Results:** leaderboard by Elo, head-to-head grid, match pages and a hand-by-hand replay viewer with step buttons and Play/Pause autoplay.

### Web tests and lint

```
cd web
pip install -r requirements-dev.txt
black --check .
pylint app.py results builder tournaments tests
python -m pytest --cov=app --cov=results --cov=builder --cov=tournaments
```

## Subsystem 3: Arena worker

A background worker (`arena/`) with no web interface. It turns queued tournaments into played matches:

1. Every 5 seconds it claims the oldest tournament with status `queued` and marks it `running`.
2. It schedules the matches: a round robin has one match per pair of bots, with match seed = tournament seed + pair index; a table tournament is a single match with all the bots. Either way a tournament can be replayed exactly.
3. It plays each match by calling the game engine's `POST /play`, then saves the match to `matches` and up to 20 sample hands to `hands` for the replay viewer.
4. After each match it updates Elo: every bot starts at 1200 with K = 32, and every pair of bots in the match counts as a win, loss or draw by net chips, scaled down for bigger tables.
5. It marks the tournament `done`, or `failed` with the error message if something goes wrong (for example, the engine can't be reached).

It reads `MONGO_URI`, `MONGO_DBNAME` and `ENGINE_URL` (default `http://localhost:5001`).

### Run the arena on its own

Needs MongoDB and the game engine running:

```
cd arena
pip install -r requirements.txt
python -m arena.worker
```

### Arena tests and lint

```
cd arena
pip install -r requirements-dev.txt
black --check .
pylint arena tests
python -m pytest --cov=arena
```

## Subsystem 4: Database

MongoDB 9, started by docker compose, with its data kept in `./db`. Collections:

| Collection | What it holds | Main fields |
|---|---|---|
| `users` | accounts | `username`, `password_hash` |
| `bots` | presets and user-built bots | `name`, `owner` (empty for presets), `sliders` (the 8 values from 0 to 1), `created_at`; presets also have `description` and `sprite` |
| `tournaments` | the arena's job queue | `status` (queued, running, done, failed), `format` (round_robin or table), `bot_ids`, `hands_per_match`, `seed`, `created_by`, `created_at`, `started_at`, `finished_at`, `error` |
| `matches` | one row per played match | `tournament_id`, `bot_ids`, `seed`, `hands_played`, `results` (net chips and stats per bot), `created_at` |
| `hands` | sample hands for the replay viewer | `match_id`, `hand_no`, `button`, `hole_cards`, `board`, `actions`, `winners` |
| `ratings` | each bot's Elo | `_id` (the bot id), `elo`, `matches_played`, `updated_at` |


