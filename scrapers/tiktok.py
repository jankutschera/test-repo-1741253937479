"""TikTok scraper via the clockworks/tiktok-scraper Apify actor.

Output is normalized to the same dict shape as scrapers/reddit.py:
  {platform, source, title, body, score, comments, url, created_utc}

Pricing notes (May 2026, sanity-check before scaling):
  ~$0.30 per 1k results on the clockworks actor's pay-per-result tier.
  Full daily run with 4 hashtags x 30 posts ≈ $0.04.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

from scrapers.apify import ApifyError, run_actor_sync


ACTOR = "clockworks/tiktok-scraper"


def _to_epoch(value) -> float:
    """clockworks returns either createTime (epoch seconds int) or createTimeISO."""
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str) and value:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
        except ValueError:
            return 0.0
    return 0.0


def _primary_hashtag(item: dict) -> str:
    tags = item.get("hashtags") or []
    if tags and isinstance(tags, list):
        first = tags[0]
        if isinstance(first, dict):
            name = first.get("name") or first.get("title")
            if name:
                return f"#{name}"
        elif isinstance(first, str):
            return f"#{first.lstrip('#')}"
    return "tiktok"


def _normalize(item: dict) -> dict:
    text = (item.get("text") or "").strip()
    return {
        "platform": "tiktok",
        "source": _primary_hashtag(item),
        "title": text[:300],
        "body": text,
        "score": int(item.get("diggCount") or item.get("playCount") or 0),
        "comments": int(item.get("commentCount") or 0),
        "url": item.get("webVideoUrl") or item.get("videoUrl") or "",
        "created_utc": _to_epoch(item.get("createTime") or item.get("createTimeISO")),
    }


def fetch_hashtags(
    hashtags: list[str],
    max_posts: int = 30,
    min_plays: int = 0,
) -> list[dict]:
    """Fetch top videos for each hashtag. Returns normalized post dicts.

    Returns [] if APIFY_TOKEN is missing (so the rest of the pipeline still runs).
    """
    if not os.environ.get("APIFY_TOKEN"):
        print("[tiktok] APIFY_TOKEN not set — skipping")
        return []

    cleaned = [h.lstrip("#") for h in hashtags if h]
    if not cleaned:
        return []

    payload = {
        "hashtags": cleaned,
        "resultsPerPage": max_posts,
        "shouldDownloadVideos": False,
        "shouldDownloadCovers": False,
        "shouldDownloadSubtitles": False,
        "shouldDownloadSlideshowImages": False,
        "proxyCountryCode": "None",
    }

    try:
        items = run_actor_sync(ACTOR, payload, timeout=300.0)
    except ApifyError as e:
        print(f"[tiktok] {e}")
        return []

    posts = [_normalize(it) for it in items if it]
    if min_plays:
        posts = [p for p in posts if p["score"] >= min_plays]
    posts.sort(key=lambda p: p["score"], reverse=True)
    print(f"[tiktok] fetched {len(posts)} posts across {len(cleaned)} hashtags")
    return posts


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()
    sample = fetch_hashtags(
        ["adhdfounder", "adhdentrepreneur", "neurodivergentfounder"],
        max_posts=15,
    )
    print(json.dumps(sample[:5], indent=2, ensure_ascii=False))
    print(f"\ntotal: {len(sample)}")
