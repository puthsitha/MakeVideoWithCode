from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ID = "topic16"
TOPIC_DIR = Path(__file__).resolve().parent
SEASON_DIR = TOPIC_DIR.parent
if str(SEASON_DIR) not in sys.path:
    sys.path.insert(0, str(SEASON_DIR))

from _core.episodes_catalog import EPISODES
from _core.themes import THEMES
from _core.reel_audio import build_reel_audio

if __name__ == "__main__":
    force = "--force" in sys.argv
    build_reel_audio(EPISODES[TOPIC_ID], THEMES[TOPIC_ID], TOPIC_DIR / "output", force_tts=force)
