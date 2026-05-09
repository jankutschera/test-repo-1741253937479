"""Thin wrapper around the Anthropic SDK with prompt caching for the system prompt."""

from __future__ import annotations

import json
import os
from pathlib import Path

from anthropic import Anthropic


MODEL = "claude-sonnet-4-6"
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8")


def call_json(
    system_prompt: str,
    user_message: str,
    max_tokens: int = 4000,
) -> dict:
    """Call Claude and parse JSON from the response.

    The system prompt is sent with cache_control so repeated calls within 5
    minutes hit the prompt cache.
    """
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    resp = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=[
            {
                "type": "text",
                "text": system_prompt,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": user_message + "\n\nRespond with valid JSON only, no prose, no markdown fences.",
            }
        ],
    )
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    return json.loads(text)
