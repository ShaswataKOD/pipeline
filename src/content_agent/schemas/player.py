from pydantic import BaseModel, ConfigDict


class PlayerIdentity(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    name: str
    shirt_number: int | None = None


class PassingStats(BaseModel):
    model_config = ConfigDict(extra="allow")

    passes: int | None = None
    pass_accuracy: float | None = None
    progressive_passes: int | None = None
    passes_into_box: int | None = None
    key_passes: int | None = None
    assists: int | None = None
    through_balls: int | None = None
    crosses: int | None = None
    switches: int | None = None


class CarryingStats(BaseModel):
    model_config = ConfigDict(extra="allow")

    carries: int | None = None
    progressive_carries: int | None = None
    carries_into_final_third: int | None = None
    take_ons: int | None = None
    take_ons_won: int | None = None
    dispossessed: int | None = None


class CreationStats(BaseModel):
    model_config = ConfigDict(extra="allow")

    chances_created: int | None = None


class DefendingStats(BaseModel):
    model_config = ConfigDict(extra="allow")

    tackles: int | None = None
    interceptions: int | None = None
    blocks: int | None = None
    clearances: int | None = None
    duels_won: int | None = None
    aerials: int | None = None
    aerials_won: int | None = None


class PlayerRecord(BaseModel):
    model_config = ConfigDict(extra="allow")

    player: PlayerIdentity
    team_id: str
    minutes_played: int | None = None
    actions: int | None = None
    passing: PassingStats | None = None
    carrying: CarryingStats | None = None
    creation: CreationStats | None = None
    defending: DefendingStats | None = None
    goalkeeping: dict[str, object] | None = None


class PlayerAnalytics(BaseModel):
    model_config = ConfigDict(extra="allow")

    match_id: str
    sorted_by: str | None = None
    players: list[PlayerRecord]
