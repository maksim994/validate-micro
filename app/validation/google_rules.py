from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.models import Issue
from app.validation.normalize import iter_all_things
from app.validation.types_util import has_key, normalize_schema_type

_RULES: list[dict[str, Any]] | None = None


def _rules_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "rules" / "google"


def load_google_rules() -> list[dict[str, Any]]:
    global _RULES
    if _RULES is not None:
        return _RULES
    out: list[dict[str, Any]] = []
    d = _rules_dir()
    if not d.is_dir():
        _RULES = []
        return _RULES
    for path in sorted(d.glob("*.json")):
        with open(path, encoding="utf-8") as f:
            out.append(json.load(f))
    _RULES = out
    return _RULES


def apply_google_rules(extracted: dict[str, Any]) -> list[Issue]:
    issues: list[Issue] = []
    rules_list = load_google_rules()
    for rule in rules_list:
        types = {t for t in rule.get("types", [])}
        required = list(rule.get("required", []))
        recommended = list(rule.get("recommended", []))
        for _source, item, base in iter_all_things(extracted):
            item_types = set(normalize_schema_type(item.get("@type")))
            if not item_types & types:
                continue
            for field in required:
                if not has_key(item, field):
                    issues.append(
                        Issue(
                            code="google_required_missing",
                            severity="error",
                            level="google",
                            path=f"{base}/{field}",
                            message=f"Google Rich Results: required property {field!r} missing for {(item_types & types)!r}",
                        )
                    )
            for field in recommended:
                if not has_key(item, field):
                    issues.append(
                        Issue(
                            code="google_recommended_missing",
                            severity="warning",
                            level="google",
                            path=f"{base}/{field}",
                            message=f"Google Rich Results: recommended property {field!r} missing for {(item_types & types)!r}",
                        )
                    )
    return issues
