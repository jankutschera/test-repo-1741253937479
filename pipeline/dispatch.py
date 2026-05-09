"""Step 4: POST the generated posts to a Make.com / n8n webhook for visual gen + scheduling."""

from __future__ import annotations

import json
import os

import httpx

from pipeline.config import OUTPUT_DIR


def main() -> None:
    webhook = os.environ.get("MAKE_WEBHOOK_URL")
    if not webhook:
        print("[dispatch] MAKE_WEBHOOK_URL not set — printing payload only")
        webhook = None

    angles = json.loads((OUTPUT_DIR / "angles.json").read_text())["angles"]
    scripts = json.loads((OUTPUT_DIR / "scripts.json").read_text())
    hooks = json.loads((OUTPUT_DIR / "hooks.json").read_text())
    posts = json.loads((OUTPUT_DIR / "posts.json").read_text())

    payload = {
        "niche": "adhd-founders",
        "items": [
            {
                "angle": angles[i],
                "script": scripts[i] if i < len(scripts) else None,
                "hook_pack": hooks[i] if i < len(hooks) else None,
                "post": posts[i] if i < len(posts) else None,
            }
            for i in range(len(angles))
        ],
    }

    if not webhook:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    with httpx.Client(timeout=60.0) as client:
        resp = client.post(webhook, json=payload)
        resp.raise_for_status()
    print(f"[dispatch] sent {len(payload['items'])} items → Make.com")


if __name__ == "__main__":
    main()
