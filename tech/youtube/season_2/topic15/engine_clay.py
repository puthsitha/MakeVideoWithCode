"""
3D Claymation Studio Engine (1920x1080 @ 30fps)
Skill Inspiration: https://github.com/jjietay/clayducation

Visual Identity (Unique to Season 2 Topic #15):
- Soft sculpted pastel daylight clay backdrop with smoothly orbiting pastel color pools
- Rounded pillowy clay diorama cards with soft studio shadows & glossy top-left bevels
- Squishy 3D clay figurine hosts (`senior` coral-terracotta clay, `junior` sky-blue clay)
- Animated bottom clay conduit strip + 5 sculpted clay icons (`y=1004..1056`, outside Safe Area)
- Top-Right Tech Time Watermark Logo outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- Voice-Synced Blur-Reveal (`LOCKED •••`) + Randomized Checklist Completion (Strike / Emerald Clay ✓)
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

# Warm Daylight Claymation Palette
CLAY_CREAM = (255, 251, 245)
CLAY_DONE = (244, 238, 229)
INK_DARK = "#1E2430"
INK_SUB = "#475569"

CLAY_CORAL = (238, 108, 92)
CLAY_CORAL_HEX = "#DC4C3C"
CLAY_MINT = (46, 168, 132)
CLAY_MINT_HEX = "#0F8A68"
CLAY_SKY = (56, 152, 224)
CLAY_SKY_HEX = "#1D78C1"
CLAY_BUTTER = (234, 168, 36)
CLAY_BUTTER_HEX = "#B8780A"
CLAY_LAVENDER = (138, 108, 224)
CLAY_LAVENDER_HEX = "#6D4EC9"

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


def _draw_clay_studio_accents(out: np.ndarray) -> None:
    """Draw soft sculpted studio frame and pastel clay corner pebbles."""
    # Top-left pastel lavender + coral clay pebbles
    cv2.circle(out, (36, 36), 62, (238, 224, 246), -1, cv2.LINE_AA)
    cv2.circle(out, (20, 20), 42, (250, 214, 204), -1, cv2.LINE_AA)
    # Bottom-right soft mint + butter clay pebbles
    cv2.circle(out, (W - 36, H - 36), 64, (212, 242, 232), -1, cv2.LINE_AA)
    cv2.circle(out, (W - 18, H - 18), 38, (252, 232, 186), -1, cv2.LINE_AA)
    # Soft matte clay border
    cv2.rectangle(out, (16, 16), (W - 17, H - 17), (222, 210, 194), 2)


def build_clay_bg() -> np.ndarray:
    """Static warm pastel Claymation studio backdrop (used by thumbnail generator)."""
    return render_animated_clay_bg(2.2)


def render_animated_clay_bg(global_t: float) -> np.ndarray:
    """Render fast, smoothly orbiting pastel daylight clay studio gradient background."""
    global _BG_LOW_NX, _BG_LOW_NY
    bw, bh = W // 4, H // 4
    if _BG_LOW_NX is None or _BG_LOW_NY is None:
        yy_l, xx_l = np.mgrid[0:bh, 0:bw].astype(np.float32)
        _BG_LOW_NX = xx_l / float(bw)
        _BG_LOW_NY = yy_l / float(bh)
    nx, ny = _BG_LOW_NX, _BG_LOW_NY

    # Orbiting soft clay lighting pools
    p1 = global_t * 0.34
    p2 = global_t * 0.27
    p3 = global_t * 0.43

    c1x = 0.22 + 0.16 * math.sin(p1)
    c1y = 0.24 + 0.14 * math.cos(p1 * 0.85)
    h1 = np.exp(-((nx - c1x) ** 2 / 0.28 + (ny - c1y) ** 2 / 0.30))

    c2x = 0.78 + 0.15 * math.cos(p2)
    c2y = 0.72 + 0.14 * math.sin(p2 * 0.90)
    h2 = np.exp(-((nx - c2x) ** 2 / 0.28 + (ny - c2y) ** 2 / 0.30))

    c3x = 0.50 + 0.24 * math.sin(p3 * 0.70)
    c3y = 0.52 + 0.20 * math.cos(p3)
    h3 = np.exp(-((nx - c3x) ** 2 / 0.34 + (ny - c3y) ** 2 / 0.28))

    # Smooth pastel shift across time:
    # Pool 1: Soft Peach <-> Pastel Coral-Rose
    # Pool 2: Soft Mint <-> Sky Aqua
    # Pool 3: Warm Butter Cream <-> Pastel Lavender
    m1 = 0.5 + 0.5 * math.sin(global_t * 0.30)
    m2 = 0.5 + 0.5 * math.cos(global_t * 0.25)
    m3 = 0.5 + 0.5 * math.sin(global_t * 0.22 + 1.1)

    # Warm cream clay base (245, 240, 232) tinted gently by orbiting pastel pools
    base_r = 245.0 - 10.0 * h2 - 8.0 * h3 * m3
    base_g = 240.0 - 8.0 * h1 + 6.0 * h2 - 6.0 * h3 * m3
    base_b = 232.0 - 6.0 * h1 * (1.0 - m1) + 12.0 * h2 * m2 + 14.0 * h3 * m3

    # Add warm sunlit clay highlights
    r = base_r + h1 * (10.0 * (1.0 - m1) + 8.0 * m1) + h3 * (8.0 * (1.0 - m3))
    g = base_g + h2 * (8.0 * (1.0 - m2) + 4.0 * m2) + h3 * (6.0 * (1.0 - m3))
    b = base_b + h1 * (6.0 * m1) + h2 * (12.0 * m2)

    low_rgb = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    out = cv2.resize(low_rgb, (W, H), interpolation=cv2.INTER_LINEAR)

    # Very subtle studio workbench grid (soft clay lines)
    grid_line = np.array([232, 224, 214], dtype=np.uint8)
    out[::96, :] = cv2.addWeighted(out[::96, :], 0.65, np.broadcast_to(grid_line, out[::96, :].shape), 0.35, 0)
    out[:, ::96] = cv2.addWeighted(out[:, ::96], 0.65, np.broadcast_to(grid_line, out[:, ::96].shape), 0.35, 0)

    _draw_clay_studio_accents(out)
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


def apply_pastel_aura_roi(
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
    a = (mask[my0 : my0 + (cy1 - cy0), mx0 : mx0 + (cx1 - cx0)] * strength * 0.42)[..., None]
    roi = canvas_rgb[cy0:cy1, cx0:cx1].astype(np.float32)
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(roi * (1.0 - a) + col * a, 0, 255).astype(np.uint8)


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


def draw_clay_characters(
    frame_rgb: np.ndarray,
    cx: int,
    cy: int,
    scale: float,
    role: str,
    t: float,
    pose: str = "idle",
) -> None:
    """Squishy 3D claymation studio figurine with radial clay shine & squash-and-stretch breathing."""
    bob = int(round(math.sin(t * 3.4) * 5.0 * scale))
    squash = 1.0 + 0.04 * math.sin(t * 3.4)
    w_r = int(round(30 * scale / max(0.92, squash)))
    h_r = int(round(28 * scale * squash))

    base_col = CLAY_CORAL if role == "senior" else CLAY_SKY
    hi_col = (255, 192, 180) if role == "senior" else (175, 224, 255)
    rim_col = (182, 68, 56) if role == "senior" else (32, 108, 174)

    # Soft studio ground shadow
    sh_y = cy + int(56 * scale)
    cv2.ellipse(frame_rgb, (cx, sh_y), (int(34 * scale), int(9 * scale)), 0, 0, 360, (212, 200, 184), -1, cv2.LINE_AA)

    # Squishy clay torso
    body_cx, body_cy = cx, cy + int(22 * scale) + bob // 2
    cv2.ellipse(frame_rgb, (body_cx, body_cy), (int(26 * scale), int(28 * scale)), 0, 0, 360, base_col, -1, cv2.LINE_AA)
    cv2.ellipse(frame_rgb, (body_cx, body_cy), (int(26 * scale), int(28 * scale)), 0, 0, 360, rim_col, max(2, int(2 * scale)), cv2.LINE_AA)
    # Glossy clay belly highlight
    cv2.ellipse(frame_rgb, (body_cx - int(8 * scale), body_cy - int(9 * scale)), (int(8 * scale), int(10 * scale)), -25, 0, 360, hi_col, -1, cv2.LINE_AA)

    # Rounded clay arms
    wave = int(round(math.sin(t * 6.0) * 10 * scale)) if pose == "celebrate" else int(round(math.sin(t * 3.0) * 4 * scale))
    arm_dy = -16 if pose == "celebrate" else (-6 if pose == "panic" else 8)
    for sgn in (-1, 1):
        ax1 = body_cx + sgn * int(22 * scale)
        ay1 = body_cy - int(6 * scale)
        ax2 = body_cx + sgn * int(40 * scale)
        ay2 = body_cy + int(arm_dy * scale) + (wave if sgn > 0 else -wave)
        cv2.line(frame_rgb, (ax1, ay1), (ax2, ay2), base_col, max(7, int(11 * scale)), cv2.LINE_AA)
        cv2.circle(frame_rgb, (ax2, ay2), max(5, int(7 * scale)), base_col, -1, cv2.LINE_AA)

    # Squishy clay head
    hx, hy = cx, cy - int(24 * scale) + bob
    cv2.ellipse(frame_rgb, (hx, hy), (w_r, h_r), 0, 0, 360, base_col, -1, cv2.LINE_AA)
    cv2.ellipse(frame_rgb, (hx, hy), (w_r, h_r), 0, 0, 360, rim_col, max(2, int(2 * scale)), cv2.LINE_AA)
    # Glossy clay forehead dot
    cv2.ellipse(frame_rgb, (hx - int(10 * scale), hy - int(11 * scale)), (int(9 * scale), int(5 * scale)), -25, 0, 360, hi_col, -1, cv2.LINE_AA)

    # Expressive clay eyes
    eye_y = hy - int(1 * scale)
    eye_dx = int(10 * scale)
    eye_r = max(3, int(4 * scale))
    for ex in (hx - eye_dx, hx + eye_dx):
        cv2.circle(frame_rgb, (ex, eye_y), eye_r + 1, (30, 36, 48), -1, cv2.LINE_AA)
        cv2.circle(frame_rgb, (ex - 1, eye_y - 1), max(1, eye_r // 2), (255, 255, 255), -1, cv2.LINE_AA)

    # Smile / Panic clay mouth
    if pose == "panic":
        cv2.circle(frame_rgb, (hx, hy + int(11 * scale)), max(4, int(5 * scale)), (50, 32, 36), -1, cv2.LINE_AA)
    else:
        cv2.ellipse(frame_rgb, (hx, hy + int(8 * scale)), (int(9 * scale), int(6 * scale)), 0, 15, 165, (30, 36, 48), max(2, int(2.5 * scale)), cv2.LINE_AA)


class ClayCard:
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
        self.radius = 28
        self.accent_rgb: Tuple[int, int, int] = item.get("accent", CLAY_CORAL)
        self.accent_hex: str = item.get("accent_hex", CLAY_CORAL_HEX)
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
        avail_h = h - pad * 2 - 28

        kicker = str(item.get("kicker", ""))
        title = str(item.get("title", ""))
        body = str(item.get("body", ""))
        code = str(item.get("code", ""))
        stamp = str(item.get("stamp", ""))

        kicker_fs = 20 if compact else 22
        title_fs = 29 if compact else (34 if w > 820 else 30)
        body_fs = 22 if compact else 25

        kicker_im = render_khmer_png(kicker, kicker_fs, text_max_w, self.accent_hex, cache_dir, "left", 0, "Battambang-Black") if kicker else None
        title_im = render_khmer_png(title, title_fs, text_max_w, INK_DARK, cache_dir, "left", 0, "Battambang-Black")
        body_im = render_khmer_png(body, body_fs, text_max_w, INK_SUB, cache_dir, "left", 0, "Battambang-Bold") if body else None
        code_im = render_khmer_png(code, 20, max(200, text_max_w - 28), "#0F766E", cache_dir, "left", 0, "Battambang-Bold") if code else None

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
            x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1

            # Soft studio clay drop shadow under the pillow card
            sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            sh_y0, sh_y1 = y0 + (10 if is_active else 6), y1 + (10 if is_active else 6)
            sd.rounded_rectangle([x0 + 2, sh_y0, x1 + 2, sh_y1], radius=self.radius, fill=(90, 74, 54, 48 if is_active else 30))
            sh = sh.filter(ImageFilter.GaussianBlur(8 if is_active else 5))
            im = Image.alpha_composite(im, sh)

            d = ImageDraw.Draw(im)
            bg = CLAY_DONE if is_done else CLAY_CREAM
            bcol = self.accent_rgb if is_active else (CLAY_MINT if (is_done and self.is_checklist) else (216, 204, 188))
            bw = 4 if is_active else 2

            # Clean single sculpted clay rounded border (no double corner+full border)
            d.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=bg + (255,), outline=bcol + (255,), width=bw)

            # Soft glossy top-left inner highlight arc on clay surface
            d.line([(x0 + self.radius, y0 + 5), (x1 - self.radius, y0 + 5)], fill=(255, 255, 255, 190), width=3)

            # Top clay accent ribbon tab on active card
            if is_active:
                d.rounded_rectangle([x0 + 28, y0, x0 + 132, y0 + 9], radius=4, fill=self.accent_rgb + (255,))

            mid_y = (y0 + y1) // 2
            if use_checkbox:
                bx0, by0 = x0 + 24, mid_y - 24
                bx1, by1 = bx0 + 48, by0 + 48
                self.checkbox_rect = (bx0, by0, bx1, by1)
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=(255, 255, 255, 255), outline=bcol + (255,), width=4)
            elif tag_str:
                pw_t = 94 if wide_tag else 60
                ph_t = 48
                bx0, by0 = x0 + 18, mid_y - ph_t // 2
                bx1, by1 = bx0 + pw_t, by0 + ph_t
                pcol = self.accent_rgb if is_active else (CLAY_MINT if (is_done and self.is_checklist) else (100, 116, 139))
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=pcol + (255,))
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
                d.rounded_rectangle([cx_box0, cy_box0, cx_box1, cy_box1], radius=12, fill=(238, 246, 244, 255), outline=(170, 210, 196, 255), width=2)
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
                st_rgb = CLAY_MINT if ("EXACT" in stamp or "WIN" in stamp or "CLEAN" in stamp or "FAST" in stamp) else self.accent_rgb
                d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh_b], radius=14, fill=st_rgb + (255,))
                im.alpha_composite(st_im, (sx0 + (sw - st_im.width) // 2, sy0 + (sh_b - st_im.height) // 2))

            return im

        active_im = render_variant(is_active=True, is_done=False)
        done_im = render_variant(is_active=False, is_done=True)
        self.sharp_active_rgba = np.array(active_im, dtype=np.uint8)
        self.sharp_done_rgba = np.array(done_im, dtype=np.uint8)

        # Upcoming blurred frosted clay card + crisp "LOCKED •••" clay stamp
        blurred = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(blurred)
        x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
        d_b.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=CLAY_DONE + (248,), outline=(210, 198, 180, 235), width=2)
        inner = done_im.crop((pad + 12, pad + 12, w - pad - 12, h - pad - 12)).filter(ImageFilter.GaussianBlur(13.5))
        ia = inner.getchannel("A").point(lambda v: int(v * 0.42))
        inner.putalpha(ia)
        blurred.alpha_composite(inner, (pad + 12, pad + 12))

        d_top = ImageDraw.Draw(blurred)
        lock_im = render_khmer_png("LOCKED •••", 20, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
        pw, ph = max(138, lock_im.width + 32), 38
        px0 = x1 - pw - 22
        py0 = (y0 + y1 - ph) // 2
        d_top.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=CLAY_CORAL + (245,))
        blurred.alpha_composite(lock_im, (px0 + (pw - lock_im.width) // 2, py0 + (ph - lock_im.height) // 2))
        self.blurred_rgba = np.array(blurred, dtype=np.uint8)


def draw_completion_overlay(frame_rgb: np.ndarray, card: ClayCard, progress: float) -> None:
    p = ease_out_cubic(progress)
    if p <= 0.01:
        return
    if card.completion_mode == "strikethrough":
        for lx0, lx1, ly in card.strike_lines:
            ax0 = card.x + lx0 - 4
            ax1 = ax0 + int(round(((card.x + lx1 + 4) - ax0) * p))
            ay = card.y + ly
            if ax1 > ax0:
                cv2.line(frame_rgb, (ax0, ay), (ax1, ay), CLAY_CORAL, 5, cv2.LINE_AA)
    elif card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        bw, bh = bx1 - bx0, by1 - by0
        sc = ease_out_back(p)
        box_im = Image.new("RGBA", (bw + 12, bh + 12), (0, 0, 0, 0))
        ImageDraw.Draw(box_im).rounded_rectangle([6, 6, bw - 7 + 12, bh - 7 + 12], radius=14, fill=CLAY_MINT + (255,), outline=(255, 255, 255, 240), width=3)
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


def draw_bottom_clay_strip(frame: np.ndarray, global_t: float) -> None:
    """Draw animated pastel clay telemetry rail + 5 animated sculpted clay icons along y=1004..1056."""
    ry = 1030
    x_start, x_end = 260, 1660

    # Soft sculpted studio rail + rolling clay beads
    cv2.line(frame, (x_start, ry), (x_end, ry), (214, 202, 186), 3, cv2.LINE_AA)
    span = x_end - x_start
    for idx, (speed, col) in enumerate([(0.20, CLAY_SKY), (0.28, CLAY_CORAL)]):
        prog = ((global_t * speed + idx * 0.45) % 1.0)
        if idx == 1:
            prog = 1.0 - prog
        px = int(x_start + prog * span)
        cv2.circle(frame, (px, ry), 7, col, -1, cv2.LINE_AA)
        cv2.circle(frame, (px - 2, ry - 2), 2, (255, 255, 255), -1, cv2.LINE_AA)

    def clay_medallion(cx: int, w_box: int = 54, h_box: int = 44) -> None:
        cv2.rectangle(frame, (cx - w_box // 2, ry - h_box // 2), (cx + w_box // 2, ry + h_box // 2), (245, 240, 232), -1)

    # 1. Animated Clay Folder Icon (x=420)
    cx1 = 420
    clay_medallion(cx1, 56, 46)
    bob1 = int(round(math.sin(global_t * 3.2) * 3))
    cv2.rectangle(frame, (cx1 - 18, ry - 14 + bob1), (cx1 - 2, ry - 8 + bob1), CLAY_BUTTER, -1)
    cv2.rectangle(frame, (cx1 - 18, ry - 9 + bob1), (cx1 + 18, ry + 15 + bob1), CLAY_BUTTER, -1)
    cv2.rectangle(frame, (cx1 - 18, ry - 9 + bob1), (cx1 + 18, ry + 15 + bob1), (184, 120, 10), 2)
    cv2.circle(frame, (cx1 - 10, ry - 2 + bob1), 3, (255, 240, 190), -1, cv2.LINE_AA)

    # 2. Animated Clay Stacked Architecture Blocks (x=640)
    cx2 = 640
    clay_medallion(cx2, 56, 46)
    for li, (dy_base, col) in enumerate([(-12, CLAY_CORAL), (0, CLAY_SKY), (12, CLAY_MINT)]):
        shift = int(round(math.sin(global_t * 3.5 + li * 1.1) * 3))
        cv2.rectangle(frame, (cx2 - 16 + shift, ry + dy_base - 4), (cx2 + 16 + shift, ry + dy_base + 5), col, -1)
        cv2.line(frame, (cx2 - 13 + shift, ry + dy_base - 2), (cx2 + 13 + shift, ry + dy_base - 2), (255, 255, 255), 1, cv2.LINE_AA)

    # 3. Center Bouncing 7-Cube Pastel Clay Architecture Wave (x=960)
    cx3 = 960
    clay_medallion(cx3, 196, 46)
    palette = [CLAY_CORAL, CLAY_BUTTER, CLAY_MINT, CLAY_SKY, CLAY_LAVENDER, CLAY_MINT, CLAY_CORAL]
    n_cubes = len(palette)
    sp = 24
    x0_c = cx3 - ((n_cubes - 1) * sp) // 2
    for ci, col in enumerate(palette):
        bounce = int(round(math.sin(global_t * 4.4 + ci * 0.75) * 6))
        bx = x0_c + ci * sp
        by = ry + bounce
        cv2.rectangle(frame, (bx - 8, by - 9), (bx + 8, by + 9), col, -1)
        cv2.circle(frame, (bx - 3, by - 4), 2, (255, 255, 255), -1, cv2.LINE_AA)

    # 4. Animated Dependency Node Connector (x=1280)
    cx4 = 1280
    clay_medallion(cx4, 62, 46)
    ang4 = global_t * 2.2
    dx4 = int(round(math.cos(ang4) * 3))
    cv2.line(frame, (cx4 - 14, ry - 9), (cx4, ry + 10), (148, 163, 184), 2, cv2.LINE_AA)
    cv2.line(frame, (cx4 + 14, ry - 9), (cx4, ry + 10), (148, 163, 184), 2, cv2.LINE_AA)
    cv2.circle(frame, (cx4 - 14, ry - 9 + dx4), 7, CLAY_LAVENDER, -1, cv2.LINE_AA)
    cv2.circle(frame, (cx4 + 14, ry - 9 - dx4), 7, CLAY_SKY, -1, cv2.LINE_AA)
    cv2.circle(frame, (cx4, ry + 10), 7, CLAY_MINT, -1, cv2.LINE_AA)

    # 5. Animated Mint Check Seal (x=1500)
    cx5 = 1500
    clay_medallion(cx5, 56, 46)
    pulse5 = int(round(16 + 2 * math.sin(global_t * 3.8)))
    cv2.circle(frame, (cx5, ry), pulse5, CLAY_MINT, -1, cv2.LINE_AA)
    cv2.circle(frame, (cx5 - 5, ry - 6), 3, (170, 240, 210), -1, cv2.LINE_AA)
    cv2.line(frame, (cx5 - 7, ry + 1), (cx5 - 1, ry + 7), (255, 255, 255), 3, cv2.LINE_AA)
    cv2.line(frame, (cx5 - 1, ry + 7), (cx5 + 9, ry - 6), (255, 255, 255), 3, cv2.LINE_AA)


class PrebuiltClayScene:
    def __init__(self, scene_spec: Dict[str, Any], cache_dir: Path) -> None:
        self.spec = scene_spec
        self.visual = str(scene_spec["visual"])
        self.layout = str(scene_spec.get("layout", "rows"))
        self.is_checklist = bool(scene_spec.get("is_checklist", False))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.has_clay_box = bool(scene_spec.get("has_clay_box", False))
        self.logos: List[str] = list(scene_spec.get("logos", []))

        badge_text = str(scene_spec.get("badge", "CLAY STUDIO"))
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
            sub_im = render_khmer_png(sub_txt, 25, SAFE_W - 80, CLAY_CORAL_HEX, cache_dir, "left", 0, "Battambang-Bold")
            self.sub_rgba = np.array(sub_im, dtype=np.uint8)
            content_y0 = max(278, self.ul_y + 18 + self.sub_rgba.shape[0] + 20)
        else:
            content_y0 = max(254, self.ul_y + 24)
        content_y1 = SAFE_Y1 - 12

        items = list(scene_spec["items"])
        self.cards: List[ClayCard] = []
        self.clay_box: Optional[Tuple[int, int, int, int]] = None

        if self.has_clay_box:
            box_w = 278
            self.clay_box = (SAFE_X0, content_y0, SAFE_X0 + box_w, content_y1)
            right_x0 = SAFE_X0 + box_w + 40
            right_w = SAFE_X1 - right_x0
            n = len(items)
            gap = 26
            ch = (content_y1 - content_y0 - gap * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap)
                self.cards.append(ClayCard(i, right_x0, cy, right_w, ch, it, self.is_checklist, self.completion_mode, cache_dir))
        elif self.layout == "three_col":
            n = len(items)
            gap = 38
            cw = (SAFE_W - gap * (n - 1)) // n
            ch = content_y1 - content_y0
            for i, it in enumerate(items):
                cx = SAFE_X0 + i * (cw + gap)
                self.cards.append(ClayCard(i, cx, content_y0, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        elif self.layout == "grid_2x2":
            gx, gy = 40, 34
            cw = (SAFE_W - gx) // 2
            ch = (content_y1 - content_y0 - gy) // 2
            for i, it in enumerate(items[:4]):
                row, col = i // 2, i % 2
                cx = SAFE_X0 + col * (cw + gx)
                cy = content_y0 + row * (ch + gy)
                self.cards.append(ClayCard(i, cx, cy, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        else:
            n = len(items)
            gap = 24
            ch = (content_y1 - content_y0 - gap * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap)
                self.cards.append(ClayCard(i, SAFE_X0, cy, SAFE_W, ch, it, self.is_checklist, self.completion_mode, cache_dir))

        self.box_label_rgba = np.array(
            render_khmer_png(str(scene_spec.get("box_label", "CLAY STUDIO")), 22, 400, CLAY_CORAL_HEX, cache_dir, "center", 0, "Battambang-Black"),
            dtype=np.uint8,
        )
        self.box_sub_rgba = np.array(
            render_khmer_png(str(scene_spec.get("box_sub", "FOLDER CRAFT")), 18, 400, CLAY_SKY_HEX, cache_dir, "center", 0, "Battambang-Black"),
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
        frame = render_animated_clay_bg(global_t)
        ent = ease_out_cubic(local_t / 0.30)
        dy_ent = int((1.0 - ent) * 14)

        # 1. Sculpted Coral Clay Badge + Tech Logos inside Safe Area (clear of watermark)
        pw, ph = self.badge_rgba.shape[1] + 38, self.badge_h
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pill_im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=CLAY_SKY + (255,), outline=(255, 255, 255, 235), width=3)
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

        # 2. Headline & Dual Clay Underline
        paste_rgba_np(frame, self.header_rgba, SAFE_X0, self.header_y + dy_ent, opacity=ent)
        ul_w = int(420 * ease_out_cubic(local_t / 0.45))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 2, self.ul_y + dy_ent), (SAFE_X0 + ul_w, self.ul_y + dy_ent), CLAY_CORAL, 6, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + ul_w + 16, self.ul_y + dy_ent), (SAFE_X0 + ul_w + 74, self.ul_y + dy_ent), CLAY_MINT, 6, cv2.LINE_AA)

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

        # 3. Left Claymation Figurine Diorama Box (when present)
        if self.clay_box is not None:
            hx, hy, hw_b, hh_b = self.clay_box
            bw_c, bh_c = hw_b - hx, hh_b - hy
            h_im = Image.new("RGBA", (bw_c, bh_c), (0, 0, 0, 0))
            hd = ImageDraw.Draw(h_im)
            hd.rounded_rectangle([0, 0, bw_c - 1, bh_c - 1], radius=28, fill=CLAY_CREAM + (255,), outline=CLAY_SKY + (255,), width=4)
            paste_rgba_np(frame, np.array(h_im, dtype=np.uint8), hx, hy, opacity=ent)

            draw_clay_characters(frame, hx + bw_c // 2 - 58, hy + bh_c // 2 - 18, 0.96, "senior", global_t, pose="celebrate" if self.visual == "clay_outro_next16" else ("idle" if active_speaker == "senior" else "idle"))
            pose_jr = "celebrate" if self.visual == "clay_outro_next16" else ("panic" if self.visual == "clay_cold_open" and active_speaker == "junior" else "idle")
            draw_clay_characters(frame, hx + bw_c // 2 + 58, hy + bh_c // 2 + 6, 0.90, "junior", global_t + 0.7, pose=pose_jr)

            paste_rgba_np(frame, self.box_label_rgba, hx + (bw_c - self.box_label_rgba.shape[1]) // 2, hh_b - 118, opacity=ent)
            paste_rgba_np(frame, self.box_sub_rgba, hx + (bw_c - self.box_sub_rgba.shape[1]) // 2, hh_b - 70, opacity=ent)

        # 4. Composite Clay Pillow Cards (Blur -> Pastel Aura Focus -> Completion)
        for card in self.cards:
            if card.slot_idx not in slot_windows:
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                continue
            start_t, end_t, spoken_end, _ = slot_windows[card.slot_idx]
            done_trigger_t = spoken_end if card.is_checklist else end_t

            if local_t < start_t:
                paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=0.98)
            elif local_t < done_trigger_t:
                unblur_p = ease_out_cubic((local_t - start_t) / 0.28)
                pulse = 0.78 + 0.22 * math.sin((local_t - start_t) * 4.5)
                apply_pastel_aura_roi(
                    frame,
                    card.x + 14,
                    card.y + 14,
                    card.w - 28,
                    card.h - 28,
                    card.radius,
                    card.accent_rgb,
                    strength=unblur_p * pulse,
                    blur_r=22,
                )
                if unblur_p < 0.99:
                    paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=1.0 - unblur_p)
                paste_rgba_np(frame, card.sharp_active_rgba, card.x, card.y, opacity=unblur_p)
            else:
                done_p = min(1.0, (local_t - done_trigger_t) / 0.36)
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                if card.is_checklist:
                    draw_completion_overlay(frame, card, done_p)

        # 5. Bottom Animated Pastel Clay Strip + Top-Right Watermark Logo
        draw_bottom_clay_strip(frame, global_t)
        paste_rgba_np(frame, watermark_rgba, W - 26 - watermark_rgba.shape[1], 26, opacity=0.90)
        return frame
