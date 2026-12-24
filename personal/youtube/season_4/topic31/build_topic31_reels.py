"""
Build all 4 Standalone Micro-Reels for Season 4 Topic #31:
  - topic31_reel_a_1080x1920.mp4 (Survival Clock Check)
  - topic31_reel_b_1080x1920.mp4 (3 Mistakes in a Slow Economy)
  - topic31_reel_c_1080x1920.mp4 (Shelter • Core • Reserve)
  - topic31_reel_d_1080x1920.mp4 (4-Step Checklist & Topic #32 Tease)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_core"))
from season4_reel_engine import render_topic_reels

if __name__ == "__main__":
    render_topic_reels(31)
