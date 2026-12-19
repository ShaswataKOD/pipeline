from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ValidationIssue:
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
class ValidationCategory:
    status: str = "passed"
    errors: list[ValidationIssue] = field(default_factory=list)
    warnings: list[ValidationIssue] = field(default_factory=list)


@dataclass
class ValidationReport:
    match_id: str | None
    status: str
    checks: dict[str, str]
    errors: list[ValidationIssue]
    warnings: list[ValidationIssue]

    def to_dict(self) -> dict[str, Any]:
        return {
            "match_id": self.match_id,
            "validation_status": self.status,
            "checks": self.checks,
            "errors": [issue.to_dict() for issue in self.errors],
            "warnings": [issue.to_dict() for issue in self.warnings],
        }
