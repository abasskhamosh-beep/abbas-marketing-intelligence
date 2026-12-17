"""Bounded HTTP transport for the future isolated SEO crawler.

This transport pins each hostname to the exact IPs approved by url_policy.py.
This is a library primitive only: callers must run it in a separately isolated
worker with independent outbound network restrictions before enabling crawling.
"""
from __future__ import annotations

import asyncio
import ipaddress
import socket
from dataclasses import dataclass
from typing import Any
from urllib.parse import urljoin, urlsplit

import aiohttp

from app.crawler.url_policy import Resolver, ValidatedTarget, validate_target


class CrawlerFetchError(RuntimeError):
    """Raised when a bounded crawler fetch cannot safely complete."""


@dataclass(frozen=True)
class FetchResult:
    requested_url: str
    final_url: str
    status: int
    content_type: str
    body: bytes
    redirects: tuple[str, ...]


class _PinnedResolver(aiohttp.abc.AbstractResolver):
    """Resolve only to the exact public addresses approved for one request hop."""

    def __init__(self, target: ValidatedTarget) -> None:
        self._hostname = target.hostname
        self._port = target.port
        self._addresses = target.addresses

    async def resolve(
        self,
        host: str,
        port: int = 0,
        family: int = socket.AF_INET,
    ) -> list[dict[str, Any]]:
        if host.lower() != self._hostname.lower() or port != self._port:
            raise OSError("Pinned resolver received an unexpected destination.")

        results: list[dict[str, Any]] = []
        for address in self._addresses:
            parsed = ipaddress.ip_address(address)
            address_family = socket.AF_INET6 if parsed.version == 6 else socket.AF_INET
            if family not in (socket.AF_UNSPEC, address_family):
                continue
            results.append(
                {
                    "hostname": self._hostname,
                    "host": address,
                    "port": self._port,
                    "family": address_family,
                    "proto": socket.IPPROTO_TCP,
                    "flags": socket.AI_NUMERICHOST,
                }
            )
        if not results:
            raise OSError("No approved address matches the requested address family.")
        return results

    async def close(self) -> None:
        return None


def _make_connector(target: ValidatedTarget) -> aiohttp.TCPConnector:
    return aiohttp.TCPConnector(
        resolver=_PinnedResolver(target),
        use_dns_cache=False,
        force_close=True,
        limit=1,
        limit_per_host=1,
        ssl=True,
    )


def _origin_key(url: str) -> tuple[str, str, int]:
    """Return a normalized HTTP(S) origin, rejecting ambiguous authorities."""
    try:
        parsed = urlsplit(url)
        scheme = parsed.scheme.lower()
        raw_host = parsed.hostname
        if (
            scheme not in {"http", "https"}
            or not parsed.netloc
            or raw_host is None
            or parsed.username is not None
            or parsed.password is not None
            or parsed.fragment
        ):
            raise ValueError
        host = raw_host.encode("idna").decode("ascii").lower()
        port = parsed.port or (443 if scheme == "https" else 80)
    except (UnicodeError, ValueError) as exc:
        raise CrawlerFetchError("A valid HTTP(S) origin is required.") from exc
    return scheme, host, port


async def fetch_url(
    url: str,
    *,
    max_bytes: int = 2 * 1024 * 1024,
    max_redirects: int = 5,
    total_timeout: float = 10.0,
    connect_timeout: float = 3.0,
    resolver: Resolver | None = None,
    allowed_origin: str | None = None,
) -> FetchResult:
    """Fetch bounded HTML, optionally constraining every hop to one project origin.

    Compression is rejected rather than transparently decompressed. Every redirect
    gets a fresh validation, resolver and connector; automatic redirects and
    environment proxy inheritance are off. When allowed_origin is set, every
    requested hop is checked against it before DNS resolution or network access.
    """
    if max_bytes < 1 or max_bytes > 2 * 1024 * 1024:
        raise ValueError("max_bytes must be between 1 byte and 2 MiB.")
    if max_redirects < 0 or max_redirects > 5:
        raise ValueError("max_redirects must be between 0 and 5.")
    if total_timeout <= 0 or total_timeout > 10.0:
        raise ValueError("total_timeout must be between 0 and 10 seconds.")
    if connect_timeout <= 0 or connect_timeout > 3.0:
        raise ValueError("connect_timeout must be between 0 and 3 seconds.")

    permitted_origin = _origin_key(allowed_origin) if allowed_origin is not None else None
    current_url = url
    requested_url = url
    seen: set[str] = set()
    redirects: list[str] = []
    timeout = aiohttp.ClientTimeout(
        total=total_timeout,
        connect=connect_timeout,
        sock_connect=connect_timeout,
        sock_read=total_timeout,
    )

    for hop in range(max_redirects + 1):
        # Enforce project scope before DNS resolution, including on redirects.
        if permitted_origin is not None and _origin_key(current_url) != permitted_origin:
            raise CrawlerFetchError("The target or redirect is outside the registered project origin.")

        # System DNS resolution is synchronous; do not block the worker event loop.
        if resolver is None:
            target = await asyncio.to_thread(validate_target, current_url)
        else:
            target = await asyncio.to_thread(
                validate_target, current_url, resolver=resolver
            )
        if target.url in seen:
            raise CrawlerFetchError("Redirect loop detected.")
        seen.add(target.url)

        connector = _make_connector(target)
        try:
            async with aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                trust_env=False,
                auto_decompress=False,
                cookie_jar=aiohttp.DummyCookieJar(),
                headers={
                    "User-Agent": "AbbasMarketingIntelligenceCrawler/0.1 (+https://abbas-wordpress.ir)",
                    "Accept-Encoding": "identity",
                },
            ) as session:
                request_options: dict[str, Any] = {"allow_redirects": False}
                if target.url.startswith("https://"):
                    request_options["server_hostname"] = target.hostname
                async with session.get(target.url, **request_options) as response:
                    if response.status in {301, 302, 303, 307, 308}:
                        location = response.headers.get("Location")
                        if not location:
                            raise CrawlerFetchError("Redirect response has no Location header.")
                        if hop >= max_redirects:
                            raise CrawlerFetchError("Redirect limit exceeded.")
                        current_url = urljoin(target.url, location)
                        redirects.append(current_url)
                        continue

                    if response.status < 200 or response.status >= 300:
                        raise CrawlerFetchError(f"Unexpected HTTP status: {response.status}.")

                    content_type = response.content_type.lower()
                    if content_type not in {"text/html", "application/xhtml+xml"}:
                        raise CrawlerFetchError("Only HTML content types are supported.")

                    content_encoding = response.headers.get("Content-Encoding", "identity")
                    if content_encoding.lower() not in {"", "identity"}:
                        raise CrawlerFetchError("Compressed responses are not supported.")

                    content_length = response.headers.get("Content-Length")
                    if content_length is not None:
                        try:
                            if int(content_length) > max_bytes:
                                raise CrawlerFetchError("Response exceeds the configured byte limit.")
                        except ValueError as exc:
                            raise CrawlerFetchError("Invalid Content-Length header.") from exc

                    body = bytearray()
                    async for chunk in response.content.iter_chunked(64 * 1024):
                        body.extend(chunk)
                        if len(body) > max_bytes:
                            raise CrawlerFetchError("Response exceeds the configured byte limit.")

                    return FetchResult(
                        requested_url=requested_url,
                        final_url=target.url,
                        status=response.status,
                        content_type=content_type,
                        body=bytes(body),
                        redirects=tuple(redirects),
                    )
        except (aiohttp.ClientError, asyncio.TimeoutError, OSError) as exc:
            raise CrawlerFetchError("The target could not be fetched safely.") from exc
        finally:
            await connector.close()

    raise CrawlerFetchError("Redirect limit exceeded.")
