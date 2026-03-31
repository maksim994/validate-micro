from __future__ import annotations

from typing import Any

from app.models import Issue, Profile, Summary
from app.validation.google_rules import apply_google_rules
from app.validation.schema_rules import apply_schema_rules


def run_validation(
    profile: Profile,
    extracted: dict[str, Any],
    extract_issues: list[Issue],
) -> list[Issue]:
    issues: list[Issue] = list(extract_issues)
    if profile in ("full", "schema"):
        issues.extend(apply_schema_rules(extracted))
    if profile in ("full", "google"):
        issues.extend(apply_google_rules(extracted))
    return issues


def build_summary(issues: list[Issue]) -> Summary:
    counts: dict[str, int] = {}
    for i in issues:
        counts[i.severity] = counts.get(i.severity, 0) + 1
    return Summary(counts_by_severity=counts)
