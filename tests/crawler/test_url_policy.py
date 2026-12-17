"""Tests for crawler outbound destination policy."""
import pytest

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
    ],
)
def test_rejects_private_or_mixed_dns_answers(answers: tuple[str, ...]) -> None:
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
