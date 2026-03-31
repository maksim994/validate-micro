from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlparse

import httpx

from app.config import settings


class FetchError(Exception):
    """Raised when URL is invalid, blocked (SSRF), or fetch fails."""

    def __init__(self, code: str, message: str, status_code: int = 400) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def _is_private_ip(ip: ipaddress._BaseAddress) -> bool:
    if isinstance(ip, ipaddress.IPv4Address):
        return (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
        )
    if isinstance(ip, ipaddress.IPv6Address):
        return (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
        )
    return True


def _resolve_hostname(host: str) -> None:
    if settings.allow_private_hosts:
        return
    try:
        infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except socket.gaierror as e:
        raise FetchError("dns_error", f"Could not resolve host: {e}", 400) from e
    for info in infos:
        sockaddr = info[4]
        addr = sockaddr[0]
        try:
            ip = ipaddress.ip_address(addr)
        except ValueError:
            continue
        if _is_private_ip(ip):
            raise FetchError("ssrf_blocked", "URL hostname resolves to a non-public address", 400)


def validate_url_for_fetch(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise FetchError("invalid_url", "Only http and https URLs are allowed", 400)
    if not parsed.netloc:
        raise FetchError("invalid_url", "URL must include a host", 400)
    host = parsed.hostname
    if not host:
        raise FetchError("invalid_url", "URL must include a hostname", 400)
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        _resolve_hostname(host)
        return
    if not settings.allow_private_hosts and _is_private_ip(ip):
        raise FetchError("ssrf_blocked", "URL resolves to a non-public address", 400)


async def fetch_url(url: str) -> tuple[str, bytes]:
    """
    Fetch URL body. Returns (final_url_after_redirects, raw_bytes).
    """
    validate_url_for_fetch(url)
    timeout = httpx.Timeout(settings.request_timeout_s)
    limits = httpx.Limits(max_keepalive_connections=5, max_connections=10)
    try:
        async with httpx.AsyncClient(
            timeout=timeout,
            limits=limits,
            follow_redirects=True,
            max_redirects=settings.max_redirects,
            headers={"User-Agent": settings.user_agent},
        ) as client:
            async with client.stream("GET", url) as response:
                if response.status_code >= 400:
                    sc = response.status_code
                    raise FetchError(
                        "http_error",
                        f"HTTP {sc}",
                        sc if sc < 500 else 502,
                    )
                final_url = str(response.url)
                validate_url_for_fetch(final_url)
                chunks: list[bytes] = []
                total = 0
                async for chunk in response.aiter_bytes():
                    total += len(chunk)
                    if total > settings.max_body_bytes:
                        raise FetchError(
                            "body_too_large",
                            f"Response body exceeds {settings.max_body_bytes} bytes",
                            413,
                        )
                    chunks.append(chunk)
                body = b"".join(chunks)
                return final_url, body
    except FetchError:
        raise
    except httpx.RequestError as e:
        raise FetchError("fetch_failed", str(e), 502) from e
