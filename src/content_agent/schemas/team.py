from pydantic import BaseModel, ConfigDict


class TeamIdentity(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    name: str


class TeamAnalyticsRecord(BaseModel):
    model_config = ConfigDict(extra="allow")

    team: TeamIdentity
    actions: int | None = None
    passing: dict[str, object] | None = None
    carrying: dict[str, object] | None = None
    creation: dict[str, object] | None = None
    defending: dict[str, object] | None = None
    territory: dict[str, object] | None = None
    tempo: dict[str, object] | None = None


class TeamAnalytics(BaseModel):
    model_config = ConfigDict(extra="allow")

    match_id: str
    teams: list[TeamAnalyticsRecord]
