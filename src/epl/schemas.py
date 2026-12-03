"""Pydantic models: the shape of the JSON the API sends back."""

from datetime import date
from typing import Literal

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


class MatchOut(BaseModel):
    """One match result, with team names instead of database IDs."""

    match_date: date
    home_team: str
    away_team: str
    home_goals: int
    away_goals: int
    result: Literal["H", "D", "A"]
    home_shots: int
    away_shots: int
    home_shots_on_target: int
    away_shots_on_target: int


class VenueRecord(BaseModel):
    """A team's results at home, or away."""

    played: int
    won: int
    drawn: int
    lost: int
    goals_for: int
    goals_against: int


class TeamStats(TableRow):
    """One team's full stats: its table row plus shots and home/away splits."""

    shots: int
    shots_on_target: int
    home: VenueRecord
    away: VenueRecord
