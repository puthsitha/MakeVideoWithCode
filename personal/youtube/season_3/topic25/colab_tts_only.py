"""
TTS-Only Runner for Google Colab T4 GPU (Hybrid Workflow — Topic 25).
Reuses the warm `bubu-t4` VM with `voxcpm` already installed & cached!
Runs CUDA `openbmb/VoxCPM2` attached with `--timeout 900`,
mixes BubuDudu + meme + planner SFX + 90 BPM Honey Linen Lo-Fi (-16 LUFS),
then packs audio_master.wav, vo_khmer.wav, timings.json & subtitles.srt for instant download.
"""

from __future__ import annotations

import subprocess
import sys
import tarfile
from pathlib import Path

WORK_DIR = Path("/content/topic25")
BUNDLE = Path("/content/topic25_tts_bundle.tar.gz")
OUT_TAR = Path("/content/topic25_audio.tar.gz")


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print(f"\n>>> {' '.join(cmd)}", flush=True)
    subprocess.check_call(cmd, cwd=str(cwd) if cwd else None)


def main() -> None:
    assert BUNDLE.exists(), f"Missing {BUNDLE}"
    run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv"])

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    with tarfile.open(BUNDLE, "r:gz") as tf:
        tf.extractall(WORK_DIR, filter="data")

    try:
        import voxcpm  # noqa: F401
        print("[COLAB] voxcpm already installed.", flush=True)
    except ImportError:
        run([sys.executable, "-m", "pip", "install", "-q", "voxcpm", "soundfile", "scipy"])

    run([sys.executable, "-u", "generate_vo.py"], cwd=WORK_DIR)

    out_dir = WORK_DIR / "output"
    with tarfile.open(OUT_TAR, "w:gz") as tf:
        for name in ("audio_master.wav", "vo_khmer.wav", "timings.json", "subtitles.srt"):
            p = out_dir / name
            if p.exists():
                tf.add(p, arcname=name)
    mb = OUT_TAR.stat().st_size / (1024 * 1024)
    print(f"\n[COLAB_AUDIO_DONE] {OUT_TAR} ({mb:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
