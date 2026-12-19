from typing import Any

from content_agent.validators.report import ValidationCategory, ValidationIssue


def validate_completeness(data: dict[str, Any]) -> ValidationCategory:
    category = ValidationCategory()
    match = data.get("match_data") or {}

    if not match.get("id"):
        category.status = "failed"
        category.errors.append(ValidationIssue("match_data.id", "Match identity is required", "match"))
    if not (match.get("home_team") or {}).get("id") or not (match.get("away_team") or {}).get("id"):
        category.status = "failed"
        category.errors.append(ValidationIssue("match_data.teams", "Both participating team identities are required", "match"))

    if match.get("status") == "finished" and (
        match.get("score_home") is None or match.get("score_away") is None
    ):
        category.status = "failed"
        category.errors.append(ValidationIssue("match_data.score", "Final scores are required for a finished match", "match"))

    players = (data.get("player_analytics") or {}).get("players")
    if not isinstance(players, list) or not players:
        category.status = "warning"
        category.warnings.append(ValidationIssue("player_analytics.players", "No player records are available", "players"))

    events = (data.get("events") or {}).get("events")
    if not isinstance(events, list) or not events:
        category.status = "warning"
        category.warnings.append(ValidationIssue("events.events", "Match event information is unavailable", "events"))

    team_analytics = data.get("team_analytics") or {}
    if not team_analytics.get("teams"):
        category.status = "warning"
        category.warnings.append(ValidationIssue("team_analytics.teams", "Team analytics are unavailable", "teams"))

    if category.status == "warning" and not category.errors:
        category.status = "warning"
    return category
