"""
Download Official MV for Reaction Episode 2: KODOT - កំណាព្យទន្លេមេគង្គ | MEKONG POETRY
Location: 404_channel/reaction/ep02_kodot_mekong_poetry/download_mv.py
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

MV_URL = "https://www.youtube.com/watch?v=9d1hD4QbgKI"
YTDLP = str(ROOT_DIR / ".venv" / "bin" / "yt-dlp")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"

INSPECTION_TIMESTAMPS = [5, 18, 31, 44, 57, 70, 83, 96, 109, 122, 135, 148, 161, 174, 187, 200]


def download_mv(force: bool = False) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if MV_PATH.exists() and MV_PATH.stat().st_size > 1_000_000 and not force:
        print(f"[OK] Source MV already exists: {MV_PATH}")
    else:
        node_bin = shutil.which("node")
        cmd = [
            YTDLP,
            "--force-ipv4",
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
            cmd.extend(["--js-runtimes", f"node:{node_bin}", "--remote-components", "ejs:github"])
        cmd.append(MV_URL)

        print(f"[DOWNLOAD] Fetching {MV_URL} -> {MV_PATH}")
        subprocess.check_call(cmd)

    if not MV_PATH.exists():
        raise FileNotFoundError(f"Expected downloaded MV at {MV_PATH}")

    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    for idx, ts in enumerate(INSPECTION_TIMESTAMPS, start=1):
        mm, ss = divmod(ts, 60)
        out_png = FRAMES_DIR / f"frame_{idx:02d}_{mm:02d}m{ss:02d}s.png"
        subprocess.check_call([
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-ss", f"{float(ts):.2f}",
            "-i", str(MV_PATH),
            "-frames:v", "1",
            "-q:v", "2",
            str(out_png),
        ])
    print(f"[FRAMES] Extracted {len(INSPECTION_TIMESTAMPS)} inspection frames -> {FRAMES_DIR}")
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
