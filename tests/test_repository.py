"""Read-only checks of the SQL in repository.py against your real database.

They only run when Postgres is reachable and has data loaded (run db_load.py
first); otherwise they are skipped. They never change any data.
"""

import psycopg
import pytest

from epl import repository
from epl.db import connect


@pytest.fixture(scope="module")
def conn():
    try:
        connection = connect()
    except (psycopg.OperationalError, KeyError):
        pytest.skip("Postgres is not running or .env is missing")
    with connection:
        if not repository.get_league_table(connection):
            pytest.skip("No matches loaded yet: run db_load.py first")
        yield connection


def test_table_is_in_league_order(conn):
    table = repository.get_league_table(conn)

    assert [row.position for row in table] == list(range(1, len(table) + 1))
    sort_keys = [(r.points, r.goal_difference, r.goals_for) for r in table]
    assert sort_keys == sorted(sort_keys, reverse=True)


def test_team_filter_only_returns_that_teams_matches(conn):
    team = repository.get_league_table(conn)[0].team

    matches = repository.get_matches(conn, team.upper())

    assert matches
    assert all(team in (m.home_team, m.away_team) for m in matches)


def test_home_and_away_add_up_to_totals(conn):
    for row in repository.get_league_table(conn):
        stats = repository.get_team_stats(conn, row.team)
        assert stats.played == stats.home.played + stats.away.played
        assert stats.goals_for == stats.home.goals_for + stats.away.goals_for
        assert stats.won == stats.home.won + stats.away.won


def test_unknown_team_gives_none(conn):
    assert repository.get_team_stats(conn, "Not A Real Team FC") is None
