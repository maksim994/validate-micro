from app.extract import collect_json_ld_parse_issues, extract_page


def test_invalid_json_ld_script_emits_issue() -> None:
    html = """
    <html><head>
    <script type="application/ld+json">{not valid json</script>
    </head></html>
    """
    issues = collect_json_ld_parse_issues(html)
    assert any(i.code == "json_ld_invalid" for i in issues)


def test_extract_page_runs_extruct() -> None:
    html = """<!DOCTYPE html>
    <html><head>
    <script type="application/ld+json">
    {"@context":"https://schema.org","@type":"WebPage","name":"Test"}
    </script>
    </head><body></body></html>
    """
    extracted, issues = extract_page(html, "https://example.com/")
    assert extracted.get("json_ld")
    assert isinstance(issues, list)
