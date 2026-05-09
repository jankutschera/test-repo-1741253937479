"""Instagram Reels scraper via the apify/instagram-scraper actor in hashtag mode.

Output is normalized to the same shape as scrapers/reddit.py.

Pricing notes (May 2026): ~$2.30 per 1k results. Full daily run with 2 hashtags
x 30 posts ≈ $0.14. Hashtag scraping on Instagram is fragile — if results
return empty, fall back to TikTok + Reddit alone, the niche-validation prompt
still produces useful angles.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

from scrapers.apify import ApifyError, run_actor_sync


ACTOR = "apify/instagram-scraper"


def _to_epoch(value) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str) and value:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
        except ValueError:
            return 0.0
    return 0.0


def _normalize(item: dict) -> dict:
    caption = (item.get("caption") or "").strip()
    hashtag = item.get("hashtag")
    if not hashtag and item.get("inputUrl"):
        # inputUrl looks like https://www.instagram.com/explore/tags/adhdfounder/
        try:
            hashtag = item["inputUrl"].rstrip("/").split("/tags/")[-1].rstrip("/")
        except Exception:
            hashtag = ""
    return {
        "platform": "instagram",
        "source": f"#{hashtag}" if hashtag else "instagram",
        "title": caption[:300],
        "body": caption,
        "score": int(item.get("likesCount") or 0),
        "comments": int(item.get("commentsCount") or 0),
        "url": item.get("url") or "",
        "created_utc": _to_epoch(item.get("timestamp")),
    }


def fetch_hashtags(
    hashtags: list[str],
    max_posts: int = 30,
    min_likes: int = 0,
) -> list[dict]:
    if not os.environ.get("APIFY_TOKEN"):
        print("[instagram] APIFY_TOKEN not set — skipping")
        return []

    cleaned = [h.lstrip("#") for h in hashtags if h]
    if not cleaned:
        return []

    payload = {
        "directUrls": [f"https://www.instagram.com/explore/tags/{h}/" for h in cleaned],
        "resultsType": "posts",
        "resultsLimit": max_posts,
        "searchType": "hashtag",
        "addParentData": False,
    }

    try:
        items = run_actor_sync(ACTOR, payload, timeout=300.0)
    except ApifyError as e:
        print(f"[instagram] {e}")
        return []

    posts = [_normalize(it) for it in items if it]
    if min_likes:
        posts = [p for p in posts if p["score"] >= min_likes]
    posts.sort(key=lambda p: p["score"], reverse=True)
    print(f"[instagram] fetched {len(posts)} posts across {len(cleaned)} hashtags")
    return posts


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()
    sample = fetch_hashtags(["adhdfounder", "adhdentrepreneur"], max_posts=15)
    print(json.dumps(sample[:5], indent=2, ensure_ascii=False))
    print(f"\ntotal: {len(sample)}")
