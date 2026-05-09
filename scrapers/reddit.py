"""Reddit scraper using the public .json endpoints. No auth required for read-only."""

from __future__ import annotations

import os
import time
from dataclasses import asdict, dataclass

import httpx


REDDIT_BASE = "https://www.reddit.com"


@dataclass
class Post:
    platform: str
    source: str
    title: str
    body: str
    score: int
    comments: int
    url: str
    created_utc: float


def _client() -> httpx.Client:
    ua = os.environ.get("REDDIT_USER_AGENT", "adhd-founder-engine/0.1")
    return httpx.Client(
        headers={"User-Agent": ua},
        timeout=20.0,
        follow_redirects=True,
    )


def fetch_subreddit(
    subreddit: str,
    sort: str = "top",
    timeframe: str = "week",
    limit: int = 25,
    client: httpx.Client | None = None,
) -> list[Post]:
    own_client = client is None
    client = client or _client()
    try:
        url = f"{REDDIT_BASE}/r/{subreddit}/{sort}.json"
        params = {"t": timeframe, "limit": limit}
        resp = client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()
    finally:
        if own_client:
            client.close()

    posts: list[Post] = []
    for child in data.get("data", {}).get("children", []):
        d = child.get("data", {})
        if d.get("stickied") or d.get("over_18"):
            continue
        posts.append(
            Post(
                platform="reddit",
                source=f"r/{subreddit}",
                title=d.get("title", "").strip(),
                body=(d.get("selftext") or "").strip()[:4000],
                score=int(d.get("score") or 0),
                comments=int(d.get("num_comments") or 0),
                url=f"https://reddit.com{d.get('permalink', '')}",
                created_utc=float(d.get("created_utc") or 0.0),
            )
        )
    return posts


def fetch_many(
    subreddits: list[str],
    sort: str,
    timeframe: str,
    posts_per_sub: int,
    min_score: int,
    keywords_must_match_any: list[str] | None,
) -> list[Post]:
    all_posts: list[Post] = []
    keywords = [k.lower() for k in (keywords_must_match_any or [])]
    with _client() as client:
        for sub in subreddits:
            try:
                posts = fetch_subreddit(sub, sort, timeframe, posts_per_sub, client)
            except httpx.HTTPError as e:
                print(f"[reddit] {sub}: {e}")
                continue
            for p in posts:
                if p.score < min_score:
                    continue
                if keywords:
                    haystack = f"{p.title}\n{p.body}".lower()
                    if not any(k in haystack for k in keywords):
                        continue
                all_posts.append(p)
            time.sleep(1.0)  # be polite

    all_posts.sort(key=lambda p: p.score, reverse=True)
    return all_posts


def to_dicts(posts: list[Post]) -> list[dict]:
    return [asdict(p) for p in posts]
