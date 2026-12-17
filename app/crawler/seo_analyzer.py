"""Bounded, evidence-based SEO checks for an already-fetched HTML document.

This module performs no network requests and never executes page scripts. The
caller is responsible for obtaining the document through the isolated crawler
transport and enforcing tenant/project authorization.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field

MAX_HTML_BYTES = 1024 * 1024
TITLE_MIN = 30
TITLE_MAX = 60
DESCRIPTION_MIN = 70
DESCRIPTION_MAX = 160


class SEOFinding(BaseModel):
    """One deterministic finding with directly observable evidence."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    rule_id: str = Field(min_length=3, max_length=80)
    severity: Literal["high", "warning", "info"]
    message: str = Field(min_length=5, max_length=240)
    evidence: str | None = Field(default=None, max_length=300)
    recommendation: str = Field(min_length=5, max_length=300)


class SEOAuditResult(BaseModel):
    """Structured output from the first deterministic on-page SEO rule set."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    source_url: str
    title: str | None
    meta_description: str | None
    canonical_url: str | None
    h1_count: int = Field(ge=0)
    word_count: int = Field(ge=0)
    findings: list[SEOFinding]


class _DocumentParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.description: str | None = None
        self.canonical: str | None = None
        self.robots: str | None = None
        self.h1_parts: list[list[str]] = []
        self.body_parts: list[str] = []
        self._in_title = False
        self._in_h1 = False
        self._in_body = False
        self._ignored_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key.casefold(): value or "" for key, value in attrs}
        if tag in {"script", "style"}:
            self._ignored_depth += 1
        if tag == "body":
            self._in_body = True
        elif tag == "title":
            self._in_title = True
        elif tag == "h1":
            self._in_h1 = True
            self.h1_parts.append([])
        elif tag == "meta":
            name = attributes.get("name", "").strip().casefold()
            if name == "description" and self.description is None:
                self.description = attributes.get("content", "").strip() or None
            elif name in {"robots", "googlebot"} and self.robots is None:
                self.robots = attributes.get("content", "").strip()
        elif tag == "link":
            rel = set(attributes.get("rel", "").casefold().split())
            href = attributes.get("href", "").strip()
            if "canonical" in rel and href and self.canonical is None:
                self.canonical = href

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self._ignored_depth:
            self._ignored_depth -= 1
        if tag == "body":
            self._in_body = False
        elif tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._in_h1 = False

    def handle_data(self, data: str) -> None:
        if self._ignored_depth:
            return
        if self._in_title:
            self.title_parts.append(data)
        if self._in_h1 and self.h1_parts:
            self.h1_parts[-1].append(data)
        if self._in_body:
            self.body_parts.append(data)


def _normalized_text(parts: list[str]) -> str | None:
    value = re.sub(r"\s+", " ", " ".join(parts)).strip()
    return value or None


def _valid_canonical(value: str | None) -> str | None:
    if not value:
        return None
    try:
        parsed = urlsplit(value)
        if (
            parsed.scheme.lower() not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.fragment
        ):
            return None
        return value
    except ValueError:
        return None


def analyze_html(source_url: str, html: str | bytes) -> SEOAuditResult:
    """Analyze one bounded HTML document without network or browser execution."""
    try:
        source = urlsplit(source_url)
    except ValueError as exc:
        raise ValueError("source_url must be an absolute HTTP or HTTPS URL.") from exc
    if source.scheme.lower() not in {"http", "https"} or not source.hostname:
        raise ValueError("source_url must be an absolute HTTP or HTTPS URL.")

    if isinstance(html, bytes):
        if len(html) > MAX_HTML_BYTES:
            raise ValueError("HTML input exceeds the 1 MiB analysis limit.")
        document = html.decode("utf-8", errors="replace")
    elif isinstance(html, str):
        if len(html.encode("utf-8")) > MAX_HTML_BYTES:
            raise ValueError("HTML input exceeds the 1 MiB analysis limit.")
        document = html
    else:
        raise TypeError("html must be str or bytes.")

    parser = _DocumentParser()
    parser.feed(document)
    parser.close()

    title = _normalized_text(parser.title_parts)
    description = re.sub(r"\s+", " ", parser.description or "").strip() or None
    canonical = _valid_canonical(parser.canonical)
    h1_count = len(parser.h1_parts)
    visible_text = _normalized_text(parser.body_parts) or ""
    word_count = len(re.findall(r"\b[\w'-]+\b", visible_text, flags=re.UNICODE))
    findings: list[SEOFinding] = []

    def add(
        rule_id: str,
        severity: Literal["high", "warning", "info"],
        message: str,
        evidence: str | None,
        recommendation: str,
    ) -> None:
        findings.append(
            SEOFinding(
                rule_id=rule_id,
                severity=severity,
                message=message,
                evidence=evidence,
                recommendation=recommendation,
            )
        )

    if title is None:
        add("title.missing", "high", "صفحه عنوان HTML ندارد.", None, "یک عنوان یکتا و توصیفی برای صفحه تعریف کنید.")
    elif len(title) < TITLE_MIN:
        add("title.too_short", "warning", "عنوان صفحه کوتاه‌تر از بازه پیشنهادی است.", title, "عنوان را با موضوع اصلی صفحه و بدون تکرار غیرضروری کامل کنید.")
    elif len(title) > TITLE_MAX:
        add("title.too_long", "warning", "عنوان صفحه از بازه پیشنهادی طولانی‌تر است.", title[:300], "عنوان را مختصر کنید تا موضوع صفحه سریع‌تر مشخص شود.")

    if description is None:
        add("description.missing", "high", "توضیحات متای صفحه وجود ندارد.", None, "یک توضیح یکتا و مرتبط با محتوای همین صفحه بنویسید.")
    elif len(description) < DESCRIPTION_MIN:
        add("description.too_short", "warning", "توضیحات متا کوتاه‌تر از بازه پیشنهادی است.", description, "توضیح را با مزیت و محتوای واقعی صفحه کامل‌تر کنید.")
    elif len(description) > DESCRIPTION_MAX:
        add("description.too_long", "warning", "توضیحات متا از بازه پیشنهادی طولانی‌تر است.", description[:300], "توضیح را فشرده و متمرکز بر محتوای صفحه بازنویسی کنید.")

    if h1_count == 0:
        add("heading.h1_missing", "warning", "صفحه تگ H1 ندارد.", None, "یک تیتر اصلی روشن و منطبق با موضوع صفحه اضافه کنید.")
    elif h1_count > 1:
        add("heading.h1_multiple", "warning", "صفحه بیش از یک تگ H1 دارد.", str(h1_count), "ساختار تیترها را بازبینی و یک H1 اصلی مشخص کنید.")

    if parser.canonical is None:
        add("canonical.missing", "warning", "نشانی canonical در صفحه پیدا نشد.", None, "در صورت نیاز، canonical مطلق و معتبر صفحه را مشخص کنید.")
    elif canonical is None:
        add("canonical.invalid", "high", "نشانی canonical معتبر و مطلق HTTP/HTTPS نیست.", parser.canonical[:300], "canonical را به یک URL مطلق HTTP یا HTTPS بدون fragment اصلاح کنید.")

    if parser.robots and re.search(r"(?:^|[,\s])noindex(?:$|[,\s])", parser.robots, flags=re.IGNORECASE):
        add("indexing.noindex", "info", "دستور noindex در متای robots مشاهده شد.", parser.robots[:300], "اگر انتظار دارید صفحه در موتور جست‌وجو نمایش داده شود، علت noindex را بررسی کنید.")

    return SEOAuditResult(
        source_url=source_url,
        title=title,
        meta_description=description,
        canonical_url=canonical,
        h1_count=h1_count,
        word_count=word_count,
        findings=findings,
    )
