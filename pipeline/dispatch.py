"""Step 5: upload rendered MP4s to Postiz and create scheduled posts.

Default mode is DRY-RUN — prints what would happen and exits 0.
Pass `--live` to actually schedule.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pipeline import postiz_client
from pipeline.config import OUTPUT_DIR, load_config
from pipeline.scheduling import slot_to_iso_utc


def _format_caption(post: dict) -> str:
    caption = post.get("caption", "")
    tags = post.get("hashtags") or []
    if tags:
        caption = f"{caption.rstrip()}\n\n{' '.join(tags)}"
    return caption


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="actually schedule to Postiz")
    args = parser.parse_args()

    cfg = load_config()
    pcfg = cfg["postiz"]
    sched_cfg = cfg["schedule"]
    integrations = pcfg["integrations"]
    channels = pcfg.get("channels") or list(integrations.keys())

    posts = json.loads((OUTPUT_DIR / "posts.json").read_text())

    plan: list[dict] = []
    for post in posts:
        slot = post.get("scheduled_slot") or "midday"
        schedule_iso = slot_to_iso_utc(slot, sched_cfg["slots"], sched_cfg["timezone"])
        caption = _format_caption(post)
        media_path = post.get("media_path")

        targets = []
        for channel in channels:
            integration_id = integrations.get(channel)
            if not integration_id:
                print(f"[dispatch] skip {channel}: no integration id configured")
                continue
            targets.append({"channel": channel, "integration_id": integration_id})

        plan.append(
            {
                "angle_id": post.get("angle_id"),
                "slot": slot,
                "schedule_iso": schedule_iso,
                "caption_preview": caption[:160] + ("…" if len(caption) > 160 else ""),
                "media_path": media_path,
                "targets": targets,
            }
        )

    print(json.dumps(plan, indent=2, ensure_ascii=False))

    if not args.live:
        print("\n[dispatch] DRY RUN — pass --live to actually schedule.")
        return 0

    # Live mode: upload media (once per post) then create one scheduled post per channel.
    for i, post in enumerate(posts):
        slot = post.get("scheduled_slot") or "midday"
        schedule_iso = slot_to_iso_utc(slot, sched_cfg["slots"], sched_cfg["timezone"])
        caption = _format_caption(post)
        media_path = post.get("media_path")

        if not media_path or not Path(media_path).exists():
            print(f"[dispatch] post {i}: no media at {media_path!r}, skipping")
            continue

        media_obj = postiz_client.upload(Path(media_path))
        media = [media_obj]
        print(f"[dispatch] post {i}: uploaded {media_path} → {media_obj.get('id')}")

        for channel in channels:
            integration_id = integrations.get(channel)
            if not integration_id:
                continue
            try:
                result = postiz_client.create_scheduled_post(
                    integration_id=integration_id,
                    caption=caption,
                    media=media,
                    schedule_iso=schedule_iso,
                )
                print(f"[dispatch] post {i} → {channel} @ {schedule_iso} : {result.get('id') or 'ok'}")
            except postiz_client.PostizError as e:
                print(f"[dispatch] post {i} → {channel} FAILED: {e}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
