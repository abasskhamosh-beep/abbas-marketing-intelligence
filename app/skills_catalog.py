"""Read-only discovery API for the imported marketing skill catalog."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).resolve().parent.parent / "data" / "skills-catalog.json"


@lru_cache(maxsize=1)
def load_catalog() -> dict[str, Any]:
    with CATALOG_PATH.open("r", encoding="utf-8") as handle:
        catalog = json.load(handle)
    skills = catalog.get("skills", [])
    expected = catalog.get("source", {}).get("skills_count")
    if len(skills) != expected:
        raise ValueError("Skills catalog count does not match source metadata.")
    return catalog


def list_skills(category: str | None = None, query: str | None = None) -> list[dict[str, Any]]:
    skills = load_catalog()["skills"]
    if category:
        category_key = category.strip().casefold()
        skills = [item for item in skills if item["category"].casefold() == category_key]
    if query:
        needle = query.strip().casefold()
        skills = [
            item for item in skills
            if needle in item["slug"].casefold()
            or needle in item["name"].casefold()
            or needle in item["category"].casefold()
        ]
    return skills


def get_skill(slug: str) -> dict[str, Any] | None:
    return next((item for item in load_catalog()["skills"] if item["slug"] == slug), None)
