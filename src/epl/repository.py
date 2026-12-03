"""All the SQL the API needs, in one place.

Each function takes an open connection, runs one query and returns
Pydantic models. Route functions call these instead of writing SQL.
"""

import psycopg
from psycopg.rows import dict_row

from epl.schemas import MatchOut, TableRow, TeamStats, VenueRecord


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


TEAM_SPLITS_QUERY = """
    WITH team_results AS (
        -- One row per match for this team, from its own side.
        SELECT 'home' AS venue,
               home_goals AS scored, away_goals AS conceded,
               home_shots AS shots, home_shots_on_target AS shots_on_target
        FROM matches
        WHERE home_team_id = (SELECT id FROM teams WHERE name = %(team)s)
        UNION ALL
        SELECT 'away',
               away_goals, home_goals,
               away_shots, away_shots_on_target
        FROM matches
        WHERE away_team_id = (SELECT id FROM teams WHERE name = %(team)s)
    )
    SELECT venue,
           count(*)                                 AS played,
           count(*) FILTER (WHERE scored > conceded) AS won,
           count(*) FILTER (WHERE scored = conceded) AS drawn,
           count(*) FILTER (WHERE scored < conceded) AS lost,
           sum(scored)                              AS goals_for,
           sum(conceded)                            AS goals_against,
           sum(shots)                               AS shots,
           sum(shots_on_target)                     AS shots_on_target
    FROM team_results
    GROUP BY venue
"""

EMPTY_VENUE = {"played": 0, "won": 0, "drawn": 0, "lost": 0,
               "goals_for": 0, "goals_against": 0, "shots": 0, "shots_on_target": 0}


def get_team_stats(conn: psycopg.Connection, name: str) -> TeamStats | None:
    """One team's stats, or None if no team by that name has played.

    The name is matched without regard to upper/lower case.
    """
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            "SELECT * FROM league_table WHERE lower(team) = lower(%s)",
            (name,),
        )
        table_row = cur.fetchone()
        if table_row is None:
            return None

        # Use the exact stored name from here on (e.g. "Man City").
        cur.execute(TEAM_SPLITS_QUERY, {"team": table_row["team"]})
        venues = {row["venue"]: row for row in cur.fetchall()}

    home = venues.get("home", EMPTY_VENUE)
    away = venues.get("away", EMPTY_VENUE)
    return TeamStats(
        **table_row,
        shots=home["shots"] + away["shots"],
        shots_on_target=home["shots_on_target"] + away["shots_on_target"],
        home=VenueRecord(**home),
        away=VenueRecord(**away),
    )
