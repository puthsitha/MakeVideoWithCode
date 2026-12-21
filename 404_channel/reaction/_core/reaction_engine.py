"""
404 Channel 4:5 Dual-Host Music Reaction Video Renderer
Location: 404_channel/reaction/_core/reaction_engine.py

Renders 1080x1350 (4:5, 30fps) videos compatible with both Facebook/IG Reels
and YouTube, featuring:
  - Textured dark studio background from assets/background/
  - Circular 404_channel_profile watermark in the top-right corner
  - Main 16:9 MV playback stage (1008x567) with audio-reactive border & status pill
  - CoreText-rendered Khmer reaction caption / punchline strip
  - Dual animated cartoon hosts (Reaksa/Alex & Sitha) with expression switching,
    speech-reactive bounce/tilt/glow, and beat-synced head-nod during MV clips
  - 404 Score Card overlay on rating finale
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CORE_DIR = Path(__file__).resolve().parent
CHANNEL_DIR = CORE_DIR.parents[1]
ROOT_DIR = CHANNEL_DIR.parent

if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from character_sprites import load_character_sprites
from watermark import apply_watermark, prepare_watermark

W, H = 1080, 1350
FPS = 30
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
KHMER_RENDER_FLEX_BIN = ROOT_DIR / "bin" / "khmer_text_render_flex"
KHMER_RENDER_BIN = ROOT_DIR / "bin" / "khmer_text_render"

# MV stage geometry (exact 16:9 inside 4:5)
MV_X0, MV_Y0 = 36, 146
MV_W, MV_H = 1008, 567
MV_X1, MV_Y1 = MV_X0 + MV_W, MV_Y0 + MV_H

REAKSA_COLOR = (255, 90, 31)   # Coral-orange
SITHA_COLOR = (34, 184, 207)   # Studio cyan


def render_khmer_flex(
    text: str,
    cache_dir: Path,
    cache_name: str,
    font_size: int = 38,
    max_width: int = 920,
    hex_color: str = "FFFFFF",
    align: str = "center",
    shadow: int = 1,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "10121A",
) -> Image.Image:
    cache_dir.mkdir(parents=True, exist_ok=True)
    out_png = cache_dir / f"{cache_name}.png"
    if KHMER_RENDER_FLEX_BIN.exists():
        cmd = [
            str(KHMER_RENDER_FLEX_BIN),
            text,
            str(font_size),
            str(max_width),
            hex_color.lstrip("#"),
            str(out_png),
            align,
            str(shadow),
            font_name,
        ]
        if stroke_width > 0:
            cmd.extend([f"{stroke_width:.1f}", stroke_hex.lstrip("#")])
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL)
    else:
        subprocess.check_call(
            [str(KHMER_RENDER_BIN), text, str(font_size), str(max_width), hex_color.lstrip("#"), str(out_png)],
            stdout=subprocess.DEVNULL,
        )
    im = Image.open(out_png).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        pad = 4
        im = im.crop((
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(im.width, bbox[2] + pad),
            min(im.height, bbox[3] + pad),
        ))
    return im


def _pil_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        str(ROOT_DIR / "assets" / "fonts" / ("Battambang-Black.ttf" if bold else "Battambang-Regular.ttf")),
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _build_header_chrome(track_title: str, cache_dir: Path) -> Tuple[np.ndarray, np.ndarray]:
    """Return (header_premul_f32, header_inv_a_f32) for the top 404 REACTION bar."""
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    f_badge = _pil_font(24, bold=True)
    draw.rounded_rectangle([36, 36, 252, 82], radius=23, fill=(255, 90, 31, 255))
    draw.text((54, 46), "404 REACTION", font=f_badge, fill=(255, 255, 255, 255))

    title_im = render_khmer_flex(
        track_title,
        cache_dir,
        "header_track",
        font_size=26,
        max_width=850,
        hex_color="E8ECF5",
        align="left",
        shadow=1,
        font_name="Battambang-Bold",
    )
    canvas.alpha_composite(title_im, (36, 92))
    arr = np.asarray(canvas, dtype=np.float32)
    a = arr[..., 3:4] / 255.0
    return arr[..., :3] * a, 1.0 - a


def _build_host_pod_card(label: str, col: Tuple[int, int, int]) -> Image.Image:
    """Create a standalone 466x458 RGBA host studio pod (glass card + torso + nameplate)."""
    cw, ch = 466, 458
    pod = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pod)
    px0, py0, px1, py1 = 4, 4, cw - 8, ch - 8
    draw.rounded_rectangle([px0 + 4, py0 + 6, px1 + 4, py1 + 6], radius=28, fill=(5, 6, 12, 180))
    draw.rounded_rectangle([px0, py0, px1, py1], radius=28, fill=(22, 26, 38, 226), outline=(72, 80, 106, 175), width=2)

    cx = (px0 + px1) // 2
    shoulder_top = py1 - 118
    body_col = (34, 38, 52, 255) if col == REAKSA_COLOR else (32, 42, 56, 255)
    accent_col = (col[0], col[1], col[2], 210)
    draw.pieslice([cx - 148, shoulder_top, cx + 148, py1 + 95], start=180, end=360, fill=body_col, outline=(255, 255, 255, 45), width=2)
    draw.polygon([(cx - 42, shoulder_top + 10), (cx, shoulder_top + 56), (cx + 42, shoulder_top + 10)], fill=(18, 21, 30, 255), outline=accent_col)
    draw.rounded_rectangle([cx - 26, shoulder_top - 22, cx + 26, shoulder_top + 22], radius=14, fill=(214, 158, 120, 255))

    pill_w, pill_h = 274, 44
    bx0, by0 = cx - pill_w // 2, py1 - pill_h - 14
    draw.rounded_rectangle([bx0, by0, bx0 + pill_w, by0 + pill_h], radius=22, fill=(14, 17, 26, 245), outline=(col[0], col[1], col[2], 230), width=3)
    f_name = _pil_font(24, bold=True)
    tb = draw.textbbox((0, 0), label, font=f_name)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    draw.text((cx - tw // 2, by0 + (pill_h - th) // 2 - 2), label, font=f_name, fill=(255, 255, 255, 255))
    return pod


def _render_youtube_evidence_card(ep: dict, out_dir: Path, cache_dir: Path) -> Image.Image:
    """Create a 1008x567 YouTube MV reference card showing thumbnail, views & likes."""
    card = Image.new("RGBA", (MV_W, MV_H), (18, 20, 28, 255))
    d = ImageDraw.Draw(card)

    ev = ep.get("youtube_evidence") if isinstance(ep.get("youtube_evidence"), dict) else {}
    duration_str = str(ev.get("duration", "03:58"))
    title_str = str(ev.get("title", "All3rgy ft. Songha & Khat Sokhim - 2000s [Official Music Video]"))
    channel_str = str(ev.get("channel", "ALL3RGY  •  Songha Official  •  Khat Sokhim"))
    views_str = str(ev.get("views", "1,564,606 VIEWS (1.5M+)"))
    likes_str = str(ev.get("likes", "13.4K LIKES"))
    date_str = str(ev.get("date", "NOV 24, 2026"))

    thumb_p = out_dir / "source_mv.png"
    if not thumb_p.exists():
        thumb_p = out_dir / "mv_frames" / str(ep.get("thumb_mv_still", "03_khat_sokhim.png"))

    th_h = 392
    if thumb_p.exists():
        bgr = cv2.imread(str(thumb_p))
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        sh, sw = rgb.shape[:2]
        sc = max(MV_W / float(sw), th_h / float(sh))
        nw, nh = int(round(sw * sc)), int(round(sh * sc))
        res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
        x0, y0 = (nw - MV_W) // 2, (nh - th_h) // 2
        thumb_im = Image.fromarray(res[y0 : y0 + th_h, x0 : x0 + MV_W], mode="RGB").convert("RGBA")
        card.alpha_composite(thumb_im, (0, 0))

    # Subtle bottom gradient on thumbnail + centered YouTube red play button
    d.rectangle([0, th_h - 4, MV_W, th_h], fill=(255, 90, 31, 220))
    px, py = MV_W // 2, th_h // 2
    d.rounded_rectangle([px - 56, py - 38, px + 56, py + 38], radius=20, fill=(235, 24, 24, 242), outline=(255, 255, 255, 190), width=3)
    d.polygon([(px - 16, py - 20), (px - 16, py + 20), (px + 24, py)], fill=(255, 255, 255, 255))

    # Duration pill on thumbnail bottom-right
    f_dur = _pil_font(18, bold=True)
    tb_d = d.textbbox((0, 0), duration_str, font=f_dur)
    dw = tb_d[2] - tb_d[0]
    dp_w = max(72, dw + 26)
    d.rounded_rectangle([MV_W - dp_w - 16, th_h - 42, MV_W - 16, th_h - 12], radius=8, fill=(10, 12, 18, 228))
    d.text((MV_W - dp_w - 16 + (dp_w - dw) // 2 - tb_d[0], th_h - 37), duration_str, font=f_dur, fill=(255, 255, 255, 255))

    # Metadata panel (Y: 392..567)
    d.rectangle([0, th_h, MV_W, MV_H], fill=(20, 23, 33, 255))
    t_h6 = hashlib.md5(title_str.encode("utf-8")).hexdigest()[:6]
    title_im = render_khmer_flex(
        title_str,
        cache_dir,
        f"yt_ev_title_v2_{t_h6}",
        font_size=23,
        max_width=956,
        hex_color="FFFFFF",
        align="left",
        shadow=0,
        font_name="Battambang-Bold",
    )
    title_y = th_h + 12
    card.alpha_composite(title_im, (26, title_y))

    chan_y = max(th_h + 58, title_y + title_im.height + 4)
    c_h6 = hashlib.md5(channel_str.encode("utf-8")).hexdigest()[:6]
    chan_im = render_khmer_flex(
        channel_str,
        cache_dir,
        f"yt_ev_chan_v2_{c_h6}",
        font_size=19,
        max_width=950,
        hex_color="B6C0D6",
        align="left",
        shadow=0,
        font_name="Battambang-Bold",
    )
    card.alpha_composite(chan_im, (26, chan_y))

    # Evidence stat pills dynamically sized via textbbox so nothing clips or overlaps
    f_stat = _pil_font(21, bold=True)
    pills = [
        (views_str, (255, 72, 28, 245), (255, 224, 130, 255), (255, 255, 255, 255)),
        (likes_str, (36, 42, 60, 255), (105, 118, 152, 210), (235, 240, 252, 255)),
        (date_str, (36, 42, 60, 255), (105, 118, 152, 210), (208, 216, 236, 255)),
    ]
    pill_h = 42
    pill_top = min(MV_H - pill_h - 12, max(th_h + 108, chan_y + chan_im.height + 10))
    px_cur = 26
    for txt_p, fill_p, out_p, col_p in pills:
        tb_p = d.textbbox((0, 0), txt_p, font=f_stat)
        tw_p = tb_p[2] - tb_p[0]
        th_p = tb_p[3] - tb_p[1]
        pill_w = tw_p + 40
        d.rounded_rectangle([px_cur, pill_top, px_cur + pill_w, pill_top + pill_h], radius=21, fill=fill_p, outline=out_p, width=2)
        d.text((px_cur + 20 - tb_p[0], pill_top + (pill_h - th_p) // 2 - tb_p[1]), txt_p, font=f_stat, fill=col_p)
        px_cur += pill_w + 16
    return card


def _prepare_404_circle_rgba(base_size: int = 96) -> Optional[Image.Image]:
    logo_p = ROOT_DIR / "assets" / "logos" / "reaction" / "404_channel_profile.jpg"
    if not logo_p.exists():
        return None
    im = Image.open(logo_p).convert("RGBA")
    side = min(im.width, im.height)
    inset = int(round(side * 0.055))
    x0 = (im.width - side) // 2 + inset
    y0 = (im.height - side) // 2 + inset
    cs = max(8, side - inset * 2)
    im = im.crop((x0, y0, x0 + cs, y0 + cs)).resize((base_size, base_size), Image.Resampling.LANCZOS)

    ss = 4
    m_hi = Image.new("L", (base_size * ss, base_size * ss), 0)
    ImageDraw.Draw(m_hi).ellipse([0, 0, base_size * ss - 1, base_size * ss - 1], fill=255)
    im.putalpha(m_hi.resize((base_size, base_size), Image.Resampling.LANCZOS))

    r_hi = Image.new("RGBA", (base_size * ss, base_size * ss), (0, 0, 0, 0))
    rw = 2 * ss
    ImageDraw.Draw(r_hi).ellipse([rw // 2, rw // 2, base_size * ss - 1 - rw // 2, base_size * ss - 1 - rw // 2], outline=(255, 255, 255, 238), width=rw)
    im = Image.alpha_composite(im, r_hi.resize((base_size, base_size), Image.Resampling.LANCZOS))
    return im


def _draw_beat_watermark(frame: np.ndarray, wm_rgba: Optional[Image.Image], beat: float, t: float) -> None:
    if wm_rgba is None:
        return
    cx, cy = W - 30 - 41, 24 + 41
    sz = max(64, int(round(82 * (1.0 + 0.14 * beat))))
    angle = 4.2 * beat * math.sin(t * 7.5)
    if beat > 0.20:
        r_glow = sz // 2 + 7
        glow = Image.new("RGBA", (r_glow * 2 + 4, r_glow * 2 + 4), (0, 0, 0, 0))
        gc = glow.width // 2
        ImageDraw.Draw(glow).ellipse(
            [2, 2, glow.width - 3, glow.height - 3],
            fill=(255, 90, 31, int(55 * beat)),
            outline=(255, 168, 76, int(190 * beat)),
            width=3,
        )
        _alpha_composite_rgb(frame, glow, cx - gc, cy - gc)
    im = wm_rgba.resize((sz, sz), Image.Resampling.LANCZOS)
    if abs(angle) > 0.2:
        im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    _alpha_composite_rgb(frame, im, cx - im.width // 2, cy - im.height // 2, opacity=0.92)


def _draw_cursor_and_click(frame: np.ndarray, x: int, y: int, scale: float, ripple_u: float) -> None:
    if ripple_u > 0.0:
        for r_off in (0.0, 0.22):
            ru = ripple_u - r_off
            if 0.0 < ru < 1.0:
                rad = int(round(18 + 78 * ru))
                alpha = int(round(230 * (1.0 - ru)))
                rip = Image.new("RGBA", (rad * 2 + 10, rad * 2 + 10), (0, 0, 0, 0))
                rc = rip.width // 2
                ImageDraw.Draw(rip).ellipse([4, 4, rip.width - 5, rip.height - 5], outline=(255, 210, 90, alpha), width=5)
                _alpha_composite_rgb(frame, rip, x - rc, y - rc)

    cur = Image.new("RGBA", (54, 64), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cur)
    poly = [(6, 4), (6, 46), (17, 36), (25, 53), (32, 49), (24, 33), (39, 32)]
    cd.polygon(poly, fill=(255, 255, 255, 255), outline=(14, 16, 24, 255), width=3)
    if abs(scale - 1.0) > 0.02:
        cur = cur.resize((max(16, int(round(54 * scale))), max(16, int(round(64 * scale)))), Image.Resampling.LANCZOS)
    _alpha_composite_rgb(frame, cur, x - 6, y - 4)


def _draw_center_pause_icon(frame: np.ndarray, t_local: float, t: float) -> None:
    cx, cy = MV_X0 + MV_W // 2, MV_Y0 + MV_H // 2
    if t_local < 0.35:
        u = min(1.0, t_local / 0.32)
        c1, c3 = 1.70158, 2.70158
        eob = 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)
        sc = 0.62 + 0.38 * eob
        ring_r = int(round(48 + 46 * u))
        ring_a = int(round(200 * (1.0 - u)))
        if ring_a > 4:
            rim = Image.new("RGBA", (ring_r * 2 + 8, ring_r * 2 + 8), (0, 0, 0, 0))
            rc = rim.width // 2
            ImageDraw.Draw(rim).ellipse([3, 3, rim.width - 4, rim.height - 4], outline=(245, 175, 45, ring_a), width=4)
            _alpha_composite_rgb(frame, rim, cx - rc, cy - rc)
    else:
        sc = 1.0 + 0.025 * math.sin(t * 3.0)

    sz = int(round(108 * sc))
    ic = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    d.ellipse([3, 3, sz - 4, sz - 4], fill=(12, 15, 24, 195), outline=(245, 175, 45, 225), width=4)
    bw = max(8, int(round(12 * sc)))
    bh = max(20, int(round(38 * sc)))
    gap = max(7, int(round(10 * sc)))
    mid = sz // 2
    d.rounded_rectangle([mid - gap - bw, mid - bh // 2, mid - gap, mid + bh // 2], radius=4, fill=(255, 255, 255, 240))
    d.rounded_rectangle([mid + gap, mid - bh // 2, mid + gap + bw, mid + bh // 2], radius=4, fill=(255, 255, 255, 240))
    _alpha_composite_rgb(frame, ic, cx - sz // 2, cy - sz // 2, opacity=0.78)


def _draw_skip_next_overlay(frame: np.ndarray, local_elapsed: float, dur_overlay: float, target_mv_sec: float, t: float) -> None:
    if local_elapsed < 0.0 or local_elapsed > dur_overlay:
        return
    fade_in = min(1.0, local_elapsed / 0.16)
    fade_out = min(1.0, (dur_overlay - local_elapsed) / 0.28)
    op = min(fade_in, fade_out)
    if op <= 0.02:
        return

    cx, cy = MV_X0 + MV_W // 2, MV_Y0 + MV_H // 2
    pw, ph = 248, 114
    pill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle([2, 2, pw - 3, ph - 3], radius=28, fill=(14, 17, 27, 222), outline=(255, 118, 36, 245), width=3)

    # 3 animated fast-forward triangles + skip bar sweeping brightness left->right
    sweep = (t * 6.5) % 3.0
    start_x = 46
    for idx in range(3):
        dist = min(abs(sweep - idx), 3.0 - abs(sweep - idx))
        bright = max(0.35, 1.0 - dist * 0.55)
        col = (255, int(115 + 140 * bright), int(45 + 210 * bright), 255)
        tx = start_x + idx * 42
        d.polygon([(tx, 22), (tx, 60), (tx + 34, 41)], fill=col)
    d.rounded_rectangle([start_x + 128, 22, start_x + 138, 60], radius=4, fill=(255, 232, 130, 255))

    mm, ss = divmod(max(0, int(round(target_mv_sec))), 60)
    lbl = f"2x  SKIP  >>  {mm:02d}:{ss:02d}"
    f_lbl = _pil_font(20, bold=True)
    tb = d.textbbox((0, 0), lbl, font=f_lbl)
    tw = tb[2] - tb[0]
    d.text(((pw - tw) // 2, 74), lbl, font=f_lbl, fill=(255, 232, 150, 255))
    _alpha_composite_rgb(frame, pill, cx - pw // 2, cy - ph // 2, opacity=op)


class SlowShutterRadialBG:
    """Surreal Slow-Shutter Spinning Radial-Blur MV background at 4:5 (1080x1350)."""

    def __init__(self, chrome_premul: np.ndarray, chrome_inv_a: np.ndarray, bw: int = 270, bh: int = 338, n_taps: int = 12):
        self.bw = bw
        self.bh = bh
        self.chrome_premul = chrome_premul
        self.chrome_inv_a = chrome_inv_a
        self.accum: Optional[np.ndarray] = None

        # Precompute spinning + radial-zoom remap grids around center
        cx, cy = (bw - 1) * 0.5, (bh - 1) * 0.5
        yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
        dx = xx - cx
        dy = yy - cy

        self.maps: List[Tuple[np.ndarray, np.ndarray]] = []
        angles_deg = np.linspace(-15.0, 15.0, n_taps)
        for ang_d in angles_deg:
            rad = math.radians(float(ang_d))
            # Subtle radial stretch paired with rotational smear
            zoom = 1.0 + 0.085 * abs(float(ang_d) / 15.0)
            ca = math.cos(rad) / zoom
            sa = math.sin(rad) / zoom
            mx = (dx * ca - dy * sa + cx).astype(np.float32)
            my = (dx * sa + dy * ca + cy).astype(np.float32)
            self.maps.append((mx, my))

        # Studio vignette + gentle top header scrim so title & watermark always pop
        ny, nx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = nx / float(W) - 0.5
        ny_n = ny / float(H)
        top_scrim = np.clip(0.56 + 0.44 * (ny_n / 0.14), 0.56, 1.0)
        radial_vig = np.clip(1.0 - 0.55 * (nx * nx + (ny_n - 0.5) ** 2), 0.52, 1.0)
        self.scrim = (0.58 * top_scrim * radial_vig)[..., None].astype(np.float32)

    def render_frame(self, mv_frame_rgb: np.ndarray, t: float, is_paused: bool) -> np.ndarray:
        # Center-crop 16:9 MV frame into 4:5 working canvas and boost color richness
        sh, sw = mv_frame_rgb.shape[:2]
        sc = max(self.bw / float(sw), self.bh / float(sh))
        nw, nh = max(self.bw, int(round(sw * sc))), max(self.bh, int(round(sh * sc)))
        resized = cv2.resize(mv_frame_rgb, (nw, nh), interpolation=cv2.INTER_AREA)
        x0, y0 = (nw - self.bw) // 2, (nh - self.bh) // 2
        crop = resized[y0 : y0 + self.bh, x0 : x0 + self.bw]

        # Boost color saturation & lift dark paused MV frames so trails glow vividly
        hsv = cv2.cvtColor(crop, cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1] * 1.38, 0, 255)
        hsv[..., 2] = np.clip(hsv[..., 2] * (1.28 if is_paused else 1.08), 0, 255)
        vivid = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)

        # Gentle breathing drift angle so even paused MV frames swirl smoothly
        drift_deg = 11.5 * math.sin(t * 0.42) + 4.5 * math.cos(t * 0.19)
        rot_mat = cv2.getRotationMatrix2D((self.bw * 0.5, self.bh * 0.5), drift_deg, 1.10)
        drifted = cv2.warpAffine(vivid, rot_mat, (self.bw, self.bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

        # Multi-tap spinning radial blur
        acc = np.zeros((self.bh, self.bw, 3), dtype=np.float32)
        for mx, my in self.maps:
            tap = cv2.remap(drifted, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
            acc += tap
        blurred = acc / float(len(self.maps))

        # Slow-shutter temporal light-trail accumulator
        if self.accum is None:
            self.accum = blurred.copy()
        else:
            alpha_cur = 0.18 if is_paused else 0.24
            self.accum = (1.0 - alpha_cur) * self.accum + alpha_cur * blurred

        up = cv2.resize(self.accum, (W, H), interpolation=cv2.INTER_CUBIC)
        bg = up * self.scrim
        out = bg * self.chrome_inv_a + self.chrome_premul
        return np.clip(out, 0, 255).astype(np.uint8)


def _load_chroma_keyed_frames(video_path: Path, target_w: int = 880, target_h: int = 495) -> List[Image.Image]:
    """Decode green-screen MP4 at 30fps, strip chroma green + despill edges to RGBA."""
    if not video_path.exists():
        print(f"[WARN] Green-screen video not found: {video_path}")
        return []
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-i", str(video_path),
        "-vf", f"scale={target_w}:{target_h}:flags=lanczos,fps={FPS}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = target_w * target_h * 3
    count = len(raw) // frame_bytes
    out_frames: List[Image.Image] = []
    for i in range(count):
        rgb = np.frombuffer(raw[i * frame_bytes : (i + 1) * frame_bytes], dtype=np.uint8).reshape((target_h, target_w, 3)).copy()
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        h_ch = hsv[..., 0]
        s_ch = hsv[..., 1]
        v_ch = hsv[..., 2]
        r_f = rgb[..., 0].astype(np.float32)
        g_f = rgb[..., 1].astype(np.float32)
        b_f = rgb[..., 2].astype(np.float32)
        max_rb = np.maximum(r_f, b_f)
        g_excess = g_f - max_rb

        is_green_hue = (h_ch >= 34) & (h_ch <= 88) & (s_ch >= 40) & (v_ch >= 30)
        green_alpha = 1.0 - np.clip((g_excess - 12.0) / 36.0, 0.0, 1.0)
        alpha = np.where(is_green_hue & (g_excess > 12.0), green_alpha, 1.0)

        # Despill green fringe on semi-transparent / green-hue pixels
        despill = np.where(is_green_hue & (g_f > max_rb), max_rb, g_f)
        rgb[..., 1] = np.clip(despill, 0, 255).astype(np.uint8)
        rgba = np.dstack([rgb, np.clip(alpha * 255.0, 0, 255).astype(np.uint8)])
        out_frames.append(Image.fromarray(rgba, mode="RGBA"))
    print(f"[CHROMA] Keyed {len(out_frames)} frames from {video_path.name} ({target_w}x{target_h})")
    return out_frames


def _ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def _ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def _build_rounded_mask(w: int, h: int, radius: int) -> np.ndarray:
    ss = 4
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=radius * ss, fill=255)
    m = m.resize((w, h), Image.Resampling.LANCZOS)
    return (np.asarray(m, dtype=np.float32) / 255.0)[..., None]


def _build_mv_rounded_border_assets(
    w: int,
    h: int,
    radius: int = 22,
    glow_pad: int = 26,
) -> Tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    """Precompute multi-layer rounded glow + 2x supersampled rounded border overlays."""
    cw, ch = w + glow_pad * 2, h + glow_pad * 2

    # 1. Play glow: outer wide orange bloom + tighter bright gold-orange inner bloom
    g_wide = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(g_wide).rounded_rectangle(
        [glow_pad - 2, glow_pad - 2, glow_pad + w + 1, glow_pad + h + 1],
        radius=radius + 2,
        outline=(255, 102, 28, 210),
        width=10,
    )
    g_wide = g_wide.filter(ImageFilter.GaussianBlur(radius=15))

    g_inner = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(g_inner).rounded_rectangle(
        [glow_pad - 1, glow_pad - 1, glow_pad + w, glow_pad + h],
        radius=radius + 1,
        outline=(255, 190, 75, 225),
        width=6,
    )
    g_inner = g_inner.filter(ImageFilter.GaussianBlur(radius=5))
    glow_play_rgba = Image.alpha_composite(g_wide, g_inner)

    def _ss_stroke(color: Tuple[int, int, int, int], width_px: int) -> Image.Image:
        ss = 2
        im = Image.new("RGBA", (cw * ss, ch * ss), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle(
            [glow_pad * ss, glow_pad * ss, (glow_pad + w) * ss - 1, (glow_pad + h) * ss - 1],
            radius=radius * ss,
            outline=color,
            width=width_px * ss,
        )
        return im.resize((cw, ch), Image.Resampling.LANCZOS)

    stroke_play_rgba = _ss_stroke((255, 118, 42, 255), 4)
    stroke_play_hot_rgba = _ss_stroke((255, 226, 145, 255), 4)
    stroke_pause_rgba = _ss_stroke((245, 175, 45, 235), 3)
    return glow_play_rgba, stroke_play_rgba, stroke_play_hot_rgba, stroke_pause_rgba


def _decode_mv_clip_frames(mv_path: Path, mv_start: float, mv_end: float, n_frames: int) -> List[np.ndarray]:
    dur = max(0.05, mv_end - mv_start)
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-ss", f"{mv_start:.4f}",
        "-t", f"{dur:.4f}",
        "-i", str(mv_path),
        "-vf", f"scale={MV_W}:{MV_H}:force_original_aspect_ratio=increase,crop={MV_W}:{MV_H},fps={FPS}",
        "-frames:v", str(n_frames),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = MV_W * MV_H * 3
    count = len(raw) // frame_bytes
    frames: List[np.ndarray] = []
    for i in range(count):
        arr = np.frombuffer(raw[i * frame_bytes : (i + 1) * frame_bytes], dtype=np.uint8).reshape((MV_H, MV_W, 3)).copy()
        frames.append(arr)
    if not frames:
        frames.append(np.zeros((MV_H, MV_W, 3), dtype=np.uint8))
    while len(frames) < n_frames:
        frames.append(frames[-1].copy())
    return frames[:n_frames]


def _extract_mv_paused_frame(mv_path: Path, sec: float) -> np.ndarray:
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-ss", f"{sec:.4f}",
        "-i", str(mv_path),
        "-vf", f"scale={MV_W}:{MV_H}:force_original_aspect_ratio=increase,crop={MV_W}:{MV_H}",
        "-frames:v", "1",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = MV_W * MV_H * 3
    if len(raw) < frame_bytes:
        return np.zeros((MV_H, MV_W, 3), dtype=np.uint8)
    arr = np.frombuffer(raw[:frame_bytes], dtype=np.uint8).reshape((MV_H, MV_W, 3)).astype(np.float32)
    # Soft studio pause tint so hosts & score cards pop cleanly
    arr = arr * 0.62 + np.array([12.0, 14.0, 22.0], dtype=np.float32)[None, None, :] * 0.38
    return np.clip(arr, 0, 255).astype(np.uint8)


def _alpha_composite_rgb(dst_rgb: np.ndarray, overlay_rgba: Image.Image, x0: int, y0: int, opacity: float = 1.0) -> None:
    if opacity <= 0.01:
        return
    arr = np.asarray(overlay_rgba, dtype=np.float32)
    oh, ow = arr.shape[:2]
    fh, fw = dst_rgb.shape[:2]
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(fw, x0 + ow), min(fh, y0 + oh)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    ox0, oy0 = fx0 - x0, fy0 - y0
    ox1, oy1 = ox0 + (fx1 - fx0), oy0 + (fy1 - fy0)
    src = arr[oy0:oy1, ox0:ox1, :3]
    alpha = (arr[oy0:oy1, ox0:ox1, 3:4] / 255.0) * opacity
    dst = dst_rgb[fy0:fy1, fx0:fx1].astype(np.float32)
    dst_rgb[fy0:fy1, fx0:fx1] = np.clip(src * alpha + dst * (1.0 - alpha), 0, 255).astype(np.uint8)


def _render_caption_card(text: str, speaker: Optional[str], cache_dir: Path, key: str) -> Image.Image:
    if speaker == "reaksa":
        accent = REAKSA_COLOR + (245,)
        tag = "ALEX"
    elif speaker == "sitha":
        accent = SITHA_COLOR + (245,)
        tag = "SITHA"
    elif speaker == "both":
        accent = (255, 195, 55, 245)
        tag = "ALEX & SITHA"
    else:
        accent = (255, 212, 59, 220)
        tag = "NOW PLAYING"

    fsize = 34 if len(text) <= 58 else 29
    txt_im = render_khmer_flex(
        text,
        cache_dir,
        key,
        font_size=fsize,
        max_width=860,
        hex_color="FFFFFF",
        align="center",
        shadow=1,
        font_name="Battambang-Bold",
    )
    card_w = min(W - 72, max(440, txt_im.width + 64))
    card_h = max(72, txt_im.height + 24)
    card = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=22, fill=(16, 19, 29, 238), outline=accent, width=3)

    # Small corner speaker pill
    f_tag = _pil_font(15, bold=True)
    tb = d.textbbox((0, 0), tag, font=f_tag)
    tw = tb[2] - tb[0] + 18
    d.rounded_rectangle([14, -1, 14 + tw, 20], radius=8, fill=accent)
    d.text((23, 2), tag, font=f_tag, fill=(12, 14, 20, 255))

    card.alpha_composite(txt_im, ((card_w - txt_im.width) // 2, (card_h - txt_im.height) // 2 + 2))
    return card


def _render_rating_overlay(rating_card: dict, cache_dir: Path) -> Image.Image:
    card = Image.new("RGBA", (MV_W, MV_H), (10, 12, 20, 205))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([46, 36, MV_W - 46, MV_H - 36], radius=28, fill=(20, 24, 38, 242), outline=(255, 195, 55, 255), width=4)

    hdr = render_khmer_flex(
        str(rating_card.get("heading", "404 SCORE CARD")),
        cache_dir,
        "rating_hdr",
        font_size=36,
        max_width=800,
        hex_color="FFD43B",
        align="center",
        shadow=1,
        font_name="Battambang-Black",
    )
    card.alpha_composite(hdr, ((MV_W - hdr.width) // 2, 58))

    rows = rating_card.get("rows", [])
    ry = 148
    for idx, r in enumerate(rows):
        lbl_im = render_khmer_flex(
            str(r["label"]),
            cache_dir,
            f"rating_lbl_{idx}",
            font_size=28,
            max_width=560,
            hex_color="E8ECF5",
            align="left",
            shadow=0,
            font_name="Battambang-Bold",
        )
        sc_im = render_khmer_flex(
            str(r["score"]),
            cache_dir,
            f"rating_sc_{idx}",
            font_size=30,
            max_width=240,
            hex_color="FF7A38",
            align="right",
            shadow=0,
            font_name="Battambang-Black",
        )
        d.rounded_rectangle([88, ry, MV_W - 88, ry + 64], radius=16, fill=(32, 37, 56, 230), outline=(76, 86, 120, 180), width=2)
        card.alpha_composite(lbl_im, (112, ry + (64 - lbl_im.height) // 2))
        card.alpha_composite(sc_im, (MV_W - 112 - sc_im.width, ry + (64 - sc_im.height) // 2))
        ry += 78

    overall = str(rating_card.get("overall", "9.5 / 10"))
    ov_im = render_khmer_flex(
        overall,
        cache_dir,
        "rating_overall",
        font_size=44,
        max_width=840,
        hex_color="FFFFFF",
        align="center",
        shadow=1,
        font_name="Battambang-Black",
    )
    d.rounded_rectangle([120, MV_H - 144, MV_W - 120, MV_H - 58], radius=24, fill=(255, 90, 31, 245), outline=(255, 232, 120, 255), width=3)
    card.alpha_composite(ov_im, ((MV_W - ov_im.width) // 2, MV_H - 144 + (86 - ov_im.height) // 2))
    return card


def _draw_host_sprite(
    frame_rgb: np.ndarray,
    sprite: Image.Image,
    cx: int,
    cy: int,
    scale: float,
    angle_deg: float,
    halo_color: Tuple[int, int, int],
    halo_strength: float,
    brightness: float,
) -> None:
    # Draw glowing halo behind head
    if halo_strength > 0.05:
        r_outer = int(round(132 + 16 * halo_strength))
        halo_sz = r_outer * 2 + 8
        halo = Image.new("RGBA", (halo_sz, halo_sz), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hcx = halo_sz // 2
        hd.ellipse([6, 6, halo_sz - 6, halo_sz - 6], fill=(halo_color[0], halo_color[1], halo_color[2], int(52 * halo_strength)), outline=(halo_color[0], halo_color[1], halo_color[2], int(235 * halo_strength)), width=5)
        _alpha_composite_rgb(frame_rgb, halo, cx - hcx, cy - hcx)

    nw = max(16, int(round(sprite.width * scale)))
    nh = max(16, int(round(sprite.height * scale)))
    im = sprite.resize((nw, nh), Image.Resampling.LANCZOS)
    if abs(angle_deg) > 0.15:
        im = im.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    if brightness < 0.99:
        arr = np.asarray(im, dtype=np.float32)
        arr[..., :3] *= brightness
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")
    _alpha_composite_rgb(frame_rgb, im, cx - im.width // 2, cy - im.height // 2)


def _draw_eq_bars(frame_rgb: np.ndarray, x0: int, y_mid: int, rms: float, color: Tuple[int, int, int], t: float) -> None:
    if rms < 0.03:
        return
    for b in range(4):
        phase = math.sin(t * 14.0 + b * 1.4) * 0.5 + 0.5
        bh = int(round(6 + (16 * rms + 8) * phase))
        bx = x0 + b * 8
        cv2.rectangle(frame_rgb, (bx, y_mid - bh), (bx + 4, y_mid + bh), color, -1)


def render_reaction_video(ep_dir: Path) -> Path:
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    ep_id = str(ep["episode_id"])
    out_dir = ep_dir / "output"
    timeline_path = out_dir / "resolved_timeline.json"
    if not timeline_path.exists():
        raise FileNotFoundError(f"resolved_timeline.json not found: {timeline_path}. Run generate_vo.py first.")
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))

    mv_path = out_dir / "source_mv.mp4"
    audio_master = out_dir / f"{ep_id}_audio_master.wav"
    out_video = out_dir / f"{ep_id}_4x5_1080p.mp4"
    cache_dir = out_dir / "render_text_cache"

    bg_rel = str(ep.get("background_image", "assets/background/img034.jpg"))
    bg_path = ROOT_DIR / bg_rel
    header_premul, header_inv_a = _build_header_chrome(str(ep["track_display"]), cache_dir)
    radial_bg = SlowShutterRadialBG(header_premul, header_inv_a)
    mv_mask = _build_rounded_mask(MV_W, MV_H, radius=22)
    glow_pad = 26
    mv_glow_play, mv_stroke_play, mv_stroke_play_hot, mv_stroke_pause = _build_mv_rounded_border_assets(
        MV_W, MV_H, radius=22, glow_pad=glow_pad
    )

    pod_reaksa = _build_host_pod_card("ALEX", REAKSA_COLOR)
    pod_sitha = _build_host_pod_card("SITHA", SITHA_COLOR)
    yt_evidence_card = _render_youtube_evidence_card(ep, out_dir, cache_dir)
    reaksa_sprites = load_character_sprites("reaksa")
    sitha_sprites = load_character_sprites("sitha")
    wm_404_rgba = _prepare_404_circle_rgba(base_size=104)
    print("[WATERMARK] Prepared animated beat-sync 404 circular badge (82px base, top-right)")

    reaksa_rms = timeline["envelopes"]["reaksa_rms"]
    sitha_rms = timeline["envelopes"]["sitha_rms"]
    mv_rms = timeline["envelopes"]["mv_rms"]
    total_frames = int(timeline["total_frames"])
    segments = timeline["segments"]

    # Pre-render caption cards and rating card
    caption_cards: Dict[str, Image.Image] = {}
    rating_overlay: Optional[Image.Image] = None
    for s_idx, seg in enumerate(segments):
        if seg["type"] == "watch" and seg.get("banner_text"):
            caption_cards[f"banner_{s_idx}"] = _render_caption_card(seg["banner_text"], None, cache_dir, f"banner_{s_idx}")
        if seg.get("is_rating") and seg.get("rating_card"):
            rating_overlay = _render_rating_overlay(seg["rating_card"], cache_dir)
        for t_idx, turn in enumerate(seg["turns"]):
            ck = f"turn_{s_idx}_{t_idx}"
            caption_cards[ck] = _render_caption_card(turn["caption"], turn["speaker"], cache_dir, ck)

    # Pre-load MV segment visuals (decoded clip frames for watch, single frame for comment)
    seg_mv_frames: List[Any] = []
    for seg in segments:
        if seg["type"] == "watch":
            clip_frames: List[np.ndarray] = []
            for c in seg["clips"]:
                nf = max(1, int(round(c["duration"] * FPS)))
                clip_frames.extend(_decode_mv_clip_frames(mv_path, c["mv_start"], c["mv_end"], nf))
            seg_mv_frames.append(("watch", clip_frames))
        else:
            paused = _extract_mv_paused_frame(mv_path, seg["mv_frame_sec"])
            seg_mv_frames.append(("comment", paused))

    f_pill = _pil_font(17, bold=True)

    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "warning", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio_master),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(out_video),
    ]
    print(f"[RENDER] Encoding {total_frames} frames ({total_frames / FPS:.1f}s) -> {out_video.name}")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    total_mv_dur = max(1.0, float(ep.get("mv_duration_sec", 238.9)))
    outro_fade_sec = 2.6
    outro_hold_black_sec = 0.25

    # Track intro transition timestamps and outro subscribe zoom timestamps
    intro_seg = segments[0]
    intro_turns = intro_seg.get("turns", [])
    t_intro_ev = float(intro_turns[1]["start"]) if len(intro_turns) > 1 else float(intro_seg["end"]) * 0.35
    t_intro_end = float(intro_seg["end"])
    t_cursor_start = max(t_intro_ev + 0.3, t_intro_end - 2.10)
    t_cursor_click = t_intro_end - 0.80
    t_morph_start = t_intro_end - 0.45

    outro_seg = segments[-1]
    outro_sub_cfg = outro_seg.get("subscribe_overlay")
    sub_frames: List[Image.Image] = []
    t_outro_cta = float(outro_seg["end"]) + 10.0
    t_sub_start = t_outro_cta
    outro_cta_pill: Optional[Image.Image] = None
    if isinstance(outro_sub_cfg, dict) and outro_sub_cfg.get("video"):
        sub_frames = _load_chroma_keyed_frames(ROOT_DIR / str(outro_sub_cfg["video"]), target_w=880, target_h=495)
        at_idx = int(outro_sub_cfg.get("at_turn_idx", 1))
        o_turns = outro_seg.get("turns", [])
        if 0 <= at_idx < len(o_turns):
            t_outro_cta = float(o_turns[at_idx]["start"])
            t_sub_start = t_outro_cta + float(outro_sub_cfg.get("offset_sec", 0.40))
        outro_cta_pill = _render_caption_card("👍 LIKE   •   🔔 SUBSCRIBE   •   💬 COMMENT", "both", cache_dir, "outro_cta_pill")

    watch_seg_indices = [i for i, s in enumerate(segments) if s["type"] == "watch"]
    first_watch_idx = watch_seg_indices[0] if watch_seg_indices else 1
    first_watch_mv_frame = seg_mv_frames[first_watch_idx][1][0] if watch_seg_indices else None

    for f_idx in range(total_frames):
        t = f_idx / float(FPS)

        # Locate active segment
        seg_idx = len(segments) - 1
        for i, s in enumerate(segments):
            if s["start"] <= t < s["end"]:
                seg_idx = i
                break
        seg = segments[seg_idx]
        t_local = max(0.0, t - seg["start"])

        # 1. MV Frame & Surreal Slow-Shutter Radial-Blur Background
        kind, mv_data = seg_mv_frames[seg_idx]
        cur_clip_idx = 0
        clip_local_elapsed = t_local
        if kind == "watch":
            local_f = min(len(mv_data) - 1, int(round(t_local * FPS)))
            mv_frame = mv_data[local_f]
            cur_mv_sec = seg["clips"][0]["mv_start"] + t_local
            for c_i, c in enumerate(seg["clips"]):
                if c["local_start"] <= t_local <= c["local_end"]:
                    cur_clip_idx = c_i
                    clip_local_elapsed = t_local - c["local_start"]
                    cur_mv_sec = c["mv_start"] + clip_local_elapsed
                    break
        else:
            mv_frame = mv_data
            cur_mv_sec = seg["mv_frame_sec"]

        frame = radial_bg.render_frame(mv_frame, t, is_paused=(kind != "watch"))

        m_rms = mv_rms[f_idx] if f_idx < len(mv_rms) else 0.0

        # Intro phase progress & Outro hosts-only zoom progress
        if seg_idx == 0:
            stage_u = 0.0 if t < t_intro_ev else _ease_in_out((t - t_intro_ev) / 0.50)
            outro_zoom_u = 0.0
        elif seg_idx == len(segments) - 1 and t >= t_outro_cta:
            stage_u = 1.0
            outro_zoom_u = _ease_in_out((t - t_outro_cta) / 0.55)
        else:
            stage_u = 1.0
            outro_zoom_u = 0.0

        mv_stage_alpha = stage_u * (1.0 - outro_zoom_u)

        # Draw upper MV / YouTube Evidence stage while mv_stage_alpha > 0.01
        if mv_stage_alpha > 0.01:
            if seg_idx == 0:
                # Stage shadow + YouTube Evidence Card (or morph to first watch frame at end of intro)
                ev_img = yt_evidence_card
                if t >= t_morph_start and first_watch_mv_frame is not None:
                    m_u = _ease_in_out((t - t_morph_start) / max(0.05, t_intro_end - t_morph_start))
                    ev_arr = np.asarray(yt_evidence_card.convert("RGB"), dtype=np.float32)
                    mv0_arr = first_watch_mv_frame.astype(np.float32)
                    mix_arr = np.clip(ev_arr * (1.0 - m_u) + mv0_arr * m_u, 0, 255).astype(np.uint8)
                    ev_rgb = mix_arr
                else:
                    ev_rgb = np.asarray(ev_img.convert("RGB"), dtype=np.uint8)

                sh_pad = Image.new("RGBA", (MV_W + 12, MV_H + 14), (0, 0, 0, 0))
                ImageDraw.Draw(sh_pad).rounded_rectangle([0, 0, MV_W + 11, MV_H + 13], radius=24, fill=(4, 5, 10, int(215 * mv_stage_alpha)))
                _alpha_composite_rgb(frame, sh_pad, MV_X0 - 6, MV_Y0 - 4)

                roi = frame[MV_Y0:MV_Y1, MV_X0:MV_X1].astype(np.float32)
                blended = ev_rgb.astype(np.float32) * mv_mask * mv_stage_alpha + roi * (1.0 - mv_mask * mv_stage_alpha)
                frame[MV_Y0:MV_Y1, MV_X0:MV_X1] = np.clip(blended, 0, 255).astype(np.uint8)
                _alpha_composite_rgb(frame, mv_stroke_pause, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=mv_stage_alpha)

                # Phase 3 animated cursor gliding to Play button & clicking
                if t >= t_cursor_start:
                    play_x, play_y = MV_X0 + MV_W // 2, MV_Y0 + 196
                    start_x, start_y = MV_X0 + MV_W - 110, MV_Y1 - 45
                    move_u = _ease_out_cubic((t - t_cursor_start) / max(0.05, t_cursor_click - t_cursor_start))
                    cx_cur = int(round(start_x + (play_x - start_x) * move_u))
                    cy_cur = int(round(start_y + (play_y - start_y) * move_u))
                    cur_sc = 1.0
                    ripple_u = 0.0
                    if t >= t_cursor_click:
                        click_dt = t - t_cursor_click
                        if click_dt < 0.16:
                            cur_sc = 1.0 - 0.18 * math.sin(math.pi * click_dt / 0.16)
                        ripple_u = min(1.3, click_dt / 0.42)
                    if t < t_morph_start + 0.18:
                        _draw_cursor_and_click(frame, cx_cur, cy_cur, cur_sc, ripple_u)
            else:
                # Standard MV Stage with shadow & rounded corners (fading smoothly during outro zoom)
                sh_pad = Image.new("RGBA", (MV_W + 12, MV_H + 14), (0, 0, 0, 0))
                ImageDraw.Draw(sh_pad).rounded_rectangle([0, 0, MV_W + 11, MV_H + 13], radius=24, fill=(4, 5, 10, int(215 * mv_stage_alpha)))
                _alpha_composite_rgb(frame, sh_pad, MV_X0 - 6, MV_Y0 - 4)

                roi = frame[MV_Y0:MV_Y1, MV_X0:MV_X1].astype(np.float32)
                blended_mv = mv_frame.astype(np.float32) * mv_mask * mv_stage_alpha + roi * (1.0 - mv_mask * mv_stage_alpha)
                frame[MV_Y0:MV_Y1, MV_X0:MV_X1] = np.clip(blended_mv, 0, 255).astype(np.uint8)

                # Optional 404 Rating Card overlay on finale
                if seg.get("is_rating") and rating_overlay is not None:
                    _alpha_composite_rgb(frame, rating_overlay, MV_X0, MV_Y0, opacity=min(1.0, t_local / 0.35) * mv_stage_alpha)
                elif kind != "watch":
                    _draw_center_pause_icon(frame, t_local, t)
                else:
                    if seg_idx > first_watch_idx and t_local <= 1.35:
                        _draw_skip_next_overlay(frame, t_local, 1.35, seg["clips"][0]["mv_start"], t)
                    elif cur_clip_idx > 0 and clip_local_elapsed <= 1.20:
                        _draw_skip_next_overlay(frame, clip_local_elapsed, 1.20, seg["clips"][cur_clip_idx]["mv_start"], t)

                if mv_stage_alpha > 0.25:
                    # Audio-reactive rounded glowing MV border when playing, clean rounded stroke when paused
                    if kind == "watch":
                        glow_op = mv_stage_alpha * float(np.clip(0.45 + 0.55 * m_rms + 0.12 * math.sin(t * 6.5), 0.35, 1.0))
                        hot_op = mv_stage_alpha * float(np.clip(0.18 + 0.72 * m_rms, 0.15, 0.92))
                        _alpha_composite_rgb(frame, mv_glow_play, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=glow_op)
                        _alpha_composite_rgb(frame, mv_stroke_play, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=mv_stage_alpha)
                        _alpha_composite_rgb(frame, mv_stroke_play_hot, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=hot_op)
                    else:
                        _alpha_composite_rgb(frame, mv_stroke_pause, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=mv_stage_alpha)

                    hud_im = Image.new("RGBA", (320, 40), (0, 0, 0, 0))
                    hd = ImageDraw.Draw(hud_im)
                    if kind == "watch":
                        hd.rounded_rectangle([0, 0, 140, 34], radius=17, fill=(14, 16, 24, 215), outline=(255, 90, 31, 220), width=2)
                        dot_a = 255 if int(t * 2) % 2 == 0 else 120
                        hd.ellipse([12, 10, 24, 22], fill=(255, 65, 54, dot_a))
                        hd.text((32, 7), "PLAYING", font=f_pill, fill=(255, 255, 255, 255))
                    else:
                        hd.rounded_rectangle([0, 0, 215, 34], radius=17, fill=(14, 16, 24, 225), outline=(245, 175, 45, 230), width=2)
                        hd.text((14, 7), "PAUSED  |  404 TALK", font=f_pill, fill=(255, 218, 100, 255))
                    _alpha_composite_rgb(frame, hud_im, MV_X0 + 14, MV_Y0 + 14, opacity=mv_stage_alpha)

                    sec_lbl = str(seg.get("section_label", "")).upper()
                    if sec_lbl:
                        sb = Image.new("RGBA", (300, 36), (0, 0, 0, 0))
                        sd = ImageDraw.Draw(sb)
                        tb = sd.textbbox((0, 0), sec_lbl, font=f_pill)
                        sw_px = tb[2] - tb[0] + 28
                        sd.rounded_rectangle([300 - sw_px, 0, 299, 32], radius=16, fill=(14, 16, 24, 205), outline=(255, 255, 255, 90), width=2)
                        sd.text((300 - sw_px + 14, 7), sec_lbl, font=f_pill, fill=(235, 240, 250, 255))
                        _alpha_composite_rgb(frame, sb, MV_X1 - 314, MV_Y0 + 14, opacity=mv_stage_alpha)

                    prog = float(np.clip(cur_mv_sec / total_mv_dur, 0.0, 1.0))
                    bar_y0 = MV_Y1 - 9
                    cv2.rectangle(frame, (MV_X0 + 26, bar_y0), (MV_X1 - 26, bar_y0 + 4), (40, 44, 58), -1)
                    prog_x1 = MV_X0 + 26 + int(round((MV_W - 52) * prog))
                    cv2.rectangle(frame, (MV_X0 + 26, bar_y0), (prog_x1, bar_y0 + 4), REAKSA_COLOR, -1)

        # 2. Active Speaker, Emotions & Caption Strip
        active_turn = None
        active_t_idx = -1
        for t_idx, turn in enumerate(seg["turns"]):
            if turn["start"] <= t <= turn["end"]:
                active_turn = turn
                active_t_idx = t_idx
                break

        r_expr, s_expr = "normal", "normal"
        if kind == "watch":
            r_expr, s_expr = "happy", "happy"
            for cue in seg.get("emotion_cues", []):
                if t_local >= float(cue.get("at_sec", 0.0)):
                    r_expr = str(cue.get("reaksa", r_expr))
                    s_expr = str(cue.get("sitha", s_expr))

        if active_turn is not None:
            if active_turn["speaker"] == "both":
                r_expr = str(active_turn.get("emotion", "laugh"))
                s_expr = str(active_turn.get("react_emotion", "laugh"))
            elif active_turn["speaker"] == "reaksa":
                r_expr = str(active_turn.get("emotion", r_expr))
                s_expr = str(active_turn.get("react_emotion", s_expr))
            else:
                s_expr = str(active_turn.get("emotion", s_expr))
                r_expr = str(active_turn.get("react_emotion", r_expr))
            cap_card = caption_cards.get(f"turn_{seg_idx}_{active_t_idx}")
        else:
            cap_card = caption_cards.get(f"banner_{seg_idx}")

        # 3. Dual-Host Studio Pods + Animated Sprites (intro glide & outro hosts-only zoom)
        if seg_idx == 0:
            pod_y_cur = int(round(320 + (870 - 320) * stage_u))
            cap_cy = int(round(880 + (794 - 880) * stage_u))
            base_head_sc = 0.72
        elif outro_zoom_u > 0.0:
            pod_y_cur = int(round(870 + (228 - 870) * outro_zoom_u))
            cap_cy = int(round(794 + (746 - 794) * outro_zoom_u))
            base_head_sc = 0.72 + 0.05 * outro_zoom_u
        else:
            pod_y_cur = 870
            cap_cy = 794
            base_head_sc = 0.72

        _alpha_composite_rgb(frame, pod_reaksa, 42, pod_y_cur)
        _alpha_composite_rgb(frame, pod_sitha, 572, pod_y_cur)

        if cap_card is not None:
            _alpha_composite_rgb(frame, cap_card, (W - cap_card.width) // 2, cap_cy - cap_card.height // 2)

        # Outro chroma-keyed Subscribe Green-Screen overlay (centered in lower stage)
        if outro_zoom_u > 0.35 and t >= t_sub_start:
            sub_f = int(round((t - t_sub_start) * FPS))
            if sub_frames and sub_f < len(sub_frames):
                sf_im = sub_frames[sub_f]
                _alpha_composite_rgb(frame, sf_im, (W - sf_im.width) // 2, 1045 - sf_im.height // 2)
            elif outro_cta_pill is not None:
                _alpha_composite_rgb(frame, outro_cta_pill, (W - outro_cta_pill.width) // 2, 1020 - outro_cta_pill.height // 2)

        r_rms = reaksa_rms[f_idx] if f_idx < len(reaksa_rms) else 0.0
        s_rms = sitha_rms[f_idx] if f_idx < len(sitha_rms) else 0.0
        r_speaking = active_turn is not None and active_turn["speaker"] in ("reaksa", "both")
        s_speaking = active_turn is not None and active_turn["speaker"] in ("sitha", "both")

        # Idle breath + beat nod + speech bounce
        r_bob = int(round(4.0 * math.sin(t * 2.4) + (6.0 * m_rms if kind == "watch" else 0.0) - (8.0 * r_rms if r_speaking else 0.0)))
        s_bob = int(round(4.0 * math.sin(t * 2.4 + 1.2) + (6.0 * m_rms if kind == "watch" else 0.0) - (8.0 * s_rms if s_speaking else 0.0)))

        r_scale = base_head_sc + (0.03 + 0.04 * r_rms if r_speaking else 0.0)
        s_scale = base_head_sc + (0.03 + 0.04 * s_rms if s_speaking else 0.0)
        r_angle = (3.2 * math.sin(t * 9.5) * min(1.0, r_rms * 1.4)) if r_speaking else (1.4 * math.sin(t * 5.5) * m_rms if kind == "watch" else 0.0)
        s_angle = (-3.2 * math.sin(t * 9.5) * min(1.0, s_rms * 1.4)) if s_speaking else (-1.4 * math.sin(t * 5.5) * m_rms if kind == "watch" else 0.0)

        r_bright = 1.0 if (r_speaking or not s_speaking) else 0.85
        s_bright = 1.0 if (s_speaking or not r_speaking) else 0.85

        head_cy_base = pod_y_cur + 188
        eq_y = pod_y_cur + 416

        _draw_host_sprite(
            frame,
            reaksa_sprites.get(r_expr, reaksa_sprites["normal"]),
            cx=275,
            cy=head_cy_base + r_bob,
            scale=r_scale,
            angle_deg=r_angle,
            halo_color=REAKSA_COLOR,
            halo_strength=min(1.0, 0.35 + r_rms * 0.9) if r_speaking else 0.10,
            brightness=r_bright,
        )
        _draw_host_sprite(
            frame,
            sitha_sprites.get(s_expr, sitha_sprites["normal"]),
            cx=805,
            cy=head_cy_base + s_bob,
            scale=s_scale,
            angle_deg=s_angle,
            halo_color=SITHA_COLOR,
            halo_strength=min(1.0, 0.35 + s_rms * 0.9) if s_speaking else 0.10,
            brightness=s_bright,
        )

        # Soundwave EQ bars beside active host nameplate
        if r_speaking:
            _draw_eq_bars(frame, 424, eq_y, r_rms, REAKSA_COLOR, t)
        if s_speaking:
            _draw_eq_bars(frame, 952, eq_y, s_rms, SITHA_COLOR, t)

        # 4. Beat-bouncing Circular 404 Watermark on Top-Right
        if kind == "watch":
            wm_beat = float(np.clip((m_rms - 0.12) * 1.8, 0.0, 1.0))
        else:
            wm_beat = 0.55 * (max(0.0, math.sin(2.0 * math.pi * (84.0 / 60.0) * t)) ** 4)
        _draw_beat_watermark(frame, wm_404_rgba, wm_beat, t)

        # 5. Long smooth cinematic fade-to-black at the end of the video
        rem = (total_frames - 1 - f_idx) / float(FPS)
        if rem <= outro_fade_sec + outro_hold_black_sec:
            if rem <= outro_hold_black_sec:
                frame.fill(0)
            else:
                u = (rem - outro_hold_black_sec) / outro_fade_sec
                fade = float(max(0.0, min(1.0, u))) ** 1.35
                frame = np.clip(frame.astype(np.float32) * fade, 0, 255).astype(np.uint8)

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg render failed for {ep_id}")

    print(f"[VIDEO DONE] Saved 4:5 1080p master -> {out_video}")
    return out_video
