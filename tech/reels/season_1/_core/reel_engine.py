"""
High-Speed Vertical 9:16 Reels Compositor (1080x1920 @ 30fps)
Key Features:
- Strict Reels Safe Area (X: 84..948, Y: 216..1580) — clears Instagram/TikTok/Shorts UI completely
- NO top chapter bar, NO bottom visualizer, NO burned-in bottom subtitle bar
- True Gaussian Blur on not-yet-described sections (`local_t < start_t`), smoothly unblurring
  with cached rounded-rect active glow when spoken (`start_t <= local_t < done_t`)
- Randomized Checklist Completion Effects (`strikethrough` animated line-through text OR
  `checkbox` animated emerald box pop + white checkmark draw) once described (`local_t >= done_t`)
- Ordered Next-Topic Outro preview card (strictly following YouTube Season 1 order)
- Native CoreText Khmer text rendering (`bin/khmer_text_render_flex`, Battambang-Black/Bold)
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

from themes import H, W, ReelTheme, build_background, draw_stickman_badge

ROOT_DIR = Path(__file__).resolve().parents[4]
if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
from watermark import apply_watermark, prepare_watermark
KHMER_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
LOGOS_DIR = ROOT_DIR / "assets/logos"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# Strict Reels Safe Area (clears top header, bottom caption/username, right Like/Comment/Share buttons)
SAFE_X0 = 84
SAFE_X1 = 948
SAFE_W = SAFE_X1 - SAFE_X0  # 864 px
SAFE_Y0 = 216
SAFE_Y1 = 1580
SAFE_H = SAFE_Y1 - SAFE_Y0  # 1364 px

FPS = 30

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
    """Render Khmer/mixed text via native macOS CoreText binary (stroke_width=0.0 always!)."""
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
    # Tight vertical crop preserving slight safe padding (prevents huge empty CoreText top/bottom margins)
    alpha = np.array(im.getchannel("A"))
    rows = np.where(alpha.max(axis=1) > 8)[0]
    cols = np.where(alpha.max(axis=0) > 8)[0]
    if len(rows) > 0 and len(cols) > 0:
        y0 = max(0, int(rows[0]) - 4)
        y1 = min(im.height, int(rows[-1]) + 6)
        x0 = max(0, int(cols[0]) - 4)
        x1 = min(im.width, int(cols[-1]) + 6)
        im = im.crop((x0, y0, x1, y1))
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


def get_glow_mask(w: int, h: int, radius: int, blur_r: int) -> np.ndarray:
    """Cached soft rounded-rectangle outer glow alpha mask (float32 0..1)."""
    qw = (w // 4) * 4
    qh = (h // 4) * 4
    key = (qw, qh, radius, blur_r)
    if key in _GLOW_MASK_CACHE:
        return _GLOW_MASK_CACHE[key]
    pad = blur_r * 2
    mw, mh = qw + pad * 2, qh + pad * 2
    mask_im = Image.new("L", (mw, mh), 0)
    d = ImageDraw.Draw(mask_im)
    d.rounded_rectangle([pad, pad, pad + qw, pad + qh], radius=radius, fill=255)
    arr = np.array(mask_im, dtype=np.float32) / 255.0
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
    """Fast ROI-only additive/alpha glow behind an active card."""
    if strength <= 0.01:
        return
    mask = get_glow_mask(w, h, radius, blur_r)
    pad = blur_r * 2
    gx0 = x - pad
    gy0 = y - pad
    mh, mw = mask.shape
    gx1 = gx0 + mw
    gy1 = gy0 + mh

    cx0 = max(0, gx0)
    cy0 = max(0, gy0)
    cx1 = min(W, gx1)
    cy1 = min(H, gy1)
    if cx1 <= cx0 or cy1 <= cy0:
        return

    mx0 = cx0 - gx0
    my0 = cy0 - gy0
    mx1 = mx0 + (cx1 - cx0)
    my1 = my0 + (cy1 - cy0)

    a = (mask[my0:my1, mx0:mx1] * strength)[..., None]
    roi = canvas_rgb[cy0:cy1, cx0:cx1].astype(np.float32)
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    blended = roi * (1.0 - a * 0.55) + col * (a * 0.85)
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(blended, 0, 255).astype(np.uint8)


def paste_rgba_np(dst_rgb: np.ndarray, src_rgba: np.ndarray, x: int, y: int, opacity: float = 1.0) -> None:
    """Fast ROI alpha-composite of an RGBA uint8 numpy array onto an RGB uint8 canvas."""
    if opacity <= 0.005:
        return
    sh, sw = src_rgba.shape[:2]
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + sw)
    y1 = min(H, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0 = x0 - x
    sy0 = y0 - y
    sx1 = sx0 + (x1 - x0)
    sy1 = sy0 + (y1 - y0)

    patch = src_rgba[sy0:sy1, sx0:sx1]
    alpha = (patch[..., 3:4].astype(np.float32) / 255.0) * opacity
    roi = dst_rgb[y0:y1, x0:x1].astype(np.float32)
    fg = patch[..., :3].astype(np.float32)
    dst_rgb[y0:y1, x0:x1] = np.clip(roi * (1.0 - alpha) + fg * alpha, 0, 255).astype(np.uint8)


def _draw_themed_card_shell(
    draw: ImageDraw.ImageDraw,
    w: int,
    h: int,
    radius: int,
    theme: ReelTheme,
    bg_rgb: Tuple[int, int, int],
    border_rgb: Tuple[int, int, int],
    border_w: int = 3,
    is_active: bool = False,
) -> None:
    """Draw the card container matching the episode's distinct visual grammar."""
    pad = 10
    x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1

    if theme.card_style == "comic":
        # Neo-brutalist solid hard drop shadow + thick 4px ink border
        draw.rounded_rectangle([x0 + 8, y0 + 8, x1 + 8, y1 + 8], radius=radius, fill=(18, 18, 22, 255))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg_rgb + (255,), outline=border_rgb + (255,), width=4)
    elif theme.card_style == "vox":
        # Cut-paper editorial card with crisp bottom drop shadow & yellow/accent top strip
        draw.rounded_rectangle([x0 + 5, y0 + 6, x1 + 5, y1 + 6], radius=radius, fill=(196, 190, 178, 220))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg_rgb + (255,), outline=border_rgb + (255,), width=border_w)
        strip_col = (255, 242, 0, 255) if is_active else theme.accent + (255,)
        draw.rectangle([x0 + 18, y0 + 2, x0 + 150, y0 + 10], fill=strip_col)
    elif theme.card_style == "whiteboard":
        # Hand-sketched dry-erase whiteboard double-stroke card
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg_rgb + (255,), outline=border_rgb + (255,), width=border_w)
        draw.rounded_rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], radius=max(4, radius - 3), outline=theme.accent + (90,), width=1)
    elif theme.card_style == "kraft":
        # Sunlit kraft sketchbook card with warm ink double-border
        draw.rounded_rectangle([x0 + 4, y0 + 5, x1 + 4, y1 + 5], radius=radius, fill=(184, 168, 144, 180))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg_rgb + (255,), outline=border_rgb + (255,), width=3)
    elif theme.card_style == "diorama":
        # 3D beveled glassmorphic slab
        draw.rounded_rectangle([x0, y0 + 6, x1, y1 + 6], radius=radius, fill=(8, 5, 18, 220))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg_rgb + (248,), outline=border_rgb + (255,), width=border_w)
        # Top specular bevel highlight
        draw.line([(x0 + radius, y0 + 2), (x1 - radius, y0 + 2)], fill=(255, 255, 255, 85), width=2)
    else:
        # glass / doc / ink clean studio card
        sh_col = (0, 0, 0, 120) if theme.is_dark else (180, 174, 162, 140)
        draw.rounded_rectangle([x0 + 3, y0 + 5, x1 + 3, y1 + 5], radius=radius, fill=sh_col)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg_rgb + (252,), outline=border_rgb + (255,), width=border_w)


def _detect_text_strike_lines(im: Image.Image, base_x: int, base_y: int) -> List[Tuple[int, int, int]]:
    """Detect exact per-line horizontal strike bars from the actual inked alpha pixels of a rendered Khmer PNG."""
    alpha = np.array(im.getchannel("A"))
    row_has = alpha.max(axis=1) > 40
    # Find contiguous non-empty row runs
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
    # Merge small vertical gaps (< 10px) so Khmer upper vowels & subscripts stay grouped with their base line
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
        # Center of mass weighted vertically so Khmer subscripts don't drag the strike line too low
        row_weights = band.sum(axis=1).astype(np.float32)
        if row_weights.sum() > 0:
            cy_rel = int(np.sum(np.arange(a, b + 1, dtype=np.float32) * row_weights) / row_weights.sum())
        else:
            cy_rel = (a + b) // 2
        lines.append((lx0, lx1, base_y + cy_rel))
    return lines


class PrebuiltCard:
    """Pre-rendered sharp + blurred card buffers & exact text coordinates for fast 30fps compositing."""

    def __init__(
        self,
        item: Dict[str, Any],
        slot_idx: int,
        x: int,
        y: int,
        w: int,
        h: int,
        theme: ReelTheme,
        is_checklist: bool,
        completion_mode: str,
        cache_dir: Path,
    ) -> None:
        self.slot_idx = slot_idx
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.radius = 24
        self.is_checklist = is_checklist
        self.completion_mode = completion_mode
        self.badge_accent = item.get("accent_override", theme.accent)
        self.checkbox_rect: Optional[Tuple[int, int, int, int]] = None
        self.strike_lines: List[Tuple[int, int, int]] = []  # (x0, x1, y_mid) in card-local coords

        # Build sharp active card & sharp settled/done card
        self.sharp_active_rgba, self.sharp_done_rgba, self.blurred_rgba = self._build_buffers(
            item, theme, cache_dir
        )

    def _build_buffers(
        self,
        item: Dict[str, Any],
        theme: ReelTheme,
        cache_dir: Path,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        w, h = self.w, self.h
        pad = 10

        # Layout inside card
        use_checkbox = self.is_checklist and self.completion_mode == "checkbox"
        tag_str_raw = str(item.get("tag", ""))
        wide_tag = (not use_checkbox) and len(tag_str_raw) >= 3
        left_col_w = 104 if wide_tag else (82 if (use_checkbox or tag_str_raw) else 24)
        logo_name = item.get("logo")
        logo_im = load_logo(logo_name, 66) if logo_name else None
        right_pad = 96 if logo_im is not None else 28

        text_x = pad + left_col_w + 14
        text_max_w = max(240, w - text_x - pad - right_pad)

        # Adaptive font sizes based on card height so text NEVER clips!
        if h >= 360:
            title_sz, body_sz = 40, 29
        elif h >= 270:
            title_sz, body_sz = 36, 26
        else:
            title_sz, body_sz = 33, 24

        shadow_flag = 1 if theme.is_dark else 0
        title_text = str(item.get("title", ""))
        body_text = str(item.get("body", ""))
        kicker_text = str(item.get("kicker", ""))

        kicker_im = (
            render_khmer_png(kicker_text, 22, text_max_w, theme.accent_hex, cache_dir, "left", 0, "Battambang-Bold")
            if kicker_text
            else None
        )
        title_im = render_khmer_png(
            title_text, title_sz, text_max_w, theme.text_primary_hex, cache_dir, "left", shadow_flag, "Battambang-Black"
        )
        body_im = (
            render_khmer_png(
                body_text, body_sz, text_max_w, theme.text_secondary_hex, cache_dir, "left", 0, "Battambang-Bold"
            )
            if body_text
            else None
        )

        # Auto-shrink body/title slightly if combined height exceeds card interior
        avail_h = h - pad * 2 - 34
        gap1 = 8 if kicker_im else 0
        gap2 = 10 if body_im else 0
        total_th = (kicker_im.height if kicker_im else 0) + gap1 + title_im.height + gap2 + (body_im.height if body_im else 0)
        if total_th > avail_h:
            scale_f = max(0.74, avail_h / float(total_th))
            if kicker_im:
                kicker_im = kicker_im.resize((max(1, int(kicker_im.width * scale_f)), max(1, int(kicker_im.height * scale_f))), Image.Resampling.LANCZOS)
            title_im = title_im.resize((max(1, int(title_im.width * scale_f)), max(1, int(title_im.height * scale_f))), Image.Resampling.LANCZOS)
            if body_im:
                body_im = body_im.resize((max(1, int(body_im.width * scale_f)), max(1, int(body_im.height * scale_f))), Image.Resampling.LANCZOS)
            total_th = (kicker_im.height if kicker_im else 0) + gap1 + title_im.height + gap2 + (body_im.height if body_im else 0)

        cy = pad + max(16, (h - pad * 2 - total_th) // 2)

        def render_variant(is_active: bool, is_done: bool) -> Image.Image:
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            draw = ImageDraw.Draw(im)
            bg = theme.card_bg_done if is_done else theme.card_bg
            bcol = self.badge_accent if is_active else (theme.done_color if (is_done and self.is_checklist) else theme.card_border)
            bw = 4 if is_active else 3
            _draw_themed_card_shell(draw, w, h, self.radius, theme, bg, bcol, border_w=bw, is_active=is_active)

            # Left accent bar on active card
            if is_active:
                draw.rounded_rectangle([pad + 2, pad + 18, pad + 10, h - pad - 18], radius=4, fill=self.badge_accent + (255,))

            # Left column: either Checkbox slot OR Number/Tag pill
            mid_y = h // 2
            if use_checkbox:
                bx0, by0 = pad + 26, mid_y - 24
                bx1, by1 = bx0 + 48, by0 + 48
                self.checkbox_rect = (bx0, by0, bx1, by1)
                box_outline = self.badge_accent if is_active else theme.card_border
                box_fill = (theme.card_bg[0], theme.card_bg[1], theme.card_bg[2], 255)
                draw.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=box_fill, outline=box_outline + (255,), width=4)
            elif item.get("tag"):
                tag_str = str(item["tag"])
                pw_t = 82 if len(tag_str) >= 3 else 56
                ph_t = 48 if len(tag_str) >= 3 else 52
                bx0, by0 = pad + 18, mid_y - ph_t // 2
                bx1, by1 = bx0 + pw_t, by0 + ph_t
                pcol = self.badge_accent if is_active else (theme.done_color if (is_done and self.is_checklist) else theme.pill_bg)
                draw.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=pcol + (255,))
                t_hex = "#FFFFFF" if (is_active or (is_done and self.is_checklist) or theme.is_dark) else theme.pill_text_hex
                t_fs = 18 if len(tag_str) >= 4 else (20 if len(tag_str) == 3 else 24)
                tag_im = render_khmer_png(tag_str, t_fs, pw_t + 24, t_hex, cache_dir, "center", 0, "Battambang-Black")
                if tag_im.width > pw_t - 10:
                    sc_t = (pw_t - 10) / float(tag_im.width)
                    tag_im = tag_im.resize((max(1, int(tag_im.width * sc_t)), max(1, int(tag_im.height * sc_t))), Image.Resampling.LANCZOS)
                im.alpha_composite(tag_im, (bx0 + (pw_t - tag_im.width) // 2, by0 + (ph_t - tag_im.height) // 2))

            # Right logo if present
            if logo_im is not None:
                lx = w - pad - 24 - logo_im.width
                ly = mid_y - logo_im.height // 2
                im.alpha_composite(logo_im, (lx, ly))

            # Text stack
            cur_y = cy
            if kicker_im is not None:
                im.alpha_composite(kicker_im, (text_x, cur_y))
                cur_y += kicker_im.height + gap1

            title_y = cur_y
            im.alpha_composite(title_im, (text_x, title_y))
            cur_y += title_im.height + gap2

            body_y = cur_y
            if body_im is not None:
                im.alpha_composite(body_im, (text_x, body_y))

            # Compute pixel-exact strike-through lines directly from inked rows of title_im & body_im
            if is_active and not self.strike_lines:
                self.strike_lines.extend(_detect_text_strike_lines(title_im, text_x, title_y))
                if body_im is not None:
                    self.strike_lines.extend(_detect_text_strike_lines(body_im, text_x, body_y))

            return im

        im_active = render_variant(is_active=True, is_done=False)
        im_done = render_variant(is_active=False, is_done=True)

        # Dim text slightly on done variant for strikethrough clarity
        if self.is_checklist and self.completion_mode == "strikethrough":
            arr_done = np.array(im_done, dtype=np.float32)
            # Softly blend interior toward card_bg_done so completed text recedes cleanly under strike line
            bg_arr = np.array(theme.card_bg_done, dtype=np.float32)[None, None, :]
            mask_in = np.zeros((h, w), dtype=np.float32)
            mask_in[pad + 6 : h - pad - 6, pad + 6 : w - pad - 6] = 1.0
            arr_done[..., :3] = arr_done[..., :3] * (1.0 - 0.34 * mask_in[..., None]) + bg_arr * (0.34 * mask_in[..., None])
            im_done = Image.fromarray(np.clip(arr_done, 0, 255).astype(np.uint8), mode="RGBA")

        # Build TRUE GAUSSIAN BLURRED upcoming card (content strongly blurred inside crisp frosted shell!)
        im_content = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        # Paste sharp card content, then Gaussian blur strongly
        arr_sharp = np.array(render_variant(is_active=False, is_done=False), dtype=np.uint8)
        # Extract interior and apply strong Gaussian blur (sigma=14.0 -> unmistakably blurred!)
        blurred_rgb = cv2.GaussianBlur(arr_sharp[..., :3], (0, 0), sigmaX=14.0, sigmaY=14.0)
        blurred_a = cv2.GaussianBlur(arr_sharp[..., 3], (0, 0), sigmaX=4.0, sigmaY=4.0)

        # Composite blurred interior inside a clean frosted card shell so borders stay sharp & modern
        im_blur_shell = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(im_blur_shell)
        _draw_themed_card_shell(d_b, w, h, self.radius, theme, theme.card_bg_done, theme.card_border, border_w=2, is_active=False)

        # Clip blurred interior strictly to inner rounded rect
        inner_mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(inner_mask).rounded_rectangle([pad + 4, pad + 4, w - pad - 5, h - pad - 5], radius=max(4, self.radius - 4), fill=255)
        inner_m = (np.array(inner_mask, dtype=np.float32) / 255.0)[..., None]

        shell_np = np.array(im_blur_shell, dtype=np.float32)
        frost_tint = np.array((24, 32, 48) if theme.is_dark else (238, 236, 232), dtype=np.float32)[None, None, :]
        # Mix blurred text/graphics with subtle frosted veil
        mixed_rgb = blurred_rgb.astype(np.float32) * 0.68 + frost_tint * 0.32
        shell_np[..., :3] = shell_np[..., :3] * (1.0 - inner_m * 0.90) + mixed_rgb * (inner_m * 0.90)
        im_blurred = Image.fromarray(np.clip(shell_np, 0, 255).astype(np.uint8), mode="RGBA")

        # Add subtle crisp frosted "locked / upcoming" pill on right side of blurred card
        d_lock = ImageDraw.Draw(im_blurred)
        pw, ph = 112, 38
        px0 = w - pad - pw - 24
        py0 = (h - ph) // 2
        pill_fill = (theme.pill_bg[0], theme.pill_bg[1], theme.pill_bg[2], 215)
        d_lock.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=19, fill=pill_fill, outline=theme.card_border + (220,), width=2)
        dot_col = theme.accent + (235,)
        for di in range(3):
            dcx = px0 + 34 + di * 22
            dcy = py0 + ph // 2
            d_lock.ellipse([dcx - 5, dcy - 5, dcx + 5, dcy + 5], fill=dot_col)

        return (
            np.array(im_active, dtype=np.uint8),
            np.array(im_done, dtype=np.uint8),
            np.array(im_blurred, dtype=np.uint8),
        )


def draw_completion_overlay(
    frame_rgb: np.ndarray,
    card: PrebuiltCard,
    theme: ReelTheme,
    done_progress: float,
) -> None:
    """
    Draw animated post-description checklist completion effect directly on frame_rgb:
    - 'strikethrough': crisp colored line-through sweeping left-to-right across the text lines
    - 'checkbox': spring-popping emerald checkbox fill + animated crisp white checkmark (✓)
    """
    p = ease_out_cubic(done_progress)
    if p <= 0.01:
        return

    if card.completion_mode == "strikethrough":
        # Draw crisp rounded strike-through bar across each text line!
        # High-contrast strike color (done_color on dark, crimson/accent or done_color on light)
        s_col = theme.done_color if theme.is_dark else theme.accent
        thickness = 6
        n_lines = max(1, len(card.strike_lines))
        for li, (lx0, lx1, ly) in enumerate(card.strike_lines):
            # Stagger multi-line sweeps slightly for organic hand-crossed feel
            sub_start = (li / n_lines) * 0.45
            sub_end = min(1.0, sub_start + 0.60)
            lp = ease_out_cubic((done_progress - sub_start) / max(0.05, sub_end - sub_start))
            if lp <= 0.01:
                continue
            gx0 = card.x + lx0
            gx1 = card.x + int(lx0 + (lx1 - lx0) * lp)
            gy = card.y + ly
            if gx1 > gx0 + 2:
                # Subtle contrast backing under strike bar
                cv2.line(frame_rgb, (gx0, gy + 2), (gx1, gy + 2), (0, 0, 0) if theme.is_dark else (255, 255, 255), thickness + 2, cv2.LINE_AA)
                cv2.line(frame_rgb, (gx0, gy), (gx1, gy), s_col, thickness, cv2.LINE_AA)

    elif card.completion_mode == "checkbox" and card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        cx = card.x + (bx0 + bx1) // 2
        cy = card.y + (by0 + by1) // 2
        half = int(((bx1 - bx0) // 2) * (0.85 + 0.18 * ease_out_back(min(1.0, done_progress * 1.4))))

        # Fill rounded checkbox with done_color (emerald)
        x0, y0, x1, y1 = cx - half, cy - half, cx + half, cy + half
        # Fast OpenCV rounded rect via small Pillow patch for anti-aliased perfection
        bw = (x1 - x0) + 12
        bh = (y1 - y0) + 12
        box_im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(box_im)
        d.rounded_rectangle([6, 6, bw - 7, bh - 7], radius=12, fill=theme.done_color + (255,), outline=(255, 255, 255, 230), width=3)
        paste_rgba_np(frame_rgb, np.array(box_im, dtype=np.uint8), x0 - 6, y0 - 6, opacity=min(1.0, done_progress * 3.0))

        # Two-stroke animated crisp white checkmark (✓)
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


class PrebuiltScene:
    """Pre-builds header text, logos, hero visuals, and all cards for one vertical Reels scene."""

    def __init__(
        self,
        scene_spec: Dict[str, Any],
        episode: Dict[str, Any],
        theme: ReelTheme,
        cache_dir: Path,
    ) -> None:
        self.spec = scene_spec
        self.scene_id = str(scene_spec["scene_id"])
        self.kind = str(scene_spec.get("kind", "checklist"))  # "hook", "checklist", "compare", "outro"
        self.is_checklist = bool(scene_spec.get("is_checklist", self.kind == "checklist"))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.motif = str(scene_spec.get("motif", episode.get("motif", "logos")))
        self.logos: List[str] = list(scene_spec.get("logos", episode.get("logos", [])))

        # Pre-render scene top pill + headline inside Safe Area (Y: 220..396)
        ep_pill_text = str(scene_spec.get("badge", f"TECH REELS • EP {episode['ep_num']:02d}"))
        self.pill_text_im = render_khmer_png(
            ep_pill_text, 24, 520, theme.pill_text_hex, cache_dir, "left", 0, "Battambang-Bold"
        )

        # Completion style micro-tag on checklist scenes (optional subtle indicator? Keep clean — no clutter!)
        shadow_h = 1 if theme.is_dark else 0
        self.header_im = render_khmer_png(
            str(scene_spec["header"]),
            44,
            SAFE_W - 12,
            theme.text_primary_hex,
            cache_dir,
            "left",
            shadow_h,
            "Battambang-Black",
        )
        # Ensure header height fits cleanly above underline & hero/cards
        if self.header_im.height > 118:
            sc = 118.0 / self.header_im.height
            self.header_im = self.header_im.resize(
                (max(1, int(self.header_im.width * sc)), 118), Image.Resampling.LANCZOS
            )

        self.header_rgba = np.array(self.header_im, dtype=np.uint8)
        self.pill_rgba = np.array(self.pill_text_im, dtype=np.uint8)

        # Compute exact header bottom dynamically so underline NEVER touches line 2 of header
        pill_h = self.pill_rgba.shape[0] + 16
        self.header_y = SAFE_Y0 + 4 + pill_h + 14
        self.ul_y = self.header_y + self.header_rgba.shape[0] + 14

        # Hero graphic zone if 2-card hook/outro scene
        items: List[Dict[str, Any]] = scene_spec["items"]
        n_items = len(items)
        self.has_hero_strip = (n_items <= 2) and (self.kind in ("hook", "outro"))
        self.hero_y = self.ul_y + 22
        self.hero_h = 188 if self.has_hero_strip else 0

        # Compute exact card stack layout strictly inside Safe Area (Y: stack_y0..1566)
        stack_y0 = (self.hero_y + self.hero_h + 22) if self.has_hero_strip else (self.ul_y + 24)
        stack_y1 = SAFE_Y1 - 14  # 1566
        avail_h = stack_y1 - stack_y0
        gap = 20 if n_items >= 4 else 24
        card_h = min(410, (avail_h - gap * (n_items - 1)) // max(1, n_items))
        total_stack_h = card_h * n_items + gap * (n_items - 1)
        start_y = stack_y0 + max(0, (avail_h - total_stack_h) // 2)

        self.cards: List[PrebuiltCard] = []
        for idx, item in enumerate(items):
            cy = start_y + idx * (card_h + gap)
            self.cards.append(
                PrebuiltCard(
                    item=item,
                    slot_idx=idx,
                    x=SAFE_X0,
                    y=cy,
                    w=SAFE_W,
                    h=card_h,
                    theme=theme,
                    is_checklist=self.is_checklist,
                    completion_mode=self.completion_mode,
                    cache_dir=cache_dir,
                )
            )

        # Pre-render hero banner text if hook/outro specifies hero_label
        hero_label = str(scene_spec.get("hero_label", ""))
        self.hero_label_rgba = (
            np.array(
                render_khmer_png(hero_label, 30, 560, theme.accent_hex, cache_dir, "left", shadow_h, "Battambang-Black"),
                dtype=np.uint8,
            )
            if hero_label
            else None
        )
        hero_sub = str(scene_spec.get("hero_sub", ""))
        self.hero_sub_rgba = (
            np.array(
                render_khmer_png(hero_sub, 23, 560, theme.text_secondary_hex, cache_dir, "left", 0, "Battambang-Bold"),
                dtype=np.uint8,
            )
            if hero_sub
            else None
        )

    def render_frame(
        self,
        base_bg: np.ndarray,
        theme: ReelTheme,
        local_t: float,
        focus_timeline: List[Dict[str, Any]],
        global_t: float,
    ) -> np.ndarray:
        frame = base_bg.copy()

        # Subtle entrance slide for header
        ent = ease_out_cubic(local_t / 0.30)
        dy_ent = int((1.0 - ent) * 18)

        # 1. Top Episode Pill (inside Safe Area Y >= 216)
        px0, py0 = SAFE_X0 + 8, SAFE_Y0 + 4 + dy_ent
        pw = self.pill_rgba.shape[1] + 34
        ph = self.pill_rgba.shape[0] + 16
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        dp = ImageDraw.Draw(pill_im)
        dp.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=theme.pill_bg + (255,), outline=theme.accent + (180,), width=2)
        paste_rgba_np(frame, np.array(pill_im, dtype=np.uint8), px0, py0, opacity=ent)
        paste_rgba_np(frame, self.pill_rgba, px0 + 17, py0 + 8, opacity=ent)

        # Small tech logos on top-right inside SAFE_X1
        if self.logos:
            lx_cursor = SAFE_X1 - 12
            for lname in reversed(self.logos[:4]):
                lim = load_logo(lname, 42)
                if lim is not None:
                    lx_cursor -= lim.width
                    paste_rgba_np(frame, np.array(lim, dtype=np.uint8), lx_cursor, py0 + max(0, (ph - lim.height) // 2), opacity=ent)
                    lx_cursor -= 12

        # 2. Bold Scene Headline
        hy = self.header_y + dy_ent
        paste_rgba_np(frame, self.header_rgba, SAFE_X0 + 8, hy, opacity=ent)

        # Accent animated underline below headline (never overlaps multi-line header!)
        ul_y = self.ul_y + dy_ent
        ul_w = int(260 * ease_out_cubic(local_t / 0.45))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 10, ul_y), (SAFE_X0 + 10 + ul_w, ul_y), theme.accent, 6, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + 10 + ul_w + 14, ul_y), (SAFE_X0 + 10 + ul_w + 54, ul_y), theme.accent2, 6, cv2.LINE_AA)

        # 3. Optional Hero Showcase Banner (Hook / Outro scenes)
        if self.has_hero_strip:
            hx0, hy0, hw, hh = SAFE_X0 + 8, self.hero_y, SAFE_W - 16, self.hero_h
            hero_im = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
            dh = ImageDraw.Draw(hero_im)
            dh.rounded_rectangle([0, 0, hw - 1, hh - 1], radius=24, fill=theme.card_bg + (225,), outline=theme.accent + (175,), width=3)

            # Draw theme-specific animated mascot / motif on right side of hero strip
            if self.motif in ("stickman", "doc_stickman", "mannequin3d"):
                style = "mannequin3d" if self.motif == "mannequin3d" else ("doc" if self.motif == "doc_stickman" else "sketch")
                col = (232, 224, 248) if style == "mannequin3d" else (theme.accent if theme.is_dark else theme.card_border)
                pose = "celebrate" if self.kind == "outro" else ("shock" if self.motif == "stickman" else "point")
                draw_stickman_badge(hero_im, hw - 108, hh // 2 + 8, 1.05, col, global_t, pose=pose, style=style)
            elif self.motif == "fps_gauge":
                # Live animated 60fps vs 14fps bars
                bar_y = 48
                w_ok = int(150 * (0.92 + 0.06 * math.sin(global_t * 4.0)))
                w_lag = int(42 * (0.85 + 0.15 * math.sin(global_t * 9.0)))
                dh.rounded_rectangle([hw - 210, bar_y, hw - 210 + w_ok, bar_y + 34], radius=8, fill=theme.done_color + (255,))
                dh.rounded_rectangle([hw - 210, bar_y + 58, hw - 210 + w_lag, bar_y + 92], radius=8, fill=theme.danger + (255,))
            elif self.motif == "khqr_scan":
                # Stylized KHQR corner scanner box + animated scan laser
                qx0, qy0 = hw - 172, 28
                dh.rounded_rectangle([qx0, qy0, qx0 + 136, qy0 + 136], radius=16, fill=(255, 255, 255, 255), outline=theme.accent + (255,), width=4)
                for r_i in range(4):
                    for c_i in range(4):
                        if (r_i + c_i) % 2 == 0 or (r_i == 0 and c_i == 0):
                            dh.rectangle([qx0 + 22 + c_i * 24, qy0 + 22 + r_i * 24, qx0 + 38 + c_i * 24, qy0 + 38 + r_i * 24], fill=(30, 36, 48, 255))
                laser_y = qy0 + 16 + int(((math.sin(global_t * 3.8) + 1.0) * 0.5) * 104)
                dh.line([(qx0 + 8, laser_y), (qx0 + 128, laser_y)], fill=theme.danger + (255,), width=4)
            elif self.motif == "vox_stamp":
                # Bold Vox highlight stamp badge
                sx0, sy0 = hw - 210, 48
                dh.rounded_rectangle([sx0, sy0, sx0 + 176, sy0 + 96], radius=12, fill=(255, 242, 0, 255), outline=(20, 22, 25, 255), width=4)
                dh.line([(sx0 + 24, sy0 + 48), (sx0 + 152, sy0 + 48)], fill=theme.danger + (255,), width=6)
            else:
                # Official stack logos cluster on right with gentle float
                for li, lname in enumerate(self.logos[:3]):
                    lim = load_logo(lname, 62)
                    if lim is not None:
                        bob = int(math.sin(global_t * 3.2 + li * 1.4) * 6)
                        lx = hw - 92 - (li % 2) * 76
                        ly = 30 + (li // 2) * 74 + bob
                        hero_im.alpha_composite(lim, (lx, ly))

            paste_rgba_np(frame, np.array(hero_im, dtype=np.uint8), hx0, hy0, opacity=ent)
            if self.hero_label_rgba is not None:
                paste_rgba_np(frame, self.hero_label_rgba, hx0 + 28, hy0 + 34, opacity=ent)
            if self.hero_sub_rgba is not None:
                sub_y = hy0 + 34 + (self.hero_label_rgba.shape[0] + 12 if self.hero_label_rgba is not None else 20)
                paste_rgba_np(frame, self.hero_sub_rgba, hx0 + 28, sub_y, opacity=ent)

        # 4. Map each slot_idx to its exact (start_t, end_t, spoken_end) from focus_timeline
        slot_windows: Dict[int, Tuple[float, float, float]] = {}
        for entry in focus_timeline:
            s_idx = int(entry["focus_slot"])
            ls = float(entry["local_start"])
            le = float(entry["local_end"])
            se = float(entry.get("spoken_end", le))
            if s_idx not in slot_windows:
                slot_windows[s_idx] = (ls, le, se)
            else:
                old_s, old_e, old_se = slot_windows[s_idx]
                slot_windows[s_idx] = (min(old_s, ls), max(old_e, le), max(old_se, se))

        # 5. Composite every card according to its voice-synced state:
        #    UPCOMING (blurred) -> ACTIVE (smooth unblur + glow) -> DONE (strikethrough / checkbox!)
        for card in self.cards:
            if card.slot_idx not in slot_windows:
                # Fallback: visible sharp
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                continue

            start_t, end_t, spoken_end = slot_windows[card.slot_idx]
            # For checklist completion, trigger as soon as narrator finishes describing that item (`spoken_end`)
            # For non-checklist scenes, stay active until `end_t`
            done_trigger_t = spoken_end if card.is_checklist else end_t

            if local_t < start_t:
                # NOT YET DESCRIBED -> BLURRED!
                paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=0.96)

            elif local_t < done_trigger_t:
                # CURRENTLY BEING DESCRIBED -> UNBLUR + ACTIVE GLOW!
                unblur_p = ease_out_cubic((local_t - start_t) / 0.28)
                pulse = 0.78 + 0.22 * math.sin((local_t - start_t) * 5.0)
                apply_glow_roi(
                    frame,
                    card.x + 10,
                    card.y + 10,
                    card.w - 20,
                    card.h - 20,
                    card.radius,
                    card.badge_accent,
                    strength=unblur_p * pulse * (0.78 if theme.is_dark else 0.45),
                    blur_r=22,
                )
                if unblur_p < 0.99:
                    paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=1.0 - unblur_p)
                paste_rgba_np(frame, card.sharp_active_rgba, card.x, card.y, opacity=unblur_p)

            else:
                # ALREADY DESCRIBED -> SETTLED + CHECKLIST COMPLETION ANIMATION (STRIKETHROUGH OR CHECKBOX!)
                done_elapsed = local_t - done_trigger_t
                done_p = min(1.0, done_elapsed / 0.36)
                if card.is_checklist:
                    paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                    draw_completion_overlay(frame, card, theme, done_p)
                else:
                    # Non-checklist completed section stays clean & sharp
                    paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=0.96)

        return frame


def render_reel_video(
    episode: Dict[str, Any],
    theme: ReelTheme,
    out_dir: Path,
    preview_only: bool = False,
) -> Path:
    """Render the full 1080x1920 30fps vertical Reel video (or preview PNGs if preview_only=True)."""
    timings_p = out_dir / "timings.json"
    audio_p = out_dir / "audio_master.wav"
    if not timings_p.exists() or not audio_p.exists():
        raise FileNotFoundError(f"Run generate_vo.py first! Missing {timings_p} or {audio_p}")

    timings = json.loads(timings_p.read_text(encoding="utf-8"))
    total_sec = float(timings["total_duration_sec"])
    total_frames = int(math.ceil(total_sec * FPS))

    cache_dir = out_dir / "text_cache"
    base_bg = build_background(theme)

    # Map scene_id -> scene_spec
    spec_map = {str(sc["scene_id"]): sc for sc in episode["scenes"]}
    prebuilt: Dict[str, PrebuiltScene] = {}
    for sc_t in timings["scenes"]:
        sid = str(sc_t["scene_id"])
        prebuilt[sid] = PrebuiltScene(spec_map[sid], episode, theme, cache_dir)

    watermark = prepare_watermark(W, H, is_bgr=False, channel="tech")

    # Save 4 verification keyframes (one per scene — mid-scene showing upcoming blurred + active sharp + done strikethrough/checkbox!)
    preview_dir = out_dir / "preview_frames"
    preview_dir.mkdir(parents=True, exist_ok=True)
    for s_idx, sc_t in enumerate(timings["scenes"]):
        sid = str(sc_t["scene_id"])
        s0 = float(sc_t["scene_start"])
        s1 = float(sc_t["scene_end"])
        tl = sc_t["focus_timeline"]
        # Pick a mid-scene timestamp right inside slot 1 (so slot 0 is DONE, slot 1 is ACTIVE, slot 2+ is BLURRED!)
        if len(tl) >= 2:
            mid_local = float(tl[1]["local_start"]) + min(0.85, (float(tl[1]["local_end"]) - float(tl[1]["local_start"])) * 0.55)
        else:
            mid_local = (s1 - s0) * 0.5
        img_rgb = prebuilt[sid].render_frame(base_bg, theme, mid_local, tl, s0 + mid_local)
        apply_watermark(img_rgb, watermark)
        Image.fromarray(img_rgb).save(preview_dir / f"scene_{s_idx:02d}_{sid}.png")

    if preview_only:
        print(f"[PREVIEW DONE] {episode['topic_id']} -> {preview_dir}")
        return preview_dir

    out_mp4 = out_dir / "reel_1080p.mp4"
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", str(audio_p),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        str(out_mp4),
    ]

    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    scenes_t = timings["scenes"]
    sc_cursor = 0
    for f_idx in range(total_frames):
        gt = f_idx / float(FPS)
        while sc_cursor + 1 < len(scenes_t) and gt >= float(scenes_t[sc_cursor + 1]["scene_start"]):
            sc_cursor += 1
        sc_t = scenes_t[sc_cursor]
        sid = str(sc_t["scene_id"])
        local_t = max(0.0, gt - float(sc_t["scene_start"]))
        frame = prebuilt[sid].render_frame(base_bg, theme, local_t, sc_t["focus_timeline"], gt)

        # Quick 0.14s smooth crossfade on scene boundary (from black/subtle fade-in on frame 0..4)
        if f_idx < 6:
            frame = (frame.astype(np.float32) * (f_idx / 6.0)).astype(np.uint8)
        elif f_idx > total_frames - 10:
            rem = max(0.0, (total_frames - 1 - f_idx) / 9.0)
            frame = (frame.astype(np.float32) * rem).astype(np.uint8)

        apply_watermark(frame, watermark)
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {rc} for {episode['topic_id']}")

    dt = time.time() - t0
    mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[VIDEO DONE] {episode['topic_id']} -> {out_mp4.name} ({total_sec:.1f}s, {mb:.1f} MB, {total_frames / max(0.1, dt):.1f} fps)")
    return out_mp4
