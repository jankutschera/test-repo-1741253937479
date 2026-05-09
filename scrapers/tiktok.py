"""TikTok scraper stub via Apify. Disabled by default (paid)."""

from __future__ import annotations

import os

import httpx


APIFY_ACTOR = "clockworks/tiktok-scraper"
APIFY_RUN_SYNC = "https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items"


def fetch_hashtags(hashtags: list[str], max_posts: int = 30) -> list[dict]:
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        print("[tiktok] APIFY_TOKEN not set — skipping")
        return []

    payload = {
        "hashtags": hashtags,
        "resultsPerPage": max_posts,
        "shouldDownloadVideos": False,
        "shouldDownloadCovers": False,
    }
    url = APIFY_RUN_SYNC.format(actor=APIFY_ACTOR.replace("/", "~"))
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(url, params={"token": token}, json=payload)
        resp.raise_for_status()
        items = resp.json()

    posts = []
    for it in items:
        posts.append(
            {
                "platform": "tiktok",
                "source": f"#{it.get('hashtags', [{}])[0].get('name', '')}" if it.get("hashtags") else "tiktok",
                "title": (it.get("text") or "")[:300],
                "body": it.get("text") or "",
                "score": int(it.get("diggCount") or 0),
                "comments": int(it.get("commentCount") or 0),
                "url": it.get("webVideoUrl") or "",
                "created_utc": float(it.get("createTimeISO") and 0 or 0),
            }
        )
    return posts
