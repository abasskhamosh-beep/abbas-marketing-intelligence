"""Tests for crawler outbound destination policy."""
import asyncio
import socket

import pytest

from app.crawler.transport import _PinnedResolver
from app.crawler.url_policy import ValidatedTarget
from app.crawler.url_policy import URLPolicyError, validate_target


def public_resolver(hostname: str, port: int) -> tuple[str, ...]:
    assert hostname == "example.com"
    assert port in {80, 443}
    return ("93.184.216.34",)


def test_accepts_public_https_target_and_normalizes_path() -> None:
    target = validate_target("https://example.com", resolver=public_resolver)

    assert target.url == "https://example.com/"
    assert target.hostname == "example.com"
    assert target.port == 443
    assert target.addresses == ("93.184.216.34",)


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "ftp://example.com/file",
        "http://user:pass@example.com/",
        "http://localhost/",
        "http://127.0.0.1/",
        "http://[::1]/",
        "http://example.com:8080/",
        "http://example.com:/",
        "http://example.com:0/",
        "https://example.com:80/",
        "https://example.com/#fragment",
        "https://example.com\\@127.0.0.1/",
        " https://example.com/",
    ],
)
def test_rejects_unsafe_url_shapes(url: str) -> None:
    with pytest.raises(URLPolicyError):
        validate_target(url, resolver=public_resolver)


@pytest.mark.parametrize(
    "answers",
    [
        ("10.0.0.8",),
        ("172.16.1.5",),
        ("192.168.1.2",),
        ("127.0.0.1",),
        ("169.254.169.254",),
        ("::1",),
        ("fc00::1",),
        ("fe80::1",),
        ("8.8.8.8", "127.0.0.1"),
        ("224.0.0.1",),
        ("ff02::1",),
        ("::ffff:127.0.0.1",),
        ("::ffff:8.8.8.8",),
        ("64:ff9b::a9fe:a9fe",),
        ("64:ff9b:1::a9fe:a9fe",),
        ("2002:a9fe:a9fe::1",),
        ("2001:0000:4136:e378:8000:63bf:3fff:fdd2",),
    ],
)
def test_rejects_non_public_or_transition_dns_answers(answers: tuple[str, ...]) -> None:
    def resolver(_: str, __: int) -> tuple[str, ...]:
        return answers

    with pytest.raises(URLPolicyError):
        validate_target("https://example.com/", resolver=resolver)


def test_rejects_empty_dns_answers() -> None:
    with pytest.raises(URLPolicyError, match="no address records"):
        validate_target("https://example.com/", resolver=lambda *_: ())


def test_rejects_invalid_dns_answer() -> None:
    with pytest.raises(URLPolicyError, match="invalid IP"):
        validate_target("https://example.com/", resolver=lambda *_: ("not-an-ip",))


def test_redirect_target_must_be_validated_independently() -> None:
    # The policy API intentionally accepts each URL independently; callers must
    # invoke it again for every Location header rather than trusting the first host.
    with pytest.raises(URLPolicyError):
        validate_target("http://169.254.169.254/latest/meta-data/")


def test_pinned_resolver_returns_only_approved_addresses() -> None:
    target = ValidatedTarget(
        url="https://example.com/",
        hostname="example.com",
        port=443,
        addresses=("93.184.216.34", "2606:2800:220:1:248:1893:25c8:1946"),
    )
    resolver = _PinnedResolver(target)

    results = asyncio.run(resolver.resolve("example.com", 443, socket.AF_UNSPEC))

    assert {item["host"] for item in results} == set(target.addresses)
    assert all(item["port"] == 443 for item in results)


def test_pinned_resolver_filters_requested_address_family() -> None:
    target = ValidatedTarget(
        url="https://example.com/",
        hostname="example.com",
        port=443,
        addresses=("93.184.216.34", "2606:2800:220:1:248:1893:25c8:1946"),
    )
    resolver = _PinnedResolver(target)

    results = asyncio.run(resolver.resolve("example.com", 443, socket.AF_INET))

    assert [item["host"] for item in results] == ["93.184.216.34"]


def test_pinned_resolver_rejects_unexpected_host_or_port() -> None:
    target = ValidatedTarget(
        url="https://example.com/",
        hostname="example.com",
        port=443,
        addresses=("93.184.216.34",),
    )
    resolver = _PinnedResolver(target)

    with pytest.raises(OSError, match="unexpected destination"):
        asyncio.run(resolver.resolve("attacker.example", 443, socket.AF_UNSPEC))
    with pytest.raises(OSError, match="unexpected destination"):
        asyncio.run(resolver.resolve("example.com", 80, socket.AF_UNSPEC))
