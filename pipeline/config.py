"""Load niche config and provide an OUTPUT_DIR helper."""

from __future__ import annotations

from pathlib import Path

import yaml
from dotenv import load_dotenv


load_dotenv()

ROOT = Path(__file__).parent.parent
CONFIG_PATH = ROOT / "config" / "niche.yaml"
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)
