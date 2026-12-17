from html.parser import HTMLParser
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parents[2] / "web"


class DashboardParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.roles: set[str] = set()
        self.buttons: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        if values.get("role"):
            self.roles.add(values["role"])
        if tag == "button":
            self.buttons.append(values)
        if tag == "a":
            self.links.append(values)


def test_dashboard_has_accessible_document_shell() -> None:
    source = (WEB_ROOT / "index.html").read_text(encoding="utf-8")
    parser = DashboardParser()
    parser.feed(source)

    assert '<html lang="fa" dir="rtl">' in source
    assert 'name="viewport"' in source
    assert "<main id=\"main-content\"" in source
    assert "aria-label=\"ناوبری اصلی\"" in source
    assert "demoNotice" in source
    assert {"sidebar", "main-content", "language-toggle", "project-search"} <= parser.ids
    assert any(link.get("class") == "skip-link" for link in parser.links)
    assert all(button.get("type") in {None, "button", "submit"} for button in parser.buttons)
    assert any(button.get("id") == "login-submit" and button.get("type") == "submit" for button in parser.buttons)


def test_dashboard_assets_are_present_and_local() -> None:
    source = (WEB_ROOT / "index.html").read_text(encoding="utf-8")
    assert 'href="./styles.css"' in source
    assert 'src="./app.js"' in source
    assert (WEB_ROOT / "styles.css").is_file()
    assert (WEB_ROOT / "app.js").is_file()


def test_dashboard_has_bilingual_and_responsive_behaviors() -> None:
    script = (WEB_ROOT / "app.js").read_text(encoding="utf-8")
    stylesheet = (WEB_ROOT / "styles.css").read_text(encoding="utf-8")
    assert 'language === "fa" ? "en" : "fa"' in script
    assert 'document.documentElement.dir' in script
    assert "@media(max-width:720px)" in stylesheet
    assert "prefers-reduced-motion" in stylesheet
