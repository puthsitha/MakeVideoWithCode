"""
Download Official MV for Episode 1: All3rgy ft. Songha & Khat Sokhim - 2000s
Location: 404_channel/reaction/ep01_all3rgy_2000s/download_mv.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
ROOT_DIR = EP_DIR.parents[2]
OUT_DIR = EP_DIR / "output"
MV_PATH = OUT_DIR / "source_mv.mp4"
FRAMES_DIR = OUT_DIR / "mv_frames"

MV_URL = "https://www.youtube.com/watch?v=67-OP3hpCew"
YTDLP = str(ROOT_DIR / ".venv" / "bin" / "yt-dlp")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"

KEY_FRAMES = {
    "01_flower_intro.png": 2.0,
    "02_night_street.png": 42.0,
    "03_khat_sokhim.png": 89.0,
    "04_all3rgy_rap.png": 127.0,
    "05_rain_climax.png": 156.0,
    "06_finale_trio.png": 192.0,
    "07_band_jam.png": 198.0,
    "08_songha_stage.png": 174.0,
}


def download_mv(force: bool = False) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if MV_PATH.exists() and MV_PATH.stat().st_size > 1_000_000 and not force:
        print(f"[OK] Source MV already exists: {MV_PATH}")
    else:
        node_bin = shutil.which("node")
        cmd = [
            YTDLP,
            "--compat-options",
            "no-certifi",
            "--no-playlist",
            "--ffmpeg-location",
            str(Path(FFMPEG).parent),
            "-f",
            "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/best[ext=mp4]/best",
            "--merge-output-format",
            "mp4",
            "--write-thumbnail",
            "--convert-thumbnails",
            "png",
            "-o",
            str(OUT_DIR / "source_mv.%(ext)s"),
        ]
        if node_bin:
            cmd.extend(["--js-runtimes", f"node:{node_bin}"])
        cmd.append(MV_URL)

        print(f"[DOWNLOAD] Fetching {MV_URL} -> {MV_PATH}")
        subprocess.check_call(cmd)

    if not MV_PATH.exists():
        raise FileNotFoundError(f"Expected downloaded MV at {MV_PATH}")

    # Extract crisp key frames for thumbnail & inspection
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    for fname, ts in KEY_FRAMES.items():
        out_png = FRAMES_DIR / fname
        subprocess.check_call([
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-ss", f"{ts:.2f}",
            "-i", str(MV_PATH),
            "-frames:v", "1",
            "-q:v", "2",
            str(out_png),
        ])
    print(f"[FRAMES] Extracted {len(KEY_FRAMES)} key frames -> {FRAMES_DIR}")
    return MV_PATH


if __name__ == "__main__":
    force = "--force" in sys.argv
    mv = download_mv(force=force)
    subprocess.check_call([
        FFPROBE, "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate",
        "-of", "default=noprint_wrappers=1",
        str(mv),
    ])
