"""
Classic Dark-Green Chalkboard Animation Engine (1920x1080 @ 30fps)
Skill Inspiration: https://github.com/Atharva-Kanherkar/chalkboard

Visual Identity (Unique to Season 2 Topic #12):
- Deep textured classroom slate-green chalkboard (#142A22 / #1D3B30) with soft erased
  chalk-dust clouds, classroom architectural drafting lines, and a warm wooden chalk ledge
  along the bottom border holding pastel chalk sticks & an eraser
- Hand-sketched pastel chalk cards (Chalk White #F4F7F2, Chalk Yellow #FDE68A, Chalk Cyan #67E8F9,
  Chalk Mint #6EE7B7, Chalk Coral #FDA4AF) connected by chalk architecture flow arrows
- Animated Chalkboard Professor (chalk glasses + pointer stick) & Junior Dev stickmen
- Top-Right Tech Time Watermark Logo outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- Voice-Synced Blur-Reveal on not-yet-described sections + Cached Chalk Glow +
  Randomized Checklist Completion (`strikethrough` or emerald `checkbox ✓`)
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

# Classic Dark-Green Chalkboard Palette
BOARD_PANEL = (18, 40, 32)
BOARD_PANEL_DONE = (14, 31, 25)
CHALK_WHITE = (244, 247, 242)
CHALK_WHITE_HEX = "#F4F7F2"
CHALK_YELLOW = (253, 230, 138)
CHALK_YELLOW_HEX = "#FDE68A"
CHALK_CYAN = (103, 232, 249)
CHALK_CYAN_HEX = "#67E8F9"
CHALK_MINT = (110, 231, 183)
CHALK_MINT_HEX = "#6EE7B7"
CHALK_CORAL = (253, 164, 175)
CHALK_CORAL_HEX = "#FDA4AF"

_TEXT_RAM_CACHE: Dict[str, Image.Image] = {}
_LOGO_RAM_CACHE: Dict[Tuple[str, int], Image.Image] = {}
_GLOW_MASK_CACHE: Dict[Tuple[int, int, int, int], np.ndarray] = {}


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


def build_chalkboard_bg() -> np.ndarray:
    """Build procedural 1920x1080 Dark-Green Classroom Chalkboard + wooden tray bottom rim."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = xx / float(W), yy / float(H)

    rng = np.random.default_rng(202712)
    fine = rng.normal(0.0, 2.8, (H, W)).astype(np.float32)
    # Soft erased chalk dust patches
    dust_low = cv2.resize(rng.uniform(-6.0, 14.0, (H // 24, W // 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    dust = cv2.GaussianBlur(dust_low, (0, 0), sigmaX=18.0, sigmaY=12.0)

    lamp = np.exp(-((nx - 0.50) ** 2 / 0.34 + (ny - 0.42) ** 2 / 0.38))
    vignette = np.clip(1.0 - 0.36 * (((nx - 0.5) * 1.3) ** 2 + ((ny - 0.5) * 1.25) ** 2), 0.48, 1.04)

    r = (17.0 + 14.0 * lamp) * vignette + dust * 0.72 + fine
    g = (39.0 + 24.0 * lamp) * vignette + dust * 0.85 + fine
    b = (31.0 + 18.0 * lamp) * vignette + dust * 0.76 + fine
    bg = np.stack([r, g, b], axis=-1)

    # Faint architectural graph drafting lines on the slate board
    grid = ((yy.astype(np.int32) % 80 == 0) | (xx.astype(np.int32) % 80 == 0))
    bg[grid] += np.array([3.5, 6.0, 4.5], dtype=np.float32)

    out = np.clip(bg, 0, 255).astype(np.uint8)

    # Warm oak wooden classroom frame & bottom chalk ledge (strictly outside Y: 96..984)
    cv2.rectangle(out, (0, 0), (W - 1, H - 1), (86, 54, 30), 22)
    cv2.rectangle(out, (22, 22), (W - 23, H - 36), (56, 34, 18), 3)
    # Bottom chalk tray ledge
    cv2.rectangle(out, (0, H - 36), (W, H), (94, 58, 32), -1)
    cv2.line(out, (0, H - 36), (W, H - 36), (138, 92, 54), 3)
    # Colorful chalk sticks resting on bottom ledge
    for cx, ccol in [(260, CHALK_WHITE), (360, CHALK_YELLOW), (455, CHALK_CYAN), (1540, CHALK_MINT)]:
        cv2.rectangle(out, (cx, H - 28), (cx + 68, H - 18), ccol, -1)
    # Chalkboard eraser on tray
    cv2.rectangle(out, (1660, H - 32), (1790, H - 14), (42, 32, 24), -1)
    cv2.rectangle(out, (1660, H - 32), (1790, H - 24), (168, 128, 86), -1)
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
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(roi * (1.0 - a * 0.45) + col * (a * 0.78), 0, 255).astype(np.uint8)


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


def draw_chalk_characters(
    frame_rgb: np.ndarray,
    cx: int,
    cy: int,
    scale: float,
    role: str,
    t: float,
    pose: str = "teach",
) -> None:
    """Draw expressive hand-sketched chalk stickmen: System Architect Professor & Junior Student."""
    bob = int(math.sin(t * 3.2) * 4 * scale)
    wave = int(math.sin(t * 4.8) * 12 * scale)
    hx, hy = cx, int(cy - 52 * scale) + bob
    r = int(22 * scale)
    lw = max(4, int(5 * scale))

    col = CHALK_YELLOW if role == "senior" else CHALK_CYAN
    cv2.circle(frame_rgb, (hx, hy), r, (14, 31, 25), -1, cv2.LINE_AA)
    cv2.circle(frame_rgb, (hx, hy), r, col, lw, cv2.LINE_AA)

    if role == "senior":
        # Chalk glasses + professor bow-tie accent
        gy = hy - int(2 * scale)
        cv2.circle(frame_rgb, (hx - int(8 * scale), gy), int(6 * scale), CHALK_WHITE, 2, cv2.LINE_AA)
        cv2.circle(frame_rgb, (hx + int(8 * scale), gy), int(6 * scale), CHALK_WHITE, 2, cv2.LINE_AA)
        cv2.line(frame_rgb, (hx - int(2 * scale), gy), (hx + int(2 * scale), gy), CHALK_WHITE, 2, cv2.LINE_AA)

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
    elif pose == "teach":
        cv2.line(frame_rgb, (hx, sh_y), (hx - int(28 * scale), sh_y + int(22 * scale)), col, lw, cv2.LINE_AA)
        tip = (hx + int(56 * scale), sh_y - int(18 * scale) + wave // 2)
        cv2.line(frame_rgb, (hx, sh_y), (hx + int(32 * scale), sh_y - int(4 * scale)), col, lw, cv2.LINE_AA)
        # Wooden chalk pointer stick
        cv2.line(frame_rgb, (hx + int(32 * scale), sh_y - int(4 * scale)), tip, CHALK_WHITE, 3, cv2.LINE_AA)
    else:
        cv2.line(frame_rgb, (hx, sh_y), (hx - int(26 * scale), sh_y + int(24 * scale)), col, lw, cv2.LINE_AA)
        cv2.line(frame_rgb, (hx, sh_y), (hx + int(28 * scale), sh_y + int(22 * scale)), col, lw, cv2.LINE_AA)

    cv2.line(frame_rgb, (hx, hip_y), (hx - int(20 * scale), hip_y + int(42 * scale)), col, lw, cv2.LINE_AA)
    cv2.line(frame_rgb, (hx, hip_y), (hx + int(20 * scale), hip_y + int(42 * scale)), col, lw, cv2.LINE_AA)


class ChalkCard:
    """Pre-rendered sharp + blurred Dark-Green Chalkboard architecture/lesson card."""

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
        self.radius = 22
        self.is_checklist = is_checklist
        self.completion_mode = completion_mode
        self.accent_rgb: Tuple[int, int, int] = item.get("accent", CHALK_YELLOW)
        self.accent_hex: str = item.get("accent_hex", CHALK_YELLOW_HEX)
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
        title_im = render_khmer_png(title_txt, t_sz, text_max_w, CHALK_WHITE_HEX, cache_dir, "left", 1, "Battambang-Black")
        body_im = render_khmer_png(body_txt, b_sz, text_max_w, "#D1E3D8", cache_dir, "left", 0, "Battambang-Bold") if body_txt else None
        code_im = render_khmer_png(code_txt, 21, text_max_w - 24, CHALK_CYAN_HEX, cache_dir, "left", 0, "Battambang-Bold") if code_txt else None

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
            bg = BOARD_PANEL_DONE if is_done else BOARD_PANEL
            bcol = self.accent_rgb if is_active else (CHALK_MINT if (is_done and self.is_checklist) else (92, 138, 114))
            bw = 4 if is_active else 3

            # Chalkboard card double-stroke chalk sketch frame
            d.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=bg + (244,), outline=bcol + (245,), width=bw)
            d.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=max(4, self.radius - 4), outline=bcol + (85,), width=1)

            if is_active:
                d.rounded_rectangle([x0 + 3, y0 + 18, x0 + 11, y1 - 18], radius=4, fill=self.accent_rgb + (255,))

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
                pcol = self.accent_rgb if is_active else (CHALK_MINT if (is_done and self.is_checklist) else (34, 68, 54))
                t_hex = "#10241D" if (is_active or (is_done and self.is_checklist)) else "#F4F7F2"
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=pcol + (255,))
                t_fs = 18 if len(tag_str) >= 4 else (20 if len(tag_str) == 3 else 23)
                tag_im = render_khmer_png(tag_str, t_fs, 400, t_hex, cache_dir, "center", 0, "Battambang-Black")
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
                d.rounded_rectangle([cx_box0, cy_box0, cx_box1, cy_box1], radius=10, fill=(10, 22, 17, 255), outline=(72, 118, 96, 220), width=2)
                c_draw = code_im
                if c_draw.width > (cx_box1 - cx_box0 - 20):
                    sc_c = (cx_box1 - cx_box0 - 20) / float(c_draw.width)
                    c_draw = c_draw.resize((max(1, int(c_draw.width * sc_c)), max(1, int(c_draw.height * sc_c))), Image.Resampling.LANCZOS)
                im.alpha_composite(c_draw, (cx_box0 + 12, cy_box0 + (code_box_h - c_draw.height) // 2))

            if stamp_str and (is_active or is_done):
                is_good = stamp_str in ("SOLVED", "10X FASTER", "SSOT WIN", "SAFE", "PREFETCH", "0ms HIT")
                st_hex = CHALK_MINT_HEX if is_good else CHALK_CORAL_HEX
                st_rgb = CHALK_MINT if is_good else CHALK_CORAL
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
            bg_arr = np.array(BOARD_PANEL_DONE, dtype=np.float32)[None, None, :]
            mask_in = np.zeros((h, w), dtype=np.float32)
            mask_in[pad + 6 : h - pad - 6, pad + 6 : w - pad - 6] = 1.0
            arr_done[..., :3] = arr_done[..., :3] * (1.0 - 0.30 * mask_in[..., None]) + bg_arr * (0.30 * mask_in[..., None])
            im_done = Image.fromarray(np.clip(arr_done, 0, 255).astype(np.uint8), mode="RGBA")

        # True Gaussian blurred upcoming chalk card (`sigma=13.5`)
        arr_sharp = np.array(render_variant(is_active=False, is_done=False), dtype=np.uint8)
        blurred_rgb = cv2.GaussianBlur(arr_sharp[..., :3], (0, 0), sigmaX=13.5, sigmaY=13.5)

        im_shell = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(im_shell)
        x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
        d_b.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=BOARD_PANEL_DONE + (248,), outline=(64, 102, 82, 235), width=2)

        inner_mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(inner_mask).rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=max(4, self.radius - 4), fill=255)
        inner_m = (np.array(inner_mask, dtype=np.float32) / 255.0)[..., None]

        shell_np = np.array(im_shell, dtype=np.float32)
        veil = np.array((18, 42, 33), dtype=np.float32)[None, None, :]
        mixed = blurred_rgb.astype(np.float32) * 0.64 + veil * 0.36
        shell_np[..., :3] = shell_np[..., :3] * (1.0 - inner_m * 0.90) + mixed * (inner_m * 0.90)
        im_blurred = Image.fromarray(np.clip(shell_np, 0, 255).astype(np.uint8), mode="RGBA")

        d_top = ImageDraw.Draw(im_blurred)
        c_im = render_khmer_png("LOCKED •••", 18, 400, CHALK_YELLOW_HEX, cache_dir, "center", 0, "Battambang-Black")
        pw, ph = c_im.width + 36, c_im.height + 14
        px0 = x1 - pw - 24
        py0 = (y0 + y1 - ph) // 2
        d_top.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=(14, 34, 26, 235), outline=CHALK_YELLOW + (220,), width=2)
        im_blurred.alpha_composite(c_im, (px0 + (pw - c_im.width) // 2, py0 + (ph - c_im.height) // 2))

        return (
            np.array(im_active, dtype=np.uint8),
            np.array(im_done, dtype=np.uint8),
            np.array(im_blurred, dtype=np.uint8),
        )


def draw_completion_overlay(frame_rgb: np.ndarray, card: ChalkCard, done_progress: float) -> None:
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
                cv2.line(frame_rgb, (gx0, gy + 2), (gx1, gy + 2), (10, 22, 17), 7, cv2.LINE_AA)
                cv2.line(frame_rgb, (gx0, gy), (gx1, gy), CHALK_MINT, 5, cv2.LINE_AA)
    elif card.completion_mode == "checkbox" and card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        cx, cy = card.x + (bx0 + bx1) // 2, card.y + (by0 + by1) // 2
        half = int(((bx1 - bx0) // 2) * (0.85 + 0.18 * ease_out_back(min(1.0, done_progress * 1.4))))
        x0, y0, x1, y1 = cx - half, cy - half, cx + half, cy + half
        bw, bh = (x1 - x0) + 12, (y1 - y0) + 12
        box_im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(box_im).rounded_rectangle([6, 6, bw - 7, bh - 7], radius=12, fill=(34, 197, 94, 255), outline=(255, 255, 255, 235), width=3)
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


class PrebuiltChalkScene:
    def __init__(self, scene_spec: Dict[str, Any], cache_dir: Path) -> None:
        self.spec = scene_spec
        self.visual = str(scene_spec["visual"])
        self.layout = str(scene_spec.get("layout", "rows"))
        self.is_checklist = bool(scene_spec.get("is_checklist", False))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.logos: List[str] = list(scene_spec.get("logos", []))
        self.has_prof = bool(scene_spec.get("has_prof", False))
        self.show_arrows = bool(scene_spec.get("show_arrows", False))

        badge_im = render_khmer_png(str(scene_spec.get("badge", "CHALKBOARD • EP 12")), 22, 900, "#10241D", cache_dir, "left", 0, "Battambang-Black")
        self.badge_rgba = np.array(badge_im, dtype=np.uint8)

        head_im = render_khmer_png(str(scene_spec["header"]), 46, SAFE_W - 240, CHALK_WHITE_HEX, cache_dir, "left", 1, "Battambang-Black")
        if head_im.height > 88:
            sc = 88.0 / head_im.height
            head_im = head_im.resize((max(1, int(head_im.width * sc)), 88), Image.Resampling.LANCZOS)
        self.header_rgba = np.array(head_im, dtype=np.uint8)

        self.badge_y = SAFE_Y0 + 2
        self.badge_h = self.badge_rgba.shape[0] + 14
        self.header_y = self.badge_y + self.badge_h + 10
        self.ul_y = self.header_y + self.header_rgba.shape[0] + 10

        sub_txt = str(scene_spec.get("subhead", ""))
        self.sub_rgba = np.array(render_khmer_png(sub_txt, 24, SAFE_W - 40, CHALK_YELLOW_HEX, cache_dir, "left", 0, "Battambang-Bold"), dtype=np.uint8) if sub_txt else None
        content_y0 = self.ul_y + 18 + (self.sub_rgba.shape[0] + 14 if self.sub_rgba is not None else 0)
        content_y1 = SAFE_Y1 - 6

        cards_x0 = SAFE_X0
        if self.has_prof:
            self.prof_box = (SAFE_X0, content_y0 + 10, 340, content_y1 - content_y0 - 20)
            cards_x0 = SAFE_X0 + 372
        else:
            self.prof_box = None

        cards_w = SAFE_X1 - cards_x0
        items: List[Dict[str, Any]] = scene_spec["items"]
        n = len(items)
        self.cards: List[ChalkCard] = []

        if self.layout == "grid_2x2" and n == 4:
            cw = (cards_w - 28) // 2
            ch = (content_y1 - content_y0 - 24) // 2
            for idx, it in enumerate(items):
                cx = cards_x0 + (idx % 2) * (cw + 28)
                cy = content_y0 + (idx // 2) * (ch + 24)
                self.cards.append(ChalkCard(it, idx, cx, cy, cw, ch, self.is_checklist, self.completion_mode, cache_dir))
        elif self.layout == "three_col" and n == 3:
            cw = (cards_w - 48) // 3
            ch = content_y1 - content_y0 - 14
            for idx, it in enumerate(items):
                cx = cards_x0 + idx * (cw + 24)
                cy = content_y0 + 8
                self.cards.append(ChalkCard(it, idx, cx, cy, cw, ch, self.is_checklist, self.completion_mode, cache_dir))
        else:
            gap = 20
            ch = min(330, (content_y1 - content_y0 - gap * (n - 1)) // max(1, n))
            tot_h = ch * n + gap * (n - 1)
            sy0 = content_y0 + max(0, (content_y1 - content_y0 - tot_h) // 2)
            for idx, it in enumerate(items):
                cy = sy0 + idx * (ch + gap)
                self.cards.append(ChalkCard(it, idx, cards_x0, cy, cards_w, ch, self.is_checklist, self.completion_mode, cache_dir))

        prof_label = str(scene_spec.get("prof_label", "CHALKBOARD LAB"))
        prof_sub = str(scene_spec.get("prof_sub", "SYSTEM DESIGN"))
        self.prof_label_rgba = np.array(render_khmer_png(prof_label, 23, 320, CHALK_YELLOW_HEX, cache_dir, "center", 0, "Battambang-Black"), dtype=np.uint8)
        self.prof_sub_rgba = np.array(render_khmer_png(prof_sub, 17, 320, CHALK_MINT_HEX, cache_dir, "center", 0, "Battambang-Bold"), dtype=np.uint8)

    def render_frame(
        self,
        base_bg: np.ndarray,
        watermark_rgba: np.ndarray,
        local_t: float,
        focus_timeline: List[Dict[str, Any]],
        global_t: float,
    ) -> np.ndarray:
        frame = base_bg.copy()
        ent = ease_out_cubic(local_t / 0.30)
        dy_ent = int((1.0 - ent) * 14)

        # 1. Chalk Pill + Top-Right Tech Logos (strictly clear of corner watermark!)
        pw, ph = self.badge_rgba.shape[1] + 36, self.badge_h
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pill_im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=10, fill=CHALK_YELLOW + (255,), outline=CHALK_WHITE + (220,), width=2)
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

        # 2. Chalk Headline & Dual-Color Underline
        paste_rgba_np(frame, self.header_rgba, SAFE_X0, self.header_y + dy_ent, opacity=ent)
        ul_w = int(420 * ease_out_cubic(local_t / 0.45))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 2, self.ul_y + dy_ent), (SAFE_X0 + ul_w, self.ul_y + dy_ent), CHALK_YELLOW, 5, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + ul_w + 16, self.ul_y + dy_ent), (SAFE_X0 + ul_w + 72, self.ul_y + dy_ent), CHALK_CYAN, 5, cv2.LINE_AA)

        if self.sub_rgba is not None:
            paste_rgba_np(frame, self.sub_rgba, SAFE_X0, self.ul_y + 16 + dy_ent, opacity=ent)

        # Optional chalk arrows connecting stacked/column cards
        if self.show_arrows and len(self.cards) >= 2:
            for i in range(len(self.cards) - 1):
                c1, c2 = self.cards[i], self.cards[i + 1]
                if self.layout == "three_col":
                    p1 = (c1.x + c1.w - 4, c1.y + c1.h // 2)
                    p2 = (c2.x + 4, c2.y + c2.h // 2)
                else:
                    p1 = (c1.x + c1.w // 2, c1.y + c1.h - 4)
                    p2 = (c2.x + c2.w // 2, c2.y + 4)
                cv2.arrowedLine(frame, p1, p2, CHALK_MINT, 4, cv2.LINE_AA, tipLength=0.28)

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

        # 3. Left Classroom Chalkboard Presenter Box
        if self.prof_box is not None:
            px, py, pw_b, ph_b = self.prof_box
            p_im = Image.new("RGBA", (pw_b, ph_b), (0, 0, 0, 0))
            pd = ImageDraw.Draw(p_im)
            pd.rounded_rectangle([0, 0, pw_b - 1, ph_b - 1], radius=22, fill=(14, 32, 25, 240), outline=CHALK_YELLOW + (220,), width=3)
            pd.rounded_rectangle([5, 5, pw_b - 6, ph_b - 6], radius=18, outline=CHALK_WHITE + (75,), width=1)
            paste_rgba_np(frame, np.array(p_im, dtype=np.uint8), px, py, opacity=ent)

            pose_sr = "celebrate" if self.visual == "cb_outro_next13" else ("teach" if active_speaker == "senior" else "listen")
            pose_jr = "celebrate" if self.visual == "cb_outro_next13" else ("panic" if active_speaker == "junior" else "listen")
            draw_chalk_characters(frame, px + pw_b // 2 - 62, py + ph_b // 2 - 20, 1.05, "senior", global_t, pose=pose_sr)
            draw_chalk_characters(frame, px + pw_b // 2 + 62, py + ph_b // 2 + 12, 0.92, "junior", global_t + 0.7, pose=pose_jr)

            paste_rgba_np(frame, self.prof_label_rgba, px + (pw_b - self.prof_label_rgba.shape[1]) // 2, py + ph_b - 128, opacity=ent)
            paste_rgba_np(frame, self.prof_sub_rgba, px + (pw_b - self.prof_sub_rgba.shape[1]) // 2, py + ph_b - 78, opacity=ent)

        # 4. Composite Chalk Cards (Blur -> Active Glow -> Done Checklist)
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
                    strength=unblur_p * pulse * 0.65,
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

        # 5. Top-Right Tech Time Watermark Logo (outside Safe Area SAFE_X1=1760)
        paste_rgba_np(frame, watermark_rgba, W - 26 - watermark_rgba.shape[1], 26, opacity=0.86)
        return frame
