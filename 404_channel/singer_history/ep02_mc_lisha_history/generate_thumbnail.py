"""Generate YouTube 16:9 & Reels 4:5 Thumbnails + verify chapter card bounds for ep02_mc_lisha_history."""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from history_engine import verify_poster_layouts
from history_thumbnail import generate_history_thumbnails


def main() -> None:
    generate_history_thumbnails(EP_DIR)
    verify_poster_layouts(EP_DIR, preview_out_dir=EP_DIR / "output" / "card_previews")


if __name__ == "__main__":
    main()
