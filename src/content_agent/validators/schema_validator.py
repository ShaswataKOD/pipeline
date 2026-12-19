from dataclasses import dataclass, field
from typing import Any

from pydantic import ValidationError

from content_agent.schemas.events import MatchEvents
from content_agent.schemas.match import MatchData
from content_agent.schemas.player import PlayerAnalytics
from content_agent.schemas.team import TeamAnalytics


@dataclass(frozen=True)
class SchemaValidationIssue:
    field: str
    message: str
    record: str | None = None

    def to_dict(self) -> dict[str, str | None]:
        return {
            "field": self.field,
            "message": self.message,
            "record": self.record,
        }


@dataclass
class SchemaValidationReport:
    status: str = "passed"
    errors: list[SchemaValidationIssue] = field(default_factory=list)
    warnings: list[SchemaValidationIssue] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "errors": [issue.to_dict() for issue in self.errors],
            "warnings": [issue.to_dict() for issue in self.warnings],
        }


def _field_name(location: tuple[Any, ...]) -> str:
    if not location:
        return "root"
    return ".".join(str(part) for part in location)


def _validate_model(
    model: type[MatchData | TeamAnalytics | PlayerAnalytics | MatchEvents],
    data: Any,
    dataset_name: str,
    report: SchemaValidationReport,
) -> None:
    if data is None:
        report.errors.append(
            SchemaValidationIssue(
                field=dataset_name,
                message=f"Required consolidated dataset '{dataset_name}' is missing.",
                record=dataset_name,
            )
        )
        report.status = "failed"
        return

    try:
        model.model_validate(data)
    except ValidationError as error:
        report.status = "failed"
        for issue in error.errors():
            report.errors.append(
                SchemaValidationIssue(
                    field=f"{dataset_name}.{_field_name(issue['loc'])}",
                    message=issue["msg"],
                    record=dataset_name,
                )
            )
    except (TypeError, AttributeError) as error:
        report.status = "failed"
        report.errors.append(
            SchemaValidationIssue(
                field=dataset_name,
                message=f"Could not validate dataset: {error}",
                record=dataset_name,
            )
        )


def validate_consolidated_data_schema(
    consolidated_data: dict[str, Any],
) -> SchemaValidationReport:
    """Validate the structure and types of consolidated match datasets."""
    report = SchemaValidationReport()

    if not isinstance(consolidated_data, dict):
        report.status = "failed"
        report.errors.append(
            SchemaValidationIssue(
                field="root",
                message="Consolidated match data must be a JSON object.",
            )
        )
        return report

    _validate_model(
        MatchData,
        consolidated_data.get("match_data"),
        "match_data",
        report,
    )
    _validate_model(
        TeamAnalytics,
        consolidated_data.get("team_analytics"),
        "team_analytics",
        report,
    )
    _validate_model(
        PlayerAnalytics,
        consolidated_data.get("player_analytics"),
        "player_analytics",
        report,
    )
    _validate_model(
        MatchEvents,
        consolidated_data.get("events"),
        "events",
        report,
    )

    return report
