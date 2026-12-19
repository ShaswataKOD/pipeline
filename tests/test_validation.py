import copy
import json
from pathlib import Path

import pytest

from content_agent.validators.validation_service import validate_match_data


@pytest.fixture
def consolidated_data() -> dict:
    data_dir = Path(__file__).parents[1] / "data"
    return {
        "match_data": json.loads((data_dir / "match_data.json").read_text()),
        "team_analytics": json.loads((data_dir / "team_analytics.json").read_text()),
        "player_analytics": json.loads((data_dir / "players.json").read_text()),
        "events": json.loads((data_dir / "events.json").read_text()),
    }


def test_valid_match_data_passes(consolidated_data: dict) -> None:
    report, validated = validate_match_data(consolidated_data)
    assert report.status in {"passed", "warning"}
    assert validated is consolidated_data
    assert report.checks["schema"] == "passed"


def test_missing_required_match_field_fails(consolidated_data: dict) -> None:
    data = copy.deepcopy(consolidated_data)
    data["match_data"].pop("id")
    report, validated = validate_match_data(data)
    assert report.status == "failed"
    assert validated is None
    assert report.checks["schema"] == "failed"


def test_incorrect_match_score_type_fails(consolidated_data: dict) -> None:
    data = copy.deepcopy(consolidated_data)
    data["match_data"]["score_home"] = "zero"
    report, validated = validate_match_data(data)
    assert report.status == "failed"
    assert validated is None
    assert any(issue.field == "match_data.score_home" for issue in report.errors)


def test_invalid_player_reference_fails(consolidated_data: dict) -> None:
    data = copy.deepcopy(consolidated_data)
    data["events"]["events"][0]["player"]["id"] = "p_unknown"
    report, validated = validate_match_data(data)
    assert report.status == "failed"
    assert validated is None
    assert report.checks["references"] == "failed"


def test_duplicate_player_record_fails(consolidated_data: dict) -> None:
    data = copy.deepcopy(consolidated_data)
    data["player_analytics"]["players"].append(
        copy.deepcopy(data["player_analytics"]["players"][0])
    )
    report, validated = validate_match_data(data)
    assert report.status == "failed"
    assert validated is None
    assert any("Duplicate player" in issue.message for issue in report.errors)


@pytest.mark.parametrize("field", ["score_home", "score_away"])
def test_negative_scores_fail(consolidated_data: dict, field: str) -> None:
    data = copy.deepcopy(consolidated_data)
    data["match_data"][field] = -1
    report, validated = validate_match_data(data)
    assert report.status == "failed"
    assert validated is None


def test_invalid_team_association_fails(consolidated_data: dict) -> None:
    data = copy.deepcopy(consolidated_data)
    data["player_analytics"]["players"][0]["team_id"] = "t_unknown"
    report, validated = validate_match_data(data)
    assert report.status == "failed"
    assert validated is None


def test_missing_optional_player_statistics_warns(consolidated_data: dict) -> None:
    data = copy.deepcopy(consolidated_data)
    data["player_analytics"]["players"][0].pop("goalkeeping", None)
    report, validated = validate_match_data(data)
    assert report.status in {"passed", "warning"}
    assert validated is not None


def test_legitimately_missing_event_player_reference_is_allowed(
    consolidated_data: dict,
) -> None:
    data = copy.deepcopy(consolidated_data)
    data["events"]["events"][0].pop("player")
    report, validated = validate_match_data(data)
    assert report.status in {"passed", "warning"}
    assert validated is not None


def test_unavailable_optional_events_do_not_fail(consolidated_data: dict) -> None:
    data = copy.deepcopy(consolidated_data)
    data["events"]["events"] = []
    report, validated = validate_match_data(data)
    assert validated is not None
    assert report.checks["completeness"] == "warning"
