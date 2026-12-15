"""
Cyber-Noir Thriller Surveillance Engine (1920x1080 @ 30fps)
Skill Inspiration: https://vidraft-ai.com/skills/2d-horror-story-video-engine

Visual Identity (Unique to Season 2 Topic #13):
- Pitch-black obsidian surveillance terminal backdrop (#07090F) with subtle horizontal
  CRT scanlines, ominous crimson radar pulse halo, tactical cyber grid, and perimeter
  hazard border outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- Neon-bracketed cyber dossier cards (Crimson #FF2A4B, Amber #F59E0B, Cyan #22D3EE, Shield #10B981)
- Animated 2D Hooded Cyber-Hacker Silhouette (glowing crimson visor) + Security Defender cast
- Top-Right Tech Time Watermark Logo outside Safe Area
- Voice-Synced Blur-Reveal + Cached Neon Glow + Randomized Checklist Completion
"""

from __future__ import annotations

import hashlib
import math
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parents[4]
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

CYBER_PANEL = (13, 18, 29)
CYBER_PANEL_DONE = (9, 13, 21)
NEON_RED = (255, 42, 75)
NEON_RED_HEX = "#FF4D6D"
NEON_AMBER = (245, 158, 11)
NEON_AMBER_HEX = "#FBBF24"
NEON_CYAN = (34, 211, 238)
NEON_CYAN_HEX = "#22D3EE"
SHIELD_GREEN = (16, 185, 129)
SHIELD_GREEN_HEX = "#34D399"

_TEXT_RAM_CACHE: Dict[str, Image.Image] = {}
_LOGO_RAM_CACHE: Dict[Tuple[str, int], Image.Image] = {}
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
        im = im.crop((max(0, int(cols[0]) - 4), max(0, int(rows[0]) - 4), min(im.width, int(cols[-1]) + 6), min(im.height, int(rows[-1]) + 6)))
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


def build_cybernoir_bg() -> np.ndarray:
    """Build procedural 1920x1080 Cyber-Noir surveillance terminal backdrop with CRT scanlines."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = xx / float(W), yy / float(H)

    red_halo = np.exp(-((nx - 0.78) ** 2 / 0.24 + (ny - 0.26) ** 2 / 0.26))
    blue_halo = np.exp(-((nx - 0.20) ** 2 / 0.28 + (ny - 0.80) ** 2 / 0.28))

    r = 7.0 + 30.0 * red_halo + 4.0 * blue_halo
    g = 9.0 + 6.0 * red_halo + 14.0 * blue_halo
    b = 15.0 + 10.0 * red_halo + 30.0 * blue_halo
    bg = np.stack([r, g, b], axis=-1)

    # Fine surveillance grid + subtle CRT scanlines
    grid = ((yy.astype(np.int32) % 80 == 0) | (xx.astype(np.int32) % 80 == 0))
    bg[grid] += np.array([5.0, 8.0, 14.0], dtype=np.float32)
    scan = (yy.astype(np.int32) % 4 == 0)
    bg[scan] *= 0.88

    out = np.clip(bg, 0, 255).astype(np.uint8)

    # Subtle dark tactical border outside Safe Area
    cv2.rectangle(out, (14, 14), (W - 15, H - 15), (42, 16, 24), 2)
    # Corner radar crosshair ticks
    for cx, cy in [(46, 46), (46, H - 46), (W - 46, H - 46)]:
        cv2.line(out, (cx - 12, cy), (cx + 12, cy), (140, 32, 48), 2)
        cv2.line(out, (cx, cy - 12), (cx, cy + 12), (140, 32, 48), 2)
    return out


def render_animated_cybernoir_bg(global_t: float) -> np.ndarray:
    """Render fast, smoothly animated Cyber-Noir multi-pool gradient background at global_t."""
    global _BG_LOW_NX, _BG_LOW_NY
    bw, bh = W // 4, H // 4
    if _BG_LOW_NX is None or _BG_LOW_NY is None:
        yy_l, xx_l = np.mgrid[0:bh, 0:bw].astype(np.float32)
        _BG_LOW_NX = xx_l / float(bw)
        _BG_LOW_NY = yy_l / float(bh)
    nx, ny = _BG_LOW_NX, _BG_LOW_NY

    # Smoothly orbiting color pools & palette shifts
    p1 = global_t * 0.42
    p2 = global_t * 0.31
    p3 = global_t * 0.53

    c1x = 0.76 + 0.16 * math.sin(p1)
    c1y = 0.28 + 0.15 * math.cos(p1 * 0.85)
    h1 = np.exp(-((nx - c1x) ** 2 / 0.24 + (ny - c1y) ** 2 / 0.28))

    c2x = 0.24 + 0.16 * math.cos(p2)
    c2y = 0.74 + 0.14 * math.sin(p2 * 0.90)
    h2 = np.exp(-((nx - c2x) ** 2 / 0.26 + (ny - c2y) ** 2 / 0.28))

    c3x = 0.50 + 0.24 * math.sin(p3 * 0.70)
    c3y = 0.54 + 0.20 * math.cos(p3)
    h3 = np.exp(-((nx - c3x) ** 2 / 0.32 + (ny - c3y) ** 2 / 0.26))

    # Color blend weights [0..1] cycling smoothly across crimson/magenta, cyan/teal, violet/amber
    m1 = 0.5 + 0.5 * math.sin(global_t * 0.36)
    m2 = 0.5 + 0.5 * math.cos(global_t * 0.29)
    m3 = 0.5 + 0.5 * math.sin(global_t * 0.25 + 1.2)

    r = (
        6.0
        + h1 * (48.0 * (1.0 - m1) + 40.0 * m1)
        + h2 * (4.0 * (1.0 - m2) + 8.0 * m2)
        + h3 * (18.0 * (1.0 - m3) + 42.0 * m3)
    )
    g = (
        8.0
        + h1 * (7.0 * (1.0 - m1) + 12.0 * m1)
        + h2 * (20.0 * (1.0 - m2) + 36.0 * m2)
        + h3 * (12.0 * (1.0 - m3) + 22.0 * m3)
    )
    b = (
        14.0
        + h1 * (20.0 * (1.0 - m1) + 46.0 * m1)
        + h2 * (46.0 * (1.0 - m2) + 48.0 * m2)
        + h3 * (44.0 * (1.0 - m3) + 14.0 * m3)
    )

    low_rgb = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    out = cv2.resize(low_rgb, (W, H), interpolation=cv2.INTER_LINEAR)

    # Subtle tactical grid + CRT scanlines
    grid_col = np.array([5, 8, 14], dtype=np.uint8)
    out[::80, :] = cv2.add(out[::80, :], np.broadcast_to(grid_col, out[::80, :].shape))
    out[:, ::80] = cv2.add(out[:, ::80], np.broadcast_to(grid_col, out[:, ::80].shape))
    out[::4] = (out[::4].astype(np.float32) * 0.88).astype(np.uint8)

    # Subtle outer tactical border + corner radar crosshair ticks
    cv2.rectangle(out, (14, 14), (W - 15, H - 15), (42, 16, 24), 2)
    for cx, cy in [(46, 46), (46, H - 46), (W - 46, H - 46)]:
        cv2.line(out, (cx - 12, cy), (cx + 12, cy), (140, 32, 48), 2)
        cv2.line(out, (cx, cy - 12), (cx, cy + 12), (140, 32, 48), 2)
    return out


def draw_bottom_cyber_strip(frame: np.ndarray, global_t: float) -> None:
    """Draw animated cyber telemetry conduit + 5 animated security icons along the bottom margin (y=1004..1056)."""
    ry = 1030
    x_start, x_end = 260, 1660

    # Base conduit rail + moving neon data pulses
    cv2.line(frame, (x_start, ry), (x_end, ry), (32, 46, 70), 2, cv2.LINE_AA)
    span = x_end - x_start
    for idx, (speed, col) in enumerate([(0.22, NEON_CYAN), (0.31, NEON_RED)]):
        prog = ((global_t * speed + idx * 0.47) % 1.0)
        if idx == 1:
            prog = 1.0 - prog
        px = int(x_start + prog * span)
        dir_sign = -1 if idx == 0 else 1
        for k in range(5):
            tx = max(x_start, min(x_end, px + dir_sign * k * 14))
            fade = max(0.15, 1.0 - k * 0.2)
            c = (int(col[0] * fade), int(col[1] * fade), int(col[2] * fade))
            cv2.circle(frame, (tx, ry), max(2, 4 - k // 2), c, -1, cv2.LINE_AA)

    def icon_backing(cx: int, w_box: int = 50, h_box: int = 44) -> None:
        cv2.rectangle(
            frame,
            (cx - w_box // 2, ry - h_box // 2),
            (cx + w_box // 2, ry + h_box // 2),
            (9, 14, 24),
            -1,
        )

    # 1. Animated Shield Icon (x=420)
    cx1 = 420
    icon_backing(cx1, 52, 46)
    pulse1 = 0.65 + 0.35 * math.sin(global_t * 3.6)
    sh_pts = np.array([
        [cx1, ry - 17],
        [cx1 + 15, ry - 11],
        [cx1 + 13, ry + 4],
        [cx1, ry + 18],
        [cx1 - 13, ry + 4],
        [cx1 - 15, ry - 11],
    ], dtype=np.int32)
    cv2.fillPoly(frame, [sh_pts], (12, 34, 32), cv2.LINE_AA)
    cv2.polylines(frame, [sh_pts], True, SHIELD_GREEN, 2, cv2.LINE_AA)
    core_r = int(4 + 2 * pulse1)
    cv2.circle(frame, (cx1, ry + 1), core_r, (int(16 + 40 * pulse1), int(185 + 60 * pulse1), 140), -1, cv2.LINE_AA)

    # 2. Animated Padlock Icon (x=640)
    cx2 = 640
    icon_backing(cx2, 52, 46)
    pulse2 = 0.55 + 0.45 * math.sin(global_t * 2.8 + 1.0)
    lock_col = (int(28 + 16 * pulse2), int(175 + 60 * pulse2), 238)
    cv2.ellipse(frame, (cx2, ry - 5), (8, 9), 0, 180, 360, lock_col, 2, cv2.LINE_AA)
    cv2.rectangle(frame, (cx2 - 13, ry - 5), (cx2 + 13, ry + 15), (14, 28, 44), -1)
    cv2.rectangle(frame, (cx2 - 13, ry - 5), (cx2 + 13, ry + 15), lock_col, 2, cv2.LINE_AA)
    cv2.circle(frame, (cx2, ry + 5), 3, lock_col, -1, cv2.LINE_AA)

    # 3. Animated Cyber Telemetry Equalizer Bars (center x=960)
    cx3 = 960
    icon_backing(cx3, 180, 44)
    n_bars = 11
    bar_sp = 14
    x0_b = cx3 - ((n_bars - 1) * bar_sp) // 2
    for bi in range(n_bars):
        wave = 0.5 + 0.5 * math.sin(global_t * 4.5 + bi * 0.65)
        bh_val = int(5 + wave * 13)
        bx = x0_b + bi * bar_sp
        if bi < 3 or bi > 7:
            b_col = NEON_CYAN
        elif bi == 5:
            b_col = NEON_RED
        else:
            b_col = SHIELD_GREEN
        cv2.line(frame, (bx, ry - bh_val), (bx, ry + bh_val), b_col, 5, cv2.LINE_AA)

    # 4. Animated API Key / Token Icon (x=1280)
    cx4 = 1280
    icon_backing(cx4, 58, 46)
    pulse4 = 0.5 + 0.5 * math.sin(global_t * 3.2 + 2.1)
    key_col = (int(220 + 35 * pulse4), int(145 + 55 * pulse4), int(12 + 40 * pulse4))
    cv2.circle(frame, (cx4 - 10, ry), 8, (24, 20, 12), -1, cv2.LINE_AA)
    cv2.circle(frame, (cx4 - 10, ry), 8, key_col, 2, cv2.LINE_AA)
    cv2.line(frame, (cx4 - 2, ry), (cx4 + 17, ry), key_col, 3, cv2.LINE_AA)
    cv2.line(frame, (cx4 + 10, ry), (cx4 + 10, ry + 7), key_col, 2, cv2.LINE_AA)
    cv2.line(frame, (cx4 + 16, ry), (cx4 + 16, ry + 9), key_col, 2, cv2.LINE_AA)
    shimmer_x = int(cx4 - 2 + ((global_t * 28.0) % 19.0))
    cv2.circle(frame, (shimmer_x, ry), 3, (255, 245, 200), -1, cv2.LINE_AA)

    # 5. Animated Radar Scanner Icon (x=1500)
    cx5 = 1500
    icon_backing(cx5, 52, 46)
    cv2.circle(frame, (cx5, ry), 17, (18, 12, 18), -1, cv2.LINE_AA)
    cv2.circle(frame, (cx5, ry), 17, NEON_RED, 2, cv2.LINE_AA)
    cv2.circle(frame, (cx5, ry), 9, (95, 24, 38), 1, cv2.LINE_AA)
    ang = global_t * 2.6
    sx = int(cx5 + math.cos(ang) * 15)
    sy = int(ry + math.sin(ang) * 15)
    cv2.line(frame, (cx5, ry), (sx, sy), NEON_CYAN, 2, cv2.LINE_AA)
    cv2.circle(frame, (cx5, ry), 3, NEON_RED, -1, cv2.LINE_AA)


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


def apply_glow_roi(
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
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(roi * (1.0 - a * 0.48) + col * (a * 0.85), 0, 255).astype(np.uint8)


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
        lx0, lx1 = base_x + int(cols[0]) - 2, base_x + int(cols[-1]) + 4
        row_weights = band.sum(axis=1).astype(np.float32)
        cy_rel = int(np.sum(np.arange(a, b + 1, dtype=np.float32) * row_weights) / row_weights.sum()) if row_weights.sum() > 0 else (a + b) // 2
        lines.append((lx0, lx1, base_y + cy_rel))
    return lines


def draw_cyber_characters(
    frame_rgb: np.ndarray,
    cx: int,
    cy: int,
    scale: float,
    role: str,
    t: float,
    pose: str = "idle",
) -> None:
    """Draw 2D Hooded Cyber-Hacker Silhouette (glowing crimson eyes) & Security Defender."""
    bob = int(math.sin(t * 3.5) * 4 * scale)
    wave = int(math.sin(t * 5.2) * 12 * scale)
    hx, hy = cx, int(cy - 52 * scale) + bob
    r = int(22 * scale)
    lw = max(4, int(5 * scale))

    if role == "hacker":
        # Dark hooded silhouette + ominous glowing neon-red eyes!
        hood = np.array([
            [hx, hy - int(34 * scale)],
            [hx + int(30 * scale), hy + int(8 * scale)],
            [hx + int(38 * scale), hy + int(76 * scale)],
            [hx - int(38 * scale), hy + int(76 * scale)],
            [hx - int(30 * scale), hy + int(8 * scale)],
        ], dtype=np.int32)
        cv2.fillPoly(frame_rgb, [hood], (18, 12, 22), cv2.LINE_AA)
        cv2.polylines(frame_rgb, [hood], True, NEON_RED, 3, cv2.LINE_AA)
        cv2.circle(frame_rgb, (hx, hy), int(16 * scale), (8, 8, 12), -1, cv2.LINE_AA)
        # Glowing hacker eyes
        cv2.circle(frame_rgb, (hx - int(6 * scale), hy - int(2 * scale)), max(3, int(3.5 * scale)), NEON_RED, -1, cv2.LINE_AA)
        cv2.circle(frame_rgb, (hx + int(6 * scale), hy - int(2 * scale)), max(3, int(3.5 * scale)), NEON_RED, -1, cv2.LINE_AA)
        return

    # Security Defender / Dev figure
    col = NEON_CYAN if role == "senior" else NEON_AMBER
    cv2.circle(frame_rgb, (hx, hy), r, (10, 14, 22), -1, cv2.LINE_AA)
    cv2.circle(frame_rgb, (hx, hy), r, col, lw, cv2.LINE_AA)
    neck_y = hy + r
    hip_y = neck_y + int(56 * scale)
    cv2.line(frame_rgb, (hx, neck_y), (hx, hip_y), col, lw, cv2.LINE_AA)

    sh_y = neck_y + int(14 * scale)
    if pose == "panic":
        cv2.line(frame_rgb, (hx, sh_y), (hx - int(34 * scale), sh_y - int(24 * scale) + wave // 2), col, lw, cv2.LINE_AA)
        cv2.line(frame_rgb, (hx, sh_y), (hx + int(34 * scale), sh_y - int(24 * scale) - wave // 2), col, lw, cv2.LINE_AA)
    elif pose == "celebrate":
        cv2.line(frame_rgb, (hx, sh_y), (hx - int(36 * scale), sh_y - int(28 * scale) - wave // 2), col, lw, cv2.LINE_AA)
        cv2.line(frame_rgb, (hx, sh_y), (hx + int(36 * scale), sh_y - int(28 * scale) + wave // 2), col, lw, cv2.LINE_AA)
    else:
        cv2.line(frame_rgb, (hx, sh_y), (hx - int(28 * scale), sh_y + int(22 * scale)), col, lw, cv2.LINE_AA)
        cv2.line(frame_rgb, (hx, sh_y), (hx + int(40 * scale), sh_y - int(8 * scale) + wave // 2), col, lw, cv2.LINE_AA)

    cv2.line(frame_rgb, (hx, hip_y), (hx - int(20 * scale), hip_y + int(42 * scale)), col, lw, cv2.LINE_AA)
    cv2.line(frame_rgb, (hx, hip_y), (hx + int(20 * scale), hip_y + int(42 * scale)), col, lw, cv2.LINE_AA)


class CyberCard:
    def __init__(
        self,
        item: Dict[str, Any],
        slot_idx: int,
        x: int,
        y: int,
        w: int,
        h: int,
        is_checklist: bool,
        completion_mode: str,
        cache_dir: Path,
    ) -> None:
        self.slot_idx = slot_idx
        self.x, self.y, self.w, self.h = x, y, w, h
        self.radius = 20
        self.is_checklist = is_checklist
        self.completion_mode = completion_mode
        self.accent_rgb: Tuple[int, int, int] = item.get("accent", NEON_RED)
        self.accent_hex: str = item.get("accent_hex", NEON_RED_HEX)
        self.checkbox_rect: Optional[Tuple[int, int, int, int]] = None
        self.strike_lines: List[Tuple[int, int, int]] = []
        self.sharp_active_rgba, self.sharp_done_rgba, self.blurred_rgba = self._build_buffers(item, cache_dir)

    def _build_buffers(self, item: Dict[str, Any], cache_dir: Path) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        w, h = self.w, self.h
        pad = 12
        use_checkbox = self.is_checklist and self.completion_mode == "checkbox"
        tag_str = str(item.get("tag", ""))
        wide_tag = (not use_checkbox) and len(tag_str) >= 3
        left_col = 104 if wide_tag else (82 if (use_checkbox or tag_str) else 22)

        logo_name = item.get("logo")
        logo_im = load_logo(logo_name, 72) if logo_name else None
        stamp_str = str(item.get("stamp", ""))
        right_pad = 106 if logo_im is not None else (210 if (stamp_str and w >= 600) else 28)

        text_x = pad + left_col + 14
        text_max_w = max(240, w - text_x - pad - right_pad)

        if h >= 330:
            t_sz, b_sz = 38, 27
        elif h >= 240:
            t_sz, b_sz = 34, 24
        else:
            t_sz, b_sz = 30, 22

        kicker_txt = str(item.get("kicker", ""))
        code_txt = str(item.get("code", ""))
        title_txt = str(item.get("title", ""))
        body_txt = str(item.get("body", ""))

        kicker_im = render_khmer_png(kicker_txt, 21, text_max_w, self.accent_hex, cache_dir, "left", 0, "Battambang-Black") if kicker_txt else None
        title_im = render_khmer_png(title_txt, t_sz, text_max_w, "#F8FAFC", cache_dir, "left", 1, "Battambang-Black")
        body_im = render_khmer_png(body_txt, b_sz, text_max_w, "#CBD5E1", cache_dir, "left", 0, "Battambang-Bold") if body_txt else None
        code_im = render_khmer_png(code_txt, 21, text_max_w - 24, "#FCA5A5", cache_dir, "left", 0, "Battambang-Bold") if code_txt else None

        avail_h = h - pad * 2 - 36
        g1 = 6 if kicker_im else 0
        g2 = 8 if body_im else 0
        g3 = 12 if code_im else 0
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

        cy = pad + 18 + max(4, (avail_h - total_th) // 2)

        def render_variant(is_active: bool, is_done: bool) -> Image.Image:
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
            bg = CYBER_PANEL_DONE if is_done else CYBER_PANEL
            bcol = self.accent_rgb if is_active else (SHIELD_GREEN if (is_done and self.is_checklist) else (46, 58, 82))

            if is_active:
                # Corner-only neon targeting brackets on active cards (no full perimeter outline border)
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
                pcol = self.accent_rgb if is_active else (SHIELD_GREEN if (is_done and self.is_checklist) else (30, 41, 59))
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
                cx_box0, cy_box0 = text_x, cur_y
                cx_box1, cy_box1 = min(x1 - 24, text_x + text_max_w), cur_y + code_box_h
                d.rounded_rectangle([cx_box0, cy_box0, cx_box1, cy_box1], radius=10, fill=(6, 9, 15, 255), outline=(76, 36, 48, 220), width=2)
                c_draw = code_im
                if c_draw.width > (cx_box1 - cx_box0 - 20):
                    sc_c = (cx_box1 - cx_box0 - 20) / float(c_draw.width)
                    c_draw = c_draw.resize((max(1, int(c_draw.width * sc_c)), max(1, int(c_draw.height * sc_c))), Image.Resampling.LANCZOS)
                im.alpha_composite(c_draw, (cx_box0 + 12, cy_box0 + (code_box_h - c_draw.height) // 2))

            if stamp_str and (is_active or is_done):
                is_good = stamp_str in ("SECURED", "SHIELDED", "SAFE", "CLEAN", "PINNED")
                st_hex = SHIELD_GREEN_HEX if is_good else NEON_RED_HEX
                st_rgb = SHIELD_GREEN if is_good else NEON_RED
                st_im = render_khmer_png(stamp_str, 18, 420, st_hex, cache_dir, "center", 0, "Battambang-Black")
                sw, sh = st_im.width + 24, st_im.height + 10
                sx0, sy0 = x1 - 20 - sw, y0 + 14
                d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=8, fill=bg + (255,), outline=st_rgb + (235,), width=2)
                im.alpha_composite(st_im, (sx0 + 12, sy0 + 5))

            if is_active and not self.strike_lines:
                self.strike_lines.extend(_detect_text_strike_lines(title_im, text_x, title_y))
                if body_im is not None:
                    self.strike_lines.extend(_detect_text_strike_lines(body_im, text_x, body_y))

            return im

        im_active = render_variant(is_active=True, is_done=False)
        im_done = render_variant(is_active=False, is_done=True)

        if self.is_checklist and self.completion_mode == "strikethrough":
            arr_done = np.array(im_done, dtype=np.float32)
            bg_arr = np.array(CYBER_PANEL_DONE, dtype=np.float32)[None, None, :]
            mask_in = np.zeros((h, w), dtype=np.float32)
            mask_in[pad + 6 : h - pad - 6, pad + 6 : w - pad - 6] = 1.0
            arr_done[..., :3] = arr_done[..., :3] * (1.0 - 0.30 * mask_in[..., None]) + bg_arr * (0.30 * mask_in[..., None])
            im_done = Image.fromarray(np.clip(arr_done, 0, 255).astype(np.uint8), mode="RGBA")

        arr_sharp = np.array(render_variant(is_active=False, is_done=False), dtype=np.uint8)
        blurred_rgb = cv2.GaussianBlur(arr_sharp[..., :3], (0, 0), sigmaX=13.5, sigmaY=13.5)

        im_shell = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(im_shell)
        x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
        d_b.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=CYBER_PANEL_DONE + (248,), outline=(52, 42, 64, 235), width=2)

        inner_mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(inner_mask).rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=max(4, self.radius - 4), fill=255)
        inner_m = (np.array(inner_mask, dtype=np.float32) / 255.0)[..., None]

        shell_np = np.array(im_shell, dtype=np.float32)
        veil = np.array((14, 18, 28), dtype=np.float32)[None, None, :]
        mixed = blurred_rgb.astype(np.float32) * 0.62 + veil * 0.38
        shell_np[..., :3] = shell_np[..., :3] * (1.0 - inner_m * 0.90) + mixed * (inner_m * 0.90)
        im_blurred = Image.fromarray(np.clip(shell_np, 0, 255).astype(np.uint8), mode="RGBA")

        d_top = ImageDraw.Draw(im_blurred)
        c_im = render_khmer_png("LOCKED •••", 18, 400, NEON_RED_HEX, cache_dir, "center", 0, "Battambang-Black")
        pw, ph = c_im.width + 36, c_im.height + 14
        px0 = x1 - pw - 24
        py0 = (y0 + y1 - ph) // 2
        d_top.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=(14, 10, 18, 235), outline=NEON_RED + (220,), width=2)
        im_blurred.alpha_composite(c_im, (px0 + (pw - c_im.width) // 2, py0 + (ph - c_im.height) // 2))

        return (
            np.array(im_active, dtype=np.uint8),
            np.array(im_done, dtype=np.uint8),
            np.array(im_blurred, dtype=np.uint8),
        )


def draw_completion_overlay(frame_rgb: np.ndarray, card: CyberCard, done_progress: float) -> None:
    p = ease_out_cubic(done_progress)
    if p <= 0.01:
        return
    if card.completion_mode == "strikethrough":
        n_lines = max(1, len(card.strike_lines))
        for li, (lx0, lx1, ly) in enumerate(card.strike_lines):
            sub_start = (li / n_lines) * 0.42
            sub_end = min(1.0, sub_start + 0.60)
            lp = ease_out_cubic((done_progress - sub_start) / max(0.05, sub_end - sub_start))
            if lp <= 0.01:
                continue
            gx0, gx1 = card.x + lx0, card.x + int(lx0 + (lx1 - lx0) * lp)
            gy = card.y + ly
            if gx1 > gx0 + 2:
                cv2.line(frame_rgb, (gx0, gy + 2), (gx1, gy + 2), (6, 9, 15), 7, cv2.LINE_AA)
                cv2.line(frame_rgb, (gx0, gy), (gx1, gy), SHIELD_GREEN, 5, cv2.LINE_AA)
    elif card.completion_mode == "checkbox" and card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        cx, cy = card.x + (bx0 + bx1) // 2, card.y + (by0 + by1) // 2
        half = int(((bx1 - bx0) // 2) * (0.85 + 0.18 * ease_out_back(min(1.0, done_progress * 1.4))))
        x0, y0, x1, y1 = cx - half, cy - half, cx + half, cy + half
        bw, bh = (x1 - x0) + 12, (y1 - y0) + 12
        box_im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(box_im).rounded_rectangle([6, 6, bw - 7, bh - 7], radius=12, fill=SHIELD_GREEN + (255,), outline=(255, 255, 255, 235), width=3)
        paste_rgba_np(frame_rgb, np.array(box_im, dtype=np.uint8), x0 - 6, y0 - 6, opacity=min(1.0, done_progress * 3.0))

        cp = ease_out_cubic(max(0.0, (done_progress - 0.14) / 0.72))
        if cp > 0.01:
            pt1 = (cx - int(half * 0.48), cy + int(half * 0.04))
            pt2 = (cx - int(half * 0.10), cy + int(half * 0.42))
            pt3 = (cx + int(half * 0.52), cy - int(half * 0.36))
            if cp <= 0.40:
                f1 = cp / 0.40
                cv2.line(frame_rgb, pt1, (int(pt1[0] + (pt2[0] - pt1[0]) * f1), int(pt1[1] + (pt2[1] - pt1[1]) * f1)), (255, 255, 255), 6, cv2.LINE_AA)
            else:
                cv2.line(frame_rgb, pt1, pt2, (255, 255, 255), 6, cv2.LINE_AA)
                f2 = (cp - 0.40) / 0.60
                cv2.line(frame_rgb, pt2, (int(pt2[0] + (pt3[0] - pt2[0]) * f2), int(pt2[1] + (pt3[1] - pt2[1]) * f2)), (255, 255, 255), 6, cv2.LINE_AA)


class PrebuiltCyberScene:
    def __init__(self, scene_spec: Dict[str, Any], cache_dir: Path) -> None:
        self.spec = scene_spec
        self.visual = str(scene_spec["visual"])
        self.layout = str(scene_spec.get("layout", "rows"))
        self.is_checklist = bool(scene_spec.get("is_checklist", False))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.logos: List[str] = list(scene_spec.get("logos", []))
        self.has_hacker = bool(scene_spec.get("has_hacker", False))

        badge_im = render_khmer_png(str(scene_spec.get("badge", "BREACH ALERT • EP 13")), 22, 900, "#FFFFFF", cache_dir, "left", 0, "Battambang-Black")
        self.badge_rgba = np.array(badge_im, dtype=np.uint8)

        head_im = render_khmer_png(str(scene_spec["header"]), 46, SAFE_W - 240, "#F8FAFC", cache_dir, "left", 1, "Battambang-Black")
        if head_im.height > 88:
            sc = 88.0 / head_im.height
            head_im = head_im.resize((max(1, int(head_im.width * sc)), 88), Image.Resampling.LANCZOS)
        self.header_rgba = np.array(head_im, dtype=np.uint8)

        self.badge_y = SAFE_Y0 + 2
        self.badge_h = self.badge_rgba.shape[0] + 14
        self.header_y = self.badge_y + self.badge_h + 10
        self.ul_y = self.header_y + self.header_rgba.shape[0] + 10

        sub_txt = str(scene_spec.get("subhead", ""))
        self.sub_rgba = np.array(render_khmer_png(sub_txt, 24, SAFE_W - 40, NEON_AMBER_HEX, cache_dir, "left", 0, "Battambang-Bold"), dtype=np.uint8) if sub_txt else None
        content_y0 = self.ul_y + 18 + (self.sub_rgba.shape[0] + 14 if self.sub_rgba is not None else 0)
        content_y1 = SAFE_Y1 - 6

        cards_x0 = SAFE_X0
        if self.has_hacker:
            self.hacker_box = (SAFE_X0, content_y0 + 10, 340, content_y1 - content_y0 - 20)
            cards_x0 = SAFE_X0 + 372
        else:
            self.hacker_box = None

        cards_w = SAFE_X1 - cards_x0
        items: List[Dict[str, Any]] = scene_spec["items"]
        n = len(items)
        self.cards: List[CyberCard] = []

        if self.layout == "grid_2x2" and n == 4:
            cw = (cards_w - 28) // 2
            ch = (content_y1 - content_y0 - 24) // 2
            for idx, it in enumerate(items):
                cx = cards_x0 + (idx % 2) * (cw + 28)
                cy = content_y0 + (idx // 2) * (ch + 24)
                self.cards.append(CyberCard(it, idx, cx, cy, cw, ch, self.is_checklist, self.completion_mode, cache_dir))
        elif self.layout == "three_col" and n == 3:
            cw = (cards_w - 48) // 3
            ch = content_y1 - content_y0 - 14
            for idx, it in enumerate(items):
                cx = cards_x0 + idx * (cw + 24)
                cy = content_y0 + 8
                self.cards.append(CyberCard(it, idx, cx, cy, cw, ch, self.is_checklist, self.completion_mode, cache_dir))
        else:
            gap = 20
            ch = min(330, (content_y1 - content_y0 - gap * (n - 1)) // max(1, n))
            tot_h = ch * n + gap * (n - 1)
            sy0 = content_y0 + max(0, (content_y1 - content_y0 - tot_h) // 2)
            for idx, it in enumerate(items):
                cy = sy0 + idx * (ch + gap)
                self.cards.append(CyberCard(it, idx, cards_x0, cy, cards_w, ch, self.is_checklist, self.completion_mode, cache_dir))

        box_label = str(scene_spec.get("box_label", "THREAT MONITOR"))
        box_sub = str(scene_spec.get("box_sub", "MOBILE CYBER AUDIT"))
        self.box_label_rgba = np.array(render_khmer_png(box_label, 23, 320, NEON_RED_HEX, cache_dir, "center", 0, "Battambang-Black"), dtype=np.uint8)
        self.box_sub_rgba = np.array(render_khmer_png(box_sub, 17, 320, NEON_CYAN_HEX, cache_dir, "center", 0, "Battambang-Bold"), dtype=np.uint8)

    def render_frame(
        self,
        base_bg: np.ndarray,
        watermark_rgba: np.ndarray,
        local_t: float,
        focus_timeline: List[Dict[str, Any]],
        global_t: float,
    ) -> np.ndarray:
        frame = render_animated_cybernoir_bg(global_t)
        ent = ease_out_cubic(local_t / 0.30)
        dy_ent = int((1.0 - ent) * 14)

        # 1. Neon Alert Pill + Tech Logos inside Safe Area (clear of top-right watermark)
        pw, ph = self.badge_rgba.shape[1] + 36, self.badge_h
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pill_im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=10, fill=(159, 18, 57, 255), outline=NEON_RED + (240,), width=2)
        paste_rgba_np(frame, np.array(pill_im, dtype=np.uint8), SAFE_X0, self.badge_y + dy_ent, opacity=ent)
        paste_rgba_np(frame, self.badge_rgba, SAFE_X0 + 18, self.badge_y + 7 + dy_ent, opacity=ent)

        if self.logos:
            lx = SAFE_X1 - 24
            for lname in reversed(self.logos[:4]):
                lim = load_logo(lname, 42)
                if lim is not None:
                    lx -= lim.width
                    paste_rgba_np(frame, np.array(lim, dtype=np.uint8), lx, self.badge_y + dy_ent, opacity=ent)
                    lx -= 14

        # 2. Headline & Neon Underline
        paste_rgba_np(frame, self.header_rgba, SAFE_X0, self.header_y + dy_ent, opacity=ent)
        ul_w = int(420 * ease_out_cubic(local_t / 0.45))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 2, self.ul_y + dy_ent), (SAFE_X0 + ul_w, self.ul_y + dy_ent), NEON_RED, 5, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + ul_w + 16, self.ul_y + dy_ent), (SAFE_X0 + ul_w + 72, self.ul_y + dy_ent), NEON_CYAN, 5, cv2.LINE_AA)

        if self.sub_rgba is not None:
            paste_rgba_np(frame, self.sub_rgba, SAFE_X0, self.ul_y + 16 + dy_ent, opacity=ent)

        slot_windows: Dict[int, Tuple[float, float, float, str]] = {}
        active_speaker = "senior"
        for entry in focus_timeline:
            s_idx = int(entry["focus_slot"])
            ls, le = float(entry["local_start"]), float(entry["local_end"])
            se = float(entry.get("spoken_end", le))
            spk = str(entry.get("speaker", "senior"))
            if ls <= local_t < le:
                active_speaker = spk
            if s_idx not in slot_windows:
                slot_windows[s_idx] = (ls, le, se, spk)
            else:
                os_, oe_, ose_, _ = slot_windows[s_idx]
                slot_windows[s_idx] = (min(os_, ls), max(oe_, le), max(ose_, se), spk)

        # 3. Left Cyber-Noir Hooded Hacker & Defender Silhouette Terminal Box
        if self.hacker_box is not None:
            hx, hy, hw_b, hh_b = self.hacker_box
            h_im = Image.new("RGBA", (hw_b, hh_b), (0, 0, 0, 0))
            hd = ImageDraw.Draw(h_im)
            hd.rounded_rectangle([0, 0, hw_b - 1, hh_b - 1], radius=22, fill=(9, 13, 21, 245), outline=NEON_RED + (220,), width=3)
            paste_rgba_np(frame, np.array(h_im, dtype=np.uint8), hx, hy, opacity=ent)

            draw_cyber_characters(frame, hx + hw_b // 2 - 64, hy + hh_b // 2 - 10, 1.05, "hacker", global_t, pose="idle")
            pose_def = "celebrate" if self.visual == "cn_outro_next14" else ("panic" if active_speaker == "junior" else "idle")
            role_def = "junior" if active_speaker == "junior" else "senior"
            draw_cyber_characters(frame, hx + hw_b // 2 + 64, hy + hh_b // 2 + 12, 0.94, role_def, global_t + 0.6, pose=pose_def)

            paste_rgba_np(frame, self.box_label_rgba, hx + (hw_b - self.box_label_rgba.shape[1]) // 2, hy + hh_b - 128, opacity=ent)
            paste_rgba_np(frame, self.box_sub_rgba, hx + (hw_b - self.box_sub_rgba.shape[1]) // 2, hy + hh_b - 78, opacity=ent)

        # 4. Composite Cyber Dossier Cards (Blur -> Neon Glow -> Checklist Completion)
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
                apply_glow_roi(
                    frame,
                    card.x + 12,
                    card.y + 12,
                    card.w - 24,
                    card.h - 24,
                    card.radius,
                    card.accent_rgb,
                    strength=unblur_p * pulse * 0.72,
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

        # 5. Bottom Animated Cyber Telemetry + Icon Strip & Top-Right Watermark
        draw_bottom_cyber_strip(frame, global_t)
        paste_rgba_np(frame, watermark_rgba, W - 26 - watermark_rgba.shape[1], 26, opacity=0.86)
        return frame
