"""Evidence-based, offline SEO document analysis tests."""
import pytest

from app.crawler.seo_analyzer import analyze_html


def finding_ids(result):
    return {item.rule_id for item in result.findings}


def test_reports_missing_core_metadata_with_evidence() -> None:
    result = analyze_html("https://example.com/", "<html><body><p>Hello</p></body></html>")

    assert result.title is None
    assert result.meta_description is None
    assert result.h1_count == 0
    assert {"title.missing", "description.missing", "heading.h1_missing", "canonical.missing"} <= finding_ids(result)


def test_extracts_title_description_canonical_and_h1() -> None:
    html = """
    <!doctype html><html lang="fa"><head>
      <title>راهنمای کامل طراحی سایت حرفه‌ای برای کسب‌وکارها</title>
      <meta name="description" content="در این راهنما با اصول طراحی سایت حرفه‌ای و تجربه کاربری مناسب آشنا می‌شوید.">
      <link rel="canonical" href="https://example.com/guide">
    </head><body><h1>طراحی سایت حرفه‌ای</h1><p>متن صفحه</p></body></html>
    """
    result = analyze_html("https://example.com/guide", html)

    assert result.title == "راهنمای کامل طراحی سایت حرفه‌ای برای کسب‌وکارها"
    assert result.meta_description.startswith("در این راهنما")
    assert result.canonical_url == "https://example.com/guide"
    assert result.h1_count == 1
    assert not ({"title.missing", "description.missing", "heading.h1_missing", "canonical.missing"} & finding_ids(result))


def test_flags_long_title_and_description() -> None:
    html = (
        "<html><head><title>" + ("A" * 75) + "</title>"
        '<meta name="description" content="' + ("B" * 180) + '"></head>'
        "<body><h1>Heading</h1></body></html>"
    )
    result = analyze_html("https://example.com/", html)

    assert {"title.too_long", "description.too_long"} <= finding_ids(result)


def test_flags_multiple_h1_and_noindex_directive() -> None:
    html = """
    <html><head><meta name="robots" content="noindex,follow"></head>
    <body><h1>One</h1><h1>Two</h1></body></html>
    """
    result = analyze_html("https://example.com/", html)

    assert {"heading.h1_multiple", "indexing.noindex"} <= finding_ids(result)


def test_rejects_oversized_html_input() -> None:
    with pytest.raises(ValueError, match="1 MiB"):
        analyze_html("https://example.com/", "x" * (1024 * 1024 + 1))


def test_ignores_script_and_style_text_when_counting_words() -> None:
    html = """
    <html><head><title>Page title</title></head>
    <body><script>secret fake words</script><style>.fake { color: red }</style>
    <h1>Real heading</h1><p>Visible page content only.</p></body></html>
    """
    result = analyze_html("https://example.com/", html)

    assert result.word_count == 6
