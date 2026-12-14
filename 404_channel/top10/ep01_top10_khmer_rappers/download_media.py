"""
Download & Prepare Official Artist Music Video Clips & Web-Searched Evidence Images
Location: 404_channel/top10/ep01_top10_khmer_rappers/download_media.py

Populates output/artist_media/<seg_id>/:
  - clip.mp4         (18-22s silent 640x360 30fps strictly from Official Music Videos)
  - evidence_01.png  (Web-searched official artist / coach / milestone visual #1)
  - evidence_02.png  (Web-searched official artist / live / crew visual #2)
  - evidence_03.png  (Web-searched official artist / stage / collab visual #3)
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
MEDIA_ROOT = EP_DIR / "output" / "artist_media"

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
        "evidence_vids": ["azEtMNLpn34", "Z3O6V5J7OtY", "5o50JMcxDsU"],
    },
    {
        "seg_id": "02_rank09_kwan",
        "urls": ["https://www.youtube.com/watch?v=oWF6ol8vtqk", "https://www.youtube.com/watch?v=eycriPX34Tk"],
        "start": 40.0,
        "dur": 20.0,
        "evidence_vids": ["Yvw5LaQEcm0", "HAm3B3fX7VY", "pMnsFAvifSI"],
    },
    {
        "seg_id": "03_rank08_ruthko",
        "urls": ["https://www.youtube.com/watch?v=guoJDZgTClw", "https://www.youtube.com/watch?v=b_6yLdDuj90"],
        "start": 50.0,
        "dur": 20.0,
        "evidence_vids": ["oOxby9iOFL4", "moHuzlTW2iY", "b_6yLdDuj90"],
    },
    {
        "seg_id": "04_rank07_tepboprek",
        "urls": ["https://www.youtube.com/watch?v=1cIvuxv30S4", "https://www.youtube.com/watch?v=bXijjlkJiu4"],
        "start": 55.0,
        "dur": 20.0,
        "evidence_vids": ["1cIvuxv30S4", "bXijjlkJiu4", "mIAl9k7m1tI"],
    },
    {
        "seg_id": "05_rank06_kmengkhmer",
        "urls": ["https://www.youtube.com/watch?v=W1p6ucDkkOA", "https://www.youtube.com/watch?v=cluVtVRzrAU"],
        "start": 50.0,
        "dur": 20.0,
        "evidence_vids": ["W1p6ucDkkOA", "ddhHqxTg-54", "cluVtVRzrAU"],
    },
    {
        "seg_id": "06_rank05_lacima",
        "urls": ["https://www.youtube.com/watch?v=YXgmibQkH5g", "https://www.youtube.com/watch?v=GgWf8IHCc0A"],
        "start": 55.0,
        "dur": 20.0,
        "evidence_vids": ["YXgmibQkH5g", "GgWf8IHCc0A", "VY_hRYGaEEs"],
    },
    {
        "seg_id": "07_rank04_tempotris",
        "urls": ["https://www.youtube.com/watch?v=LkWC5agESy0", "https://www.youtube.com/watch?v=w6YF5IY5O6c"],
        "start": 45.0,
        "dur": 20.0,
        "evidence_vids": ["LkWC5agESy0", "w6YF5IY5O6c", "FnDUxMN_Cds"],
    },
    {
        "seg_id": "08_rank03_gmengz",
        "urls": ["https://www.youtube.com/watch?v=NpdTmurOXvk", "https://www.youtube.com/watch?v=jX5r5dMXbL8"],
        "start": 40.0,
        "dur": 20.0,
        "evidence_vids": ["NpdTmurOXvk", "jX5r5dMXbL8", "rHmnShWW848"],
    },
    {
        "seg_id": "09_rank02_gdevith",
        "urls": ["https://www.youtube.com/watch?v=nxCV_gizc_Y", "https://www.youtube.com/watch?v=4SAVpYE2t8M"],
        "start": 35.0,
        "dur": 20.0,
        "evidence_vids": ["nxCV_gizc_Y", "4SAVpYE2t8M", "Cp-ovCp53cU"],
    },
    {
        "seg_id": "10_rank01_vannda",
        "urls": ["https://www.youtube.com/watch?v=rvje5oblrLw"],
        "start": 60.0,
        "dur": 22.0,
        "evidence_vids": ["UAoI1SyWprI", "cE-tlNy_JC8", "_0uJJP7TAp0"],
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


def _normalize_clip(raw_src: Path, dest_dir: Path, seek_start: Optional[float], dur: float) -> float:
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
    return real_dur


def _fetch_web_evidence_image(vid_id: str, out_png: Path) -> bool:
    """Download highest-res web thumbnail over IPv4 and crop 4:3 black letterbox bars cleanly."""
    with tempfile.TemporaryDirectory() as td:
        tmp_jpg = Path(td) / "thumb.jpg"
        for variant in ("maxresdefault.jpg", "sddefault.jpg", "hqdefault.jpg"):
            url = f"https://i.ytimg.com/vi/{vid_id}/{variant}"
            try:
                subprocess.check_call([
                    "curl", "-4", "-fsSL", "--max-time", "12", "-o", str(tmp_jpg), url
                ], stderr=subprocess.DEVNULL)
                if not tmp_jpg.exists() or tmp_jpg.stat().st_size < 4000:
                    continue
                im = cv2.imread(str(tmp_jpg))
                if im is None or im.shape[1] < 320:
                    continue
                h, w = im.shape[:2]
                # hqdefault (480x360) and sddefault (640x480) are 4:3 with 45px/60px letterbox bars
                if abs((w / float(h)) - (4.0 / 3.0)) < 0.08:
                    trim_y = int(round(h * 0.125))
                    im = im[trim_y : h - trim_y, :]
                cv2.imwrite(str(out_png), im)
                return True
            except Exception:
                continue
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


def _fetch_one(item: Dict[str, object], force: bool = False, keep_existing_clips: bool = False) -> None:
    seg_id = str(item["seg_id"])
    dest = MEDIA_ROOT / seg_id
    dest.mkdir(parents=True, exist_ok=True)
    clip_p = dest / "clip.mp4"
    ev_vids = [str(v) for v in item["evidence_vids"]]  # type: ignore[index]

    need_clip = not (clip_p.exists() and clip_p.stat().st_size > 100_000 and (keep_existing_clips or not force))
    if not need_clip:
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
                    print(f"[OK] {seg_id} (fallback) -> clip.mp4 ({clip_p.stat().st_size // 1024} KB) + 3 web stills")
                    return
            except Exception as e2:
                last_err = e2
                for p in tmp_dir.glob("dl.*"):
                    p.unlink(missing_ok=True)

    raise RuntimeError(f"Failed fetching media for {seg_id}: {last_err}")


def download_all(force: bool = False, keep_existing_clips: bool = False) -> None:
    MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
    ok_cnt = 0
    for item in ARTIST_SOURCES:
        try:
            _fetch_one(item, force=force, keep_existing_clips=keep_existing_clips)
            ok_cnt += 1
        except Exception as e:
            print(f"[ERROR] {item['seg_id']}: {e}")
    print(f"\n[MEDIA SUMMARY] {ok_cnt}/{len(ARTIST_SOURCES)} artist packs ready in {MEDIA_ROOT}")
    if ok_cnt < 9:
        raise RuntimeError(f"Too many artist media downloads failed ({ok_cnt}/{len(ARTIST_SOURCES)})")


if __name__ == "__main__":
    force = "--force" in sys.argv
    keep_clips = "--keep-clips" in sys.argv
    download_all(force=force, keep_existing_clips=keep_clips)
