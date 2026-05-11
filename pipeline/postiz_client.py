"""Postiz public API client (self-hosted).

Two endpoints used:
- POST /public/v1/upload   — multipart file upload, returns {id, path, ...}
- POST /public/v1/posts    — create scheduled posts across integrations
"""

from __future__ import annotations

import mimetypes
import os
from pathlib import Path

import httpx


class PostizError(RuntimeError):
    pass


def _config() -> tuple[str, str]:
    base = (os.environ.get("POSTIZ_API_URL") or "").rstrip("/")
    key = os.environ.get("POSTIZ_API_KEY") or ""
    if not base or not key:
        raise PostizError("POSTIZ_API_URL and POSTIZ_API_KEY must be set in .env")
    return base, key


def _headers(extra: dict | None = None) -> dict:
    _, key = _config()
    h = {"Authorization": key}
    if extra:
        h.update(extra)
    return h


def list_integrations() -> list[dict]:
    base, _ = _config()
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(f"{base}/public/v1/integrations", headers=_headers())
        if resp.status_code >= 400:
            raise PostizError(f"Postiz integrations {resp.status_code}: {resp.text[:300]}")
        return resp.json()


def upload(path: Path) -> dict:
    """Upload a local file. Returns the media object (with `id` and `path`)."""
    base, _ = _config()
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    with httpx.Client(timeout=120.0) as client, path.open("rb") as f:
        resp = client.post(
            f"{base}/public/v1/upload",
            headers=_headers(),
            files={"file": (path.name, f, mime)},
        )
        if resp.status_code >= 400:
            raise PostizError(f"Postiz upload {resp.status_code}: {resp.text[:300]}")
        return resp.json()


def create_scheduled_post(
    integration_id: str,
    caption: str,
    media: list[dict],
    schedule_iso: str,
) -> dict:
    """Create a single scheduled post on one integration.

    `media` items are the dicts returned by upload() (Postiz needs id + path).
    `schedule_iso` is ISO-8601 in UTC, e.g. "2026-05-12T08:00:00.000Z".
    """
    base, _ = _config()
    payload = {
        "type": "schedule",
        "shortLink": False,
        "date": schedule_iso,
        "tags": [],
        "posts": [
            {
                "integration": {"id": integration_id},
                "value": [
                    {
                        "content": caption,
                        "image": [{"id": m["id"], "path": m.get("path", "")} for m in media],
                    }
                ],
            }
        ],
    }
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(
            f"{base}/public/v1/posts",
            headers=_headers({"Content-Type": "application/json"}),
            json=payload,
        )
        if resp.status_code >= 400:
            raise PostizError(f"Postiz post {resp.status_code}: {resp.text[:400]}")
        return resp.json()


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()
    import json as _json
    print(_json.dumps(list_integrations(), indent=2))
