"""Standalone VO + BGM + SFX + SRT generator for Tech Reels Season 1 topic10."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
CORE_DIR = TOPIC_DIR.parent / "_core"
sys.path.insert(0, str(CORE_DIR))

from episodes_catalog import EPISODES
from reel_audio import build_reel_audio
from themes import THEMES


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-tts", action="store_true")
    args = parser.parse_args()
    build_reel_audio(EPISODES["topic10"], THEMES["topic10"], TOPIC_DIR / "output", force_tts=args.force_tts)


if __name__ == "__main__":
    main()
