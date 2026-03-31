from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.extract import extract_page
from app.fetch import FetchError, fetch_url
from app.models import Profile, ValidateRequest, ValidateResponse
from app.validation.pipeline import build_summary, run_validation

app = FastAPI(
    title="validate-micro",
    description=(
        "Fetch a page by URL, extract JSON-LD, Microdata, RDFa, Open Graph, "
        "and report parse, Schema.org, and Google Rich Results–style issues."
    ),
    version="0.1.0",
)

_WELL_KNOWN_DIR = Path(__file__).resolve().parent.parent / "static" / "well_known"
if _WELL_KNOWN_DIR.is_dir():
    app.mount(
        "/.well-known",
        StaticFiles(directory=str(_WELL_KNOWN_DIR)),
        name="well-known",
    )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


async def _validate_impl(url: str, profile: Profile) -> ValidateResponse:
    final_url, body = await fetch_url(url)
    text = body.decode("utf-8", errors="replace")
    extracted, extract_issues = extract_page(text, base_url=final_url)
    issues = run_validation(profile, extracted, extract_issues)
    summary = build_summary(issues)
    return ValidateResponse(
        url=final_url,
        fetched_at=datetime.now(timezone.utc),
        extracted=extracted,
        issues=issues,
        summary=summary,
    )


@app.post("/v1/validate", response_model=ValidateResponse)
async def validate_post(
    body: ValidateRequest,
    profile: Annotated[Profile, Query(description="Validation profile")] = "full",
) -> ValidateResponse:
    return await _validate_impl(body.url, profile)


@app.get("/v1/validate", response_model=ValidateResponse)
async def validate_get(
    url: Annotated[str, Query(description="Page URL to fetch and analyze")],
    profile: Annotated[Profile, Query(description="Validation profile")] = "full",
) -> ValidateResponse:
    return await _validate_impl(url, profile)


@app.exception_handler(FetchError)
async def fetch_error_handler(_request, exc: FetchError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message},
    )
