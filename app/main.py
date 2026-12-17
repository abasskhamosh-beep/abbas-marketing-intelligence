"""HTTP API for the Abbas Marketing Intelligence foundation."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles

from app.api.v1.auth import router as auth_router
from app.api.v1.projects import legacy_router as legacy_projects_router
from app.api.v1.projects import router as projects_router
from app.api.v1.tenants import router as tenants_router
from app.api.v1.workflows import router as workflows_router
from app.db.session import dispose_engine
from app.skills_catalog import get_skill, list_skills, load_catalog


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        yield
    finally:
        dispose_engine()


app = FastAPI(
    title="Abbas Marketing Intelligence API",
    description="MVP foundation for SEO and marketing intelligence workflows.",
    version="0.3.0",
    lifespan=lifespan,
)
app.include_router(auth_router)
app.include_router(tenants_router)
app.include_router(projects_router)
app.include_router(legacy_projects_router)
app.include_router(workflows_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "abbas-marketing-intelligence-api"}


@app.get("/api/skills")
def skills_index(
    category: str | None = Query(default=None, min_length=2, max_length=40),
    q: str | None = Query(default=None, min_length=1, max_length=80),
) -> dict:
    catalog = load_catalog()
    items = list_skills(category=category, query=q)
    return {"source": catalog["source"], "total": len(items), "skills": items}


@app.get("/api/skills/categories")
def skill_categories() -> dict:
    catalog = load_catalog()
    counts: dict[str, int] = {}
    for skill in catalog["skills"]:
        counts[skill["category"]] = counts.get(skill["category"], 0) + 1
    categories = [
        {
            "id": item["id"],
            "name": item["name"],
            "skill_count": counts.get(item["id"], 0),
        }
        for item in catalog["categories"]
    ]
    return {"total": len(categories), "categories": categories}


@app.get("/api/skills/{slug}")
def skill_detail(slug: str) -> dict:
    skill = get_skill(slug)
    if skill is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Skill not found.")
    return skill


WEB_ROOT = Path(__file__).resolve().parents[1] / "web"
app.mount("/", StaticFiles(directory=WEB_ROOT, html=True), name="web")
