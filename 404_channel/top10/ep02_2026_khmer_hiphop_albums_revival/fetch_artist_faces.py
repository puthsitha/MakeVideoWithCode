"""
Fetch Real Bright Artist Face Portraits for all 31 Collaborating Artists in Top 10 EP2,
face-crop cleanly with OpenCV Haar cascade, enhance brightness/contrast if dark,
build a 6x6 circular contact sheet for visual QA, and deploy into every rank's collabs/ folder.
Location: 404_channel/top10/ep02_2026_khmer_hiphop_albums_revival/fetch_artist_faces.py
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EP_DIR = Path(__file__).resolve().parent
FACES_DIR = EP_DIR / "output" / "artist_faces"
MEDIA_ROOT = EP_DIR / "output" / "artist_media"
QA_SHEET = Path("/Users/htb/.gemini/antigravity/brain/139712a1-c66e-4dc1-a34e-ab5528221834/scratch/collab_faces_qa.png")

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"

ARTIST_SPECS: Dict[str, Dict[str, object]] = {
    "punleur": {
        "name": "Koa Punleur",
        "urls": [
            "https://open.spotify.com/artist/1ekukLv4xkligOK9DwOu4Z",
            "https://music.apple.com/kh/artist/punleur/1471618220",
        ],
        "deezer": None,
    },
    "ranngo": {
        "name": "Ranngo",
        "urls": ["https://music.apple.com/us/artist/ranngo/1691238914"],
        "deezer": "Ranngo",
    },
    "jzeroi": {
        "name": "Jze Roi",
        "urls": [
            "https://open.spotify.com/artist/2KTQfMZSlkHbiwzlpxFARG",
            "https://music.apple.com/us/artist/jze-roi/1894985093",
        ],
        "deezer": "JZE ROI",
    },
    "twntyten": {
        "name": "Twnty Ten",
        "urls": [],
        "deezer": "Twenty Ten",
    },
    "toro": {
        "name": "Toro",
        "urls": ["https://www.youtube.com/@R-ToRo"],
        "deezer": "Toro",
    },
    "stezzy": {
        "name": "Stezzy",
        "urls": ["https://www.youtube.com/@Steezy2Legit"],
        "deezer": None,
    },
    "sunny": {
        "name": "Sunny",
        "urls": ["https://www.youtube.com/@RealSunny777"],
        "deezer": None,
    },
    "all3rgy": {
        "name": "All3rgy",
        "urls": [],
        "deezer": "All3rgy",
    },
    "phearin": {
        "name": "Mut Phearin",
        "urls": [],
        "deezer": "Mut Phearin",
    },
    "rakhie": {
        "name": "YCN Rakhie",
        "urls": ["https://music.apple.com/us/artist/ycn-rakhie/1633502808"],
        "deezer": "YCN Rakhie",
    },
    "dizzy": {
        "name": "YCN Dizzy",
        "urls": [],
        "deezer": "YCN Dizzy",
    },
    "hasha": {
        "name": "Hasha",
        "urls": ["https://music.apple.com/us/artist/hasha/1557342795"],
        "deezer": None,
    },
    "tomie": {
        "name": "YCN Tomie",
        "urls": ["https://music.apple.com/us/artist/ycn-tomie/1651593025"],
        "deezer": "YCN Tomie",
    },
    "npn": {
        "name": "NPN",
        "urls": ["https://music.apple.com/us/artist/npn/1722880757"],
        "deezer": "nPn",
    },
    "kingchi": {
        "name": "KingChi",
        "urls": [],
        "deezer": "KingChi",
    },
    "teeyaa": {
        "name": "Tee Yaa",
        "urls": ["https://www.youtube.com/@TEEYAA"],
        "deezer": None,
    },
    "litianfu": {
        "name": "Li Tianfu",
        "urls": [],
        "deezer": "Li Tianfu",
    },
    "brossla": {
        "name": "Bross La",
        "urls": [],
        "deezer": "Bross La",
    },
    "heng": {
        "name": "H.E.N.G",
        "urls": [
            "https://music.apple.com/us/artist/heng/1577717466",
            "https://genius.com/artists/Heng-kh",
        ],
        "deezer": "HENG",
    },
    "juvie": {
        "name": "Juvie",
        "urls": ["https://www.youtube.com/@JUVIELIN"],
        "deezer": "Juvie",
    },
    "vuthea": {
        "name": "Vuthea",
        "urls": [],
        "deezer": "Vuthea",
    },
    "socheat": {
        "name": "Socheat",
        "urls": ["https://music.apple.com/artist/socheat-chea/1758557342"],
        "deezer": None,
    },
    "teppiseth": {
        "name": "Tep Piseth",
        "urls": ["https://music.apple.com/us/artist/tep-piseth/1558113661"],
        "deezer": "Tep PISETH",
    },
    "changster": {
        "name": "Changster",
        "urls": ["https://music.apple.com/us/artist/changster/1717833076"],
        "deezer": "Changster",
    },
    "dia": {
        "name": "Dia",
        "urls": [
            "https://music.apple.com/us/artist/diafromthewestside/1655027814",
            "https://genius.com/artists/Diafromthewestside",
        ],
        "deezer": None,
    },
    "jady": {
        "name": "Jady",
        "urls": ["https://open.spotify.com/artist/168M9ompXZnzRRpikQM3VE"],
        "deezer": "Jady",
    },
    "yuuhai": {
        "name": "YuuHai",
        "urls": [],
        "deezer": "YUUHAI",
    },
    "gmengz": {
        "name": "GMengz",
        "urls": [],
        "deezer": "GMengz",
    },
    "4len": {
        "name": "4Len",
        "urls": [],
        "deezer": "4LEN",
    },
    "4t5": {
        "name": "4T5",
        "urls": [],
        "deezer": "4T5",
    },
    "mcsey": {
        "name": "MC Sey",
        "urls": [],
        "deezer": "MC SEY",
    },
}


def _curl_bytes(url: str, timeout: int = 8) -> Optional[bytes]:
    try:
        out = subprocess.check_output(
            ["curl", "-4", "-fsSL", "-L", "--max-time", str(timeout), "-A", UA, url],
            stderr=subprocess.DEVNULL,
        )
        return out if len(out) > 256 else None
    except Exception:
        return None


def _extract_og_image(url: str) -> Optional[str]:
    raw = _curl_bytes(url, timeout=8)
    if not raw:
        return None
    html = raw.decode("utf-8", errors="ignore")
    for pat in (
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
    ):
        m = re.search(pat, html, re.IGNORECASE)
        if m:
            img_url = m.group(1).replace("&amp;", "&")
            if "mzstatic.com" in img_url:
                # Request clean square high-res portrait on Apple Music
                img_url = re.sub(r"/\d+x\d+[^/]*\.(jpg|png|webp)", "/600x600bb.jpg", img_url)
            if "yt3.googleusercontent.com" in img_url:
                img_url = re.sub(r"=s\d+-c-", "=s512-c-", img_url)
            # Reject generic platform placeholder logos
            if any(bad in img_url.lower() for bad in ("apple-music.png", "spotify-logo", "default_avatar", "music_og")):
                continue
            return img_url
    return None


def _fetch_deezer_pic(query: str) -> Optional[bytes]:
    url = "https://api.deezer.com/search/artist?q=" + urllib.parse.quote(query) + "&limit=5"
    try:
        with urllib.request.urlopen(url, timeout=7) as r:
            res = json.loads(r.read().decode())
        for item in res.get("data", []):
            pic = item.get("picture_xl") or item.get("picture_big") or ""
            if not pic or "artist//" in pic:
                continue
            if item.get("name", "").strip().lower() == query.strip().lower():
                b = _curl_bytes(pic, timeout=8)
                if b:
                    return b
        # Loose first non-empty match if fan count plausible (< 2000 for local Khmer artists)
        for item in res.get("data", []):
            pic = item.get("picture_xl") or item.get("picture_big") or ""
            if pic and "artist//" not in pic and item.get("nb_fan", 0) < 2000:
                b = _curl_bytes(pic, timeout=8)
                if b:
                    return b
    except Exception:
        pass
    return None


def _face_crop_bright(img_bgr: np.ndarray, size: int = 256) -> Tuple[np.ndarray, bool]:
    """Crop cleanly to portrait focus (using Haar cascade if available) and brighten dark portraits."""
    h, w = img_bgr.shape[:2]
    detected = False
    faces: List[Tuple[int, int, int, int]] = []
    if hasattr(cv2, "CascadeClassifier") and hasattr(cv2, "data"):
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces = list(cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(28, 28)))

    if len(faces) > 0:
        fx, fy, fw, fh = max(faces, key=lambda f: f[2] * f[3])
        cx = fx + fw * 0.5
        cy = fy + fh * 0.44
        half = max(fw, fh) * 1.15
        detected = True
        x0 = int(round(max(0, cx - half)))
        y0 = int(round(max(0, cy - half)))
        x1 = int(round(min(w, cx + half)))
        y1 = int(round(min(h, cy + half)))
        side = min(x1 - x0, y1 - y0)
        if side >= 36:
            cx_i = int(round((x0 + x1) * 0.5))
            cy_i = int(round((y0 + y1) * 0.5))
            hs = side // 2
            sx0 = max(0, min(w - side, cx_i - hs))
            sy0 = max(0, min(h - side, cy_i - hs))
            crop = img_bgr[sy0 : sy0 + side, sx0 : sx0 + side]
        else:
            side = min(w, h)
            crop = img_bgr[0:side, (w - side) // 2 : (w + side) // 2]
    else:
        side = min(w, h)
        sy0 = max(0, int(round((h - side) * 0.18)))
        sx0 = (w - side) // 2
        crop = img_bgr[sy0 : sy0 + side, sx0 : sx0 + side]

    res = cv2.resize(crop, (size, size), interpolation=cv2.INTER_LANCZOS4)

    # Subtle adaptive brightness & contrast lift so faces pop cleanly in small 54px circles
    mean_luma = float(cv2.cvtColor(res, cv2.COLOR_BGR2GRAY).mean())
    if mean_luma < 115.0:
        gain = min(1.45, 118.0 / max(40.0, mean_luma))
        beta = min(22.0, (115.0 - mean_luma) * 0.35)
        res = np.clip(res.astype(np.float32) * gain + beta, 0, 255).astype(np.uint8)
    return res, detected


def main() -> None:
    FACES_DIR.mkdir(parents=True, exist_ok=True)
    results: List[Tuple[str, str, str, bool, Path]] = []

    for slug, spec in ARTIST_SPECS.items():
        name = str(spec["name"])
        dest = FACES_DIR / f"{slug}.png"
        src_tag = "EXISTING"
        raw_bytes: Optional[bytes] = None

        # Check Deezer first when unambiguous, OR Apple/Spotify/YouTube URLs
        dz_q = spec.get("deezer")
        urls = list(spec.get("urls", []))  # type: ignore[arg-type]

        # Try Spotify/Apple/YouTube URLs first if listed (they are explicit artist profiles!), then Deezer
        for u in urls:
            img_u = _extract_og_image(str(u))
            if img_u:
                b = _curl_bytes(img_u, timeout=8)
                if b:
                    raw_bytes = b
                    if "spotify" in str(u):
                        src_tag = "SP"
                    elif "apple" in str(u):
                        src_tag = "AM"
                    elif "youtube" in str(u):
                        src_tag = "YT"
                    else:
                        src_tag = "WEB"
                    break

        if raw_bytes is None and dz_q:
            b = _fetch_deezer_pic(str(dz_q))
            if b:
                raw_bytes = b
                src_tag = "DZ"

        detected = False
        if raw_bytes:
            arr = np.frombuffer(raw_bytes, dtype=np.uint8)
            im = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if im is not None and im.shape[0] >= 48 and im.shape[1] >= 48:
                cropped, detected = _face_crop_bright(im, size=256)
                cv2.imwrite(str(dest), cropped)
                print(f"[FACE:{src_tag}] {slug:10s} ({name}) | face_det={detected}")
            else:
                src_tag = "FAIL_DECODE"
        else:
            src_tag = "MISSING"

        if not dest.exists():
            # Keep existing from rank folder if we couldn't fetch yet
            for p_old in MEDIA_ROOT.glob(f"*/collabs/{slug}.png"):
                shutil.copy2(p_old, dest)
                src_tag = "OLD_FB"
                break

        results.append((slug, name, src_tag, detected, dest))

    # Propagate into all rank collabs folders
    for slug, _, tag, _, src_png in results:
        if src_png.exists() and tag not in ("OLD_FB", "MISSING"):
            for target in MEDIA_ROOT.glob(f"*/collabs/{slug}.png"):
                shutil.copy2(src_png, target)

    # Render 6x6 labeled circular QA sheet
    cols, rows = 6, 6
    cw, ch = 175, 195
    sheet = Image.new("RGB", (cols * cw + 20, rows * ch + 60), (14, 18, 30))
    d = ImageDraw.Draw(sheet)
    f_hdr = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
    f_lbl = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 14)
    f_sub = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 12)
    d.text((20, 14), f"EP2 Collaborating Artist Face QA ({len(results)} Artists)", font=f_hdr, fill=(255, 224, 110))

    av_sz = 122
    cmask = Image.new("L", (av_sz, av_sz), 0)
    ImageDraw.Draw(cmask).ellipse([0, 0, av_sz - 1, av_sz - 1], fill=255)

    for idx, (slug, name, tag, det, png) in enumerate(results):
        r, c = divmod(idx, cols)
        bx, by = 10 + c * cw, 54 + r * ch
        cx, cy = bx + cw // 2, by + 70
        ring_col = (80, 230, 140) if tag not in ("OLD_FB", "MISSING") else (255, 85, 85)
        d.ellipse([cx - av_sz // 2 - 3, cy - av_sz // 2 - 3, cx + av_sz // 2 + 3, cy + av_sz // 2 + 3], fill=ring_col)
        if png.exists():
            im = Image.open(png).convert("RGB").resize((av_sz, av_sz), Image.Resampling.LANCZOS)
            av = im.convert("RGBA")
            av.putalpha(cmask)
            sheet.paste(av, (cx - av_sz // 2, cy - av_sz // 2), av)
        d.text((bx + 12, by + 138), f"{name}", font=f_lbl, fill=(255, 255, 255))
        d.text((bx + 12, by + 158), f"{slug} [{tag}{'|F' if det else ''}]", font=f_sub, fill=(180, 200, 230))

    QA_SHEET.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(QA_SHEET, quality=92)
    print(f"\n[QA SHEET SAVED] {QA_SHEET}")


if __name__ == "__main__":
    main()
