from __future__ import annotations

from typing import Any


def normalize_schema_type(value: Any) -> list[str]:
    """Normalize @type to short names (e.g. https://schema.org/Article -> Article)."""
    if value is None:
        return []
    if isinstance(value, list):
        out: list[str] = []
        for v in value:
            out.extend(normalize_schema_type(v))
        return out
    if not isinstance(value, str):
        return [str(value)]
    s = value.strip()
    for prefix in ("https://schema.org/", "http://schema.org/"):
        if s.startswith(prefix):
            s = s[len(prefix) :]
            break
    return [s.split("/")[-1]]


def has_key(obj: dict[str, Any], key: str) -> bool:
    """True if key exists and value is non-empty (non-empty string/list/dict)."""
    if key not in obj:
        return False
    v = obj[key]
    if v is None:
        return False
    if isinstance(v, str) and not v.strip():
        return False
    if isinstance(v, (list, dict)) and len(v) == 0:
        return False
    return True
