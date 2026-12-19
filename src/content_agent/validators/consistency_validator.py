from typing import Any

from content_agent.validators.report import ValidationCategory, ValidationIssue


def validate_consistency(data: dict[str, Any]) -> ValidationCategory:
    category = ValidationCategory()
    match = data.get("match_data") or {}
    match_id = match.get("id")

    dataset_match_ids = {
        "team_analytics": (data.get("team_analytics") or {}).get("match_id"),
        "player_analytics": (data.get("player_analytics") or {}).get("match_id"),
        "events": (data.get("events") or {}).get("match_id"),
    }
    for dataset, dataset_match_id in dataset_match_ids.items():
        if match_id and dataset_match_id and dataset_match_id != match_id:
            category.status = "failed"
            category.errors.append(ValidationIssue(f"{dataset}.match_id", f"Dataset match ID {dataset_match_id} differs from {match_id}", dataset_match_id))

    home_team = (match.get("home_team") or {}).get("id")
    away_team = (match.get("away_team") or {}).get("id")
    participant_ids = {team_id for team_id in (home_team, away_team) if team_id}

    for row in (data.get("team_analytics") or {}).get("teams", []):
        team_id = (row.get("team") or {}).get("id")
        if team_id and participant_ids and team_id not in participant_ids:
            category.status = "failed"
            category.errors.append(ValidationIssue("team_analytics.teams.team.id", f"Team analytics reference non-participant team {team_id}", team_id))

    for row in (data.get("player_analytics") or {}).get("players", []):
        team_id = row.get("team_id")
        if team_id and participant_ids and team_id not in participant_ids:
            category.status = "failed"
            category.errors.append(ValidationIssue("player_analytics.players.team_id", f"Player references non-participant team {team_id}", row.get("player", {}).get("id")))

    events = (data.get("events") or {}).get("events", [])
    goal_events = [event for event in events if event.get("event_type") == "goal"]
    if goal_events:
        final_scoring_event = goal_events[-1]
        event_scores_available = final_scoring_event.get("score_home") is not None and final_scoring_event.get("score_away") is not None
        if event_scores_available:
            reported_home = match.get("score_home")
            reported_away = match.get("score_away")
            event_home = final_scoring_event["score_home"]
            event_away = final_scoring_event["score_away"]
            if reported_home is not None and reported_home == event_home and reported_away is not None and reported_away == event_away:
                return category
            if reported_home is not None and reported_away is not None:
                category.status = "warning"
                category.warnings.append(
                    ValidationIssue(
                        "match_data.score",
                        "Final score could not be matched reliably to goal events",
                        "match",
                    )
                )
        else:
            category.status = "warning"
            category.warnings.append(
                ValidationIssue(
                    "events.events",
                    "Goal event score fields are unavailable",
                    "events",
                )
            )

    return category
