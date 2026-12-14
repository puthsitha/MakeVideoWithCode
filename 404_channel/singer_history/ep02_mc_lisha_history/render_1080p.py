"""Render Final 4:5 1080p Documentary Master for ep02_mc_lisha_history."""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from history_engine import render_history_video
from history_metadata import generate_history_metadata
from history_thumbnail import generate_history_thumbnails


def main() -> None:
    render_history_video(EP_DIR)
    generate_history_thumbnails(EP_DIR)
    generate_history_metadata(EP_DIR)


if __name__ == "__main__":
    main()
