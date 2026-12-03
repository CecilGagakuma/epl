"""All the SQL the API needs, in one place.

Each function takes an open connection, runs one query and returns
Pydantic models. Route functions call these instead of writing SQL.
"""

import psycopg
from psycopg.rows import dict_row

from epl.schemas import TableRow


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
