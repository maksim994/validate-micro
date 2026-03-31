import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
def sample_html() -> bytes:
    return b"""<!DOCTYPE html>
<html><head>
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Article","headline":"Hello","author":{"@type":"Person","name":"A"},
 "datePublished":"2020-01-01","image":"https://example.com/i.png"}
</script>
</head><body></body></html>
"""


@pytest.mark.asyncio
async def test_validate_post_mock_fetch(monkeypatch: pytest.MonkeyPatch, sample_html: bytes) -> None:
    async def fake_fetch(url: str):
        return "https://example.com/page", sample_html

    monkeypatch.setattr("app.main.fetch_url", fake_fetch)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/v1/validate?profile=extract", json={"url": "https://example.com/x"})
    assert r.status_code == 200
    data = r.json()
    assert data["url"] == "https://example.com/page"
    assert "json_ld" in data["extracted"]


@pytest.mark.asyncio
async def test_fetch_error_ssrf_loopback() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/v1/validate", json={"url": "http://127.0.0.1/"})
    assert r.status_code == 400
    assert r.json()["code"] == "ssrf_blocked"


@pytest.mark.asyncio
async def test_health() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_well_known_security_txt() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/.well-known/security.txt")
    assert r.status_code == 200
    assert "Contact:" in r.text


@pytest.mark.asyncio
async def test_well_known_security_txt() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/.well-known/security.txt")
    assert r.status_code == 200
    assert b"Contact:" in r.content
