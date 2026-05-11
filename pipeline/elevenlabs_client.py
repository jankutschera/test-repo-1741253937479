"""ElevenLabs TTS — synthesize the script voiceover to MP3."""

from __future__ import annotations

import os

import httpx


ELEVEN_BASE = "https://api.elevenlabs.io/v1"


class ElevenLabsError(RuntimeError):
    pass


def _key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k:
        raise ElevenLabsError("ELEVENLABS_API_KEY not set")
    return k


def synthesize(
    text: str,
    voice_id: str,
    model_id: str = "eleven_turbo_v2_5",
    stability: float = 0.5,
    similarity_boost: float = 0.75,
    timeout: float = 90.0,
) -> bytes:
    """Return MP3 audio bytes for the given text."""
    if not text.strip():
        raise ElevenLabsError("synthesize() called with empty text")

    url = f"{ELEVEN_BASE}/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": _key(),
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": stability,
            "similarity_boost": similarity_boost,
        },
    }
    with httpx.Client(timeout=timeout) as client:
        resp = client.post(url, json=payload, headers=headers)
        if resp.status_code >= 400:
            raise ElevenLabsError(f"ElevenLabs {resp.status_code}: {resp.text[:300]}")
        return resp.content
