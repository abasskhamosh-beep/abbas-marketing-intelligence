"""SSRF-resistant destination validation primitives for the future crawler.

This module validates a URL and resolves its hostname once. A future HTTP transport
MUST connect to one of the returned, validated IP addresses directly (while preserving
the original Host header and TLS SNI) and MUST NOT perform a second uncontrolled DNS
lookup. Every redirect target must pass this policy again.
"""
from __future__ import annotations

import ipaddress
import re
import socket
from dataclasses import dataclass
from typing import Callable
from urllib.parse import urlsplit, urlunsplit


class URLPolicyError(ValueError):
    """Raised when a crawl target violates the outbound URL policy."""


@dataclass(frozen=True)
class ValidatedTarget:
    """A normalized URL plus the exact public IPs approved for connection."""

    url: str
    hostname: str
    port: int
    addresses: tuple[str, ...]


Resolver = Callable[[str, int], tuple[str, ...]]
_DOMAIN_LABEL = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


def _system_resolver(hostname: str, port: int) -> tuple[str, ...]:
    try:
        records = socket.getaddrinfo(
            hostname,
            port,
            family=socket.AF_UNSPEC,
            type=socket.SOCK_STREAM,
        )
    except OSError as exc:
        raise URLPolicyError("Target hostname could not be resolved.") from exc
    return tuple(dict.fromkeys(record[4][0].split("%", 1)[0] for record in records))


def _normalize_hostname(hostname: str) -> str:
    if not hostname or hostname.endswith(".") and hostname == ".":
        raise URLPolicyError("A valid hostname is required.")
    if "%" in hostname:
        raise URLPolicyError("Scoped IP addresses are not allowed.")
    try:
        return str(ipaddress.ip_address(hostname))
    except ValueError:
        pass
    try:
        normalized = hostname.rstrip(".").encode("idna").decode("ascii").lower()
    except UnicodeError as exc:
        raise URLPolicyError("Target hostname is invalid.") from exc
    if "." not in normalized or len(normalized) > 253:
        raise URLPolicyError("Only fully qualified public hostnames are allowed.")
    labels = normalized.split(".")
    if any(not _DOMAIN_LABEL.fullmatch(label) for label in labels):
        raise URLPolicyError("Target hostname is invalid.")
    return normalized


def validate_target(url: str, resolver: Resolver = _system_resolver) -> ValidatedTarget:
    """Validate scheme, authority, port and every DNS answer before any connection."""
    if not isinstance(url, str) or not url or url != url.strip():
        raise URLPolicyError("A non-empty URL without surrounding whitespace is required.")
    if any(ord(char) < 32 or char == "\\" for char in url):
        raise URLPolicyError("Control characters and backslashes are not allowed.")

    try:
        parsed = urlsplit(url)
        scheme = parsed.scheme.lower()
        hostname_raw = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise URLPolicyError("Target URL is malformed.") from exc

    if scheme not in {"http", "https"}:
        raise URLPolicyError("Only HTTP and HTTPS targets are allowed.")
    if not parsed.netloc or hostname_raw is None:
        raise URLPolicyError("Target URL must include a hostname.")
    if parsed.netloc.endswith(":"):
        raise URLPolicyError("An empty port is not allowed.")
    if parsed.username is not None or parsed.password is not None:
        raise URLPolicyError("Credentials in target URLs are not allowed.")
    if parsed.fragment:
        raise URLPolicyError("URL fragments are not allowed.")

    hostname = _normalize_hostname(hostname_raw)
    if port == 0:
        raise URLPolicyError("Port zero is not allowed.")
    effective_port = port if port is not None else (443 if scheme == "https" else 80)
    if effective_port not in {80, 443}:
        raise URLPolicyError("Only ports 80 and 443 are allowed.")
    if (scheme, effective_port) not in {("http", 80), ("https", 443)}:
        raise URLPolicyError("URL scheme and port do not match the outbound policy.")

    try:
        ipaddress.ip_address(hostname)
        addresses = (hostname,)
    except ValueError:
        addresses = resolver(hostname, effective_port)

    if not addresses:
        raise URLPolicyError("Target hostname has no address records.")

    normalized_addresses: list[str] = []
    for address in addresses:
        try:
            parsed_address = ipaddress.ip_address(address.split("%", 1)[0])
        except ValueError as exc:
            raise URLPolicyError("Resolver returned an invalid IP address.") from exc
        if not parsed_address.is_global:
            raise URLPolicyError("Private, local, reserved, and non-public IPs are blocked.")
        normalized = str(parsed_address)
        if normalized not in normalized_addresses:
            normalized_addresses.append(normalized)

    netloc_host = f"[{hostname}]" if ":" in hostname else hostname
    netloc = netloc_host if port is None else f"{netloc_host}:{port}"
    normalized_url = urlunsplit(
        (scheme, netloc, parsed.path or "/", parsed.query, "")
    )
    return ValidatedTarget(
        url=normalized_url,
        hostname=hostname,
        port=effective_port,
        addresses=tuple(normalized_addresses),
    )
