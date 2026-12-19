from typing import Any

from content_agent.validators.report import ValidationCategory, ValidationIssue


def _negative_numbers(value: Any, field: str, category: ValidationCategory) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            _negative_numbers(child, f"{field}.{key}", category)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _negative_numbers(child, f"{field}.{index}", category)
    elif isinstance(value, (int, float)) and not isinstance(value, bool) and value < 0:
        category.status = "failed"
        category.errors.append(ValidationIssue(field, f"Negative value is not allowed: {value}", field))


def validate_business_rules(data: dict[str, Any]) -> ValidationCategory:
    category = ValidationCategory()
    match = data.get("match_data") or {}
    home = match.get("home_team") or {}
    away = match.get("away_team") or {}

    if home.get("id") and away.get("id") and home["id"] == away["id"]:
        category.status = "failed"
        category.errors.append(ValidationIssue("match_data.home_team.id", "Home and away team IDs must be different", home["id"]))

    for score_field in ("score_home", "score_away"):
        score = match.get(score_field)
        if isinstance(score, (int, float)) and score < 0:
            category.status = "failed"
            category.errors.append(ValidationIssue(f"match_data.{score_field}", f"Negative score is not allowed: {score}", score_field))

    players = (data.get("player_analytics") or {}).get("players", [])
    for index, row in enumerate(players):
        player = row.get("player") or {}
        player_id = player.get("id")
        if not isinstance(player_id, str) or not player_id.strip():
            category.status = "failed"
            category.errors.append(ValidationIssue("player_analytics.players.player.id", f"Player record {index} has an invalid identifier", str(index)))

        minutes = row.get("minutes_played")
        if (
            isinstance(minutes, (int, float))
            and not isinstance(minutes, bool)
            and (minutes < 0 or minutes > 150)
        ):
            category.status = "failed"
            category.errors.append(ValidationIssue("player_analytics.players.minutes_played", f"Player minutes outside reasonable bounds: {minutes}", player_id))

    events = (data.get("events") or {}).get("events", [])
    for index, event in enumerate(events):
        minute = event.get("minute")
        added = event.get("minute_added")
        if isinstance(minute, (int, float)) and minute < 0:
            category.status = "failed"
            category.errors.append(ValidationIssue("events.events.minute", f"Negative event minute: {minute}", str(index)))
        if isinstance(added, (int, float)) and added < 0:
            category.status = "failed"
            category.errors.append(ValidationIssue("events.events.minute_added", f"Negative added minute: {added}", str(index)))
        if isinstance(minute, (int, float)) and minute > 150:
            category.status = "failed"
            category.errors.append(ValidationIssue("events.events.minute", f"Event minute outside reasonable bounds: {minute}", str(index)))

    _negative_numbers(data.get("player_analytics") or {}, "player_analytics", category)
    _negative_numbers(data.get("team_analytics") or {}, "team_analytics", category)
    return category
