"""Topic 6 1080x1920 Reel Assembler (personal/reels/season_1/topic6)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_core"))
from season1_engine import render_topic_reel

if __name__ == "__main__":
    render_topic_reel(6)
