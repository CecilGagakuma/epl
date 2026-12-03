"""Pydantic models: the shape of the JSON the API sends back."""

from pydantic import BaseModel


class TableRow(BaseModel):
    """One team's line in the league table."""

    position: int
    team: str
    played: int
    won: int
    drawn: int
    lost: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int
