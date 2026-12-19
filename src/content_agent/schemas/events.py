from pydantic import BaseModel, ConfigDict


class EventPlayer(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str | None = None
    id: str | None = None


class MatchEvent(BaseModel):
    model_config = ConfigDict(extra="allow")

    event_type: str
    minute: int
    minute_added: int | None = 0
    period: str | None = None
    team_id: str
    player: EventPlayer | None = None
    sub_in_player: EventPlayer | None = None
    score_home: int | None = None
    score_away: int | None = None
    is_own_goal: bool = False
    is_penalty: bool = False


class MatchEvents(BaseModel):
    model_config = ConfigDict(extra="allow")

    match_id: str
    events: list[MatchEvent]
