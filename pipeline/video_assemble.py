"""Assemble a vertical 9:16 MP4 from per-segment images, a voiceover MP3,
and per-segment on-screen text. Uses ffmpeg as a subprocess."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path


class FFmpegError(RuntimeError):
    pass


def _ffmpeg() -> str:
    p = shutil.which("ffmpeg")
    if not p:
        raise FFmpegError("ffmpeg not found on PATH. Install with `apt install ffmpeg` or `brew install ffmpeg`.")
    return p


def _ffprobe() -> str:
    p = shutil.which("ffprobe")
    if not p:
        raise FFmpegError("ffprobe not found on PATH")
    return p


def audio_duration(audio_path: Path) -> float:
    out = subprocess.check_output(
        [
            _ffprobe(),
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "json",
            str(audio_path),
        ]
    )
    return float(json.loads(out)["format"]["duration"])


_TS_RE = re.compile(r"(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*s")


def parse_timestamp(ts: str) -> tuple[float, float]:
    """`"2-10s"` → (2.0, 10.0). Falls back to (0, 0) on parse failure."""
    m = _TS_RE.search(ts.strip())
    if not m:
        return (0.0, 0.0)
    return float(m.group(1)), float(m.group(2))


def _escape_drawtext(s: str) -> str:
    # ffmpeg drawtext escaping: backslash, colon, comma, single-quote
    return (
        s.replace("\\", "\\\\")
         .replace(":", "\\:")
         .replace("'", "’")
         .replace(",", "\\,")
    )


def assemble(
    segments: list[dict],
    voiceover_path: Path,
    output_path: Path,
    width: int = 1080,
    height: int = 1920,
) -> Path:
    """Build the final MP4.

    `segments` is a list of {image_path, duration_seconds, on_screen_text}.
    """
    if not segments:
        raise FFmpegError("assemble() got no segments")

    total_video = sum(seg["duration_seconds"] for seg in segments)
    audio_dur = audio_duration(voiceover_path)
    # Stretch the last segment so video duration matches audio (within reason)
    delta = audio_dur - total_video
    if abs(delta) > 0.05:
        segments[-1] = {**segments[-1], "duration_seconds": max(0.5, segments[-1]["duration_seconds"] + delta)}

    # Build a concat demuxer file
    tmpdir = output_path.parent / "_assemble_tmp"
    tmpdir.mkdir(exist_ok=True)
    concat_file = tmpdir / "concat.txt"
    inputs: list[str] = []

    # Strategy: render each segment as its own .ts intermediate, then concat.
    segment_videos: list[Path] = []
    for i, seg in enumerate(segments):
        seg_video = tmpdir / f"seg_{i:02d}.mp4"
        drawtext = ""
        text = (seg.get("on_screen_text") or "").strip()
        if text:
            txt = _escape_drawtext(text)
            drawtext = (
                f",drawtext=text='{txt}'"
                f":fontsize=64:fontcolor=white:borderw=4:bordercolor=black"
                f":x=(w-text_w)/2:y=h*0.78:line_spacing=12"
            )
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height}"
            f"{drawtext}"
        )
        cmd = [
            _ffmpeg(), "-y", "-loop", "1",
            "-t", f"{seg['duration_seconds']:.3f}",
            "-i", str(seg["image_path"]),
            "-vf", vf,
            "-r", "30",
            "-pix_fmt", "yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-an",
            str(seg_video),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        segment_videos.append(seg_video)

    concat_file.write_text("".join(f"file '{v}'\n" for v in segment_videos))

    # Final mux: concat video + audio
    final_cmd = [
        _ffmpeg(), "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-i", str(voiceover_path),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(output_path),
    ]
    subprocess.run(final_cmd, check=True, capture_output=True)

    # Clean up intermediates
    for v in segment_videos:
        v.unlink(missing_ok=True)
    concat_file.unlink(missing_ok=True)
    tmpdir.rmdir()

    return output_path
