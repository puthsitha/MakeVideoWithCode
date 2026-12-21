"""
Render Final 1080x1350 (4:5, 30fps) Reaction Video & Publishing Metadata for EP2
Location: 404_channel/reaction/ep02_kodot_mekong_poetry/render_1080p.py
"""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from reaction_engine import render_reaction_video
from reaction_metadata import generate_metadata
from reaction_thumbnail import generate_thumbnails

if __name__ == "__main__":
    render_reaction_video(EP_DIR)
    generate_thumbnails(EP_DIR)
    generate_metadata(EP_DIR)
