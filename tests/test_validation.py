from app.validation.pipeline import build_summary, run_validation


def test_article_missing_headline_schema() -> None:
    extracted = {
        "json_ld": [{"@type": "Article"}],
        "microdata": [],
        "rdfa": [],
        "opengraph": [],
    }
    issues = run_validation("full", extracted, [])
    assert any(i.code == "schema_required_missing" and i.level == "schema" for i in issues)


def test_profile_extract_skips_schema() -> None:
    extracted = {
        "json_ld": [{"@type": "Article"}],
        "microdata": [],
        "rdfa": [],
        "opengraph": [],
    }
    issues = run_validation("extract", extracted, [])
    assert not any(i.level == "schema" for i in issues)


def test_google_stricter_than_schema_for_article() -> None:
    extracted = {
        "json_ld": [
            {
                "@type": "Article",
                "headline": "H",
                "author": {"@type": "Person", "name": "A"},
            }
        ],
        "microdata": [],
        "rdfa": [],
        "opengraph": [],
    }
    issues = run_validation("full", extracted, [])
    assert any(i.level == "google" for i in issues)
    summary = build_summary(issues)
    assert summary.counts_by_severity


def test_build_summary_counts() -> None:
    from app.models import Issue

    issues = [
        Issue(code="a", severity="error", level="extract", message="m"),
        Issue(code="b", severity="warning", level="schema", message="m"),
    ]
    s = build_summary(issues)
    assert s.counts_by_severity.get("error") == 1
    assert s.counts_by_severity.get("warning") == 1
