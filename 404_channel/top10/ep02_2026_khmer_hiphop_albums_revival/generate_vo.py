"""
Generate Dual-Host Top 10 Countdown VO, Per-Album BGM Instrument Master Audio (-16 LUFS), and Subtitles
Location: 404_channel/top10/ep02_2026_khmer_hiphop_albums_revival/generate_vo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from top10_audio import build_top10_audio

if __name__ == "__main__":
    reuse_vo = "--reuse-vo" in sys.argv
    build_top10_audio(EP_DIR, reuse_vo=reuse_vo)
