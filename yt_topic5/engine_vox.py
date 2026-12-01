"""
YouTube Topic 5 — `vox-editorial` Cut-Paper Documentary Engine with 100% Voice-Synced Active Focus!
Skill applied: `jaredcassoutt/vox-editorial` (from user's video-skill-links.txt)
- Archival editorial newsprint paper (#F2EFE9) with subtle column hairlines & halftone grain
- Signature Vox Highlighter Yellow (#FFF200) animated brush-swipe + bold charcoal ink (#141619)
- Editorial Crimson (#D92B2B) REJECTED / Emerald (#15803D) HIRED stamps & cut-paper cards
- 100% VOICE-SYNCED ACTIVE FOCUS (`focus_timeline` from timings.json):
    * When voice speaks Item 1 (cue 0), active rounded glow, focus zoom, highlighter swipe,
      code typing, and animated pointer stay LOCKED on Item 1 — NEVER jumping early!
    * The exact millisecond voice begins Item 2 (cue 1), Item 1 smoothly eases down while
      Item 2 scales up, glows, highlights, and receives the pointer click symmetrically!
- Strict invisible Safe Area X=[160..1760], Y=[96..984] — NO top tracker, NO bottom text!
"""

from __future__ import annotations

import hashlib
import math
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30
SR = 48000

# Invisible Safe Area (strictly enforced, never drawn)
SAFE_X0, SAFE_X1 = 160, 1760
SAFE_Y0, SAFE_Y1 = 96, 984
SAFE_W = SAFE_X1 - SAFE_X0
SAFE_H = SAFE_Y1 - SAFE_Y0

ROOT_DIR = Path(__file__).resolve().parent.parent
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"
KHMER_FLEX_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
LOGOS_DIR = ROOT_DIR / "assets/logos"
TEXT_CACHE_DIR = OUT_DIR / "text_cache"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# Signature Vox Editorial Cut-Paper Palette (RGB)
NEWSPRINT = (242, 239, 233)        # #F2EFE9 archival editorial paper
PAPER_RULE = (218, 212, 202)       # #DAD4CA subtle newspaper column grid
CHARCOAL = (20, 22, 25)            # #141619 bold editorial ink
SLATE = (82, 88, 98)               # #525862 secondary caption ink
VOX_YELLOW = (255, 230, 0)         # #FFE600 signature Vox highlighter yellow
VOX_YELLOW_SOFT = (254, 249, 195)  # #FEF9C3 warm highlighter tint
CRIMSON = (217, 43, 43)            # #D92B2B editorial REJECTED red
CRIMSON_TINT = (254, 242, 242)     # #FEF2F2
EMERALD = (21, 128, 61)            # #15803D editorial HIRED green
EMERALD_TINT = (240, 253, 244)     # #F0FDF4
COBALT = (29, 78, 216)             # #1D4ED8 editorial Cobalt blue
COBALT_TINT = (239, 246, 255)      # #EFF6FF
AMBER = (217, 119, 6)              # #D97706 editorial Amber warning
AMBER_TINT = (255, 251, 235)       # #FFFBEB
CARD_WHITE = (255, 255, 255)

_LOGO_CACHE: Dict[Tuple[str, int], np.ndarray] = {}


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
                return ImageFont.truetype(p, size, index=1 if (bold and p.endswith(".ttc")) else 0)
            except Exception:
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def render_khmer_png(
    text: str,
    font_size: int = 40,
    max_width: int = 1480,
    hex_color: str = "141619",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"vox|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
    ).hexdigest()[:16]
    out_png = TEXT_CACHE_DIR / f"km_{key}.png"
    if not out_png.exists():
        subprocess.check_call(
            [
                str(KHMER_FLEX_BIN), text, str(font_size), str(max_width), hex_color, str(out_png),
                align, str(shadow), font_name, str(stroke_width), stroke_hex,
            ],
            stdout=subprocess.DEVNULL,
        )
    return Image.open(out_png).convert("RGBA")


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    rgba = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    return cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)


def load_logo_bgra(name: str, size: int) -> np.ndarray:
    key = (name, size)
    if key not in _LOGO_CACHE:
        p = LOGOS_DIR / f"{name}.png"
        im = Image.open(p).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
        _LOGO_CACHE[key] = pil_to_bgra(im)
    return _LOGO_CACHE[key]


def rotate_bgra(src: np.ndarray, angle_deg: float) -> np.ndarray:
    if abs(angle_deg % 360.0) < 0.2:
        return src
    h, w = src.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def paste_emoji(im: Image.Image, emoji: str, x: int, y: int, size: int = 40) -> None:
    em = render_khmer_png(emoji, font_size=size, max_width=size * 3, hex_color="141619", align="center", shadow=0)
    im.alpha_composite(em, (int(x - em.width // 2), int(y - em.height // 2)))


def draw_vox_card(
    w: int,
    h: int,
    border_col: Tuple[int, int, int] = CHARCOAL,
    fill: Tuple[int, int, int] = CARD_WHITE,
    radius: int = 20,
    border_w: int = 3,
    shadow_offset: int = 8,
    tape_rgb: Optional[Tuple[int, int, int]] = None,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Create a Vox Editorial cut-paper card with crisp layered paper drop-shadow & optional tape strip."""
    im = Image.new("RGBA", (w + shadow_offset, h + shadow_offset), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Crisp cut-paper drop shadow
    d.rounded_rectangle(
        (shadow_offset, shadow_offset, w + shadow_offset - 1, h + shadow_offset - 1),
        radius=radius,
        fill=(20, 22, 25, 42),
    )
    # Card stock body
    d.rounded_rectangle(
        (0, 0, w - 1, h - 1),
        radius=radius,
        fill=fill + (255,),
        outline=border_col + (255,),
        width=border_w,
    )
    # Optional Vox Editorial top highlighter/tape bar
    if tape_rgb is not None:
        d.rounded_rectangle((18, 0, min(w - 18, 170), 10), radius=5, fill=tape_rgb + (255,))
    return im, d


def draw_vox_stamp(
    text: str,
    color_rgb: Tuple[int, int, int],
    angle_deg: float = -8.0,
    font_size: int = 34,
) -> Image.Image:
    """Create a bold angled editorial ink rubber stamp ('REJECTED' / 'HIRED' / 'PASS')."""
    f = load_font(font_size, bold=True)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = int(tmp.textlength(text, font=f))
    bw, bh = tw + 46, font_size + 32
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, bw - 3, bh - 3), radius=12, fill=(255, 255, 255, 232), outline=color_rgb + (255,), width=5)
    d.rounded_rectangle((8, 8, bw - 9, bh - 9), radius=8, outline=color_rgb + (210,), width=2)
    d.text((23, 14), text, font=f, fill=color_rgb + (255,))
    return im.rotate(angle_deg, expand=True, resample=Image.Resampling.BICUBIC)


def make_vox_phone(
    pw: int,
    ph: int,
    accent: Tuple[int, int, int] = CHARCOAL,
    status_label: str = "App",
) -> Tuple[Image.Image, ImageDraw.ImageDraw, Tuple[int, int, int, int]]:
    im = Image.new("RGBA", (pw + 8, ph + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, pw + 7, ph + 7), radius=40, fill=(20, 22, 25, 44))
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=40, fill=(255, 255, 255, 255), outline=CHARCOAL + (255,), width=4)
    d.rounded_rectangle((8, 8, pw - 9, 54), radius=32, fill=accent + (255,))
    d.rectangle((8, 32, pw - 9, 54), fill=accent + (255,))
    nx = pw // 2
    d.rounded_rectangle((nx - 42, 16, nx + 42, 34), radius=9, fill=CHARCOAL + (255,))
    f_st = load_font(15, bold=True)
    d.text((24, 18), "9:41", font=f_st, fill=(255, 255, 255, 255))
    d.text((pw - 102, 18), status_label[:11], font=f_st, fill=(255, 255, 255, 255))
    return im, d, (14, 62, pw - 14, ph - 16)


def build_pointer_sprite() -> np.ndarray:
    im = Image.new("RGBA", (64, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    poly = [(8, 6), (8, 52), (20, 41), (28, 58), (36, 54), (28, 37), (44, 37)]
    sh = [(px + 4, py + 5) for px, py in poly]
    d.polygon(sh, fill=(20, 22, 25, 86))
    d.polygon(poly, fill=(20, 22, 25, 255))
    inner = [(12, 14), (12, 44), (21, 36), (29, 52), (32, 50), (24, 34), (37, 34)]
    d.polygon(inner, fill=(255, 230, 0, 255))  # Signature Vox Yellow inner cursor!
    return pil_to_bgra(im)


POINTER_SPRITE = build_pointer_sprite()


# ───────────────────────── DATA STRUCTURES ─────────────────────────
@dataclass
class MotionLayer:
    img_bgra: np.ndarray
    x: int
    y: int
    delay: float = 0.0
    dur: float = 0.42
    anim: str = "slide_up"
    slide_dist: int = 38
    float_amp: float = 0.0
    float_speed: float = 1.6
    float_phase: float = 0.0
    focus_slot: int = -1
    glow_rgb: Tuple[int, int, int] = COBALT
    pointer_anchor: Tuple[float, float] = (0.78, 0.56)
    caret_color_bgr: Tuple[int, int, int] = (25, 22, 20)
    border_radius: int = 20
    content_pad_br: int = 8
    rotate_speed: float = 0.0
    wobble_deg: float = 0.0
    inner_logo: Optional[Tuple[str, int, int, int, str]] = None
    # When True, this layer (e.g. a REJECTED/HIRED stamp) pops in cleanly when its focus_slot activates!
    reveal_on_focus: bool = False
    # Optional Vox Yellow highlighter bar sweeping behind headline/card!
    yellow_underline: bool = False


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
    delay: float = 0.16
    line_stagger: float = 0.17
    line_type_dur: float = 0.25
    focus_slot: int = -1
    glow_rgb: Tuple[int, int, int] = COBALT
    pointer_anchor: Tuple[float, float] = (0.58, 0.56)
    border_radius: int = 18
    # When True, code lines begin typing AT THE EXACT MILLISECOND this IDE's focus_slot becomes active!
    type_on_focus: bool = True


@dataclass
class VoxScene:
    accent_rgb: Tuple[int, int, int]
    layers: List[MotionLayer] = field(default_factory=list)
    ides: List[AnimatedIDE] = field(default_factory=list)
    pan_dir: int = 1


# ───────────────────────── REUSABLE VOX EDITORIAL BUILDERS ─────────────────────────
def make_vox_header(
    badge_text: str,
    badge_col: Tuple[int, int, int],
    khmer_title: str,
    en_subtitle: str = "",
) -> List[MotionLayer]:
    out: List[MotionLayer] = []
    # Signature Vox yellow/colored editorial eyebrow tag
    b_im = render_khmer_png(badge_text, 20, 960, "FFFFFF", "left", 0, "Battambang-Bold")
    bb = b_im.getbbox()
    if bb:
        b_im = b_im.crop(bb)
    bw, bh = b_im.width + 38, 42
    pill = Image.new("RGBA", (bw + 5, bh + 5), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((4, 4, bw + 3, bh + 3), radius=10, fill=(20, 22, 25, 42))
    pd.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=10, fill=badge_col + (255,), outline=CHARCOAL + (255,), width=2)
    pill.alpha_composite(b_im, (19, (bh - b_im.height) // 2))
    out.append(MotionLayer(pil_to_bgra(pill), SAFE_X0, SAFE_Y0, delay=0.0, dur=0.34, anim="pop_spring", content_pad_br=5))

    # Editorial Khmer Headline with animated Vox yellow highlighter underline + typewriter caret!
    km = render_khmer_png(khmer_title, font_size=42, max_width=SAFE_W - 10, hex_color="141619", align="left", shadow=0, font_name="Battambang-Bold")
    out.append(
        MotionLayer(
            pil_to_bgra(km), SAFE_X0 - 16, SAFE_Y0 + 44,
            delay=0.08, dur=0.78, anim="typewriter",
            caret_color_bgr=(0, 230, 255), content_pad_br=0, yellow_underline=True,
        )
    )

    if en_subtitle:
        fs = load_font(22, bold=False)
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        sw = min(SAFE_W, int(tmp.textlength(en_subtitle, font=fs)) + 24)
        sub_im = Image.new("RGBA", (sw, 36), (0, 0, 0, 0))
        ImageDraw.Draw(sub_im).text((2, 4), en_subtitle, font=fs, fill=SLATE + (255,))
        out.append(
            MotionLayer(
                pil_to_bgra(sub_im), SAFE_X0, SAFE_Y0 + 134,
                delay=0.30, dur=0.62, anim="typewriter",
                caret_color_bgr=(badge_col[2], badge_col[1], badge_col[0]), content_pad_br=0,
            )
        )
    return out


def make_floating_logo(name: str, x: int, y: int, size: int = 62, delay: float = 0.22, spin: bool = False, phase: float = 0.0) -> MotionLayer:
    return MotionLayer(
        img_bgra=load_logo_bgra(name, size),
        x=x, y=y, delay=delay, dur=0.44, anim="pop_spring",
        float_amp=4.5, float_speed=2.1, float_phase=phase,
        rotate_speed=44.0 if spin else 0.0,
        wobble_deg=0.0 if spin else 7.0,
        content_pad_br=0,
    )


def make_vox_code_card(
    x: int,
    y: int,
    w: int,
    h: int,
    filename: str,
    lines: List[Tuple[str, str]],
    font_size: int = 19,
    badge: Optional[Tuple[str, Tuple[int, int, int]]] = None,
    delay: float = 0.16,
    line_stagger: float = 0.16,
    focus_slot: int = 0,
    glow_rgb: Tuple[int, int, int] = CRIMSON,
    pointer_anchor: Tuple[float, float] = (0.58, 0.56),
    type_on_focus: bool = True,
) -> AnimatedIDE:
    """High-contrast dark editorial code diff window on archival newsprint."""
    chrome = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(chrome)
    d.rounded_rectangle((8, 8, w + 7, h + 7), radius=18, fill=(20, 22, 25, 58))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=(20, 24, 34, 255), outline=CHARCOAL + (255,), width=3)
    d.rounded_rectangle((0, 0, w - 1, 48), radius=18, fill=(32, 38, 52, 255))
    d.rectangle((0, 28, w - 1, 48), fill=(32, 38, 52, 255))
    d.line((0, 48, w - 1, 48), fill=(62, 72, 92, 255), width=1)
    for i, col in enumerate([(239, 68, 68), (255, 230, 0), (34, 197, 94)]):
        d.ellipse((18 + i * 22, 18, 30 + i * 22, 30), fill=col + (255,))
    d.text((96, 13), filename, font=load_font(18, mono=True, bold=True), fill=(236, 240, 246, 255))

    if badge:
        btxt, bcol = badge
        fb = load_font(16, bold=True)
        tw = int(d.textlength(btxt, font=fb)) + 26
        d.rounded_rectangle((w - tw - 14, 9, w - 14, 39), radius=10, fill=bcol + (255,))
        d.text((w - tw - 1, 14), btxt, font=fb, fill=(255, 255, 255, 255))

    f_code = load_font(font_size, mono=True)
    f_lnum = load_font(max(14, font_size - 4), mono=True)
    line_h = int(font_size * 1.54)
    y_start = 60
    color_map = {
        "normal": (241, 245, 249, 255),
        "comment": (148, 163, 184, 255),
        "bad": (254, 202, 202, 255),
        "good": (167, 243, 208, 255),
        "highlight": (255, 242, 128, 255),
        "keyword": (147, 197, 253, 255),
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
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(88, 24, 32, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(239, 68, 68, 255))
        elif tag == "good":
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(18, 64, 42, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(34, 197, 94, 255))
        elif tag == "highlight":
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(76, 66, 16, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(255, 230, 0, 255))
        sd.text((14, 4), f"{idx:02d}", font=f_lnum, fill=(104, 118, 140, 255))
        sd.text((52, 2), txt, font=f_code, fill=color_map.get(tag, color_map["normal"]))
        line_imgs.append(pil_to_bgra(strip))
        line_tags.append(tag)
        line_text_ends.append(min(w - 22, int(56 + sd.textlength(txt, font=f_code))))

    return AnimatedIDE(
        frame_bgra=pil_to_bgra(chrome),
        line_imgs=line_imgs,
        line_tags=line_tags,
        line_text_ends=line_text_ends,
        x=x, y=y, line_y_start=y_start, line_h=line_h,
        delay=delay, line_stagger=line_stagger,
        focus_slot=focus_slot, glow_rgb=glow_rgb,
        pointer_anchor=pointer_anchor, type_on_focus=type_on_focus,
    )


# ───────────────────────── VOX EDITORIAL NEWSPRINT BACKDROP ─────────────────────────
class VoxEditorialBackground:
    """Archival editorial paper (#F2EFE9) with subtle magazine column hairlines, halftone grain & yellow accent wash."""
    def __init__(self) -> None:
        self.base_bgr = np.full((H, W, 3), (233, 239, 242), dtype=np.uint8)
        # Subtle archival paper vignette + fine print grain
        yy = np.linspace(-1.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
        vig = np.clip(1.0 - 0.055 * (xx * xx + yy * yy), 0.90, 1.0)
        rng = np.random.default_rng(77)
        grain = rng.normal(0.0, 1.8, (H, W, 1)).astype(np.float32)
        self.base_bgr = np.clip(self.base_bgr.astype(np.float32) * vig[:, :, None] + grain, 0, 255).astype(np.uint8)

        # Editorial vertical column hairlines (subtle print magazine grid)
        for gx in range(160, 1761, 320):
            cv2.line(self.base_bgr, (gx, 0), (gx, H), (212, 218, 224), 1)
        # Subtle horizontal baseline rules
        for gy in range(96, 985, 222):
            cv2.line(self.base_bgr, (0, gy), (W, gy), (218, 223, 228), 1)

        self.qh, self.qw = H // 4, W // 4
        self.qy = np.linspace(0.0, 1.0, self.qh, dtype=np.float32)[:, None]
        self.qx = np.linspace(0.0, 1.0, self.qw, dtype=np.float32)[None, :]
        self._accent_cache: Dict[Tuple[int, int, int], np.ndarray] = {}

    def _get_tinted_base(self, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        if accent_rgb not in self._accent_cache:
            g1 = np.exp(-(((self.qx - 0.84) * 1.4) ** 2 + (self.qy - 0.18) ** 2) * 5.0) * 0.11
            g2 = np.exp(-(((self.qx - 0.14) * 1.4) ** 2 + (self.qy - 0.86) ** 2) * 5.2) * 0.075
            g1_full = cv2.resize(g1, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
            g2_full = cv2.resize(g2, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
            yel_bgr = np.array([0, 230, 255], dtype=np.float32)
            acc_bgr = np.array([accent_rgb[2], accent_rgb[1], accent_rgb[0]], dtype=np.float32)
            blended = self.base_bgr.astype(np.float32) * (1.0 - g1_full - g2_full) + yel_bgr * g1_full + acc_bgr * g2_full
            self._accent_cache[accent_rgb] = np.clip(blended, 0, 255).astype(np.uint8)
        return self._accent_cache[accent_rgb]

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int], cam_x: float = 0.0) -> np.ndarray:
        frame = self._get_tinted_base(accent_rgb).copy()
        # Subtle drifting halftone accent dots (44px spacing)
        step = 44
        ox = int((-cam_x - t * 10.0)) % step
        oy = int((-t * 5.0)) % step
        frame[oy::step, ox::step] = (188, 194, 200)
        return frame


# ───────────────────────── ROUNDED ACTIVE GLOW & VOX YELLOW HIGHLIGHTER ─────────────────────────
def rounded_rect_polyline(x0: float, y0: float, x1: float, y1: float, radius: float, arc_steps: int = 10) -> np.ndarray:
    r = max(2.0, min(radius, (x1 - x0) * 0.48, (y1 - y0) * 0.48))
    pts: List[Tuple[float, float]] = []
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


def draw_rounded_active_highlight(
    frame_bgr: np.ndarray,
    rect: Tuple[int, int, int, int],
    glow_rgb: Tuple[int, int, int],
    strength: float,
    t: float,
    border_radius: int = 20,
) -> None:
    if strength <= 0.04:
        return
    x0, y0, x1, y1 = rect
    x0, y0 = max(6, x0), max(6, y0)
    x1, y1 = min(W - 6, x1), min(H - 6, y1)
    if x1 - x0 < 30 or y1 - y0 < 30:
        return

    b, g, r_c = glow_rgb[2], glow_rgb[1], glow_rgb[0]
    pulse = 0.76 + 0.24 * math.sin(t * 5.0)
    a = min(1.0, strength * pulse)
    rad = float(max(4, border_radius))

    # Alpha-blended soft outer glow matching exact corner radius
    pad = 16
    gx0, gy0, gx1, gy1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    roi = frame_bgr[gy0:gy1, gx0:gx1]
    mask_l = np.zeros((gy1 - gy0, gx1 - gx0), dtype=np.float32)
    rx0, ry0, rx1, ry1 = float(x0 - gx0), float(y0 - gy0), float(x1 - gx0), float(y1 - gy0)
    poly_loc = rounded_rect_polyline(rx0 - 2, ry0 - 2, rx1 + 2, ry1 + 2, rad + 2, arc_steps=10).astype(np.int32)
    cv2.polylines(mask_l, [poly_loc], isClosed=True, color=1.0, thickness=10, lineType=cv2.LINE_AA)
    mask_l = cv2.GaussianBlur(mask_l, (17, 17), 0) * (0.58 * a)
    col_arr = np.array([b, g, r_c], dtype=np.float32)
    frame_bgr[gy0:gy1, gx0:gx1] = np.clip(
        roi.astype(np.float32) * (1.0 - mask_l[:, :, None]) + col_arr * mask_l[:, :, None],
        0, 255,
    ).astype(np.uint8)

    # Crisp active colored border hugging exact rounded corners
    full_poly = rounded_rect_polyline(float(x0), float(y0), float(x1), float(y1), rad, arc_steps=12)
    cv2.polylines(frame_bgr, [full_poly.astype(np.int32)], isClosed=True, color=(b, g, r_c), thickness=4, lineType=cv2.LINE_AA)

    # Racing Vox-yellow/white perimeter comet along exact rounded corners
    closed = np.vstack([full_poly, full_poly[:1]])
    diffs = np.diff(closed, axis=0)
    seg_lens = np.hypot(diffs[:, 0], diffs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seg_lens)])
    perim = float(cum[-1])
    if perim < 20.0:
        return
    head = (t * 560.0) % perim

    def pt_at(d: float) -> Tuple[int, int]:
        d = d % perim
        idx = max(0, min(int(np.searchsorted(cum, d, side="right")) - 1, len(seg_lens) - 1))
        sl = float(seg_lens[idx])
        frac = (d - float(cum[idx])) / sl if sl > 1e-5 else 0.0
        return (int(round(float(closed[idx, 0] + diffs[idx, 0] * frac))), int(round(float(closed[idx, 1] + diffs[idx, 1] * frac))))

    steps = 16
    tail_len = min(135.0, perim * 0.22)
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


def blit_bgra(
    dst_bgr: np.ndarray,
    src_bgra: np.ndarray,
    x0: int,
    y0: int,
    opacity: float = 1.0,
    clip_right_px: Optional[int] = None,
    scale: float = 1.0,
) -> Tuple[int, int, int, int]:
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


# ───────────────────────── 100% VOICE-SYNCED CUE TIMELINE EVALUATOR ─────────────────────────
def eval_voice_cue_state(
    focus_timeline: List[Dict],
    local_t: float,
) -> Tuple[int, int, float, Dict[int, float]]:
    """
    Evaluate exact voice-locked active state at `local_t`:
    Returns:
      - cur_slot: The exact focus_slot currently being spoken by the narrator (-1 if none)
      - prev_slot: The immediately preceding focus_slot (for smooth pointer glide & cross-fade)
      - slot_elapsed: Seconds elapsed since the current cue began
      - first_active_time: Dict mapping each focus_slot -> first local_t when the voice activates it
    """
    if not focus_timeline:
        return -1, -1, 0.0, {}

    first_active: Dict[int, float] = {}
    for entry in focus_timeline:
        s = int(entry["focus_slot"])
        if s >= 0 and s not in first_active:
            first_active[s] = float(entry["local_start"])

    ci = 0
    for idx, entry in enumerate(focus_timeline):
        if local_t >= float(entry["local_start"]):
            ci = idx
        else:
            break

    cur_entry = focus_timeline[ci]
    cur_slot = int(cur_entry["focus_slot"])
    prev_slot = int(focus_timeline[ci - 1]["focus_slot"]) if ci > 0 else -1
    slot_elapsed = max(0.0, local_t - float(cur_entry["local_start"]))
    return cur_slot, prev_slot, slot_elapsed, first_active


def compute_voice_focus_strength(
    slot: int,
    cur_slot: int,
    prev_slot: int,
    slot_elapsed: float,
) -> float:
    """
    100% Voice-Locked Focus Strength:
    - Active slot ramps 0 -> 1 in 0.28s and STAYS LOCKED at 1.0 until the next voice cue!
    - Previous slot eases 1 -> 0 in 0.28s simultaneously (perfect symmetry!).
    """
    if slot < 0:
        return 0.0
    ramp = 0.28
    if slot == cur_slot:
        return ease_out_cubic(min(1.0, slot_elapsed / ramp))
    if slot == prev_slot and prev_slot != cur_slot and slot_elapsed < ramp:
        return 1.0 - ease_out_cubic(slot_elapsed / ramp)
    return 0.0


def draw_cue_pointer(
    frame_bgr: np.ndarray,
    anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
    cur_slot: int,
    prev_slot: int,
    slot_elapsed: float,
    local_t: float,
    exit_progress: float,
) -> None:
    """Animated vector pointer locked 1:1 to voice cues — glides cleanly ONLY when voice moves to next item!"""
    if not anchors or cur_slot not in anchors or exit_progress > 0.15 or local_t < 0.22:
        return

    tx, ty, glow_rgb = anchors[cur_slot]
    if prev_slot >= 0 and prev_slot in anchors and prev_slot != cur_slot:
        sx, sy, _ = anchors[prev_slot]
        travel_dur = 0.44
    else:
        sx, sy = SAFE_X1 - 70, SAFE_Y1 - 50
        travel_dur = 0.48

    u = min(1.0, slot_elapsed / travel_dur)
    e = ease_in_out_cubic(u)
    arc = math.sin(e * math.pi) * (-38.0 if (cur_slot % 2 == 0) else 32.0)
    px = int(round(sx + (tx - sx) * e))
    py = int(round(sy + (ty - sy) * e + arc))

    click_t = slot_elapsed - travel_dur
    ptr_scale = 1.0
    if 0.0 <= click_t <= 0.24:
        ptr_scale = 1.0 - 0.18 * math.sin((click_t / 0.24) * math.pi)

    if 0.0 <= click_t <= 0.68:
        ru = click_t / 0.68
        rad1 = int(10 + 48 * ease_out_cubic(ru))
        rad2 = int(4 + 28 * ease_out_cubic(max(0.0, (click_t - 0.08) / 0.60)))
        alpha_r = max(0.0, 1.0 - ru)
        col_bgr = (glow_rgb[2], glow_rgb[1], glow_rgb[0])
        overlay = frame_bgr.copy()
        cv2.circle(overlay, (tx, ty), rad1, col_bgr, 3, cv2.LINE_AA)
        if rad2 > 6:
            cv2.circle(overlay, (tx, ty), rad2, (25, 22, 20), 2, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.78 * alpha_r, frame_bgr, 1.0 - 0.78 * alpha_r, 0.0, dst=frame_bgr)

    if u >= 1.0:
        px += int(round(math.sin(local_t * 2.3) * 2.5))
        py += int(round(math.cos(local_t * 1.9) * 2.5))

    op = min(1.0, (local_t - 0.22) / 0.22) * (1.0 - exit_progress * 4.0)
    blit_bgra(frame_bgr, POINTER_SPRITE, px - 8, py - 6, opacity=max(0.0, op), scale=ptr_scale)


def draw_vox_scene(
    frame_bgr: np.ndarray,
    scene: VoxScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
    enter_pan_dx: int = 0,
) -> None:
    """Render a Vox Editorial scene with 100% voice-synced active highlight, zoom, code typing & pointer!"""
    exit_dx = int(-exit_progress * 260.0 * scene.pan_dir) + enter_pan_dx
    exit_op = max(0.0, 1.0 - exit_progress * 1.15)
    if exit_op <= 0.01:
        return

    cur_slot, prev_slot, slot_elapsed, first_active = eval_voice_cue_state(focus_timeline, local_t)
    distinct_slots = {ly.focus_slot for ly in scene.layers if ly.focus_slot >= 0} | {ide.focus_slot for ide in scene.ides if ide.focus_slot >= 0}
    n_slots = len(distinct_slots)

    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]] = {}
    active_queue: List[Tuple[str, object, float]] = []
    overlay_queue: List[Tuple[MotionLayer, float, float]] = []

    for ly in scene.layers:
        eff_delay = first_active.get(ly.focus_slot, ly.delay) if (ly.reveal_on_focus and ly.focus_slot >= 0) else ly.delay
        if local_t < eff_delay:
            continue
        fs = compute_voice_focus_strength(ly.focus_slot, cur_slot, prev_slot, slot_elapsed)
        # Keep reveal_on_focus stamps & floating animated brand logos on top of active cards!
        if ly.reveal_on_focus or ly.rotate_speed != 0.0 or ly.wobble_deg != 0.0:
            overlay_queue.append((ly, eff_delay, fs))
            continue
        if fs > 0.25 and exit_progress == 0.0:
            active_queue.append(("layer", ly, fs))
            continue
        _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    for ide in scene.ides:
        if local_t < ide.delay:
            continue
        fs = compute_voice_focus_strength(ide.focus_slot, cur_slot, prev_slot, slot_elapsed)
        type_start = first_active.get(ide.focus_slot, ide.delay) if (ide.type_on_focus and ide.focus_slot >= 0) else ide.delay
        if fs > 0.25 and exit_progress == 0.0:
            active_queue.append(("ide", (ide, type_start), fs))
            continue
        _render_ide(frame_bgr, ide, type_start, n_slots, fs, local_t, global_t, exit_dx, exit_op, exit_progress, pointer_anchors)

    for kind, obj, fs in active_queue:
        if kind == "layer":
            ly = obj  # type: ignore[assignment]
            eff_delay = first_active.get(ly.focus_slot, ly.delay) if (ly.reveal_on_focus and ly.focus_slot >= 0) else ly.delay
            _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)
        else:
            ide, type_start = obj  # type: ignore[misc]
            _render_ide(frame_bgr, ide, type_start, n_slots, fs, local_t, global_t, exit_dx, exit_op, exit_progress, pointer_anchors)

    for ly, eff_delay, fs in overlay_queue:
        _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    draw_cue_pointer(frame_bgr, pointer_anchors, cur_slot, prev_slot, slot_elapsed, local_t, exit_progress)


def _render_layer(
    frame_bgr: np.ndarray,
    ly: MotionLayer,
    eff_delay: float,
    n_slots: int,
    f_str: float,
    local_t: float,
    global_t: float,
    exit_dx: int,
    exit_op: float,
    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
) -> None:
    u = min(1.0, (local_t - eff_delay) / max(0.01, ly.dur))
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
        sc_f = 0.82 + 0.18 * e
        dy = int(round((1.0 - min(1.0, u)) * 16))
        op *= min(1.0, u * 3.0)
    elif ly.anim == "typewriter":
        e = ease_out_cubic(u)
        steps = 26
        quant = min(1.0, math.floor(e * steps + 0.4) / steps) if u < 0.96 else 1.0
        clip_w = max(4, int(round(ly.img_bgra.shape[1] * quant)))
        op *= min(1.0, u * 4.0)
        if local_t - eff_delay < ly.dur + 0.70:
            draw_caret = (u < 0.98) or (int(global_t * 5.0) % 2 == 0)
    else:
        op *= ease_out_cubic(u)

    # Signature Vox Yellow Highlighter Swipe underneath editorial headline!
    if ly.yellow_underline and exit_dx == 0:
        hu = ease_out_cubic(min(1.0, (local_t - eff_delay) / 0.65))
        hw = int(round(min(SAFE_W - 80, ly.img_bgra.shape[1] - 28) * hu))
        if hw > 10:
            hx0 = max(SAFE_X0, ly.x + 16)
            hy0 = ly.y + int(ly.img_bgra.shape[0] * 0.54)
            hy1 = min(H - 1, hy0 + 22)
            hx1 = min(SAFE_X1, hx0 + hw)
            if hx1 > hx0 and hy1 > hy0:
                roi = frame_bgr[hy0:hy1, hx0:hx1].astype(np.float32)
                yel = np.array([0, 230, 255], dtype=np.float32)
                frame_bgr[hy0:hy1, hx0:hx1] = np.clip(roi * 0.30 + yel * 0.70, 0, 255).astype(np.uint8)

    if ly.focus_slot >= 0 and n_slots > 1 and u >= 0.85:
        sc_f *= (0.986 + 0.056 * f_str)
        op *= (0.84 + 0.16 * f_str)
    elif ly.focus_slot >= 0 and n_slots == 1 and u >= 0.85:
        sc_f *= (1.0 + 0.032 * f_str)

    if ly.float_amp > 0.0 and u >= 0.85:
        settle = min(1.0, (u - 0.85) / 0.15)
        dy += int(round(math.sin(global_t * ly.float_speed + ly.float_phase) * ly.float_amp * settle))

    src_img = ly.img_bgra
    if ly.rotate_speed != 0.0:
        src_img = rotate_bgra(src_img, -(global_t * ly.rotate_speed))
    elif ly.wobble_deg != 0.0:
        src_img = rotate_bgra(src_img, math.sin(global_t * 2.4 + ly.float_phase) * ly.wobble_deg)

    rect = blit_bgra(frame_bgr, src_img, ly.x + dx + exit_dx, ly.y + dy, opacity=op, clip_right_px=clip_w, scale=sc_f)

    if ly.inner_logo is not None:
        lname, lsize, rcx, rcy, lmode = ly.inner_logo
        logo = load_logo_bgra(lname, lsize)
        if lmode == "spin":
            logo = rotate_bgra(logo, -(global_t * (54.0 + 36.0 * f_str)))
        else:
            logo = rotate_bgra(logo, math.sin(global_t * 2.8 + ly.float_phase) * (6.5 + 4.0 * f_str))
        rx0_l, ry0_l, _, _ = rect
        lcx = int(round(rx0_l + rcx * sc_f))
        lcy = int(round(ry0_l + rcy * sc_f))
        blit_bgra(frame_bgr, logo, lcx - lsize // 2, lcy - lsize // 2, opacity=op, scale=sc_f * (1.0 + 0.08 * f_str))

    if draw_caret and clip_w is not None and exit_dx == 0:
        cx = min(W - 10, ly.x + clip_w + 2)
        cy0 = max(0, ly.y + int(ly.img_bgra.shape[0] * 0.20))
        cy1 = min(H - 1, ly.y + int(ly.img_bgra.shape[0] * 0.78))
        if cy1 > cy0:
            cv2.rectangle(frame_bgr, (cx, cy0), (cx + 4, cy1), ly.caret_color_bgr, -1)

    if ly.focus_slot >= 0 and not ly.reveal_on_focus:
        pad_s = int(round(ly.content_pad_br * sc_f))
        card_rect = (rect[0], rect[1], rect[2] - pad_s, rect[3] - pad_s)
        ax = int(card_rect[0] + (card_rect[2] - card_rect[0]) * ly.pointer_anchor[0])
        ay = int(card_rect[1] + (card_rect[3] - card_rect[1]) * ly.pointer_anchor[1])
        pointer_anchors[ly.focus_slot] = (ax, ay, ly.glow_rgb)
        if f_str > 0.05 and exit_dx == 0:
            draw_rounded_active_highlight(frame_bgr, card_rect, ly.glow_rgb, f_str, global_t, border_radius=int(round(ly.border_radius * sc_f)))


def _render_ide(
    frame_bgr: np.ndarray,
    ide: AnimatedIDE,
    type_start: float,
    n_slots: int,
    f_str: float,
    local_t: float,
    global_t: float,
    exit_dx: int,
    exit_op: float,
    exit_progress: float,
    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
) -> None:
    u_box = min(1.0, (local_t - ide.delay) / 0.38)
    dy_box = int(round((1.0 - ease_out_cubic(u_box)) * 28))
    op_box = exit_op * min(1.0, u_box * 2.2)

    sc_f = 1.0
    if ide.focus_slot >= 0 and n_slots > 1 and u_box >= 0.85:
        sc_f = 0.986 + 0.044 * f_str
        op_box *= (0.82 + 0.18 * f_str)

    rect = blit_bgra(frame_bgr, ide.frame_bgra, ide.x + exit_dx, ide.y + dy_box, opacity=op_box, scale=sc_f)
    pad_s = int(round(8 * sc_f))
    card_rect = (rect[0], rect[1], rect[2] - pad_s, rect[3] - pad_s)
    rx0, ry0 = card_rect[0], card_rect[1]

    # Voice-synced code line typing: starts at `type_start` (exact moment narrator talks about this IDE!)
    active_cursor: Optional[Tuple[int, int]] = None
    for li, (l_img, l_tag, end_x) in enumerate(zip(ide.line_imgs, ide.line_tags, ide.line_text_ends)):
        l_start = type_start + 0.10 + li * ide.line_stagger
        if local_t < l_start:
            break
        lu = min(1.0, (local_t - l_start) / ide.line_type_dur)
        le = ease_out_cubic(lu)
        ly_pos = int(round(ry0 + (ide.line_y_start + li * ide.line_h) * sc_f))
        lx_pos = int(round(rx0 + 4 * sc_f))
        clip_w = max(52, int(round((52 + (end_x - 52) * le) * sc_f))) if lu < 1.0 else None
        l_src = cv2.resize(l_img, (max(2, int(round(l_img.shape[1] * sc_f))), max(2, int(round(l_img.shape[0] * sc_f)))), interpolation=cv2.INTER_LINEAR) if abs(sc_f - 1.0) > 0.004 else l_img
        blit_bgra(frame_bgr, l_src, lx_pos, ly_pos, opacity=op_box, clip_right_px=clip_w)
        if lu < 1.0:
            active_cursor = (lx_pos + 2 + (clip_w or int(end_x * sc_f)), ly_pos + 3)

    if active_cursor is not None and exit_progress == 0.0:
        cx, cy = active_cursor
        ch = max(12, int(ide.line_h * sc_f) - 8)
        if 0 <= cx < W - 12 and 0 <= cy < H - ch:
            cv2.rectangle(frame_bgr, (cx, cy), (cx + 10, cy + ch), (0, 230, 255), -1)

    if ide.focus_slot >= 0:
        ax = int(card_rect[0] + (card_rect[2] - card_rect[0]) * ide.pointer_anchor[0])
        ay = int(card_rect[1] + (card_rect[3] - card_rect[1]) * ide.pointer_anchor[1])
        pointer_anchors[ide.focus_slot] = (ax, ay, ide.glow_rgb)
        if f_str > 0.05 and exit_dx == 0:
            draw_rounded_active_highlight(frame_bgr, card_rect, ide.glow_rgb, f_str, global_t, border_radius=int(round(ide.border_radius * sc_f)))
