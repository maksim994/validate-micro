from __future__ import annotations

import json
import re
from typing import Any

import extruct

from app.models import Issue


_LD_JSON_SCRIPT = re.compile(
    r"<script[^>]*type\s*=\s*[\"']application/ld\+json[\"'][^>]*>(.*?)</script>",
    re.DOTALL | re.IGNORECASE,
)


def collect_json_ld_parse_issues(html: str) -> list[Issue]:
    """Report invalid JSON inside application/ld+json script blocks."""
    issues: list[Issue] = []
    for i, m in enumerate(_LD_JSON_SCRIPT.finditer(html)):
        raw = m.group(1).strip()
        if not raw:
            issues.append(
                Issue(
                    code="json_ld_empty",
                    severity="warning",
                    level="extract",
                    path=f"/html/script[ld+json][{i}]",
                    message="Empty application/ld+json script block",
                )
            )
            continue
        try:
            json.loads(raw)
        except json.JSONDecodeError as e:
            issues.append(
                Issue(
                    code="json_ld_invalid",
                    severity="error",
                    level="extract",
                    path=f"/html/script[ld+json][{i}]",
                    message=f"Invalid JSON in application/ld+json: {e.msg} at position {e.pos}",
                )
            )
    return issues


def run_extruct(html: str, base_url: str) -> dict[str, Any]:
    raw = extruct.extract(html, base_url=base_url, uniform=True)
    return {
        "json_ld": raw.get("json-ld") or [],
        "microdata": raw.get("microdata") or [],
        "rdfa": raw.get("rdfa") or [],
        "opengraph": raw.get("opengraph") or [],
    }


def extract_page(html: str, base_url: str) -> tuple[dict[str, Any], list[Issue]]:
    """
    Extract structured data and merge with parse-level issues.
    """
    issues = collect_json_ld_parse_issues(html)
    extracted = run_extruct(html, base_url=base_url)
    return extracted, issues
