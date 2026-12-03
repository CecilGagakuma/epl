# ⚽ EPL Stats Pipeline

A backend data pipeline for Premier League match data, built with Python. It loads historical match results, stores them in PostgreSQL, and serves league tables and team stats through a FastAPI service. The end goal is an event-driven system where match events are streamed through Kafka and the league table updates live as a season replays, with everything running from a single `docker compose up`. I'm building this project to learn backend and data engineering practices: clean, tested code, containerization, CI, and stream processing.

**Status:** 🚧 Work in progress. Phase 3 complete: league table, matches and team stats are served by a FastAPI service backed by PostgreSQL.

**Tech stack:** Python · PostgreSQL · FastAPI · Docker · pytest
**Coming next:** GitHub Actions CI · Kafka

## Quick start

Requires Python 3.12+ and Docker Desktop.

```bash
# 1. Install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure the database (then edit .env and choose a password)
cp .env.example .env

# 3. Start PostgreSQL and create the tables
docker compose up -d
docker compose exec -T db psql -U epl -d epl < sql/schema.sql
docker compose exec -T db psql -U epl -d epl < sql/views.sql

# 4. Load a season of matches (see "Data" below)
PYTHONPATH=src python src/epl/db_load.py data/E0.csv

# 5. Run the API
uvicorn epl.api:app --app-dir src --reload
```

Then open <http://127.0.0.1:8000/docs> for interactive API documentation.

## Data

Match results come from [football-data.co.uk](https://www.football-data.co.uk/englandm.php). Download a Premier League season CSV and save it as `data/E0.csv`. The `data/` folder is not committed to Git.

## API

| Endpoint | Returns |
|---|---|
| `GET /health` | `{"status": "ok"}` when the API is running |
| `GET /table` | The league table, in league order |
| `GET /matches` | Every match, in date order |
| `GET /matches?team=Arsenal` | Only one team's matches (case-insensitive) |
| `GET /teams/{name}` | One team's stats, including home and away records; 404 if the team is unknown |

Example: `GET /table`

```json
[
  {
    "position": 1,
    "team": "Leicester",
    "played": 38,
    "won": 23,
    "drawn": 12,
    "lost": 3,
    "goals_for": 68,
    "goals_against": 36,
    "goal_difference": 32,
    "points": 81
  }
]
```

## Project layout

```text
src/epl/
├── models.py        Match dataclass
├── loader.py        Reads a football-data.co.uk CSV into Match objects
├── table.py         Computes the league table in Python
├── db.py            Database connection (settings from .env)
├── db_load.py       Loads a CSV into Postgres; safe to rerun
├── check_table.py   Checks the SQL table matches the Python one
├── schemas.py       Pydantic models for API responses
├── repository.py    All SQL used by the API
└── api.py           FastAPI routes
sql/
├── schema.sql       teams and matches tables
└── views.sql        league_table view
```

## Tests

```bash
pytest -v
```

The API tests use fake data and need no database. The repository tests run read-only queries against your local database when it is running and loaded, and are skipped otherwise.
