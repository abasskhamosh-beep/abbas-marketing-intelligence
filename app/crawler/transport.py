"""Bounded HTTP transport for the future isolated SEO crawler.

This transport pins each hostname to the exact IPs approved by url_policy.py.
It is a library primitive only: callers must run it in a separately isolated
worker with independent outbound network restrictions before enabling crawling.
"""
from __future__ import annotations

import asyncio
import ipaddress
import socket
from dataclasses import dataclass
from typing import Any
from urllib.parse import urljoin

import aiohttp

from app.crawler.url_policy import ValidatedTarget, validate_target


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


async def fetch_url(
    url: str,
    *,
    max_bytes: int = 2 * 1024 * 1024,
    max_redirects: int = 5,
    total_timeout: float = 10.0,
    connect_timeout: float = 3.0,
    resolver=None,
) -> FetchResult:
    """Fetch one HTML response with DNS pinning, redirect revalidation and byte caps.

    Compression is rejected rather than transparently decompressed, preventing
    decompression bombs. Every redirect gets a fresh validation, resolver and
    connector; automatic redirects and environment proxy inheritance are off.
    """
    if max_bytes < 1 or max_redirects < 0:
        raise ValueError("Fetch limits must be positive.")
    if total_timeout <= 0 or connect_timeout <= 0:
        raise ValueError("Timeouts must be positive.")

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
        target = validate_target(current_url, resolver=resolver or _default_resolver)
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
                    "User-Agent": "AbbasMarketingIntelligenceCrawler/0.1 (+https://abbas-wordpress.ir)"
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


def _default_resolver(hostname: str, port: int) -> tuple[str, ...]:
    """Resolve through the same policy module resolver used for validation."""
    import socket as socket_module

    try:
        records = socket_module.getaddrinfo(
            hostname,
            port,
            family=socket_module.AF_UNSPEC,
            type=socket_module.SOCK_STREAM,
        )
    except OSError as exc:
        from app.crawler.url_policy import URLPolicyError

        raise URLPolicyError("Target hostname could not be resolved.") from exc
    return tuple(
        dict.fromkeys(record[4][0].split("%", 1)[0] for record in records)
    )
