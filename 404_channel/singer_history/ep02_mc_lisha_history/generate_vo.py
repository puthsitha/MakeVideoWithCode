"""Generate Symmetrical Voiceovers, Documentary BGM Master, Timeline & SRT for ep02_mc_lisha_history."""

from __future__ import annotations

import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from history_audio import build_history_audio
from history_metadata import generate_history_metadata


def main() -> None:
    reuse = "--reuse" in sys.argv
    build_history_audio(EP_DIR, reuse_vo=reuse)
    generate_history_metadata(EP_DIR)


if __name__ == "__main__":
    main()
