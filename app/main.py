"""HTTP API for the Abbas Marketing Intelligence MVP foundation."""
from __future__ import annotations

import re
import sqlite3
from contextlib import asynccontextmanager, closing
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field, field_validator

from app.core.config import get_settings
from app.skills_catalog import get_skill, list_skills, load_catalog

DB_PATH: Path = get_settings().db_path


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with closing(get_connection()) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                website_url TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize application resources before serving requests."""
    initialize_database()
    yield


app = FastAPI(
    title="Abbas Marketing Intelligence API",
    description="MVP foundation for SEO and marketing intelligence workflows.",
    version="0.2.0",
    lifespan=lifespan,
)


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    website_url: str = Field(min_length=8, max_length=2048)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Project name must contain at least 2 characters.")
        return value

    @field_validator("website_url")
    @classmethod
    def validate_website_url(cls, value: str) -> str:
        value = value.strip()
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("Enter a complete website URL starting with http:// or https://.")
        if re.search(r"\\s", value):
            raise ValueError("Website URL cannot contain whitespace.")
        return value.rstrip("/")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "abbas-marketing-intelligence-api"}


@app.post("/api/projects", status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate) -> dict:
    try:
        with closing(get_connection()) as connection:
            cursor = connection.execute(
                "INSERT INTO projects (name, website_url) VALUES (?, ?)",
                (payload.name, payload.website_url),
            )
            connection.commit()
            row = connection.execute(
                "SELECT id, name, website_url, created_at FROM projects WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()
            return dict(row)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A project with this website URL already exists.",
        ) from exc


@app.get("/api/projects")
def list_projects() -> list[dict]:
    with closing(get_connection()) as connection:
        rows = connection.execute(
            "SELECT id, name, website_url, created_at FROM projects ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]


@app.get("/api/skills")
def skills_index(
    category: str | None = Query(default=None, min_length=2, max_length=40),
    q: str | None = Query(default=None, min_length=1, max_length=80),
) -> dict:
    catalog = load_catalog()
    items = list_skills(category=category, query=q)
    return {
        "source": catalog["source"],
        "total": len(items),
        "skills": items,
    }


@app.get("/api/skills/categories")
def skill_categories() -> dict:
    catalog = load_catalog()
    counts: dict[str, int] = {}
    for skill in catalog["skills"]:
        counts[skill["category"]] = counts.get(skill["category"], 0) + 1
    categories = [
        {"id": item["id"], "name": item["name"], "skill_count": counts.get(item["id"], 0)}
        for item in catalog["categories"]
    ]
    return {"total": len(categories), "categories": categories}


@app.get("/api/skills/{slug}")
def skill_detail(slug: str) -> dict:
    skill = get_skill(slug)
    if skill is None:
        raise HTTPException(status_code=404, detail="Skill not found.")
    return skill
