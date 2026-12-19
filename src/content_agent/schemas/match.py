from typing import Any

from pydantic import BaseModel, ConfigDict


class FootballTeam(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    name: str
    image_url: str | None = None


class MatchData(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    date: str | None = None
    time_utc: str | None = None
    status: str | None = None
    home_team: FootballTeam
    away_team: FootballTeam
    score_home: int | None = None
    score_away: int | None = None


class ConsolidatedMatchData(BaseModel):
    model_config = ConfigDict(extra="allow")

    match_data: MatchData
    team_analytics: dict[str, Any]
    player_analytics: dict[str, Any]
    events: dict[str, Any]
