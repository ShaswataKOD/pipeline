from collections import Counter
from typing import Any

from content_agent.validators.report import ValidationCategory, ValidationIssue


def validate_references(data: dict[str, Any]) -> ValidationCategory:
    category = ValidationCategory()
    match = data.get("match_data") or {}
    participants = {team["id"] for team in (match.get("home_team"), match.get("away_team")) if isinstance(team, dict) and team.get("id")}

    teams = (data.get("team_analytics") or {}).get("teams", [])
    players = (data.get("player_analytics") or {}).get("players", [])
    events = (data.get("events") or {}).get("events", [])

    player_ids = [row.get("player", {}).get("id") for row in players if isinstance(row, dict)]
    duplicate_players = [item for item, count in Counter(player_id for player_id in player_ids if player_id).items() if count > 1]
    for player_id in duplicate_players:
        category.status = "failed"
        category.errors.append(ValidationIssue("player_analytics.players", f"Duplicate player identifier: {player_id}", player_id))

    event_ids = [row.get("id") for row in events if isinstance(row, dict) and row.get("id")]
    for event_id, count in Counter(event_ids).items():
        if count > 1:
            category.status = "failed"
            category.errors.append(ValidationIssue("events.events", f"Duplicate event identifier: {event_id}", event_id))

    known_player_ids = {player_id for player_id in player_ids if player_id}
    for row in players:
        player = row.get("player") or {}
        player_id = player.get("id")
        team_id = row.get("team_id")
        if player_id and team_id not in participants:
            category.status = "failed"
            category.errors.append(ValidationIssue("player_analytics.players.team_id", f"Player {player_id} references invalid team {team_id}", player_id))

    for team_row in teams:
        team = team_row.get("team") or {}
        team_id = team.get("id")
        if team_id and team_id not in participants:
            category.status = "failed"
            category.errors.append(ValidationIssue("team_analytics.teams.team.id", f"Team analytics reference invalid team {team_id}", team_id))

    for index, event in enumerate(events):
        team_id = event.get("team_id")
        if team_id and team_id not in participants:
            category.status = "failed"
            category.errors.append(ValidationIssue("events.events.team_id", f"Event {index} references invalid team {team_id}", str(index)))

        player = event.get("player") or {}
        player_id = player.get("id")
        if player_id and player_id not in known_player_ids:
            category.status = "failed"
            category.errors.append(ValidationIssue("events.events.player.id", f"Event {index} references unknown player {player_id}", player_id))

    return category
