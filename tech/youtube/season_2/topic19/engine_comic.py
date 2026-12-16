"""
Hand-Inked True-Story Comic Engine (1920x1080 @ 30fps)
Skill Inspiration: https://vidraft-ai.com/skills/stickman-hand-inked-true-story-video-maker

Visual Identity (Unique to Season 2 Topic #19):
- Warm vintage sepia-parchment animated sketchbook backdrop with drifting warm amber/coral
  light pools, faint ruled notebook grid, red ink left margin rule, and hand-inked corner marks
- Expressive hand-inked brush stickmen & comic speech bubbles inside synchronized split-stage
  comic panels (matching every spoken cue across Chapters 01–06 + Cold Open)
- Active comic panels use corner-only thick ink brackets (NO double full perimeter outline border)
- Animated bottom hand-inked comic icon strip (`y=1004..1056`, outside Safe Area)
- Top-Right Tech Time Watermark Logo outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- Voice-Synced Blur-Reveal (`LOCKED •••`) + Randomized Checklist Completion (Crimson Strike / Teal ✓)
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

# Hand-Inked True-Story Comic Palette (Warm Sepia Sketchbook & Ink)
CARD_IVORY = (252, 248, 238)
CARD_SEPIA = (240, 231, 212)
INK_DARK = "#1A1614"
INK_SUB = "#473F37"
INK_CHARCOAL = (26, 22, 20)

INK_CRIMSON = (214, 38, 56)
INK_CRIMSON_HEX = "#D62638"
INK_TEAL = (13, 122, 110)
INK_TEAL_HEX = "#0D7A6E"
INK_COBALT = (29, 78, 216)
INK_COBALT_HEX = "#1D4ED8"
INK_GOLD = (212, 118, 12)
INK_GOLD_HEX = "#D4760C"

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


def build_comic_bg() -> np.ndarray:
    """Static warm sepia sketchbook background (used by thumbnail generator)."""
    return render_animated_comic_bg(1.8)


def render_animated_comic_bg(global_t: float) -> np.ndarray:
    """Render warm sunlit vintage sepia sketchbook backdrop with animated light pools & margin rule."""
    global _BG_LOW_NX, _BG_LOW_NY
    bw, bh = W // 4, H // 4
    if _BG_LOW_NX is None or _BG_LOW_NY is None:
        yy_l, xx_l = np.mgrid[0:bh, 0:bw].astype(np.float32)
        _BG_LOW_NX = xx_l / float(bw)
        _BG_LOW_NY = yy_l / float(bh)
    nx, ny = _BG_LOW_NX, _BG_LOW_NY

    p1 = global_t * 0.34
    p2 = global_t * 0.27
    p3 = global_t * 0.41

    c1x = 0.25 + 0.16 * math.sin(p1)
    c1y = 0.28 + 0.14 * math.cos(p1 * 0.85)
    h1 = np.exp(-((nx - c1x) ** 2 / 0.30 + (ny - c1y) ** 2 / 0.30))

    c2x = 0.78 + 0.14 * math.cos(p2)
    c2y = 0.74 + 0.14 * math.sin(p2 * 0.90)
    h2 = np.exp(-((nx - c2x) ** 2 / 0.28 + (ny - c2y) ** 2 / 0.28))

    c3x = 0.50 + 0.22 * math.sin(p3 * 0.65)
    c3y = 0.52 + 0.18 * math.cos(p3)
    h3 = np.exp(-((nx - c3x) ** 2 / 0.34 + (ny - c3y) ** 2 / 0.30))

    m1 = 0.5 + 0.5 * math.sin(global_t * 0.30)
    m2 = 0.5 + 0.5 * math.cos(global_t * 0.25)

    # Warm parchment cream base (#F4ECE0 -> #EBDCBE) with subtle sunlit coral/gold drift
    r = 228.0 + h1 * (22.0 * (1.0 - m1) + 14.0 * m1) + h2 * (12.0 * m2) + h3 * 10.0
    g = 216.0 + h1 * (16.0 * (1.0 - m1) + 22.0 * m1) + h2 * (18.0 * m2) + h3 * 12.0
    b = 196.0 + h1 * (10.0 * (1.0 - m1) + 24.0 * m1) + h2 * (26.0 * (1.0 - m2)) + h3 * 14.0

    low_rgb = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    out = cv2.resize(low_rgb, (W, H), interpolation=cv2.INTER_LINEAR)

    # Subtle sketchbook ruled lines + crimson notebook margin on left
    for ry in range(72, H - 56, 64):
        cv2.line(out, (36, ry), (W - 36, ry), (218, 206, 186), 1)
    cv2.line(out, (112, 24), (112, H - 24), (222, 152, 152), 2)

    # Hand-inked outer sketchbook border + corner pen dots
    cv2.rectangle(out, (16, 16), (W - 17, H - 17), (92, 78, 66), 2)
    for cx, cy in [(42, 42), (42, H - 42), (W - 42, H - 42)]:
        cv2.circle(out, (cx, cy), 6, INK_CRIMSON, -1, cv2.LINE_AA)
    return out


def get_glow_mask(w: int, h: int, radius: int, blur_r: int = 20) -> np.ndarray:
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


def apply_comic_shadow_roi(
    canvas_rgb: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int,
    color_rgb: Tuple[int, int, int],
    strength: float,
    blur_r: int = 20,
) -> None:
    if strength <= 0.01:
        return
    mask = get_glow_mask(w, h, radius, blur_r)
    pad = blur_r * 2
    gx0, gy0 = x - pad + 4, y - pad + 6
    mh, mw = mask.shape
    cx0, cy0 = max(0, gx0), max(0, gy0)
    cx1, cy1 = min(W, gx0 + mw), min(H, gy0 + mh)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    mx0, my0 = cx0 - gx0, cy0 - gy0
    a = (mask[my0 : my0 + (cy1 - cy0), mx0 : mx0 + (cx1 - cx0)] * strength)[..., None]
    roi = canvas_rgb[cy0:cy1, cx0:cx1].astype(np.float32)
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    # Subtle warm ink drop shadow + colored halo tint on light sketchbook paper
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(roi * (1.0 - a * 0.22) + col * (a * 0.24), 0, 255).astype(np.uint8)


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


def draw_stickman(
    frame: np.ndarray,
    cx: int,
    cy: int,
    scale: float = 1.0,
    pose: str = "idle",
    col: Tuple[int, int, int] = INK_CHARCOAL,
    accent: Tuple[int, int, int] = INK_CRIMSON,
    global_t: float = 0.0,
) -> None:
    """Draw expressive hand-inked brush stickman (`crying`, `angry`, `coding`, `juggling`, `cash`, `run`)."""
    s = scale
    head_r = max(10, int(18 * s))
    hy = cy - int(48 * s)
    # Head ink circle (double-stroke sketch wobble look)
    cv2.circle(frame, (cx, hy), head_r, (255, 252, 244), -1, cv2.LINE_AA)
    cv2.circle(frame, (cx, hy), head_r, col, max(2, int(4 * s)), cv2.LINE_AA)

    # Expressive ink eyes/mouth
    ew = max(3, int(6 * s))
    if pose == "crying":
        cv2.line(frame, (cx - ew - 3, hy - 3), (cx - 2, hy), col, 2, cv2.LINE_AA)
        cv2.line(frame, (cx + 2, hy), (cx + ew + 3, hy - 3), col, 2, cv2.LINE_AA)
        tear_y = int((global_t * 28) % int(14 * s))
        cv2.circle(frame, (cx - ew, hy + 5 + tear_y), max(2, int(3 * s)), (56, 189, 248), -1, cv2.LINE_AA)
        cv2.circle(frame, (cx + ew, hy + 7 + tear_y), max(2, int(3 * s)), (56, 189, 248), -1, cv2.LINE_AA)
        cv2.ellipse(frame, (cx, hy + int(9 * s)), (int(6 * s), int(4 * s)), 0, 180, 360, col, 2, cv2.LINE_AA)
    elif pose == "angry":
        cv2.line(frame, (cx - ew - 2, hy - 6), (cx - 2, hy - 2), col, 2, cv2.LINE_AA)
        cv2.line(frame, (cx + 2, hy - 2), (cx + ew + 2, hy - 6), col, 2, cv2.LINE_AA)
        cv2.circle(frame, (cx - ew + 1, hy + 1), 2, col, -1)
        cv2.circle(frame, (cx + ew - 1, hy + 1), 2, col, -1)
        cv2.rectangle(frame, (cx - 6, hy + 5), (cx + 6, hy + 10), accent, 2)
    else:
        cv2.circle(frame, (cx - ew + 1, hy - 2), 2, col, -1)
        cv2.circle(frame, (cx + ew - 1, hy - 2), 2, col, -1)
        cv2.ellipse(frame, (cx, hy + int(5 * s)), (int(6 * s), int(4 * s)), 0, 0, 180, col, 2, cv2.LINE_AA)

    sh_y = hy + head_r + int(6 * s)
    hip_y = sh_y + int(38 * s)
    thick = max(3, int(4 * s))

    # Torso + arms + legs
    lean = int(10 * s) if pose in ("coding", "run") else 0
    cv2.line(frame, (cx, sh_y), (cx - lean, hip_y), col, thick, cv2.LINE_AA)

    if pose == "crying":
        cv2.line(frame, (cx, sh_y + 4), (cx - int(18 * s), hy + int(4 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, sh_y + 4), (cx + int(18 * s), hy + int(4 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, hip_y), (cx - int(14 * s), hip_y + int(32 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, hip_y), (cx + int(14 * s), hip_y + int(32 * s)), col, thick, cv2.LINE_AA)
    elif pose == "angry":
        arm_wave = int(6 * math.sin(global_t * 7.0) * s)
        cv2.line(frame, (cx, sh_y + 4), (cx + int(34 * s), sh_y - int(8 * s) + arm_wave), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, sh_y + 4), (cx - int(22 * s), sh_y + int(18 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, hip_y), (cx - int(16 * s), hip_y + int(34 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, hip_y), (cx + int(18 * s), hip_y + int(34 * s)), col, thick, cv2.LINE_AA)
    elif pose == "juggling":
        w1 = int(10 * math.sin(global_t * 6.0) * s)
        cv2.line(frame, (cx, sh_y + 4), (cx - int(32 * s), sh_y - int(14 * s) + w1), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, sh_y + 4), (cx + int(32 * s), sh_y - int(14 * s) - w1), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, hip_y), (cx - int(15 * s), hip_y + int(34 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, hip_y), (cx + int(15 * s), hip_y + int(34 * s)), col, thick, cv2.LINE_AA)
    elif pose == "cash":
        wave = int(8 * math.sin(global_t * 5.0) * s)
        cv2.line(frame, (cx, sh_y + 4), (cx - int(26 * s), sh_y - int(18 * s) + wave), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, sh_y + 4), (cx + int(26 * s), sh_y - int(18 * s) - wave), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, hip_y), (cx - int(14 * s), hip_y + int(34 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, hip_y), (cx + int(14 * s), hip_y + int(34 * s)), col, thick, cv2.LINE_AA)
    elif pose == "run":
        sw = int(14 * math.sin(global_t * 9.0) * s)
        cv2.line(frame, (cx, sh_y + 4), (cx + int(24 * s), sh_y + sw), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, sh_y + 4), (cx - int(22 * s), sh_y - sw), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx - lean, hip_y), (cx - lean + int(18 * s) + sw, hip_y + int(32 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx - lean, hip_y), (cx - lean - int(18 * s) - sw, hip_y + int(32 * s)), col, thick, cv2.LINE_AA)
    else:  # coding / idle
        cv2.line(frame, (cx, sh_y + 4), (cx + int(26 * s), sh_y + int(12 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx, sh_y + 4), (cx + int(20 * s), sh_y + int(18 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx - lean, hip_y), (cx + int(14 * s), hip_y + int(32 * s)), col, thick, cv2.LINE_AA)
        cv2.line(frame, (cx - lean, hip_y), (cx - int(14 * s), hip_y + int(32 * s)), col, thick, cv2.LINE_AA)


def draw_comic_vignette_box(
    frame: np.ndarray,
    hx: int,
    hy: int,
    bw: int,
    bh: int,
    global_t: float,
    visual: str,
    active_slot: int,
) -> None:
    """Draw left comic stickman vignette panel for Cold Open, Title Card, and Outro."""
    px0, py0 = hx + 20, hy + 22
    px1, py1 = hx + bw - 20, hy + bh - 122

    cv2.rectangle(frame, (px0, py0), (px1, py1), (253, 250, 242), -1)
    cv2.rectangle(frame, (px0, py0), (px1, py1), INK_CHARCOAL, 2, cv2.LINE_AA)

    cx = (px0 + px1) // 2
    cy = (py0 + py1) // 2 + 12

    if visual == "cm_cold_open" and active_slot == 0:
        # Crying stickman in front of laptop + "BLOCKED ON TELEGRAM!" bubble
        cv2.rectangle(frame, (px0 + 18, py0 + 18), (px1 - 18, py0 + 68), INK_CRIMSON, -1)
        cv2.putText(frame, "NO CONTRACT!", (px0 + 44, py0 + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)
        draw_stickman(frame, cx, cy, scale=1.15, pose="crying", col=INK_CHARCOAL, accent=INK_CRIMSON, global_t=global_t)
        cv2.rectangle(frame, (px0 + 22, py1 - 66), (px1 - 22, py1 - 18), (254, 226, 226), -1)
        cv2.rectangle(frame, (px0 + 22, py1 - 66), (px1 - 22, py1 - 18), INK_CRIMSON, 2, cv2.LINE_AA)
        cv2.putText(frame, "CLIENT BLOCKED!", (px0 + 36, py1 - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.50, INK_CRIMSON, 2, cv2.LINE_AA)
    elif visual == "cm_outro_next20":
        # Confident dev holding $5,000 + next EP 20 trophy
        cv2.rectangle(frame, (px0 + 18, py0 + 18), (px1 - 18, py0 + 68), INK_TEAL, -1)
        cv2.putText(frame, "$5,000 PROTECTED", (px0 + 28, py0 + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 2, cv2.LINE_AA)
        draw_stickman(frame, cx, cy, scale=1.15, pose="cash", col=INK_CHARCOAL, accent=INK_TEAL, global_t=global_t)
        cv2.rectangle(frame, (px0 + 22, py1 - 66), (px1 - 22, py1 - 18), (204, 251, 241), -1)
        cv2.rectangle(frame, (px0 + 22, py1 - 66), (px1 - 22, py1 - 18), INK_TEAL, 2, cv2.LINE_AA)
        cv2.putText(frame, "NEXT: EP 20 FINALE", (px0 + 28, py1 - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.48, INK_TEAL, 2, cv2.LINE_AA)
    else:
        # Senior vs Junior comic standoff + $500 vs $5,000 bubble
        cv2.rectangle(frame, (px0 + 18, py0 + 18), (px1 - 18, py0 + 68), INK_GOLD, -1)
        cv2.putText(frame, "$500 VS $5,000", (px0 + 36, py0 + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 2, cv2.LINE_AA)
        draw_stickman(frame, cx - 50, cy + 16, scale=0.95, pose="crying", col=INK_CHARCOAL, accent=INK_CRIMSON, global_t=global_t)
        draw_stickman(frame, cx + 52, cy + 16, scale=0.95, pose="cash", col=INK_TEAL, accent=INK_TEAL, global_t=global_t)
        cv2.putText(frame, "$500", (cx - 76, py1 - 24), cv2.FONT_HERSHEY_SIMPLEX, 0.52, INK_CRIMSON, 2, cv2.LINE_AA)
        cv2.putText(frame, "$5,000", (cx + 20, py1 - 24), cv2.FONT_HERSHEY_SIMPLEX, 0.52, INK_TEAL, 2, cv2.LINE_AA)


def _km_lbl(text: str, fs: int, max_w: int, hex_col: str, cache_dir: Path, align: str = "left") -> np.ndarray:
    im = render_khmer_png(text, fs, max_w, hex_col, cache_dir, align, 0, "Battambang-Black")
    return np.array(im, dtype=np.uint8)


def draw_comic_subscene(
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
    """Render synchronized Re-Motion Hand-Inked True-Story Comic panel in split stage."""
    reveal = ease_out_cubic(slot_t / 0.30)
    accents = {
        ("cm_job_vs_freelance", 0): INK_COBALT,
        ("cm_job_vs_freelance", 1): INK_CRIMSON,
        ("cm_job_vs_freelance", 2): INK_TEAL,
        ("cm_pricing_500_vs_5k", 0): INK_CRIMSON,
        ("cm_pricing_500_vs_5k", 1): INK_TEAL,
        ("cm_pricing_500_vs_5k", 2): INK_GOLD,
        ("cm_scam_red_flags", 0): INK_CRIMSON,
        ("cm_scam_red_flags", 1): INK_GOLD,
        ("cm_scam_red_flags", 2): INK_CRIMSON,
        ("cm_contract_shield", 0): INK_TEAL,
        ("cm_contract_shield", 1): INK_COBALT,
        ("cm_contract_shield", 2): INK_CRIMSON,
        ("cm_maintenance_retainer", 0): INK_GOLD,
        ("cm_maintenance_retainer", 1): INK_TEAL,
        ("cm_maintenance_retainer", 2): INK_COBALT,
        ("cm_get_high_ticket", 0): INK_TEAL,
        ("cm_get_high_ticket", 1): INK_COBALT,
        ("cm_get_high_ticket", 2): INK_GOLD,
    }
    acc = accents.get((visual, slot), INK_CRIMSON)
    apply_comic_shadow_roi(frame, sx + 8, sy + 8, sw - 16, sh - 16, 16, acc, strength=0.45 * reveal, blur_r=20)

    # Corner-only thick ink brackets on warm comic ivory panel (NO full outline border!)
    shell = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shell)
    ds.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=12, fill=CARD_IVORY + (252,), outline=None)
    br = 34
    c_b = acc + (255,)
    ds.line([(4, br + 4), (4, 4), (br + 4, 4)], fill=c_b, width=5)
    ds.line([(sw - br - 5, 4), (sw - 5, 4), (sw - 5, br + 4)], fill=c_b, width=5)
    ds.line([(4, sh - br - 5), (4, sh - 5), (br + 4, sh - 5)], fill=c_b, width=5)
    ds.line([(sw - br - 5, sh - 5), (sw - 5, sh - 5), (sw - 5, sh - br - 5)], fill=c_b, width=5)
    paste_rgba_np(frame, np.array(shell, dtype=np.uint8), sx, sy, opacity=1.0)

    # Top comic strip header bar
    hx0, hy0, hx1, hy1 = sx + 22, sy + 20, sx + sw - 22, sy + 64
    cv2.rectangle(frame, (hx0, hy0), (hx1, hy1), acc, -1)
    headers = {
        ("cm_job_vs_freelance", 0): "COMIC SCENE: STEADY TECH JOB LADDER",
        ("cm_job_vs_freelance", 1): "COMIC SCENE: FREELANCE 5-HAT JUGGLE",
        ("cm_job_vs_freelance", 2): "SMART BRIDGE: 2-3 YR JOB + 6M RUNWAY",
        ("cm_pricing_500_vs_5k", 0): "PRICING MATH: 200 HRS / $500 = $2.50/HR!",
        ("cm_pricing_500_vs_5k", 1): "$5,000 ITEMIZED SCOPE BREAKDOWN",
        ("cm_pricing_500_vs_5k", 2): "VALUE PRICING: SELL ROI NOT LINES OF CODE",
        ("cm_scam_red_flags", 0): "RED FLAG #1: CLONE GRAB FOR $300 / 2 WKS",
        ("cm_scam_red_flags", 1): "RED FLAG #2: $0 DEPOSIT & 10% IDEA EQUITY",
        ("cm_scam_red_flags", 2): "RED FLAG #3: TELEGRAM SCOPE CREEP TRAP",
        ("cm_contract_shield", 0): "PAYMENT SHIELD: 40% -> 30% -> 30% VAULT",
        ("cm_contract_shield", 1): "1-PAGE SOW + PAID CHANGE ORDER STAMP",
        ("cm_contract_shield", 2): "GOLDEN RULE: HOLD GIT CODE UNTIL 100%",
        ("cm_maintenance_retainer", 0): "30-DAY BUG WARRANTY VS NEW FEATURES",
        ("cm_maintenance_retainer", 1): "RECURRING $300-$500/MO RETAINER STACK",
        ("cm_maintenance_retainer", 2): "CLEAN HANDOVER KIT = 10X REFERRALS",
        ("cm_get_high_ticket", 0): "PICK A NICHE: CASE STUDY SHOWCASE",
        ("cm_get_high_ticket", 1): "B2B + GLOBAL REMOTE ($3,000 - $10,000)",
        ("cm_get_high_ticket", 2): "20-MIN DISCOVERY CALL BEFORE QUOTING",
    }
    cv2.putText(frame, headers.get((visual, slot), "COMIC STAGE"), (hx0 + 16, hy0 + 29), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 2, cv2.LINE_AA)

    cx0, cy0 = sx + 22, sy + 82
    cw, ch = sw - 44, sh - 104
    cx1, cy1 = cx0 + cw, cy0 + ch

    # Sketchbook inner comic panel frame
    cv2.rectangle(frame, (cx0, cy0), (cx1, cy1), (255, 252, 245), -1)
    cv2.rectangle(frame, (cx0, cy0), (cx1, cy1), INK_CHARCOAL, 2, cv2.LINE_AA)

    # ───────────────── SCENE 03: JOB VS FREELANCE ─────────────────
    if visual == "cm_job_vs_freelance":
        if slot == 0:
            # Tech Job Career Steps + Monthly Paycheck + Senior Mentor
            for st_i, lbl in enumerate(["JR $400", "MID $900", "SR $2K+"]):
                bx = cx0 + 48 + st_i * 175
                by = cy1 - 150 - st_i * 68
                cv2.rectangle(frame, (bx, by), (bx + 150, cy1 - 92), (219, 234, 254), -1)
                cv2.rectangle(frame, (bx, by), (bx + 150, cy1 - 92), INK_COBALT, 2, cv2.LINE_AA)
                cv2.putText(frame, lbl, (bx + 26, by + 34), cv2.FONT_HERSHEY_SIMPLEX, 0.56, INK_COBALT, 2, cv2.LINE_AA)
            draw_stickman(frame, cx0 + 122, cy1 - 210, scale=0.95, pose="cash", col=INK_CHARCOAL, accent=INK_COBALT, global_t=global_t)
            draw_stickman(frame, cx1 - 125, cy1 - 350, scale=0.95, pose="idle", col=INK_COBALT, accent=INK_TEAL, global_t=global_t)
            cv2.rectangle(frame, (cx0 + 24, cy0 + 22), (cx0 + 360, cy0 + 74), (219, 234, 254), -1)
            cv2.putText(frame, "MONTHLY SALARY + MENTOR!", (cx0 + 40, cy0 + 55), cv2.FONT_HERSHEY_SIMPLEX, 0.54, INK_COBALT, 2, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_COBALT, -1)
            cv2.putText(frame, "STABLE PAY + REAL PRODUCTION SCALE!", (cx0 + 48, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

        elif slot == 1:
            # Freelancer juggling 5 hats orbiting head
            draw_stickman(frame, (cx0 + cx1) // 2, cy1 - 190, scale=1.25, pose="juggling", col=INK_CHARCOAL, accent=INK_CRIMSON, global_t=global_t)
            hats = ["SALES", "UI/UX", "CODE", "QA TEST", "COLLECT $$"]
            for i, h_txt in enumerate(hats):
                ang = global_t * 1.4 + i * (2 * math.pi / 5)
                hx_p = int((cx0 + cx1) // 2 + 190 * math.cos(ang))
                hy_p = int((cy0 + 185) + 95 * math.sin(ang))
                col_h = INK_CRIMSON if h_txt == "COLLECT $$" else INK_GOLD
                cv2.rectangle(frame, (hx_p - 60, hy_p - 22), (hx_p + 60, hy_p + 22), col_h, -1)
                cv2.putText(frame, h_txt, (hx_p - 46, hy_p + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_CRIMSON, -1)
            cv2.putText(frame, "1 PERSON = 5 ROLES  |  NO CLIENTS = $0", (cx0 + 44, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

        else:
            # Bridge from Tech Job -> 6 Month Savings -> Full-Time Freelance
            cv2.rectangle(frame, (cx0 + 24, cy0 + 80), (cx0 + 190, cy1 - 104), (219, 234, 254), -1)
            cv2.rectangle(frame, (cx0 + 24, cy0 + 80), (cx0 + 190, cy1 - 104), INK_COBALT, 2)
            cv2.putText(frame, "TECH JOB", (cx0 + 50, cy0 + 116), cv2.FONT_HERSHEY_SIMPLEX, 0.54, INK_COBALT, 2)
            cv2.putText(frame, "2-3 YEARS", (cx0 + 50, cy0 + 146), cv2.FONT_HERSHEY_SIMPLEX, 0.48, INK_CHARCOAL, 1)

            cv2.rectangle(frame, (cx1 - 196, cy0 + 80), (cx1 - 24, cy1 - 104), (204, 251, 241), -1)
            cv2.rectangle(frame, (cx1 - 196, cy0 + 80), (cx1 - 24, cy1 - 104), INK_TEAL, 2)
            cv2.putText(frame, "FREELANCE", (cx1 - 172, cy0 + 116), cv2.FONT_HERSHEY_SIMPLEX, 0.54, INK_TEAL, 2)
            cv2.putText(frame, "PRO AGENCY", (cx1 - 172, cy0 + 146), cv2.FONT_HERSHEY_SIMPLEX, 0.46, INK_CHARCOAL, 1)

            # Bridge arch & walking stickman
            cv2.line(frame, (cx0 + 190, cy0 + 220), (cx1 - 196, cy0 + 220), INK_GOLD, 12, cv2.LINE_AA)
            cv2.putText(frame, "6M SAVINGS + WEEKEND CLIENTS", (cx0 + 150, cy0 + 258), cv2.FONT_HERSHEY_SIMPLEX, 0.44, INK_GOLD, 2, cv2.LINE_AA)
            walk_x = int(cx0 + 195 + ease_out_cubic(slot_progress) * (cw - 410))
            draw_stickman(frame, walk_x, cy0 + 154, scale=0.82, pose="run", col=INK_CHARCOAL, accent=INK_TEAL, global_t=global_t)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_TEAL, -1)
            cv2.putText(frame, "BUILD RUNWAY FIRST -> ZERO PANIC!", (cx0 + 58, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

    # ───────────────── SCENE 04: $500 VS $5,000 PRICING ─────────────────
    elif visual == "cm_pricing_500_vs_5k":
        if slot == 0:
            # Tired stickman at 2 AM + Giant red math "$500 / 200h = $2.50/hr!"
            draw_stickman(frame, cx0 + 120, cy1 - 190, scale=1.15, pose="crying", col=INK_CHARCOAL, accent=INK_CRIMSON, global_t=global_t)
            cv2.rectangle(frame, (cx0 + 230, cy0 + 36), (cx1 - 24, cy0 + 196), (254, 226, 226), -1)
            cv2.rectangle(frame, (cx0 + 230, cy0 + 36), (cx1 - 24, cy0 + 196), INK_CRIMSON, 3, cv2.LINE_AA)
            cv2.putText(frame, "$500 / 200 HOURS", (cx0 + 254, cy0 + 90), cv2.FONT_HERSHEY_SIMPLEX, 0.72, INK_CHARCOAL, 2, cv2.LINE_AA)
            cv2.putText(frame, "= $2.50 / HR !!", (cx0 + 254, cy0 + 158), cv2.FONT_HERSHEY_SIMPLEX, 0.96, INK_CRIMSON, 3, cv2.LINE_AA)

            # Tuktuk driver earns more stamp (generous height for 2-line Khmer label)
            cv2.rectangle(frame, (cx0 + 230, cy0 + 220), (cx1 - 24, cy0 + 356), (254, 243, 199), -1)
            cv2.rectangle(frame, (cx0 + 230, cy0 + 220), (cx1 - 24, cy0 + 356), INK_GOLD, 2, cv2.LINE_AA)
            k_lbl = _km_lbl("ថោកជាងអ្នករត់កង់បី + អស់កម្លាំង Burnout!", 21, 320, INK_CRIMSON_HEX, cache_dir)
            paste_rgba_np(frame, k_lbl, cx0 + 246, cy0 + 244)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_CRIMSON, -1)
            cv2.putText(frame, "STOP UNDERPRICING COMPLEX APPS AT $500!", (cx0 + 42, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 255, 255), 2, cv2.LINE_AA)

        elif slot == 1:
            # Animated $5,000 itemized scope invoice stacking line by line
            items_inv = [
                ("1. UI/UX Figma Prototype", "$1,000", INK_COBALT),
                ("2. Flutter / Native Mobile App", "$2,000", INK_TEAL),
                ("3. Backend API + KHQR Payment", "$1,500", INK_GOLD),
                ("4. QA Testing + Store Publish", "$500", INK_TEAL),
            ]
            for i, (nm, pr, pcol) in enumerate(items_inv):
                if slot_progress < i * 0.14:
                    continue
                ry = cy0 + 24 + i * 88
                cv2.rectangle(frame, (cx0 + 24, ry), (cx1 - 24, ry + 70), (245, 247, 250), -1)
                cv2.rectangle(frame, (cx0 + 24, ry), (cx1 - 24, ry + 70), pcol, 2, cv2.LINE_AA)
                cv2.putText(frame, nm, (cx0 + 42, ry + 43), cv2.FONT_HERSHEY_SIMPLEX, 0.54, INK_CHARCOAL, 2, cv2.LINE_AA)
                cv2.putText(frame, pr, (cx1 - 134, ry + 45), cv2.FONT_HERSHEY_SIMPLEX, 0.68, pcol, 2, cv2.LINE_AA)

            cv2.rectangle(frame, (cx0 + 20, cy1 - 92), (cx1 - 20, cy1 - 20), INK_TEAL, -1)
            cv2.putText(frame, "TOTAL PRODUCTION QUOTE: $5,000", (cx0 + 44, cy1 - 45), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (255, 255, 255), 2, cv2.LINE_AA)

        else:
            # ROI Scale: $5,000 App Cost -> $25,000+ Client Profit!
            cv2.rectangle(frame, (cx0 + 28, cy0 + 70), (cx0 + 260, cy0 + 240), (254, 243, 199), -1)
            cv2.rectangle(frame, (cx0 + 28, cy0 + 70), (cx0 + 260, cy0 + 240), INK_GOLD, 3)
            cv2.putText(frame, "APP COST", (cx0 + 76, cy0 + 124), cv2.FONT_HERSHEY_SIMPLEX, 0.56, INK_CHARCOAL, 2)
            cv2.putText(frame, "$5,000", (cx0 + 68, cy0 + 190), cv2.FONT_HERSHEY_SIMPLEX, 0.96, INK_GOLD, 3)

            cv2.line(frame, (cx0 + 272, cy0 + 155), (cx1 - 278, cy0 + 155), INK_TEAL, 6, cv2.LINE_AA)
            cv2.putText(frame, "ROI", (cx0 + cw // 2 - 22, cy0 + 138), cv2.FONT_HERSHEY_SIMPLEX, 0.58, INK_TEAL, 2)

            cv2.rectangle(frame, (cx1 - 266, cy0 + 50), (cx1 - 28, cy0 + 260), (204, 251, 241), -1)
            cv2.rectangle(frame, (cx1 - 266, cy0 + 50), (cx1 - 266 + 238, cy0 + 260), INK_TEAL, 3)
            cv2.putText(frame, "CLIENT PROFIT", (cx1 - 242, cy0 + 114), cv2.FONT_HERSHEY_SIMPLEX, 0.52, INK_CHARCOAL, 2)
            cv2.putText(frame, "$25,000+", (cx1 - 246, cy0 + 190), cv2.FONT_HERSHEY_SIMPLEX, 0.92, INK_TEAL, 3)

            draw_stickman(frame, cx0 + cw // 2, cy1 - 150, scale=0.95, pose="cash", col=INK_CHARCOAL, accent=INK_TEAL, global_t=global_t)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_GOLD, -1)
            cv2.putText(frame, "CLIENTS BUY REVENUE & TIME SAVED!", (cx0 + 56, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

    # ───────────────── SCENE 05: SCAM RED FLAGS ─────────────────
    elif visual == "cm_scam_red_flags":
        if slot == 0:
            # Red Flag 1: Client pointing angrily demanding Grab Clone for $300 in 2 weeks
            draw_stickman(frame, cx0 + 124, cy1 - 190, scale=1.1, pose="angry", col=INK_CRIMSON, accent=INK_CRIMSON, global_t=global_t)
            draw_stickman(frame, cx1 - 124, cy1 - 190, scale=1.05, pose="run", col=INK_CHARCOAL, accent=INK_TEAL, global_t=global_t)
            cv2.rectangle(frame, (cx0 + 186, cy0 + 32), (cx1 - 28, cy0 + 172), (254, 226, 226), -1)
            cv2.rectangle(frame, (cx0 + 186, cy0 + 32), (cx1 - 28, cy0 + 172), INK_CRIMSON, 3)
            cv2.putText(frame, '"CLONE GRAB APP 100%"', (cx0 + 208, cy0 + 82), cv2.FONT_HERSHEY_SIMPLEX, 0.62, INK_CHARCOAL, 2)
            cv2.putText(frame, "BUDGET: $300  |  DEADLINE: 2 WKS", (cx0 + 208, cy0 + 134), cv2.FONT_HERSHEY_SIMPLEX, 0.54, INK_CRIMSON, 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_CRIMSON, -1)
            cv2.putText(frame, "RED FLAG #1: WALK AWAY IMMEDIATELY!", (cx0 + 56, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

        elif slot == 1:
            # Red Flag 2: 0% Deposit / 10% Equity math = 10% of $0 = $0
            cv2.rectangle(frame, (cx0 + 36, cy0 + 34), (cx1 - 36, cy0 + 200), (254, 243, 199), -1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 34), (cx1 - 36, cy0 + 200), INK_GOLD, 3)
            cv2.putText(frame, "OFFER: $0 DEPOSIT + 10% EQUITY", (cx0 + 70, cy0 + 90), cv2.FONT_HERSHEY_SIMPLEX, 0.64, INK_CHARCOAL, 2)
            cv2.putText(frame, "MATH: 10% x $0 REVENUE = $0!", (cx0 + 72, cy0 + 154), cv2.FONT_HERSHEY_SIMPLEX, 0.66, INK_CRIMSON, 2)
            draw_stickman(frame, cx0 + cw // 2, cy1 - 154, scale=1.05, pose="angry", col=INK_CHARCOAL, accent=INK_CRIMSON, global_t=global_t)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_GOLD, -1)
            cv2.putText(frame, "NO DEPOSIT = DO NOT TOUCH KEYBOARD!", (cx0 + 56, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

        else:
            # Red Flag 3: Falling Scope Creep blocks piling on tired coder
            draw_stickman(frame, cx0 + 132, cy1 - 180, scale=1.05, pose="crying", col=INK_CHARCOAL, accent=INK_CRIMSON, global_t=global_t)
            creeps = ["+ Add Dark Mode Free", "+ Add Admin Web App", "+ Add Live GPS Map", "+ Add 5 Bank APIs"]
            for i, ctxt in enumerate(creeps):
                drop = int(min(1.0, max(0.2, slot_progress * 1.5 - i * 0.12)) * 28)
                ry = cy0 + 18 + i * 74 + drop
                cv2.rectangle(frame, (cx0 + 240, ry), (cx1 - 28, ry + 56), (254, 226, 226), -1)
                cv2.rectangle(frame, (cx0 + 240, ry), (cx1 - 28, ry + 56), INK_CRIMSON, 2)
                cv2.putText(frame, ctxt, (cx0 + 258, ry + 36), cv2.FONT_HERSHEY_SIMPLEX, 0.52, INK_CRIMSON, 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_CRIMSON, -1)
            cv2.putText(frame, "SCOPE CREEP = 3X UNPAID EXTRA WORK!", (cx0 + 52, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

    # ───────────────── SCENE 06: CONTRACT & PAYMENT SHIELD ─────────────────
    elif visual == "cm_contract_shield":
        if slot == 0:
            # 40% / 30% / 30% Animated Milestone Vault Bars
            stages = [
                ("40% DEPOSIT", "Before First Code Line", 0.40, INK_TEAL),
                ("30% BETA DEMO", "APK / TestFlight Review", 0.30, INK_COBALT),
                ("30% FINAL PAY", "Before Source Code Push", 0.30, INK_GOLD),
            ]
            for i, (t1, t2, frac, scol) in enumerate(stages):
                ry = cy0 + 26 + i * 116
                cv2.rectangle(frame, (cx0 + 24, ry), (cx1 - 24, ry + 92), (242, 246, 250), -1)
                cv2.rectangle(frame, (cx0 + 24, ry), (cx1 - 24, ry + 92), scol, 2)
                fill_w = int((cw - 60) * min(1.0, max(0.35, slot_progress * 1.4 - i * 0.15)))
                cv2.rectangle(frame, (cx0 + 30, ry + 64), (cx0 + 30 + fill_w, ry + 82), scol, -1)
                cv2.putText(frame, f"{t1}  —  {t2}", (cx0 + 40, ry + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.56, INK_CHARCOAL, 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_TEAL, -1)
            cv2.putText(frame, "SAFE 40 / 30 / 30 MILESTONE SPLIT", (cx0 + 62, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (255, 255, 255), 2, cv2.LINE_AA)

        elif slot == 1:
            # 1-Page SOW Sketch Document + Change Order Stamp
            cv2.rectangle(frame, (cx0 + 64, cy0 + 24), (cx1 - 64, cy1 - 92), (255, 253, 247), -1)
            cv2.rectangle(frame, (cx0 + 64, cy0 + 24), (cx1 - 64, cy1 - 92), INK_COBALT, 3)
            cv2.putText(frame, "1-PAGE SOW CONTRACT", (cx0 + 136, cy0 + 68), cv2.FONT_HERSHEY_SIMPLEX, 0.68, INK_COBALT, 2)
            for li, ltxt in enumerate([
                "[v] Screen List: 14 Screens Defined",
                "[v] Revisions: Max 2 UI Rounds",
                "[v] Timeline: 6 Weeks / Weekly Demo",
                "[!] Extra Feature = Change Order +$$",
            ]):
                ly = cy0 + 124 + li * 48
                col_l = INK_CRIMSON if li == 3 else INK_CHARCOAL
                cv2.putText(frame, ltxt, (cx0 + 92, ly), cv2.FONT_HERSHEY_SIMPLEX, 0.50, col_l, 2 if li == 3 else 1)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_COBALT, -1)
            cv2.putText(frame, "NO GUESSWORK — CLEAR BOUNDARIES!", (cx0 + 64, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

        else:
            # Git Repo Padlock -> Locked on Demo -> Unlocked on 100% Pay
            paid = slot_progress > 0.55
            cv2.rectangle(frame, (cx0 + 36, cy0 + 30), (cx1 - 36, cy0 + 170), (204, 251, 241), -1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 30), (cx1 - 36, cy0 + 170), INK_TEAL, 2)
            cv2.putText(frame, "DEMO PHASE: APK / TESTFLIGHT ONLY", (cx0 + 62, cy0 + 88), cv2.FONT_HERSHEY_SIMPLEX, 0.56, INK_TEAL, 2)
            cv2.putText(frame, "Git Repo Stays Private on Dev Server", (cx0 + 62, cy0 + 132), cv2.FONT_HERSHEY_SIMPLEX, 0.48, INK_CHARCOAL, 1)

            bcol = INK_TEAL if paid else INK_CRIMSON
            cv2.rectangle(frame, (cx0 + 36, cy0 + 196), (cx1 - 36, cy1 - 92), (254, 226, 226) if not paid else (204, 251, 241), -1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 196), (cx1 - 36, cy1 - 92), bcol, 3)
            st_msg = "FINAL 30% CLEARED -> PUSH SOURCE CODE!" if paid else "AWAITING FINAL 30% -> GIT LOCKED"
            cv2.putText(frame, st_msg, (cx0 + 58, cy0 + 278), cv2.FONT_HERSHEY_SIMPLEX, 0.54, bcol, 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_CRIMSON, -1)
            cv2.putText(frame, "PROTECT YOURSELF — 100% PAID FIRST!", (cx0 + 54, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

    # ───────────────── SCENE 07: WARRANTY & RETAINER ─────────────────
    elif visual == "cm_maintenance_retainer":
        if slot == 0:
            # 30-Day Bug Fix Free vs Paid V2 Features
            mid_y = (cy0 + cy1) // 2
            cv2.rectangle(frame, (cx0 + 24, cy0 + 22), (cx1 - 24, mid_y - 16), (254, 243, 199), -1)
            cv2.rectangle(frame, (cx0 + 24, cy0 + 22), (cx1 - 24, mid_y - 16), INK_GOLD, 3)
            cv2.putText(frame, "30-DAY BUG WARRANTY (INCLUDED)", (cx0 + 48, cy0 + 76), cv2.FONT_HERSHEY_SIMPLEX, 0.58, INK_GOLD, 2)
            cv2.putText(frame, "Crash / Typo in Signed SOW = FIXED FREE", (cx0 + 48, cy0 + 132), cv2.FONT_HERSHEY_SIMPLEX, 0.50, INK_CHARCOAL, 1)

            cv2.rectangle(frame, (cx0 + 24, mid_y + 16), (cx1 - 24, cy1 - 24), (254, 226, 226), -1)
            cv2.rectangle(frame, (cx0 + 24, mid_y + 16), (cx1 - 24, cy1 - 24), INK_CRIMSON, 3)
            cv2.putText(frame, "NEW FEATURES / REDESIGN (PAID ADD-ON)", (cx0 + 42, mid_y + 72), cv2.FONT_HERSHEY_SIMPLEX, 0.54, INK_CRIMSON, 2)
            cv2.putText(frame, "New Screens or API Changes = New Quote +$$", (cx0 + 42, mid_y + 128), cv2.FONT_HERSHEY_SIMPLEX, 0.50, INK_CHARCOAL, 1)

        elif slot == 1:
            # Recurring $300-$500/mo Stacking Bar Chart -> 10 Clients = $3,000+/mo!
            cv2.putText(frame, "MONTHLY RETAINER STACK ($300-$500/MO)", (cx0 + 36, cy0 + 48), cv2.FONT_HERSHEY_SIMPLEX, 0.56, INK_TEAL, 2)
            bars = [("2 CL", 68, "$600"), ("4 CL", 126, "$1.2K"), ("6 CL", 184, "$1.8K"), ("8 CL", 240, "$2.4K"), ("10 CL", 296, "$3K+")]
            base_y = cy1 - 110
            bw_b = 76
            gap_b = (cw - 80 - len(bars) * bw_b) // (len(bars) - 1)
            for i, (lbl, bh_v, amt) in enumerate(bars):
                bx = cx0 + 40 + i * (bw_b + gap_b)
                grow = ease_out_cubic(max(0.3, min(1.0, slot_progress * 2.1 - i * 0.12)))
                top = int(base_y - bh_v * grow)
                cv2.rectangle(frame, (bx, top), (bx + bw_b, base_y), INK_TEAL if i < 4 else INK_GOLD, -1)
                cv2.putText(frame, amt, (bx + 6, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.44, INK_CHARCOAL, 2)
                cv2.putText(frame, lbl, (bx + 10, base_y + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.44, INK_CHARCOAL, 1)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_TEAL, -1)
            cv2.putText(frame, "PREDICTABLE RECURRING INCOME EVERY MONTH!", (cx0 + 34, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 255, 255), 2, cv2.LINE_AA)

        else:
            # Clean Handover Kit
            handover = [
                "1. Clean README & Architecture Docs",
                "2. Transfer Firebase / Play / Apple Keys",
                "3. 10-Min Walkthrough Tutorial Video",
            ]
            for i, htxt in enumerate(handover):
                ry = cy0 + 34 + i * 116
                cv2.rectangle(frame, (cx0 + 28, ry), (cx1 - 28, ry + 86), (219, 234, 254), -1)
                cv2.rectangle(frame, (cx0 + 28, ry), (cx1 - 28, ry + 86), INK_COBALT, 2)
                cv2.putText(frame, "[v] " + htxt, (cx0 + 48, ry + 52), cv2.FONT_HERSHEY_SIMPLEX, 0.52, INK_CHARCOAL, 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_COBALT, -1)
            cv2.putText(frame, "HAPPY CLIENT = BIGGER REFERRALS!", (cx0 + 70, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

    # ───────────────── SCENE 08: UPGRADE TO $3K-$5K+ CLIENTS ─────────────────
    elif visual == "cm_get_high_ticket":
        if slot == 0:
            # 3 Profitable Local Niche Case Studies
            niches = [
                ("F&B / CAFE", "Loyalty + KHQR Order", INK_GOLD),
                ("CLINIC / SPA", "Booking + Patient CRM", INK_TEAL),
                ("DELIVERY / POS", "Live Driver + Inventory", INK_COBALT),
            ]
            for i, (nt, ns, ncol) in enumerate(niches):
                ry = cy0 + 28 + i * 118
                cv2.rectangle(frame, (cx0 + 28, ry), (cx1 - 28, ry + 92), (248, 250, 252), -1)
                cv2.rectangle(frame, (cx0 + 28, ry), (cx1 - 28, ry + 92), ncol, 3)
                cv2.putText(frame, nt, (cx0 + 46, ry + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.58, ncol, 2)
                cv2.putText(frame, ns, (cx0 + 46, ry + 74), cv2.FONT_HERSHEY_SIMPLEX, 0.48, INK_CHARCOAL, 1)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_TEAL, -1)
            cv2.putText(frame, "NICHE EXPERT COMMANDS 3X HIGHER RATES!", (cx0 + 44, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 2, cv2.LINE_AA)

        elif slot == 1:
            # Global + B2B Remote Funnel -> $3,000 - $10,000
            cv2.rectangle(frame, (cx0 + 36, cy0 + 28), (cx1 - 36, cy0 + 130), (219, 234, 254), -1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 28), (cx1 - 36, cy0 + 130), INK_COBALT, 2)
            cv2.putText(frame, "LINKEDIN + GITHUB + ENGLISH DOCS", (cx0 + 58, cy0 + 88), cv2.FONT_HERSHEY_SIMPLEX, 0.56, INK_COBALT, 2)

            cv2.rectangle(frame, (cx0 + 36, cy0 + 156), (cx1 - 36, cy1 - 96), (204, 251, 241), -1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 156), (cx1 - 36, cy1 - 96), INK_TEAL, 3)
            cv2.putText(frame, "SG / AU / US / LOCAL B2B", (cx0 + 114, cy0 + 216), cv2.FONT_HERSHEY_SIMPLEX, 0.64, INK_CHARCOAL, 2)
            cv2.putText(frame, "$3,000 - $10,000 DEALS", (cx0 + 104, cy0 + 278), cv2.FONT_HERSHEY_SIMPLEX, 0.72, INK_TEAL, 3)
            draw_stickman(frame, cx1 - 88, cy1 - 140, scale=0.8, pose="cash", col=INK_CHARCOAL, accent=INK_TEAL, global_t=global_t)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_COBALT, -1)
            cv2.putText(frame, "GLOBAL CLIENTS PAY SENIOR RATES!", (cx0 + 70, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 255, 255), 2, cv2.LINE_AA)

        else:
            # 20-Min Discovery Call Flow
            steps = [
                ("1. LISTEN 20 MIN", "Business Problem & Target Revenue", INK_GOLD),
                ("2. DEFINE ROI", "Estimate Impact Before Writing Code", INK_COBALT),
                ("3. SEND PROPOSAL", "3 Options: $3K / $5K / $8K (Win 2x!)", INK_TEAL),
            ]
            for i, (s1, s2, scol) in enumerate(steps):
                ry = cy0 + 28 + i * 116
                cv2.rectangle(frame, (cx0 + 28, ry), (cx1 - 28, ry + 90), (252, 248, 238), -1)
                cv2.rectangle(frame, (cx0 + 28, ry), (cx1 - 28, ry + 90), scol, 3)
                cv2.putText(frame, s1, (cx0 + 48, ry + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.58, scol, 2)
                cv2.putText(frame, s2, (cx0 + 48, ry + 72), cv2.FONT_HERSHEY_SIMPLEX, 0.48, INK_CHARCOAL, 1)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 74), (cx1 - 20, cy1 - 20), INK_GOLD, -1)
            cv2.putText(frame, "DIAGNOSE FIRST -> CLOSE 2X BIGGER DEALS!", (cx0 + 38, cy1 - 39), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 2, cv2.LINE_AA)


class ComicCard:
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
        self.radius = 20
        self.accent_rgb: Tuple[int, int, int] = item.get("accent", INK_CRIMSON)
        self.accent_hex: str = item.get("accent_hex", INK_CRIMSON_HEX)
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
        title_im = render_khmer_png(title, title_fs, text_max_w, INK_DARK, cache_dir, "left", 0, "Battambang-Black")
        body_im = render_khmer_png(body, body_fs, text_max_w, INK_SUB, cache_dir, "left", 0, "Battambang-Bold") if body else None
        code_im = render_khmer_png(code, 20, max(200, text_max_w - 28), "#7C2D12", cache_dir, "left", 0, "Battambang-Bold") if code else None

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
            bg = CARD_SEPIA if is_done else CARD_IVORY
            bcol = self.accent_rgb if is_active else (INK_TEAL if (is_done and self.is_checklist) else (164, 148, 128))

            if is_active:
                # Corner-only ink targeting L-brackets (NO full outline border)
                d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=bg + (252,), outline=None)
                br = 34
                c_b = self.accent_rgb + (255,)
                d.line([(x0 + 2, y0 + br), (x0 + 2, y0 + 2), (x0 + br, y0 + 2)], fill=c_b, width=5)
                d.line([(x1 - br, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + br)], fill=c_b, width=5)
                d.line([(x0 + 2, y1 - br), (x0 + 2, y1 - 2), (x0 + br, y1 - 2)], fill=c_b, width=5)
                d.line([(x1 - br, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y1 - br)], fill=c_b, width=5)
            else:
                d.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=bg + (248,), outline=bcol + (245,), width=2)

            mid_y = (y0 + y1) // 2
            if use_checkbox:
                bx0, by0 = x0 + 24, mid_y - 24
                bx1, by1 = bx0 + 48, by0 + 48
                self.checkbox_rect = (bx0, by0, bx1, by1)
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=CARD_IVORY + (255,), outline=bcol + (255,), width=4)
            elif tag_str:
                pw_t = 94 if wide_tag else 60
                ph_t = 48
                bx0, by0 = x0 + 18, mid_y - ph_t // 2
                bx1, by1 = bx0 + pw_t, by0 + ph_t
                pcol = self.accent_rgb if is_active else (INK_TEAL if (is_done and self.is_checklist) else (92, 82, 72))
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
                d.rounded_rectangle([cx_box0, cy_box0, cx_box1, cy_box1], radius=10, fill=(254, 243, 199, 255), outline=INK_GOLD + (230,), width=2)
                im.alpha_composite(code_im, (cx_box0 + 12, cy_box0 + 6))

            if is_done and is_checklist and completion_mode == "strikethrough":
                lines = _detect_text_strike_lines(title_im, text_x, title_y)
                if body_im is not None:
                    lines.extend(_detect_text_strike_lines(body_im, text_x, body_y))
                self.strike_lines = lines

            if stamp and is_active:
                st_im = render_khmer_png(stamp, 19, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
                sw_s = max(116, st_im.width + 26)
                sh_b = 34
                sx0, sy0 = x1 - sw_s - 20, y0 + 16
                d.rounded_rectangle([sx0, sy0, sx0 + sw_s, sy0 + sh_b], radius=8, fill=self.accent_rgb + (255,))
                im.alpha_composite(st_im, (sx0 + (sw_s - st_im.width) // 2, sy0 + (sh_b - st_im.height) // 2))

            return im

        active_im = render_variant(is_active=True, is_done=False)
        done_im = render_variant(is_active=False, is_done=True)
        self.sharp_active_rgba = np.array(active_im, dtype=np.uint8)
        self.sharp_done_rgba = np.array(done_im, dtype=np.uint8)

        # Upcoming frosted sepia card + crisp "LOCKED •••" comic stamp
        blurred = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(blurred)
        x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
        d_b.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=CARD_SEPIA + (248,), outline=(168, 152, 132, 235), width=2)
        inner = done_im.crop((pad + 12, pad + 12, w - pad - 12, h - pad - 12)).filter(ImageFilter.GaussianBlur(13.5))
        ia = inner.getchannel("A").point(lambda v: int(v * 0.36))
        inner.putalpha(ia)
        blurred.alpha_composite(inner, (pad + 12, pad + 12))

        d_top = ImageDraw.Draw(blurred)
        lock_im = render_khmer_png("LOCKED •••", 20, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
        pw, ph = max(138, lock_im.width + 32), 38
        px0 = x1 - pw - 22
        py0 = (y0 + y1 - ph) // 2
        d_top.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=INK_CHARCOAL + (245,), outline=INK_CRIMSON + (235,), width=2)
        blurred.alpha_composite(lock_im, (px0 + (pw - lock_im.width) // 2, py0 + (ph - lock_im.height) // 2))
        self.blurred_rgba = np.array(blurred, dtype=np.uint8)


def draw_completion_overlay(frame_rgb: np.ndarray, card: ComicCard, progress: float) -> None:
    p = ease_out_cubic(progress)
    if p <= 0.01:
        return
    if card.completion_mode == "strikethrough":
        for lx0, lx1, ly in card.strike_lines:
            ax0 = card.x + lx0 - 4
            ax1 = ax0 + int(round(((card.x + lx1 + 4) - ax0) * p))
            ay = card.y + ly
            if ax1 > ax0:
                cv2.line(frame_rgb, (ax0, ay), (ax1, ay), INK_CRIMSON, 5, cv2.LINE_AA)
    elif card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        bw, bh = bx1 - bx0, by1 - by0
        sc = ease_out_back(p)
        box_im = Image.new("RGBA", (bw + 12, bh + 12), (0, 0, 0, 0))
        ImageDraw.Draw(box_im).rounded_rectangle([6, 6, bw - 7 + 12, bh - 7 + 12], radius=12, fill=INK_TEAL + (255,), outline=(255, 255, 255, 240), width=3)
        arr = np.array(box_im, dtype=np.uint8)
        if p > 0.2:
            cp = min(1.0, (p - 0.2) / 0.8)
            p1, p2, p3 = (15, 30), (26, 41), (45, 20)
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


def draw_bottom_comic_strip(frame: np.ndarray, global_t: float) -> None:
    """Draw animated hand-inked comic freelance telemetry strip + 5 icons along y=1004..1056."""
    ry = 1030
    x_start, x_end = 260, 1660

    cv2.line(frame, (x_start, ry), (x_end, ry), (186, 170, 150), 2, cv2.LINE_AA)
    span = x_end - x_start
    for idx, (speed, col) in enumerate([(0.23, INK_TEAL), (0.30, INK_CRIMSON)]):
        prog = ((global_t * speed + idx * 0.48) % 1.0)
        if idx == 1:
            prog = 1.0 - prog
        px = int(x_start + prog * span)
        dir_sign = -1 if idx == 0 else 1
        for k in range(5):
            tx = max(x_start, min(x_end, px + dir_sign * k * 14))
            cv2.circle(frame, (tx, ry), max(2, 4 - k // 2), col, -1, cv2.LINE_AA)

    def backing(cx: int, w_box: int = 58, h_box: int = 44) -> None:
        cv2.rectangle(frame, (cx - w_box // 2, ry - h_box // 2), (cx + w_box // 2, ry + h_box // 2), (244, 236, 224), -1)

    # 1. Animated Stickman Wave (x=420)
    cx1 = 420
    backing(cx1, 56, 46)
    wv = int(5 * math.sin(global_t * 4.5))
    cv2.circle(frame, (cx1, ry - 11), 6, INK_CHARCOAL, 2, cv2.LINE_AA)
    cv2.line(frame, (cx1, ry - 5), (cx1, ry + 8), INK_CHARCOAL, 2, cv2.LINE_AA)
    cv2.line(frame, (cx1, ry - 1), (cx1 - 12, ry - 8 + wv), INK_CRIMSON, 2, cv2.LINE_AA)
    cv2.line(frame, (cx1, ry - 1), (cx1 + 12, ry - 8 - wv), INK_TEAL, 2, cv2.LINE_AA)
    cv2.line(frame, (cx1, ry + 8), (cx1 - 8, ry + 18), INK_CHARCOAL, 2, cv2.LINE_AA)
    cv2.line(frame, (cx1, ry + 8), (cx1 + 8, ry + 18), INK_CHARCOAL, 2, cv2.LINE_AA)

    # 2. Animated $ Coin Bounce (x=640)
    cx2 = 640
    backing(cx2, 58, 46)
    jb = int(3 * math.sin(global_t * 3.8))
    cv2.circle(frame, (cx2, ry + jb), 14, INK_GOLD, 2, cv2.LINE_AA)
    cv2.putText(frame, "$", (cx2 - 5, ry + 5 + jb), cv2.FONT_HERSHEY_SIMPLEX, 0.48, INK_GOLD, 2, cv2.LINE_AA)

    # 3. Center Animated 9-Bar Comic Ink Equalizer (x=960)
    cx3 = 960
    backing(cx3, 178, 44)
    n_bars = 9
    sp = 16
    x0_b = cx3 - ((n_bars - 1) * sp) // 2
    for bi in range(n_bars):
        wave = 0.5 + 0.5 * math.sin(global_t * 4.4 + bi * 0.72)
        bh_val = int(5 + wave * 12)
        bx = x0_b + bi * sp
        b_col = INK_GOLD if bi == 4 else (INK_TEAL if bi % 2 == 0 else INK_CRIMSON)
        cv2.line(frame, (bx, ry - bh_val), (bx, ry + bh_val), b_col, 5, cv2.LINE_AA)

    # 4. Animated SOW Contract Check (x=1280)
    cx4 = 1280
    backing(cx4, 58, 46)
    cv2.rectangle(frame, (cx4 - 14, ry - 15), (cx4 + 14, ry + 15), (255, 252, 245), -1)
    cv2.rectangle(frame, (cx4 - 14, ry - 15), (cx4 + 14, ry + 15), INK_COBALT, 2, cv2.LINE_AA)
    cv2.line(frame, (cx4 - 7, ry), (cx4 - 2, ry + 6), INK_TEAL, 3, cv2.LINE_AA)
    cv2.line(frame, (cx4 - 2, ry + 6), (cx4 + 8, ry - 6), INK_TEAL, 3, cv2.LINE_AA)

    # 5. Animated Anti-Scam Shield Pulse (x=1500)
    cx5 = 1500
    backing(cx5, 58, 46)
    pts = np.array([[cx5 - 12, ry - 13], [cx5 + 12, ry - 13], [cx5 + 12, ry + 2], [cx5, ry + 16], [cx5 - 12, ry + 2]], dtype=np.int32)
    cv2.fillPoly(frame, [pts], INK_TEAL, cv2.LINE_AA)
    cv2.circle(frame, (cx5, ry - 1), 4, (255, 255, 255), -1, cv2.LINE_AA)


class PrebuiltComicScene:
    def __init__(self, scene_spec: Dict[str, Any], cache_dir: Path) -> None:
        self.spec = scene_spec
        self.cache_dir = cache_dir
        self.visual = str(scene_spec["visual"])
        self.layout = str(scene_spec.get("layout", "rows"))
        self.stage_side = str(scene_spec.get("stage_side", "left"))
        self.is_checklist = bool(scene_spec.get("is_checklist", False))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.has_comic_box = bool(scene_spec.get("has_comic_box", False))
        self.logos: List[str] = list(scene_spec.get("logos", []))

        badge_text = str(scene_spec.get("badge", "COMIC STUDIO"))
        badge_im = render_khmer_png(badge_text, 22, 760, "#FFFFFF", cache_dir, "left", 0, "Battambang-Black")
        self.badge_rgba = np.array(badge_im, dtype=np.uint8)
        self.badge_h = max(44, self.badge_rgba.shape[0] + 14)

        hdr_fs = int(scene_spec.get("header_fs", 44))
        hdr_im = render_khmer_png(str(scene_spec["header"]), hdr_fs, SAFE_W - 140, INK_DARK, cache_dir, "left", 0, "Battambang-Black")
        self.header_rgba = np.array(hdr_im, dtype=np.uint8)

        self.badge_y = SAFE_Y0 + 8
        self.header_y = self.badge_y + self.badge_h + 12
        self.ul_y = self.header_y + self.header_rgba.shape[0] + 10

        sub_txt = str(scene_spec.get("subtitle", ""))
        self.sub_rgba: Optional[np.ndarray] = None
        if sub_txt:
            sub_im = render_khmer_png(sub_txt, 25, SAFE_W - 80, INK_CRIMSON_HEX, cache_dir, "left", 0, "Battambang-Bold")
            self.sub_rgba = np.array(sub_im, dtype=np.uint8)
            content_y0 = max(278, self.ul_y + 18 + self.sub_rgba.shape[0] + 20)
        else:
            content_y0 = max(254, self.ul_y + 24)
        content_y1 = SAFE_Y1 - 12

        items = list(scene_spec["items"])
        self.cards: List[ComicCard] = []
        self.comic_box: Optional[Tuple[int, int, int, int]] = None
        self.split_stage_rect: Optional[Tuple[int, int, int, int]] = None

        if self.has_comic_box:
            box_w = 290
            self.comic_box = (SAFE_X0, content_y0, SAFE_X0 + box_w, content_y1)
            right_x0 = SAFE_X0 + box_w + 38
            right_w = SAFE_X1 - right_x0
            n = len(items)
            gap = 26
            ch = (content_y1 - content_y0 - gap * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap)
                self.cards.append(ComicCard(i, right_x0, cy, right_w, ch, it, self.is_checklist, self.completion_mode, cache_dir))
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
                self.cards.append(ComicCard(i, cx_cards, cy, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        elif self.layout == "grid_2x2":
            gx, gy = 40, 34
            cw = (SAFE_W - gx) // 2
            ch = (content_y1 - content_y0 - gy) // 2
            for i, it in enumerate(items[:4]):
                row, col = i // 2, i % 2
                cx = SAFE_X0 + col * (cw + gx)
                cy = content_y0 + row * (ch + gy)
                self.cards.append(ComicCard(i, cx, cy, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        else:
            n = len(items)
            gap = 24
            ch = (content_y1 - content_y0 - gap * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap)
                self.cards.append(ComicCard(i, SAFE_X0, cy, SAFE_W, ch, it, self.is_checklist, self.completion_mode, cache_dir))

        self.box_label_rgba = np.array(
            render_khmer_png(str(scene_spec.get("box_label", "TRUE COMIC EP 19")), 21, 400, INK_CRIMSON_HEX, cache_dir, "center", 0, "Battambang-Black"),
            dtype=np.uint8,
        )
        self.box_sub_rgba = np.array(
            render_khmer_png(str(scene_spec.get("box_sub", "$500 VS $5,000")), 18, 400, INK_TEAL_HEX, cache_dir, "center", 0, "Battambang-Black"),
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
        frame = render_animated_comic_bg(global_t)
        ent = ease_out_cubic(local_t / 0.30)
        dy_ent = int((1.0 - ent) * 14)

        # 1. Crimson Ink Pill Badge + Tech Logos inside Safe Area (clear of watermark)
        pw, ph = self.badge_rgba.shape[1] + 38, self.badge_h
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pill_im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=12, fill=INK_CHARCOAL + (255,), outline=INK_CRIMSON + (245,), width=2)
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

        # 2. Headline & Dual Crimson/Teal Underline
        paste_rgba_np(frame, self.header_rgba, SAFE_X0, self.header_y + dy_ent, opacity=ent)
        ul_w = int(420 * ease_out_cubic(local_t / 0.45))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 2, self.ul_y + dy_ent), (SAFE_X0 + ul_w, self.ul_y + dy_ent), INK_CRIMSON, 5, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + ul_w + 16, self.ul_y + dy_ent), (SAFE_X0 + ul_w + 74, self.ul_y + dy_ent), INK_TEAL, 5, cv2.LINE_AA)

        if self.sub_rgba is not None:
            paste_rgba_np(frame, self.sub_rgba, SAFE_X0, self.ul_y + 16 + dy_ent, opacity=ent)

        slot_windows: Dict[int, Tuple[float, float, float, str]] = {}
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
            slot_t = max(0.0, local_t - float(last_e["local_start"]))
            slot_progress = 1.0

        # 3. Left Vignette Comic Box OR Synchronized Split-Stage Comic Panel
        if self.comic_box is not None:
            hx, hy, hx1, hy1 = self.comic_box
            bw_c, bh_c = hx1 - hx, hy1 - hy
            h_im = Image.new("RGBA", (bw_c, bh_c), (0, 0, 0, 0))
            ImageDraw.Draw(h_im).rounded_rectangle([0, 0, bw_c - 1, bh_c - 1], radius=20, fill=CARD_IVORY + (252,), outline=INK_CHARCOAL + (245,), width=3)
            paste_rgba_np(frame, np.array(h_im, dtype=np.uint8), hx, hy, opacity=ent)
            draw_comic_vignette_box(frame, hx, hy, bw_c, bh_c, global_t, self.visual, active_slot)
            paste_rgba_np(frame, self.box_label_rgba, hx + (bw_c - self.box_label_rgba.shape[1]) // 2, hy1 - 80, opacity=ent)
            paste_rgba_np(frame, self.box_sub_rgba, hx + (bw_c - self.box_sub_rgba.shape[1]) // 2, hy1 - 44, opacity=ent)
        elif self.split_stage_rect is not None:
            sx, sy, sw, sh = self.split_stage_rect
            draw_comic_subscene(frame, sx, sy, sw, sh, self.visual, active_slot, slot_t, slot_progress, global_t, self.cache_dir)

        # 4. Composite Comic Dossier Cards (Blur -> Corner-Bracket Focus -> Completion)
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
                apply_comic_shadow_roi(frame, card.x + 12, card.y + 12, card.w - 24, card.h - 24, card.radius, card.accent_rgb, strength=unblur_p * pulse * 0.75, blur_r=20)
                if unblur_p < 0.99:
                    paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=1.0 - unblur_p)
                paste_rgba_np(frame, card.sharp_active_rgba, card.x, card.y, opacity=unblur_p)
            else:
                done_p = min(1.0, (local_t - done_trigger_t) / 0.36)
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                if card.is_checklist:
                    draw_completion_overlay(frame, card, done_p)

        # 5. Bottom Animated Comic Strip + Top-Right Watermark
        draw_bottom_comic_strip(frame, global_t)
        paste_rgba_np(frame, watermark_rgba, W - 26 - watermark_rgba.shape[1], 26, opacity=0.90)
        return frame
