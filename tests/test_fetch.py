import pytest

from app.fetch import FetchError, validate_url_for_fetch


def test_rejects_non_http_scheme() -> None:
    with pytest.raises(FetchError) as e:
        validate_url_for_fetch("ftp://example.com/")
    assert e.value.code == "invalid_url"


def test_blocks_loopback_ipv4() -> None:
    with pytest.raises(FetchError) as e:
        validate_url_for_fetch("http://127.0.0.1/")
    assert e.value.code == "ssrf_blocked"


def test_allows_public_https() -> None:
    validate_url_for_fetch("https://example.com/path?q=1")


def test_blocks_private_ipv4() -> None:
    with pytest.raises(FetchError) as e:
        validate_url_for_fetch("http://192.168.1.1/")
    assert e.value.code == "ssrf_blocked"
