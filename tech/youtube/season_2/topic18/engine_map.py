"""
2.5D Phnom Penh Map Parallax Engine (1920x1080 @ 30fps)
Skill Inspiration: https://github.com/sanskarprajapati/parallax-doc

Visual Identity (Unique to Season 2 Topic #18):
- Stylized twilight indigo-navy Phnom Penh city map backdrop with drifting parallax street grid,
  Mekong/Tonle Sap twilight river curve, and orbiting emerald/magenta/cyan city-light gradient pools
- 2.5D Mini Phnom Penh Live Map Tracking Stage (`SHOP` -> curved route -> gliding `RIDER` pin -> `HOME`)
- Active map dossier cards with corner-only neon brackets (no double full perimeter outline border)
- Animated bottom WebSocket/GPS strip + 5 animated icons (`y=1004..1056`, outside Safe Area)
- Top-Right Tech Time Watermark Logo outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- Voice-Synced Blur-Reveal (`LOCKED •••`) + Randomized Checklist Completion (Pink Strike / Emerald ✓)
"""

from __future__ import annotations

import hashlib
import math
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
ASSETS_REF_DIR = TOPIC_DIR / "assets_ref"
KHMER_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
LOGOS_DIR = ROOT_DIR / "assets/logos"
WATERMARK_PATH = LOGOS_DIR / "tech/tech_time_transparent.png"

W, H = 1920, 1080
FPS = 30

SAFE_X0 = 160
SAFE_X1 = 1760
SAFE_W = SAFE_X1 - SAFE_X0  # 1600
SAFE_Y0 = 96
SAFE_Y1 = 984
SAFE_H = SAFE_Y1 - SAFE_Y0  # 888

# 2.5D Twilight Phnom Penh Map Palette
MAP_PANEL = (14, 24, 42)
MAP_DONE = (10, 18, 32)
INK_WHITE = "#F8FAFC"
INK_SUB = "#CBD5E1"

RIDER_MINT = (16, 212, 146)
RIDER_MINT_HEX = "#34D399"
PANDA_PINK = (244, 63, 128)
PANDA_PINK_HEX = "#FB7185"
WS_CYAN = (34, 211, 238)
WS_CYAN_HEX = "#38BDF8"
GPS_AMBER = (245, 178, 38)
GPS_AMBER_HEX = "#FBBF24"

_TEXT_RAM_CACHE: Dict[str, Image.Image] = {}
_LOGO_RAM_CACHE: Dict[Tuple[str, int], Image.Image] = {}
_REF_RAM_CACHE: Dict[Tuple[str, int, int, bool], Optional[np.ndarray]] = {}
_GLOW_MASK_CACHE: Dict[Tuple[int, int, int, int], np.ndarray] = {}
_BG_LOW_NX: Optional[np.ndarray] = None
_BG_LOW_NY: Optional[np.ndarray] = None


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_out_back(x: float) -> float:
    x = max(0.0, min(1.0, x))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)


def render_khmer_png(
    text: str,
    font_size: int,
    max_width: int,
    hex_color: str,
    cache_dir: Path,
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
) -> Image.Image:
    if "ៀវ" in text and "battambang" in font_name.lower():
        font_name = "KhmerMN-Bold"
    key_raw = f"{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}"
    h = hashlib.sha1(key_raw.encode("utf-8")).hexdigest()[:16]
    if h in _TEXT_RAM_CACHE:
        return _TEXT_RAM_CACHE[h]
    cache_dir.mkdir(parents=True, exist_ok=True)
    png_p = cache_dir / f"km_{h}.png"
    if not png_p.exists():
        subprocess.check_call([
            str(KHMER_BIN),
            text,
            str(font_size),
            str(max_width),
            hex_color.lstrip("#"),
            str(png_p),
            align,
            str(shadow),
            font_name,
            "0.0",
            "000000",
        ])
    im = Image.open(png_p).convert("RGBA")
    alpha = np.array(im.getchannel("A"))
    rows = np.where(alpha.max(axis=1) > 8)[0]
    cols = np.where(alpha.max(axis=0) > 8)[0]
    if len(rows) > 0 and len(cols) > 0:
        im = im.crop((
            max(0, int(cols[0]) - 4),
            max(0, int(rows[0]) - 4),
            min(im.width, int(cols[-1]) + 6),
            min(im.height, int(rows[-1]) + 6),
        ))
    _TEXT_RAM_CACHE[h] = im
    return im


def load_logo(name: str, size: int) -> Optional[Image.Image]:
    key = (name, size)
    if key in _LOGO_RAM_CACHE:
        return _LOGO_RAM_CACHE[key]
    p = LOGOS_DIR / f"{name}.png"
    if not p.exists():
        return None
    im = Image.open(p).convert("RGBA")
    im.thumbnail((size, size), Image.Resampling.LANCZOS)
    _LOGO_RAM_CACHE[key] = im
    return im


def load_watermark(width: int = 136) -> np.ndarray:
    im = Image.open(WATERMARK_PATH).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    new_h = max(1, int(round(im.height * (width / float(im.width)))))
    im = im.resize((width, new_h), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.uint8)


def load_ref_image(filename: str, max_w: int, max_h: int, light_backing: bool = False) -> Optional[np.ndarray]:
    """Load, aspect-fit, and rounded-frame an official reference diagram from assets_ref/."""
    key = (filename, max_w, max_h, light_backing)
    if key in _REF_RAM_CACHE:
        return _REF_RAM_CACHE[key]
    p = ASSETS_REF_DIR / filename
    if not p.exists():
        _REF_RAM_CACHE[key] = None
        return None
    src = Image.open(p).convert("RGBA")
    pad = 12 if light_backing else 6
    avail_w = max(40, max_w - pad * 2)
    avail_h = max(40, max_h - pad * 2)
    scale = min(avail_w / float(src.width), avail_h / float(src.height))
    nw = max(1, int(round(src.width * scale)))
    nh = max(1, int(round(src.height * scale)))
    src = src.resize((nw, nh), Image.Resampling.LANCZOS)

    fw, fh = nw + pad * 2, nh + pad * 2
    card = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    bg_col = (248, 250, 252, 255) if light_backing else (8, 16, 30, 245)
    ImageDraw.Draw(card).rounded_rectangle([0, 0, fw - 1, fh - 1], radius=16, fill=bg_col, outline=WS_CYAN + (210,), width=2)
    card.alpha_composite(src, (pad, pad))

    mask = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, fw - 1, fh - 1], radius=16, fill=255)
    card.putalpha(Image.composite(card.getchannel("A"), Image.new("L", (fw, fh), 0), mask))
    arr = np.array(card, dtype=np.uint8)
    _REF_RAM_CACHE[key] = arr
    return arr


def build_map_bg() -> np.ndarray:
    """Static 2.5D twilight Phnom Penh city-map backdrop (used by thumbnail generator)."""
    return render_animated_map_bg(2.0)


def render_animated_map_bg(global_t: float) -> np.ndarray:
    """Render fast parallax twilight Phnom Penh map with orbiting emerald/cyan/magenta pools."""
    global _BG_LOW_NX, _BG_LOW_NY
    bw, bh = W // 4, H // 4
    if _BG_LOW_NX is None or _BG_LOW_NY is None:
        yy_l, xx_l = np.mgrid[0:bh, 0:bw].astype(np.float32)
        _BG_LOW_NX = xx_l / float(bw)
        _BG_LOW_NY = yy_l / float(bh)
    nx, ny = _BG_LOW_NX, _BG_LOW_NY

    p1 = global_t * 0.36
    p2 = global_t * 0.29
    p3 = global_t * 0.44

    c1x = 0.24 + 0.16 * math.sin(p1)
    c1y = 0.28 + 0.14 * math.cos(p1 * 0.85)
    h1 = np.exp(-((nx - c1x) ** 2 / 0.26 + (ny - c1y) ** 2 / 0.28))

    c2x = 0.78 + 0.15 * math.cos(p2)
    c2y = 0.72 + 0.14 * math.sin(p2 * 0.90)
    h2 = np.exp(-((nx - c2x) ** 2 / 0.26 + (ny - c2y) ** 2 / 0.28))

    c3x = 0.52 + 0.24 * math.sin(p3 * 0.70)
    c3y = 0.52 + 0.20 * math.cos(p3)
    h3 = np.exp(-((nx - c3x) ** 2 / 0.32 + (ny - c3y) ** 2 / 0.26))

    m1 = 0.5 + 0.5 * math.sin(global_t * 0.34)
    m2 = 0.5 + 0.5 * math.cos(global_t * 0.28)

    # Stylized Mekong/Tonle Sap river band cutting diagonally along right margin
    river_dist = np.abs((nx - 0.88) + 0.10 * np.sin(ny * 4.5 + global_t * 0.2))
    river = np.exp(-(river_dist ** 2) / 0.0035)

    r = 7.0 + h1 * (8.0 * (1.0 - m1) + 34.0 * m1) + h2 * (10.0 * (1.0 - m2) + 6.0 * m2) + h3 * 12.0 + river * 4.0
    g = 12.0 + h1 * (26.0 * (1.0 - m1) + 10.0 * m1) + h2 * (30.0 * (1.0 - m2) + 22.0 * m2) + h3 * 18.0 + river * 20.0
    b = 24.0 + h1 * (28.0 * (1.0 - m1) + 36.0 * m1) + h2 * (46.0 * (1.0 - m2) + 42.0 * m2) + h3 * 36.0 + river * 38.0

    low_rgb = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    out = cv2.resize(low_rgb, (W, H), interpolation=cv2.INTER_LINEAR)

    # Parallax drifting city avenue grid (gentle city scroll)
    dx = int((global_t * 14.0) % 96)
    dy = int((global_t * 8.0) % 96)
    grid_col = np.array([10, 20, 34], dtype=np.uint8)
    out[dy::96, :] = cv2.add(out[dy::96, :], np.broadcast_to(grid_col, out[dy::96, :].shape))
    out[:, dx::96] = cv2.add(out[:, dx::96], np.broadcast_to(grid_col, out[:, dx::96].shape))

    # Subtle outer map frame + corner GPS ticks
    cv2.rectangle(out, (14, 14), (W - 15, H - 15), (26, 62, 86), 2)
    for cx, cy in [(44, 44), (44, H - 44), (W - 44, H - 44)]:
        cv2.circle(out, (cx, cy), 8, (16, 160, 128), 2, cv2.LINE_AA)
    return out


def get_glow_mask(w: int, h: int, radius: int, blur_r: int = 24) -> np.ndarray:
    qw, qh = (w // 4) * 4, (h // 4) * 4
    key = (qw, qh, radius, blur_r)
    if key in _GLOW_MASK_CACHE:
        return _GLOW_MASK_CACHE[key]
    pad = blur_r * 2
    mw, mh = qw + pad * 2, qh + pad * 2
    m = Image.new("L", (mw, mh), 0)
    ImageDraw.Draw(m).rounded_rectangle([pad, pad, pad + qw, pad + qh], radius=radius, fill=255)
    arr = np.array(m, dtype=np.float32) / 255.0
    k = blur_r * 2 + 1
    blurred = cv2.GaussianBlur(arr, (k, k), blur_r * 0.65)
    _GLOW_MASK_CACHE[key] = blurred
    return blurred


def apply_map_glow_roi(
    canvas_rgb: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int,
    color_rgb: Tuple[int, int, int],
    strength: float,
    blur_r: int = 24,
) -> None:
    if strength <= 0.01:
        return
    mask = get_glow_mask(w, h, radius, blur_r)
    pad = blur_r * 2
    gx0, gy0 = x - pad, y - pad
    mh, mw = mask.shape
    cx0, cy0 = max(0, gx0), max(0, gy0)
    cx1, cy1 = min(W, gx0 + mw), min(H, gy0 + mh)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    mx0, my0 = cx0 - gx0, cy0 - gy0
    a = (mask[my0 : my0 + (cy1 - cy0), mx0 : mx0 + (cx1 - cx0)] * strength)[..., None]
    roi = canvas_rgb[cy0:cy1, cx0:cx1].astype(np.float32)
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(roi * (1.0 - a * 0.44) + col * (a * 0.80), 0, 255).astype(np.uint8)


def paste_rgba_np(dst_rgb: np.ndarray, src_rgba: np.ndarray, x: int, y: int, opacity: float = 1.0) -> None:
    if opacity <= 0.005:
        return
    sh, sw = src_rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + sw), min(H, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0, sy0 = x0 - x, y0 - y
    patch = src_rgba[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    alpha = (patch[..., 3:4].astype(np.float32) / 255.0) * opacity
    roi = dst_rgb[y0:y1, x0:x1].astype(np.float32)
    fg = patch[..., :3].astype(np.float32)
    dst_rgb[y0:y1, x0:x1] = np.clip(roi * (1.0 - alpha) + fg * alpha, 0, 255).astype(np.uint8)


def _detect_text_strike_lines(im: Image.Image, base_x: int, base_y: int) -> List[Tuple[int, int, int]]:
    alpha = np.array(im.getchannel("A"))
    row_has = alpha.max(axis=1) > 40
    runs: List[Tuple[int, int]] = []
    in_run, r0 = False, 0
    for r, has in enumerate(row_has):
        if has and not in_run:
            r0, in_run = r, True
        elif not has and in_run:
            runs.append((r0, r - 1))
            in_run = False
    if in_run:
        runs.append((r0, len(row_has) - 1))
    merged: List[Tuple[int, int]] = []
    for a, b in runs:
        if merged and (a - merged[-1][1]) < 10:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    lines: List[Tuple[int, int, int]] = []
    for a, b in merged:
        if (b - a) < 10:
            continue
        band = alpha[a : b + 1, :]
        cols = np.where(band.max(axis=0) > 40)[0]
        if len(cols) == 0:
            continue
        mid_r = a + int((b - a) * 0.52)
        lines.append((base_x + int(cols[0]), base_x + int(cols[-1]), base_y + mid_r))
    return lines


def draw_map_parallax_stage(
    frame_rgb: np.ndarray,
    hx: int,
    hy: int,
    bw: int,
    bh: int,
    global_t: float,
    visual: str,
    active_speaker: str,
    active_slot: int = 0,
    slot_progress: float = 0.5,
) -> None:
    """Draw a mini 2.5D twilight Phnom Penh map with moving Rider pin & WebSocket packet arc."""
    px0, py0 = hx + 22, hy + 24
    px1, py1 = hx + bw - 22, hy + bh - 128

    cv2.rectangle(frame_rgb, (px0, py0), (px1, py1), (8, 16, 30), -1)
    cv2.rectangle(frame_rgb, (px0, py0), (px1, py1), WS_CYAN, 2, cv2.LINE_AA)

    # Map streets grid inside viewport
    for sx in range(px0 + 28, px1 - 10, 46):
        cv2.line(frame_rgb, (sx, py0 + 4), (sx, py1 - 4), (18, 36, 62), 1)
    for sy in range(py0 + 28, py1 - 10, 46):
        cv2.line(frame_rgb, (px0 + 4, sy), (px1 - 4, sy), (18, 36, 62), 1)

    # Stylized Mekong river strip on right of mini map
    riv_pts = np.array([
        [px1 - 48, py0 + 6],
        [px1 - 28, (py0 + py1) // 2],
        [px1 - 42, py1 - 6],
        [px1 - 6, py1 - 6],
        [px1 - 6, py0 + 6],
    ], dtype=np.int32)
    cv2.fillPoly(frame_rgb, [riv_pts], (14, 48, 86), cv2.LINE_AA)

    # Polyline delivery route from Shop -> Waypoint1 -> Waypoint2 -> Customer Home
    w0 = (px0 + 38, py0 + 52)
    w1 = (px0 + 138, py0 + 96)
    w2 = (px0 + 96, py1 - 92)
    w3 = (px1 - 68, py1 - 44)
    route = [w0, w1, w2, w3]
    for i in range(len(route) - 1):
        cv2.line(frame_rgb, route[i], route[i + 1], (14, 148, 118), 5, cv2.LINE_AA)
        cv2.line(frame_rgb, route[i], route[i + 1], RIDER_MINT, 2, cv2.LINE_AA)

    # Shop & Home pins
    cv2.circle(frame_rgb, w0, 8, PANDA_PINK, -1, cv2.LINE_AA)
    cv2.circle(frame_rgb, w3, 8, GPS_AMBER, -1, cv2.LINE_AA)
    cv2.putText(frame_rgb, "SHOP", (w0[0] + 12, w0[1] + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (253, 164, 175), 1, cv2.LINE_AA)
    cv2.putText(frame_rgb, "YOU", (w3[0] - 42, w3[1] + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (253, 230, 138), 1, cv2.LINE_AA)

    is_bug_cold = (visual == "mp_cold_open" and active_slot == 0)
    if is_bug_cold:
        # Jumpy teleport bug over buildings + draining battery
        jump_spots = [
            (px0 + 52, py0 + 70),
            (px1 - 74, py0 + 110),
            (px0 + 62, py1 - 135),
            (px1 - 70, py1 - 72),
        ]
        ji = int(global_t * 1.15) % len(jump_spots)
        prev_j = jump_spots[(ji - 1) % len(jump_spots)]
        cur_j = jump_spots[ji]
        cv2.line(frame_rgb, prev_j, cur_j, PANDA_PINK, 2, cv2.LINE_AA)
        rx, ry = cur_j
        cv2.circle(frame_rgb, (rx, ry), 24, PANDA_PINK, 2, cv2.LINE_AA)
        cv2.circle(frame_rgb, (rx, ry), 9, PANDA_PINK, -1, cv2.LINE_AA)
        cv2.circle(frame_rgb, (rx, ry), 4, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.rectangle(frame_rgb, (px0 + 12, py0 + 12), (px0 + 126, py0 + 36), (120, 20, 48), -1)
        cv2.putText(frame_rgb, "BAT: 14% LOW!", (px0 + 18, py0 + 29), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (255, 210, 220), 1, cv2.LINE_AA)
    else:
        # Gliding smoothly interpolated Rider pin along route!
        u = (global_t * 0.22) % 1.0
        seg_f = u * 3.0
        si = min(2, int(seg_f))
        sf_t = seg_f - si
        rx = int(route[si][0] + (route[si + 1][0] - route[si][0]) * sf_t)
        ry = int(route[si][1] + (route[si + 1][1] - route[si][1]) * sf_t)
        halo_r = int(12 + 5 * (0.5 + 0.5 * math.sin(global_t * 5.0)))
        cv2.circle(frame_rgb, (rx, ry), halo_r, (14, 110, 88), 2, cv2.LINE_AA)
        cv2.circle(frame_rgb, (rx, ry), 9, RIDER_MINT, -1, cv2.LINE_AA)
        cv2.circle(frame_rgb, (rx, ry), 4, (255, 255, 255), -1, cv2.LINE_AA)

    # Bottom status pill inside stage
    bar_text = "POLLING: JUMPING!" if is_bug_cold else "WS 42ms • SMOOTH LERP"
    bar_col = PANDA_PINK if is_bug_cold else (16, 168, 120)
    cv2.rectangle(frame_rgb, (px0 + 12, py1 + 12), (px1 - 12, py1 + 42), bar_col, -1)
    cv2.putText(frame_rgb, bar_text, (px0 + 22, py1 + 32), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (255, 255, 255), 1, cv2.LINE_AA)


def _km_label(
    text: str,
    fs: int,
    max_w: int,
    hex_col: str,
    cache_dir: Path,
    align: str = "left",
) -> np.ndarray:
    im = render_khmer_png(text, fs, max_w, hex_col, cache_dir, align, 0, "Battambang-Black")
    return np.array(im, dtype=np.uint8)


def _draw_code_box(
    frame: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    title: str,
    lines: List[Tuple[str, Tuple[int, int, int]]],
    progress: float,
    global_t: float,
    border_col: Tuple[int, int, int] = WS_CYAN,
) -> None:
    """Draw a dark IDE code window with Re-Motion sequential line typing + blinking cursor."""
    cv2.rectangle(frame, (x0, y0), (x1, y1), (7, 13, 25), -1)
    cv2.rectangle(frame, (x0, y0), (x1, y1), border_col, 2, cv2.LINE_AA)
    cv2.rectangle(frame, (x0 + 2, y0 + 2), (x1 - 2, y0 + 34), (16, 30, 54), -1)
    for di, dc in enumerate([(244, 63, 94), (245, 178, 38), (16, 212, 146)]):
        cv2.circle(frame, (x0 + 18 + di * 16, y0 + 18), 5, dc, -1, cv2.LINE_AA)
    cv2.putText(frame, title, (x0 + 68, y0 + 23), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (203, 213, 225), 1, cv2.LINE_AA)

    n_lines = max(1, len(lines))
    total_chars = sum(max(1, len(txt)) for txt, _ in lines)
    budget = int(total_chars * max(0.42, min(1.0, progress * 2.2)))
    cy = y0 + 60
    line_step = max(24, min(34, (y1 - y0 - 52) // n_lines))
    used = 0
    cursor_drawn = False
    for idx, (txt, col) in enumerate(lines):
        rem = max(0, budget - used)
        used += max(1, len(txt))
        shown = txt[:rem] if rem < len(txt) else txt
        if shown:
            cv2.putText(frame, f"{idx + 1}", (x0 + 14, cy), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (71, 85, 105), 1, cv2.LINE_AA)
            cv2.putText(frame, shown, (x0 + 38, cy), cv2.FONT_HERSHEY_SIMPLEX, 0.50, col, 1, cv2.LINE_AA)
        is_active_line = (not cursor_drawn) and ((rem < len(txt)) or (idx == n_lines - 1))
        if is_active_line and int(global_t * 3.0) % 2 == 0:
            tw = cv2.getTextSize(shown, cv2.FONT_HERSHEY_SIMPLEX, 0.50, 1)[0][0]
            cv2.rectangle(frame, (x0 + 42 + tw, cy - 14), (x0 + 50 + tw, cy + 3), border_col, -1)
            cursor_drawn = True
        cy += line_step


def draw_remotion_subscene(
    frame: np.ndarray,
    sx: int,
    sy: int,
    sw: int,
    sh: int,
    visual: str,
    slot: int,
    slot_t: float,
    slot_progress: float,
    global_t: float,
    cache_dir: Path,
) -> None:
    """Render synchronized Re-Motion coding / architecture / map sub-scene inside the split stage."""
    reveal = ease_out_cubic(slot_t / 0.30)

    # Outer twilight glass stage + corner accent brackets
    stage_accents = {
        ("mp_polling_vs_ws", 0): PANDA_PINK,
        ("mp_polling_vs_ws", 1): RIDER_MINT,
        ("mp_polling_vs_ws", 2): WS_CYAN,
        ("mp_gps_smoothing", 0): PANDA_PINK,
        ("mp_gps_smoothing", 1): RIDER_MINT,
        ("mp_gps_smoothing", 2): WS_CYAN,
        ("mp_battery_survival", 0): RIDER_MINT,
        ("mp_battery_survival", 1): GPS_AMBER,
        ("mp_battery_survival", 2): WS_CYAN,
        ("mp_reconnect_heartbeat", 0): GPS_AMBER,
        ("mp_reconnect_heartbeat", 1): PANDA_PINK,
        ("mp_reconnect_heartbeat", 2): RIDER_MINT,
        ("mp_chat_architecture", 0): WS_CYAN,
        ("mp_chat_architecture", 1): RIDER_MINT,
        ("mp_chat_architecture", 2): GPS_AMBER,
        ("mp_backend_scale", 0): RIDER_MINT,
        ("mp_backend_scale", 1): WS_CYAN,
        ("mp_backend_scale", 2): PANDA_PINK,
    }
    acc = stage_accents.get((visual, slot), WS_CYAN)
    apply_map_glow_roi(frame, sx + 8, sy + 8, sw - 16, sh - 16, 22, acc, strength=0.45 * reveal, blur_r=22)

    shell = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shell)
    ds.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=12, fill=MAP_PANEL + (250,), outline=None)
    br = 34
    c_b = acc + (255,)
    ds.line([(4, br + 4), (4, 4), (br + 4, 4)], fill=c_b, width=5)
    ds.line([(sw - br - 5, 4), (sw - 5, 4), (sw - 5, br + 4)], fill=c_b, width=5)
    ds.line([(4, sh - br - 5), (4, sh - 5), (br + 4, sh - 5)], fill=c_b, width=5)
    ds.line([(sw - br - 5, sh - 5), (sw - 5, sh - 5), (sw - 5, sh - br - 5)], fill=c_b, width=5)
    paste_rgba_np(frame, np.array(shell, dtype=np.uint8), sx, sy, opacity=1.0)

    # Top Re-Motion Live Telemetry Header Strip inside stage
    hx0, hy0, hx1, hy1 = sx + 22, sy + 20, sx + sw - 22, sy + 64
    cv2.rectangle(frame, (hx0, hy0), (hx1, hy1), (10, 18, 34), -1)
    cv2.rectangle(frame, (hx0, hy0), (hx1, hy1), acc, 2, cv2.LINE_AA)
    pulse_dot = RIDER_MINT if int(global_t * 2.5) % 2 == 0 else acc
    cv2.circle(frame, (hx0 + 20, (hy0 + hy1) // 2), 6, pulse_dot, -1, cv2.LINE_AA)

    titles = {
        ("mp_polling_vs_ws", 0): "LIVE CODE • 1S HTTP POLLING OVERLOAD",
        ("mp_polling_vs_ws", 1): "WSS:// • FULL-DUPLEX 40MS TUNNEL",
        ("mp_polling_vs_ws", 2): "SSE (1-WAY) VS WEBSOCKETS (2-WAY)",
        ("mp_gps_smoothing", 0): "PHNOM PENH FLYOVER • RAW GPS ±30M",
        ("mp_gps_smoothing", 1): "RE-MOTION LERP(A, B, T) + BEARING",
        ("mp_gps_smoothing", 2): "NOISE FILTER (>40M DROP) + SNAP",
        ("mp_battery_survival", 0): "ADAPTIVE GPS • DISTANCEFILTER: 15M",
        ("mp_battery_survival", 1): "ANDROID FOREGROUND SERVICE (OFFICIAL)",
        ("mp_battery_survival", 2): "CUSTOMER LIFECYCLE GUARD (PAUSED)",
        ("mp_reconnect_heartbeat", 0): "ELEVATOR WIFI->4G • PING/PONG CHECK",
        ("mp_reconnect_heartbeat", 1): "BACKOFF + RANDOM JITTER (ANTI-DDOS)",
        ("mp_reconnect_heartbeat", 2): "DELTA SYNC • ZERO LOST MESSAGES",
        ("mp_chat_architecture", 0): "OPTIMISTIC UI • 0MS + CLIENT_UUID",
        ("mp_chat_architecture", 1): "STATUS PIPELINE • SENDING -> ACK -> READ",
        ("mp_chat_architecture", 2): "OFFLINE PUSH • FCM / APNS FALLBACK",
        ("mp_backend_scale", 0): "REDIS RAM GEOADD / GEOSEARCH 1MS",
        ("mp_backend_scale", 1): "REDIS PUB/SUB • MULTI-NODE FAN-OUT",
        ("mp_backend_scale", 2): "PRIVACY ROOM GUARD • AUTO CLOSE",
    }
    cv2.putText(frame, titles.get((visual, slot), "REAL-TIME EXPLAINER"), (hx0 + 38, hy0 + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (248, 250, 252), 1, cv2.LINE_AA)

    cx0, cy0 = sx + 22, sy + 82
    cw, ch = sw - 44, sh - 104
    cx1, cy1 = cx0 + cw, cy0 + ch

    # ───────────────── CHAPTER 01: TRANSPORT WARS ─────────────────
    if visual == "mp_polling_vs_ws":
        if slot == 0:
            # Re-Motion Code Editor showing 1s GET /rider/location + Network Overload
            _draw_code_box(
                frame,
                cx0,
                cy0,
                cx1,
                cy0 + 210,
                "driver_poll_bug.dart  (BAD)",
                [
                    ("// Fires GET /rider/location every 1s!", (148, 163, 184)),
                    ("Timer.periodic(Duration(seconds: 1), (_) {", (244, 114, 182)),
                    ("  http.get('/rider/location'); // +TLS", (253, 224, 71)),
                    ("}); // 1,000 drivers = 1,000 Req/sec!", (248, 113, 113)),
                ],
                slot_progress,
                global_t,
                border_col=PANDA_PINK,
            )

            # Bottom animation: Mobile firing endless GET + TLS storm -> Overheating Server
            ny0, ny1 = cy0 + 232, cy1
            cv2.rectangle(frame, (cx0, ny0), (cx1, ny1), (10, 17, 31), -1)
            cv2.rectangle(frame, (cx0, ny0), (cx1, ny1), (60, 32, 54), 2, cv2.LINE_AA)
            mob_x, srv_x = cx0 + 82, cx1 - 88
            ymid = (ny0 + ny1) // 2 + 12
            # Mobile box
            cv2.rectangle(frame, (mob_x - 56, ymid - 66), (mob_x + 56, ymid + 66), (20, 34, 60), -1)
            cv2.rectangle(frame, (mob_x - 56, ymid - 66), (mob_x + 56, ymid + 66), WS_CYAN, 2, cv2.LINE_AA)
            cv2.putText(frame, "1,000", (mob_x - 32, ymid - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (248, 250, 252), 2, cv2.LINE_AA)
            cv2.putText(frame, "DRIVERS", (mob_x - 42, ymid + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (148, 163, 184), 1, cv2.LINE_AA)
            cv2.putText(frame, "BAT -2h", (mob_x - 36, ymid + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.45, PANDA_PINK, 1, cv2.LINE_AA)

            # Server box pulsing red
            pulse_s = 0.5 + 0.5 * math.sin(global_t * 9.0)
            scol = (244, int(40 + 40 * pulse_s), 96)
            cv2.rectangle(frame, (srv_x - 62, ymid - 68), (srv_x + 62, ymid + 68), (44, 14, 30), -1)
            cv2.rectangle(frame, (srv_x - 62, ymid - 68), (srv_x + 62, ymid + 68), scol, 3, cv2.LINE_AA)
            cv2.putText(frame, "BACKEND", (srv_x - 44, ymid - 22), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(frame, "CPU 99%", (srv_x - 42, ymid + 8), cv2.FONT_HERSHEY_SIMPLEX, 0.54, PANDA_PINK, 2, cv2.LINE_AA)
            cv2.putText(frame, "TLS FLOOD", (srv_x - 46, ymid + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.42, GPS_AMBER, 1, cv2.LINE_AA)

            # Animated red GET + TLS packets spamming rightwards
            ax0, ax1 = mob_x + 64, srv_x - 70
            for lane_i, dy_l in enumerate([-36, 0, 36]):
                ly = ymid + dy_l
                cv2.line(frame, (ax0, ly), (ax1, ly), (68, 30, 50), 2, cv2.LINE_AA)
                p_u = (global_t * 1.45 + lane_i * 0.33) % 1.0
                px = int(ax0 + p_u * (ax1 - ax0 - 76))
                cv2.rectangle(frame, (px, ly - 13), (px + 78, ly + 13), PANDA_PINK, -1)
                lbl = "GET /loc" if lane_i != 1 else "TLS SYN!"
                cv2.putText(frame, lbl, (px + 6, ly + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)

            req_cnt = int(1000 * min(1.0, slot_progress * 1.25))
            cv2.rectangle(frame, (cx0 + 18, ny0 + 14), (cx1 - 18, ny0 + 50), (62, 16, 36), -1)
            cv2.putText(frame, f"LIVE LOAD: {req_cnt:,} REQ / SEC  |  HEAVY TLS HANDSHAKE!", (cx0 + 34, ny0 + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (254, 205, 211), 1, cv2.LINE_AA)

        elif slot == 1:
            # Prominent wss:// displayed cleanly while host does NOT speak "(wss://)"
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy0 + 82), (8, 44, 52), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy0 + 82), RIDER_MINT, 3, cv2.LINE_AA)
            cv2.putText(frame, "wss://api.app/live", (cx0 + 110, cy0 + 52), cv2.FONT_HERSHEY_SIMPLEX, 1.05, (110, 231, 183), 2, cv2.LINE_AA)

            # Single persistent bidirectional pipe
            ty0, ty1 = cy0 + 114, cy1 - 120
            cv2.rectangle(frame, (cx0, ty0), (cx1, ty1), (10, 18, 34), -1)
            cv2.rectangle(frame, (cx0, ty0), (cx1, ty1), (22, 78, 99), 2, cv2.LINE_AA)
            my = (ty0 + ty1) // 2
            cv2.rectangle(frame, (cx0 + 20, my - 56), (cx0 + 144, my + 56), (14, 52, 68), -1)
            cv2.rectangle(frame, (cx0 + 20, my - 56), (cx0 + 144, my + 56), WS_CYAN, 2, cv2.LINE_AA)
            cv2.putText(frame, "PHONE", (cx0 + 48, my + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx1 - 144, my - 56), (cx1 - 20, my + 56), (12, 56, 48), -1)
            cv2.rectangle(frame, (cx1 - 144, my - 56), (cx1 - 20, my + 56), RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "SERVER", (cx1 - 120, my + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 1, cv2.LINE_AA)

            # Pipe body
            px0, px1 = cx0 + 152, cx1 - 152
            cv2.rectangle(frame, (px0, my - 34), (px1, my + 34), (10, 42, 58), -1)
            cv2.line(frame, (px0, my - 34), (px1, my - 34), RIDER_MINT, 3, cv2.LINE_AA)
            cv2.line(frame, (px0, my + 34), (px1, my + 34), WS_CYAN, 3, cv2.LINE_AA)

            # Packet 1: GPS UP ->
            u1 = (global_t * 0.9) % 1.0
            x_up = int(px0 + u1 * (px1 - px0 - 92))
            cv2.rectangle(frame, (x_up, my - 26), (x_up + 92, my - 2), RIDER_MINT, -1)
            cv2.putText(frame, "40B GPS ->", (x_up + 6, my - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (6, 24, 18), 1, cv2.LINE_AA)
            # Packet 2: <- CHAT DOWN
            u2 = (global_t * 0.75 + 0.5) % 1.0
            x_dn = int(px1 - 92 - u2 * (px1 - px0 - 92))
            cv2.rectangle(frame, (x_dn, my + 2), (x_dn + 92, my + 26), WS_CYAN, -1)
            cv2.putText(frame, "<- CHAT", (x_dn + 14, my + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (6, 20, 32), 1, cv2.LINE_AA)

            # Stats footer
            cv2.rectangle(frame, (cx0, cy1 - 96), (cx1, cy1), (12, 48, 42), -1)
            cv2.rectangle(frame, (cx0, cy1 - 96), (cx1, cy1), RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "1 TCP CONNECTION  •  40 BYTES / FRAME  •  40ms LATENCY", (cx0 + 26, cy1 - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (209, 250, 229), 1, cv2.LINE_AA)

        else:
            # Slot 2: SSE 1-Way vs WS 2-Way comparison diagram
            mid_y = (cy0 + cy1) // 2
            # Top: SSE
            cv2.rectangle(frame, (cx0, cy0), (cx1, mid_y - 16), (12, 24, 44), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, mid_y - 16), WS_CYAN, 2, cv2.LINE_AA)
            cv2.putText(frame, "SSE (Server-Sent Events) • HTTP 1-WAY", (cx0 + 22, cy0 + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.58, WS_CYAN, 2, cv2.LINE_AA)
            cv2.putText(frame, "SERVER", (cx0 + 30, cy0 + 130), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(frame, "CUSTOMER", (cx1 - 140, cy0 + 130), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.line(frame, (cx0 + 130, cy0 + 124), (cx1 - 156, cy0 + 124), WS_CYAN, 3, cv2.LINE_AA)
            sx_dot = int(cx0 + 134 + ((global_t * 0.8) % 1.0) * (cx1 - cx0 - 304))
            cv2.circle(frame, (sx_dot, cy0 + 124), 8, WS_CYAN, -1, cv2.LINE_AA)
            cv2.putText(frame, "AUTO-RECONNECT  •  LIVE VIEW ONLY", (cx0 + 22, mid_y - 38), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (186, 230, 253), 1, cv2.LINE_AA)

            # Bottom: WS Winner
            cv2.rectangle(frame, (cx0, mid_y + 16), (cx1, cy1), (10, 42, 38), -1)
            cv2.rectangle(frame, (cx0, mid_y + 16), (cx1, cy1), RIDER_MINT, 3, cv2.LINE_AA)
            cv2.putText(frame, "WEBSOCKETS (wss://) • FULL-DUPLEX 2-WAY", (cx0 + 22, mid_y + 56), cv2.FONT_HERSHEY_SIMPLEX, 0.58, RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "DRIVER/CHAT", (cx0 + 24, mid_y + 148), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(frame, "SERVER", (cx1 - 118, mid_y + 148), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.line(frame, (cx0 + 168, mid_y + 138), (cx1 - 134, mid_y + 138), RIDER_MINT, 3, cv2.LINE_AA)
            cv2.line(frame, (cx0 + 168, mid_y + 154), (cx1 - 134, mid_y + 154), GPS_AMBER, 3, cv2.LINE_AA)
            p_fwd = int(cx0 + 174 + ((global_t * 0.95) % 1.0) * (cx1 - cx0 - 320))
            p_bck = int(cx1 - 142 - ((global_t * 0.95) % 1.0) * (cx1 - cx0 - 320))
            cv2.circle(frame, (p_fwd, mid_y + 138), 7, RIDER_MINT, -1, cv2.LINE_AA)
            cv2.circle(frame, (p_bck, mid_y + 154), 7, GPS_AMBER, -1, cv2.LINE_AA)
            cv2.putText(frame, "DRIVER GPS + 2-WAY CHAT WINNER!", (cx0 + 22, cy1 - 24), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (167, 243, 208), 1, cv2.LINE_AA)

    # ───────────────── CHAPTER 02: SMOOTH GPS INTERPOLATION ─────────────────
    elif visual == "mp_gps_smoothing":
        if slot == 0:
            # 04a_gps_jitter: Flyover bridge + Tall buildings + deflected GPS +-30m every 4s!
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy1 - 92), (9, 17, 32), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy1 - 92), PANDA_PINK, 2, cv2.LINE_AA)
            # Tall glass buildings causing GPS multipath shadow
            for bx, bw_b, bh_b in [(cx0 + 36, 78, 190), (cx0 + 130, 86, 250), (cx1 - 122, 84, 220)]:
                top_y = cy0 + 275 - bh_b
                cv2.rectangle(frame, (bx, top_y), (bx + bw_b, cy0 + 280), (22, 42, 74), -1)
                cv2.rectangle(frame, (bx, top_y), (bx + bw_b, cy0 + 280), (56, 118, 168), 2, cv2.LINE_AA)
                for wy in range(top_y + 18, cy0 + 266, 28):
                    cv2.line(frame, (bx + 12, wy), (bx + bw_b - 12, wy), (56, 189, 248), 2)

            # Satellite at top center + bouncing deflected beam
            sat = (cx0 + cw // 2 + 24, cy0 + 36)
            cv2.circle(frame, sat, 12, GPS_AMBER, -1, cv2.LINE_AA)
            cv2.putText(frame, "GPS SAT", (sat[0] + 18, sat[1] + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.46, GPS_AMBER, 1, cv2.LINE_AA)
            bounce_pt = (cx0 + 216, cy0 + 135)
            cv2.line(frame, sat, bounce_pt, GPS_AMBER, 2, cv2.LINE_AA)

            # Flyover concrete overpass spanning across street
            road_y = cy1 - 154
            cv2.rectangle(frame, (cx0 + 12, road_y - 16), (cx1 - 12, road_y + 24), (24, 48, 72), -1)
            cv2.line(frame, (cx0 + 12, road_y + 4), (cx1 - 12, road_y + 4), RIDER_MINT, 2, cv2.LINE_AA)
            # Overpass deck overhead
            fly_y = road_y - 68
            cv2.rectangle(frame, (cx0 + 230, fly_y - 12), (cx1 - 40, fly_y + 14), (48, 66, 98), -1)
            cv2.rectangle(frame, (cx0 + 230, fly_y - 12), (cx1 - 40, fly_y + 14), (100, 140, 180), 2, cv2.LINE_AA)
            for px in [cx0 + 260, cx0 + 410, cx1 - 76]:
                cv2.rectangle(frame, (px, fly_y + 14), (px + 14, road_y + 18), (58, 76, 108), -1)

            # Raw GPS pin jumping +/-30m off road every ~1.1s
            j_idx = int(global_t * 0.9) % 4
            bad_pts = [
                (cx0 + 325, road_y - 108),
                (cx1 - 148, road_y - 104),
                (cx0 + 300, road_y - 118),
                (cx1 - 165, road_y - 96),
            ]
            jx, jy = bad_pts[j_idx]
            cv2.line(frame, bounce_pt, (jx, jy), PANDA_PINK, 2, cv2.LINE_AA)
            cv2.circle(frame, (jx, jy), 38, (160, 36, 72), 2, cv2.LINE_AA)
            cv2.circle(frame, (jx, jy), 10, PANDA_PINK, -1, cv2.LINE_AA)
            cv2.putText(frame, "+/-30m JUMP!", (jx - 56, jy - 44), cv2.FONT_HERSHEY_SIMPLEX, 0.50, PANDA_PINK, 2, cv2.LINE_AA)

            # Khmer labels for buildings & overpass (clear of jump pins!)
            b_lbl = _km_label("អគារខ្ពស់", 22, 180, "#93C5FD", cache_dir)
            o_lbl = _km_label("ក្រោមស្ពានអាកាស", 21, 260, "#FCD34D", cache_dir)
            paste_rgba_np(frame, b_lbl, cx0 + 42, cy0 + 26)
            paste_rgba_np(frame, o_lbl, cx0 + 18, road_y - 44)

            # Footer status card
            sec_left = 4 - (int(global_t * 1.0) % 4)
            cv2.rectangle(frame, (cx0, cy1 - 74), (cx1, cy1), (56, 16, 36), -1)
            cv2.rectangle(frame, (cx0, cy1 - 74), (cx1, cy1), PANDA_PINK, 2, cv2.LINE_AA)
            cv2.putText(frame, f"RAW GPS UPDATE: EVERY 4s (NEXT IN {sec_left}s)  |  ERROR: +/-30m", (cx0 + 22, cy1 - 28), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (254, 205, 211), 1, cv2.LINE_AA)

        elif slot == 1:
            # 04b_lerp_bearing: Re-Motion code + 60fps interpolated curve + bearing arrow
            _draw_code_box(
                frame,
                cx0,
                cy0,
                cx1,
                cy0 + 186,
                "smooth_marker_lerp.dart",
                [
                    ("final lat = lerp(posA.lat, posB.lat, t);", (110, 231, 183)),
                    ("final lng = lerp(posA.lng, posB.lng, t);", (110, 231, 183)),
                    ("final heading = bearing(posA, posB); // deg", (56, 189, 248)),
                ],
                slot_progress,
                global_t,
                border_col=RIDER_MINT,
            )

            # Curve road animation below
            my0, my1 = cy0 + 206, cy1
            cv2.rectangle(frame, (cx0, my0), (cx1, my1), (9, 17, 32), -1)
            cv2.rectangle(frame, (cx0, my0), (cx1, my1), RIDER_MINT, 2, cv2.LINE_AA)
            curve_pts = []
            for k in range(32):
                u = k / 31.0
                px = int(cx0 + 54 + u * (cw - 108))
                py = int(my0 + 190 - 115 * math.sin(u * math.pi * 0.85) + 28 * math.cos(u * math.pi * 2.0))
                curve_pts.append((px, py))
            for k in range(len(curve_pts) - 1):
                cv2.line(frame, curve_pts[k], curve_pts[k + 1], (14, 96, 78), 10, cv2.LINE_AA)
                cv2.line(frame, curve_pts[k], curve_pts[k + 1], RIDER_MINT, 3, cv2.LINE_AA)

            cv2.circle(frame, curve_pts[0], 10, WS_CYAN, -1, cv2.LINE_AA)
            cv2.circle(frame, curve_pts[-1], 10, GPS_AMBER, -1, cv2.LINE_AA)
            cv2.putText(frame, "A", (curve_pts[0][0] - 6, curve_pts[0][1] + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.56, WS_CYAN, 2, cv2.LINE_AA)
            cv2.putText(frame, "B", (curve_pts[-1][0] - 6, curve_pts[-1][1] + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.56, GPS_AMBER, 2, cv2.LINE_AA)

            # Gliding 60fps chevron synced to smooth wave
            t_u = (global_t * 0.35) % 1.0
            fidx = t_u * (len(curve_pts) - 1)
            i0 = min(len(curve_pts) - 2, int(fidx))
            fr = fidx - i0
            mx = int(curve_pts[i0][0] + (curve_pts[i0 + 1][0] - curve_pts[i0][0]) * fr)
            my = int(curve_pts[i0][1] + (curve_pts[i0 + 1][1] - curve_pts[i0][1]) * fr)
            dx = curve_pts[i0 + 1][0] - curve_pts[i0][0]
            dy = curve_pts[i0 + 1][1] - curve_pts[i0][1]
            ang = math.atan2(dy, dx)
            tip = (int(mx + 18 * math.cos(ang)), int(my + 18 * math.sin(ang)))
            lft = (int(mx - 12 * math.cos(ang) - 11 * math.sin(ang)), int(my - 12 * math.sin(ang) + 11 * math.cos(ang)))
            rgt = (int(mx - 12 * math.cos(ang) + 11 * math.sin(ang)), int(my - 12 * math.sin(ang) - 11 * math.cos(ang)))
            cv2.circle(frame, (mx, my), 24, (16, 128, 96), 2, cv2.LINE_AA)
            cv2.fillPoly(frame, [np.array([tip, lft, rgt], dtype=np.int32)], RIDER_MINT, cv2.LINE_AA)

            # Live t slider bar
            cv2.rectangle(frame, (cx0 + 24, my1 - 54), (cx1 - 24, my1 - 18), (16, 32, 54), -1)
            fill_x = int(cx0 + 26 + t_u * (cw - 52))
            cv2.rectangle(frame, (cx0 + 26, my1 - 52), (fill_x, my1 - 20), RIDER_MINT, -1)
            cv2.putText(frame, f"INTERPOLATE t = {t_u:.2f} (3s GLIDE • BEARING {int(math.degrees(ang))} deg)", (cx0 + 36, my1 - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA)

        else:
            # 04c_kalman_snap: Accuracy > 40m Drop + Road Snap
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy1), (9, 17, 32), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy1), WS_CYAN, 2, cv2.LINE_AA)
            # River zone on left
            cv2.rectangle(frame, (cx0 + 16, cy0 + 16), (cx0 + 190, cy1 - 96), (14, 48, 86), -1)
            cv2.putText(frame, "RIVER / OFFROAD", (cx0 + 26, cy0 + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (147, 197, 253), 1, cv2.LINE_AA)
            # Road diagonal
            r_p0, r_p1 = (cx0 + 240, cy1 - 120), (cx1 - 44, cy0 + 42)
            cv2.line(frame, r_p0, r_p1, (18, 96, 84), 24, cv2.LINE_AA)
            cv2.line(frame, r_p0, r_p1, RIDER_MINT, 4, cv2.LINE_AA)
            cv2.putText(frame, "ROUTE POLYLINE", (cx0 + 310, cy0 + 104), cv2.FONT_HERSHEY_SIMPLEX, 0.50, RIDER_MINT, 1, cv2.LINE_AA)

            # Rejected wild ping in river
            bad_p = (cx0 + 102, cy0 + 220)
            cv2.circle(frame, bad_p, 48, PANDA_PINK, 2, cv2.LINE_AA)
            cv2.circle(frame, bad_p, 10, PANDA_PINK, -1, cv2.LINE_AA)
            cv2.putText(frame, "acc: 68m > 40m", (bad_p[0] - 60, bad_p[1] + 34), cv2.FONT_HERSHEY_SIMPLEX, 0.46, PANDA_PINK, 1, cv2.LINE_AA)
            cv2.putText(frame, "X DROP NOISE", (bad_p[0] - 54, bad_p[1] + 62), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 255, 255), 2, cv2.LINE_AA)

            # Perpendicular snap onto road
            noisy = (cx1 - 210, cy0 + 306)
            snapped = (cx1 - 266, cy0 + 216)
            snap_p = min(1.0, (global_t * 0.55) % 1.0)
            cur_s = (int(noisy[0] + (snapped[0] - noisy[0]) * snap_p), int(noisy[1] + (snapped[1] - noisy[1]) * snap_p))
            cv2.circle(frame, noisy, 8, GPS_AMBER, 2, cv2.LINE_AA)
            cv2.line(frame, noisy, snapped, GPS_AMBER, 2, cv2.LINE_AA)
            cv2.circle(frame, cur_s, 11, RIDER_MINT, -1, cv2.LINE_AA)
            cv2.putText(frame, "SNAP TO ROAD", (snapped[0] - 50, snapped[1] - 22), cv2.FONT_HERSHEY_SIMPLEX, 0.50, RIDER_MINT, 2, cv2.LINE_AA)

            cv2.rectangle(frame, (cx0 + 16, cy1 - 78), (cx1 - 16, cy1 - 16), (12, 48, 56), -1)
            cv2.putText(frame, "GUARD: if (accuracy > 40m) drop(); else snapToPolyline();", (cx0 + 28, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (186, 230, 253), 1, cv2.LINE_AA)

    # ───────────────── CHAPTER 03: BATTERY & BACKGROUND SURVIVAL ─────────────────
    elif visual == "mp_battery_survival":
        if slot == 0:
            # 05a_adaptive_interval: Moving 3s vs Stopped at Red Light -> distanceFilter: 15m
            mid_y = (cy0 + cy1) // 2
            # Moving
            cv2.rectangle(frame, (cx0, cy0), (cx1, mid_y - 14), (10, 26, 44), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, mid_y - 14), GPS_AMBER, 2, cv2.LINE_AA)
            cv2.putText(frame, "MOVING (35 km/h) -> GPS RATE: 3 SECONDS", (cx0 + 20, cy0 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.56, GPS_AMBER, 2, cv2.LINE_AA)
            rx = int(cx0 + 60 + ((global_t * 0.45) % 1.0) * (cw - 140))
            cv2.line(frame, (cx0 + 40, cy0 + 132), (cx1 - 40, cy0 + 132), (34, 62, 92), 6, cv2.LINE_AA)
            cv2.circle(frame, (rx, cy0 + 132), 14, GPS_AMBER, -1, cv2.LINE_AA)
            cv2.circle(frame, (rx, cy0 + 132), int(20 + 8 * math.sin(global_t * 6.0)), GPS_AMBER, 2, cv2.LINE_AA)
            cv2.putText(frame, "ACTIVE STREAM •HIGH ACCURACY", (cx0 + 20, mid_y - 34), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (253, 230, 138), 1, cv2.LINE_AA)

            # Stopped at traffic light
            cv2.rectangle(frame, (cx0, mid_y + 14), (cx1, cy1), (10, 44, 38), -1)
            cv2.rectangle(frame, (cx0, mid_y + 14), (cx1, cy1), RIDER_MINT, 3, cv2.LINE_AA)
            cv2.putText(frame, "AT TRAFFIC LIGHT (0 km/h) -> distanceFilter: 15m", (cx0 + 20, mid_y + 54), cv2.FONT_HERSHEY_SIMPLEX, 0.54, RIDER_MINT, 2, cv2.LINE_AA)
            cv2.circle(frame, (cx0 + 54, mid_y + 124), 16, PANDA_PINK, -1, cv2.LINE_AA)
            cv2.putText(frame, "STOPPED", (cx0 + 82, mid_y + 132), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 220, mid_y + 98), (cx1 - 24, mid_y + 154), (16, 78, 64), -1)
            cv2.putText(frame, "GPS SLEEP MODE • 9H BATTERY!", (cx0 + 236, mid_y + 134), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (209, 250, 229), 2, cv2.LINE_AA)
            cv2.putText(frame, "0 UNNECESSARY WAKEUPS", (cx0 + 20, cy1 - 26), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (167, 243, 208), 1, cv2.LINE_AA)

        elif slot == 1:
            # 05b_fg_service: REAL WEB-SEARCHED Android Foreground Service Manager reference PNG!
            ref = load_ref_image("android_fgs_manager.png", cw - 20, ch - 134, light_backing=False)
            if ref is not None:
                rx = cx0 + (cw - ref.shape[1]) // 2
                ry = cy0 + 8
                paste_rgba_np(frame, ref, rx, ry, opacity=1.0)
            # Crisp platform callout pills at bottom of stage
            cv2.rectangle(frame, (cx0, cy1 - 108), (cx1, cy1 - 58), (12, 48, 44), -1)
            cv2.rectangle(frame, (cx0, cy1 - 108), (cx1, cy1 - 58), RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "Android: Foreground Service Notification (location)", (cx0 + 18, cy1 - 77), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (209, 250, 229), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0, cy1 - 48), (cx1, cy1), (14, 34, 62), -1)
            cv2.rectangle(frame, (cx0, cy1 - 48), (cx1, cy1), WS_CYAN, 2, cv2.LINE_AA)
            cv2.putText(frame, "iOS: UIBackgroundModes = location (Always Alive)", (cx0 + 18, cy1 - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (186, 230, 253), 1, cv2.LINE_AA)

        else:
            # 05c_batch_pings: Customer AppLifecycleState.paused -> Unsubscribe
            _draw_code_box(
                frame,
                cx0,
                cy0,
                cx1,
                cy0 + 196,
                "customer_lifecycle_guard.dart",
                [
                    ("if (state == AppLifecycleState.paused) {", (244, 114, 182)),
                    ("  socket.unsubscribe('rider:location');", (56, 189, 248)),
                    ("} // Saves +40% Customer Battery & Data!", (110, 231, 183)),
                ],
                slot_progress,
                global_t,
                border_col=WS_CYAN,
            )
            paused = (int(global_t * 0.7) % 2) == 1
            col = RIDER_MINT if paused else GPS_AMBER
            cv2.rectangle(frame, (cx0, cy0 + 220), (cx1, cy1), (10, 20, 38), -1)
            cv2.rectangle(frame, (cx0, cy0 + 220), (cx1, cy1), col, 3, cv2.LINE_AA)
            st_lbl = "STATE: PAUSED -> STREAM UNSUBSCRIBED!" if paused else "STATE: RESUMED -> LIVE MAP SUBSCRIBED"
            cv2.putText(frame, st_lbl, (cx0 + 28, cy0 + 278), cv2.FONT_HERSHEY_SIMPLEX, 0.56, col, 2, cv2.LINE_AA)
            bar_w = int((cw - 60) * (0.20 if paused else 0.92))
            cv2.rectangle(frame, (cx0 + 30, cy0 + 324), (cx1 - 30, cy0 + 372), (24, 38, 60), -1)
            cv2.rectangle(frame, (cx0 + 30, cy0 + 324), (cx0 + 30 + bar_w, cy0 + 372), col, -1)
            cv2.putText(frame, "NETWORK + CPU DRAIN: LOW (+40% SAVED)" if paused else "NETWORK + MAP FPS: 60FPS ACTIVE", (cx0 + 42, cy0 + 354), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (6, 16, 28), 2, cv2.LINE_AA)

    # ───────────────── CHAPTER 04: RECONNECT & HEARTBEAT ─────────────────
    elif visual == "mp_reconnect_heartbeat":
        if slot == 0:
            # 06a_half_open_socket: Elevator Wi-Fi -> 4G + Ping / Pong Timeout
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy0 + 220), (14, 22, 40), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy0 + 220), GPS_AMBER, 2, cv2.LINE_AA)
            cv2.putText(frame, "ELEVATOR: WI-FI X  --->  4G SWITCH", (cx0 + 24, cy0 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.58, GPS_AMBER, 2, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 28, cy0 + 78), (cx0 + 168, cy0 + 178), (22, 38, 66), -1)
            cv2.putText(frame, "APP UI", (cx0 + 58, cy0 + 134), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx1 - 168, cy0 + 78), (cx1 - 28, cy0 + 178), (38, 22, 38), -1)
            cv2.putText(frame, "DEAD TCP", (cx1 - 150, cy0 + 134), cv2.FONT_HERSHEY_SIMPLEX, 0.52, PANDA_PINK, 2, cv2.LINE_AA)
            # Broken ghost socket dots
            for gx in range(cx0 + 184, cx1 - 180, 26):
                cv2.circle(frame, (gx, cy0 + 128), 4, PANDA_PINK, -1, cv2.LINE_AA)
            cv2.putText(frame, "HALF-OPEN SILENT DROP!", (cx0 + 194, cy0 + 106), cv2.FONT_HERSHEY_SIMPLEX, 0.48, PANDA_PINK, 1, cv2.LINE_AA)

            # Bottom Heartbeat monitor
            by0 = cy0 + 240
            cv2.rectangle(frame, (cx0, by0), (cx1, cy1), (10, 18, 34), -1)
            cv2.rectangle(frame, (cx0, by0), (cx1, cy1), RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "PING / PONG WATCHDOG (EVERY 15-25s)", (cx0 + 22, by0 + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.56, RIDER_MINT, 2, cv2.LINE_AA)
            ping_x = int(cx0 + 40 + ((global_t * 0.85) % 1.0) * (cw - 160))
            cv2.rectangle(frame, (ping_x, by0 + 78), (ping_x + 96, by0 + 114), WS_CYAN, -1)
            cv2.putText(frame, "PING ->", (ping_x + 12, by0 + 102), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (8, 18, 32), 2, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 24, by0 + 148), (cx1 - 24, by0 + 196), (62, 18, 36), -1)
            cv2.putText(frame, "NO PONG IN 5s -> FORCE CLOSE & RECONNECT!", (cx0 + 44, by0 + 179), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (254, 205, 211), 1, cv2.LINE_AA)

        elif slot == 1:
            # 06b_backoff_jitter: Forbidden while(true) badge + Exponential Backoff & Jitter Bars
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy0 + 96), (52, 14, 30), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy0 + 96), PANDA_PINK, 2, cv2.LINE_AA)
            cv2.putText(frame, "NO! while(true) { connect(); }", (cx0 + 24, cy0 + 44), cv2.FONT_HERSHEY_SIMPLEX, 0.58, PANDA_PINK, 2, cv2.LINE_AA)
            cv2.putText(frame, "BAN WHILE LOOP -> PREVENTS 50K THUNDERING HERD!", (cx0 + 24, cy0 + 76), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (254, 205, 211), 1, cv2.LINE_AA)

            # Animated bar chart 1s -> 2s -> 4s -> 8s -> 30s
            gy0 = cy0 + 120
            cv2.rectangle(frame, (cx0, gy0), (cx1, cy1), (9, 17, 32), -1)
            cv2.rectangle(frame, (cx0, gy0), (cx1, cy1), RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "EXPONENTIAL BACKOFF + RANDOM JITTER", (cx0 + 24, gy0 + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.54, RIDER_MINT, 2, cv2.LINE_AA)
            bars = [("1s", 52), ("2s", 92), ("4s", 148), ("8s", 215), ("30s", 275)]
            base_y = cy1 - 64
            bw_bar = 72
            gap_b = (cw - 80 - len(bars) * bw_bar) // (len(bars) - 1)
            for i, (lbl, bh_b) in enumerate(bars):
                bx = cx0 + 40 + i * (bw_bar + gap_b)
                grow = ease_out_cubic(max(0.28, min(1.0, slot_progress * 2.2 - i * 0.12)))
                top = int(base_y - bh_b * grow)
                col = WS_CYAN if i < 4 else GPS_AMBER
                cv2.rectangle(frame, (bx, top), (bx + bw_bar, base_y), col, -1)
                cv2.putText(frame, lbl, (bx + 18, cy1 - 28), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (248, 250, 252), 2, cv2.LINE_AA)
                # Animated random jitter dots above bar
                jit_y = top - 16 - int(10 * math.sin(global_t * 4.5 + i * 1.7))
                cv2.circle(frame, (bx + bw_bar // 2, max(gy0 + 56, jit_y)), 6, RIDER_MINT, -1, cv2.LINE_AA)

        else:
            # 06c_offline_sync: sync?after=last_seq pulling missed messages #105..#107
            _draw_code_box(
                frame,
                cx0,
                cy0,
                cx1,
                cy0 + 164,
                "reconnect_delta_sync.ts",
                [
                    ("socket.on('connect', () => {", (110, 231, 183)),
                    ("  fetch('/sync?after=' + lastSeq); // #104", (56, 189, 248)),
                    ("});", (110, 231, 183)),
                ],
                slot_progress,
                global_t,
                border_col=RIDER_MINT,
            )
            my0 = cy0 + 186
            cv2.rectangle(frame, (cx0, my0), (cx1, cy1), (10, 20, 38), -1)
            cv2.rectangle(frame, (cx0, my0), (cx1, cy1), RIDER_MINT, 2, cv2.LINE_AA)
            msgs = [
                ("#105  Driver arrived at Restaurant", RIDER_MINT),
                ("#106  Chat: 'I am wearing blue jacket'", WS_CYAN),
                ("#107  Order Status -> ON THE WAY (100%)", GPS_AMBER),
            ]
            for i, (mtxt, mcol) in enumerate(msgs):
                show = slot_progress > (i * 0.20 + 0.05)
                ry = my0 + 26 + i * 86
                cv2.rectangle(frame, (cx0 + 22, ry), (cx1 - 22, ry + 66), (18, 36, 62) if show else (14, 24, 42), -1)
                cv2.rectangle(frame, (cx0 + 22, ry), (cx1 - 22, ry + 66), mcol if show else (44, 62, 88), 2, cv2.LINE_AA)
                if show:
                    cv2.putText(frame, mtxt, (cx0 + 40, ry + 41), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (248, 250, 252), 1, cv2.LINE_AA)

    # ───────────────── CHAPTER 05: LIVE CHAT ARCHITECTURE ─────────────────
    elif visual == "mp_chat_architecture":
        if slot == 0:
            # 07a_optimistic_ui: Instant 0ms bubble + prominent client_uuid tag
            cv2.rectangle(frame, (cx0 + 48, cy0), (cx1 - 48, cy1), (9, 17, 32), -1)
            cv2.rectangle(frame, (cx0 + 48, cy0), (cx1 - 48, cy1), WS_CYAN, 3, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 50, cy0 + 2), (cx1 - 50, cy0 + 58), (16, 40, 68), -1)
            cv2.putText(frame, "RIDER CHAT  •  0ms OPTIMISTIC UI", (cx0 + 78, cy0 + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 1, cv2.LINE_AA)

            # Incoming bubble
            cv2.rectangle(frame, (cx0 + 76, cy0 + 92), (cx1 - 170, cy0 + 158), (24, 44, 74), -1)
            cv2.putText(frame, "Rider: Where are you bro?", (cx0 + 96, cy0 + 132), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (226, 232, 240), 1, cv2.LINE_AA)

            # Instant 0ms Outgoing Bubble with client_uuid highlight!
            cv2.rectangle(frame, (cx0 + 140, cy0 + 190), (cx1 - 76, cy0 + 318), (12, 68, 60), -1)
            cv2.rectangle(frame, (cx0 + 140, cy0 + 190), (cx1 - 76, cy0 + 318), RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "You: Outside Main Gate!", (cx0 + 162, cy0 + 232), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(frame, "client_uuid: 9f3a-4b1c", (cx0 + 162, cy0 + 268), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (110, 231, 183), 1, cv2.LINE_AA)
            cv2.putText(frame, "SENDING... (0ms UI!)  [NO DUPLICATE]", (cx0 + 162, cy0 + 300), cv2.FONT_HERSHEY_SIMPLEX, 0.44, GPS_AMBER, 1, cv2.LINE_AA)

            km_id = _km_label("លេខកូដអ្នកប្រើប្រាស់ (client_uuid)", 24, 460, "#FDE68A", cache_dir, "center")
            paste_rgba_np(frame, km_id, cx0 + (cw - km_id.shape[1]) // 2, cy1 - 120)
            cv2.rectangle(frame, (cx0 + 76, cy1 - 66), (cx1 - 76, cy1 - 20), (14, 46, 56), -1)
            cv2.putText(frame, "DB UNIQUE (client_uuid) -> SAFE RETRY!", (cx0 + 96, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (186, 230, 253), 1, cv2.LINE_AA)

        elif slot == 1:
            # 07b_ack_double_tick: SENDING -> ACK ✓ -> READ ✓✓
            stages = [
                ("1. SENDING (0ms)", "Wait WebSocket", GPS_AMBER),
                ("2. DB SAVE -> ACK", "Single Tick [v]", WS_CYAN),
                ("3. DELIVERED -> READ", "Blue Double [vv]", RIDER_MINT),
            ]
            active_stage = min(2, int(slot_progress * 3.0))
            step_h = (ch - 36) // 3
            for i, (st_t, st_s, scol) in enumerate(stages):
                ry = cy0 + i * (step_h + 18)
                is_cur = i <= active_stage
                cv2.rectangle(frame, (cx0, ry), (cx1, ry + step_h), (12, 34, 52) if is_cur else (10, 18, 32), -1)
                cv2.rectangle(frame, (cx0, ry), (cx1, ry + step_h), scol if is_cur else (44, 62, 88), 3 if i == active_stage else 2, cv2.LINE_AA)
                cv2.putText(frame, st_t, (cx0 + 26, ry + 56), cv2.FONT_HERSHEY_SIMPLEX, 0.66, (255, 255, 255) if is_cur else (100, 116, 139), 2, cv2.LINE_AA)
                cv2.putText(frame, st_s, (cx0 + 26, ry + 102), cv2.FONT_HERSHEY_SIMPLEX, 0.56, scol if is_cur else (71, 85, 105), 2, cv2.LINE_AA)
                if i == 2 and is_cur:
                    # Draw crisp double blue/cyan read checkmarks!
                    px_c, py_c = cx1 - 88, ry + step_h // 2
                    for dx_c in (0, 22):
                        cv2.line(frame, (px_c + dx_c - 12, py_c + 2), (px_c + dx_c, py_c + 14), WS_CYAN, 5, cv2.LINE_AA)
                        cv2.line(frame, (px_c + dx_c, py_c + 14), (px_c + dx_c + 24, py_c - 14), WS_CYAN, 5, cv2.LINE_AA)

        else:
            # 07c_fcm_offline_push: REAL WEB-SEARCHED Firebase FCM Architecture diagram PNG!
            ref = load_ref_image("fcm_arch_ref.png", cw - 16, ch - 134, light_backing=True)
            if ref is not None:
                rx = cx0 + (cw - ref.shape[1]) // 2
                ry = cy0 + 12
                paste_rgba_np(frame, ref, rx, ry, opacity=1.0)
            cv2.rectangle(frame, (cx0, cy1 - 108), (cx1, cy1 - 58), (12, 48, 44), -1)
            cv2.rectangle(frame, (cx0, cy1 - 108), (cx1, cy1 - 58), RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "USER ONLINE  ->  DIRECT WEBSOCKET FRAME", (cx0 + 24, cy1 - 76), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (209, 250, 229), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0, cy1 - 48), (cx1, cy1), (54, 34, 12), -1)
            cv2.rectangle(frame, (cx0, cy1 - 48), (cx1, cy1), GPS_AMBER, 2, cv2.LINE_AA)
            cv2.putText(frame, "USER OFFLINE ->  FIREBASE FCM / APNs PUSH", (cx0 + 24, cy1 - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (254, 240, 138), 1, cv2.LINE_AA)

    # ───────────────── CHAPTER 06: BACKEND SCALE (REDIS GEO & PUBSUB) ─────────────────
    elif visual == "mp_backend_scale":
        if slot == 0:
            # 08a_redis_geo: Forbidden SQL UPDATE + Sweeping 3km Redis GEO Radar (1ms!)
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy0 + 82), (56, 16, 36), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, cy0 + 82), PANDA_PINK, 2, cv2.LINE_AA)
            cv2.putText(frame, "NO! UPDATE drivers SET lat, lng", (cx0 + 22, cy0 + 36), cv2.FONT_HERSHEY_SIMPLEX, 0.54, PANDA_PINK, 2, cv2.LINE_AA)
            cv2.putText(frame, "50K DRIVERS / 3s WRITES LOCK POSTGRESQL DISK!", (cx0 + 22, cy0 + 66), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (254, 205, 211), 1, cv2.LINE_AA)

            # Radar box
            ry0 = cy0 + 102
            cv2.rectangle(frame, (cx0, ry0), (cx1, cy1), (8, 16, 30), -1)
            cv2.rectangle(frame, (cx0, ry0), (cx1, cy1), RIDER_MINT, 2, cv2.LINE_AA)
            rcx, rcy = (cx0 + cx1) // 2, (ry0 + cy1 - 54) // 2
            max_r = min(cw // 2 - 40, (cy1 - ry0 - 70) // 2)
            for rr in (int(max_r * 0.35), int(max_r * 0.68), max_r):
                cv2.circle(frame, (rcx, rcy), rr, (22, 88, 72), 2, cv2.LINE_AA)
            # Sweep beam
            ang_s = global_t * 2.4
            cv2.line(frame, (rcx, rcy), (int(rcx + max_r * math.cos(ang_s)), int(rcy + max_r * math.sin(ang_s))), RIDER_MINT, 3, cv2.LINE_AA)
            # Rider dots inside radius
            for dx_r, dy_r, in_rad in [(-64, -36, True), (58, -44, True), (-38, 62, True), (125, 86, False), (-140, -90, False)]:
                dcol = RIDER_MINT if in_rad else (100, 116, 139)
                cv2.circle(frame, (rcx + dx_r, rcy + dy_r), 8 if in_rad else 5, dcol, -1, cv2.LINE_AA)
            cv2.circle(frame, (rcx, rcy), 10, GPS_AMBER, -1, cv2.LINE_AA)
            cv2.putText(frame, "SHOP", (rcx + 14, rcy + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.44, GPS_AMBER, 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 16, cy1 - 56), (cx1 - 16, cy1 - 12), (12, 48, 42), -1)
            cv2.putText(frame, "REDIS RAM: GEOADD + GEORADIUS 3km = 1ms!", (cx0 + 36, cy1 - 26), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (167, 243, 208), 2, cv2.LINE_AA)

        elif slot == 1:
            # 08b_redis_pubsub: REAL WEB-SEARCHED Official Redis Pub/Sub Diagram!
            ref = load_ref_image("redis_pubsub_ref.png", cw - 16, ch - 134, light_backing=False)
            if ref is not None:
                rx = cx0 + (cw - ref.shape[1]) // 2
                ry = cy0 + 26
                paste_rgba_np(frame, ref, rx, ry, opacity=1.0)
            cv2.rectangle(frame, (cx0, cy1 - 108), (cx1, cy1 - 58), (12, 42, 62), -1)
            cv2.rectangle(frame, (cx0, cy1 - 108), (cx1, cy1 - 58), WS_CYAN, 2, cv2.LINE_AA)
            cv2.putText(frame, "CHANNEL: order:8841  ->  CROSS-NODE FAN-OUT", (cx0 + 22, cy1 - 76), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (186, 230, 253), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0, cy1 - 48), (cx1, cy1), (12, 48, 44), -1)
            cv2.rectangle(frame, (cx0, cy1 - 48), (cx1, cy1), RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "WS NODE #1  <-- REDIS PUB/SUB -->  WS NODE #10 (5ms)", (cx0 + 18, cy1 - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (209, 250, 229), 1, cv2.LINE_AA)

        else:
            # 08c_geohash_privacy: Active Room vs Closed Room Lock
            closed = (slot_progress > 0.48) or (int(global_t * 0.5) % 2 == 1)
            mid_y = (cy0 + cy1) // 2
            # Top: Order Active
            cv2.rectangle(frame, (cx0, cy0), (cx1, mid_y - 14), (10, 44, 38) if not closed else (12, 24, 38), -1)
            cv2.rectangle(frame, (cx0, cy0), (cx1, mid_y - 14), RIDER_MINT, 2 if closed else 3, cv2.LINE_AA)
            cv2.putText(frame, "1. ORDER ACTIVE: OWNER ONLY", (cx0 + 22, cy0 + 44), cv2.FONT_HERSHEY_SIMPLEX, 0.58, RIDER_MINT, 2, cv2.LINE_AA)
            cv2.putText(frame, "JWT Verified + Allowed Room: order:8841 [LIVE]", (cx0 + 22, cy0 + 104), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (209, 250, 229), 1, cv2.LINE_AA)

            # Bottom: Delivered -> Lock & Close Room
            cv2.rectangle(frame, (cx0, mid_y + 14), (cx1, cy1), (52, 16, 36) if closed else (14, 22, 38), -1)
            cv2.rectangle(frame, (cx0, mid_y + 14), (cx1, cy1), PANDA_PINK, 3 if closed else 2, cv2.LINE_AA)
            cv2.putText(frame, "2. DELIVERED: REVOKE & CLOSE ROOM!", (cx0 + 22, mid_y + 62), cv2.FONT_HERSHEY_SIMPLEX, 0.58, PANDA_PINK, 2, cv2.LINE_AA)
            cv2.putText(frame, "GPS Token Expired -> Outsiders 403 BLOCKED", (cx0 + 22, mid_y + 120), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (254, 205, 211), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 22, cy1 - 74), (cx1 - 22, cy1 - 22), (88, 22, 48), -1)
            cv2.putText(frame, "PRIVACY PROTECTED  •  ZERO DATA LEAK", (cx0 + 48, cy1 - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)


class MapCard:
    def __init__(
        self,
        slot_idx: int,
        x: int,
        y: int,
        w: int,
        h: int,
        item: Dict[str, Any],
        is_checklist: bool,
        completion_mode: str,
        cache_dir: Path,
        compact: bool = False,
    ) -> None:
        self.slot_idx = slot_idx
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.radius = 22
        self.accent_rgb: Tuple[int, int, int] = item.get("accent", RIDER_MINT)
        self.accent_hex: str = item.get("accent_hex", RIDER_MINT_HEX)
        self.is_checklist = is_checklist
        self.completion_mode = completion_mode
        self.checkbox_rect: Optional[Tuple[int, int, int, int]] = None
        self.strike_lines: List[Tuple[int, int, int]] = []

        pad = 14
        use_checkbox = is_checklist and (completion_mode == "checkbox")
        tag_str = str(item.get("tag", ""))
        wide_tag = len(tag_str) >= 4
        left_w = (96 if use_checkbox else (126 if wide_tag else 90)) if (use_checkbox or tag_str) else 26

        logo_name = item.get("logo")
        logo_im = load_logo(str(logo_name), 48) if logo_name else None
        right_w = 78 if logo_im is not None else 22

        text_x = pad + left_w + 10
        text_max_w = max(220, w - text_x - right_w - pad)
        avail_h = h - pad * 2 - (18 if compact else 28)

        kicker = str(item.get("kicker", ""))
        title = str(item.get("title", ""))
        body = str(item.get("body", ""))
        code = str(item.get("code", ""))
        stamp = str(item.get("stamp", ""))

        kicker_fs = 20 if compact else 22
        title_fs = (28 if w < 960 else 29) if compact else (34 if w > 820 else 30)
        body_fs = (21 if w < 960 else 22) if compact else 25

        kicker_max_w = max(160, text_max_w - (155 if stamp else 0))
        kicker_im = render_khmer_png(kicker, kicker_fs, kicker_max_w, self.accent_hex, cache_dir, "left", 0, "Battambang-Black") if kicker else None
        title_im = render_khmer_png(title, title_fs, text_max_w, INK_WHITE, cache_dir, "left", 0, "Battambang-Black")
        body_im = render_khmer_png(body, body_fs, text_max_w, INK_SUB, cache_dir, "left", 0, "Battambang-Bold") if body else None
        code_im = render_khmer_png(code, 20, max(200, text_max_w - 28), "#67E8F9", cache_dir, "left", 0, "Battambang-Bold") if code else None

        g1 = 6 if kicker_im else 0
        g2 = 8 if body_im else 0
        g3 = 10 if code_im else 0
        code_box_h = (code_im.height + 16) if code_im else 0
        total_th = (kicker_im.height if kicker_im else 0) + g1 + title_im.height + g2 + (body_im.height if body_im else 0) + g3 + code_box_h

        if total_th > avail_h:
            sc = max(0.72, avail_h / float(total_th))
            if kicker_im:
                kicker_im = kicker_im.resize((max(1, int(kicker_im.width * sc)), max(1, int(kicker_im.height * sc))), Image.Resampling.LANCZOS)
            title_im = title_im.resize((max(1, int(title_im.width * sc)), max(1, int(title_im.height * sc))), Image.Resampling.LANCZOS)
            if body_im:
                body_im = body_im.resize((max(1, int(body_im.width * sc)), max(1, int(body_im.height * sc))), Image.Resampling.LANCZOS)
            if code_im:
                code_im = code_im.resize((max(1, int(code_im.width * sc)), max(1, int(code_im.height * sc))), Image.Resampling.LANCZOS)
                code_box_h = code_im.height + 14
            total_th = (kicker_im.height if kicker_im else 0) + g1 + title_im.height + g2 + (body_im.height if body_im else 0) + g3 + code_box_h

        cy = pad + 14 + max(4, (avail_h - total_th) // 2)

        def render_variant(is_active: bool, is_done: bool) -> Image.Image:
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
            bg = MAP_DONE if is_done else MAP_PANEL
            bcol = self.accent_rgb if is_active else (RIDER_MINT if (is_done and self.is_checklist) else (44, 68, 102))

            if is_active:
                # Corner-only neon targeting L-brackets (NO full outline border)
                d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=bg + (248,), outline=None)
                br = 34
                c_b = self.accent_rgb + (255,)
                d.line([(x0 + 2, y0 + br), (x0 + 2, y0 + 2), (x0 + br, y0 + 2)], fill=c_b, width=5)
                d.line([(x1 - br, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + br)], fill=c_b, width=5)
                d.line([(x0 + 2, y1 - br), (x0 + 2, y1 - 2), (x0 + br, y1 - 2)], fill=c_b, width=5)
                d.line([(x1 - br, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y1 - br)], fill=c_b, width=5)
            else:
                d.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=bg + (248,), outline=bcol + (250,), width=2)

            mid_y = (y0 + y1) // 2
            if use_checkbox:
                bx0, by0 = x0 + 24, mid_y - 24
                bx1, by1 = bx0 + 48, by0 + 48
                self.checkbox_rect = (bx0, by0, bx1, by1)
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=bg + (255,), outline=bcol + (255,), width=4)
            elif tag_str:
                pw_t = 94 if wide_tag else 60
                ph_t = 48
                bx0, by0 = x0 + 18, mid_y - ph_t // 2
                bx1, by1 = bx0 + pw_t, by0 + ph_t
                pcol = self.accent_rgb if is_active else (RIDER_MINT if (is_done and self.is_checklist) else (30, 48, 76))
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=pcol + (255,))
                t_fs = 18 if len(tag_str) >= 4 else (20 if len(tag_str) == 3 else 23)
                tag_im = render_khmer_png(tag_str, t_fs, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
                if tag_im.width > pw_t - 12:
                    sc_t = (pw_t - 12) / float(tag_im.width)
                    tag_im = tag_im.resize((max(1, int(tag_im.width * sc_t)), max(1, int(tag_im.height * sc_t))), Image.Resampling.LANCZOS)
                im.alpha_composite(tag_im, (bx0 + (pw_t - tag_im.width) // 2, by0 + (ph_t - tag_im.height) // 2))

            if logo_im is not None:
                im.alpha_composite(logo_im, (x1 - 24 - logo_im.width, mid_y - logo_im.height // 2))

            cur_y = cy
            if kicker_im is not None:
                im.alpha_composite(kicker_im, (text_x, cur_y))
                cur_y += kicker_im.height + g1

            title_y = cur_y
            im.alpha_composite(title_im, (text_x, title_y))
            cur_y += title_im.height + g2

            body_y = cur_y
            if body_im is not None:
                im.alpha_composite(body_im, (text_x, body_y))
                cur_y += body_im.height + g3

            if code_im is not None:
                cx_box0 = text_x
                cy_box0 = cur_y
                cx_box1 = min(x1 - 20, cx_box0 + code_im.width + 24)
                cy_box1 = cy_box0 + code_im.height + 12
                d.rounded_rectangle([cx_box0, cy_box0, cx_box1, cy_box1], radius=10, fill=(8, 16, 30, 255), outline=(28, 86, 118, 220), width=2)
                im.alpha_composite(code_im, (cx_box0 + 12, cy_box0 + 6))

            if is_done and is_checklist and completion_mode == "strikethrough":
                lines = _detect_text_strike_lines(title_im, text_x, title_y)
                if body_im is not None:
                    lines.extend(_detect_text_strike_lines(body_im, text_x, body_y))
                self.strike_lines = lines

            if stamp and is_active:
                st_im = render_khmer_png(stamp, 19, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
                sw = max(116, st_im.width + 26)
                sh_b = 34
                sx0, sy0 = x1 - sw - 20, y0 + 16
                d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh_b], radius=8, fill=bg + (255,), outline=self.accent_rgb + (235,), width=2)
                im.alpha_composite(st_im, (sx0 + (sw - st_im.width) // 2, sy0 + (sh_b - st_im.height) // 2))

            return im

        active_im = render_variant(is_active=True, is_done=False)
        done_im = render_variant(is_active=False, is_done=True)
        self.sharp_active_rgba = np.array(active_im, dtype=np.uint8)
        self.sharp_done_rgba = np.array(done_im, dtype=np.uint8)

        # Upcoming frosted card + crisp emerald "LOCKED •••" pill
        blurred = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(blurred)
        x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
        d_b.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=MAP_DONE + (248,), outline=(44, 68, 102, 235), width=2)
        inner = done_im.crop((pad + 12, pad + 12, w - pad - 12, h - pad - 12)).filter(ImageFilter.GaussianBlur(13.5))
        ia = inner.getchannel("A").point(lambda v: int(v * 0.42))
        inner.putalpha(ia)
        blurred.alpha_composite(inner, (pad + 12, pad + 12))

        d_top = ImageDraw.Draw(blurred)
        lock_im = render_khmer_png("LOCKED •••", 20, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
        pw, ph = max(138, lock_im.width + 32), 38
        px0 = x1 - pw - 22
        py0 = (y0 + y1 - ph) // 2
        d_top.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=(10, 42, 46, 240), outline=RIDER_MINT + (220,), width=2)
        blurred.alpha_composite(lock_im, (px0 + (pw - lock_im.width) // 2, py0 + (ph - lock_im.height) // 2))
        self.blurred_rgba = np.array(blurred, dtype=np.uint8)


def draw_completion_overlay(frame_rgb: np.ndarray, card: MapCard, progress: float) -> None:
    p = ease_out_cubic(progress)
    if p <= 0.01:
        return
    if card.completion_mode == "strikethrough":
        for lx0, lx1, ly in card.strike_lines:
            ax0 = card.x + lx0 - 4
            ax1 = ax0 + int(round(((card.x + lx1 + 4) - ax0) * p))
            ay = card.y + ly
            if ax1 > ax0:
                cv2.line(frame_rgb, (ax0, ay), (ax1, ay), PANDA_PINK, 5, cv2.LINE_AA)
    elif card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        bw, bh = bx1 - bx0, by1 - by0
        sc = ease_out_back(p)
        box_im = Image.new("RGBA", (bw + 12, bh + 12), (0, 0, 0, 0))
        ImageDraw.Draw(box_im).rounded_rectangle([6, 6, bw - 7 + 12, bh - 7 + 12], radius=12, fill=RIDER_MINT + (255,), outline=(255, 255, 255, 235), width=3)
        arr = np.array(box_im, dtype=np.uint8)
        if p > 0.2:
            cp = min(1.0, (p - 0.2) / 0.8)
            p1 = (15, 30)
            p2 = (26, 41)
            p3 = (45, 20)
            if cp <= 0.45:
                f = cp / 0.45
                m = (int(p1[0] + (p2[0] - p1[0]) * f), int(p1[1] + (p2[1] - p1[1]) * f))
                cv2.line(arr, p1, m, (255, 255, 255, 255), 5, cv2.LINE_AA)
            else:
                f = (cp - 0.45) / 0.55
                m = (int(p2[0] + (p3[0] - p2[0]) * f), int(p2[1] + (p3[1] - p2[1]) * f))
                cv2.line(arr, p1, p2, (255, 255, 255, 255), 5, cv2.LINE_AA)
                cv2.line(arr, p2, m, (255, 255, 255, 255), 5, cv2.LINE_AA)
        sw = max(1, int(round(arr.shape[1] * sc)))
        sh = max(1, int(round(arr.shape[0] * sc)))
        resized = np.array(Image.fromarray(arr).resize((sw, sh), Image.Resampling.LANCZOS), dtype=np.uint8)
        cx = card.x + (bx0 + bx1) // 2 - sw // 2
        cy = card.y + (by0 + by1) // 2 - sh // 2
        paste_rgba_np(frame_rgb, resized, cx, cy, opacity=1.0)


def draw_bottom_map_strip(frame: np.ndarray, global_t: float) -> None:
    """Draw animated WebSocket & Live GPS telemetry rail + 5 icons along y=1004..1056."""
    ry = 1030
    x_start, x_end = 260, 1660

    cv2.line(frame, (x_start, ry), (x_end, ry), (28, 54, 84), 2, cv2.LINE_AA)
    span = x_end - x_start
    for idx, (speed, col) in enumerate([(0.24, RIDER_MINT), (0.31, PANDA_PINK)]):
        prog = ((global_t * speed + idx * 0.46) % 1.0)
        if idx == 1:
            prog = 1.0 - prog
        px = int(x_start + prog * span)
        dir_sign = -1 if idx == 0 else 1
        for k in range(5):
            tx = max(x_start, min(x_end, px + dir_sign * k * 14))
            fade = max(0.18, 1.0 - k * 0.20)
            c = (int(col[0] * fade), int(col[1] * fade), int(col[2] * fade))
            cv2.circle(frame, (tx, ry), max(2, 4 - k // 2), c, -1, cv2.LINE_AA)

    def map_backing(cx: int, w_box: int = 56, h_box: int = 44) -> None:
        cv2.rectangle(frame, (cx - w_box // 2, ry - h_box // 2), (cx + w_box // 2, ry + h_box // 2), (10, 18, 32), -1)

    # 1. Animated Pulsing GPS Pin (x=420)
    cx1 = 420
    map_backing(cx1, 56, 46)
    p1 = 0.5 + 0.5 * math.sin(global_t * 3.8)
    cv2.circle(frame, (cx1, ry - 4), 10, PANDA_PINK, -1, cv2.LINE_AA)
    cv2.fillPoly(frame, [np.array([[cx1 - 9, ry - 1], [cx1 + 9, ry - 1], [cx1, ry + 15]], dtype=np.int32)], PANDA_PINK, cv2.LINE_AA)
    cv2.circle(frame, (cx1, ry - 4), int(4 + 2 * p1), (255, 255, 255), -1, cv2.LINE_AA)

    # 2. Animated Gliding Moto Route Indicator (x=640)
    cx2 = 640
    map_backing(cx2, 58, 46)
    cv2.line(frame, (cx2 - 18, ry + 8), (cx2 + 18, ry - 8), (30, 88, 110), 3, cv2.LINE_AA)
    mx = int(cx2 - 16 + ((global_t * 0.5) % 1.0) * 32)
    my = int(ry + 7 - ((global_t * 0.5) % 1.0) * 14)
    cv2.circle(frame, (mx, my), 6, RIDER_MINT, -1, cv2.LINE_AA)

    # 3. Center Animated 9-Bar WebSocket Ping Pulse (x=960)
    cx3 = 960
    map_backing(cx3, 178, 44)
    n_bars = 9
    sp = 16
    x0_b = cx3 - ((n_bars - 1) * sp) // 2
    for bi in range(n_bars):
        wave = 0.5 + 0.5 * math.sin(global_t * 4.6 + bi * 0.72)
        bh_val = int(5 + wave * 12)
        bx = x0_b + bi * sp
        b_col = GPS_AMBER if bi == 4 else (RIDER_MINT if bi % 2 == 0 else WS_CYAN)
        cv2.line(frame, (bx, ry - bh_val), (bx, ry + bh_val), b_col, 5, cv2.LINE_AA)

    # 4. Animated Live 3-Dot Chat Bubble (x=1280)
    cx4 = 1280
    map_backing(cx4, 58, 46)
    cv2.rectangle(frame, (cx4 - 18, ry - 13), (cx4 + 18, ry + 11), (16, 48, 78), -1)
    cv2.rectangle(frame, (cx4 - 18, ry - 13), (cx4 + 18, ry + 11), WS_CYAN, 2, cv2.LINE_AA)
    for di in range(3):
        jump = int(round(3 * max(0.0, math.sin(global_t * 5.0 - di * 1.1))))
        cv2.circle(frame, (cx4 - 8 + di * 8, ry - 1 - jump), 3, WS_CYAN, -1, cv2.LINE_AA)

    # 5. Animated Battery Saver Gauge (x=1500)
    cx5 = 1500
    map_backing(cx5, 58, 46)
    cv2.rectangle(frame, (cx5 - 16, ry - 10), (cx5 + 14, ry + 10), RIDER_MINT, 2, cv2.LINE_AA)
    cv2.rectangle(frame, (cx5 + 14, ry - 5), (cx5 + 18, ry + 5), RIDER_MINT, -1)
    fill_w = int(8 + 16 * (0.5 + 0.5 * math.sin(global_t * 2.5)))
    cv2.rectangle(frame, (cx5 - 12, ry - 6), (cx5 - 12 + fill_w, ry + 6), RIDER_MINT, -1)


class PrebuiltMapScene:
    def __init__(self, scene_spec: Dict[str, Any], cache_dir: Path) -> None:
        self.spec = scene_spec
        self.cache_dir = cache_dir
        self.visual = str(scene_spec["visual"])
        self.layout = str(scene_spec.get("layout", "rows"))
        self.stage_side = str(scene_spec.get("stage_side", "left"))
        self.is_checklist = bool(scene_spec.get("is_checklist", False))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.has_map_box = bool(scene_spec.get("has_map_box", False))
        self.logos: List[str] = list(scene_spec.get("logos", []))

        badge_text = str(scene_spec.get("badge", "2.5D MAP"))
        badge_im = render_khmer_png(badge_text, 22, 760, "#FFFFFF", cache_dir, "left", 0, "Battambang-Black")
        self.badge_rgba = np.array(badge_im, dtype=np.uint8)
        self.badge_h = max(44, self.badge_rgba.shape[0] + 14)

        hdr_fs = int(scene_spec.get("header_fs", 44))
        hdr_im = render_khmer_png(str(scene_spec["header"]), hdr_fs, SAFE_W - 140, INK_WHITE, cache_dir, "left", 0, "Battambang-Black")
        self.header_rgba = np.array(hdr_im, dtype=np.uint8)

        self.badge_y = SAFE_Y0 + 8
        self.header_y = self.badge_y + self.badge_h + 12
        self.ul_y = self.header_y + self.header_rgba.shape[0] + 10

        sub_txt = str(scene_spec.get("subtitle", ""))
        self.sub_rgba: Optional[np.ndarray] = None
        if sub_txt:
            sub_im = render_khmer_png(sub_txt, 25, SAFE_W - 80, GPS_AMBER_HEX, cache_dir, "left", 0, "Battambang-Bold")
            self.sub_rgba = np.array(sub_im, dtype=np.uint8)
            content_y0 = max(278, self.ul_y + 18 + self.sub_rgba.shape[0] + 20)
        else:
            content_y0 = max(254, self.ul_y + 24)
        content_y1 = SAFE_Y1 - 12

        items = list(scene_spec["items"])
        self.cards: List[MapCard] = []
        self.map_box: Optional[Tuple[int, int, int, int]] = None
        self.split_stage_rect: Optional[Tuple[int, int, int, int]] = None

        if self.has_map_box:
            box_w = 290
            self.map_box = (SAFE_X0, content_y0, SAFE_X0 + box_w, content_y1)
            right_x0 = SAFE_X0 + box_w + 38
            right_w = SAFE_X1 - right_x0
            n = len(items)
            gap = 26
            ch = (content_y1 - content_y0 - gap * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap)
                self.cards.append(MapCard(i, right_x0, cy, right_w, ch, it, self.is_checklist, self.completion_mode, cache_dir))
        elif self.layout == "split_stage":
            sw = 650
            gap_mid = 32
            cw = SAFE_W - sw - gap_mid
            sh = content_y1 - content_y0
            if self.stage_side == "right":
                cx_cards = SAFE_X0
                sx_stage = SAFE_X0 + cw + gap_mid
            else:
                sx_stage = SAFE_X0
                cx_cards = SAFE_X0 + sw + gap_mid
            self.split_stage_rect = (sx_stage, content_y0, sw, sh)
            n = len(items)
            gap_c = 18
            ch = (sh - gap_c * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap_c)
                self.cards.append(MapCard(i, cx_cards, cy, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        elif self.layout == "three_col":
            n = len(items)
            gap = 38
            cw = (SAFE_W - gap * (n - 1)) // n
            ch = content_y1 - content_y0
            for i, it in enumerate(items):
                cx = SAFE_X0 + i * (cw + gap)
                self.cards.append(MapCard(i, cx, content_y0, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        elif self.layout == "grid_2x2":
            gx, gy = 40, 34
            cw = (SAFE_W - gx) // 2
            ch = (content_y1 - content_y0 - gy) // 2
            for i, it in enumerate(items[:4]):
                row, col = i // 2, i % 2
                cx = SAFE_X0 + col * (cw + gx)
                cy = content_y0 + row * (ch + gy)
                self.cards.append(MapCard(i, cx, cy, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        else:
            n = len(items)
            gap = 24
            ch = (content_y1 - content_y0 - gap * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap)
                self.cards.append(MapCard(i, SAFE_X0, cy, SAFE_W, ch, it, self.is_checklist, self.completion_mode, cache_dir))

        self.box_label_rgba = np.array(
            render_khmer_png(str(scene_spec.get("box_label", "PHNOM PENH LIVE")), 21, 400, RIDER_MINT_HEX, cache_dir, "center", 0, "Battambang-Black"),
            dtype=np.uint8,
        )
        self.box_sub_rgba = np.array(
            render_khmer_png(str(scene_spec.get("box_sub", "WS + LERP GPS")), 18, 400, WS_CYAN_HEX, cache_dir, "center", 0, "Battambang-Black"),
            dtype=np.uint8,
        )

    def render_frame(
        self,
        base_bg: np.ndarray,
        watermark_rgba: np.ndarray,
        local_t: float,
        focus_timeline: List[Dict[str, Any]],
        global_t: float,
    ) -> np.ndarray:
        frame = render_animated_map_bg(global_t)
        ent = ease_out_cubic(local_t / 0.30)
        dy_ent = int((1.0 - ent) * 14)

        # 1. Emerald/Navy Map Badge + Tech Logos inside Safe Area (clear of watermark)
        pw, ph = self.badge_rgba.shape[1] + 38, self.badge_h
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pill_im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=12, fill=(10, 52, 54, 255), outline=RIDER_MINT + (240,), width=2)
        paste_rgba_np(frame, np.array(pill_im, dtype=np.uint8), SAFE_X0, self.badge_y + dy_ent, opacity=ent)
        paste_rgba_np(frame, self.badge_rgba, SAFE_X0 + 19, self.badge_y + 7 + dy_ent, opacity=ent)

        if self.logos:
            lx = SAFE_X1 - 24
            for lname in reversed(self.logos[:4]):
                lim = load_logo(lname, 42)
                if lim is not None:
                    lx -= lim.width
                    paste_rgba_np(frame, np.array(lim, dtype=np.uint8), lx, self.badge_y + dy_ent, opacity=ent)
                    lx -= 14

        # 2. Headline & Dual Mint/Cyan Underline
        paste_rgba_np(frame, self.header_rgba, SAFE_X0, self.header_y + dy_ent, opacity=ent)
        ul_w = int(420 * ease_out_cubic(local_t / 0.45))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 2, self.ul_y + dy_ent), (SAFE_X0 + ul_w, self.ul_y + dy_ent), RIDER_MINT, 5, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + ul_w + 16, self.ul_y + dy_ent), (SAFE_X0 + ul_w + 74, self.ul_y + dy_ent), PANDA_PINK, 5, cv2.LINE_AA)

        if self.sub_rgba is not None:
            paste_rgba_np(frame, self.sub_rgba, SAFE_X0, self.ul_y + 16 + dy_ent, opacity=ent)

        slot_windows: Dict[int, Tuple[float, float, float, str]] = {}
        active_speaker = "senior"
        active_slot = 0
        slot_t = 0.0
        slot_progress = 0.0
        if focus_timeline:
            active_slot = int(focus_timeline[0]["focus_slot"])
        for entry in focus_timeline:
            s_idx = int(entry["focus_slot"])
            ls, le = float(entry["local_start"]), float(entry["local_end"])
            se = float(entry.get("spoken_end", le))
            spk = str(entry.get("speaker", "senior"))
            if ls <= local_t < le:
                active_speaker = spk
                active_slot = s_idx
                slot_t = max(0.0, local_t - ls)
                slot_progress = max(0.0, min(1.0, slot_t / max(0.25, se - ls)))
            if s_idx not in slot_windows:
                slot_windows[s_idx] = (ls, le, se, spk)
            else:
                os_, oe_, ose_, _ = slot_windows[s_idx]
                slot_windows[s_idx] = (min(os_, ls), max(oe_, le), max(ose_, se), spk)
        if focus_timeline and local_t >= float(focus_timeline[-1]["local_end"]):
            last_e = focus_timeline[-1]
            active_slot = int(last_e["focus_slot"])
            active_speaker = str(last_e.get("speaker", "senior"))
            slot_t = max(0.0, local_t - float(last_e["local_start"]))
            slot_progress = 1.0

        # 3. Left 2.5D Phnom Penh Map Tracking Stage OR Live Re-Motion Split Stage
        if self.map_box is not None:
            hx, hy, hx1, hy1 = self.map_box
            bw_c, bh_c = hx1 - hx, hy1 - hy
            h_im = Image.new("RGBA", (bw_c, bh_c), (0, 0, 0, 0))
            ImageDraw.Draw(h_im).rounded_rectangle([0, 0, bw_c - 1, bh_c - 1], radius=22, fill=MAP_PANEL + (248,), outline=RIDER_MINT + (240,), width=3)
            paste_rgba_np(frame, np.array(h_im, dtype=np.uint8), hx, hy, opacity=ent)

            draw_map_parallax_stage(frame, hx, hy, bw_c, bh_c, global_t, self.visual, active_speaker, active_slot, slot_progress)

            paste_rgba_np(frame, self.box_label_rgba, hx + (bw_c - self.box_label_rgba.shape[1]) // 2, hy1 - 80, opacity=ent)
            paste_rgba_np(frame, self.box_sub_rgba, hx + (bw_c - self.box_sub_rgba.shape[1]) // 2, hy1 - 44, opacity=ent)
        elif self.split_stage_rect is not None:
            sx, sy, sw, sh = self.split_stage_rect
            draw_remotion_subscene(frame, sx, sy, sw, sh, self.visual, active_slot, slot_t, slot_progress, global_t, self.cache_dir)

        # 4. Composite Map Dossier Cards (Blur -> Corner-Bracket Focus -> Completion)
        for card in self.cards:
            if card.slot_idx not in slot_windows:
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                continue
            start_t, end_t, spoken_end, _ = slot_windows[card.slot_idx]
            done_trigger_t = spoken_end if card.is_checklist else end_t

            if local_t < start_t:
                paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=0.97)
            elif local_t < done_trigger_t:
                unblur_p = ease_out_cubic((local_t - start_t) / 0.28)
                pulse = 0.78 + 0.22 * math.sin((local_t - start_t) * 5.0)
                apply_map_glow_roi(
                    frame,
                    card.x + 12,
                    card.y + 12,
                    card.w - 24,
                    card.h - 24,
                    card.radius,
                    card.accent_rgb,
                    strength=unblur_p * pulse * 0.70,
                    blur_r=24,
                )
                if unblur_p < 0.99:
                    paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=1.0 - unblur_p)
                paste_rgba_np(frame, card.sharp_active_rgba, card.x, card.y, opacity=unblur_p)
            else:
                done_p = min(1.0, (local_t - done_trigger_t) / 0.36)
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                if card.is_checklist:
                    draw_completion_overlay(frame, card, done_p)

        # 5. Bottom Animated WebSocket/Map Telemetry Strip + Top-Right Watermark
        draw_bottom_map_strip(frame, global_t)
        paste_rgba_np(frame, watermark_rgba, W - 26 - watermark_rgba.shape[1], 26, opacity=0.88)
        return frame
