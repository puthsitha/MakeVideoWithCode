"""
High-Speed Vertical 9:16 Reels Compositor for Season 2 (1080x1920 @ 30fps)
- Strict Reels Safe Area (X: 84..948, Y: 216..1580)
- Top-right Tech Time watermark via tools/watermark.py
- Corner-only active L-brackets (`outline=None` — never double outline + corners)
- True Gaussian Blur + LOCKED badge on upcoming items -> smooth unblur when spoken
- Randomized Checklist Completion Effects (`strikethrough` or `checkbox`)
- Animated drifting gradient background + bottom pulse bar (strictly clear of Safe Area)
- Ordered Next-Topic Outros (EP 11 -> EP 12 -> ... -> EP 20 -> Season 3)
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
from PIL import Image, ImageDraw, ImageFilter

from .themes import H, W, ReelTheme, build_background, render_animated_bg

ROOT_DIR = Path(__file__).resolve().parents[4]
if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
from watermark import apply_watermark, prepare_watermark

KHMER_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
LOGOS_DIR = ROOT_DIR / "assets/logos"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# Strict Reels Safe Area (clears top header, bottom caption/username, right interaction bar)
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


def get_glow_mask(w: int, h: int, radius: int, blur_r: int) -> np.ndarray:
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
    blur_r: int = 22,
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
    blended = roi * (1.0 - a * 0.48) + col * (a * 0.80)
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(blended, 0, 255).astype(np.uint8)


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


def _draw_themed_card_shell(
    draw: ImageDraw.ImageDraw,
    w: int,
    h: int,
    radius: int,
    theme: ReelTheme,
    bg_rgb: Tuple[int, int, int],
    border_rgb: Tuple[int, int, int],
    is_active: bool = False,
) -> None:
    """Draw active cards with corner-only brackets (outline=None) and settled cards with a single outline."""
    pad = 10
    x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
    if is_active:
        draw.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=bg_rgb + (250,), outline=None)
        br = 30
        cb = border_rgb + (255,)
        draw.line([(x0 + 2, y0 + br), (x0 + 2, y0 + 2), (x0 + br, y0 + 2)], fill=cb, width=5)
        draw.line([(x1 - br, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + br)], fill=cb, width=5)
        draw.line([(x0 + 2, y1 - br), (x0 + 2, y1 - 2), (x0 + br, y1 - 2)], fill=cb, width=5)
        draw.line([(x1 - br, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y1 - br)], fill=cb, width=5)
    else:
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg_rgb + (248,), outline=border_rgb + (245,), width=3)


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
        lx0 = base_x + int(cols[0]) - 2
        lx1 = base_x + int(cols[-1]) + 4
        row_weights = band.sum(axis=1).astype(np.float32)
        if row_weights.sum() > 0:
            cy_rel = int(np.sum(np.arange(a, b + 1, dtype=np.float32) * row_weights) / row_weights.sum())
        else:
            cy_rel = (a + b) // 2
        lines.append((lx0, lx1, base_y + cy_rel))
    return lines


class PrebuiltCard:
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
        self.strike_lines: List[Tuple[int, int, int]] = []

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

        use_checkbox = self.is_checklist and self.completion_mode == "checkbox"
        tag_str_raw = str(item.get("tag", ""))
        wide_tag = (not use_checkbox) and len(tag_str_raw) >= 3
        left_col_w = 104 if wide_tag else (82 if (use_checkbox or tag_str_raw) else 24)
        logo_name = item.get("logo")
        logo_im = load_logo(logo_name, 62) if logo_name else None
        right_pad = 92 if logo_im is not None else 26

        text_x = pad + left_col_w + 14
        text_max_w = max(240, w - text_x - pad - right_pad)

        if h >= 360:
            title_sz, body_sz = 38, 28
        elif h >= 270:
            title_sz, body_sz = 35, 25
        else:
            title_sz, body_sz = 32, 23

        shadow_flag = 1 if theme.is_dark else 0
        title_text = str(item.get("title", ""))
        body_text = str(item.get("body", ""))
        kicker_text = str(item.get("kicker", ""))

        kicker_im = (
            render_khmer_png(kicker_text, 22, text_max_w, theme.accent_hex, cache_dir, "left", 0, "Battambang-Bold")
            if kicker_text
            else None
        )
        title_im = render_khmer_png(title_text, title_sz, text_max_w, theme.text_primary_hex, cache_dir, "left", shadow_flag, "Battambang-Black")
        body_im = (
            render_khmer_png(body_text, body_sz, text_max_w, theme.text_secondary_hex, cache_dir, "left", 0, "Battambang-Bold")
            if body_text
            else None
        )

        avail_h = h - pad * 2 - 28
        gap1 = 6 if kicker_im else 0
        gap2 = 8 if body_im else 0
        total_th = (kicker_im.height if kicker_im else 0) + gap1 + title_im.height + gap2 + (body_im.height if body_im else 0)
        if total_th > avail_h:
            scale_f = max(0.72, avail_h / float(total_th))
            if kicker_im:
                kicker_im = kicker_im.resize((max(1, int(kicker_im.width * scale_f)), max(1, int(kicker_im.height * scale_f))), Image.Resampling.LANCZOS)
            title_im = title_im.resize((max(1, int(title_im.width * scale_f)), max(1, int(title_im.height * scale_f))), Image.Resampling.LANCZOS)
            if body_im:
                body_im = body_im.resize((max(1, int(body_im.width * scale_f)), max(1, int(body_im.height * scale_f))), Image.Resampling.LANCZOS)
            total_th = (kicker_im.height if kicker_im else 0) + gap1 + title_im.height + gap2 + (body_im.height if body_im else 0)

        cy = pad + max(14, (h - pad * 2 - total_th) // 2)

        def render_variant(is_active: bool, is_done: bool) -> Image.Image:
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            draw = ImageDraw.Draw(im)
            bg = theme.card_bg_done if is_done else theme.card_bg
            bcol = self.badge_accent if is_active else (theme.done_color if (is_done and self.is_checklist) else theme.card_border)
            _draw_themed_card_shell(draw, w, h, self.radius, theme, bg, bcol, is_active=is_active)

            mid_y = h // 2
            if use_checkbox:
                bx0, by0 = pad + 24, mid_y - 24
                bx1, by1 = bx0 + 48, by0 + 48
                self.checkbox_rect = (bx0, by0, bx1, by1)
                box_outline = self.badge_accent if is_active else theme.card_border
                draw.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=theme.card_bg + (255,), outline=box_outline + (255,), width=4)
            elif tag_str_raw:
                pw_t = 88 if wide_tag else 58
                ph_t = 52
                bx0, by0 = pad + 18, mid_y - ph_t // 2
                bx1, by1 = bx0 + pw_t, by0 + ph_t
                pcol = self.badge_accent if is_active else (theme.done_color if (is_done and self.is_checklist) else theme.pill_bg)
                t_hex = "#FFFFFF" if (is_active or (is_done and self.is_checklist) or theme.is_dark) else theme.text_primary_hex
                draw.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=pcol + (255,))
                t_fs = 20 if len(tag_str_raw) >= 4 else (22 if len(tag_str_raw) == 3 else 25)
                tag_im = render_khmer_png(tag_str_raw, t_fs, 320, t_hex, cache_dir, "center", 0, "Battambang-Black")
                if tag_im.width > pw_t - 10:
                    sc_t = (pw_t - 10) / float(tag_im.width)
                    tag_im = tag_im.resize((max(1, int(tag_im.width * sc_t)), max(1, int(tag_im.height * sc_t))), Image.Resampling.LANCZOS)
                im.alpha_composite(tag_im, (bx0 + (pw_t - tag_im.width) // 2, by0 + (ph_t - tag_im.height) // 2))

            if logo_im is not None:
                im.alpha_composite(logo_im, (w - pad - 20 - logo_im.width, mid_y - logo_im.height // 2))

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

            if is_done and self.is_checklist and self.completion_mode == "strikethrough":
                lines = _detect_text_strike_lines(title_im, text_x, title_y)
                if body_im is not None:
                    lines.extend(_detect_text_strike_lines(body_im, text_x, body_y))
                self.strike_lines = lines

            return im

        active_im = render_variant(is_active=True, is_done=False)
        done_im = render_variant(is_active=False, is_done=True)

        # Upcoming blurred buffer + crisp LOCKED ••• pill
        blurred = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(blurred)
        _draw_themed_card_shell(d_b, w, h, self.radius, theme, theme.card_bg_done, theme.card_border, is_active=False)
        inner = done_im.crop((pad + 10, pad + 10, w - pad - 10, h - pad - 10)).filter(ImageFilter.GaussianBlur(13.5))
        ia = inner.getchannel("A").point(lambda v: int(v * 0.40))
        inner.putalpha(ia)
        blurred.alpha_composite(inner, (pad + 10, pad + 10))

        d_top = ImageDraw.Draw(blurred)
        lock_im = render_khmer_png("LOCKED •••", 20, 320, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
        pw_l, ph_l = max(138, lock_im.width + 32), 38
        px0 = w - pad - pw_l - 18
        py0 = (h - ph_l) // 2
        d_top.rounded_rectangle([px0, py0, px0 + pw_l, py0 + ph_l], radius=ph_l // 2, fill=(28, 34, 48, 240), outline=theme.accent + (220,), width=2)
        blurred.alpha_composite(lock_im, (px0 + (pw_l - lock_im.width) // 2, py0 + (ph_l - lock_im.height) // 2))

        return (
            np.array(active_im, dtype=np.uint8),
            np.array(done_im, dtype=np.uint8),
            np.array(blurred, dtype=np.uint8),
        )


def draw_completion_overlay(frame_rgb: np.ndarray, card: PrebuiltCard, theme: ReelTheme, progress: float) -> None:
    p = ease_out_cubic(progress)
    if p <= 0.01:
        return
    if card.completion_mode == "strikethrough":
        for lx0, lx1, ly in card.strike_lines:
            ax0 = card.x + lx0 - 4
            ax1 = ax0 + int(round(((card.x + lx1 + 4) - ax0) * p))
            ay = card.y + ly
            if ax1 > ax0:
                cv2.line(frame_rgb, (ax0, ay), (ax1, ay), theme.danger, 5, cv2.LINE_AA)
    elif card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        bw, bh = bx1 - bx0, by1 - by0
        sc = ease_out_back(p)
        box_im = Image.new("RGBA", (bw + 12, bh + 12), (0, 0, 0, 0))
        ImageDraw.Draw(box_im).rounded_rectangle([6, 6, bw - 7 + 12, bh - 7 + 12], radius=12, fill=theme.done_color + (255,), outline=(255, 255, 255, 235), width=3)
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


def draw_bottom_reel_strip(frame: np.ndarray, theme: ReelTheme, global_t: float) -> None:
    """Animated minimalist telemetry bar just below Safe Area (y=1612, clear of captions y>1680)."""
    ry = 1614
    x0, x1 = SAFE_X0 + 40, SAFE_X1 - 40
    cv2.line(frame, (x0, ry), (x1, ry), theme.card_border, 2, cv2.LINE_AA)
    px = int(x0 + ((global_t * 0.28) % 1.0) * (x1 - x0))
    for k in range(4):
        tx = max(x0, px - k * 14)
        cv2.circle(frame, (tx, ry), max(2, 5 - k), theme.accent, -1, cv2.LINE_AA)
    # 5 small center equalizer bars
    cx = (x0 + x1) // 2
    cv2.rectangle(frame, (cx - 48, ry - 14), (cx + 48, ry + 14), theme.card_bg_done, -1)
    for bi in range(5):
        bh = int(4 + 8 * (0.5 + 0.5 * math.sin(global_t * 4.5 + bi * 0.8)))
        bx = cx - 28 + bi * 14
        bcol = theme.accent2 if bi == 2 else theme.accent
        cv2.line(frame, (bx, ry - bh), (bx, ry + bh), bcol, 4, cv2.LINE_AA)


class PrebuiltScene:
    def __init__(self, scene_spec: Dict[str, Any], episode: Dict[str, Any], theme: ReelTheme, cache_dir: Path) -> None:
        self.spec = scene_spec
        self.kind = str(scene_spec["kind"])
        self.is_checklist = bool(scene_spec.get("is_checklist", False))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.logos: List[str] = list(episode.get("logos", []))

        badge_text = str(scene_spec.get("badge", f"TECH REELS • EP {episode['ep_num']:02d}"))
        b_im = render_khmer_png(badge_text, 23, 540, theme.pill_text_hex, cache_dir, "left", 0, "Battambang-Black")
        self.badge_rgba = np.array(b_im, dtype=np.uint8)
        self.badge_h = max(44, self.badge_rgba.shape[0] + 14)

        hdr_im = render_khmer_png(str(scene_spec["header"]), 48, SAFE_W - 20, theme.text_primary_hex, cache_dir, "left", 1 if theme.is_dark else 0, "Battambang-Black")
        self.header_rgba = np.array(hdr_im, dtype=np.uint8)

        self.badge_y = SAFE_Y0 + 10
        self.header_y = self.badge_y + self.badge_h + 18
        self.ul_y = self.header_y + self.header_rgba.shape[0] + 12

        self.hero_box: Optional[Tuple[int, int, int, int]] = None
        if self.kind in ("hook", "outro"):
            hero_y0 = self.ul_y + 24
            hero_h = 264
            self.hero_box = (SAFE_X0, hero_y0, SAFE_X0 + SAFE_W, hero_y0 + hero_h)
            cards_y0 = hero_y0 + hero_h + 26
            self.hero_lbl_rgba = np.array(render_khmer_png(str(scene_spec.get("hero_label", "")), 33, SAFE_W - 60, theme.text_primary_hex, cache_dir, "left", 0, "Battambang-Black"), dtype=np.uint8)
            self.hero_sub_rgba = np.array(render_khmer_png(str(scene_spec.get("hero_sub", "")), 25, SAFE_W - 265, theme.accent_hex, cache_dir, "left", 0, "Battambang-Bold"), dtype=np.uint8)
        else:
            cards_y0 = self.ul_y + 28

        items = list(scene_spec["items"])
        n = len(items)
        gap = 22
        avail_h = SAFE_Y1 - cards_y0 - 8
        card_h = min(350, max(210, (avail_h - gap * max(0, n - 1)) // max(1, n)))

        self.cards: List[PrebuiltCard] = []
        for idx, it in enumerate(items):
            cy = cards_y0 + idx * (card_h + gap)
            self.cards.append(PrebuiltCard(it, idx, SAFE_X0, cy, SAFE_W, card_h, theme, self.is_checklist, self.completion_mode, cache_dir))

    def render_frame(self, base_bg: np.ndarray, theme: ReelTheme, local_t: float, focus_timeline: List[Dict[str, Any]], global_t: float) -> np.ndarray:
        frame = render_animated_bg(theme, global_t)
        ent = ease_out_cubic(local_t / 0.28)
        dy_ent = int((1.0 - ent) * 14)

        # 1. Episode pill badge + logos inside Safe Area
        pw, ph = self.badge_rgba.shape[1] + 38, self.badge_h
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pill_im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=theme.pill_bg + (255,), outline=theme.accent + (235,), width=2)
        paste_rgba_np(frame, np.array(pill_im, dtype=np.uint8), SAFE_X0, self.badge_y + dy_ent, opacity=ent)
        paste_rgba_np(frame, self.badge_rgba, SAFE_X0 + 19, self.badge_y + 7 + dy_ent, opacity=ent)

        lx = SAFE_X1 - 8
        for lname in reversed(self.logos[:4]):
            lim = load_logo(lname, 42)
            if lim is not None:
                lx -= lim.width
                paste_rgba_np(frame, np.array(lim, dtype=np.uint8), lx, self.badge_y + dy_ent, opacity=ent)
                lx -= 12

        # 2. Headline + dual accent underline
        paste_rgba_np(frame, self.header_rgba, SAFE_X0, self.header_y + dy_ent, opacity=ent)
        ul_w = int(320 * ease_out_cubic(local_t / 0.40))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 2, self.ul_y + dy_ent), (SAFE_X0 + ul_w, self.ul_y + dy_ent), theme.accent, 5, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + ul_w + 14, self.ul_y + dy_ent), (SAFE_X0 + ul_w + 64, self.ul_y + dy_ent), theme.accent2, 5, cv2.LINE_AA)

        # 3. Hero Banner Card on Hook / Outro scenes
        if self.hero_box is not None:
            hx0, hy0, hx1, hy1 = self.hero_box
            hw, hh = hx1 - hx0, hy1 - hy0
            h_im = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
            _draw_themed_card_shell(ImageDraw.Draw(h_im), hw, hh, 24, theme, theme.card_bg, theme.accent, is_active=False)
            paste_rgba_np(frame, np.array(h_im, dtype=np.uint8), hx0, hy0, opacity=ent)
            paste_rgba_np(frame, self.hero_lbl_rgba, hx0 + 30, hy0 + 32, opacity=ent)
            paste_rgba_np(frame, self.hero_sub_rgba, hx0 + 30, hy0 + 44 + self.hero_lbl_rgba.shape[0], opacity=ent)
            # Right side logos/wave accent
            rx = hx1 - 84
            for lname in reversed(self.logos[:3]):
                lim = load_logo(lname, 54)
                if lim is not None:
                    paste_rgba_np(frame, np.array(lim, dtype=np.uint8), rx, hy1 - 84, opacity=ent)
                    rx -= lim.width + 16

        # 4. Synced slot timing windows
        slot_windows: Dict[int, Tuple[float, float, float]] = {}
        for entry in focus_timeline:
            s_idx = int(entry["focus_slot"])
            ls, le = float(entry["local_start"]), float(entry["local_end"])
            se = float(entry.get("spoken_end", le))
            if s_idx not in slot_windows:
                slot_windows[s_idx] = (ls, le, se)
            else:
                os_, oe_, ose_ = slot_windows[s_idx]
                slot_windows[s_idx] = (min(os_, ls), max(oe_, le), max(ose_, se))

        for card in self.cards:
            if card.slot_idx not in slot_windows:
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                continue
            start_t, end_t, spoken_end = slot_windows[card.slot_idx]
            done_trigger_t = spoken_end if card.is_checklist else end_t

            if local_t < start_t:
                paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=0.96)
            elif local_t < done_trigger_t:
                unblur_p = ease_out_cubic((local_t - start_t) / 0.28)
                pulse = 0.78 + 0.22 * math.sin((local_t - start_t) * 5.0)
                apply_glow_roi(frame, card.x + 10, card.y + 10, card.w - 20, card.h - 20, card.radius, card.badge_accent, strength=unblur_p * pulse * (0.72 if theme.is_dark else 0.42), blur_r=22)
                if unblur_p < 0.99:
                    paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=1.0 - unblur_p)
                paste_rgba_np(frame, card.sharp_active_rgba, card.x, card.y, opacity=unblur_p)
            else:
                done_p = min(1.0, (local_t - done_trigger_t) / 0.36)
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                if card.is_checklist:
                    draw_completion_overlay(frame, card, theme, done_p)

        # 5. Subtle bottom animation strip outside Safe Area
        draw_bottom_reel_strip(frame, theme, global_t)
        return frame


def render_reel_video(
    episode: Dict[str, Any],
    theme: ReelTheme,
    out_dir: Path,
    preview_only: bool = False,
) -> Path:
    timings_p = out_dir / "timings.json"
    audio_p = out_dir / "audio_master.wav"
    if not timings_p.exists() or not audio_p.exists():
        raise FileNotFoundError(f"Run generate_vo.py first! Missing {timings_p} or {audio_p}")

    timings = json.loads(timings_p.read_text(encoding="utf-8"))
    total_sec = float(timings["total_duration_sec"])
    total_frames = int(math.ceil(total_sec * FPS))

    cache_dir = out_dir / "text_cache"
    base_bg = build_background(theme)
    spec_map = {str(sc["scene_id"]): sc for sc in episode["scenes"]}
    prebuilt: Dict[str, PrebuiltScene] = {}
    for sc_t in timings["scenes"]:
        sid = str(sc_t["scene_id"])
        prebuilt[sid] = PrebuiltScene(spec_map[sid], episode, theme, cache_dir)

    watermark = prepare_watermark(W, H, is_bgr=False, channel="tech")

    preview_dir = out_dir / "preview_frames"
    preview_dir.mkdir(parents=True, exist_ok=True)
    for s_idx, sc_t in enumerate(timings["scenes"]):
        sid = str(sc_t["scene_id"])
        s0, s1 = float(sc_t["scene_start"]), float(sc_t["scene_end"])
        tl = sc_t["focus_timeline"]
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
