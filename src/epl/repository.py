"""All the SQL the API needs, in one place.

Each function takes an open connection, runs one query and returns
Pydantic models. Route functions call these instead of writing SQL.
"""

import psycopg
from psycopg.rows import dict_row

from epl.schemas import MatchOut, TableRow


def get_league_table(conn: psycopg.Connection) -> list[TableRow]:
    """Every team in league order, from the league_table view."""
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT position, team, played, won, drawn, lost,
                   goals_for, goals_against, goal_difference, points
            FROM league_table
            ORDER BY position
            """
        )
        return [TableRow(**row) for row in cur.fetchall()]


MATCHES_QUERY = """
    SELECT m.match_date,
           home.name AS home_team,
           away.name AS away_team,
           m.home_goals,
           m.away_goals,
           CASE
               WHEN m.home_goals > m.away_goals THEN 'H'
               WHEN m.home_goals < m.away_goals THEN 'A'
               ELSE 'D'
           END AS result,
           m.home_shots,
           m.away_shots,
           m.home_shots_on_target,
           m.away_shots_on_target
    FROM matches AS m
    JOIN teams AS home ON home.id = m.home_team_id
    JOIN teams AS away ON away.id = m.away_team_id
"""


def get_matches(conn: psycopg.Connection, team: str | None = None) -> list[MatchOut]:
    """Matches in date order: all of them, or only those involving one team.

    The team name is matched without regard to upper/lower case.
    """
    query = MATCHES_QUERY
    params: tuple = ()
    if team is not None:
        query += " WHERE lower(home.name) = lower(%s) OR lower(away.name) = lower(%s)"
        params = (team, team)
    query += " ORDER BY m.match_date, m.id"

    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(query, params)
        return [MatchOut(**row) for row in cur.fetchall()]
