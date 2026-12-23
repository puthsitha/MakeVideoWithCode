"""
Pack minimal Topic 30 (Season 3 Finale) audio bundle for fast Hybrid Colab T4 CUDA VoxCPM2 TTS:
  - generate_vo.py
  - ref_bubu_chavchet_mono.wav, ref_dudu_khunneary_mono.wav
  - sfx_assets/: bubu_duriduri.wav, dudu.wav, anime-wow-sound.mp3, children-yaysound.mp3, click.mp3
"""

from __future__ import annotations

import subprocess
import tarfile
from pathlib import Path

TOPIC_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOPIC_DIR.parents[3]
OUT_DIR = TOPIC_DIR / "output"
BUNDLE_PATH = OUT_DIR / "topic30_tts_bundle.tar.gz"
FFMPEG = "/opt/homebrew/bin/ffmpeg"

BUBU_SFX = ["bubu_duriduri.wav", "dudu.wav"]
MEME_SFX = ["anime-wow-sound.mp3", "children-yaysound.mp3", "click.mp3"]


def ensure_mono_refs() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, rel in [
        ("ref_bubu_chavchet_mono.wav", "assets/voices/stories/chavchet_male.wav"),
        ("ref_dudu_khunneary_mono.wav", "assets/voices/stories/khunneary_female.wav"),
    ]:
        dst = OUT_DIR / name
        if not dst.exists():
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(ROOT_DIR / rel), "-ac", "1", "-ar", "24000", "-t", "14", str(dst),
            ])


def build_bundle() -> Path:
    ensure_mono_refs()
    with tarfile.open(BUNDLE_PATH, "w:gz") as tf:
        tf.add(TOPIC_DIR / "generate_vo.py", arcname="generate_vo.py")
        for ref in ("ref_bubu_chavchet_mono.wav", "ref_dudu_khunneary_mono.wav"):
            tf.add(OUT_DIR / ref, arcname=f"output/{ref}")
        for s in BUBU_SFX:
            p = ROOT_DIR / "assets/voices/bubududu" / s
            if p.exists():
                tf.add(p, arcname=f"sfx_assets/{s}")
        for s in MEME_SFX:
            p = ROOT_DIR / "assets/sound_meme" / s
            if p.exists():
                tf.add(p, arcname=f"sfx_assets/{s}")
    mb = BUNDLE_PATH.stat().st_size / (1024 * 1024)
    print(f"[BUNDLE] Packed {BUNDLE_PATH} ({mb:.2f} MB)")
    return BUNDLE_PATH


if __name__ == "__main__":
    build_bundle()
