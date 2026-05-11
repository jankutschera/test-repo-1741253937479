"""Replicate API for Flux image generation. Uses run-sync to avoid polling."""

from __future__ import annotations

import os
import time

import httpx


REPLICATE_BASE = "https://api.replicate.com/v1"


class ReplicateError(RuntimeError):
    pass


def _token() -> str:
    t = os.environ.get("REPLICATE_API_TOKEN")
    if not t:
        raise ReplicateError("REPLICATE_API_TOKEN not set")
    return t


def generate_image(
    model: str,
    prompt: str,
    width: int = 1080,
    height: int = 1920,
    seed: int | None = None,
    timeout: float = 120.0,
) -> str:
    """Generate an image and return its output URL.

    `model` is "owner/name" or "owner/name:version". Sync mode blocks until done.
    """
    headers = {
        "Authorization": f"Bearer {_token()}",
        "Prefer": "wait",
        "Content-Type": "application/json",
    }
    payload: dict = {"input": {"prompt": prompt, "width": width, "height": height}}
    if seed is not None:
        payload["input"]["seed"] = seed
    if "flux" in model:
        payload["input"]["aspect_ratio"] = "9:16"
        payload["input"]["output_format"] = "png"
        payload["input"]["output_quality"] = 90

    url = f"{REPLICATE_BASE}/models/{model}/predictions"
    with httpx.Client(timeout=timeout) as client:
        resp = client.post(url, json=payload, headers=headers)
        if resp.status_code >= 400:
            raise ReplicateError(f"Replicate {resp.status_code}: {resp.text[:300]}")
        data = resp.json()
        # Sync may still return processing — poll briefly.
        deadline = time.time() + timeout
        while data.get("status") in ("starting", "processing"):
            if time.time() > deadline:
                raise ReplicateError("Replicate prediction timed out")
            time.sleep(2)
            poll = client.get(f"{REPLICATE_BASE}/predictions/{data['id']}", headers=headers)
            poll.raise_for_status()
            data = poll.json()

    if data.get("status") != "succeeded":
        raise ReplicateError(f"Replicate failed: {data.get('error') or data.get('status')}")

    output = data.get("output")
    if isinstance(output, list):
        output = output[0] if output else None
    if not output:
        raise ReplicateError("Replicate returned no output URL")
    return output


def download(url: str, dest_path: str) -> None:
    with httpx.Client(timeout=60.0) as client:
        with client.stream("GET", url) as resp:
            resp.raise_for_status()
            with open(dest_path, "wb") as f:
                for chunk in resp.iter_bytes():
                    f.write(chunk)
