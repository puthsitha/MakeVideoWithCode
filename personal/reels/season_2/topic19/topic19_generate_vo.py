"""Topic 19 Khmer Voiceover Generator (personal/reels/season_2/topic19)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_core"))
from season2_engine import generate_topic_vo

if __name__ == "__main__":
    generate_topic_vo(19)
