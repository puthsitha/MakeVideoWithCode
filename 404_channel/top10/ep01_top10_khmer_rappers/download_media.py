"""
Download & Prepare Real Artist Video Clips and Evidence Stills for Top 10 Episode 1
Location: 404_channel/top10/ep01_top10_khmer_rappers/download_media.py

Populates output/artist_media/<seg_id>/:
  - clip.mp4         (16-22s silent 640x360 30fps highlight clip)
  - evidence_01.png  (20% timestamp still — artist portrait / intro frame)
  - evidence_02.png  (55% timestamp still — performance / live action)
  - evidence_03.png  (85% timestamp still — stage / activity / climax)
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

EP_DIR = Path(__file__).resolve().parent
ROOT_DIR = EP_DIR.parents[2]
MEDIA_ROOT = EP_DIR / "output" / "artist_media"
REACTION_MV = ROOT_DIR / "404_channel" / "reaction" / "ep01_all3rgy_2000s" / "output" / "source_mv.mp4"

YTDLP = str(ROOT_DIR / ".venv" / "bin" / "yt-dlp")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
NODE_BIN = shutil.which("node")

ARTIST_SOURCES: List[Dict[str, object]] = [
    {
        "seg_id": "01_rank10_norith",
        "urls": ["https://www.youtube.com/watch?v=u8E5JBZIGnY", "https://www.youtube.com/watch?v=5o50JMcxDsU"],
        "start": 35.0,
        "dur": 20.0,
    },
    {
        "seg_id": "02_rank09_songha",
        "local_src": str(REACTION_MV),
        "urls": ["https://www.youtube.com/watch?v=67-OP3hpCew"],
        "start": 118.0,
        "dur": 20.0,
    },
    {
        "seg_id": "03_rank08_ruthko",
        "urls": ["https://www.youtube.com/watch?v=E2a2IChvJ7A"],
        "start": 40.0,
        "dur": 20.0,
    },
    {
        "seg_id": "04_rank07_tepboprek",
        "urls": ["https://www.youtube.com/watch?v=z_FWcycht5o", "https://www.youtube.com/watch?v=mIAl9k7m1tI"],
        "start": 45.0,
        "dur": 20.0,
    },
    {
        "seg_id": "05_rank06_kmengkhmer",
        "urls": ["https://www.youtube.com/watch?v=omL5Libbbzg", "https://www.youtube.com/watch?v=aSrnlQWMt-k"],
        "start": 45.0,
        "dur": 20.0,
    },
    {
        "seg_id": "06_rank05_all3rgy",
        "local_src": str(REACTION_MV),
        "urls": ["https://www.youtube.com/watch?v=67-OP3hpCew"],
        "start": 190.0,
        "dur": 18.0,
    },
    {
        "seg_id": "07_rank04_gdevith",
        "urls": ["https://www.youtube.com/watch?v=GjDMBEQvKD4", "https://www.youtube.com/watch?v=33yEMlSV45w"],
        "start": 10.0,
        "dur": 20.0,
    },
    {
        "seg_id": "08_rank03_vanthan",
        "urls": ["https://www.youtube.com/watch?v=fJuJ6GW0UEk", "https://www.youtube.com/watch?v=1tApLfm6e0E"],
        "start": 50.0,
        "dur": 20.0,
    },
    {
        "seg_id": "09_rank02_poukhlaing",
        "urls": ["https://www.youtube.com/watch?v=vzAGW-OvMFI", "https://www.youtube.com/watch?v=5s-W9aW7d0o"],
        "start": 35.0,
        "dur": 20.0,
    },
    {
        "seg_id": "10_rank01_vannda",
        "urls": ["https://www.youtube.com/watch?v=rvje5oblrLw"],
        "start": 60.0,
        "dur": 22.0,
    },
]


def _fmt_hms(sec: float) -> str:
    s = max(0, int(round(sec)))
    mm, ss = divmod(s, 60)
    hh, mm = divmod(mm, 60)
    return f"{hh:02d}:{mm:02d}:{ss:02d}"


def _probe_duration(path: Path) -> float:
    try:
        out = subprocess.check_output([
            FFPROBE, "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ], text=True).strip()
        return max(0.0, float(out))
    except Exception:
        return 0.0


def _normalize_clip_and_stills(raw_src: Path, dest_dir: Path, seek_start: Optional[float], dur: float) -> None:
    clip_out = dest_dir / "clip.mp4"
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y"]
    if seek_start is not None:
        cmd.extend(["-ss", f"{seek_start:.2f}", "-t", f"{dur:.2f}"])
    else:
        cmd.extend(["-t", f"{dur:.2f}"])
    cmd.extend([
        "-i", str(raw_src),
        "-an",
        "-vf", "scale=640:360:force_original_aspect_ratio=increase,crop=640:360,fps=30",
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
        str(clip_out),
    ])
    subprocess.check_call(cmd)

    real_dur = _probe_duration(clip_out)
    if real_dur < 1.0:
        raise RuntimeError(f"Normalized clip too short ({real_dur:.2f}s): {clip_out}")

    for idx, frac in enumerate((0.20, 0.55, 0.85), start=1):
        ts = max(0.2, min(real_dur - 0.2, real_dur * frac))
        out_png = dest_dir / f"evidence_{idx:02d}.png"
        subprocess.check_call([
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-ss", f"{ts:.2f}",
            "-i", str(clip_out),
            "-frames:v", "1",
            str(out_png),
        ])


def _ytdlp_base_cmd() -> List[str]:
    cmd = [
        YTDLP,
        "--force-ipv4",
        "--compat-options", "no-certifi",
        "--no-playlist",
        "--ffmpeg-location", str(Path(FFMPEG).parent),
    ]
    if NODE_BIN:
        cmd.extend(["--js-runtimes", f"node:{NODE_BIN}"])
    return cmd


def _fetch_one(item: Dict[str, object], force: bool = False) -> None:
    seg_id = str(item["seg_id"])
    dest = MEDIA_ROOT / seg_id
    dest.mkdir(parents=True, exist_ok=True)
    clip_p = dest / "clip.mp4"
    stills = [dest / f"evidence_{i:02d}.png" for i in range(1, 4)]
    if not force and clip_p.exists() and clip_p.stat().st_size > 100_000 and all(s.exists() for s in stills):
        print(f"[SKIP] {seg_id} already cached ({clip_p.stat().st_size // 1024} KB)")
        return

    start = float(item["start"])
    dur = float(item["dur"])
    local_src = item.get("local_src")
    if local_src and Path(str(local_src)).exists():
        print(f"[LOCAL] {seg_id} <- {Path(str(local_src)).name} [{start:.0f}s..{start+dur:.0f}s]")
        _normalize_clip_and_stills(Path(str(local_src)), dest, seek_start=start, dur=dur)
        return

    urls = [str(u) for u in item["urls"]]  # type: ignore[index]
    last_err: Optional[Exception] = None
    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        for url in urls:
            # Try fast section download first
            sec_spec = f"*{_fmt_hms(start)}-{_fmt_hms(start + dur)}"
            out_tpl = str(tmp_dir / "dl.%(ext)s")
            try:
                print(f"[YTDLP:SEC] {seg_id} <- {url} ({sec_spec})")
                cmd = _ytdlp_base_cmd() + [
                    "-f", "bv*[height<=720][ext=mp4]/bv*[height<=720]/best[height<=720]/best",
                    "--download-sections", sec_spec,
                    "--force-keyframes-at-cuts",
                    "--merge-output-format", "mp4",
                    "-o", out_tpl,
                    url,
                ]
                subprocess.check_call(cmd, timeout=90)
                files = sorted(tmp_dir.glob("dl.*"))
                if files and files[0].stat().st_size > 20_000:
                    _normalize_clip_and_stills(files[0], dest, seek_start=None, dur=dur)
                    print(f"[OK] {seg_id} -> clip.mp4 ({clip_p.stat().st_size // 1024} KB) + 3 stills")
                    return
            except Exception as e:
                last_err = e
                for p in tmp_dir.glob("dl.*"):
                    p.unlink(missing_ok=True)

            # Fallback: download <=480p full video then slice cleanly with ffmpeg
            try:
                print(f"[YTDLP:FULL] {seg_id} <- {url} (<=480p fallback)")
                cmd = _ytdlp_base_cmd() + [
                    "-f", "bv*[height<=480][ext=mp4]/best[height<=480][ext=mp4]/best[height<=480]/best",
                    "--merge-output-format", "mp4",
                    "-o", out_tpl,
                    url,
                ]
                subprocess.check_call(cmd, timeout=140)
                files = sorted(tmp_dir.glob("dl.*"))
                if files and files[0].stat().st_size > 50_000:
                    full_dur = _probe_duration(files[0])
                    eff_start = min(start, max(0.0, full_dur - dur - 1.0)) if full_dur > 0 else 0.0
                    _normalize_clip_and_stills(files[0], dest, seek_start=eff_start, dur=dur)
                    print(f"[OK] {seg_id} (fallback) -> clip.mp4 ({clip_p.stat().st_size // 1024} KB) + 3 stills")
                    return
            except Exception as e2:
                last_err = e2
                for p in tmp_dir.glob("dl.*"):
                    p.unlink(missing_ok=True)

    raise RuntimeError(f"Failed fetching media for {seg_id}: {last_err}")


def download_all(force: bool = False) -> None:
    MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
    ok_cnt = 0
    for item in ARTIST_SOURCES:
        try:
            _fetch_one(item, force=force)
            ok_cnt += 1
        except Exception as e:
            print(f"[ERROR] {item['seg_id']}: {e}")
    print(f"\n[MEDIA SUMMARY] {ok_cnt}/{len(ARTIST_SOURCES)} artist packs ready in {MEDIA_ROOT}")
    if ok_cnt < 8:
        raise RuntimeError(f"Too many artist media downloads failed ({ok_cnt}/{len(ARTIST_SOURCES)})")


if __name__ == "__main__":
    download_all(force="--force" in sys.argv)
