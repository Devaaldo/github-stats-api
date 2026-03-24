from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx
from collections import Counter
from app.models import StatsResponse, RepoItem, ActivityResponse
from app.config import settings

app = FastAPI(
    title="GitHub Stats API",
    description="Wrapper pribadi GitHub API — stats, repos, dan activity.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GITHUB_BASE = "https://api.github.com"


def get_headers():
    headers = {"Accept": "application/vnd.github+json"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    return headers


async def gh_get(path: str) -> dict | list:
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{GITHUB_BASE}{path}", headers=get_headers(), timeout=10)
    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail="GitHub user/repo tidak ditemukan.")
    if resp.status_code == 403:
        raise HTTPException(status_code=429, detail="Rate limit GitHub API tercapai. Tambahkan GITHUB_TOKEN di .env.")
    resp.raise_for_status()
    return resp.json()


# ─── endpoints ────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "GitHub Stats API aktif. Lihat /docs untuk daftar endpoint."}


@app.get("/stats/{username}", response_model=StatsResponse)
async def get_stats(username: str):
    """Ringkasan statistik GitHub user: total stars, top languages, repo count."""
    user = await gh_get(f"/users/{username}")
    repos = await gh_get(f"/users/{username}/repos?per_page=100&sort=updated")

    total_stars = sum(r["stargazers_count"] for r in repos)
    total_forks = sum(r["forks_count"] for r in repos)
    languages = [r["language"] for r in repos if r["language"]]
    top_languages = [lang for lang, _ in Counter(languages).most_common(5)]

    return StatsResponse(
        username=user["login"],
        name=user.get("name") or username,
        bio=user.get("bio"),
        avatar_url=user["avatar_url"],
        public_repos=user["public_repos"],
        followers=user["followers"],
        following=user["following"],
        total_stars=total_stars,
        total_forks=total_forks,
        top_languages=top_languages,
        profile_url=user["html_url"],
    )


@app.get("/repos/{username}", response_model=list[RepoItem])
async def get_repos(
    username: str,
    language: str | None = Query(default=None, description="Filter by language, e.g. Python"),
    sort: str = Query(default="updated", description="updated | stars | name"),
    limit: int = Query(default=10, ge=1, le=100),
):
    """List repo publik user. Bisa filter by language dan sort."""
    repos = await gh_get(f"/users/{username}/repos?per_page=100&sort=updated")

    if language:
        repos = [r for r in repos if (r["language"] or "").lower() == language.lower()]

    sort_key = {
        "stars": lambda r: r["stargazers_count"],
        "name": lambda r: r["name"].lower(),
        "updated": lambda r: r["updated_at"],
    }.get(sort, lambda r: r["updated_at"])

    repos = sorted(repos, key=sort_key, reverse=(sort != "name"))[:limit]

    return [
        RepoItem(
            name=r["name"],
            description=r.get("description"),
            language=r.get("language"),
            stars=r["stargazers_count"],
            forks=r["forks_count"],
            url=r["html_url"],
            updated_at=r["updated_at"],
        )
        for r in repos
    ]


@app.get("/activity/{username}", response_model=ActivityResponse)
async def get_activity(username: str):
    """Aktivitas terbaru: 5 commit terakhir dari repo paling aktif."""
    repos = await gh_get(f"/users/{username}/repos?per_page=10&sort=updated")
    if not repos:
        raise HTTPException(status_code=404, detail="User tidak punya repo publik.")

    top_repo = repos[0]
    commits_raw = await gh_get(f"/repos/{username}/{top_repo['name']}/commits?per_page=5")

    recent_commits = [
        {
            "repo": top_repo["name"],
            "message": c["commit"]["message"].split("\n")[0],
            "author": c["commit"]["author"]["name"],
            "date": c["commit"]["author"]["date"],
            "url": c["html_url"],
        }
        for c in commits_raw
    ]

    return ActivityResponse(
        username=username,
        most_active_repo=top_repo["name"],
        recent_commits=recent_commits,
    )