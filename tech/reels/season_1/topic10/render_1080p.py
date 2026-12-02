"""Standalone 1080x1920 30fps Vertical Reels Renderer for Tech Reels Season 1 topic10."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
CORE_DIR = TOPIC_DIR.parent / "_core"
sys.path.insert(0, str(CORE_DIR))

from episodes_catalog import EPISODES
from reel_engine import render_reel_video
from themes import THEMES


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-only", action="store_true")
    args = parser.parse_args()
    render_reel_video(EPISODES["topic10"], THEMES["topic10"], TOPIC_DIR / "output", preview_only=args.preview_only)


if __name__ == "__main__":
    main()
