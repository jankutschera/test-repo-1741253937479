"""Shared Apify client. Uses run-sync-get-dataset-items so we don't have to poll."""

from __future__ import annotations

import os
import time

import httpx


APIFY_BASE = "https://api.apify.com/v2"


class ApifyError(RuntimeError):
    pass


def _token() -> str:
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        raise ApifyError("APIFY_TOKEN not set in environment")
    return token


def run_actor_sync(
    actor: str,
    input_payload: dict,
    timeout: float = 300.0,
    retries: int = 2,
) -> list[dict]:
    """Run an Apify actor synchronously and return dataset items.

    `actor` is the slug, e.g. "clockworks/tiktok-scraper".
    Retries on 5xx and 408. Raises ApifyError on auth or input errors.
    """
    token = _token()
    actor_id = actor.replace("/", "~")
    url = f"{APIFY_BASE}/acts/{actor_id}/run-sync-get-dataset-items"

    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with httpx.Client(timeout=timeout) as client:
                resp = client.post(
                    url,
                    params={"token": token, "format": "json"},
                    json=input_payload,
                )
            if resp.status_code in (401, 403):
                raise ApifyError(f"Apify auth failed ({resp.status_code}). Check APIFY_TOKEN.")
            if resp.status_code in (400, 404):
                raise ApifyError(f"Apify input/actor error {resp.status_code}: {resp.text[:300]}")
            if resp.status_code >= 500 or resp.status_code == 408:
                raise httpx.HTTPStatusError(
                    f"transient {resp.status_code}", request=resp.request, response=resp
                )
            resp.raise_for_status()
            return resp.json()
        except (httpx.HTTPStatusError, httpx.TransportError) as e:
            last_exc = e
            if attempt < retries:
                wait = 2 ** attempt * 3
                print(f"[apify] {actor} transient error ({e}); retrying in {wait}s")
                time.sleep(wait)
                continue
            raise ApifyError(f"Apify run failed for {actor}: {e}") from e

    raise ApifyError(f"Apify run failed for {actor}: {last_exc}")
