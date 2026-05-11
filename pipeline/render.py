"""Step 4: render an MP4 per post.

For each angle's script:
1. Flux image per script segment (visual_direction → prompt + brand_style suffix)
2. ElevenLabs TTS over the concatenated voiceover
3. ffmpeg stitches images + on_screen_text + audio → output/media/post_<id>.mp4

Writes `output/posts.json` in place with a `media_path` field per post.
"""

from __future__ import annotations

import json
from pathlib import Path

from pipeline import elevenlabs_client, replicate_client, video_assemble
from pipeline.config import OUTPUT_DIR, load_config


MEDIA_DIR = OUTPUT_DIR / "media"


def _flux_prompt(visual_direction: str, brand_style: str) -> str:
    return f"{visual_direction.strip()}. {brand_style.strip()}"


def render_one(angle: dict, script: dict, cfg: dict) -> Path:
    angle_id = angle["id"]
    work_dir = MEDIA_DIR / f"angle_{angle_id}"
    work_dir.mkdir(parents=True, exist_ok=True)

    vcfg = cfg["visuals"]
    voice_cfg = cfg["voice"]
    seed_base = int(vcfg.get("seed_base", 0))

    # 1. Images per segment
    segments_render = []
    for i, seg in enumerate(script.get("script", [])):
        prompt = _flux_prompt(seg.get("visual_direction", ""), vcfg["brand_style"])
        seed = seed_base + angle_id * 10 + i  # deterministic, per-angle consistent
        print(f"[render] angle {angle_id} seg {i}: flux …")
        url = replicate_client.generate_image(
            model=vcfg["flux_model"],
            prompt=prompt,
            width=vcfg.get("width", 1080),
            height=vcfg.get("height", 1920),
            seed=seed,
        )
        img_path = work_dir / f"seg_{i:02d}.png"
        replicate_client.download(url, str(img_path))

        start, end = video_assemble.parse_timestamp(seg.get("timestamp", "0-0s"))
        duration = max(0.5, end - start)
        segments_render.append(
            {
                "image_path": img_path,
                "duration_seconds": duration,
                "on_screen_text": seg.get("on_screen_text", ""),
            }
        )

    # 2. Voiceover — concatenate every segment's VO and synth as one file
    vo_text = " ".join(
        (seg.get("voiceover") or "").strip() for seg in script.get("script", [])
    ).strip()
    print(f"[render] angle {angle_id}: TTS ({len(vo_text)} chars) …")
    audio = elevenlabs_client.synthesize(
        text=vo_text,
        voice_id=voice_cfg["elevenlabs_voice_id"],
        model_id=voice_cfg.get("model_id", "eleven_turbo_v2_5"),
        stability=voice_cfg.get("stability", 0.5),
        similarity_boost=voice_cfg.get("similarity_boost", 0.75),
    )
    audio_path = work_dir / "voiceover.mp3"
    audio_path.write_bytes(audio)

    # 3. Assemble
    output_mp4 = MEDIA_DIR / f"post_{angle_id}.mp4"
    print(f"[render] angle {angle_id}: ffmpeg assemble …")
    video_assemble.assemble(
        segments=segments_render,
        voiceover_path=audio_path,
        output_path=output_mp4,
        width=vcfg.get("width", 1080),
        height=vcfg.get("height", 1920),
    )
    print(f"[render] angle {angle_id} → {output_mp4}")
    return output_mp4


def main() -> None:
    cfg = load_config()
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)

    angles = json.loads((OUTPUT_DIR / "angles.json").read_text())["angles"]
    scripts = json.loads((OUTPUT_DIR / "scripts.json").read_text())
    posts = json.loads((OUTPUT_DIR / "posts.json").read_text())

    for i, angle in enumerate(angles):
        if i >= len(scripts) or i >= len(posts):
            break
        try:
            mp4 = render_one(angle, scripts[i], cfg)
            posts[i]["media_path"] = str(mp4)
        except Exception as e:
            print(f"[render] angle {angle['id']} FAILED: {e}")
            posts[i]["media_path"] = None
            posts[i]["render_error"] = str(e)

    (OUTPUT_DIR / "posts.json").write_text(json.dumps(posts, indent=2, ensure_ascii=False))
    print(f"[render] updated output/posts.json with media_path for {len(posts)} posts")


if __name__ == "__main__":
    main()
