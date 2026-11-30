"""
YouTube Topic 4 — `under-the-hood` Hand-Drawn Ink & Cream Dot-Grid Paper Motion Engine
Inspired directly by `Rajesh-Royal/under-the-hood` (from user's video-skill-links.txt):
- Warm cream dot-grid paper background (#FAF6EE) with subtle camera drift & dot-grid motion
- Crisp hand-inked architectural cards with offset ink shadows & color-coded semantics:
    * BLUE   (#2563EB): Requests / Deep Links / API Calls
    * ORANGE (#EA580C): Responses / KHQR Payloads / Callbacks
    * GREEN  (#16A34A): Verified / HMAC / Encrypted / PAID
    * RED    (#DC2626): Edge Cases / OS Kill / Double Charge
    * INK    (#1E2430): Sharp Battambang Khmer typography & hand-drawn connectors
- LIVE FLYING DATA PACKETS traveling smoothly along curved ink Bezier arcs between boxes!
- Exact rounded-corner active glow + curved perimeter comet + active focus zoom (1.045x)
- Typewriter text-typing effect + live line-by-line code typing + official animated logos
- Curved-path animated vector pointer with click-press dip & ripple rings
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

# Invisible YouTube / Broadcast Title-Safe Area (never rendered!)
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

# Under-the-Hood Warm Editorial Ink Palette (RGB)
PAPER_BG = (250, 246, 238)       # #FAF6EE cream paper
PAPER_DOT = (212, 204, 190)      # #D4CCBE soft dot grid
INK = (30, 36, 48)               # #1E2430 deep ink
INK_MUTED = (96, 106, 124)       # #606A7C slate pencil
BLUE = (37, 99, 235)             # #2563EB Request Blue
BLUE_TINT = (239, 246, 255)      # #EFF6FF
ORANGE = (234, 88, 12)           # #EA580C Response Orange
ORANGE_TINT = (255, 247, 237)    # #FFF7ED
GREEN = (22, 163, 74)            # #16A34A Verified Green
GREEN_TINT = (240, 253, 244)     # #F0FDF4
RED = (220, 38, 38)              # #DC2626 Danger Crimson
RED_TINT = (254, 242, 242)       # #FEF2F2
VIOLET = (124, 58, 237)          # #7C3AED Deep Link / State
VIOLET_TINT = (245, 243, 255)    # #F5F3FF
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
    c1 = 1.42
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
    hex_color: str = "1E2430",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"uth|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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


def paste_emoji(im: Image.Image, emoji: str, x: int, y: int, size: int = 42) -> None:
    em = render_khmer_png(emoji, font_size=size, max_width=size * 3, hex_color="1E2430", align="center", shadow=0)
    im.alpha_composite(em, (int(x - em.width // 2), int(y - em.height // 2)))


def draw_ink_card(
    w: int,
    h: int,
    border_col: Tuple[int, int, int] = INK,
    fill: Tuple[int, int, int] = CARD_WHITE,
    radius: int = 22,
    border_w: int = 3,
    shadow_offset: int = 7,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Create a hand-inked architectural paper card with crisp offset ink shadow."""
    im = Image.new("RGBA", (w + shadow_offset, h + shadow_offset), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Soft editorial offset ink shadow
    d.rounded_rectangle(
        (shadow_offset, shadow_offset, w + shadow_offset - 1, h + shadow_offset - 1),
        radius=radius,
        fill=(30, 36, 48, 38),
    )
    # Crisp paper surface + bold ink border
    d.rounded_rectangle(
        (0, 0, w - 1, h - 1),
        radius=radius,
        fill=fill + (255,),
        outline=border_col + (255,),
        width=border_w,
    )
    return im, d


def make_ink_phone(
    pw: int,
    ph: int,
    accent: Tuple[int, int, int] = BLUE,
    status_label: str = "KHQR",
) -> Tuple[Image.Image, ImageDraw.ImageDraw, Tuple[int, int, int, int]]:
    im = Image.new("RGBA", (pw + 8, ph + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, pw + 7, ph + 7), radius=42, fill=(30, 36, 48, 42))
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=42, fill=(255, 255, 255, 255), outline=INK + (255,), width=4)
    # Accent header strip inside phone
    d.rounded_rectangle((8, 8, pw - 9, 54), radius=34, fill=accent + (255,))
    d.rectangle((8, 32, pw - 9, 54), fill=accent + (255,))
    nx = pw // 2
    d.rounded_rectangle((nx - 44, 16, nx + 44, 34), radius=9, fill=INK + (255,))
    f_st = load_font(15, bold=True)
    d.text((24, 18), "9:41", font=f_st, fill=(255, 255, 255, 255))
    d.text((pw - 104, 18), status_label[:11], font=f_st, fill=(255, 255, 255, 255))
    return im, d, (14, 62, pw - 14, ph - 16)


def draw_qr_pattern(d: ImageDraw.ImageDraw, x0: int, y0: int, size: int, accent: Tuple[int, int, int] = INK) -> None:
    """Draw a crisp stylized KHQR code grid with 3 finder squares + center KHQR badge."""
    d.rounded_rectangle((x0, y0, x0 + size, y0 + size), radius=14, fill=(255, 255, 255, 255), outline=INK + (255,), width=3)
    cell = (size - 24) // 11
    ox, oy = x0 + 12, y0 + 12
    # Deterministic QR module pattern
    for r in range(11):
        for c in range(11):
            in_tl = r < 3 and c < 3
            in_tr = r < 3 and c >= 8
            in_bl = r >= 8 and c < 3
            in_mid = 4 <= r <= 6 and 4 <= c <= 6
            if in_tl or in_tr or in_bl:
                border = (r in (0, 2, 8, 10)) or (c in (0, 2, 8, 10))
                if border:
                    d.rectangle((ox + c * cell, oy + r * cell, ox + (c + 1) * cell - 2, oy + (r + 1) * cell - 2), fill=INK + (255,))
            elif in_mid:
                continue
            elif (r * 7 + c * 13 + r * c) % 3 == 0:
                d.rectangle((ox + c * cell, oy + r * cell, ox + (c + 1) * cell - 2, oy + (r + 1) * cell - 2), fill=accent + (255,))
    # Center KHQR crimson badge
    cx, cy = x0 + size // 2, y0 + size // 2
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(220, 38, 38, 255), outline=(255, 255, 255, 255), width=3)
    d.text((cx - 12, cy - 8), "QR", font=load_font(14, bold=True), fill=(255, 255, 255, 255))


def build_pointer_sprite() -> np.ndarray:
    """Crisp ink-styled pointer cursor that pops brightly on cream paper."""
    im = Image.new("RGBA", (64, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    poly = [(8, 6), (8, 52), (20, 41), (28, 58), (36, 54), (28, 37), (44, 37)]
    sh = [(px + 4, py + 5) for px, py in poly]
    d.polygon(sh, fill=(30, 36, 48, 80))
    d.polygon(poly, fill=(255, 255, 255, 255))
    d.line(poly + [poly[0]], fill=(30, 36, 48, 255), width=6, joint="curve")
    d.polygon(poly, fill=(30, 36, 48, 255))
    # Crisp white inner highlight
    inner = [(12, 14), (12, 44), (21, 36), (29, 52), (32, 50), (24, 34), (37, 34)]
    d.polygon(inner, fill=(255, 255, 255, 255))
    return pil_to_bgra(im)


POINTER_SPRITE = build_pointer_sprite()


# ───────────────────────── DATA STRUCTURES: LAYERS, FLYING PACKETS, CODE CARDS ─────────────────────────
@dataclass
class FlyingPacket:
    """Signature `under-the-hood` animated data packet flying along a curved ink Bezier arc!"""
    p0: Tuple[int, int]
    p1: Tuple[int, int]
    arc_height: int             # Negative = bows upward, Positive = bows downward
    label: str
    color_rgb: Tuple[int, int, int]   # BLUE (request), ORANGE (response), GREEN (verified), RED (error)
    delay: float = 0.40
    travel_dur: float = 1.65
    loop_period: float = 3.2    # Loops smoothly every N seconds while scene stays on screen!
    dashed: bool = True


@dataclass
class MotionLayer:
    img_bgra: np.ndarray
    x: int
    y: int
    delay: float = 0.0
    dur: float = 0.45
    anim: str = "slide_up"
    slide_dist: int = 42
    float_amp: float = 0.0
    float_speed: float = 1.6
    float_phase: float = 0.0
    focus_slot: int = -1
    glow_rgb: Tuple[int, int, int] = BLUE
    pointer_anchor: Tuple[float, float] = (0.76, 0.56)
    caret_color_bgr: Tuple[int, int, int] = (235, 99, 37)
    border_radius: int = 22
    content_pad_br: int = 7     # Offset shadow padding so active glow hugs the card, not the shadow!
    rotate_speed: float = 0.0
    wobble_deg: float = 0.0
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
    line_stagger: float = 0.18
    line_type_dur: float = 0.26
    focus_slot: int = -1
    glow_rgb: Tuple[int, int, int] = BLUE
    pointer_anchor: Tuple[float, float] = (0.60, 0.54)
    border_radius: int = 18


@dataclass
class UTHScene:
    accent_rgb: Tuple[int, int, int]
    layers: List[MotionLayer] = field(default_factory=list)
    ides: List[AnimatedIDE] = field(default_factory=list)
    packets: List[FlyingPacket] = field(default_factory=list)
    focus_step_sec: float = 3.2
    pan_dir: int = 1            # +1 camera pans right into next world, -1 pans left


# ───────────────────────── REUSABLE UNDER-THE-HOOD COMPONENT BUILDERS ─────────────────────────
def make_header_layers(
    badge_text: str,
    badge_col: Tuple[int, int, int],
    khmer_title: str,
    en_subtitle: str = "",
) -> List[MotionLayer]:
    out: List[MotionLayer] = []
    # Pill badge on cream paper
    b_im = render_khmer_png(badge_text, 20, 960, f"{badge_col[0]:02X}{badge_col[1]:02X}{badge_col[2]:02X}", "left", 0, "Battambang-Bold")
    bb = b_im.getbbox()
    if bb:
        b_im = b_im.crop(bb)
    bw, bh = b_im.width + 38, 42
    pill = Image.new("RGBA", (bw + 4, bh + 4), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((3, 3, bw + 2, bh + 2), radius=21, fill=(30, 36, 48, 32))
    pd.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=21, fill=(255, 255, 255, 255), outline=badge_col + (255,), width=3)
    pill.alpha_composite(b_im, (19, (bh - b_im.height) // 2))
    out.append(MotionLayer(pil_to_bgra(pill), SAFE_X0, SAFE_Y0, delay=0.0, dur=0.36, anim="pop_spring", content_pad_br=4))

    # Deep Ink Battambang Khmer headline with typewriter caret!
    km = render_khmer_png(khmer_title, font_size=42, max_width=SAFE_W - 10, hex_color="1E2430", align="left", shadow=0, font_name="Battambang-Bold")
    out.append(
        MotionLayer(
            pil_to_bgra(km), SAFE_X0 - 16, SAFE_Y0 + 44,
            delay=0.10, dur=0.82, anim="typewriter",
            caret_color_bgr=(badge_col[2], badge_col[1], badge_col[0]), content_pad_br=0,
        )
    )

    if en_subtitle:
        fs = load_font(22, bold=False)
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        sw = min(SAFE_W, int(tmp.textlength(en_subtitle, font=fs)) + 24)
        sub_im = Image.new("RGBA", (sw, 36), (0, 0, 0, 0))
        ImageDraw.Draw(sub_im).text((2, 4), en_subtitle, font=fs, fill=INK_MUTED + (255,))
        out.append(
            MotionLayer(
                pil_to_bgra(sub_im), SAFE_X0, SAFE_Y0 + 134,
                delay=0.34, dur=0.65, anim="typewriter",
                caret_color_bgr=(badge_col[2], badge_col[1], badge_col[0]), content_pad_br=0,
            )
        )
    return out


def make_floating_logo(name: str, x: int, y: int, size: int = 68, delay: float = 0.18, spin: bool = False, phase: float = 0.0) -> MotionLayer:
    return MotionLayer(
        img_bgra=load_logo_bgra(name, size),
        x=x, y=y, delay=delay, dur=0.48, anim="pop_spring",
        float_amp=5.0, float_speed=2.1, float_phase=phase,
        rotate_speed=44.0 if spin else 0.0,
        wobble_deg=0.0 if spin else 7.5,
        content_pad_br=0,
    )


def make_code_card(
    x: int,
    y: int,
    w: int,
    h: int,
    filename: str,
    lines: List[Tuple[str, str]],
    font_size: int = 20,
    badge: Optional[Tuple[str, Tuple[int, int, int]]] = None,
    delay: float = 0.18,
    line_stagger: float = 0.17,
    focus_slot: int = 0,
    glow_rgb: Tuple[int, int, int] = BLUE,
    pointer_anchor: Tuple[float, float] = (0.56, 0.56),
) -> AnimatedIDE:
    """Hand-inked dark slate code notebook contrasting sharply against the warm cream paper!"""
    chrome = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(chrome)
    d.rounded_rectangle((8, 8, w + 7, h + 7), radius=18, fill=(30, 36, 48, 52))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=(24, 30, 44, 255), outline=INK + (255,), width=3)
    d.rounded_rectangle((0, 0, w - 1, 48), radius=18, fill=(36, 44, 62, 255))
    d.rectangle((0, 28, w - 1, 48), fill=(36, 44, 62, 255))
    d.line((0, 48, w - 1, 48), fill=(64, 76, 102, 255), width=1)
    for i, col in enumerate([(239, 68, 68), (245, 158, 11), (34, 197, 94)]):
        d.ellipse((18 + i * 22, 18, 30 + i * 22, 30), fill=col + (255,))
    d.text((98, 13), filename, font=load_font(19, mono=True, bold=True), fill=(226, 232, 240, 255))

    if badge:
        btxt, bcol = badge
        fb = load_font(17, bold=True)
        tw = int(d.textlength(btxt, font=fb)) + 26
        d.rounded_rectangle((w - tw - 14, 9, w - 14, 39), radius=15, fill=bcol + (255,))
        d.text((w - tw - 1, 14), btxt, font=fb, fill=(255, 255, 255, 255))

    f_code = load_font(font_size, mono=True)
    f_lnum = load_font(max(15, font_size - 4), mono=True)
    line_h = int(font_size * 1.54)
    y_start = 62
    color_map = {
        "normal": (241, 245, 249, 255),
        "comment": (148, 163, 184, 255),
        "bad": (254, 202, 202, 255),
        "good": (167, 243, 208, 255),
        "highlight": (254, 240, 138, 255),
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
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(82, 24, 34, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(239, 68, 68, 255))
        elif tag == "good":
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(18, 60, 44, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(34, 197, 94, 255))
        elif tag == "highlight":
            sd.rectangle((0, 0, w - 9, line_h - 3), fill=(72, 54, 20, 245))
            sd.rectangle((0, 0, 5, line_h - 3), fill=(250, 204, 21, 255))
        sd.text((14, 4), f"{idx:02d}", font=f_lnum, fill=(100, 116, 139, 255))
        sd.text((54, 2), txt, font=f_code, fill=color_map.get(tag, color_map["normal"]))
        line_imgs.append(pil_to_bgra(strip))
        line_tags.append(tag)
        line_text_ends.append(min(w - 22, int(58 + sd.textlength(txt, font=f_code))))

    return AnimatedIDE(
        frame_bgra=pil_to_bgra(chrome),
        line_imgs=line_imgs,
        line_tags=line_tags,
        line_text_ends=line_text_ends,
        x=x, y=y, line_y_start=y_start, line_h=line_h,
        delay=delay, line_stagger=line_stagger,
        focus_slot=focus_slot, glow_rgb=glow_rgb, pointer_anchor=pointer_anchor,
    )


# ───────────────────────── CREAM DOT-GRID PAPER BACKDROP + LIVE FLYING PACKETS ─────────────────────────
class CreamDotPaperBackground:
    """Warm cream dot-grid notebook paper (#FAF6EE) with subtle camera drift & soft pastel corner wash."""
    def __init__(self) -> None:
        # Base warm cream BGR
        self.base_bgr = np.full((H, W, 3), (238, 246, 250), dtype=np.uint8)
        # Subtle warm paper vignette at edges
        yy = np.linspace(-1.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
        vig = np.clip(1.0 - 0.045 * (xx * xx + yy * yy), 0.92, 1.0)
        self.base_bgr = (self.base_bgr.astype(np.float32) * vig[:, :, None]).astype(np.uint8)

        # Pre-draw dot-grid tile (36px spacing) onto a slightly oversized mask for zero-cost scrolling!
        self.step = 36
        self.qh, self.qw = H // 4, W // 4
        self.qy = np.linspace(0.0, 1.0, self.qh, dtype=np.float32)[:, None]
        self.qx = np.linspace(0.0, 1.0, self.qw, dtype=np.float32)[None, :]

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int], cam_x: float = 0.0) -> np.ndarray:
        frame = self.base_bgr.copy()

        # Soft watercolor corner wash matching the active chapter's semantic color (Blue/Orange/Green/Red)
        cx1 = 0.16 + 0.06 * math.sin(t * 0.30)
        cy1 = 0.18 + 0.05 * math.cos(t * 0.25)
        g1 = np.exp(-(((self.qx - cx1) * 1.35) ** 2 + (self.qy - cy1) ** 2) * 4.5) * 0.085
        g1_full = cv2.resize(g1, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
        target_bgr = np.array([accent_rgb[2], accent_rgb[1], accent_rgb[0]], dtype=np.float32)
        frame = np.clip(frame.astype(np.float32) * (1.0 - g1_full) + target_bgr * g1_full, 0, 255).astype(np.uint8)

        # Crisp cream paper dot-grid drifting smoothly with camera pan!
        ox = int((-cam_x - t * 14.0)) % self.step
        oy = int((-t * 8.0)) % self.step
        # Vectorized 2x2 dot grid stamps
        dot_bgr = (188, 200, 210)
        for dy in (0, 1):
            for dx in (0, 1):
                frame[oy + dy :: self.step, ox + dx :: self.step] = dot_bgr
        return frame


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
    border_radius: int = 22,
) -> None:
    """Rounded editorial aura + crisp colored active ring + smooth curved perimeter tracer on cream paper!"""
    if strength <= 0.04:
        return
    x0, y0, x1, y1 = rect
    x0, y0 = max(6, x0), max(6, y0)
    x1, y1 = min(W - 6, x1), min(H - 6, y1)
    if x1 - x0 < 30 or y1 - y0 < 30:
        return

    b, g, r_c = glow_rgb[2], glow_rgb[1], glow_rgb[0]
    pulse = 0.72 + 0.28 * math.sin(t * 5.0)
    a = min(1.0, strength * pulse)
    rad = float(max(4, border_radius))

    # Alpha-blended soft rounded halo (works cleanly on light cream paper!)
    pad = 16
    gx0, gy0, gx1, gy1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    roi = frame_bgr[gy0:gy1, gx0:gx1]
    mask_l = np.zeros((gy1 - gy0, gx1 - gx0), dtype=np.float32)
    rx0, ry0, rx1, ry1 = float(x0 - gx0), float(y0 - gy0), float(x1 - gx0), float(y1 - gy0)
    poly_loc = rounded_rect_polyline(rx0 - 2, ry0 - 2, rx1 + 2, ry1 + 2, rad + 2, arc_steps=10).astype(np.int32)
    cv2.polylines(mask_l, [poly_loc], isClosed=True, color=1.0, thickness=10, lineType=cv2.LINE_AA)
    mask_l = cv2.GaussianBlur(mask_l, (17, 17), 0) * (0.55 * a)
    col_arr = np.array([b, g, r_c], dtype=np.float32)
    frame_bgr[gy0:gy1, gx0:gx1] = np.clip(
        roi.astype(np.float32) * (1.0 - mask_l[:, :, None]) + col_arr * mask_l[:, :, None],
        0, 255,
    ).astype(np.uint8)

    # Crisp active colored border hugging exact rounded corners
    full_poly = rounded_rect_polyline(float(x0), float(y0), float(x1), float(y1), rad, arc_steps=12)
    cv2.polylines(frame_bgr, [full_poly.astype(np.int32)], isClosed=True, color=(b, g, r_c), thickness=4, lineType=cv2.LINE_AA)

    # Racing bright comet along exact rounded perimeter
    closed = np.vstack([full_poly, full_poly[:1]])
    diffs = np.diff(closed, axis=0)
    seg_lens = np.hypot(diffs[:, 0], diffs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seg_lens)])
    perim = float(cum[-1])
    if perim < 20.0:
        return
    head = (t * 580.0) % perim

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


def draw_flying_packets(frame_bgr: np.ndarray, packets: List[FlyingPacket], local_t: float, offset_x: int = 0) -> None:
    """Draw curved hand-inked Bezier connector arcs + animated color-coded flying packets!"""
    for pkt in packets:
        if local_t < pkt.delay:
            continue
        x0, y0 = pkt.p0[0] + offset_x, pkt.p0[1]
        x1, y1 = pkt.p1[0] + offset_x, pkt.p1[1]
        mx = (x0 + x1) * 0.5
        my = (y0 + y1) * 0.5 + pkt.arc_height

        # 1. Progressive ink draw-on of the curved arc itself (over 0.45s)
        draw_u = ease_out_cubic(min(1.0, (local_t - pkt.delay) / 0.45))
        n_pts = 36
        arc_pts = []
        for i in range(n_pts + 1):
            u = (i / n_pts) * draw_u
            bx = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1
            by = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1
            arc_pts.append((int(round(bx)), int(round(by))))

        col_bgr = (pkt.color_rgb[2], pkt.color_rgb[1], pkt.color_rgb[0])
        if pkt.dashed:
            for i in range(0, len(arc_pts) - 1, 2):
                cv2.line(frame_bgr, arc_pts[i], arc_pts[i + 1], col_bgr, 3, cv2.LINE_AA)
        else:
            cv2.polylines(frame_bgr, [np.asarray(arc_pts, dtype=np.int32)], False, col_bgr, 3, cv2.LINE_AA)

        # Arrowhead at destination once arc finishes drawing
        if draw_u >= 0.95 and len(arc_pts) >= 3:
            cv2.arrowedLine(frame_bgr, arc_pts[-3], arc_pts[-1], col_bgr, 4, cv2.LINE_AA, tipLength=0.55)

        # 2. Animated flying packet pill gliding along the Bezier curve!
        pt_t = (local_t - pkt.delay) % pkt.loop_period
        if pt_t <= pkt.travel_dur:
            u = ease_in_out_cubic(pt_t / pkt.travel_dur)
            px = int(round((1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1))
            py = int(round((1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1))

            # Crisp pill badge flying along the arc
            (tw, th), _ = cv2.getTextSize(pkt.label, cv2.FONT_HERSHEY_SIMPLEX, 0.62, 2)
            pw, ph = tw + 26, th + 18
            rx0, ry0 = max(6, px - pw // 2), max(6, py - ph // 2)
            rx1, ry1 = min(W - 6, rx0 + pw), min(H - 6, ry0 + ph)
            # Soft shadow + filled colored packet + ink outline
            cv2.rectangle(frame_bgr, (rx0 + 3, ry0 + 4), (rx1 + 3, ry1 + 4), (195, 200, 210), -1)
            cv2.rectangle(frame_bgr, (rx0, ry0), (rx1, ry1), col_bgr, -1)
            cv2.rectangle(frame_bgr, (rx0, ry0), (rx1, ry1), (48, 36, 30), 2, cv2.LINE_AA)
            cv2.putText(frame_bgr, pkt.label, (rx0 + 13, ry1 - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 2, cv2.LINE_AA)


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


def compute_focus_strength(slot: int, n_slots: int, local_t: float, step_sec: float) -> float:
    if n_slots <= 0 or slot < 0:
        return 0.0
    ft = max(0.0, local_t - 0.50)
    cycle_idx = int(ft // step_sec) % n_slots
    slot_t = ft % step_sec
    ramp = 0.30
    if slot == cycle_idx:
        return ease_out_cubic(min(1.0, slot_t / ramp))
    prev_idx = (cycle_idx - 1) % n_slots
    if slot == prev_idx and ft >= step_sec and slot_t < ramp:
        return 1.0 - ease_out_cubic(slot_t / ramp)
    return 0.0


def draw_animated_pointer(
    frame_bgr: np.ndarray,
    anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
    local_t: float,
    step_sec: float,
    exit_progress: float,
) -> None:
    if not anchors or exit_progress > 0.15 or local_t < 0.35:
        return
    slots = sorted(anchors.keys())
    n = len(slots)
    ft = max(0.0, local_t - 0.50)
    idx = int(ft // step_sec) % n
    slot_t = ft % step_sec
    cur_slot = slots[idx]
    prev_slot = slots[(idx - 1) % n]

    tx, ty, glow_rgb = anchors[cur_slot]
    if ft < step_sec and idx == 0:
        sx, sy = SAFE_X1 - 80, SAFE_Y1 - 60
        travel_dur = 0.54
    else:
        sx, sy, _ = anchors[prev_slot]
        travel_dur = 0.50

    u = min(1.0, slot_t / travel_dur)
    e = ease_in_out_cubic(u)
    arc = math.sin(e * math.pi) * (-40.0 if (idx % 2 == 0) else 34.0)
    px = int(round(sx + (tx - sx) * e))
    py = int(round(sy + (ty - sy) * e + arc))

    click_t = slot_t - travel_dur
    ptr_scale = 1.0
    if 0.0 <= click_t <= 0.24:
        ptr_scale = 1.0 - 0.17 * math.sin((click_t / 0.24) * math.pi)

    if 0.0 <= click_t <= 0.70:
        ru = click_t / 0.70
        rad1 = int(10 + 48 * ease_out_cubic(ru))
        rad2 = int(4 + 30 * ease_out_cubic(max(0.0, (click_t - 0.08) / 0.62)))
        alpha_r = max(0.0, 1.0 - ru)
        col_bgr = (glow_rgb[2], glow_rgb[1], glow_rgb[0])
        overlay = frame_bgr.copy()
        cv2.circle(overlay, (tx, ty), rad1, col_bgr, 3, cv2.LINE_AA)
        if rad2 > 6:
            cv2.circle(overlay, (tx, ty), rad2, (48, 36, 30), 2, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.75 * alpha_r, frame_bgr, 1.0 - 0.75 * alpha_r, 0.0, dst=frame_bgr)

    if u >= 1.0:
        px += int(round(math.sin(local_t * 2.4) * 3.0))
        py += int(round(math.cos(local_t * 2.0) * 3.0))

    op = min(1.0, (local_t - 0.35) / 0.25) * (1.0 - exit_progress * 4.0)
    blit_bgra(frame_bgr, POINTER_SPRITE, px - 8, py - 6, opacity=max(0.0, op), scale=ptr_scale)


def draw_uth_scene(
    frame_bgr: np.ndarray,
    scene: UTHScene,
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
    enter_pan_dx: int = 0,
) -> None:
    """Render an `under-the-hood` scene with camera pan, flying packets, rounded glow, active zoom & pointer!"""
    exit_dx = int(-exit_progress * 280.0 * scene.pan_dir) + enter_pan_dx
    exit_op = max(0.0, 1.0 - exit_progress * 1.15)
    if exit_op <= 0.01:
        return

    all_slots = sorted(
        {ly.focus_slot for ly in scene.layers if ly.focus_slot >= 0}
        | {ide.focus_slot for ide in scene.ides if ide.focus_slot >= 0}
    )
    slot_map = {orig: idx for idx, orig in enumerate(all_slots)}
    n_slots = len(all_slots)
    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]] = {}
    active_queue: List[Tuple[str, object, float]] = []

    for ly in scene.layers:
        if local_t < ly.delay:
            continue
        ms = slot_map.get(ly.focus_slot, -1)
        fs = compute_focus_strength(ms, n_slots, local_t, scene.focus_step_sec)
        if fs > 0.25 and exit_progress == 0.0:
            active_queue.append(("layer", ly, fs))
            continue
        _render_layer(frame_bgr, ly, ms, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    for ide in scene.ides:
        if local_t < ide.delay:
            continue
        ms = slot_map.get(ide.focus_slot, -1)
        fs = compute_focus_strength(ms, n_slots, local_t, scene.focus_step_sec)
        if fs > 0.25 and exit_progress == 0.0:
            active_queue.append(("ide", ide, fs))
            continue
        _render_ide(frame_bgr, ide, ms, n_slots, fs, local_t, global_t, exit_dx, exit_op, exit_progress, pointer_anchors)

    for kind, obj, fs in active_queue:
        if kind == "layer":
            _render_layer(frame_bgr, obj, slot_map[obj.focus_slot], n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)  # type: ignore[arg-type]
        else:
            _render_ide(frame_bgr, obj, slot_map[obj.focus_slot], n_slots, fs, local_t, global_t, exit_dx, exit_op, exit_progress, pointer_anchors)  # type: ignore[arg-type]

    # Flying color-coded data packets on top of cards!
    if scene.packets and exit_progress < 0.35:
        draw_flying_packets(frame_bgr, scene.packets, local_t, offset_x=exit_dx)

    # Animated vector pointer cursor on top of everything
    draw_animated_pointer(frame_bgr, pointer_anchors, local_t, scene.focus_step_sec, exit_progress)


def _render_layer(
    frame_bgr: np.ndarray,
    ly: MotionLayer,
    ms: int,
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
        sc_f = 0.85 + 0.15 * e
        dy = int(round((1.0 - min(1.0, u)) * 18))
        op *= min(1.0, u * 2.8)
    elif ly.anim == "typewriter":
        e = ease_out_cubic(u)
        steps = 26
        quant = min(1.0, math.floor(e * steps + 0.4) / steps) if u < 0.96 else 1.0
        clip_w = max(4, int(round(ly.img_bgra.shape[1] * quant)))
        op *= min(1.0, u * 4.0)
        if local_t - ly.delay < ly.dur + 0.80:
            draw_caret = (u < 0.98) or (int(global_t * 5.0) % 2 == 0)
    else:
        op *= ease_out_cubic(u)

    if ms >= 0 and n_slots > 1 and u >= 0.9:
        sc_f *= (0.988 + 0.054 * f_str)
        op *= (0.86 + 0.14 * f_str)
    elif ms >= 0 and n_slots == 1 and u >= 0.9:
        sc_f *= (1.0 + 0.030 * f_str)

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

    if ms >= 0:
        pad_s = int(round(ly.content_pad_br * sc_f))
        card_rect = (rect[0], rect[1], rect[2] - pad_s, rect[3] - pad_s)
        ax = int(card_rect[0] + (card_rect[2] - card_rect[0]) * ly.pointer_anchor[0])
        ay = int(card_rect[1] + (card_rect[3] - card_rect[1]) * ly.pointer_anchor[1])
        pointer_anchors[ms] = (ax, ay, ly.glow_rgb)
        if f_str > 0.05 and exit_dx == 0:
            draw_rounded_active_highlight(frame_bgr, card_rect, ly.glow_rgb, f_str, global_t, border_radius=int(round(ly.border_radius * sc_f)))


def _render_ide(
    frame_bgr: np.ndarray,
    ide: AnimatedIDE,
    ms: int,
    n_slots: int,
    f_str: float,
    local_t: float,
    global_t: float,
    exit_dx: int,
    exit_op: float,
    exit_progress: float,
    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
) -> None:
    u_box = min(1.0, (local_t - ide.delay) / 0.40)
    dy_box = int(round((1.0 - ease_out_cubic(u_box)) * 30))
    op_box = exit_op * min(1.0, u_box * 2.2)

    sc_f = 1.0
    if ms >= 0 and n_slots > 1 and u_box >= 0.9:
        sc_f = 0.988 + 0.044 * f_str
        op_box *= (0.86 + 0.14 * f_str)

    rect = blit_bgra(frame_bgr, ide.frame_bgra, ide.x + exit_dx, ide.y + dy_box, opacity=op_box, scale=sc_f)
    pad_s = int(round(8 * sc_f))
    card_rect = (rect[0], rect[1], rect[2] - pad_s, rect[3] - pad_s)
    rx0, ry0 = card_rect[0], card_rect[1]

    active_cursor: Optional[Tuple[int, int]] = None
    for li, (l_img, l_tag, end_x) in enumerate(zip(ide.line_imgs, ide.line_tags, ide.line_text_ends)):
        l_start = ide.delay + 0.15 + li * ide.line_stagger
        if local_t < l_start:
            break
        lu = min(1.0, (local_t - l_start) / ide.line_type_dur)
        le = ease_out_cubic(lu)
        ly_pos = int(round(ry0 + (ide.line_y_start + li * ide.line_h) * sc_f))
        lx_pos = int(round(rx0 + 4 * sc_f))
        clip_w = max(54, int(round((54 + (end_x - 54) * le) * sc_f))) if lu < 1.0 else None
        l_src = cv2.resize(l_img, (max(2, int(round(l_img.shape[1] * sc_f))), max(2, int(round(l_img.shape[0] * sc_f)))), interpolation=cv2.INTER_LINEAR) if abs(sc_f - 1.0) > 0.004 else l_img
        blit_bgra(frame_bgr, l_src, lx_pos, ly_pos, opacity=op_box, clip_right_px=clip_w)
        if lu < 1.0:
            active_cursor = (lx_pos + 2 + (clip_w or int(end_x * sc_f)), ly_pos + 3)

    if active_cursor is not None and exit_progress == 0.0:
        cx, cy = active_cursor
        ch = max(12, int(ide.line_h * sc_f) - 8)
        if 0 <= cx < W - 12 and 0 <= cy < H - ch:
            cv2.rectangle(frame_bgr, (cx, cy), (cx + 10, cy + ch), (248, 189, 56), -1)

    if ms >= 0:
        ax = int(card_rect[0] + (card_rect[2] - card_rect[0]) * ide.pointer_anchor[0])
        ay = int(card_rect[1] + (card_rect[3] - card_rect[1]) * ide.pointer_anchor[1])
        pointer_anchors[ms] = (ax, ay, ide.glow_rgb)
        if f_str > 0.05 and exit_dx == 0:
            draw_rounded_active_highlight(frame_bgr, card_rect, ide.glow_rgb, f_str, global_t, border_radius=int(round(ide.border_radius * sc_f)))
