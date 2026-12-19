from typing import Any

from pydantic import BaseModel, ConfigDict


class LineupPlayer(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    name: str | None = None
    shirt_number: int | None = None
    position: str | None = None
    starter: bool | None = None


class MatchLineup(BaseModel):
    model_config = ConfigDict(extra="allow")

    match_id: str | None = None
    team_id: str
    players: list[LineupPlayer]
    formation: str | None = None
    extra: dict[str, Any] = {}
