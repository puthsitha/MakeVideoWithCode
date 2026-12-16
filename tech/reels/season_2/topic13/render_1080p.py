from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ID = "topic13"
TOPIC_DIR = Path(__file__).resolve().parent
SEASON_DIR = TOPIC_DIR.parent
if str(SEASON_DIR) not in sys.path:
    sys.path.insert(0, str(SEASON_DIR))

from _core.episodes_catalog import EPISODES
from _core.themes import THEMES
from _core.reel_engine import render_reel_video

if __name__ == "__main__":
    preview = "--preview-only" in sys.argv
    render_reel_video(EPISODES[TOPIC_ID], THEMES[TOPIC_ID], TOPIC_DIR / "output", preview_only=preview)
