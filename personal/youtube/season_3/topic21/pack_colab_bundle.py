"""
Pack local Topic 21 Bubu & Dudu assets (pre-baked CoreText Khmer PNGs, scene art,
voice reference mono WAVs, selective BubuDudu SFX, and scripts) into a compact tarball
for fast upload to Google Colab T4 GPU.
"""

from __future__ import annotations

import subprocess
import tarfile
from pathlib import Path

TOPIC_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOPIC_DIR.parents[3]
OUT_DIR = TOPIC_DIR / "output"
BUNDLE_PATH = OUT_DIR / "topic21_colab_bundle.tar.gz"
FFMPEG = "/opt/homebrew/bin/ffmpeg"

SCENE_FILES = [
    "scene_00_hook.jpg",
    "scene_01_salary_raise.jpg",
    "scene_02_cost_creeps.jpg",
    "scene_04_empty_jar_shock.jpg",
    "scene_05_bubu_secret.jpg",
    "scene_06_keep_old_level.jpg",
    "scene_07_pay_yourself.jpg",
    "scene_08_real_freedom.jpg",
    "scene_09_outro.jpg",
]
SFX_FILES = ["bubu_ataaata.wav", "dudu.wav"]


def ensure_mono_refs() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, rel in [
        ("ref_bubu_chavchet_mono.wav", "assets/voices/stories/chavchet_male.wav"),
        ("ref_dudu_khunneary_mono.wav", "assets/voices/stories/khunneary_female.wav"),
    ]:
        dst = OUT_DIR / name
        if not dst.exists():
            src = ROOT_DIR / rel
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(src), "-ac", "1", "-ar", "24000", "-t", "14", str(dst),
            ])


def build_bundle() -> Path:
    ensure_mono_refs()
    text_cache = OUT_DIR / "text_cache"
    if not text_cache.exists() or not any(text_cache.glob("*.png")):
        raise RuntimeError("Missing output/text_cache/*.png! Render QA previews on macOS first.")

    with tarfile.open(BUNDLE_PATH, "w:gz") as tf:
        for py in ("engine_matcha_boba.py", "scenes.py", "generate_vo.py", "render_1080p.py"):
            tf.add(TOPIC_DIR / py, arcname=py)
        for png in sorted(text_cache.glob("*.png")):
            tf.add(png, arcname=f"output/text_cache/{png.name}")
        for ref in ("ref_bubu_chavchet_mono.wav", "ref_dudu_khunneary_mono.wav"):
            tf.add(OUT_DIR / ref, arcname=f"output/{ref}")
        for sname in SCENE_FILES:
            p = ROOT_DIR / "personal/reels/season_3/topic21/topic21_scenes" / sname
            if p.exists():
                tf.add(p, arcname=f"scene_art/{sname}")
        couple = ROOT_DIR / "personal/reels/season_3/character_sheets/khmer_reel_bubududu_couple_sheet.jpg"
        if couple.exists():
            tf.add(couple, arcname="scene_art/khmer_reel_bubududu_couple_sheet.jpg")
        for sfx in SFX_FILES:
            p = ROOT_DIR / "assets/voices/bubududu" / sfx
            if p.exists():
                tf.add(p, arcname=f"bubududu_sfx/{sfx}")

    mb = BUNDLE_PATH.stat().st_size / (1024 * 1024)
    print(f"[BUNDLE] Packed {BUNDLE_PATH} ({mb:.2f} MB)")
    return BUNDLE_PATH


if __name__ == "__main__":
    build_bundle()
