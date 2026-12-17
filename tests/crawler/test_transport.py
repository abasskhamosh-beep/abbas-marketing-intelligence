"""Bounded HTTP transport safety behavior."""
import asyncio

import pytest

from app.crawler.transport import CrawlerFetchError, fetch_url
from app.crawler.url_policy import URLPolicyError


def test_fetch_rejects_private_dns_before_creating_a_http_session(monkeypatch):
    def unexpected_session(*args, **kwargs):
        raise AssertionError("HTTP session must not be created for a private DNS answer.")

    monkeypatch.setattr("app.crawler.transport.aiohttp.ClientSession", unexpected_session)

    with pytest.raises(URLPolicyError, match="non-public IPs are blocked"):
        asyncio.run(
            fetch_url(
                "https://example.com/",
                resolver=lambda *_: ("127.0.0.1",),
            )
        )


def test_allowed_origin_is_checked_before_dns_or_network_access():
    def unexpected_resolver(*args, **kwargs):
        raise AssertionError("DNS must not run for a cross-origin target.")

    with pytest.raises(CrawlerFetchError, match="outside the registered project origin"):
        asyncio.run(
            fetch_url(
                "https://attacker.example/",
                allowed_origin="https://example.com/",
                resolver=unexpected_resolver,
            )
        )


def test_allowed_origin_normalizes_default_port_and_hostname_case():
    def unexpected_resolver(*args, **kwargs):
        raise AssertionError("This test must stop at the configured DNS stub.")

    with pytest.raises(AssertionError, match="DNS stub"):
        asyncio.run(
            fetch_url(
                "https://EXAMPLE.com/path",
                allowed_origin="https://example.com:443/",
                resolver=unexpected_resolver,
            )
        )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"max_bytes": 0},
        {"max_bytes": 2 * 1024 * 1024 + 1},
        {"max_redirects": -1},
        {"max_redirects": 6},
        {"total_timeout": 10.1},
        {"connect_timeout": 3.1},
    ],
)
def test_fetch_rejects_unbounded_limits_before_network_access(kwargs):
    with pytest.raises(ValueError):
        asyncio.run(fetch_url("https://example.com/", **kwargs))
