"""Standalone 1080x1920 Vertical Reels Thumbnail generator for Tech Reels Season 1 topic5."""
from __future__ import annotations
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
CORE_DIR = TOPIC_DIR.parent / "_core"
sys.path.insert(0, str(CORE_DIR))

from episodes_catalog import EPISODES
from reel_thumbnail import generate_reel_thumbnail
from themes import THEMES


def main() -> None:
    generate_reel_thumbnail(EPISODES["topic5"], THEMES["topic5"], TOPIC_DIR / "output")


if __name__ == "__main__":
    main()
