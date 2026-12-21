"""
Generate 404-Style Thumbnails (16:9 YouTube & 4:5 Reels) for Reaction Episode 2
Location: 404_channel/reaction/ep02_kodot_mekong_poetry/generate_thumbnail.py
"""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from reaction_thumbnail import generate_thumbnails

if __name__ == "__main__":
    generate_thumbnails(EP_DIR)
