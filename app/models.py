from pydantic import BaseModel
from typing import Optional


class StatsResponse(BaseModel):
    username: str
    name: str
    bio: Optional[str]
    avatar_url: str
    public_repos: int
    followers: int
    following: int
    total_stars: int
    total_forks: int
    top_languages: list[str]
    profile_url: str


class RepoItem(BaseModel):
    name: str
    description: Optional[str]
    language: Optional[str]
    stars: int
    forks: int
    url: str
    updated_at: str


class ActivityResponse(BaseModel):
    username: str
    most_active_repo: str
    recent_commits: list[dict]