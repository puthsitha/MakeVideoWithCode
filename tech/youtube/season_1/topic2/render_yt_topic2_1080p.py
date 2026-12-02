"""
YouTube Long-Form 1920x1080 (16:9, 30fps) Pro Kinetic Motion-Graphics Renderer (v3)
Topic 2: បញ្ហាអក្សរខ្មែរដាច់ជើង & បាក់បន្ទាត់ក្នុង Mobile App — វិធីដោះស្រាយ 100%

Visual & Motion Architecture:
- Authentic Google Font `Battambang` (Regular / Bold / Black) + full-color Apple Emojis via macOS CoreText/AppKit
- Ultra-clean frameless canvas: NO top chapter/timestep bar, NO bottom-left audio bar, NO bottom subtitle text!
- Strict invisible YouTube Title-Safe Area: X=[160..1760], Y=[96..984] (never drawn!)
- Pro Motion Graphics:
    * Continuous living studio backdrop (drifting blueprint grid, orbiting glow orbs, floating bokeh dust)
    * Typewriter text-typing effect with glowing vertical caret on Khmer headlines & subtitles
    * Live line-by-line IDE code typing with exact-position cyan block cursor
    * Choreographed Active Focus system: active card/IDE/phone smoothly ZOOMS UP (1.045x) with a
      pulsing neon border highlight + animated light comet tracing around its perimeter!
    * Animated curved-path Vector Pointer Cursor that glides between focal elements with click-press
      animation & expanding cyan/gold click ripple rings!
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from yt_topic2_extra_scenes import build_extra_scene, expand_segments_to_beats

W, H = 1920, 1080
FPS = 30
SR = 48000

# Invisible YouTube / Broadcast Title-Safe Area (never rendered!)
SAFE_X0, SAFE_X1 = 160, 1760   # 1600px wide (8.3% side margins)
SAFE_Y0, SAFE_Y1 = 96, 984     # 888px tall  (8.9% top/bottom margins)
SAFE_W = SAFE_X1 - SAFE_X0     # 1600
SAFE_H = SAFE_Y1 - SAFE_Y0     # 888

TIMINGS_PATH = Path("output/yt_topic2_timings.json")
MASTER_AUDIO_PATH = Path("output/yt_topic2_audio_master.wav")
OUT_VIDEO_PATH = Path("output/yt_topic2_khmer_font_1080p.mp4")

KHMER_FLEX_BIN = Path("bin/khmer_text_render_flex")
TEXT_CACHE_DIR = Path("output/yt_topic2_battambang_v3_cache")
LOGOS_DIR = Path("assets/logos")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

_LOGO_CACHE: Dict[Tuple[str, int], np.ndarray] = {}


def load_logo_bgra(name: str, size: int) -> np.ndarray:
    """Load official transparent-background PNG logo as crisp BGRA numpy array."""
    key = (name, size)
    if key not in _LOGO_CACHE:
        p = LOGOS_DIR / f"{name}.png"
        im = Image.open(p).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
        _LOGO_CACHE[key] = pil_to_bgra(im)
    return _LOGO_CACHE[key]


def rotate_bgra(src: np.ndarray, angle_deg: float) -> np.ndarray:
    """Smooth transparent rotation around image center (preserves alpha cleanly)."""
    if abs(angle_deg % 360.0) < 0.2:
        return src
    h, w = src.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
    return cv2.warpAffine(
        src, M, (w, h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )

# Studio Dark Theme Palette (RGB)
CYAN = (56, 189, 248)
EMERALD = (52, 211, 153)
ROSE = (251, 113, 133)
AMBER = (251, 191, 36)
VIOLET = (167, 139, 250)
PINK = (244, 114, 182)
TEXT_WHITE = (248, 250, 252)
TEXT_MUTED = (148, 163, 184)


# ───────────────────────── EASING & FONT HELPERS ─────────────────────────
def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4 * u * u * u if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2


def ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1 = 1.45
    c3 = c1 + 1.0
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def load_font(size: int, mono: bool = False, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["/System/Library/Fonts/SFNSMono.ttf", "/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"]
        if mono
        else (
            ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Avenir Next.ttc"]
            if bold
            else ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/HelveticaNeue.ttc"]
        )
    )
    for p in candidates:
        if Path(p).exists():
            try:
                idx = 1 if (bold and p.endswith(".ttc")) else 0
                return ImageFont.truetype(p, size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def render_khmer_png(
    text: str,
    font_size: int = 42,
    max_width: int = 1480,
    hex_color: str = "F8FAFC",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    """Render authentic Battambang Khmer + Color Emoji via macOS CoreText/AppKit."""
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"btb3|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
    ).hexdigest()[:16]
    out_png = TEXT_CACHE_DIR / f"km_{key}.png"
    if not out_png.exists():
        cmd = [
            str(KHMER_FLEX_BIN),
            text,
            str(font_size),
            str(max_width),
            hex_color,
            str(out_png),
            align,
            str(shadow),
            font_name,
            str(stroke_width),
            stroke_hex,
        ]
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL)
    return Image.open(out_png).convert("RGBA")


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    rgba = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    return cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)


def blend_color_over_dark(col: Tuple[int, int, int, int], base: Tuple[int, int, int] = (14, 22, 41)) -> Tuple[int, int, int, int]:
    if len(col) == 4 and col[3] < 250:
        a = col[3] / 255.0
        return (
            int(round(col[0] * a + base[0] * (1.0 - a))),
            int(round(col[1] * a + base[1] * (1.0 - a))),
            int(round(col[2] * a + base[2] * (1.0 - a))),
            255,
        )
    return col


def draw_box(
    draw: ImageDraw.ImageDraw,
    box: Tuple[int, int, int, int],
    radius: int,
    fill: Tuple[int, int, int, int],
    outline: Optional[Tuple[int, int, int, int]] = None,
    width: int = 2,
) -> None:
    f = blend_color_over_dark(fill)
    o = blend_color_over_dark(outline) if outline is not None else None
    draw.rounded_rectangle(box, radius=radius, fill=f, outline=o, width=width)


def make_clipped_khmer_crop(text: str, max_w: int, font_size: int = 30) -> Image.Image:
    full = render_khmer_png(text, font_size=font_size, max_width=max_w + 60, hex_color="FFE4E6", align="center")
    crop_h = max(24, int(full.height * 0.44))
    top_cut = int(full.height * 0.28)
    return full.crop((0, top_cut, full.width, top_cut + crop_h))


def build_pointer_sprite() -> np.ndarray:
    """Crisp high-DPI vector arrow pointer cursor (BGRA) with dark contour & soft shadow."""
    im = Image.new("RGBA", (64, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    poly = [(8, 6), (8, 52), (20, 41), (28, 58), (36, 54), (28, 37), (44, 37)]
    # Soft dark drop shadow
    sh = [(px + 3, py + 4) for px, py in poly]
    d.polygon(sh, fill=(0, 0, 0, 125))
    # Thick dark outline
    d.polygon(poly, fill=(15, 23, 42, 255))
    d.line(poly + [poly[0]], fill=(15, 23, 42, 255), width=6, joint="curve")
    # Crisp bright white fill
    d.polygon(poly, fill=(255, 255, 255, 255))
    d.line(poly + [poly[0]], fill=(15, 23, 42, 255), width=2, joint="curve")
    return pil_to_bgra(im)


POINTER_SPRITE = build_pointer_sprite()


# ───────────────────────── MOTION LAYER & FOCUS DATA MODEL ─────────────────────────
@dataclass
class MotionLayer:
    img_bgra: np.ndarray
    x: int
    y: int
    delay: float = 0.0
    dur: float = 0.45
    anim: str = "slide_up"      # slide_up | slide_left | slide_right | pop_spring | typewriter | fade
    slide_dist: int = 44
    float_amp: float = 0.0
    float_speed: float = 1.6
    float_phase: float = 0.0
    focus_slot: int = -1        # >= 0 participates in active zoom + glowing border + pointer choreography!
    glow_rgb: Tuple[int, int, int] = CYAN
    pointer_anchor: Tuple[float, float] = (0.76, 0.56)
    caret_color_bgr: Tuple[int, int, int] = (90, 224, 253)
    border_radius: int = 22     # Matches card/pill/phone corner radius for exact rounded neon glow!
    rotate_speed: float = 0.0   # Continuous deg/sec spin (e.g. React atom)
    wobble_deg: float = 0.0     # Gentle lively sway amplitude in deg (e.g. Flutter/Swift/Android)
    # Optional embedded animated transparent logo riding inside this card/pill in lockstep with zoom:
    # (logo_name, size_px, rel_cx_px, rel_cy_px, 'spin'|'wobble')
    inner_logo: Optional[Tuple[str, int, int, int, str]] = None


@dataclass
class AnimatedIDE:
    frame_bgra: np.ndarray
    line_imgs: List[np.ndarray]
    line_tags: List[str]
    line_text_ends: List[int]
    x: int
    y: int
    line_y_start: int
    line_h: int
    delay: float = 0.20
    line_stagger: float = 0.20
    line_type_dur: float = 0.28
    focus_slot: int = -1
    glow_rgb: Tuple[int, int, int] = CYAN
    pointer_anchor: Tuple[float, float] = (0.62, 0.52)
    border_radius: int = 18


@dataclass
class MotionScene:
    accent_rgb: Tuple[int, int, int]
    layers: List[MotionLayer] = field(default_factory=list)
    ides: List[AnimatedIDE] = field(default_factory=list)
    fx_mode: str = ""
    focus_step_sec: float = 3.2   # How long each focus slot stays active before pointer glides to next!


# ───────────────────────── MODULAR BUILDERS (STRICTLY INSIDE SAFE AREA) ─────────────────────────
def make_header_layers(
    badge_text: str,
    badge_col: Tuple[int, int, int],
    khmer_title: str,
    en_subtitle: str = "",
) -> List[MotionLayer]:
    """Staggered header with TYPEWRITER text typing effect on both Khmer headline & English subtitle!"""
    out: List[MotionLayer] = []

    # 1. Pill badge (tight bbox crop so emoji pill is a sleek 42px height with zero overlap!)
    has_emoji = any(ord(ch) > 127 for ch in badge_text)
    if has_emoji:
        b_im = render_khmer_png(badge_text, 20, 900, f"{badge_col[0]:02X}{badge_col[1]:02X}{badge_col[2]:02X}", "left", 0, "Battambang-Bold")
        bb = b_im.getbbox()
        if bb:
            b_im = b_im.crop(bb)
        bw, bh = b_im.width + 38, 42
        pill = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        draw_box(pd, (0, 0, bw - 1, bh - 1), 21, (badge_col[0], badge_col[1], badge_col[2], 45), badge_col + (245,), 2)
        pill.alpha_composite(b_im, (19, (bh - b_im.height) // 2))
    else:
        fb = load_font(19, bold=True)
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        bw = int(tmp.textlength(badge_text, font=fb)) + 34
        bh = 42
        pill = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        draw_box(pd, (0, 0, bw - 1, bh - 1), 21, (badge_col[0], badge_col[1], badge_col[2], 45), badge_col + (245,), 2)
        pd.text((17, 9), badge_text, font=fb, fill=badge_col + (255,))
    out.append(MotionLayer(pil_to_bgra(pill), SAFE_X0, SAFE_Y0, delay=0.0, dur=0.36, anim="pop_spring"))

    # 2. Battambang Khmer headline — TRUE TYPEWRITER TYPING EFFECT WITH CARET!
    km = render_khmer_png(khmer_title, font_size=42, max_width=SAFE_W - 10, hex_color="F8FAFC", align="left", shadow=1, font_name="Battambang-Bold")
    out.append(
        MotionLayer(
            pil_to_bgra(km),
            SAFE_X0 - 16,
            SAFE_Y0 + 44,
            delay=0.12,
            dur=0.85,
            anim="typewriter",
            caret_color_bgr=(badge_col[2], badge_col[1], badge_col[0]),
        )
    )

    # 3. English subtitle — smooth typewriter reveal right after headline
    if en_subtitle:
        fs = load_font(22)
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        sw = min(SAFE_W, int(tmp.textlength(en_subtitle, font=fs)) + 24)
        sub_im = Image.new("RGBA", (sw, 36), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sub_im)
        sd.text((2, 4), en_subtitle, font=fs, fill=TEXT_MUTED + (255,))
        out.append(
            MotionLayer(
                pil_to_bgra(sub_im),
                SAFE_X0,
                SAFE_Y0 + 134,
                delay=0.38,
                dur=0.68,
                anim="typewriter",
                caret_color_bgr=(248, 189, 56),
            )
        )

    return out


def make_animated_ide(
    x: int,
    y: int,
    w: int,
    h: int,
    filename: str,
    lines: List[Tuple[str, str]],
    font_size: int = 21,
    badge: Optional[Tuple[str, Tuple[int, int, int]]] = None,
    delay: float = 0.22,
    line_stagger: float = 0.20,
    focus_slot: int = 0,
    glow_rgb: Tuple[int, int, int] = CYAN,
    pointer_anchor: Tuple[float, float] = (0.58, 0.56),
) -> AnimatedIDE:
    chrome = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(chrome)
    draw_box(d, (0, 0, w - 1, h - 1), 18, (13, 20, 38, 250), (51, 65, 85, 240), 2)
    d.rounded_rectangle((0, 0, w - 1, 48), radius=18, fill=(22, 32, 56, 255))
    d.rectangle((0, 28, w - 1, 48), fill=(22, 32, 56, 255))
    d.line((0, 48, w - 1, 48), fill=(51, 65, 85, 230), width=1)
    for i, col in enumerate([(239, 68, 68), (245, 158, 11), (34, 197, 94)]):
        cx = 24 + i * 22
        d.ellipse((cx - 6, 18, cx + 6, 30), fill=col + (255,))
    d.text((98, 13), filename, font=load_font(19, mono=True, bold=True), fill=(203, 213, 225, 255))

    if badge:
        btxt, bcol = badge
        fb = load_font(17, bold=True)
        tw = int(d.textlength(btxt, font=fb)) + 26
        draw_box(d, (w - tw - 14, 9, w - 14, 39), 15, (bcol[0], bcol[1], bcol[2], 50), bcol + (245,), 2)
        d.text((w - tw - 1, 14), btxt, font=fb, fill=bcol + (255,))

    f_code = load_font(font_size, mono=True)
    f_lnum = load_font(max(15, font_size - 4), mono=True)
    line_h = int(font_size * 1.54)
    y_start = 62

    color_map = {
        "normal": (226, 232, 240, 255),
        "comment": (118, 138, 168, 255),
        "bad": (253, 164, 175, 255),
        "good": (110, 231, 183, 255),
        "highlight": (253, 224, 71, 255),
        "keyword": (125, 211, 252, 255),
    }

    line_imgs: List[np.ndarray] = []
    line_tags: List[str] = []
    line_text_ends: List[int] = []
    for idx, (txt, tag) in enumerate(lines, start=1):
        if y_start + idx * line_h > h - 10:
            break
        strip = Image.new("RGBA", (w - 8, line_h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(strip)
        if tag == "bad":
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(52, 20, 34, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(244, 63, 94, 255))
        elif tag == "good":
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(15, 44, 42, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(16, 185, 129, 255))
        elif tag == "highlight":
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(48, 42, 22, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(250, 204, 21, 255))
        sd.text((14, 4), f"{idx:02d}", font=f_lnum, fill=(71, 85, 105, 255))
        sd.text((54, 2), txt, font=f_code, fill=color_map.get(tag, color_map["normal"]))
        line_imgs.append(pil_to_bgra(strip))
        line_tags.append(tag)
        end_x = min(w - 22, int(58 + sd.textlength(txt, font=f_code)))
        line_text_ends.append(end_x)

    return AnimatedIDE(
        frame_bgra=pil_to_bgra(chrome),
        line_imgs=line_imgs,
        line_tags=line_tags,
        line_text_ends=line_text_ends,
        x=x,
        y=y,
        line_y_start=y_start,
        line_h=line_h,
        delay=delay,
        line_stagger=line_stagger,
        focus_slot=focus_slot,
        glow_rgb=glow_rgb,
        pointer_anchor=pointer_anchor,
    )


def make_card(
    w: int,
    h: int,
    border_col: Tuple[int, int, int],
    fill: Tuple[int, int, int, int] = (19, 28, 49, 242),
    radius: int = 22,
    border_w: int = 2,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_box(d, (0, 0, w - 1, h - 1), radius, fill, border_col + (240,), border_w)
    return im, d


def paste_emoji(im: Image.Image, emoji: str, x: int, y: int, size: int = 44) -> None:
    em = render_khmer_png(emoji, font_size=size, max_width=size * 3, hex_color="FFFFFF", align="center", shadow=0)
    im.alpha_composite(em, (int(x - em.width // 2), int(y - em.height // 2)))


def make_floating_logo_layer(
    name: str,
    x: int,
    y: int,
    size: int = 76,
    delay: float = 0.25,
    spin: bool = False,
    phase: float = 0.0,
) -> MotionLayer:
    """Create a standalone animated transparent brand logo badge (spins for React, gentle sway + hover for others)."""
    return MotionLayer(
        img_bgra=load_logo_bgra(name, size),
        x=x,
        y=y,
        delay=delay,
        dur=0.52,
        anim="pop_spring",
        float_amp=6.0,
        float_speed=2.1,
        float_phase=phase,
        rotate_speed=44.0 if spin else 0.0,
        wobble_deg=0.0 if spin else 7.5,
    )


def make_phone_mockup(pw: int, ph: int, border_col: Tuple[int, int, int], status_label: str) -> Tuple[Image.Image, ImageDraw.ImageDraw, Tuple[int, int, int, int]]:
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_box(d, (2, 2, pw - 3, ph - 3), 42, (15, 23, 42, 255), border_col + (255,), 4)
    nx = pw // 2
    d.rounded_rectangle((nx - 50, 14, nx + 50, 34), radius=10, fill=(2, 6, 23, 255))
    f_st = load_font(16, bold=True)
    d.text((24, 16), "9:41", font=f_st, fill=(226, 232, 240, 255))
    d.text((pw - 110, 16), status_label[:11], font=f_st, fill=(148, 163, 184, 255))
    return im, d, (16, 50, pw - 16, ph - 18)


def paste_clipped_into(im: Image.Image, text: str, box: Tuple[int, int, int, int], font_size: int = 28) -> None:
    x0, y0, x1, y1 = box
    sliced = make_clipped_khmer_crop(text, x1 - x0, font_size=font_size)
    px = x0 + (x1 - x0 - sliced.width) // 2
    py = y0 + (y1 - y0 - sliced.height) // 2
    im.alpha_composite(sliced, (px, py))
    d = ImageDraw.Draw(im)
    for dx in range(x0 + 6, x1 - 6, 14):
        d.line((dx, py, min(x1 - 6, dx + 8), py), fill=(250, 204, 21, 255), width=2)
        d.line((dx, py + sliced.height, min(x1 - 6, dx + 8), py + sliced.height), fill=(250, 204, 21, 255), width=2)


# ───────────────────────── 20 CHOREOGRAPHED MOTION SCENES (FULL SAFE AREA, NO BOTTOM TEXT) ─────────────────────────
def build_motion_scene(visual_key: str) -> MotionScene:
    extra = build_extra_scene(visual_key, sys.modules[__name__])
    if extra is not None:
        return extra  # type: ignore[return-value]

    # Full invisible Safe Area (no bottom subtitle taking space -> generous Y: 268..958!)
    SX = SAFE_X0  # 160
    SY = 272

    # 1. HOOK: Clean English UI
    if visual_key == "hook_en_clean":
        sc = MotionScene(EMERALD, focus_step_sec=2.1)
        sc.layers.extend(make_header_layers("📱 MOBILE DEV REALITY CHECK", EMERALD, "✨ ពេល App ជាភាសាអង់គ្លេស... ស្អាតឥតខ្ចោះ!", "Clean UI, perfect spacing, instant search — until you switch to Khmer..."))

        cards = [
            ("✅", "Button & Input Height", "Aligned cleanly with zero clipped text", EMERALD),
            ("📐", "Line Wrapping", "Breaks neatly at visible word spaces", CYAN),
            ("🔍", "Typography & Search", "Consistent font + instant exact match", VIOLET),
        ]
        for idx, (emo, title, desc, col) in enumerate(cards):
            im, d = make_card(1030, 178, col)
            draw_box(d, (24, 49, 104, 129), 20, (col[0], col[1], col[2], 45), col + (255,), 2)
            paste_emoji(im, emo, 64, 89, 44)
            d.text((130, 42), title, font=load_font(34, bold=True), fill=TEXT_WHITE + (255,))
            d.text((130, 98), desc, font=load_font(24), fill=TEXT_MUTED + (255,))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(im), SX, SY + 22 + idx * 212,
                    delay=0.22 + idx * 0.22, dur=0.48, anim="slide_left", slide_dist=60,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.82, 0.55),
                )
            )

        ph, d, (sx0, sy0, sx1, sy1) = make_phone_mockup(455, 650, EMERALD, "EN 5G")
        draw_box(d, (sx1 - 122, sy0 + 12, sx1 - 10, sy0 + 48), 18, (16, 185, 129, 65), EMERALD + (255,), 2)
        d.text((sx1 - 104, sy0 + 20), "EN  |  KH", font=load_font(17, bold=True), fill=EMERALD + (255,))
        d.text((sx0 + 16, sy0 + 16), "PayKH App", font=load_font(26, bold=True), fill=TEXT_WHITE + (255,))
        draw_box(d, (sx0 + 14, sy0 + 70, sx1 - 14, sy0 + 124), 14, (30, 41, 59, 255), (71, 85, 105, 255), 2)
        d.text((sx0 + 30, sy0 + 85), "Search: Phnom Penh", font=load_font(20), fill=TEXT_WHITE + (255,))
        d.text((sx0 + 20, sy0 + 138), "12 Results Found", font=load_font(18, bold=True), fill=EMERALD + (255,))
        draw_box(d, (sx0 + 14, sy0 + 180, sx1 - 14, sy0 + 392), 20, (30, 41, 59, 255), CYAN + (180,), 2)
        d.text((sx0 + 30, sy0 + 204), "Transfer Summary", font=load_font(18, bold=True), fill=CYAN + (255,))
        d.text((sx0 + 30, sy0 + 244), "$25.00 USD", font=load_font(44, bold=True), fill=TEXT_WHITE + (255,))
        d.text((sx0 + 30, sy0 + 314), "Fast instant transfer to local bank.", font=load_font(20), fill=TEXT_MUTED + (255,))
        draw_box(d, (sx0 + 14, sy0 + 432, sx1 - 14, sy0 + 506), 18, (16, 185, 129, 255))
        d.text((sx0 + 104, sy0 + 454), "Confirm Payment", font=load_font(25, bold=True), fill=(6, 78, 59, 255))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(ph), SAFE_X1 - 465, SY + 8,
                delay=0.25, dur=0.58, anim="pop_spring", float_amp=5.0, float_speed=1.7,
                focus_slot=3, glow_rgb=EMERALD, pointer_anchor=(0.80, 0.13), border_radius=42,
            )
        )
        return sc

    # 2. HOOK: Broken Khmer UI
    if visual_key == "hook_kh_broken":
        sc = MotionScene(ROSE, fx_mode="glitch", focus_step_sec=2.6)
        sc.layers.extend(make_header_layers("🚨 SWITCH TO KHMER  ->  4 INSTANT BUGS", ROSE, "💥 ប្តូរមកភាសាខ្មែរភ្លាម... UI ខូច 4 កន្លែង!", "Real bugs every Cambodian junior mobile dev hits on day one"))

        errs = [
            ("✂️", "BUG 01", "ដាច់សក់ & ដាច់ជើងអក្សរ", "Clipped ascenders/subscripts in buttons & inputs"),
            ("🧩", "BUG 02", "បាក់បន្ទាត់ខុស & កាត់ដាច់ជើង", ".substring() splits Khmer clusters mid-glyph"),
            ("🎨", "BUG 03", "Font លាយអង់គ្លេសមិនស្អាត", "Mismatched metrics & Android/iOS custom font trap"),
            ("🔍", "BUG 04", "Search អក្សរខ្មែររកមិនឃើញ", "Hidden \\u200B ZWSP & mismatched Unicode order"),
        ]
        for idx, (emo, tag, km, desc) in enumerate(errs):
            im, d = make_card(1055, 148, ROSE, fill=(32, 18, 32, 242))
            draw_box(d, (22, 42, 144, 104), 16, (244, 63, 94, 58), ROSE + (255,), 2)
            paste_emoji(im, emo, 52, 73, 30)
            d.text((76, 61), tag[-2:], font=load_font(22, mono=True, bold=True), fill=ROSE + (255,))
            im.alpha_composite(render_khmer_png(km, 34, 860, "FFF1F2", "left"), (156, 8))
            d.text((178, 98), desc, font=load_font(21), fill=(253, 164, 175, 255))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(im), SX, SY + 10 + idx * 168,
                    delay=0.18 + idx * 0.25, dur=0.45, anim="slide_left", slide_dist=58,
                    focus_slot=idx, glow_rgb=ROSE, pointer_anchor=(0.86, 0.52),
                )
            )

        ph, d, (sx0, sy0, sx1, sy1) = make_phone_mockup(455, 650, ROSE, "KH BUG")
        draw_box(d, (sx1 - 122, sy0 + 12, sx1 - 10, sy0 + 48), 18, (244, 63, 94, 70), ROSE + (255,), 2)
        d.text((sx1 - 104, sy0 + 20), "EN  |  KH", font=load_font(17, bold=True), fill=ROSE + (255,))
        d.text((sx0 + 16, sy0 + 16), "PayKH App", font=load_font(26, bold=True), fill=TEXT_WHITE + (255,))
        draw_box(d, (sx0 + 14, sy0 + 70, sx1 - 14, sy0 + 124), 14, (45, 20, 32, 255), ROSE + (255,), 2)
        ph.alpha_composite(render_khmer_png("ភ្នំពេញ", 27, 260, "F8FAFC", "left"), (sx0 + 20, sy0 + 60))
        d.text((sx0 + 20, sy0 + 138), "0 Results Found  [X]", font=load_font(18, bold=True), fill=ROSE + (255,))
        draw_box(d, (sx0 + 14, sy0 + 180, sx1 - 14, sy0 + 392), 20, (38, 22, 34, 255), ROSE + (220,), 2)
        ph.alpha_composite(render_khmer_png("ទូទាត់ប្រាក់ $25.00", 28, 360, "FDA4AF", "left"), (sx0 + 20, sy0 + 182))
        ph.alpha_composite(render_khmer_png("ប្រទេសកម្◌...", 27, 340, "FBBF24", "left"), (sx0 + 20, sy0 + 266))
        d.text((sx0 + 32, sy0 + 340), "Font □□□  +  Broken wrap!", font=load_font(20, mono=True), fill=ROSE + (255,))
        draw_box(d, (sx0 + 14, sy0 + 432, sx1 - 14, sy0 + 486), 14, (190, 18, 60, 255), (253, 164, 175, 255), 2)
        paste_clipped_into(ph, "បញ្ជាក់ការទូទាត់ប្រាក់", (sx0 + 18, sy0 + 434, sx1 - 18, sy0 + 484), font_size=28)
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(ph), SAFE_X1 - 465, SY + 10,
                delay=0.15, dur=0.52, anim="pop_spring", float_amp=5.0, float_speed=2.1,
                focus_slot=4, glow_rgb=ROSE, pointer_anchor=(0.55, 0.78), border_radius=42,
            )
        )
        return sc

    # 3. HOOK: Hero Title Slam
    if visual_key == "hook_title_slam":
        sc = MotionScene(CYAN, focus_step_sec=2.0)
        frame, d = make_card(1500, 760, CYAN, fill=(15, 23, 42, 238), radius=34, border_w=3)
        pill_txt = "🚀 CAMBODIA MOBILE DEV SERIES  •  1080P FULL HD"
        p_im = render_khmer_png(pill_txt, 22, 900, "38BDF8", "center", 0, "Battambang-Bold")
        pbb = p_im.getbbox()
        if pbb:
            p_im = p_im.crop(pbb)
        pw = p_im.width + 44
        draw_box(d, (750 - pw // 2, 46, 750 + pw // 2, 94), 24, (56, 189, 248, 42), CYAN + (255,), 2)
        frame.alpha_composite(p_im, (750 - p_im.width // 2, 46 + (48 - p_im.height) // 2))
        sc.layers.append(MotionLayer(pil_to_bgra(frame), (W - 1500) // 2, 148, delay=0.0, dur=0.45, anim="fade"))

        t1 = render_khmer_png("🔥 បញ្ហាអក្សរខ្មែរដាច់ជើង & បាក់បន្ទាត់", 64, 1420, "F8FAFC", "center", 1, "Battambang-Black")
        sc.layers.append(MotionLayer(pil_to_bgra(t1), (W - t1.width) // 2, 278, delay=0.14, dur=0.95, anim="typewriter", caret_color_bgr=(248, 189, 56)))
        t2 = render_khmer_png("⚡ វិធីដោះស្រាយ 100% ក្នុង Mobile App", 54, 1380, "FBBF24", "center", 1, "Battambang-Bold")
        sc.layers.append(MotionLayer(pil_to_bgra(t2), (W - t2.width) // 2, 434, delay=0.52, dur=0.88, anim="typewriter", caret_color_bgr=(36, 191, 251)))

        stacks = [
            ("flutter", "wobble", "Flutter / Dart", CYAN),
            ("react", "spin", "React Native", (99, 102, 241)),
            ("swift", "wobble", "iOS SwiftUI", PINK),
            ("android", "wobble", "Android Compose", EMERALD),
        ]
        sw, gap = 322, 24
        total_sw = 4 * sw + 3 * gap
        sx = (W - total_sw) // 2
        for idx, (logo_name, lmode, name, col) in enumerate(stacks):
            pm, pd = make_card(sw, 94, col, fill=(col[0], col[1], col[2], 38), radius=24, border_w=3)
            fs = load_font(24, bold=True)
            pd.text((88, 32), name, font=fs, fill=TEXT_WHITE + (255,))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(pm), sx + idx * (sw + gap), 668,
                    delay=0.58 + idx * 0.14, dur=0.48, anim="pop_spring", float_amp=4.0, float_phase=idx * 0.8,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.68, 0.55),
                    border_radius=24,
                    inner_logo=(logo_name, 48, 46, 47, lmode),
                )
            )
        return sc

    # 4. ANATOMY: English vs Khmer
    if visual_key == "anatomy_en_vs_kh":
        sc = MotionScene(CYAN, focus_step_sec=3.0)
        sc.layers.extend(make_header_layers("📐 TYPOGRAPHY ANATOMY", CYAN, "🤔 ហេតុអ្វីអក្សរខ្មែរចូលចិត្តខូចលើ Mobile App?", "English runs flat on 1 horizontal band — Khmer stacks 3 vertical layers!"))

        left, d = make_card(775, 630, CYAN)
        paste_emoji(left, "✅", 56, 56, 36)
        d.text((88, 36), "English / Latin Script", font=load_font(33, bold=True), fill=CYAN + (255,))
        d.line((40, 210, 735, 210), fill=CYAN + (220,), width=3)
        d.line((40, 360, 735, 360), fill=EMERALD + (220,), width=3)
        d.text((44, 174), "Cap Height", font=load_font(20, mono=True), fill=CYAN + (255,))
        d.text((44, 374), "Baseline", font=load_font(20, mono=True), fill=EMERALD + (255,))
        d.text((155, 200), "Hello App", font=load_font(114, bold=True), fill=TEXT_WHITE + (255,))
        d.text((40, 520), "Fits neatly inside default 1.2x lineHeight", font=load_font(25), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(left), SX, SY + 18,
                delay=0.22, dur=0.52, anim="slide_left", slide_dist=55,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.62, 0.45),
            )
        )

        right, d = make_card(775, 630, ROSE, fill=(32, 18, 32, 242))
        paste_emoji(right, "⚠️", 56, 56, 36)
        d.text((88, 36), "Khmer Unicode (3 Vertical Layers)", font=load_font(32, bold=True), fill=ROSE + (255,))
        d.rectangle((40, 210, 735, 360), fill=(52, 18, 32, 255), outline=ROSE + (255,), width=3)
        d.text((44, 174), "Default English Box -> CLIPS TOP & BOTTOM!", font=load_font(19, mono=True, bold=True), fill=ROSE + (255,))
        km_big = render_khmer_png("ស្ត្រី ក្រុមហ៊ុន", 108, 700, "F8FAFC", "center", 1, "Battambang-Black")
        right.alpha_composite(km_big, ((775 - km_big.width) // 2, 140))
        right.alpha_composite(render_khmer_png("🔥 ស្រៈលើ + ព្យញ្ជនៈ + ជើងត្រួត ២ ជាន់!", 31, 700, "FBBF24", "left"), (24, 496))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(right), SAFE_X1 - 775, SY + 18,
                delay=0.45, dur=0.55, anim="slide_right", slide_dist=55, float_amp=4.0,
                focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.52, 0.48),
            )
        )
        return sc

    # 5. ANATOMY: 3 Vertical Zones
    if visual_key == "anatomy_3zones":
        sc = MotionScene(AMBER, fx_mode="zones", focus_step_sec=2.8)
        sc.layers.extend(make_header_layers("📐 3 VERTICAL ZONES", AMBER, "⚡ រចនាសម្ព័ន្ធ 3 ជាន់បញ្ឈរនៃអក្សរខ្មែរ", "Base consonant + 2 stacked subscripts + above-base vowel = 3 vertical layers!"))

        spec, d = make_card(710, 630, (71, 85, 105), fill=(15, 23, 42, 248))
        d.rectangle((28, 92, 682, 210), fill=(52, 44, 24, 255), outline=AMBER + (255,), width=2)
        d.rectangle((28, 210, 682, 366), fill=(18, 42, 62, 255), outline=CYAN + (255,), width=2)
        d.rectangle((28, 366, 682, 534), fill=(54, 24, 48, 255), outline=PINK + (255,), width=2)
        km_spec = render_khmer_png("ស្ត្រី  ខ្ញុំ  គ្រូ", 112, 660, "FFFFFF", "center", 1, "Battambang-Black")
        spec.alpha_composite(km_spec, ((710 - km_spec.width) // 2, 146))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(spec), SX, SY + 18,
                delay=0.18, dur=0.52, anim="pop_spring", float_amp=4.0,
                focus_slot=3, glow_rgb=AMBER, pointer_anchor=(0.45, 0.55),
            )
        )

        zones = [
            ("⬆️", "ZONE 1 — TOP", "ស្រៈលើ & វណ្ណយុត្តិ (ី, ៉, ៊, ័, ៍)", "Ascenders extend high above normal Latin cap-height", AMBER),
            ("➡️", "ZONE 2 — MIDDLE", "ព្យញ្ជនៈគោល (ស, ខ, គ, ក)", "Main base consonant line sitting on the baseline", CYAN),
            ("⬇️", "ZONE 3 — BOTTOM", "ជើងអក្សរត្រួត ១–២ ជាន់ (្ដ, ្រ, ុ)", "Double-stacked subscripts push far below baseline!", PINK),
        ]
        for idx, (emo, tag, km, desc, col) in enumerate(zones):
            zm, zd = make_card(845, 190, col)
            paste_emoji(zm, emo, 46, 36, 28)
            zd.text((76, 22), tag, font=load_font(20, mono=True, bold=True), fill=col + (255,))
            zm.alpha_composite(render_khmer_png(km, 36, 780, "F8FAFC", "left"), (16, 46))
            zd.text((30, 142), desc, font=load_font(22), fill=TEXT_MUTED + (255,))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(zm), SAFE_X1 - 845, SY + 18 + idx * 220,
                    delay=0.35 + idx * 0.25, dur=0.48, anim="slide_right", slide_dist=56,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.82, 0.50),
                )
            )
        return sc

    # 6. BUG #1: Clipping Problem
    if visual_key == "bug1_clip_problem":
        sc = MotionScene(ROSE, focus_step_sec=3.0)
        sc.layers.extend(make_header_layers("✂️ BUG #1  •  ASCENDER & DESCENDER CLIPPING", ROSE, "🚨 បញ្ហាទី 1: ដាច់សក់ & ដាច់ជើងអក្សរលើ Button / Input", "Why tight fixed heights & disabled font padding chop Khmer text"))

        demo, d = make_card(870, 634, ROSE, fill=(28, 16, 28, 245))
        paste_emoji(demo, "💥", 48, 42, 30)
        d.text((78, 28), "WHAT HAPPENS IN PRODUCTION", font=load_font(23, mono=True, bold=True), fill=ROSE + (255,))
        d.text((34, 96), "TextField (height: 36px — TOO TIGHT!)", font=load_font(21), fill=TEXT_MUTED + (255,))
        draw_box(d, (34, 132, 836, 188), 12, (15, 23, 42, 255), ROSE + (255,), 2)
        paste_clipped_into(demo, "បញ្ចូលឈ្មោះស្ត្រី និង ក្រុមហ៊ុនរបស់អ្នក", (40, 134, 828, 186), font_size=30)

        d.text((34, 242), "Primary Button (lineHeight: 1.0 — CHOPPED!)", font=load_font(21), fill=TEXT_MUTED + (255,))
        draw_box(d, (34, 278, 640, 338), 14, (225, 29, 72, 255))
        paste_clipped_into(demo, "បញ្ជាក់ការទូទាត់ប្រាក់ឥឡូវនេះ", (42, 280, 630, 336), font_size=30)

        paste_emoji(demo, "✅", 48, 422, 28)
        d.text((76, 408), "AFTER FIX (lineHeight: 1.7 + vertical padding):", font=load_font(22, bold=True), fill=EMERALD + (255,))
        draw_box(d, (34, 450, 640, 548), 18, (16, 185, 129, 255))
        ok_km = render_khmer_png("បញ្ជាក់ការទូទាត់ប្រាក់ឥឡូវនេះ", 32, 580, "064E3B", "center")
        demo.alpha_composite(ok_km, (34 + (606 - ok_km.width) // 2, 450 + (98 - ok_km.height) // 2))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(demo), SX, SY + 16,
                delay=0.20, dur=0.50, anim="slide_left", slide_dist=52,
                focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.45, 0.48),
            )
        )

        causes = [
            ("⚠️", "CAUSE 01", "កំណត់ Fixed Height តូចពេក", "Wrapping Text or TextField inside\nSizedBox(height: 36) or height: 24"),
            ("🚫", "CAUSE 02", "lineHeight តូច / បិទ FontPadding", "lineHeight < 1.5x or setting\nincludeFontPadding: false on Android"),
        ]
        for idx, (emo, tag, km, desc) in enumerate(causes):
            cm, cd = make_card(690, 298, ROSE)
            paste_emoji(cm, emo, 46, 38, 30)
            cd.text((76, 26), tag, font=load_font(21, mono=True, bold=True), fill=AMBER + (255,))
            cm.alpha_composite(render_khmer_png(km, 34, 640, "F8FAFC", "left"), (14, 62))
            cd.text((30, 174), desc, font=load_font(23), fill=TEXT_MUTED + (255,))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(cm), SAFE_X1 - 690, SY + 16 + idx * 336,
                    delay=0.40 + idx * 0.28, dur=0.48, anim="slide_right", slide_dist=56,
                    focus_slot=idx + 1, glow_rgb=AMBER if idx == 0 else ROSE, pointer_anchor=(0.76, 0.45),
                )
            )
        return sc

    # 7. BUG #1: Flutter Code Fix
    if visual_key == "bug1_flutter_code":
        sc = MotionScene(CYAN, focus_step_sec=4.2)
        sc.layers.extend(make_header_layers("BUG #1 FIX  •  FLUTTER / DART", CYAN, "✅ វិធីកែដាច់ជើងអក្សរក្នុង Flutter", "Use height: 1.6–1.8 + contentPadding (and watch out for StrutStyle!)"))
        sc.layers.append(make_floating_logo_layer("flutter", SAFE_X1 - 164, SAFE_Y0 + 14, size=74, delay=0.20, spin=False, phase=0.0))
        sc.layers.append(make_floating_logo_layer("dart", SAFE_X1 - 78, SAFE_Y0 + 18, size=68, delay=0.34, spin=False, phase=1.4))
        sc.ides.append(
            make_animated_ide(
                SX, SY + 14, 1110, 640, "khmer_input.dart",
                [
                    ("// BAD: Fixed height slices Khmer subscripts & vowels", "comment"),
                    ("SizedBox(height: 36, child: TextField(", "bad"),
                    ("  style: TextStyle(fontSize: 16, height: 1.0),", "bad"),
                    ("));", "bad"),
                    ("", "normal"),
                    ("// GOOD: Generous line height + contentPadding", "comment"),
                    ("TextField(", "normal"),
                    ("  style: const TextStyle(", "normal"),
                    ("    fontFamily: 'Battambang',", "good"),
                    ("    fontSize: 16,", "normal"),
                    ("    height: 1.7,  // Room for 3 Khmer layers!", "highlight"),
                    ("  ),", "normal"),
                    ("  decoration: const InputDecoration(", "normal"),
                    ("    contentPadding: EdgeInsets.symmetric(", "good"),
                    ("      horizontal: 14, vertical: 12,", "good"),
                    ("    ),", "normal"),
                    ("  ),", "normal"),
                    (");", "normal"),
                ],
                font_size=20,
                badge=("FLUTTER FIX", EMERALD),
                delay=0.20,
                line_stagger=0.18,
                focus_slot=0,
                glow_rgb=CYAN,
                pointer_anchor=(0.48, 0.62),
            )
        )
        ph, d, (sx0, sy0, sx1, sy1) = make_phone_mockup(450, 640, EMERALD, "Flutter OK")
        d.text((sx0 + 16, sy0 + 24), "BEFORE (height: 36)", font=load_font(19, bold=True), fill=ROSE + (255,))
        draw_box(d, (sx0 + 16, sy0 + 58, sx1 - 16, sy0 + 106), 10, (38, 18, 30, 255), ROSE + (255,), 2)
        paste_clipped_into(ph, "កំពុងដំណើរការទូទាត់", (sx0 + 20, sy0 + 60, sx1 - 20, sy0 + 104), font_size=27)

        d.text((sx0 + 16, sy0 + 166), "AFTER (height: 1.7 + padding)", font=load_font(19, bold=True), fill=EMERALD + (255,))
        draw_box(d, (sx0 + 16, sy0 + 204, sx1 - 16, sy0 + 294), 16, (16, 40, 42, 255), EMERALD + (255,), 2)
        ok_txt = render_khmer_png("កំពុងដំណើរការទូទាត់", 28, 370, "ECFDF5", "center")
        ph.alpha_composite(ok_txt, (sx0 + 16 + (sx1 - sx0 - 32 - ok_txt.width) // 2, sy0 + 208 + (90 - ok_txt.height) // 2))

        draw_box(d, (sx0 + 16, sy0 + 354, sx1 - 16, sy0 + 454), 18, (16, 185, 129, 255))
        btn_txt = render_khmer_png("✅ បញ្ជាក់ការទូទាត់", 29, 360, "064E3B", "center")
        ph.alpha_composite(btn_txt, (sx0 + 16 + (sx1 - sx0 - 32 - btn_txt.width) // 2, sy0 + 358 + (100 - btn_txt.height) // 2))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(ph), SAFE_X1 - 450, SY + 14,
                delay=0.35, dur=0.55, anim="pop_spring", float_amp=5.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.72), border_radius=42,
            )
        )
        return sc

    # 8. BUG #1: React Native Code Fix
    if visual_key == "bug1_rn_code":
        sc = MotionScene(VIOLET, focus_step_sec=4.2)
        sc.layers.extend(make_header_layers("BUG #1 FIX  •  REACT NATIVE", VIOLET, "⚠️ វិធីកែដាច់ជើងអក្សរក្នុង React Native (Android Trap!)", "NEVER turn off includeFontPadding on Android for Khmer apps!"))
        sc.layers.append(make_floating_logo_layer("react", SAFE_X1 - 92, SAFE_Y0 + 10, size=84, delay=0.20, spin=True))
        sc.ides.append(
            make_animated_ide(
                SX, SY + 14, 1085, 636, "KhmerText.tsx",
                [
                    ("// BAD: Foreign tutorials say false -> CHOPS KHMER!", "comment"),
                    ("const badStyle = {", "bad"),
                    ("  fontSize: 16,", "bad"),
                    ("  height: 24,", "bad"),
                    ("  includeFontPadding: false, // Clips on Android!", "bad"),
                    ("};", "bad"),
                    ("", "normal"),
                    ("// GOOD: Crisp unclipped Khmer on Android & iOS", "comment"),
                    ("const goodStyle = {", "normal"),
                    ("  fontFamily: 'Battambang-Regular',", "good"),
                    ("  fontSize: 16,", "normal"),
                    ("  lineHeight: 28,            // >= 1.6x - 1.75x", "good"),
                    ("  includeFontPadding: true,  // ALWAYS true!", "highlight"),
                    ("  paddingVertical: 4,        // Avoid fixed height", "good"),
                    ("};", "normal"),
                ],
                font_size=21,
                badge=("REACT NATIVE", VIOLET),
                delay=0.18,
                line_stagger=0.20,
                focus_slot=0,
                glow_rgb=VIOLET,
                pointer_anchor=(0.48, 0.74),
            )
        )
        card, d = make_card(475, 636, AMBER, fill=(24, 24, 48, 245), border_w=3)
        paste_emoji(card, "🚨", 48, 44, 34)
        d.text((80, 30), "ANDROID TRAP ALERT", font=load_font(23, mono=True, bold=True), fill=AMBER + (255,))
        card.alpha_composite(render_khmer_png("កុំបិទ includeFontPadding!", 32, 420, "F8FAFC", "left"), (14, 80))
        d.text((30, 192), "Safe Khmer lineHeight Table:", font=load_font(21, bold=True), fill=CYAN + (255,))
        rows = [("fontSize: 14", "-> 24px"), ("fontSize: 16", "-> 28px"), ("fontSize: 20", "-> 34px"), ("fontSize: 24", "-> 40px")]
        for i, (a, b) in enumerate(rows):
            ry = 248 + i * 82
            draw_box(d, (26, ry, 448, ry + 62), 14, (15, 23, 42, 255), CYAN + (140,), 1)
            d.text((46, ry + 18), f"{a:<14} {b}", font=load_font(21, mono=True, bold=True), fill=EMERALD + (255,))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(card), SAFE_X1 - 475, SY + 14,
                delay=0.35, dur=0.52, anim="slide_right", slide_dist=52, float_amp=4.0,
                focus_slot=1, glow_rgb=AMBER, pointer_anchor=(0.56, 0.56),
            )
        )
        return sc

    # 9. BUG #1: Native Android & iOS
    if visual_key == "bug1_native_code":
        sc = MotionScene(EMERALD, focus_step_sec=4.0)
        sc.layers.extend(make_header_layers("BUG #1 FIX  •  NATIVE ANDROID & iOS", EMERALD, "🚀 វិធីកែក្នុង Android Jetpack Compose & iOS SwiftUI", "Keep native font padding on Compose & generous lineSpacing on SwiftUI"))
        sc.layers.append(make_floating_logo_layer("android", SAFE_X1 - 244, SAFE_Y0 + 16, size=70, delay=0.18, spin=False, phase=0.0))
        sc.layers.append(make_floating_logo_layer("kotlin", SAFE_X1 - 160, SAFE_Y0 + 18, size=66, delay=0.30, spin=False, phase=1.0))
        sc.layers.append(make_floating_logo_layer("swift", SAFE_X1 - 78, SAFE_Y0 + 16, size=70, delay=0.42, spin=False, phase=2.0))
        sc.ides.append(
            make_animated_ide(
                SX, SY + 18, 778, 624, "KhmerText.kt (Android Compose)",
                [
                    ("// Android Jetpack Compose", "comment"),
                    ("Text(", "normal"),
                    ("  text = khmerButtonLabel,", "normal"),
                    ("  fontSize = 16.sp,", "normal"),
                    ("  lineHeight = 28.sp,", "good"),
                    ("  style = LocalTextStyle.current.copy(", "normal"),
                    ("    platformStyle = PlatformTextStyle(", "highlight"),
                    ("      includeFontPadding = true", "highlight"),
                    ("    )", "highlight"),
                    ("  ),", "normal"),
                    ("  modifier = Modifier.padding(vertical = 4.dp)", "good"),
                    (")", "normal"),
                ],
                font_size=20,
                badge=("KOTLIN", EMERALD),
                delay=0.18,
                line_stagger=0.18,
                focus_slot=0,
                glow_rgb=EMERALD,
                pointer_anchor=(0.56, 0.56),
            )
        )
        sc.ides.append(
            make_animated_ide(
                SAFE_X1 - 778, SY + 18, 778, 624, "KhmerView.swift (iOS SwiftUI)",
                [
                    ("// iOS SwiftUI", "comment"),
                    ("Text(khmerButtonLabel)", "normal"),
                    ("  .font(.custom(", "normal"),
                    ("    \"Battambang-Regular\",", "good"),
                    ("    size: 16", "normal"),
                    ("  ))", "normal"),
                    ("  .lineSpacing(6)", "highlight"),
                    ("  .padding(.vertical, 4)", "good"),
                    ("  .fixedSize(", "normal"),
                    ("    horizontal: false,", "normal"),
                    ("    vertical: true  // Never clip!", "good"),
                    ("  )", "normal"),
                ],
                font_size=20,
                badge=("SWIFTUI", PINK),
                delay=0.45,
                line_stagger=0.18,
                focus_slot=1,
                glow_rgb=PINK,
                pointer_anchor=(0.48, 0.54),
            )
        )
        return sc

    # 10. BUG #2: ZWSP Diagram
    if visual_key == "bug2_zwsp_diagram":
        sc = MotionScene(CYAN, focus_step_sec=3.2)
        sc.layers.extend(make_header_layers("🔗 BUG #2  •  LINE WRAPPING & ZWSP", CYAN, "🧩 បញ្ហាទី 2: ហេតុអ្វីអក្សរខ្មែរបាក់បន្ទាត់ខុសកន្លែង?", "Khmer has no visible spaces between words — it uses Zero-Width Space (\\u200B)"))

        en_card, d = make_card(SAFE_W, 240, CYAN)
        d.text((34, 24), "ENGLISH: Visible spaces separate words", font=load_font(22, mono=True, bold=True), fill=CYAN + (255,))
        wx = 44
        words_en = ["Mobile", "Developer", "in", "Cambodia"]
        for wi, w_txt in enumerate(words_en):
            fw = load_font(42, bold=True)
            tw = int(d.textlength(w_txt, font=fw)) + 40
            draw_box(d, (wx, 94, wx + tw, 178), 16, (30, 41, 59, 255), CYAN + (220,), 2)
            d.text((wx + 20, 110), w_txt, font=fw, fill=TEXT_WHITE + (255,))
            wx += tw + 16
            if wi < len(words_en) - 1:
                draw_box(d, (wx, 110, wx + 88, 162), 12, (56, 189, 248, 45), CYAN + (180,), 1)
                d.text((wx + 12, 124), "SPACE", font=load_font(18, mono=True, bold=True), fill=CYAN + (255,))
                wx += 104
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(en_card), SX, SY + 22,
                delay=0.20, dur=0.48, anim="slide_left", slide_dist=54,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.35, 0.56),
            )
        )

        km_card, d = make_card(SAFE_W, 338, AMBER, fill=(28, 22, 42, 244))
        paste_emoji(km_card, "💡", 48, 40, 30)
        d.text((76, 26), "KHMER: Continuous script — invisible \\u200B (ZWSP) marks safe line breaks!", font=load_font(22, mono=True, bold=True), fill=AMBER + (255,))
        words_km = ["សួស្តី", "អ្នកអភិវឌ្ឍន៍", "កម្មវិធីទូរស័ព្ទ", "នៅកម្ពុជា"]
        wx = 34
        for wi, w_txt in enumerate(words_km):
            im = render_khmer_png(w_txt, 40, 440, "F8FAFC", "center")
            bw = im.width + 8
            draw_box(d, (wx, 108, wx + bw, 256), 18, (30, 41, 59, 255), EMERALD + (210,), 2)
            km_card.alpha_composite(im, (wx + 4, 108 + (148 - im.height) // 2))
            wx += bw + 10
            if wi < len(words_km) - 1:
                draw_box(d, (wx, 130, wx + 86, 232), 14, (251, 191, 36, 48), AMBER + (255,), 2)
                d.text((wx + 8, 156), "\\u200B", font=load_font(18, mono=True, bold=True), fill=AMBER + (255,))
                d.text((wx + 16, 186), "ZWSP", font=load_font(17, mono=True), fill=TEXT_WHITE + (255,))
                wx += 96
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(km_card), SX, SY + 298,
                delay=0.52, dur=0.52, anim="slide_right", slide_dist=54, float_amp=3.5,
                focus_slot=1, glow_rgb=AMBER, pointer_anchor=(0.48, 0.56),
            )
        )
        return sc

    # 11. BUG #2: Scissor Substring Demo
    if visual_key == "bug2_scissor_demo":
        sc = MotionScene(ROSE, fx_mode="scissor", focus_step_sec=3.0)
        sc.layers.extend(make_header_layers("✂️ BUG #2  •  NEVER USE .substring() ON KHMER!", ROSE, "🚫 កុំកាត់អក្សរខ្មែរដោយ .substring(0, 8) ឲ្យសោះ!", "A single Khmer syllable contains multiple UTF-16 code units — slicing breaks it!"))

        bar, d = make_card(SAFE_W, 272, (71, 85, 105))
        d.text((34, 24), "Inside UTF-16 memory: 1 visual Khmer syllable = 4+ UTF-16 code units!", font=load_font(23, mono=True, bold=True), fill=CYAN + (255,))
        units = [
            ("ក", "U+1780", "Base", CYAN),
            ("្", "U+17D2", "COENG", ROSE),
            ("រ", "U+179A", "Subscript", VIOLET),
            ("ុ", "U+17BB", "Vowel", AMBER),
            ("ម", "U+1798", "Final", EMERALD),
        ]
        ux = 36
        for i, (ch, code, lbl, col) in enumerate(units):
            draw_box(d, (ux, 82, ux + 272, 222), 18, (col[0], col[1], col[2], 35), col + (245,), 2)
            im = render_khmer_png(ch, 50, 110, "FFFFFF", "center")
            bar.alpha_composite(im, (ux + 12, 80))
            d.text((ux + 116, 108), code, font=load_font(22, mono=True, bold=True), fill=col + (255,))
            d.text((ux + 116, 146), lbl, font=load_font(21), fill=TEXT_MUTED + (255,))
            ux += 312
        d.line((636, 62, 636, 244), fill=ROSE + (255,), width=5)
        draw_box(d, (528, 222, 744, 258), 12, (225, 29, 72, 255))
        d.text((542, 230), "CUT BY .substring()!", font=load_font(17, mono=True, bold=True), fill=TEXT_WHITE + (255,))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(bar), SX, SY + 14,
                delay=0.18, dur=0.48, anim="slide_up",
                focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.40, 0.72),
            )
        )

        bad, d = make_card(775, 326, ROSE, fill=(38, 16, 28, 244))
        paste_emoji(bad, "❌", 48, 42, 32)
        d.text((78, 28), "BAD: .substring(0, 8)", font=load_font(25, mono=True, bold=True), fill=ROSE + (255,))
        bad.alpha_composite(render_khmer_png("ប្រទេសកម្◌...", 54, 700, "FDA4AF", "left"), (22, 86))
        d.text((34, 246), "Leaves broken dangling Coeng / dotted circle!", font=load_font(22), fill=(253, 164, 175, 255))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(bad), SX, SY + 324,
                delay=0.45, dur=0.48, anim="slide_left", slide_dist=50,
                focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.60, 0.50),
            )
        )

        good, d = make_card(775, 326, EMERALD, fill=(14, 38, 36, 244))
        paste_emoji(good, "✅", 48, 42, 32)
        d.text((78, 28), "GOOD: Grapheme-Safe Truncation", font=load_font(25, mono=True, bold=True), fill=EMERALD + (255,))
        good.alpha_composite(render_khmer_png("ប្រទេសកម្ពុជា...", 54, 700, "A7F3D0", "left"), (22, 86))
        d.text((34, 246), "Clean cluster boundaries on every single device!", font=load_font(22), fill=(110, 231, 183, 255))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(good), SAFE_X1 - 775, SY + 324,
                delay=0.68, dur=0.50, anim="pop_spring", float_amp=4.0,
                focus_slot=2, glow_rgb=EMERALD, pointer_anchor=(0.60, 0.50),
            )
        )
        return sc

    # 12. BUG #2: Grapheme Code Fixes
    if visual_key == "bug2_grapheme_code":
        sc = MotionScene(EMERALD, focus_step_sec=4.2)
        sc.layers.extend(make_header_layers("🛡️ BUG #2 FIX  •  UI ELLIPSIS + GRAPHEME CLUSTERS", EMERALD, "✅ 2 វិធីកាត់អក្សរខ្មែរឲ្យស្អាត 100% គ្រប់ Stack", "Step 1: Let UI engine truncate (maxLines)  |  Step 2: Use Grapheme APIs in code"))
        sc.layers.append(make_floating_logo_layer("flutter", SAFE_X1 - 310, SAFE_Y0 + 16, size=64, delay=0.18, spin=False, phase=0.0))
        sc.layers.append(make_floating_logo_layer("react", SAFE_X1 - 232, SAFE_Y0 + 14, size=68, delay=0.28, spin=True, phase=0.8))
        sc.layers.append(make_floating_logo_layer("android", SAFE_X1 - 152, SAFE_Y0 + 16, size=64, delay=0.38, spin=False, phase=1.6))
        sc.layers.append(make_floating_logo_layer("swift", SAFE_X1 - 74, SAFE_Y0 + 16, size=64, delay=0.48, spin=False, phase=2.4))
        sc.ides.append(
            make_animated_ide(
                SX, SY + 18, 778, 624, "flutter_grapheme.dart",
                [
                    ("// 1. UI: Let Flutter truncate cleanly!", "comment"),
                    ("Text(", "normal"),
                    ("  khmerTitle,", "normal"),
                    ("  maxLines: 2,", "good"),
                    ("  overflow: TextOverflow.ellipsis,", "good"),
                    (")", "normal"),
                    ("", "normal"),
                    ("// 2. Code: Use package:characters", "comment"),
                    ("import 'package:characters/characters.dart';", "keyword"),
                    ("", "normal"),
                    ("final safe = text.characters.take(8).toString();", "highlight"),
                ],
                font_size=20,
                badge=("FLUTTER", CYAN),
                delay=0.18,
                line_stagger=0.18,
                focus_slot=0,
                glow_rgb=CYAN,
                pointer_anchor=(0.56, 0.68),
            )
        )
        sc.ides.append(
            make_animated_ide(
                SAFE_X1 - 778, SY + 18, 778, 624, "rn_android_ios_safe.ts",
                [
                    ("// React Native UI:", "comment"),
                    ("<Text numberOfLines={2} ellipsizeMode=\"tail\">", "good"),
                    ("", "normal"),
                    ("// React Native / JS Code (Intl.Segmenter):", "comment"),
                    ("const seg = new Intl.Segmenter('km', {", "highlight"),
                    ("  granularity: 'grapheme',", "highlight"),
                    ("});", "highlight"),
                    ("const safe = [...seg.segment(str)].slice(0, 8)", "good"),
                    ("  .map(s => s.segment).join('');", "good"),
                    ("", "normal"),
                    ("// Android: BreakIterator.getCharacterInstance()", "keyword"),
                    ("// iOS Swift: text.prefix(8) -> Built-in safe!", "good"),
                ],
                font_size=19,
                badge=("RN / NATIVE", VIOLET),
                delay=0.42,
                line_stagger=0.18,
                focus_slot=1,
                glow_rgb=VIOLET,
                pointer_anchor=(0.52, 0.52),
            )
        )
        return sc

    # 13. BUG #3: 4-Font Showdown
    if visual_key == "bug3_font_showdown":
        sc = MotionScene(AMBER, focus_step_sec=2.8)
        sc.layers.extend(make_header_layers("🎨 BUG #3  •  KHMER FONT SHOWDOWN", AMBER, "⭐ ប្រៀបធៀប Font ខ្មែរសម្រាប់ Mobile UI", "Stop using legacy Limon/ABC fonts — pick modern OpenType Unicode fonts!"))

        cards = [
            ("❌", "NON-UNICODE", "Limon / Legacy", "AVOID", ROSE, "□□□  ក ្ រ ុ ម", "Detached subscripts & tofu boxes on Android/iOS", "Battambang-Regular"),
            ("⚠️", "SYSTEM DEFAULT", "iOS vs Android", "INCONSISTENT", AMBER, "ទូទាត់ $25.00", "Looks totally different across Samsung, Xiaomi, iPhone", "KhmerSangamMN"),
            ("✅", "GOOGLE FONTS", "Noto Sans Khmer", "GREAT", CYAN, "ទូទាត់ $25.00", "Rock-solid Unicode standard with full weight range", "Battambang-Bold"),
            ("⭐", "TOP UI PICKS", "Battambang / Kantumruy", "BEST PICK", EMERALD, "ទូទាត់ $25.00", "Ultra-readable Khmer curves + clean Latin metrics!", "Battambang-Bold"),
        ]
        cw, gap = 382, 24
        for idx, (emo, sub, title, badge, col, sample, desc, fname) in enumerate(cards):
            is_best = badge == "BEST PICK"
            im, d = make_card(cw, 622, col, fill=(18, 36, 42, 248) if is_best else (19, 28, 49, 240), border_w=4 if is_best else 2)
            paste_emoji(im, emo, 42, 42, 32)
            d.text((70, 26), sub, font=load_font(16, mono=True, bold=True), fill=col + (255,))
            d.text((24, 68), title, font=load_font(25, bold=True), fill=TEXT_WHITE + (255,))
            bw = int(d.textlength(badge, font=load_font(17, bold=True))) + 28
            draw_box(d, (24, 114, 24 + bw, 150), 14, (col[0], col[1], col[2], 50), col + (245,), 2)
            d.text((38, 121), badge, font=load_font(17, bold=True), fill=col + (255,))

            draw_box(d, (20, 180, cw - 20, 384), 18, (11, 17, 32, 255), (51, 65, 85, 220), 1)
            sm_im = render_khmer_png(sample, 38, cw - 52, "FDA4AF" if badge == "AVOID" else "F8FAFC", "center", 0, fname)
            im.alpha_composite(sm_im, ((cw - sm_im.width) // 2, 180 + (204 - sm_im.height) // 2))

            f_d = load_font(21)
            words = desc.split()
            lines_out, cur = [], ""
            for w_txt in words:
                test = (cur + " " + w_txt).strip()
                if d.textlength(test, font=f_d) <= cw - 48:
                    cur = test
                else:
                    lines_out.append(cur)
                    cur = w_txt
            if cur:
                lines_out.append(cur)
            for li, ln in enumerate(lines_out):
                d.text((24, 422 + li * 34), ln, font=f_d, fill=TEXT_MUTED + (255,))

            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(im), SX + idx * (cw + gap), SY + 18,
                    delay=0.18 + idx * 0.22, dur=0.50, anim="pop_spring" if is_best else "slide_up",
                    float_amp=5.0 if is_best else 2.5, float_phase=idx * 0.7,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.56, 0.45),
                )
            )
        return sc

    # 14. BUG #3: Flutter Font Fallback
    if visual_key == "bug3_flutter_fallback":
        sc = MotionScene(CYAN, focus_step_sec=4.2)
        sc.layers.extend(make_header_layers("BUG #3 FIX  •  FLUTTER BILINGUAL FONTS", CYAN, "✨ លាយ Font អង់គ្លេស + ខ្មែរឲ្យស្អាតក្នុង Flutter", "Zero if/else needed — configure fontFamilyFallback once in ThemeData!"))
        sc.layers.append(make_floating_logo_layer("flutter", SAFE_X1 - 164, SAFE_Y0 + 14, size=74, delay=0.20, spin=False, phase=0.0))
        sc.layers.append(make_floating_logo_layer("dart", SAFE_X1 - 78, SAFE_Y0 + 18, size=68, delay=0.34, spin=False, phase=1.4))
        sc.ides.append(
            make_animated_ide(
                SX, SY + 18, 1005, 624, "app_theme.dart",
                [
                    ("// pubspec.yaml: Register Inter + Battambang / KantumruyPro", "comment"),
                    ("ThemeData buildAppTheme() {", "keyword"),
                    ("  return ThemeData(", "normal"),
                    ("    // English & numbers use clean Inter", "comment"),
                    ("    fontFamily: 'Inter',", "good"),
                    ("    // Khmer glyphs automatically fall back!", "comment"),
                    ("    fontFamilyFallback: const [", "highlight"),
                    ("      'Battambang',", "highlight"),
                    ("      'KantumruyPro',", "highlight"),
                    ("    ],", "highlight"),
                    ("    textTheme: const TextTheme(", "normal"),
                    ("      bodyMedium: TextStyle(", "normal"),
                    ("        fontSize: 16,", "normal"),
                    ("        height: 1.7,", "good"),
                    ("      ),", "normal"),
                    ("    ),", "normal"),
                    ("  );", "normal"),
                    ("}", "keyword"),
                ],
                font_size=20,
                badge=("ZERO IF/ELSE", EMERALD),
                delay=0.18,
                line_stagger=0.18,
                focus_slot=0,
                glow_rgb=CYAN,
                pointer_anchor=(0.46, 0.50),
            )
        )
        res, d = make_card(555, 624, EMERALD)
        paste_emoji(res, "✨", 46, 44, 30)
        d.text((76, 30), "AUTOMATIC BILINGUAL RESULT", font=load_font(20, mono=True, bold=True), fill=EMERALD + (255,))
        draw_box(d, (28, 92, 527, 376), 22, (15, 23, 42, 255), CYAN + (180,), 2)
        res.alpha_composite(render_khmer_png("✅ ទូទាត់ប្រាក់ជោគជ័យ!", 36, 460, "34D399", "center"), (48, 110))
        d.text((126, 224), "$25.00 USD", font=load_font(52, bold=True), fill=TEXT_WHITE + (255,))
        res.alpha_composite(render_khmer_png("លេខយោង៖ KHQR-2026-8891", 24, 460, "94A3B8", "center"), (48, 294))
        d.text((32, 420), "English & Numbers -> Inter", font=load_font(24, bold=True), fill=CYAN + (255,))
        d.text((32, 468), "Khmer Script -> Battambang", font=load_font(24, bold=True), fill=AMBER + (255,))
        d.text((32, 526), "Works across the entire app globally!", font=load_font(22), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(res), SAFE_X1 - 555, SY + 18,
                delay=0.45, dur=0.52, anim="pop_spring", float_amp=5.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.54, 0.44),
            )
        )
        return sc

    # 15. BUG #3: React Native iOS vs Android Font Gotcha
    if visual_key == "bug3_rn_ios_android":
        sc = MotionScene(AMBER, focus_step_sec=3.6)
        sc.layers.extend(make_header_layers("BUG #3 FIX  •  REACT NATIVE & NATIVE GOTCHA", AMBER, "⚠️ អន្ទាក់ Custom Font រវាង Android & iOS", "Why your Khmer font works on iOS Simulator but vanishes on Android!"))
        sc.layers.append(make_floating_logo_layer("react", SAFE_X1 - 92, SAFE_Y0 + 10, size=82, delay=0.20, spin=True))

        a_card, d = make_card(778, 260, EMERALD, fill=(14, 38, 36, 244))
        d.text((88, 24), "ANDROID: Loads by FILE NAME", font=load_font(25, bold=True), fill=EMERALD + (255,))
        d.text((28, 74), "Battambang-Bold.ttf -> 'Battambang-Bold'", font=load_font(20, mono=True), fill=TEXT_WHITE + (255,))
        d.text((28, 126), "WARNING: Adding fontWeight: 'bold' on Android", font=load_font(21, bold=True), fill=ROSE + (255,))
        d.text((28, 158), "RESETS your custom Khmer font back to Roboto!", font=load_font(21, bold=True), fill=ROSE + (255,))
        d.text((28, 206), "Native Android: res/font/battambang_family.xml", font=load_font(19, mono=True), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(a_card), SX, SY + 10,
                delay=0.18, dur=0.48, anim="slide_left", slide_dist=50,
                focus_slot=0, glow_rgb=EMERALD, pointer_anchor=(0.68, 0.56),
                inner_logo=("android", 44, 52, 38, "wobble"),
            )
        )

        i_card, d = make_card(778, 260, CYAN, fill=(22, 28, 56, 244))
        d.text((88, 24), "iOS: Loads by POSTSCRIPT NAME", font=load_font(25, bold=True), fill=CYAN + (255,))
        d.text((28, 74), "Open Font Book -> Copy exact PostScript name", font=load_font(20, mono=True), fill=TEXT_WHITE + (255,))
        d.text((28, 126), "PRO TIP: Rename .ttf filename to MATCH the", font=load_font(21, bold=True), fill=AMBER + (255,))
        d.text((28, 158), "iOS PostScript name so 1 string works on BOTH!", font=load_font(21, bold=True), fill=AMBER + (255,))
        d.text((28, 206), "Native iOS: Register under UIAppFonts in Info.plist", font=load_font(19, mono=True), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(i_card), SAFE_X1 - 778, SY + 10,
                delay=0.38, dur=0.48, anim="slide_right", slide_dist=50,
                focus_slot=1, glow_rgb=CYAN, pointer_anchor=(0.68, 0.56),
                inner_logo=("swift", 42, 52, 38, "wobble"),
            )
        )

        sc.ides.append(
            make_animated_ide(
                SX, SY + 302, SAFE_W, 342, "khmerFont.ts (Works identically on iOS & Android)",
                [
                    ("// Map each weight to its exact font file — NO fontWeight: 'bold'!", "comment"),
                    ("export const khmerFont = {", "keyword"),
                    ("  regular: { fontFamily: 'Battambang-Regular', includeFontPadding: true },", "good"),
                    ("  bold:    { fontFamily: 'Battambang-Bold',    includeFontPadding: true }, // Safe!", "highlight"),
                    ("  black:   { fontFamily: 'Battambang-Black',   includeFontPadding: true },", "good"),
                    ("};", "keyword"),
                ],
                font_size=22,
                badge=("100% CROSS-PLATFORM", EMERALD),
                delay=0.58,
                line_stagger=0.22,
                focus_slot=2,
                glow_rgb=AMBER,
                pointer_anchor=(0.56, 0.62),
            )
        )
        return sc

    # 16. BUG #4: X-Ray Search Mystery & Reveal
    if visual_key in ("bug4_xray_mystery", "bug4_xray_reveal"):
        reveal = visual_key == "bug4_xray_reveal"
        sc = MotionScene(ROSE if not reveal else AMBER, fx_mode="xray", focus_step_sec=3.0)
        sc.layers.extend(
            make_header_layers(
                "🔍 BUG #4  •  THE INVISIBLE SEARCH BUG",
                ROSE if not reveal else AMBER,
                "👻 បញ្ហាទី 4: វាយ «ភ្នំពេញ» ដូចគ្នាបេះបិទ តែ Search រកមិនឃើញ!",
                "Why copy-pasting from Telegram/Facebook breaks database & local search",
            )
        )

        db_c, d = make_card(775, 250, CYAN)
        paste_emoji(db_c, "💾", 46, 38, 30)
        d.text((76, 24), "DATABASE RECORD", font=load_font(22, mono=True, bold=True), fill=CYAN + (255,))
        km1 = render_khmer_png("ភ្នំពេញ", 68, 560, "F8FAFC", "center", 1, "Battambang-Black")
        db_c.alpha_composite(km1, ((775 - km1.width) // 2, 64))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(db_c), SX, SY + 14,
                delay=0.16, dur=0.48, anim="slide_left", slide_dist=50,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.55, 0.56),
            )
        )

        tg_c, d = make_card(775, 250, ROSE, fill=(36, 18, 30, 242))
        paste_emoji(tg_c, "📲", 46, 38, 30)
        d.text((76, 24), "PASTED FROM TELEGRAM / FACEBOOK", font=load_font(21, mono=True, bold=True), fill=ROSE + (255,))
        km2 = render_khmer_png("ភ្នំពេញ", 68, 560, "FFE4E6", "center", 1, "Battambang-Black")
        tg_c.alpha_composite(km2, ((775 - km2.width) // 2, 64))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(tg_c), SAFE_X1 - 775, SY + 14,
                delay=0.30, dur=0.48, anim="slide_right", slide_dist=50,
                focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.55, 0.56),
            )
        )

        if not reveal:
            eq, d = make_card(820, 122, ROSE, fill=(225, 29, 72, 48), border_w=3)
            paste_emoji(eq, "❌", 54, 61, 36)
            d.text((92, 42), "dbText === userQuery   ->   FALSE! (0 Results)", font=load_font(26, mono=True, bold=True), fill=ROSE + (255,))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(eq), (W - 820) // 2, SY + 318,
                    delay=0.52, dur=0.48, anim="pop_spring",
                    focus_slot=2, glow_rgb=ROSE, pointer_anchor=(0.68, 0.56),
                )
            )
            note = render_khmer_png("🕵️ ភ្នែកទទេមើលដូចគ្នា 100% — តែកុំព្យូទ័រថាខុសគ្នា!", 38, 1280, "FBBF24", "center", 1)
            sc.layers.append(MotionLayer(pil_to_bgra(note), (W - note.width) // 2, SY + 486, delay=0.78, dur=0.85, anim="typewriter", caret_color_bgr=(36, 191, 251)))
        else:
            ba, d = make_card(775, 330, ROSE, fill=(34, 18, 32, 245))
            paste_emoji(ba, "👻", 46, 40, 30)
            d.text((76, 26), "HIDDEN BUG A: Invisible Zero-Width Space", font=load_font(22, mono=True, bold=True), fill=ROSE + (255,))
            ba.alpha_composite(render_khmer_png("ភ្នំ", 54, 160, "F8FAFC", "center"), (64, 88))
            draw_box(d, (218, 118, 386, 194), 16, (225, 29, 72, 255), (255, 255, 255, 255), 2)
            d.text((246, 140), "\\u200B", font=load_font(28, mono=True, bold=True), fill=TEXT_WHITE + (255,))
            ba.alpha_composite(render_khmer_png("ពេញ", 54, 220, "F8FAFC", "center"), (404, 88))
            d.text((30, 262), "Hidden byte inside string breaks exact match!", font=load_font(22), fill=(253, 164, 175, 255))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(ba), SX, SY + 306,
                    delay=0.38, dur=0.50, anim="pop_spring",
                    focus_slot=2, glow_rgb=ROSE, pointer_anchor=(0.40, 0.48),
                )
            )

            bb, d = make_card(775, 330, AMBER, fill=(32, 26, 18, 245))
            paste_emoji(bb, "⌨️", 46, 40, 30)
            d.text((76, 26), "HIDDEN BUG B: Keyboard Vowel Order", font=load_font(22, mono=True, bold=True), fill=AMBER + (255,))
            d.text((30, 112), "Keyboard 1:  U+17C1 + U+17B6  ->", font=load_font(21, mono=True, bold=True), fill=ROSE + (255,))
            bb.alpha_composite(render_khmer_png("កេ + ា (2 bytes)", 28, 300, "FDA4AF", "left"), (445, 84))
            d.text((30, 184), "Keyboard 2:  U+17C4           ->", font=load_font(21, mono=True, bold=True), fill=EMERALD + (255,))
            bb.alpha_composite(render_khmer_png("កោ (1 byte)", 28, 300, "6EE7B7", "left"), (445, 156))
            d.text((30, 262), "Looks identical on screen, fails SQL / filter search!", font=load_font(22), fill=AMBER + (255,))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(bb), SAFE_X1 - 775, SY + 306,
                    delay=0.62, dur=0.50, anim="pop_spring",
                    focus_slot=3, glow_rgb=AMBER, pointer_anchor=(0.62, 0.50),
                )
            )
        return sc

    # 17. BUG #4: Normalizer Code Fix
    if visual_key == "bug4_normalizer_code":
        sc = MotionScene(EMERALD, focus_step_sec=4.2)
        sc.layers.extend(make_header_layers("⚡ BUG #4 FIX  •  KHMER UNICODE NORMALIZER", EMERALD, "✅ វិធីកែ Search អក្សរខ្មែរឲ្យដើរ 100%", "Run normalizeKhmerSearch() on both stored index & user search query!"))
        sc.layers.append(make_floating_logo_layer("typescript", SAFE_X1 - 82, SAFE_Y0 + 16, size=72, delay=0.22, spin=False))
        sc.ides.append(
            make_animated_ide(
                SX, SY + 16, 1065, 630, "khmer_search.ts",
                [
                    ("// Normalize both DB index & Search query!", "comment"),
                    ("export function normalizeKhmerSearch(input: string): string {", "keyword"),
                    ("  return input", "normal"),
                    ("    // 1. Canonical Unicode NFC normalization", "comment"),
                    ("    .normalize('NFC')", "good"),
                    ("    // 2. Strip invisible ZWSP / ZWNJ / ZWJ / BOM", "comment"),
                    ("    .replace(/[\\u200B-\\u200D\\uFEFF]/g, '')", "highlight"),
                    ("    // 3. Unify split vowel (U+17C1 + U+17B6 -> U+17C4)", "comment"),
                    ("    .replace(/\\u17C1\\u17B6/g, '\\u17C4')", "highlight"),
                    ("    .trim()", "normal"),
                    ("    .toLowerCase();", "normal"),
                    ("}", "keyword"),
                    ("", "normal"),
                    ("// Backend bonus: pip install khmer-normalizer", "comment"),
                ],
                font_size=20,
                badge=("SEARCH FIXED", EMERALD),
                delay=0.18,
                line_stagger=0.18,
                focus_slot=0,
                glow_rgb=EMERALD,
                pointer_anchor=(0.46, 0.56),
            )
        )
        res, d = make_card(495, 630, EMERALD, fill=(14, 38, 36, 245), border_w=3)
        paste_emoji(res, "✅", 46, 44, 32)
        d.text((76, 30), "SEARCH TEST PASSED", font=load_font(22, mono=True, bold=True), fill=EMERALD + (255,))
        draw_box(d, (28, 92, 467, 166), 14, (15, 23, 42, 255), EMERALD + (210,), 2)
        res.alpha_composite(render_khmer_png("🔍 ភ្នំពេញ", 33, 380, "F8FAFC", "left"), (34, 86))
        d.text((28, 190), "12 Results Found  [OK]", font=load_font(23, bold=True), fill=EMERALD + (255,))
        for i, item in enumerate(["ភ្នំពេញ — ដឹកជញ្ជូនរហ័ស", "សាខា ភ្នំពេញថ្មី", "ភ្នំពេញ (BKK1)"]):
            ry = 250 + i * 108
            draw_box(d, (28, ry, 467, ry + 86), 16, (19, 28, 49, 255), EMERALD + (150,), 1)
            res.alpha_composite(render_khmer_png(item, 27, 410, "E2E8F0", "left"), (36, ry + 4))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(res), SAFE_X1 - 495, SY + 16,
                delay=0.52, dur=0.52, anim="pop_spring", float_amp=4.5,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.55, 0.45),
            )
        )
        return sc

    # 18. BUG #4 BONUS: Khmer Numerals in Input
    if visual_key == "bug4_digits_code":
        sc = MotionScene(AMBER, focus_step_sec=4.0)
        sc.layers.extend(make_header_layers("💳 CAMBODIA FINTECH BONUS  •  KHMER NUMERALS", AMBER, "🔥 Bonus: ភ្ញៀវវាយលេខខ្មែរ (០១២...) ក្នុង Phone / OTP / KHQR!", "Auto-convert Khmer digits (U+17E0..U+17E9) to ASCII (0-9) so parse never crashes!"))
        sc.layers.append(make_floating_logo_layer("typescript", SAFE_X1 - 82, SAFE_Y0 + 16, size=72, delay=0.22, spin=False))
        sc.ides.append(
            make_animated_ide(
                SX, SY + 16, 1020, 630, "khmer_digits.ts",
                [
                    ("// User types on Khmer keyboard (Khmer digits 0..9):", "comment"),
                    ("Number(khmerPhoneInput)  // -> NaN  [CRASH!]", "bad"),
                    ("", "normal"),
                    ("// Convert Khmer digits (U+17E0..U+17E9) -> ASCII 0..9", "comment"),
                    ("export function khmerDigitsToAscii(input: string): string {", "keyword"),
                    ("  return input.replace(/[\\u17E0-\\u17E9]/g, (ch) =>", "highlight"),
                    ("    String(ch.charCodeAt(0) - 0x17E0)", "highlight"),
                    ("  );", "highlight"),
                    ("}", "keyword"),
                    ("", "normal"),
                    ("khmerDigitsToAscii(khmerPhoneInput)", "normal"),
                    ("// -> \"012 345 678\"  [READY FOR OTP / KHQR!]", "good"),
                ],
                font_size=20,
                badge=("KHQR / OTP SAFE", AMBER),
                delay=0.18,
                line_stagger=0.20,
                focus_slot=0,
                glow_rgb=AMBER,
                pointer_anchor=(0.48, 0.50),
            )
        )
        card, d = make_card(540, 630, AMBER)
        paste_emoji(card, "📱", 46, 44, 32)
        d.text((76, 30), "KHMER KEYBOARD INPUT", font=load_font(21, mono=True, bold=True), fill=AMBER + (255,))
        draw_box(d, (28, 92, 512, 198), 16, (38, 20, 30, 255), ROSE + (230,), 2)
        km_dig = render_khmer_png("០១២ ៣៤៥ ៦៧៨", 42, 450, "FDA4AF", "center")
        card.alpha_composite(km_dig, ((540 - km_dig.width) // 2, 86))
        d.text((126, 230), "int.parse() -> NaN [X]", font=load_font(21, mono=True, bold=True), fill=ROSE + (255,))
        d.text((152, 298), "v  AUTO FORMAT  v", font=load_font(21, mono=True, bold=True), fill=AMBER + (255,))
        draw_box(d, (28, 360, 512, 472), 18, (14, 42, 38, 255), EMERALD + (250,), 3)
        d.text((96, 388), "012 345 678", font=load_font(48, mono=True, bold=True), fill=EMERALD + (255,))
        paste_emoji(card, "✅", 62, 540, 32)
        d.text((94, 524), "Works for Phone, OTP & KHQR!", font=load_font(24, bold=True), fill=TEXT_WHITE + (255,))
        sc.layers.append(
            MotionLayer(
                pil_to_bgra(card), SAFE_X1 - 540, SY + 16,
                delay=0.45, dur=0.52, anim="pop_spring", float_amp=5.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.66),
            )
        )
        return sc

    # 19. OUTRO: 4-Point Screenshot Checklist
    if visual_key == "outro_checklist":
        sc = MotionScene(EMERALD, fx_mode="checklist", focus_step_sec=3.6)
        sc.layers.extend(make_header_layers("📋 PAUSE & SCREENSHOT  •  CHEAT SHEET", EMERALD, "🎯 Checklist 4 ចំណុចសម្រាប់គ្រប់ Mobile App ខ្មែរ", "Save this 4-point reference for your next Flutter, React Native, iOS, or Android project!"))
        items = [
            ("📏", "01", "ដាក់ lineHeight 1.6–1.8x + includeFontPadding: true", "Avoid tight fixed height on Buttons & TextFields across all 4 stacks", CYAN),
            ("✂️", "02", "កុំកាត់ String ដោយ .substring() — ប្រើ Grapheme Cluster", "Use maxLines/ellipsis on UI; characters / Intl.Segmenter / BreakIterator in code", VIOLET),
            ("🎨", "03", "ប្រើ Battambang / Kantumruy Pro + ប្រយ័ត្នឈ្មោះ Font", "Flutter: fontFamilyFallback | RN: Match filename & PostScript name, skip Android bold", AMBER),
            ("🔍", "04", "លុប \\u200B + Normalize មុន Search + បម្លែងលេខ ០-៩ -> 0-9", "Strip ZWSP, normalize NFC & U+17C1+U+17B6 -> U+17C4, convert Khmer digits", EMERALD),
        ]
        for idx, (emo, num, km, en, col) in enumerate(items):
            im, d = make_card(SAFE_W, 146, col)
            draw_box(d, (22, 33, 134, 113), 20, (col[0], col[1], col[2], 45), col + (255,), 2)
            paste_emoji(im, emo, 56, 73, 32)
            d.text((84, 54), num, font=load_font(28, mono=True, bold=True), fill=col + (255,))
            im.alpha_composite(render_khmer_png(km, 33, 1400, "F8FAFC", "left"), (148, 6))
            d.text((168, 98), en, font=load_font(22), fill=TEXT_MUTED + (255,))
            sc.layers.append(
                MotionLayer(
                    pil_to_bgra(im), SX, SY + 12 + idx * 166,
                    delay=0.18 + idx * 0.28, dur=0.50, anim="slide_left", slide_dist=64,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.86, 0.50),
                )
            )
        return sc

    # 20. OUTRO: YouTube End Screen CTA
    sc = MotionScene(CYAN, focus_step_sec=3.6)
    sc.layers.extend(make_header_layers("👍 THANKS FOR WATCHING  •  HAPPY CODING!", CYAN, "💬 Comment ប្រាប់ Stack របស់អ្នកខាងក្រោម!", "Like, Share & Subscribe for more practical Mobile Dev videos for Cambodia"))
    sc.layers.append(make_floating_logo_layer("flutter", SAFE_X1 - 310, SAFE_Y0 + 16, size=64, delay=0.18, spin=False, phase=0.0))
    sc.layers.append(make_floating_logo_layer("react", SAFE_X1 - 232, SAFE_Y0 + 14, size=68, delay=0.28, spin=True, phase=0.8))
    sc.layers.append(make_floating_logo_layer("swift", SAFE_X1 - 152, SAFE_Y0 + 16, size=64, delay=0.38, spin=False, phase=1.6))
    sc.layers.append(make_floating_logo_layer("android", SAFE_X1 - 74, SAFE_Y0 + 16, size=64, delay=0.48, spin=False, phase=2.4))

    cta, d = make_card(940, 624, CYAN)
    cta.alpha_composite(render_khmer_png("🚀 តើអ្នកកំពុងប្រើ Stack មួយណា?", 40, 860, "FBBF24", "left"), (18, 22))
    d.text((40, 128), "Flutter   •   React Native   •   iOS   •   Android", font=load_font(28, bold=True), fill=CYAN + (255,))
    cta.alpha_composite(render_khmer_png("🎯 វីដេអូក្រោយចង់មើលប្រធានបទមួយណា?", 34, 860, "F8FAFC", "left"), (18, 206))
    draw_box(d, (32, 314, 906, 422), 18, (16, 40, 42, 255), EMERALD + (235,), 2)
    cta.alpha_composite(render_khmer_png("💳 1. តភ្ជាប់ KHQR Payment Deep Link ក្នុង Mobile App", 29, 840, "A7F3D0", "left"), (42, 322))
    draw_box(d, (32, 448, 906, 556), 18, (36, 22, 44, 255), VIOLET + (235,), 2)
    cta.alpha_composite(render_khmer_png("⚡ 2. វិធីកែ App កុំឲ្យ Lag លើទូរស័ព្ទ Android $100", 29, 840, "DDD6FE", "left"), (42, 456))
    sc.layers.append(
        MotionLayer(
            pil_to_bgra(cta), SX, SY + 16,
            delay=0.18, dur=0.52, anim="slide_left", slide_dist=54,
            focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.68, 0.58),
        )
    )

    end_r, d = make_card(610, 624, (100, 116, 139), fill=(15, 23, 42, 225))
    draw_box(d, (34, 34, 576, 366), 22, (19, 28, 49, 255), (148, 163, 184, 170), 2)
    d.text((166, 174), "NEXT VIDEO CARD", font=load_font(28, mono=True, bold=True), fill=TEXT_MUTED + (255,))
    d.text((178, 218), "(YouTube End-Screen)", font=load_font(20), fill=(100, 116, 139, 255))
    d.ellipse((215, 402, 395, 582), fill=(56, 16, 34, 255), outline=ROSE + (255,), width=4)
    paste_emoji(end_r, "🔔", 305, 464, 36)
    d.text((232, 502), "SUBSCRIBE", font=load_font(25, bold=True), fill=TEXT_WHITE + (255,))
    sc.layers.append(
        MotionLayer(
            pil_to_bgra(end_r), SAFE_X1 - 610, SY + 16,
            delay=0.38, dur=0.52, anim="pop_spring", float_amp=4.0,
            focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.52, 0.78),
        )
    )
    return sc


# ───────────────────────── LIVING STUDIO BACKDROP & PRO FX DRAWING ─────────────────────────
class LivingStudioBackground:
    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        b = 28 + 20 * yy
        g = 15 + 12 * yy
        r = 10 + 9 * yy
        self.base_bgr = np.broadcast_to(np.stack([b, g, r], axis=-1), (H, W, 3)).astype(np.uint8).copy()

        qh, qw = H // 4, W // 4
        self.qy = np.linspace(0.0, 1.0, qh, dtype=np.float32)[:, None]
        self.qx = np.linspace(0.0, 1.0, qw, dtype=np.float32)[None, :]

        rng = np.random.default_rng(2026)
        self.p_x = rng.uniform(0, W, 28).astype(np.float32)
        self.p_y = rng.uniform(0, H, 28).astype(np.float32)
        self.p_spd = rng.uniform(14.0, 34.0, 28).astype(np.float32)
        self.p_rad = rng.integers(2, 5, 28)
        self.p_ph = rng.uniform(0, 6.28, 28).astype(np.float32)

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        cx1 = 0.22 + 0.08 * math.sin(t * 0.35)
        cy1 = 0.26 + 0.07 * math.cos(t * 0.28)
        cx2 = 0.78 + 0.07 * math.cos(t * 0.31)
        cy2 = 0.74 + 0.06 * math.sin(t * 0.24)
        g1 = np.exp(-(((self.qx - cx1) * 1.45) ** 2 + (self.qy - cy1) ** 2) * 5.2) * 0.17
        g2 = np.exp(-(((self.qx - cx2) * 1.45) ** 2 + (self.qy - cy2) ** 2) * 4.8) * 0.13

        ab, ag, ar = accent_rgb[2], accent_rgb[1], accent_rgb[0]
        glow_q = np.stack([
            np.clip(ab * g1 + 241 * g2, 0, 95),
            np.clip(ag * g1 + 102 * g2, 0, 95),
            np.clip(ar * g1 + 99 * g2, 0, 95),
        ], axis=-1).astype(np.uint8)
        cv2.add(frame, cv2.resize(glow_q, (W, H), interpolation=cv2.INTER_LINEAR), dst=frame)

        gx = int(t * 16.0) % 52
        gy = int(t * 10.0) % 52
        frame[gy::52, :, :] = np.minimum(frame[gy::52, :, :].astype(np.uint16) + 7, 255).astype(np.uint8)
        frame[:, gx::52, :] = np.minimum(frame[:, gx::52, :].astype(np.uint16) + 7, 255).astype(np.uint8)

        for i in range(len(self.p_x)):
            px = int((self.p_x[i] + math.sin(t * 0.6 + self.p_ph[i]) * 26.0) % W)
            py = int((self.p_y[i] - t * self.p_spd[i]) % H)
            cv2.circle(frame, (px, py), int(self.p_rad[i]), (min(255, ab // 2 + 40), min(255, ag // 2 + 40), min(255, ar // 2 + 40)), -1, cv2.LINE_AA)
        return frame


def blit_bgra(
    dst_bgr: np.ndarray,
    src_bgra: np.ndarray,
    x0: int,
    y0: int,
    opacity: float = 1.0,
    clip_right_px: Optional[int] = None,
    scale: float = 1.0,
) -> Tuple[int, int, int, int]:
    """Blit BGRA sprite with optional scale & horizontal clip, returning final screen rect (rx0, ry0, rx1, ry1)."""
    oh, ow = src_bgra.shape[:2]
    if opacity <= 0.01 or scale <= 0.05:
        return (x0, y0, x0 + ow, y0 + oh)

    if abs(scale - 1.0) > 0.004:
        nw, nh = max(2, int(round(ow * scale))), max(2, int(round(oh * scale)))
        src = cv2.resize(src_bgra, (nw, nh), interpolation=cv2.INTER_LINEAR)
        x0 = x0 + (ow - nw) // 2
        y0 = y0 + (oh - nh) // 2
    else:
        src = src_bgra

    rect = (x0, y0, x0 + src.shape[1], y0 + src.shape[0])

    if clip_right_px is not None:
        if clip_right_px <= 1:
            return rect
        src = src[:, : min(src.shape[1], clip_right_px)]

    sh, sw = src.shape[:2]
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(W, x0 + sw), min(H, y0 + sh)
    if fx1 <= fx0 or fy1 <= fy0:
        return rect
    sx0, sy0 = fx0 - x0, fy0 - y0
    sx1, sy1 = sx0 + (fx1 - fx0), sy0 + (fy1 - fy0)

    patch = src[sy0:sy1, sx0:sx1]
    alpha = patch[:, :, 3:4].astype(np.float32) * (opacity / 255.0)
    dst = dst_bgr[fy0:fy1, fx0:fx1].astype(np.float32)
    dst_bgr[fy0:fy1, fx0:fx1] = np.clip(patch[:, :, :3].astype(np.float32) * alpha + dst * (1.0 - alpha), 0, 255).astype(np.uint8)
    return rect


def rounded_rect_polyline(x0: float, y0: float, x1: float, y1: float, radius: float, arc_steps: int = 10) -> np.ndarray:
    """Return dense (N, 2) float32 polyline tracing a rounded rectangle clockwise with exact radius."""
    r = max(2.0, min(radius, (x1 - x0) * 0.48, (y1 - y0) * 0.48))
    pts: List[Tuple[float, float]] = []
    # Top-right arc (-90..0 deg), Bottom-right (0..90), Bottom-left (90..180), Top-left (180..270)
    corners = [
        (x1 - r, y0 + r, -math.pi / 2.0, 0.0),
        (x1 - r, y1 - r, 0.0, math.pi / 2.0),
        (x0 + r, y1 - r, math.pi / 2.0, math.pi),
        (x0 + r, y0 + r, math.pi, 1.5 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for k in range(arc_steps + 1):
            ang = a0 + (a1 - a0) * (k / arc_steps)
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return np.asarray(pts, dtype=np.float32)


def draw_active_border_highlight(
    frame_bgr: np.ndarray,
    rect: Tuple[int, int, int, int],
    glow_rgb: Tuple[int, int, int],
    strength: float,
    t: float,
    border_radius: int = 22,
) -> None:
    """
    Draw a luminous pulsing ROUNDED neon outer glow + active border + curved-corner comet
    matching the exact corner radius of the active card/pill/phone/IDE!
    """
    if strength <= 0.04:
        return
    x0, y0, x1, y1 = rect
    x0, y0 = max(6, x0), max(6, y0)
    x1, y1 = min(W - 6, x1), min(H - 6, y1)
    if x1 - x0 < 30 or y1 - y0 < 30:
        return

    b, g, r_c = glow_rgb[2], glow_rgb[1], glow_rgb[0]
    pulse = 0.72 + 0.28 * math.sin(t * 5.2)
    a = min(1.0, strength * pulse)
    rad = float(max(4, border_radius))

    # Outer soft rounded neon halo (additive blend strictly hugging the rounded corners!)
    pad = 18
    gx0, gy0, gx1, gy1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    roi = frame_bgr[gy0:gy1, gx0:gx1]
    overlay = np.zeros_like(roi)
    rx0, ry0, rx1, ry1 = float(x0 - gx0), float(y0 - gy0), float(x1 - gx0), float(y1 - gy0)

    outer_poly = rounded_rect_polyline(rx0 - 3, ry0 - 3, rx1 + 3, ry1 + 3, rad + 3, arc_steps=10).astype(np.int32)
    mid_poly = rounded_rect_polyline(rx0, ry0, rx1, ry1, rad, arc_steps=10).astype(np.int32)

    cv2.polylines(overlay, [outer_poly], isClosed=True, color=(b, g, r_c), thickness=11, lineType=cv2.LINE_AA)
    cv2.polylines(overlay, [mid_poly], isClosed=True, color=(min(255, b + 85), min(255, g + 85), min(255, r_c + 85)), thickness=4, lineType=cv2.LINE_AA)
    overlay = cv2.GaussianBlur(overlay, (15, 15), 0)
    cv2.addWeighted(roi, 1.0, overlay, 0.80 * a, 0.0, dst=roi)

    # Crisp active rounded inner edge
    full_poly = rounded_rect_polyline(float(x0), float(y0), float(x1), float(y1), rad, arc_steps=12)
    cv2.polylines(
        frame_bgr,
        [full_poly.astype(np.int32)],
        isClosed=True,
        color=(min(255, int(b * a + 45)), min(255, int(g * a + 45)), min(255, int(r_c * a + 45))),
        thickness=3,
        lineType=cv2.LINE_AA,
    )

    # Animated bright white light-comet gliding smoothly around the ROUNDED perimeter!
    closed = np.vstack([full_poly, full_poly[:1]])
    diffs = np.diff(closed, axis=0)
    seg_lens = np.hypot(diffs[:, 0], diffs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seg_lens)])
    perim = float(cum[-1])
    if perim < 20.0:
        return

    head = (t * 620.0) % perim

    def pt_at(d: float) -> Tuple[int, int]:
        d = d % perim
        idx = int(np.searchsorted(cum, d, side="right")) - 1
        idx = max(0, min(idx, len(seg_lens) - 1))
        sl = float(seg_lens[idx])
        frac = (d - float(cum[idx])) / sl if sl > 1e-5 else 0.0
        px = float(closed[idx, 0] + diffs[idx, 0] * frac)
        py = float(closed[idx, 1] + diffs[idx, 1] * frac)
        return (int(round(px)), int(round(py)))

    steps = 18
    tail_len = min(145.0, perim * 0.24)
    for si in range(steps):
        frac = 1.0 - si / steps
        p_a = pt_at(head - si * (tail_len / steps))
        p_b = pt_at(head - (si + 1) * (tail_len / steps))
        col = (
            min(255, int(b + (255 - b) * (frac ** 2))),
            min(255, int(g + (255 - g) * (frac ** 2))),
            min(255, int(r_c + (255 - r_c) * (frac ** 2))),
        )
        cv2.line(frame_bgr, p_a, p_b, col, max(2, int(round(5 * frac * a))), cv2.LINE_AA)


def compute_focus_strength(slot: int, n_slots: int, local_t: float, step_sec: float) -> Tuple[float, int, float]:
    """
    Return (strength_for_slot 0..1, active_slot_idx, time_inside_active_slot).
    Smoothly ramps active focus up/down so zoom & glow never snap abruptly!
    """
    if n_slots <= 0 or slot < 0:
        return (0.0, -1, 0.0)
    # Wait 0.55s after scene enter before activating pointer & focus zoom
    ft = max(0.0, local_t - 0.55)
    cycle_idx = int(ft // step_sec) % n_slots
    slot_t = ft % step_sec
    ramp = 0.32
    if slot == cycle_idx:
        s = min(1.0, slot_t / ramp)
        return (ease_out_cubic(s), cycle_idx, slot_t)
    prev_idx = (cycle_idx - 1) % n_slots
    if slot == prev_idx and ft >= step_sec and slot_t < ramp:
        return (1.0 - ease_out_cubic(slot_t / ramp), cycle_idx, slot_t)
    return (0.0, cycle_idx, slot_t)


def draw_animated_pointer(
    frame_bgr: np.ndarray,
    anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
    local_t: float,
    step_sec: float,
    exit_progress: float,
) -> None:
    """Glide sleek vector pointer along curved cubic-bezier path between focus targets + click ripple!"""
    if not anchors or exit_progress > 0.15 or local_t < 0.35:
        return
    slots = sorted(anchors.keys())
    n = len(slots)
    ft = max(0.0, local_t - 0.55)
    idx = int(ft // step_sec) % n
    slot_t = ft % step_sec
    cur_slot = slots[idx]
    prev_slot = slots[(idx - 1) % n]

    tx, ty, glow_rgb = anchors[cur_slot]
    if ft < step_sec and idx == 0:
        # Enter gracefully from bottom-right safe corner on first target
        sx, sy = SAFE_X1 - 90, SAFE_Y1 - 60
        travel_dur = 0.58
    else:
        sx, sy, _ = anchors[prev_slot]
        travel_dur = 0.55

    u = min(1.0, slot_t / travel_dur)
    e = ease_in_out_cubic(u)
    # Subtle natural hand-motion arc bow
    arc = math.sin(e * math.pi) * (-42.0 if (idx % 2 == 0) else 36.0)
    px = int(round(sx + (tx - sx) * e))
    py = int(round(sy + (ty - sy) * e + arc))

    # Click press animation right after arrival (`slot_t` in `travel_dur .. travel_dur + 0.24`)
    click_t = slot_t - travel_dur
    ptr_scale = 1.0
    if 0.0 <= click_t <= 0.24:
        press = math.sin((click_t / 0.24) * math.pi)
        ptr_scale = 1.0 - 0.17 * press

    # Expanding glowing click ripple rings at target tip
    if 0.0 <= click_t <= 0.72:
        ru = click_t / 0.72
        rad1 = int(10 + 52 * ease_out_cubic(ru))
        rad2 = int(4 + 34 * ease_out_cubic(max(0.0, (click_t - 0.08) / 0.64)))
        alpha_r = max(0.0, 1.0 - ru)
        col_bgr = (glow_rgb[2], glow_rgb[1], glow_rgb[0])
        overlay = frame_bgr.copy()
        cv2.circle(overlay, (tx, ty), rad1, col_bgr, 3, cv2.LINE_AA)
        if rad2 > 6:
            cv2.circle(overlay, (tx, ty), rad2, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.78 * alpha_r, frame_bgr, 1.0 - 0.78 * alpha_r, 0.0, dst=frame_bgr)

    # Gentle hover micro-drift while resting on target
    if u >= 1.0:
        px += int(round(math.sin(local_t * 2.4) * 3.0))
        py += int(round(math.cos(local_t * 2.0) * 3.0))

    op = min(1.0, (local_t - 0.35) / 0.25) * (1.0 - exit_progress * 4.0)
    # Offset by (-8, -6) so the arrow tip sits right at (px, py)
    blit_bgra(frame_bgr, POINTER_SPRITE, px - 8, py - 6, opacity=max(0.0, op), scale=ptr_scale)


def draw_motion_scene(
    frame_bgr: np.ndarray,
    scene: MotionScene,
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    exit_dx = int(-exit_progress * 115.0)
    exit_op = max(0.0, 1.0 - exit_progress * 1.15)
    if exit_op <= 0.01:
        return

    # Count distinct focus slots in this scene for synchronized zoom + glow + pointer!
    all_slots = sorted(
        {ly.focus_slot for ly in scene.layers if ly.focus_slot >= 0}
        | {ide.focus_slot for ide in scene.ides if ide.focus_slot >= 0}
    )
    slot_map = {orig: idx for idx, orig in enumerate(all_slots)}
    n_slots = len(all_slots)
    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]] = {}
    active_draw_queue: List[Tuple[str, object, float]] = []  # Draw active zoomed card LAST so it sits on top!

    # 1. Non-active & background/header layers first (save active zoomed card to draw on top!)
    for ly in scene.layers:
        if local_t < ly.delay:
            continue
        mapped_slot = slot_map.get(ly.focus_slot, -1)
        f_str, _, _ = compute_focus_strength(mapped_slot, n_slots, local_t, scene.focus_step_sec)
        if f_str > 0.25 and exit_progress == 0.0:
            active_draw_queue.append(("layer", ly, f_str))
            continue
        _render_single_layer(frame_bgr, ly, mapped_slot, n_slots, f_str, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    # 2. Non-active IDEs first (save active zoomed IDE to draw on top!)
    for ide in scene.ides:
        if local_t < ide.delay:
            continue
        mapped_slot = slot_map.get(ide.focus_slot, -1)
        f_str, _, _ = compute_focus_strength(mapped_slot, n_slots, local_t, scene.focus_step_sec)
        if f_str > 0.25 and exit_progress == 0.0:
            active_draw_queue.append(("ide", ide, f_str))
            continue
        _render_single_ide(frame_bgr, ide, mapped_slot, n_slots, f_str, local_t, global_t, exit_dx, exit_op, exit_progress, pointer_anchors)

    # 3. Draw ACTIVE zoomed & glowing focal elements on top so they pop forward cleanly!
    for kind, obj, f_str in active_draw_queue:
        if kind == "layer":
            ly = obj
            assert isinstance(ly, MotionLayer)
            _render_single_layer(frame_bgr, ly, slot_map[ly.focus_slot], n_slots, f_str, local_t, global_t, exit_dx, exit_op, pointer_anchors)
        else:
            ide = obj
            assert isinstance(ide, AnimatedIDE)
            _render_single_ide(frame_bgr, ide, slot_map[ide.focus_slot], n_slots, f_str, local_t, global_t, exit_dx, exit_op, exit_progress, pointer_anchors)

    # 4. Scene-Specific Living Motion FX
    if exit_progress == 0.0:
        if scene.fx_mode == "glitch" and local_t < 1.2:
            shake = int(round(math.sin(local_t * 58.0) * 7.0 * max(0.0, 1.0 - local_t / 1.2)))
            if shake != 0:
                frame_bgr[SAFE_Y0:SAFE_Y1, SAFE_X0:SAFE_X1, 2] = np.roll(frame_bgr[SAFE_Y0:SAFE_Y1, SAFE_X0:SAFE_X1, 2], shake, axis=1)
        elif scene.fx_mode == "xray":
            scan_x = int(SAFE_X0 + 10 + ((local_t * 380.0) % (SAFE_W - 20)))
            bx0, bx1 = max(SAFE_X0, scan_x - 28), min(SAFE_X1, scan_x + 28)
            roi = frame_bgr[286:536, bx0:bx1].astype(np.float32)
            roi[:, :, 0] = np.clip(roi[:, :, 0] + 68, 0, 255)
            roi[:, :, 1] = np.clip(roi[:, :, 1] + 45, 0, 255)
            frame_bgr[286:536, bx0:bx1] = roi.astype(np.uint8)
            cv2.line(frame_bgr, (scan_x, 286), (scan_x, 536), (255, 224, 90), 3)
        elif scene.fx_mode == "scissor":
            pulse = 0.5 + 0.5 * math.sin(local_t * 7.5)
            cx = SAFE_X0 + 636
            cv2.line(frame_bgr, (cx, 340), (cx, 526), (133, 113, 251), 4 + int(round(pulse * 5)))
        elif scene.fx_mode == "zones":
            active_z = int(local_t / 2.2) % 3
            zy_ranges = [(382, 500), (500, 656), (656, 824)]
            zy0, zy1 = zy_ranges[active_z]
            pulse = 0.5 + 0.5 * math.sin(local_t * 4.5)
            roi = frame_bgr[zy0:zy1, SAFE_X0 + 28 : SAFE_X0 + 682].astype(np.float32)
            frame_bgr[zy0:zy1, SAFE_X0 + 28 : SAFE_X0 + 682] = np.clip(roi + 24.0 * pulse, 0, 255).astype(np.uint8)

    # 5. Animated Vector Pointer Cursor + Click Ripples on top of everything!
    draw_animated_pointer(frame_bgr, pointer_anchors, local_t, scene.focus_step_sec, exit_progress)


def _render_single_layer(
    frame_bgr: np.ndarray,
    ly: MotionLayer,
    mapped_slot: int,
    n_slots: int,
    f_str: float,
    local_t: float,
    global_t: float,
    exit_dx: int,
    exit_op: float,
    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
) -> None:
    u = min(1.0, (local_t - ly.delay) / max(0.01, ly.dur))
    dx, dy, sc_f, op = 0, 0, 1.0, exit_op
    clip_w: Optional[int] = None
    draw_caret = False

    if ly.anim == "slide_up":
        e = ease_out_cubic(u)
        dy = int(round((1.0 - e) * ly.slide_dist))
        op *= min(1.0, u * 2.2)
    elif ly.anim == "slide_left":
        e = ease_out_cubic(u)
        dx = int(round(-(1.0 - e) * ly.slide_dist))
        op *= min(1.0, u * 2.2)
    elif ly.anim == "slide_right":
        e = ease_out_cubic(u)
        dx = int(round((1.0 - e) * ly.slide_dist))
        op *= min(1.0, u * 2.2)
    elif ly.anim == "pop_spring":
        e = ease_out_back(u)
        sc_f = 0.84 + 0.16 * e
        dy = int(round((1.0 - min(1.0, u)) * 20))
        op *= min(1.0, u * 2.8)
    elif ly.anim == "typewriter":
        # Crisp stepped/smooth typing reveal with glowing vertical caret!
        e = ease_out_cubic(u)
        steps = 26
        quant = min(1.0, math.floor(e * steps + 0.4) / steps) if u < 0.96 else 1.0
        clip_w = max(4, int(round(ly.img_bgra.shape[1] * quant)))
        op *= min(1.0, u * 4.0)
        # Keep blinking caret briefly for 0.8s after typing finishes
        if local_t - ly.delay < ly.dur + 0.85:
            draw_caret = (u < 0.98) or (int(global_t * 5.0) % 2 == 0)
    else:
        op *= ease_out_cubic(u)

    # Active Focus Zoom Effect (+4.5% smooth zoom when active, subtle 0.985 settle when sibling is active!)
    if mapped_slot >= 0 and n_slots > 1 and u >= 0.9:
        sc_f *= (0.988 + 0.056 * f_str)
        op *= (0.84 + 0.16 * f_str)
    elif mapped_slot >= 0 and n_slots == 1 and u >= 0.9:
        sc_f *= (1.0 + 0.032 * f_str)

    if ly.float_amp > 0.0 and u >= 0.85:
        settle = min(1.0, (u - 0.85) / 0.15)
        dy += int(round(math.sin(global_t * ly.float_speed + ly.float_phase) * ly.float_amp * settle))

    # Optional continuous logo rotation / sway animation
    src_img = ly.img_bgra
    if ly.rotate_speed != 0.0:
        src_img = rotate_bgra(src_img, -(global_t * ly.rotate_speed))
    elif ly.wobble_deg != 0.0:
        ang = math.sin(global_t * 2.4 + ly.float_phase) * ly.wobble_deg
        src_img = rotate_bgra(src_img, ang)

    rect = blit_bgra(frame_bgr, src_img, ly.x + dx + exit_dx, ly.y + dy, opacity=op, clip_right_px=clip_w, scale=sc_f)

    # Optional embedded animated transparent brand logo riding inside card/pill in lockstep with active zoom!
    if ly.inner_logo is not None:
        lname, lsize, rcx, rcy, lmode = ly.inner_logo
        logo = load_logo_bgra(lname, lsize)
        if lmode == "spin":
            # Spin faster slightly when active!
            logo = rotate_bgra(logo, -(global_t * (54.0 + 38.0 * f_str)))
        else:
            ang = math.sin(global_t * 2.8 + ly.float_phase) * (6.5 + 4.5 * f_str)
            logo = rotate_bgra(logo, ang)
        rx0_l, ry0_l, _, _ = rect
        lcx = int(round(rx0_l + rcx * sc_f))
        lcy = int(round(ry0_l + rcy * sc_f))
        l_sc = sc_f * (1.0 + 0.08 * f_str)
        blit_bgra(frame_bgr, logo, lcx - lsize // 2, lcy - lsize // 2, opacity=op, scale=l_sc)

    # Glowing typewriter vertical caret
    if draw_caret and clip_w is not None and exit_dx == 0:
        cx = min(W - 10, ly.x + clip_w + 2)
        cy0 = max(0, ly.y + int(ly.img_bgra.shape[0] * 0.20))
        cy1 = min(H - 1, ly.y + int(ly.img_bgra.shape[0] * 0.78))
        if cy1 > cy0:
            cv2.rectangle(frame_bgr, (cx, cy0), (cx + 4, cy1), ly.caret_color_bgr, -1)

    # Active Rounded Border Highlight + Running Curved Comet + Register Pointer Anchor
    if mapped_slot >= 0:
        rx0, ry0, rx1, ry1 = rect
        ax = int(rx0 + (rx1 - rx0) * ly.pointer_anchor[0])
        ay = int(ry0 + (ry1 - ry0) * ly.pointer_anchor[1])
        pointer_anchors[mapped_slot] = (ax, ay, ly.glow_rgb)
        if f_str > 0.05 and exit_dx == 0:
            draw_active_border_highlight(frame_bgr, rect, ly.glow_rgb, f_str, global_t, border_radius=int(round(ly.border_radius * sc_f)))


def _render_single_ide(
    frame_bgr: np.ndarray,
    ide: AnimatedIDE,
    mapped_slot: int,
    n_slots: int,
    f_str: float,
    local_t: float,
    global_t: float,
    exit_dx: int,
    exit_op: float,
    exit_progress: float,
    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
) -> None:
    u_box = min(1.0, (local_t - ide.delay) / 0.42)
    e_box = ease_out_cubic(u_box)
    dy_box = int(round((1.0 - e_box) * 32))
    op_box = exit_op * min(1.0, u_box * 2.2)

    sc_f = 1.0
    if mapped_slot >= 0 and n_slots > 1 and u_box >= 0.9:
        sc_f = 0.988 + 0.044 * f_str
        op_box *= (0.86 + 0.14 * f_str)

    ix = ide.x + exit_dx
    iy = ide.y + dy_box
    rect = blit_bgra(frame_bgr, ide.frame_bgra, ix, iy, opacity=op_box, scale=sc_f)
    rx0, ry0, rx1, ry1 = rect

    # Live line-by-line code typing scaled cleanly with IDE zoom!
    active_cursor_pos: Optional[Tuple[int, int]] = None
    for li, (l_img, l_tag, end_x) in enumerate(zip(ide.line_imgs, ide.line_tags, ide.line_text_ends)):
        l_start = ide.delay + 0.16 + li * ide.line_stagger
        if local_t < l_start:
            break
        lu = min(1.0, (local_t - l_start) / ide.line_type_dur)
        le = ease_out_cubic(lu)
        ly_pos = int(round(ry0 + (ide.line_y_start + li * ide.line_h) * sc_f))
        lx_pos = int(round(rx0 + 4 * sc_f))
        clip_w = max(54, int(round((54 + (end_x - 54) * le) * sc_f))) if lu < 1.0 else None

        # Pre-scale line only when zoom != 1.0
        if abs(sc_f - 1.0) > 0.004:
            nw = max(2, int(round(l_img.shape[1] * sc_f)))
            nh = max(2, int(round(l_img.shape[0] * sc_f)))
            l_scaled = cv2.resize(l_img, (nw, nh), interpolation=cv2.INTER_LINEAR)
        else:
            l_scaled = l_img
        blit_bgra(frame_bgr, l_scaled, lx_pos, ly_pos, opacity=op_box, clip_right_px=clip_w)

        if lu < 1.0:
            active_cursor_pos = (lx_pos + 2 + (clip_w or int(end_x * sc_f)), ly_pos + 3)
        elif l_tag in ("highlight", "good", "bad") and exit_progress == 0.0:
            pulse = 0.5 + 0.5 * math.sin(global_t * 4.0 + li * 0.7)
            if pulse > 0.25:
                x0c, x1c = max(0, lx_pos), min(W, lx_pos + 5)
                y0c, y1c = max(0, ly_pos), min(H, ly_pos + max(4, int(ide.line_h * sc_f) - 3))
                if x1c > x0c and y1c > y0c:
                    frame_bgr[y0c:y1c, x0c:x1c] = np.minimum(
                        frame_bgr[y0c:y1c, x0c:x1c].astype(np.uint16) + int(45 * pulse), 255
                    ).astype(np.uint8)

    if active_cursor_pos is not None and exit_progress == 0.0:
        cx, cy = active_cursor_pos
        ch = max(12, int(ide.line_h * sc_f) - 8)
        if 0 <= cx < W - 12 and 0 <= cy < H - ch:
            cv2.rectangle(frame_bgr, (cx, cy), (cx + 10, cy + ch), (248, 189, 56), -1)

    if mapped_slot >= 0:
        ax = int(rx0 + (rx1 - rx0) * ide.pointer_anchor[0])
        ay = int(ry0 + (ry1 - ry0) * ide.pointer_anchor[1])
        pointer_anchors[mapped_slot] = (ax, ay, ide.glow_rgb)
        if f_str > 0.05 and exit_dx == 0:
            draw_active_border_highlight(frame_bgr, rect, ide.glow_rgb, f_str, global_t, border_radius=int(round(ide.border_radius * sc_f)))


def render_video() -> None:
    if not TIMINGS_PATH.exists():
        raise FileNotFoundError(f"Missing {TIMINGS_PATH}. Run yt_topic2_generate_vo.py first.")
    if not MASTER_AUDIO_PATH.exists():
        raise FileNotFoundError(f"Missing {MASTER_AUDIO_PATH}. Run yt_topic2_generate_vo.py first.")

    meta = json.loads(TIMINGS_PATH.read_text(encoding="utf-8"))
    segments: List[Dict[str, object]] = expand_segments_to_beats(meta["segments"])
    total_sec = float(meta["total_duration_sec"])
    total_frames = int(round(total_sec * FPS))

    print(f"[RENDER-V4] Dynamic 39-Beat Pro Kinetic 1920x1080 @ {FPS}fps — {total_sec:.1f}s ({total_frames} frames)...")
    t0 = time.time()

    unique_visuals = sorted({str(s["visual"]) for s in segments})
    scenes: Dict[str, MotionScene] = {vk: build_motion_scene(vk) for vk in unique_visuals}
    print(f"[CACHE] Built {len(scenes)} choreographed kinetic scenes in {time.time()-t0:.1f}s")

    bg_engine = LivingStudioBackground()

    OUT_VIDEO_PATH.parent.mkdir(parents=True, exist_ok=True)
    enc_args = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "warning", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS),
        "-i", "pipe:0",
        "-i", str(MASTER_AUDIO_PATH),
        "-map", "0:v:0", "-map", "1:a:0",
        *enc_args,
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(OUT_VIDEO_PATH),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    seg_idx = 0
    prev_vis = str(segments[0]["visual"])
    prev_switch_t = -10.0
    vis_switch_t = 0.0
    trans_dur = 0.36

    for fi in range(total_frames):
        cur_t = fi / FPS
        while seg_idx + 1 < len(segments) and cur_t >= float(segments[seg_idx]["scene_end"]):
            old_vis = str(segments[seg_idx]["visual"])
            seg_idx += 1
            new_vis = str(segments[seg_idx]["visual"])
            if new_vis != old_vis:
                prev_vis = old_vis
                prev_switch_t = vis_switch_t
                vis_switch_t = cur_t

        seg = segments[seg_idx]
        cur_vis = str(seg["visual"])
        cur_scene = scenes[cur_vis]
        local_t = max(0.0, cur_t - vis_switch_t)

        if cur_vis != prev_vis and local_t < trans_dur:
            a = ease_out_cubic(local_t / trans_dur)
            pa = scenes[prev_vis].accent_rgb
            ca = cur_scene.accent_rgb
            accent = (
                int(pa[0] * (1 - a) + ca[0] * a),
                int(pa[1] * (1 - a) + ca[1] * a),
                int(pa[2] * (1 - a) + ca[2] * a),
            )
        else:
            accent = cur_scene.accent_rgb

        frame = bg_engine.render_frame(cur_t, accent)

        if cur_vis != prev_vis and local_t < trans_dur:
            ex_p = ease_out_cubic(local_t / trans_dur)
            draw_motion_scene(frame, scenes[prev_vis], max(0.0, cur_t - prev_switch_t), cur_t, exit_progress=ex_p)

        draw_motion_scene(frame, cur_scene, local_t, cur_t, exit_progress=0.0)

        # Gentle fade-in at 0s & fade-out at end (NO bottom text bar!)
        if cur_t < 0.45:
            frame = (frame.astype(np.float32) * (cur_t / 0.45)).astype(np.uint8)
        elif total_sec - cur_t < 1.2:
            frame = (frame.astype(np.float32) * max(0.0, (total_sec - cur_t) / 1.2)).astype(np.uint8)

        proc.stdin.write(frame.tobytes())
        if fi % (FPS * 30) == 0 and fi > 0:
            pct = 100.0 * fi / total_frames
            print(f"  [PROGRESS] {fi}/{total_frames} frames ({pct:.0f}%) — elapsed {time.time()-t0:.1f}s")

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with code {ret}")
    print(f"\n[DONE] Rendered v3 Pro Kinetic 1920x1080 video -> {OUT_VIDEO_PATH} in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    render_video()
