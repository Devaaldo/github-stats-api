# GitHub Stats API

Wrapper FastAPI di atas GitHub API. Expose 3 endpoint simpel untuk stats, repos, dan activity.

## Endpoints

| Method | Path                   | Deskripsi                                  |
| ------ | ---------------------- | ------------------------------------------ |
| GET    | `/stats/{username}`    | Total stars, top languages, follower count |
| GET    | `/repos/{username}`    | List repo dengan filter language & sort    |
| GET    | `/activity/{username}` | 5 commit terbaru dari repo paling aktif    |

## Quickstart

```bash
git clone https://github.com/<kamu>/github-stats-api
cd github-stats-api

pip install -r requirements.txt

cp .env.example .env
# Edit .env, isi GITHUB_TOKEN kalau mau (opsional)

uvicorn app.main:app --reload
```

Buka **http://localhost:8000/docs** untuk Swagger UI interaktif.

## Contoh Request

```bash
# Stats user
curl http://localhost:8000/stats/torvalds

# Repo filter Python, sort by stars
curl "http://localhost:8000/repos/torvalds?language=Python&sort=stars&limit=5"

# Activity terbaru
curl http://localhost:8000/activity/torvalds
```

## Tech Stack

- **FastAPI** — framework
- **httpx** — async HTTP client untuk hit GitHub API
- **pydantic-settings** — env config
- **GitHub REST API v3**

## Rate Limit

- Tanpa token: 60 req/jam
- Dengan token: 5.000 req/jam → set `GITHUB_TOKEN` di `.env`
