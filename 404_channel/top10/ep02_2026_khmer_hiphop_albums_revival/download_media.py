"""
Download & Prepare Official MVs, Highlight Song Clips (Audio+Video),
In-Order Track Thumbnails, and Collaborator Artist Portraits for Top 10 EP2.
Location: 404_channel/top10/ep02_2026_khmer_hiphop_albums_revival/download_media.py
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

COLLAB_VIDS: Dict[str, List[str]] = {
    "punleur": ["V5yeIpeyT_s", "0saeb4O6VTI"],
    "ranngo": ["OXZJL5lKLYs", "IvXvQwcr56w"],
    "jzeroi": ["RRkJ17MAEEo", "vT9a5Qu9b3Y"],
    "twntyten": ["HXP6GiUbaCE", "IvXvQwcr56w"],
    "toro": ["GSAwxe9D1wM", "IvXvQwcr56w"],
    "changster": ["tkaKaqYafiw", "3Ed-MUypciI"],
    "stezzy": ["ccCph_tgBNs", "tkaKaqYafiw"],
    "sunny": ["6Sn_sqfvuT4", "kKXY2E0lKpU"],
    "heng": ["cRvZ57sTk40", "cU6ZqHCUXx8"],
    "gmengz": ["v816-j4l8I8", "Gie5obE4B8M"],
    "all3rgy": ["k70tMZO8WfE", "RLGsvi9iInE"],
    "phearin": ["eEq-rJd4Ob8", "Kb4V5wEAfRQ"],
    "rakhie": ["17VqZZLfjFQ", "k70tMZO8WfE"],
    "dizzy": ["2Sp_4jy--GA", "Kb4V5wEAfRQ"],
    "hasha": ["Kb4V5wEAfRQ", "2Sp_4jy--GA"],
    "tomie": ["svQPkvd2Xj8", "cU6ZqHCUXx8"],
    "npn": ["adK5ADi1Y-U", "2Sp_4jy--GA"],
    "kingchi": ["t2LbLJUaSqU", "QcDV8NG4Jfw"],
    "teeyaa": ["GKyeB1BlUBA", "qadG_UN0eek"],
    "litianfu": ["o_m2-3QEfRk", "BrbkhzoFeF4"],
    "brossla": ["L0QvqSOfjSQ", "QcDV8NG4Jfw"],
    "juvie": ["cRvZ57sTk40", "moHuzlTW2iY"],
    "vuthea": ["1mu2F-kkxp8", "cRvZ57sTk40"],
    "socheat": ["W1p6ucDkkOA", "cRvZ57sTk40"],
    "teppiseth": ["XbgTMWxMdO4", "Xb2TUQPJ-dc"],
    "dia": ["H-ziLBzxb4E", "5s1V2ftQjKY"],
    "jady": ["e9jiU0iJ_3o", "Ro97_8TvbeI"],
    "yuuhai": ["x8Kr3aXdMNQ", "Ro97_8TvbeI"],
    "4len": ["jX5r5dMXbL8", "v816-j4l8I8"],
    "4t5": ["1UHsalMOTPs", "dqLl00yyup4"],
    "mcsey": ["_aYTQYT6V1Q", "VI_XJaLm5hg"],
}

ALBUM_SOURCES: List[Dict[str, object]] = [
    {
        "seg_id": "01_rank10_legendary",
        "urls": ["https://www.youtube.com/watch?v=0saeb4O6VTI", "https://www.youtube.com/watch?v=IvXvQwcr56w"],
        "start": 35.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=IvXvQwcr56w",
        "hl_start": 45.0,
        "hl_dur": 7.5,
        "evidence_vids": ["0saeb4O6VTI", "IvXvQwcr56w", "V5yeIpeyT_s"],
        "track_vids": ["IvXvQwcr56w", "0saeb4O6VTI", "0saeb4O6VTI", "0saeb4O6VTI", "0saeb4O6VTI", "0saeb4O6VTI"],
        "collabs": ["punleur", "ranngo", "jzeroi", "twntyten", "toro"],
    },
    {
        "seg_id": "02_rank09_starblvd",
        "urls": ["https://www.youtube.com/watch?v=vT9a5Qu9b3Y", "https://www.youtube.com/watch?v=QA59NkEAAs0"],
        "start": 35.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=vT9a5Qu9b3Y",
        "hl_start": 40.0,
        "hl_dur": 7.5,
        "evidence_vids": ["vT9a5Qu9b3Y", "QA59NkEAAs0", "eBGh0_SVcf8"],
        "track_vids": ["vT9a5Qu9b3Y", "QA59NkEAAs0", "eBGh0_SVcf8", "Lt4RxoRZKUg", "KWQKjnC0nAw"],
        "collabs": ["jzeroi"],
    },
    {
        "seg_id": "03_rank08_omega",
        "urls": ["https://www.youtube.com/watch?v=tkaKaqYafiw", "https://www.youtube.com/watch?v=3Ed-MUypciI"],
        "start": 30.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=kKXY2E0lKpU",
        "hl_start": 31.0,
        "hl_dur": 11.0,
        "evidence_vids": ["tkaKaqYafiw", "kKXY2E0lKpU", "6Sn_sqfvuT4"],
        "track_vids": ["tkaKaqYafiw", "kKXY2E0lKpU", "6Sn_sqfvuT4", "kKXY2E0lKpU", "6Sn_sqfvuT4", "3Ed-MUypciI"],
        "collabs": ["changster", "stezzy", "sunny", "heng", "gmengz"],
    },
    {
        "seg_id": "04_rank07_legacycode",
        "urls": ["https://www.youtube.com/watch?v=RLGsvi9iInE", "https://www.youtube.com/watch?v=Kb4V5wEAfRQ"],
        "start": 38.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=Kb4V5wEAfRQ",
        "hl_start": 40.0,
        "hl_dur": 8.0,
        "evidence_vids": ["RLGsvi9iInE", "Kb4V5wEAfRQ", "k70tMZO8WfE"],
        "track_vids": ["RLGsvi9iInE", "Kb4V5wEAfRQ", "k70tMZO8WfE", "eEq-rJd4Ob8", "2Sp_4jy--GA", "17VqZZLfjFQ"],
        "collabs": ["all3rgy", "phearin", "rakhie", "dizzy", "hasha", "tomie", "npn"],
    },
    {
        "seg_id": "05_rank06_93album",
        "urls": ["https://www.youtube.com/watch?v=t2LbLJUaSqU", "https://www.youtube.com/watch?v=QcDV8NG4Jfw"],
        "start": 38.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=QcDV8NG4Jfw",
        "hl_start": 42.0,
        "hl_dur": 8.0,
        "evidence_vids": ["QcDV8NG4Jfw", "BrbkhzoFeF4", "cRvZ57sTk40"],
        "track_vids": ["QcDV8NG4Jfw", "BrbkhzoFeF4", "qadG_UN0eek", "cRvZ57sTk40", "t2LbLJUaSqU", "SfQOsUbqdwI"],
        "collabs": ["kingchi", "teeyaa", "litianfu", "brossla", "npn", "punleur", "heng", "juvie", "vuthea", "socheat"],
    },
    {
        "seg_id": "06_rank05_oneshot",
        "urls": ["https://www.youtube.com/watch?v=cU6ZqHCUXx8", "https://www.youtube.com/watch?v=svQPkvd2Xj8"],
        "start": 35.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=svQPkvd2Xj8",
        "hl_start": 38.0,
        "hl_dur": 7.5,
        "evidence_vids": ["svQPkvd2Xj8", "AH_lToTGtwY", "cU6ZqHCUXx8"],
        "track_vids": ["svQPkvd2Xj8", "AH_lToTGtwY", "cU6ZqHCUXx8", "G4L5o99dgwU", "n_J4tu7jNG4", "K5wiHOrlwQk"],
        "collabs": ["tomie", "teppiseth", "changster", "heng", "dia", "npn", "rakhie"],
    },
    {
        "seg_id": "07_rank04_iiblue",
        "urls": ["https://www.youtube.com/watch?v=Ro97_8TvbeI", "https://www.youtube.com/watch?v=e9jiU0iJ_3o"],
        "start": 35.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=Ro97_8TvbeI",
        "hl_start": 42.0,
        "hl_dur": 7.5,
        "evidence_vids": ["Ro97_8TvbeI", "e9jiU0iJ_3o", "rolzPawK0aY"],
        "track_vids": ["Ro97_8TvbeI", "e9jiU0iJ_3o", "JG3WDqJsKFI", "06wEgqIVbbE", "rolzPawK0aY"],
        "collabs": ["jady", "yuuhai"],
    },
    {
        "seg_id": "08_rank03_playtowin",
        "urls": ["https://www.youtube.com/watch?v=v4rq5ttesJU", "https://www.youtube.com/watch?v=Xb2TUQPJ-dc"],
        "start": 40.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=Xb2TUQPJ-dc",
        "hl_start": 40.0,
        "hl_dur": 8.0,
        "evidence_vids": ["v4rq5ttesJU", "Xb2TUQPJ-dc", "XUh3nFtw9Zk"],
        "track_vids": ["XbgTMWxMdO4", "UdazKEoV6uE", "Xb2TUQPJ-dc", "XUh3nFtw9Zk"],
        "collabs": ["teppiseth"],
    },
    {
        "seg_id": "09_rank02_gmzway",
        "urls": ["https://www.youtube.com/watch?v=v816-j4l8I8", "https://www.youtube.com/watch?v=Gie5obE4B8M"],
        "start": 35.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=Gie5obE4B8M",
        "hl_start": 38.0,
        "hl_dur": 8.0,
        "evidence_vids": ["Gie5obE4B8M", "5s1V2ftQjKY", "pj1Vtood3E8"],
        "track_vids": ["Gie5obE4B8M", "5s1V2ftQjKY", "pj1Vtood3E8", "v816-j4l8I8", "jX5r5dMXbL8", "BKmaFkDJGjs"],
        "collabs": ["gmengz", "4len", "dia"],
    },
    {
        "seg_id": "10_rank01_4life5back",
        "urls": ["https://www.youtube.com/watch?v=dqLl00yyup4", "https://www.youtube.com/watch?v=FtvnYYThExA"],
        "start": 32.0,
        "dur": 20.0,
        "hl_url": "https://www.youtube.com/watch?v=dqLl00yyup4",
        "hl_start": 36.0,
        "hl_dur": 8.0,
        "evidence_vids": ["dqLl00yyup4", "FtvnYYThExA", "KhYSeVWv5-8"],
        "track_vids": ["dqLl00yyup4", "FtvnYYThExA", "KhYSeVWv5-8", "1UHsalMOTPs", "dqLl00yyup4", "KhYSeVWv5-8"],
        "collabs": ["4t5", "mcsey"],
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


def _ytdlp_base_cmd() -> List[str]:
    cmd = [
        YTDLP,
        "--force-ipv4",
        "--compat-options", "no-certifi",
        "--no-playlist",
        "--ffmpeg-location", str(Path(FFMPEG).parent),
    ]
    if NODE_BIN:
        cmd.extend(["--js-runtimes", f"node:{NODE_BIN}", "--remote-components", "ejs:github"])
    return cmd


def _fetch_yt_image(vid_id: str, out_png: Path) -> bool:
    """Download highest-res YouTube thumbnail over IPv4 and trim 4:3 black letterbox bars."""
    with tempfile.TemporaryDirectory() as td:
        tmp_jpg = Path(td) / "thumb.jpg"
        for variant in ("maxresdefault.jpg", "sddefault.jpg", "hqdefault.jpg"):
            url = f"https://i.ytimg.com/vi/{vid_id}/{variant}"
            try:
                subprocess.check_call(
                    ["curl", "-4", "-fsSL", "--max-time", "12", "-o", str(tmp_jpg), url],
                    stderr=subprocess.DEVNULL,
                )
                if not tmp_jpg.exists() or tmp_jpg.stat().st_size < 4000:
                    continue
                im = cv2.imread(str(tmp_jpg))
                if im is None or im.shape[1] < 320:
                    continue
                h, w = im.shape[:2]
                if abs((w / float(h)) - (4.0 / 3.0)) < 0.08:
                    trim_y = int(round(h * 0.125))
                    im = im[trim_y : h - trim_y, :]
                out_png.parent.mkdir(parents=True, exist_ok=True)
                cv2.imwrite(str(out_png), im)
                return True
            except Exception:
                continue
    return False


def _download_av_segment(url: str, start: float, dur: float, out_dir: Path, stem: str, need_audio: bool) -> Optional[Path]:
    """Download cut of YT video+audio (or video only) and normalize cleanly."""
    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        out_tpl = str(tmp_dir / "dl.%(ext)s")
        sec_spec = f"*{_fmt_hms(start)}-{_fmt_hms(start + dur)}"
        fmt = (
            "bv*[height<=720][ext=mp4]+ba[ext=m4a]/best[height<=720][ext=mp4]/best[height<=720]/best"
            if need_audio
            else "bv*[height<=720][ext=mp4]/bv*[height<=720]/best[height<=720]/best"
        )
        raw_src: Optional[Path] = None
        used_sec = False

        try:
            cmd = _ytdlp_base_cmd() + [
                "-f", fmt,
                "--download-sections", sec_spec,
                "--force-keyframes-at-cuts",
                "--merge-output-format", "mp4",
                "-o", out_tpl,
                url,
            ]
            subprocess.check_call(cmd, timeout=95)
            files = sorted(tmp_dir.glob("dl.*"))
            if files and files[0].stat().st_size > 20_000:
                raw_src = files[0]
                used_sec = True
        except Exception:
            for p in tmp_dir.glob("dl.*"):
                p.unlink(missing_ok=True)

        if raw_src is None:
            fmt_fb = (
                "bv*[height<=480][ext=mp4]+ba[ext=m4a]/bv*[height<=480]+ba/bv*+ba/best"
                if need_audio
                else "bv*[height<=480][ext=mp4]/bv*[height<=480]/best[height<=480]/best"
            )
            cmd = _ytdlp_base_cmd() + [
                "-f", fmt_fb,
                "--merge-output-format", "mp4",
                "-o", out_tpl,
                url,
            ]
            subprocess.check_call(cmd, timeout=140)
            files = sorted(tmp_dir.glob("dl.*"))
            if files and files[0].stat().st_size > 40_000:
                raw_src = files[0]

        if raw_src is None:
            return None

        full_dur = _probe_duration(raw_src)
        seek_start = 0.0 if used_sec else min(start, max(0.0, full_dur - dur - 0.5)) if full_dur > 0 else 0.0

        clip_out = out_dir / f"{stem}.mp4"
        cmd_v = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y"]
        if not used_sec:
            cmd_v.extend(["-ss", f"{seek_start:.2f}"])
        cmd_v.extend([
            "-t", f"{dur:.2f}",
            "-i", str(raw_src),
            "-an",
            "-vf", "scale=640:360:force_original_aspect_ratio=increase,crop=640:360,fps=30",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            str(clip_out),
        ])
        subprocess.check_call(cmd_v)

        if need_audio:
            aud_out = out_dir / "highlight_audio.mp3"
            cmd_a = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y"]
            if not used_sec:
                cmd_a.extend(["-ss", f"{seek_start:.2f}"])
            cmd_a.extend([
                "-t", f"{dur:.2f}",
                "-i", str(raw_src),
                "-vn", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                str(aud_out),
            ])
            subprocess.check_call(cmd_a)

        return clip_out


def _process_segment(item: Dict[str, object], force: bool = False) -> None:
    seg_id = str(item["seg_id"])
    dest = MEDIA_ROOT / seg_id
    dest.mkdir(parents=True, exist_ok=True)

    # 1. Main Silent Official MV clip (20s)
    clip_p = dest / "clip.mp4"
    if force or not (clip_p.exists() and clip_p.stat().st_size > 100_000):
        ok_clip = False
        for u in item["urls"]:  # type: ignore[attr-defined]
            try:
                res = _download_av_segment(str(u), float(item["start"]), float(item["dur"]), dest, "clip", need_audio=False)
                if res and res.exists() and _probe_duration(res) > 2.0:
                    ok_clip = True
                    print(f"[OK:CLIP] {seg_id} -> clip.mp4 ({clip_p.stat().st_size // 1024} KB)")
                    break
            except Exception as e:
                print(f"[WARN:CLIP] {seg_id} {u}: {e}")
        if not ok_clip:
            raise RuntimeError(f"Failed clip.mp4 for {seg_id}")
    else:
        print(f"[KEEP:CLIP] {seg_id}")

    # 2. Favorite Song Highlight Clip (Audio + Video)
    hl_v = dest / "highlight_clip.mp4"
    hl_a = dest / "highlight_audio.mp3"
    if force or not (hl_v.exists() and hl_v.stat().st_size > 40_000 and hl_a.exists() and hl_a.stat().st_size > 20_000):
        try:
            _download_av_segment(
                str(item["hl_url"]),
                float(item["hl_start"]),
                float(item["hl_dur"]),
                dest,
                "highlight_clip",
                need_audio=True,
            )
            print(f"[OK:HL] {seg_id} -> highlight ({hl_a.stat().st_size // 1024} KB audio, {hl_v.stat().st_size // 1024} KB video)")
        except Exception as e:
            print(f"[WARN:HL] {seg_id} primary hl failed ({e}), trying fallback url")
            fallback_url = str(item["urls"][0])  # type: ignore[index]
            _download_av_segment(fallback_url, float(item["start"]), float(item["hl_dur"]), dest, "highlight_clip", need_audio=True)

    # 3. Evidence stills (3)
    real_dur = _probe_duration(clip_p)
    for idx, vid_id in enumerate(item["evidence_vids"][:3], start=1):  # type: ignore[index]
        out_png = dest / f"evidence_{idx:02d}.png"
        if not out_png.exists() or force:
            if not _fetch_yt_image(str(vid_id), out_png) and real_dur > 1.0:
                ts = max(0.2, min(real_dur - 0.2, real_dur * (0.20 + 0.30 * (idx - 1))))
                subprocess.check_call([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{ts:.2f}", "-i", str(clip_p), "-frames:v", "1", str(out_png)])

    # 4. In-order playlist track thumbnails (up to 6)
    tracks_dir = dest / "tracks"
    tracks_dir.mkdir(exist_ok=True)
    for idx, vid_id in enumerate(item["track_vids"][:6], start=1):  # type: ignore[index]
        out_tr = tracks_dir / f"track_{idx:02d}.png"
        if not out_tr.exists() or force:
            if not _fetch_yt_image(str(vid_id), out_tr):
                ev_fb = dest / f"evidence_{((idx - 1) % 3) + 1:02d}.png"
                if ev_fb.exists():
                    shutil.copy2(ev_fb, out_tr)

    # 5. Collaborator artist portraits
    collabs_dir = dest / "collabs"
    collabs_dir.mkdir(exist_ok=True)
    for slug in item["collabs"]:  # type: ignore[attr-defined]
        out_c = collabs_dir / f"{slug}.png"
        if out_c.exists() and not force:
            continue
        ok_c = False
        for vid_id in COLLAB_VIDS.get(str(slug), []):
            if _fetch_yt_image(vid_id, out_c):
                ok_c = True
                break
        if not ok_c:
            ev1 = dest / "evidence_01.png"
            if ev1.exists():
                shutil.copy2(ev1, out_c)
        print(f"  [COLLAB] {seg_id}/{slug}.png ({'OK' if ok_c else 'FB'})")


def download_all(force: bool = False) -> None:
    MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
    ok_cnt = 0
    for item in ALBUM_SOURCES:
        try:
            _process_segment(item, force=force)
            ok_cnt += 1
        except Exception as e:
            print(f"[ERROR] {item['seg_id']}: {e}")
    print(f"\n[EP2 MEDIA SUMMARY] {ok_cnt}/{len(ALBUM_SOURCES)} album packs ready in {MEDIA_ROOT}")
    if ok_cnt < 10:
        raise RuntimeError(f"Only {ok_cnt}/10 album packs succeeded")


if __name__ == "__main__":
    download_all(force="--force" in sys.argv)
