"""
Render 1080x1350 (4:5, 30fps) Top 10 EP2 Master Video + Thumbnails + Topic Metadata
Location: 404_channel/top10/ep02_2026_khmer_hiphop_albums_revival/render_1080p.py
"""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from top10_engine import render_top10_video
from top10_metadata import generate_top10_metadata
from top10_thumbnail import generate_top10_thumbnails

if __name__ == "__main__":
    render_top10_video(EP_DIR)
    generate_top10_thumbnails(EP_DIR)
    generate_top10_metadata(EP_DIR)
