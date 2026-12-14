"""
Generate 404 Channel Top 10 Thumbnails (16:9 YouTube & 4:5 Reels)
Location: 404_channel/top10/ep01_top10_khmer_rappers/generate_thumbnail.py
"""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from top10_thumbnail import generate_top10_thumbnails

if __name__ == "__main__":
    generate_top10_thumbnails(EP_DIR)
