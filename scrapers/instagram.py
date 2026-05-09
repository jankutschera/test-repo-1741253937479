"""Instagram Reels scraper stub via Apify. Disabled by default (paid)."""

from __future__ import annotations

import os

import httpx


APIFY_ACTOR = "apify/instagram-hashtag-scraper"
APIFY_RUN_SYNC = "https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items"


def fetch_hashtags(hashtags: list[str], max_posts: int = 30) -> list[dict]:
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        print("[instagram] APIFY_TOKEN not set — skipping")
        return []

    payload = {"hashtags": hashtags, "resultsLimit": max_posts}
    url = APIFY_RUN_SYNC.format(actor=APIFY_ACTOR.replace("/", "~"))
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(url, params={"token": token}, json=payload)
        resp.raise_for_status()
        items = resp.json()

    posts = []
    for it in items:
        posts.append(
            {
                "platform": "instagram",
                "source": f"#{it.get('hashtag', '')}",
                "title": (it.get("caption") or "")[:300],
                "body": it.get("caption") or "",
                "score": int(it.get("likesCount") or 0),
                "comments": int(it.get("commentsCount") or 0),
                "url": it.get("url") or "",
                "created_utc": 0.0,
            }
        )
    return posts
