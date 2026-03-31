from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


Severity = Literal["error", "warning", "info"]
IssueLevel = Literal["extract", "schema", "google"]
Profile = Literal["full", "extract", "schema", "google"]


class Issue(BaseModel):
    code: str
    severity: Severity
    level: IssueLevel
    path: Optional[str] = None
    message: str


class ValidateRequest(BaseModel):
    url: str = Field(..., description="Absolute HTTP(S) URL of the page to analyze")


class Summary(BaseModel):
    counts_by_severity: dict[str, int] = Field(default_factory=dict)


class ValidateResponse(BaseModel):
    url: str
    fetched_at: datetime
    extracted: dict[str, Any]
    issues: list[Issue]
    summary: Summary
