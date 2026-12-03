"""Tests for the API routes.

These replace the database with fake data, so they test the routes on their
own (status codes, JSON shape, parameters) and run without Postgres.
"""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from epl import api, repository
from epl.schemas import MatchOut, TableRow, TeamStats, VenueRecord

LEICESTER = TableRow(
    position=1, team="Leicester", played=2, won=2, drawn=0, lost=0,
    goals_for=5, goals_against=2, goal_difference=3, points=6,
)

MATCH = MatchOut(
    match_date=date(2015, 8, 8), home_team="Leicester", away_team="Sunderland",
    home_goals=4, away_goals=2, result="H", home_shots=18, away_shots=11,
    home_shots_on_target=10, away_shots_on_target=5,
)


@pytest.fixture
def client():
    """A test client whose routes get a dummy connection instead of a real one."""
    api.app.dependency_overrides[api.get_conn] = lambda: None
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_table_returns_rows_in_order(client, monkeypatch):
    monkeypatch.setattr(repository, "get_league_table", lambda conn: [LEICESTER])

    response = client.get("/table")

    assert response.status_code == 200
    assert response.json() == [LEICESTER.model_dump()]


def test_matches_without_filter_asks_for_all_matches(client, monkeypatch):
    calls = []
    monkeypatch.setattr(
        repository, "get_matches", lambda conn, team: calls.append(team) or [MATCH]
    )

    response = client.get("/matches")

    assert response.status_code == 200
    assert response.json()[0]["match_date"] == "2015-08-08"
    assert calls == [None]


def test_matches_passes_team_filter_through(client, monkeypatch):
    calls = []
    monkeypatch.setattr(
        repository, "get_matches", lambda conn, team: calls.append(team) or []
    )

    response = client.get("/matches", params={"team": "Man City"})

    assert response.status_code == 200
    assert calls == ["Man City"]


def test_team_found(client, monkeypatch):
    venue = VenueRecord(played=1, won=1, drawn=0, lost=0, goals_for=4, goals_against=2)
    stats = TeamStats(
        **LEICESTER.model_dump(), shots=30, shots_on_target=15, home=venue, away=venue
    )
    monkeypatch.setattr(repository, "get_team_stats", lambda conn, name: stats)

    response = client.get("/teams/Leicester")

    assert response.status_code == 200
    body = response.json()
    assert body["team"] == "Leicester"
    assert body["home"]["won"] == 1


def test_unknown_team_returns_404(client, monkeypatch):
    monkeypatch.setattr(repository, "get_team_stats", lambda conn, name: None)

    response = client.get("/teams/Nobody")

    assert response.status_code == 404
    assert response.json() == {"detail": "Team not found: Nobody"}
