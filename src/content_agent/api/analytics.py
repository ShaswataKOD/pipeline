from typing import Any


def preprocess_analytics_data(data: dict[str, Any]) -> dict[str, Any]:
    """Remove unneeded analytics fields and retain Barcelona player data."""
    match_data = data.get("match", {})
    team_analytics = data.get("team_analytics", {})
    events_data = data.get("events", [])
    player_data = data.get("player_analytics", [])

    if team_analytics:
        for team in team_analytics.get("teams", []):
            team.pop("possession_value", None)

    if events_data:
        for event in events_data.get("events", []):
            for player_key in ("player", "sub_in_player"):
                player = event.get(player_key, {})
                player.pop("position_id", None)
                player.pop("image_url", None)
                player.pop("id", None)

    target_team_id = "t_32jSEF"
    players = player_data.get("players", [])
    players[:] = [
        player for player in players if player.get("team_id") == target_team_id
    ]

    for player in players:
        player.pop("possession_value", None)

        passing = player.get("passing", {})
        passing.pop("progressive_pass_distance", None)

        carrying = player.get("carrying", {})
        carrying.pop("carry_distance", None)
        carrying.pop("progressive_carry_distance", None)
        carrying.pop("miscontrols", None)
        carrying.pop("carries_into_box", None)

        creation = player.get("creation", {})
        creation.pop("second_assists", None)
        creation.pop("sca", None)
        creation.pop("gca", None)
        creation.pop("sca_breakdown", None)
        creation.pop("xag", None)
        creation.pop("xg_chain", None)
        creation.pop("xg_buildup", None)

        if player.get("goalkeeping") is None:
            player.pop("goalkeeping", None)

    return {
        "match_data": match_data,
        "team_analytics": team_analytics,
        "player_analytics": player_data,
        "events": events_data,
    }
