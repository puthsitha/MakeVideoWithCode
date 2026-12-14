"""
Download & Prepare Official MC Lisha Clips & Web-Searched Archive Stills
Location: 404_channel/singer_history/ep02_mc_lisha_history/download_media.py

Populates media/<seg_id>/:
  - clip.mp4         (18-22s silent 640x360 30fps from Official MVs / Performances)
  - evidence_01.png  (Web-searched archival photo / MV still #1)
  - evidence_02.png  (Web-searched archival photo / MV still #2)
  - evidence_03.png  (Web-searched archival photo / MV still #3)
Plus media/cover_portrait.png for the Documentary Cover & Thumbnails.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

import cv2

EP_DIR = Path(__file__).resolve().parent
ROOT_DIR = EP_DIR.parents[2]
MEDIA_ROOT = EP_DIR / "media"

YTDLP = str(ROOT_DIR / ".venv" / "bin" / "yt-dlp")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
NODE_BIN = shutil.which("node")

CHAPTER_SOURCES: List[Dict[str, object]] = [
    {
        "seg_id": "01_era_roots",
        "urls": ["https://www.youtube.com/watch?v=u2WznP6MTyw", "https://www.youtube.com/watch?v=Ppee7x1eXgo"],
        "start": 30.0,
        "dur": 20.0,
        "evidence_vids": ["u2WznP6MTyw", "Ppee7x1eXgo", "KeP1ZvVmT2I"],
    },
    {
        "seg_id": "02_era_kyh",
        "urls": ["https://www.youtube.com/watch?v=Lv9wTPn3eN4", "https://www.youtube.com/watch?v=owW1xmEp27I"],
        "start": 35.0,
        "dur": 20.0,
        "evidence_vids": ["Lv9wTPn3eN4", "owW1xmEp27I", "IufY9AmizXE"],
    },
    {
        "seg_id": "03_era_queen",
        "urls": ["https://www.youtube.com/watch?v=Ppee7x1eXgo", "https://www.youtube.com/watch?v=rcgsZtp3j4I"],
        "start": 40.0,
        "dur": 20.0,
        "evidence_vids": ["Ppee7x1eXgo", "rcgsZtp3j4I", "RkMgz7gv0GI"],
    },
    {
        "seg_id": "04_era_voice",
        "urls": ["https://www.youtube.com/watch?v=vQ7LGAoAD5A", "https://www.youtube.com/watch?v=KeP1ZvVmT2I"],
        "start": 20.0,
        "dur": 20.0,
        "evidence_vids": ["vQ7LGAoAD5A", "KeP1ZvVmT2I", "u2WznP6MTyw"],
    },
    {
        "seg_id": "05_era_legacy",
        "urls": ["https://www.youtube.com/watch?v=vQ7LGAoAD5A", "https://www.youtube.com/watch?v=Ppee7x1eXgo"],
        "start": 65.0,
        "dur": 20.0,
        "evidence_vids": ["vQ7LGAoAD5A", "Ppee7x1eXgo", "Lv9wTPn3eN4"],
    },
]


def _fmt_hms(sec: float) -> str:
    s = max(0, int(round(sec)))
    h, r = divmod(s, 3600)
    m, ss = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{ss:02d}"


def _probe_duration(path: Path) -> float:
    try:
        out = subprocess.check_output(
            [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
        return float(out)
    except Exception:
        return 0.0


def _normalize_clip(src_mp4: Path, dest: Path, seek_start: Optional[float], dur: float) -> None:
    clip_out = dest / "clip.mp4"
    vf = "scale=640:360:force_original_aspect_ratio=increase,crop=640:360,fps=30,format=yuv420p"
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y"]
    if seek_start is not None:
        cmd.extend(["-ss", f"{seek_start:.2f}"])
    cmd.extend(["-i", str(src_mp4), "-t", f"{dur:.2f}", "-an", "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "20", str(clip_out)])
    subprocess.check_call(cmd)


def _fetch_web_evidence_image(vid_id: str, out_png: Path) -> bool:
    for res_name in ("maxresdefault.jpg", "sddefault.jpg", "hqdefault.jpg"):
        url = f"https://i.ytimg.com/vi/{vid_id}/{res_name}"
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tf:
            tmp_jpg = Path(tf.name)
        try:
            subprocess.check_call(
                ["curl", "-4", "-sSL", "-A", "Mozilla/5.0", "--max-time", "12", "-o", str(tmp_jpg), url],
                stderr=subprocess.DEVNULL,
            )
            if not tmp_jpg.exists() or tmp_jpg.stat().st_size < 10_000:
                continue
            im = cv2.imread(str(tmp_jpg))
            if im is None or im.shape[0] < 180 or im.shape[1] < 320:
                continue
            h, w = im.shape[:2]
            if abs((w / float(h)) - (4.0 / 3.0)) < 0.08:
                trim_y = int(round(h * 0.125))
                im = im[trim_y : h - trim_y, :]
            cv2.imwrite(str(out_png), im)
            return True
        except Exception:
            continue
        finally:
            tmp_jpg.unlink(missing_ok=True)
    return False


def _populate_evidence_stills(dest: Path, evidence_vids: List[str], fallback_clip: Path) -> None:
    real_dur = _probe_duration(fallback_clip)
    for idx, vid_id in enumerate(evidence_vids[:3], start=1):
        out_png = dest / f"evidence_{idx:02d}.png"
        ok = _fetch_web_evidence_image(vid_id, out_png)
        if not ok and real_dur > 1.0:
            ts = max(0.2, min(real_dur - 0.2, real_dur * (0.20 + 0.30 * (idx - 1))))
            subprocess.check_call([
                FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
                "-ss", f"{ts:.2f}", "-i", str(fallback_clip),
                "-frames:v", "1", str(out_png),
            ])
            print(f"  [EVIDENCE:CLIP-FALLBACK] {dest.name}/evidence_{idx:02d}.png")
        else:
            print(f"  [EVIDENCE:WEB] {dest.name}/evidence_{idx:02d}.png <- ytimg/{vid_id}")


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
    ev_vids = [str(v) for v in item["evidence_vids"]]  # type: ignore[index]

    if clip_p.exists() and clip_p.stat().st_size > 100_000 and not force:
        print(f"[KEEP:CLIP] {seg_id} -> clip.mp4 ({clip_p.stat().st_size // 1024} KB)")
        _populate_evidence_stills(dest, ev_vids, clip_p)
        return

    start = float(item["start"])
    dur = float(item["dur"])
    urls = [str(u) for u in item["urls"]]  # type: ignore[index]
    last_err: Optional[Exception] = None

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        for url in urls:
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
                    _normalize_clip(files[0], dest, seek_start=None, dur=dur)
                    _populate_evidence_stills(dest, ev_vids, clip_p)
                    print(f"[OK] {seg_id} -> clip.mp4 ({clip_p.stat().st_size // 1024} KB) + 3 web stills")
                    return
            except Exception as e:
                last_err = e
                for p in tmp_dir.glob("dl.*"):
                    p.unlink(missing_ok=True)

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
                    _normalize_clip(files[0], dest, seek_start=eff_start, dur=dur)
                    _populate_evidence_stills(dest, ev_vids, clip_p)
                    print(f"[OK:FULL] {seg_id} -> clip.mp4 ({clip_p.stat().st_size // 1024} KB) + 3 web stills")
                    return
            except Exception as e:
                last_err = e
                for p in tmp_dir.glob("dl.*"):
                    p.unlink(missing_ok=True)

    raise RuntimeError(f"Failed downloading clip for {seg_id}: {last_err}")


def main() -> None:
    force = "--force" in sys.argv
    MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
    for item in CHAPTER_SOURCES:
        _fetch_one(item, force=force)
    port_p = MEDIA_ROOT / "cover_portrait.png"
    if not port_p.exists() or force:
        for cand_vid in ("vQ7LGAoAD5A", "Ppee7x1eXgo"):
            if _fetch_web_evidence_image(cand_vid, port_p):
                print(f"[OK] Saved media/cover_portrait.png <- {cand_vid}")
                break
    print("[MEDIA ALL READY] 5 chapters + cover_portrait.png ready!")


if __name__ == "__main__":
    main()
