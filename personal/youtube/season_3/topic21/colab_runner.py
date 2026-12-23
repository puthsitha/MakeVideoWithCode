"""
Remote Runner for Google Colab T4 GPU (`colab exec -s bubu-t4 -f colab_runner.py`).
Performs:
  1. Verifies CUDA T4 GPU availability
  2. Extracts `/content/topic21_colab_bundle.tar.gz` into `/content/topic21/`
  3. Runs CUDA `VoxCPM2` zero-shot Khmer TTS + selective BubuDudu SFX + `-16 LUFS` mastering
  4. Renders Full HD `1920x1080 @ 30fps` MP4 using `h264_nvenc` (with `libx264` fallback)
  5. Packs all outputs into `/content/topic21_colab_outputs.tar.gz` for download
"""

from __future__ import annotations

import os
import subprocess
import sys
import tarfile
from pathlib import Path

WORK_DIR = Path("/content/topic21")
BUNDLE = Path("/content/topic21_colab_bundle.tar.gz")
OUT_TAR = Path("/content/topic21_colab_outputs.tar.gz")


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print(f"\n>>> {' '.join(cmd)}")
    subprocess.check_call(cmd, cwd=str(cwd) if cwd else None)


def main() -> None:
    assert BUNDLE.exists(), f"Upload {BUNDLE} first via `colab upload`"
    run(["nvidia-smi"])

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    with tarfile.open(BUNDLE, "r:gz") as tf:
        tf.extractall(WORK_DIR)
    print(f"[COLAB] Extracted bundle to {WORK_DIR}")

    # Step 1: Install VoxCPM & audio/video deps if not yet installed
    try:
        import voxcpm  # noqa: F401
        print("[COLAB] voxcpm already installed.")
    except ImportError:
        run([sys.executable, "-m", "pip", "install", "-q", "voxcpm", "soundfile", "scipy", "opencv-python-headless", "Pillow"])

    # Step 2: Run CUDA VoxCPM2 Khmer TTS + Matcha Boba Lo-Fi + selective BubuDudu SFX
    run([sys.executable, "generate_vo.py"], cwd=WORK_DIR)

    # Step 3: Render 1080p MP4 with NVENC GPU acceleration
    run([sys.executable, "render_1080p.py"], cwd=WORK_DIR)

    # Step 4: Pack outputs for single-file download
    out_dir = WORK_DIR / "output"
    keep = [
        "yt_topic21_lifestyle_inflation_1080p.mp4",
        "audio_master.wav",
        "vo_khmer.wav",
        "timings.json",
        "subtitles.srt",
    ]
    with tarfile.open(OUT_TAR, "w:gz") as tf:
        for name in keep:
            p = out_dir / name
            if p.exists():
                tf.add(p, arcname=name)
    mb = OUT_TAR.stat().st_size / (1024 * 1024)
    print(f"\n[COLAB DONE] Packed {OUT_TAR} ({mb:.2f} MB) — ready for `colab download {OUT_TAR}`!")


if __name__ == "__main__":
    main()
