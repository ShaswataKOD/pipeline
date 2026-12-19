from typing import Any

from content_agent.validators.business_validator import validate_business_rules
from content_agent.validators.completeness_validator import validate_completeness
from content_agent.validators.consistency_validator import validate_consistency
from content_agent.validators.reference_validator import validate_references
from content_agent.validators.report import ValidationIssue, ValidationReport
from content_agent.validators.schema_validator import validate_consolidated_data_schema


def validate_match_data(
    data: dict[str, Any],
) -> tuple[ValidationReport, dict[str, Any] | None]:
    """Run all deterministic validators and return a report plus usable data."""
    categories: dict[str, tuple[str, list[ValidationIssue], list[ValidationIssue]]] = {}

    schema = validate_consolidated_data_schema(data)
    categories["schema"] = (
        schema.status,
        [ValidationIssue(issue.field, issue.message, issue.record) for issue in schema.errors],
        [ValidationIssue(issue.field, issue.message, issue.record) for issue in schema.warnings],
    )

    reference = validate_references(data)
    business = validate_business_rules(data)
    completeness = validate_completeness(data)
    consistency = validate_consistency(data)

    for name, category in (
        ("references", reference),
        ("business_rules", business),
        ("completeness", completeness),
        ("consistency", consistency),
    ):
        categories[name] = (category.status, category.errors, category.warnings)

    all_errors = [issue for _, errors, _ in categories.values() for issue in errors]
    all_warnings = [issue for _, _, warnings in categories.values() for issue in warnings]

    status = "failed" if all_errors else ("warning" if all_warnings else "passed")
    checks = {name: status for name, (status, _, _) in categories.items()}
    match = data.get("match_data") or {}

    report = ValidationReport(
        match_id=match.get("id"),
        status=status,
        checks=checks,
        errors=all_errors,
        warnings=all_warnings,
    )
    return report, None if status == "failed" else data
