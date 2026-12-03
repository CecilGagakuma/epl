"""HTTP API for the Premier League stats pipeline.

Run it from the project root:
    uvicorn epl.api:app --app-dir src --reload
"""

from collections.abc import Iterator
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, HTTPException

from epl import repository
from epl.db import connect
from epl.schemas import MatchOut, TableRow, TeamStats

app = FastAPI(title="EPL Stats API")


def get_conn() -> Iterator[psycopg.Connection]:
    """Give a route a database connection, and close it when the request ends."""
    with connect() as conn:
        yield conn


# Shorthand for "a connection that FastAPI provides via get_conn".
DbConn = Annotated[psycopg.Connection, Depends(get_conn)]


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the API is running."""
    return {"status": "ok"}


@app.get("/table")
def read_table(conn: DbConn) -> list[TableRow]:
    """The current league table, in league order."""
    return repository.get_league_table(conn)


@app.get("/matches")
def read_matches(conn: DbConn, team: str | None = None) -> list[MatchOut]:
    """All matches in date order. Add ?team=Arsenal for one team's matches."""
    return repository.get_matches(conn, team)


@app.get("/teams/{name}")
def read_team(conn: DbConn, name: str) -> TeamStats:
    """One team's stats: table position, shots, and home vs away record."""
    stats = repository.get_team_stats(conn, name)
    if stats is None:
        raise HTTPException(status_code=404, detail=f"Team not found: {name}")
    return stats
