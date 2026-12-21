"""
Generate Dual-Host Khmer Reaction VO, Master Audio (-16 LUFS), and Subtitles for EP2
Location: 404_channel/reaction/ep02_kodot_mekong_poetry/generate_vo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from reaction_audio import build_episode_audio

if __name__ == "__main__":
    reuse_vo = "--reuse-vo" in sys.argv
    build_episode_audio(EP_DIR, reuse_vo=reuse_vo)
