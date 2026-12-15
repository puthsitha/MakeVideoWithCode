"""
Crime-Board Forensics Animation Engine (1920x1080 @ 30fps)
Skill Inspiration: https://vidraft-ai.com/skills/vox-style-crime-video-engine

Visual Identity (Unique to Season 2 Topic #11):
- Warm dark textured detective corkboard backdrop with overhead lamp spotlight,
  wooden outer frame trim, 3D brass/crimson pushpins, red investigation yarn,
  and aged Manila paper (#F6EBD4) + Dark Forensics Terminal (#141923) evidence cards
- Top-Right Tech Time Watermark Logo (tight-cropped assets/logos/tech/tech_time_transparent.png)
- Strict Safe Area (X: 160..1760, Y: 96..984), NO top chapter bar, NO bottom visualizer,
  NO burned-in subtitles
- Voice-Synced Blur-Reveal on not-yet-described evidence cards + Cached Active Glow +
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

# Strict Safe Area
SAFE_X0 = 160
SAFE_X1 = 1760
SAFE_W = SAFE_X1 - SAFE_X0  # 1600
SAFE_Y0 = 96
SAFE_Y1 = 984
SAFE_H = SAFE_Y1 - SAFE_Y0  # 888

# Crime-Board Color Palette
CORK_DARK = (33, 24, 19)
MANILA_BG = (246, 235, 212)
MANILA_DONE = (229, 216, 191)
MANILA_INK = (26, 22, 20)
MANILA_INK_HEX = "#1A1614"
MANILA_SUB_HEX = "#473D35"

TERM_BG = (20, 25, 35)
TERM_BORDER = (56, 70, 92)
CRIMSON = (220, 38, 38)
CRIMSON_HEX = "#EF4444"
AMBER = (245, 158, 11)
AMBER_HEX = "#FBBF24"
EMERALD = (22, 163, 74)
EMERALD_HEX = "#34D399"
YARN_RED = (185, 28, 28)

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
    # Battambang on macOS CoreText drops final 'វ' after 'ៀ' (e.g., ភ្ញៀវ -> ភ្ញៀ).
    # Automatically fall back to KhmerMN-Bold when 'ៀវ' appears so all glyphs render intact.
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


def load_watermark(width: int = 176) -> np.ndarray:
    """Tight-crop and resize the Tech Time transparent logo for crisp top-right branding."""
    im = Image.open(WATERMARK_PATH).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    new_h = max(1, int(round(im.height * (width / float(im.width)))))
    im = im.resize((width, new_h), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.uint8)


def build_corkboard_bg() -> np.ndarray:
    """Build procedural 1920x1080 Crime-Board Forensics dark corkboard backdrop."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = xx / float(W), yy / float(H)

    rng = np.random.default_rng(202711)
    # Multi-scale warm cork grain
    fine = rng.normal(0.0, 4.5, (H, W)).astype(np.float32)
    coarse = cv2.resize(rng.normal(0.0, 5.0, (H // 6, W // 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    grain = (fine * 0.55 + coarse * 0.45)[..., None]

    # Overhead detective desk-lamp radial spotlight centered slightly upper-middle
    lamp = np.exp(-((nx - 0.50) ** 2 / 0.24 + (ny - 0.36) ** 2 / 0.32))
    vignette = 1.0 - 0.48 * (((nx - 0.5) * 1.45) ** 2 + ((ny - 0.5) * 1.35) ** 2)
    vignette = np.clip(vignette, 0.35, 1.05)

    r = (32.0 + 30.0 * lamp) * vignette
    g = (23.0 + 21.0 * lamp) * vignette
    b = (18.0 + 15.0 * lamp) * vignette
    bg = np.stack([r, g, b], axis=-1) + grain

    # Subtle detective grid hairlines
    grid = ((yy.astype(np.int32) % 90 == 0) | (xx.astype(np.int32) % 90 == 0))
    bg[grid] += np.array([4.0, 3.0, 2.0], dtype=np.float32)

    # Dark walnut wood corkboard frame border on extreme perimeter (width=22px, well outside Safe Area)
    bg[:22, :] = np.array([22.0, 15.0, 11.0], dtype=np.float32)
    bg[H - 22:, :] = np.array([22.0, 15.0, 11.0], dtype=np.float32)
    bg[:, :22] = np.array([22.0, 15.0, 11.0], dtype=np.float32)
    bg[:, W - 22:] = np.array([22.0, 15.0, 11.0], dtype=np.float32)

    out = np.clip(bg, 0, 255).astype(np.uint8)
    # Inner brass/walnut bevel trim
    cv2.rectangle(out, (22, 22), (W - 23, H - 23), (78, 56, 40), 2, cv2.LINE_AA)
    return out


def get_glow_mask(w: int, h: int, radius: int, blur_r: int = 24) -> np.ndarray:
    qw = (w // 4) * 4
    qh = (h // 4) * 4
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
    blur_r: int = 26,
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
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(roi * (1.0 - a * 0.50) + col * (a * 0.88), 0, 255).astype(np.uint8)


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
    """Detect exact horizontal strike bars directly from inked Khmer/Latin alpha pixels."""
    alpha = np.array(im.getchannel("A"))
    row_has = alpha.max(axis=1) > 40
    runs: List[Tuple[int, int]] = []
    in_run = False
    r0 = 0
    for r, has in enumerate(row_has):
        if has and not in_run:
            r0 = r
            in_run = True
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
        lx0 = base_x + int(cols[0]) - 2
        lx1 = base_x + int(cols[-1]) + 4
        row_weights = band.sum(axis=1).astype(np.float32)
        if row_weights.sum() > 0:
            cy_rel = int(np.sum(np.arange(a, b + 1, dtype=np.float32) * row_weights) / row_weights.sum())
        else:
            cy_rel = (a + b) // 2
        lines.append((lx0, lx1, base_y + cy_rel))
    return lines


def draw_pushpin(draw: ImageDraw.ImageDraw, cx: int, cy: int, color: Tuple[int, int, int]) -> None:
    """Draw a 3D tack/pushpin with subtle shadow at top of pinned evidence."""
    draw.ellipse([cx - 8, cy - 4, cx + 14, cy + 16], fill=(12, 8, 6, 175))
    draw.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=color + (255,), outline=(255, 248, 235, 210), width=2)
    draw.ellipse([cx - 6, cy - 7, cx - 1, cy - 2], fill=(255, 255, 255, 190))


def draw_detective_stickman(
    frame_rgb: np.ndarray,
    cx: int,
    cy: int,
    scale: float,
    role: str,
    t: float,
    pose: str = "investigate",
) -> None:
    """Draw expressive detective stickman figures matching our Crime-Board theme."""
    bob = int(math.sin(t * 3.4) * 5 * scale)
    wave = int(math.sin(t * 5.0) * 14 * scale)
    hx, hy = cx, int(cy - 54 * scale) + bob
    r = int(22 * scale)
    lw = max(4, int(6 * scale))

    if role == "senior":
        col = (246, 235, 212)  # Warm Manila ivory chalk/outline
        hat_col = (245, 158, 11)  # Amber detective fedora accent
    else:
        col = (248, 113, 113)  # Crimson/coral panic junior
        hat_col = None

    # Head
    cv2.circle(frame_rgb, (hx, hy), r, (24, 18, 15), -1, cv2.LINE_AA)
    cv2.circle(frame_rgb, (hx, hy), r, col, lw, cv2.LINE_AA)

    # Detective fedora hat for Senior
    if hat_col is not None:
        cv2.line(frame_rgb, (hx - int(32 * scale), hy - r + 2), (hx + int(32 * scale), hy - r + 2), hat_col, max(4, int(6 * scale)), cv2.LINE_AA)
        pts = np.array([
            [hx - int(18 * scale), hy - r + 2],
            [hx - int(12 * scale), hy - r - int(16 * scale)],
            [hx + int(12 * scale), hy - r - int(16 * scale)],
            [hx + int(18 * scale), hy - r + 2],
        ], dtype=np.int32)
        cv2.fillPoly(frame_rgb, [pts], hat_col, cv2.LINE_AA)

    neck_y = hy + r
    hip_y = neck_y + int(56 * scale)
    cv2.line(frame_rgb, (hx, neck_y), (hx, hip_y), col, lw, cv2.LINE_AA)

    sh_y = neck_y + int(14 * scale)
    if pose == "panic":
        cv2.line(frame_rgb, (hx, sh_y), (hx - int(36 * scale), sh_y - int(26 * scale) + wave // 2), col, lw, cv2.LINE_AA)
        cv2.line(frame_rgb, (hx, sh_y), (hx + int(36 * scale), sh_y - int(26 * scale) - wave // 2), col, lw, cv2.LINE_AA)
    elif pose == "celebrate":
        cv2.line(frame_rgb, (hx, sh_y), (hx - int(38 * scale), sh_y - int(30 * scale) - wave // 2), col, lw, cv2.LINE_AA)
        cv2.line(frame_rgb, (hx, sh_y), (hx + int(38 * scale), sh_y - int(30 * scale) + wave // 2), col, lw, cv2.LINE_AA)
    else:
        cv2.line(frame_rgb, (hx, sh_y), (hx - int(30 * scale), sh_y + int(24 * scale)), col, lw, cv2.LINE_AA)
        cv2.line(frame_rgb, (hx, sh_y), (hx + int(42 * scale), sh_y - int(8 * scale) + wave // 2), col, lw, cv2.LINE_AA)

    cv2.line(frame_rgb, (hx, hip_y), (hx - int(22 * scale), hip_y + int(44 * scale)), col, lw, cv2.LINE_AA)
    cv2.line(frame_rgb, (hx, hip_y), (hx + int(22 * scale), hip_y + int(44 * scale)), col, lw, cv2.LINE_AA)


class EvidenceCard:
    """Pre-rendered sharp + blurred Crime-Board Evidence / Manila Case Card."""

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
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.radius = 22
        self.is_checklist = is_checklist
        self.completion_mode = completion_mode
        self.variant = str(item.get("variant", "manila"))  # "manila" | "terminal"
        self.accent_rgb: Tuple[int, int, int] = item.get("accent", CRIMSON if self.variant == "terminal" else AMBER)
        self.checkbox_rect: Optional[Tuple[int, int, int, int]] = None
        self.strike_lines: List[Tuple[int, int, int]] = []
        self.pin_cx = w // 2
        self.pin_cy = 18

        self.sharp_active_rgba, self.sharp_done_rgba, self.blurred_rgba = self._build_buffers(item, cache_dir)

    def _build_buffers(self, item: Dict[str, Any], cache_dir: Path) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        w, h = self.w, self.h
        pad = 14
        is_term = (self.variant == "terminal")
        bg_active = TERM_BG if is_term else MANILA_BG
        bg_done = (15, 19, 28) if is_term else MANILA_DONE
        title_hex = "#F8FAFC" if is_term else MANILA_INK_HEX
        body_hex = "#CBD5E1" if is_term else MANILA_SUB_HEX
        kicker_hex = AMBER_HEX if is_term else "#B91C1C"
        border_idle = TERM_BORDER if is_term else (164, 146, 118)
        shadow_flag = 1 if is_term else 0

        use_checkbox = self.is_checklist and self.completion_mode == "checkbox"
        tag_str = str(item.get("tag", ""))
        wide_tag = (not use_checkbox) and len(tag_str) >= 3
        left_col = 104 if wide_tag else (82 if (use_checkbox or tag_str) else 22)

        logo_name = item.get("logo")
        logo_im = load_logo(logo_name, 74) if logo_name else None
        stamp_str = str(item.get("stamp", ""))
        right_pad = 108 if logo_im is not None else (210 if stamp_str else 32)

        text_x = pad + left_col + 14
        text_max_w = max(240, w - text_x - pad - right_pad)

        # Adaptive typography sizing so card text never overflows vertically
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

        kicker_im = render_khmer_png(kicker_txt, 21, text_max_w, kicker_hex, cache_dir, "left", 0, "Battambang-Black") if kicker_txt else None
        title_im = render_khmer_png(title_txt, t_sz, text_max_w, title_hex, cache_dir, "left", shadow_flag, "Battambang-Black")
        body_im = render_khmer_png(body_txt, b_sz, text_max_w, body_hex, cache_dir, "left", 0, "Battambang-Bold") if body_txt else None
        code_im = render_khmer_png(code_txt, 21, text_max_w - 24, "#FCA5A5" if is_term else "#991B1B", cache_dir, "left", 0, "Battambang-Bold") if code_txt else None

        avail_h = h - pad * 2 - 42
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

        cy = pad + 22 + max(4, (avail_h - total_th) // 2)

        def render_variant(is_active: bool, is_done: bool) -> Image.Image:
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            x0, y0, x1, y1 = pad, pad + 6, w - pad - 1, h - pad - 1
            bg = bg_done if is_done else bg_active
            bcol = self.accent_rgb if is_active else (EMERALD if (is_done and self.is_checklist) else border_idle)
            bw = 4 if is_active else 3

            # Hard physical evidence-paper drop shadow on corkboard
            d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], radius=self.radius, fill=(10, 6, 4, 175))
            d.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=bg + (255,), outline=bcol + (255,), width=bw)

            if is_active:
                d.rounded_rectangle([x0 + 3, y0 + 22, x0 + 11, y1 - 22], radius=4, fill=self.accent_rgb + (255,))

            # Left column: Checkbox or Tag pill
            mid_y = (y0 + y1) // 2
            if use_checkbox:
                bx0, by0 = x0 + 24, mid_y - 24
                bx1, by1 = bx0 + 48, by0 + 48
                self.checkbox_rect = (bx0, by0, bx1, by1)
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=bg + (255,), outline=(self.accent_rgb if is_active else border_idle) + (255,), width=4)
            elif tag_str:
                pw_t = 94 if wide_tag else 60
                ph_t = 48
                bx0, by0 = x0 + 18, mid_y - ph_t // 2
                bx1, by1 = bx0 + pw_t, by0 + ph_t
                pcol = self.accent_rgb if is_active else (EMERALD if (is_done and self.is_checklist) else (38, 48, 66) if is_term else (64, 52, 42))
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=pcol + (255,))
                t_fs = 18 if len(tag_str) >= 4 else (20 if len(tag_str) == 3 else 23)
                # Use generous max_width=400 so single-word tags NEVER wrap inside the pill!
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
                cfill = (12, 16, 24, 255) if is_term else (42, 34, 28, 255)
                d.rounded_rectangle([cx_box0, cy_box0, cx_box1, cy_box1], radius=10, fill=cfill, outline=(90, 75, 62, 200), width=2)
                c_txt_col = render_khmer_png(code_txt, 21, text_max_w - 24, "#FCA5A5", cache_dir, "left", 0, "Battambang-Bold")
                if c_txt_col.width > (cx_box1 - cx_box0 - 20):
                    sc_c = (cx_box1 - cx_box0 - 20) / float(c_txt_col.width)
                    c_txt_col = c_txt_col.resize((max(1, int(c_txt_col.width * sc_c)), max(1, int(c_txt_col.height * sc_c))), Image.Resampling.LANCZOS)
                im.alpha_composite(c_txt_col, (cx_box0 + 12, cy_box0 + (code_box_h - c_txt_col.height) // 2))

            # Optional evidence rubber stamp inside card top-right when active/done
            stamp = str(item.get("stamp", ""))
            if stamp and (is_active or is_done):
                st_col = EMERALD_HEX if stamp in ("SOLVED", "PASS", "SAFE", "WIN") else CRIMSON_HEX
                st_rgb = EMERALD if stamp in ("SOLVED", "PASS", "SAFE", "WIN") else CRIMSON
                st_im = render_khmer_png(stamp, 19, 420, st_col, cache_dir, "center", 0, "Battambang-Black")
                sw, sh = st_im.width + 24, st_im.height + 10
                sx0, sy0 = x1 - 20 - sw, y0 + 14
                d.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=8, fill=bg + (255,), outline=st_rgb + (240,), width=3)
                im.alpha_composite(st_im, (sx0 + 12, sy0 + 5))

            # Red/brass 3D pushpin at top center of every card
            draw_pushpin(d, self.pin_cx, self.pin_cy, CRIMSON if is_term else AMBER)

            if is_active and not self.strike_lines:
                self.strike_lines.extend(_detect_text_strike_lines(title_im, text_x, title_y))
                if body_im is not None:
                    self.strike_lines.extend(_detect_text_strike_lines(body_im, text_x, body_y))

            return im

        im_active = render_variant(is_active=True, is_done=False)
        im_done = render_variant(is_active=False, is_done=True)

        if self.is_checklist and self.completion_mode == "strikethrough":
            arr_done = np.array(im_done, dtype=np.float32)
            bg_arr = np.array(bg_done, dtype=np.float32)[None, None, :]
            mask_in = np.zeros((h, w), dtype=np.float32)
            mask_in[pad + 14 : h - pad - 8, pad + 8 : w - pad - 8] = 1.0
            arr_done[..., :3] = arr_done[..., :3] * (1.0 - 0.30 * mask_in[..., None]) + bg_arr * (0.30 * mask_in[..., None])
            im_done = Image.fromarray(np.clip(arr_done, 0, 255).astype(np.uint8), mode="RGBA")

        # Strongly Gaussian-blurred upcoming evidence card (`sigma=13.0`) inside frosted evidence folder
        arr_sharp = np.array(render_variant(is_active=False, is_done=False), dtype=np.uint8)
        blurred_rgb = cv2.GaussianBlur(arr_sharp[..., :3], (0, 0), sigmaX=13.5, sigmaY=13.5)

        im_shell = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(im_shell)
        x0, y0, x1, y1 = pad, pad + 6, w - pad - 1, h - pad - 1
        d_b.rounded_rectangle([x0 + 5, y0 + 7, x1 + 5, y1 + 7], radius=self.radius, fill=(10, 6, 4, 150))
        d_b.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=bg_done + (255,), outline=border_idle + (255,), width=2)

        inner_mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(inner_mask).rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=max(4, self.radius - 4), fill=255)
        inner_m = (np.array(inner_mask, dtype=np.float32) / 255.0)[..., None]

        shell_np = np.array(im_shell, dtype=np.float32)
        veil = np.array((24, 30, 42) if is_term else (232, 220, 198), dtype=np.float32)[None, None, :]
        mixed = blurred_rgb.astype(np.float32) * 0.65 + veil * 0.35
        shell_np[..., :3] = shell_np[..., :3] * (1.0 - inner_m * 0.90) + mixed * (inner_m * 0.90)
        im_blurred = Image.fromarray(np.clip(shell_np, 0, 255).astype(np.uint8), mode="RGBA")

        # Draw pin + crisp "LOCKED •••" single-line pill on blurred upcoming evidence
        d_top = ImageDraw.Draw(im_blurred)
        draw_pushpin(d_top, self.pin_cx, self.pin_cy, (120, 108, 96))
        c_im = render_khmer_png("LOCKED •••", 18, 400, "#FCA5A5", cache_dir, "center", 0, "Battambang-Black")
        pw, ph = c_im.width + 36, c_im.height + 14
        px0 = x1 - pw - 24
        py0 = (y0 + y1 - ph) // 2
        d_top.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=(28, 22, 18, 232), outline=CRIMSON + (225,), width=2)
        im_blurred.alpha_composite(c_im, (px0 + (pw - c_im.width) // 2, py0 + (ph - c_im.height) // 2))

        return (
            np.array(im_active, dtype=np.uint8),
            np.array(im_done, dtype=np.uint8),
            np.array(im_blurred, dtype=np.uint8),
        )


def draw_completion_overlay(frame_rgb: np.ndarray, card: EvidenceCard, done_progress: float) -> None:
    p = ease_out_cubic(done_progress)
    if p <= 0.01:
        return
    if card.completion_mode == "strikethrough":
        s_col = CRIMSON if card.variant == "manila" else EMERALD
        n_lines = max(1, len(card.strike_lines))
        for li, (lx0, lx1, ly) in enumerate(card.strike_lines):
            sub_start = (li / n_lines) * 0.42
            sub_end = min(1.0, sub_start + 0.60)
            lp = ease_out_cubic((done_progress - sub_start) / max(0.05, sub_end - sub_start))
            if lp <= 0.01:
                continue
            gx0 = card.x + lx0
            gx1 = card.x + int(lx0 + (lx1 - lx0) * lp)
            gy = card.y + ly
            if gx1 > gx0 + 2:
                cv2.line(frame_rgb, (gx0, gy + 2), (gx1, gy + 2), (246, 235, 212) if card.variant == "manila" else (0, 0, 0), 7, cv2.LINE_AA)
                cv2.line(frame_rgb, (gx0, gy), (gx1, gy), s_col, 5, cv2.LINE_AA)
    elif card.completion_mode == "checkbox" and card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        cx = card.x + (bx0 + bx1) // 2
        cy = card.y + (by0 + by1) // 2
        half = int(((bx1 - bx0) // 2) * (0.85 + 0.18 * ease_out_back(min(1.0, done_progress * 1.4))))
        x0, y0, x1, y1 = cx - half, cy - half, cx + half, cy + half
        bw, bh = (x1 - x0) + 12, (y1 - y0) + 12
        box_im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(box_im).rounded_rectangle([6, 6, bw - 7, bh - 7], radius=12, fill=EMERALD + (255,), outline=(255, 255, 255, 230), width=3)
        paste_rgba_np(frame_rgb, np.array(box_im, dtype=np.uint8), x0 - 6, y0 - 6, opacity=min(1.0, done_progress * 3.0))

        cp = ease_out_cubic(max(0.0, (done_progress - 0.14) / 0.72))
        if cp > 0.01:
            pt1 = (cx - int(half * 0.48), cy + int(half * 0.04))
            pt2 = (cx - int(half * 0.10), cy + int(half * 0.42))
            pt3 = (cx + int(half * 0.52), cy - int(half * 0.36))
            if cp <= 0.40:
                f1 = cp / 0.40
                mid = (int(pt1[0] + (pt2[0] - pt1[0]) * f1), int(pt1[1] + (pt2[1] - pt1[1]) * f1))
                cv2.line(frame_rgb, pt1, mid, (255, 255, 255), 6, cv2.LINE_AA)
            else:
                cv2.line(frame_rgb, pt1, pt2, (255, 255, 255), 6, cv2.LINE_AA)
                f2 = (cp - 0.40) / 0.60
                end = (int(pt2[0] + (pt3[0] - pt2[0]) * f2), int(pt2[1] + (pt3[1] - pt2[1]) * f2))
                cv2.line(frame_rgb, pt2, end, (255, 255, 255), 6, cv2.LINE_AA)


class PrebuiltCrimeScene:
    """Pre-builds all cards, yarn links, headers, and detective panel for one landscape 16:9 scene."""

    def __init__(self, scene_spec: Dict[str, Any], cache_dir: Path) -> None:
        self.spec = scene_spec
        self.visual = str(scene_spec["visual"])
        self.layout = str(scene_spec.get("layout", "grid_2x2"))  # "rows" | "two_col" | "split_detective" | "grid_2x2"
        self.is_checklist = bool(scene_spec.get("is_checklist", False))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.logos: List[str] = list(scene_spec.get("logos", []))
        self.has_detective = bool(scene_spec.get("has_detective", False))

        # Top case tag + headline strictly inside Safe Area (Y: 96..226)
        case_badge = str(scene_spec.get("badge", "CASE FILE #011"))
        badge_im = render_khmer_png(case_badge, 22, 900, "#FEF3C7", cache_dir, "left", 0, "Battambang-Black")
        self.badge_rgba = np.array(badge_im, dtype=np.uint8)

        head_im = render_khmer_png(str(scene_spec["header"]), 48, SAFE_W - 260, "#F8FAFC", cache_dir, "left", 1, "Battambang-Black")
        if head_im.height > 88:
            sc = 88.0 / head_im.height
            head_im = head_im.resize((max(1, int(head_im.width * sc)), 88), Image.Resampling.LANCZOS)
        self.header_rgba = np.array(head_im, dtype=np.uint8)

        self.badge_y = SAFE_Y0 + 2
        self.badge_h = self.badge_rgba.shape[0] + 14
        self.header_y = self.badge_y + self.badge_h + 10
        self.ul_y = self.header_y + self.header_rgba.shape[0] + 10

        # Sub-caption / investigative note if provided
        sub_txt = str(scene_spec.get("subhead", ""))
        self.sub_rgba = (
            np.array(render_khmer_png(sub_txt, 24, SAFE_W - 40, "#FCD34D", cache_dir, "left", 0, "Battambang-Bold"), dtype=np.uint8)
            if sub_txt
            else None
        )
        content_y0 = self.ul_y + 18 + (self.sub_rgba.shape[0] + 14 if self.sub_rgba is not None else 0)
        content_y1 = SAFE_Y1 - 6

        # Optional detective character board on left (for Cold Open, Case Title, Real Case, Outro)
        cards_x0 = SAFE_X0
        if self.has_detective:
            self.det_box = (SAFE_X0, content_y0 + 12, 340, content_y1 - content_y0 - 24)
            cards_x0 = SAFE_X0 + 372
        else:
            self.det_box = None

        cards_w = SAFE_X1 - cards_x0
        items: List[Dict[str, Any]] = scene_spec["items"]
        n = len(items)
        self.cards: List[EvidenceCard] = []

        if self.layout == "grid_2x2" and n == 4:
            cw = (cards_w - 28) // 2
            ch = (content_y1 - content_y0 - 24) // 2
            for idx, it in enumerate(items):
                col = idx % 2
                row = idx // 2
                cx = cards_x0 + col * (cw + 28)
                cy = content_y0 + row * (ch + 24)
                self.cards.append(EvidenceCard(it, idx, cx, cy, cw, ch, self.is_checklist, self.completion_mode, cache_dir))
        elif self.layout == "three_col" and n == 3:
            cw = (cards_w - 48) // 3
            ch = content_y1 - content_y0 - 16
            for idx, it in enumerate(items):
                cx = cards_x0 + idx * (cw + 24)
                cy = content_y0 + 8
                self.cards.append(EvidenceCard(it, idx, cx, cy, cw, ch, self.is_checklist, self.completion_mode, cache_dir))
        else:
            # Clean vertical evidence stack inside remaining width
            gap = 18
            ch = min(335, (content_y1 - content_y0 - gap * (n - 1)) // max(1, n))
            tot_h = ch * n + gap * (n - 1)
            sy0 = content_y0 + max(0, (content_y1 - content_y0 - tot_h) // 2)
            for idx, it in enumerate(items):
                cy = sy0 + idx * (ch + gap)
                self.cards.append(EvidenceCard(it, idx, cards_x0, cy, cards_w, ch, self.is_checklist, self.completion_mode, cache_dir))

        # Detective label inside detective panel if present
        det_label = str(scene_spec.get("det_label", "CASE #011"))
        self.det_label_rgba = np.array(render_khmer_png(det_label, 23, 320, AMBER_HEX, cache_dir, "center", 0, "Battambang-Black"), dtype=np.uint8)
        det_sub = str(scene_spec.get("det_sub", "CRIME-BOARD FORENSICS"))
        self.det_sub_rgba = np.array(render_khmer_png(det_sub, 17, 320, "#E2E8F0", cache_dir, "center", 0, "Battambang-Bold"), dtype=np.uint8)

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

        # 1. Case File Pill + Top-Right Tech Logos (strictly inside Safe Area)
        pw = self.badge_rgba.shape[1] + 36
        ph = self.badge_h
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pill_im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=10, fill=(153, 27, 27, 255), outline=(251, 191, 36, 220), width=2)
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

        # 2. Bold Headline & Investigation Underline
        paste_rgba_np(frame, self.header_rgba, SAFE_X0, self.header_y + dy_ent, opacity=ent)
        ul_w = int(380 * ease_out_cubic(local_t / 0.45))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 2, self.ul_y + dy_ent), (SAFE_X0 + ul_w, self.ul_y + dy_ent), CRIMSON, 5, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + ul_w + 16, self.ul_y + dy_ent), (SAFE_X0 + ul_w + 68, self.ul_y + dy_ent), AMBER, 5, cv2.LINE_AA)

        if self.sub_rgba is not None:
            paste_rgba_np(frame, self.sub_rgba, SAFE_X0, self.ul_y + 16 + dy_ent, opacity=ent)

        # 3. Red Crime-Board Yarn connecting Pushpins behind cards!
        for i in range(len(self.cards) - 1):
            c1 = self.cards[i]
            c2 = self.cards[i + 1]
            p1 = (c1.x + c1.pin_cx, c1.y + c1.pin_cy)
            p2 = (c2.x + c2.pin_cx, c2.y + c2.pin_cy)
            cv2.line(frame, p1, p2, (12, 8, 6), 5, cv2.LINE_AA)
            cv2.line(frame, p1, p2, YARN_RED, 3, cv2.LINE_AA)
        if self.det_box is not None and self.cards:
            dx, dy, dw, dh = self.det_box
            p_det = (dx + dw // 2, dy + 22)
            p_first = (self.cards[0].x + self.cards[0].pin_cx, self.cards[0].y + self.cards[0].pin_cy)
            cv2.line(frame, p_det, p_first, (12, 8, 6), 5, cv2.LINE_AA)
            cv2.line(frame, p_det, p_first, YARN_RED, 3, cv2.LINE_AA)

        # Map exact spoken focus windows
        slot_windows: Dict[int, Tuple[float, float, float, str]] = {}
        active_speaker = "senior"
        for entry in focus_timeline:
            s_idx = int(entry["focus_slot"])
            ls = float(entry["local_start"])
            le = float(entry["local_end"])
            se = float(entry.get("spoken_end", le))
            spk = str(entry.get("speaker", "senior"))
            if ls <= local_t < le:
                active_speaker = spk
            if s_idx not in slot_windows:
                slot_windows[s_idx] = (ls, le, se, spk)
            else:
                os_, oe_, ose_, _ = slot_windows[s_idx]
                slot_windows[s_idx] = (min(os_, ls), max(oe_, le), max(ose_, se), spk)

        # 4. Left Detective Investigation Polaroid Panel (if enabled on this scene)
        if self.det_box is not None:
            dx, dy, dw, dh = self.det_box
            det_im = Image.new("RGBA", (dw, dh), (0, 0, 0, 0))
            dd = ImageDraw.Draw(det_im)
            dd.rounded_rectangle([6, 8, dw - 1, dh - 1], radius=22, fill=(10, 6, 4, 175))
            dd.rounded_rectangle([0, 0, dw - 7, dh - 9], radius=22, fill=(24, 19, 17, 250), outline=AMBER + (220,), width=3)
            draw_pushpin(dd, dw // 2, 20, AMBER)
            paste_rgba_np(frame, np.array(det_im, dtype=np.uint8), dx, dy, opacity=ent)

            # Draw active speaker detective stickman & calm listener
            pose_sr = "celebrate" if self.visual == "cb_outro" else ("investigate" if active_speaker == "senior" else "listen")
            pose_jr = "celebrate" if self.visual == "cb_outro" else ("panic" if active_speaker == "junior" else "listen")
            draw_detective_stickman(frame, dx + dw // 2 - 58, dy + dh // 2 - 20, 1.05, "senior", global_t, pose=pose_sr)
            draw_detective_stickman(frame, dx + dw // 2 + 64, dy + dh // 2 + 12, 0.92, "junior", global_t + 0.8, pose=pose_jr)

            paste_rgba_np(frame, self.det_label_rgba, dx + (dw - self.det_label_rgba.shape[1]) // 2, dy + dh - 128, opacity=ent)
            paste_rgba_np(frame, self.det_sub_rgba, dx + (dw - self.det_sub_rgba.shape[1]) // 2, dy + dh - 78, opacity=ent)

        # 5. Composite Evidence Cards: UPCOMING (blurred) -> ACTIVE (unblur + glow) -> DONE (strikethrough / checkbox)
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
                    card.x + 14,
                    card.y + 20,
                    card.w - 28,
                    card.h - 34,
                    card.radius,
                    card.accent_rgb,
                    strength=unblur_p * pulse * 0.72,
                    blur_r=26,
                )
                if unblur_p < 0.99:
                    paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=1.0 - unblur_p)
                paste_rgba_np(frame, card.sharp_active_rgba, card.x, card.y, opacity=unblur_p)
            else:
                done_p = min(1.0, (local_t - done_trigger_t) / 0.36)
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                if card.is_checklist:
                    draw_completion_overlay(frame, card, done_p)

        # 6. Top-Right Tech Time Watermark Logo (100% right of Safe Area SAFE_X1=1760)
        wm_x = W - 26 - watermark_rgba.shape[1]
        wm_y = 26
        paste_rgba_np(frame, watermark_rgba, wm_x, wm_y, opacity=0.86)

        return frame
