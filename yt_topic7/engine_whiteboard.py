"""
YouTube Topic 7 — Authentic Dry-Erase Whiteboard Video Engine (100% Voice-Synced!)
Skill applied: https://github.com/Matteoikarieth96/whiteboard-video-skill
Features:
  - Luminous studio dry-erase whiteboard enamel (#FCFDFE) with subtle glossy studio sheen (~34fps cached!)
  - Organic hand-sketched dry-erase marker boxes (subtle hand-jittered double strokes + pastel highlighter wash)
  - LIVE ANIMATED DRY-ERASE MARKER PEN sprite (felt tip matches active marker color + writing micro-wiggle!)
  - Progressive stroke-by-stroke hand-drawn Whiteboard Connector Arrows (`SketchArrow`) synced to voice cues!
  - 100% Voice-Synced Active Focus (`focus_timeline` from timings.json):
      Active rounded marker glow, scale-up zoom, sketched checkmarks, arrows, and marker pen stay
      strictly locked on Item 1 until the exact millisecond `khunneary_female` starts Item 2!
  - Strict invisible Safe Area X=[160..1760], Y=[96..984] — NO top bar, NO bottom text!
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

# Expo Dry-Erase Marker Ink Palette (RGB)
BOARD_WHITE = (252, 253, 254)      # #FCFDFE glossy dry-erase enamel
MARKER_BLACK = (24, 24, 27)        # #18181B black dry-erase marker
MARKER_GRAY = (100, 116, 139)      # #64748B pencil / subtle caption
MARKER_BLUE = (29, 78, 216)        # #1D4ED8 blue Expo marker
MARKER_BLUE_HL = (239, 246, 255)   # pastel blue highlighter wash
MARKER_RED = (220, 38, 38)         # #DC2626 red correction marker
MARKER_RED_HL = (254, 242, 242)
MARKER_GREEN = (21, 128, 61)       # #15803D green verified marker
MARKER_GREEN_HL = (240, 253, 244)
MARKER_ORANGE = (234, 88, 12)      # #EA580C orange highlight marker
MARKER_ORANGE_HL = (255, 247, 237)
MARKER_PURPLE = (124, 58, 237)     # #7C3AED purple architecture marker
MARKER_PURPLE_HL = (245, 243, 255)
MARKER_YELLOW_HL = (254, 249, 195) # warm yellow highlighter
CARD_WHITE = (255, 255, 255)

_LOGO_CACHE: Dict[Tuple[str, int], np.ndarray] = {}
_PEN_CACHE: Dict[Tuple[int, int, int], np.ndarray] = {}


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
    hex_color: str = "18181B",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"wb|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    em = render_khmer_png(emoji, font_size=size, max_width=size * 3, hex_color="18181B", align="center", shadow=0)
    im.alpha_composite(em, (int(x - em.width // 2), int(y - em.height // 2)))


# ───────────────────────── HAND-SKETCHED DRY-ERASE MARKER ART ─────────────────────────
def _jitter_rounded_pts(x0: float, y0: float, x1: float, y1: float, r: float, seed: int, amp: float = 1.8) -> List[Tuple[float, float]]:
    rng = np.random.default_rng(seed)
    pts: List[Tuple[float, float]] = []
    # Top, Right, Bottom, Left with subtle organic hand-drawn wobble
    corners = [
        (x1 - r, y0 + r, -math.pi / 2.0, 0.0),
        (x1 - r, y1 - r, 0.0, math.pi / 2.0),
        (x0 + r, y1 - r, math.pi / 2.0, math.pi),
        (x0 + r, y0 + r, math.pi, 1.5 * math.pi),
    ]
    for ci, (cx, cy, a0, a1) in enumerate(corners):
        for k in range(7):
            ang = a0 + (a1 - a0) * (k / 6.0)
            jx = float(rng.uniform(-amp, amp))
            jy = float(rng.uniform(-amp, amp))
            pts.append((cx + r * math.cos(ang) + jx, cy + r * math.sin(ang) + jy))
        # Mid-edge hand-drawn control point
        nx, ny, na0, _ = corners[(ci + 1) % 4]
        p_end_x = nx + r * math.cos(na0)
        p_end_y = ny + r * math.sin(na0)
        p_start_x, p_start_y = pts[-1]
        for f in (0.33, 0.67):
            pts.append((
                p_start_x + (p_end_x - p_start_x) * f + float(rng.uniform(-amp, amp)),
                p_start_y + (p_end_y - p_start_y) * f + float(rng.uniform(-amp, amp)),
            ))
    return pts


def draw_sketch_card(
    w: int,
    h: int,
    marker_col: Tuple[int, int, int] = MARKER_BLUE,
    fill: Tuple[int, int, int] = CARD_WHITE,
    radius: int = 22,
    seed: int = 42,
    shadow_offset: int = 6,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Create an organic hand-sketched whiteboard card with double-pass dry-erase marker strokes!"""
    im = Image.new("RGBA", (w + shadow_offset, h + shadow_offset), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Very soft dry-erase depth whisper
    d.rounded_rectangle(
        (shadow_offset, shadow_offset, w + shadow_offset - 1, h + shadow_offset - 1),
        radius=radius,
        fill=(24, 24, 27, 22),
    )
    # Pastel dry-erase highlighter interior fill
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=radius, fill=fill + (255,))
    # Double-pass organic hand-drawn dry-erase marker border!
    p1 = _jitter_rounded_pts(3, 3, w - 4, h - 4, radius, seed=seed, amp=1.6)
    p2 = _jitter_rounded_pts(3, 3, w - 4, h - 4, radius, seed=seed + 17, amp=2.2)
    d.line(p1 + [p1[0]], fill=marker_col + (255,), width=4, joint="curve")
    d.line(p2 + [p2[0]], fill=marker_col + (120,), width=2, joint="curve")
    return im, d


def make_sketch_phone(
    pw: int,
    ph: int,
    accent: Tuple[int, int, int] = MARKER_BLUE,
    status_label: str = "LuyKnhom",
) -> Tuple[Image.Image, ImageDraw.ImageDraw, Tuple[int, int, int, int]]:
    im, d = draw_sketch_card(pw, ph, marker_col=MARKER_BLACK, fill=CARD_WHITE, radius=36, seed=pw + ph, shadow_offset=7)
    d.rounded_rectangle((10, 10, pw - 11, 56), radius=28, fill=accent + (255,))
    d.rectangle((10, 34, pw - 11, 56), fill=accent + (255,))
    nx = pw // 2
    d.rounded_rectangle((nx - 38, 17, nx + 38, 33), radius=8, fill=MARKER_BLACK + (255,))
    f_st = load_font(15, bold=True)
    d.text((24, 19), "9:41", font=f_st, fill=(255, 255, 255, 255))
    d.text((pw - 104, 19), status_label[:11], font=f_st, fill=(255, 255, 255, 255))
    return im, d, (16, 64, pw - 16, ph - 16)


def get_marker_pen_bgra(ink_rgb: Tuple[int, int, int]) -> np.ndarray:
    """Crisp angled Expo-style Dry-Erase Whiteboard Marker Pen whose tip sits at (6, 6)!"""
    if ink_rgb in _PEN_CACHE:
        return _PEN_CACHE[ink_rgb]
    # Draw angled marker pointing up-left so felt tip is cleanly near (6, 6)
    im = Image.new("RGBA", (116, 116), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Subtle drop shadow
    sh = [(10, 14), (24, 16), (104, 96), (92, 108), (12, 28)]
    d.polygon(sh, fill=(24, 24, 27, 45))
    # Colored felt nib tip at (6, 6)
    tip = [(6, 6), (22, 11), (11, 22)]
    d.polygon(tip, fill=ink_rgb + (255,), outline=MARKER_BLACK + (255,))
    # Tapered collar
    collar = [(11, 22), (22, 11), (34, 19), (19, 34)]
    d.polygon(collar, fill=(235, 238, 244, 255), outline=MARKER_BLACK + (255,))
    # White marker barrel with colored stripe
    barrel = [(19, 34), (34, 19), (94, 79), (79, 94)]
    d.polygon(barrel, fill=(255, 255, 255, 255), outline=MARKER_BLACK + (255,))
    d.line(barrel + [barrel[0]], fill=MARKER_BLACK + (255,), width=3)
    # Colored grip band near top of barrel
    band = [(34, 49), (49, 34), (62, 47), (47, 62)]
    d.polygon(band, fill=ink_rgb + (255,), outline=MARKER_BLACK + (255,))
    # Colored end cap
    cap = [(79, 94), (94, 79), (108, 93), (93, 108)]
    d.polygon(cap, fill=ink_rgb + (255,), outline=MARKER_BLACK + (255,))
    d.line(cap + [cap[0]], fill=MARKER_BLACK + (255,), width=3)
    arr = pil_to_bgra(im)
    _PEN_CACHE[ink_rgb] = arr
    return arr


# ───────────────────────── DATA STRUCTURES ─────────────────────────
@dataclass
class SketchArrow:
    """Hand-drawn whiteboard arrow connecting two elements, drawing progressively on voice cue!"""
    p0: Tuple[int, int]
    p1: Tuple[int, int]
    arc_height: int
    label: str
    color_rgb: Tuple[int, int, int]
    trigger_slot: int = 0   # Draws progressively the exact moment `trigger_slot` activates!


@dataclass
class MotionLayer:
    img_bgra: np.ndarray
    x: int
    y: int
    delay: float = 0.0
    dur: float = 0.44
    anim: str = "sketch_reveal"  # sketch_reveal | slide_up | slide_left | slide_right | pop_spring | typewriter
    slide_dist: int = 36
    float_amp: float = 0.0
    float_speed: float = 1.6
    float_phase: float = 0.0
    focus_slot: int = -1
    glow_rgb: Tuple[int, int, int] = MARKER_BLUE
    pointer_anchor: Tuple[float, float] = (0.82, 0.56)
    caret_color_bgr: Tuple[int, int, int] = (216, 78, 29)
    border_radius: int = 22
    content_pad_br: int = 6
    rotate_speed: float = 0.0
    wobble_deg: float = 0.0
    inner_logo: Optional[Tuple[str, int, int, int, str]] = None
    reveal_on_focus: bool = False


@dataclass
class WhiteboardScene:
    accent_rgb: Tuple[int, int, int]
    layers: List[MotionLayer] = field(default_factory=list)
    arrows: List[SketchArrow] = field(default_factory=list)
    pan_dir: int = 1


# ───────────────────────── REUSABLE WHITEBOARD BUILDERS ─────────────────────────
def make_wb_header(
    badge_text: str,
    marker_col: Tuple[int, int, int],
    khmer_title: str,
    en_subtitle: str = "",
) -> List[MotionLayer]:
    out: List[MotionLayer] = []
    b_im = render_khmer_png(badge_text, 20, 960, f"{marker_col[0]:02X}{marker_col[1]:02X}{marker_col[2]:02X}", "left", 0, "Battambang-Bold")
    bb = b_im.getbbox()
    if bb:
        b_im = b_im.crop(bb)
    bw, bh = b_im.width + 38, 42
    pill, _ = draw_sketch_card(bw, bh, marker_col=marker_col, fill=CARD_WHITE, radius=14, seed=len(badge_text) + 7, shadow_offset=4)
    pill.alpha_composite(b_im, (19, (bh - b_im.height) // 2))
    out.append(MotionLayer(pil_to_bgra(pill), SAFE_X0, SAFE_Y0, delay=0.0, dur=0.34, anim="sketch_reveal", content_pad_br=4))

    km = render_khmer_png(khmer_title, font_size=42, max_width=SAFE_W - 10, hex_color="18181B", align="left", shadow=0, font_name="Battambang-Bold")
    # Hand-drawn marker underline snugly beneath the Khmer headline!
    hl_im = Image.new("RGBA", (min(SAFE_W, km.width + 10), km.height + 10), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl_im)
    ul_y = int(km.height * 0.72)
    hd.line([(16, ul_y), (min(SAFE_W - 12, km.width - 10), ul_y - 2)], fill=marker_col + (180,), width=6)
    hd.line([(20, ul_y + 4), (min(SAFE_W - 16, km.width - 20), ul_y + 2)], fill=marker_col + (95,), width=3)
    hl_im.alpha_composite(km, (0, 0))
    out.append(
        MotionLayer(
            pil_to_bgra(hl_im), SAFE_X0 - 16, SAFE_Y0 + 44,
            delay=0.08, dur=0.76, anim="typewriter",
            caret_color_bgr=(marker_col[2], marker_col[1], marker_col[0]), content_pad_br=0,
        )
    )

    if en_subtitle:
        fs = load_font(22, bold=False)
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        sw = min(SAFE_W, int(tmp.textlength(en_subtitle, font=fs)) + 24)
        sub_im = Image.new("RGBA", (sw, 36), (0, 0, 0, 0))
        ImageDraw.Draw(sub_im).text((2, 4), en_subtitle, font=fs, fill=MARKER_GRAY + (255,))
        out.append(
            MotionLayer(
                pil_to_bgra(sub_im), SAFE_X0, SAFE_Y0 + 148,
                delay=0.28, dur=0.60, anim="typewriter",
                caret_color_bgr=(marker_col[2], marker_col[1], marker_col[0]), content_pad_br=0,
            )
        )
    return out


def make_floating_logo(name: str, x: int, y: int, size: int = 60, delay: float = 0.20, spin: bool = False, phase: float = 0.0) -> MotionLayer:
    return MotionLayer(
        img_bgra=load_logo_bgra(name, size),
        x=x, y=y, delay=delay, dur=0.42, anim="pop_spring",
        float_amp=4.5, float_speed=2.0, float_phase=phase,
        rotate_speed=44.0 if spin else 0.0,
        wobble_deg=0.0 if spin else 6.5,
        content_pad_br=0,
    )


# ───────────────────────── FAST 34FPS STUDIO WHITEBOARD BACKDROP ─────────────────────────
class WhiteboardBackdrop:
    """Luminous glossy dry-erase studio whiteboard (#FCFDFE) with subtle overhead light sheen & faint alignment dots."""
    def __init__(self) -> None:
        self.base_bgr = np.full((H, W, 3), (254, 253, 252), dtype=np.uint8)
        yy = np.linspace(-1.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
        # Soft glossy whiteboard corner shading (very light, bright studio feel)
        vig = np.clip(1.0 - 0.032 * (xx * xx + yy * yy), 0.94, 1.0)
        self.base_bgr = (self.base_bgr.astype(np.float32) * vig[:, :, None]).astype(np.uint8)
        self.qh, self.qw = H // 4, W // 4
        self.qy = np.linspace(0.0, 1.0, self.qh, dtype=np.float32)[:, None]
        self.qx = np.linspace(0.0, 1.0, self.qw, dtype=np.float32)[None, :]
        self._cache: Dict[Tuple[int, int, int], np.ndarray] = {}

    def _get_base(self, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        if accent_rgb not in self._cache:
            # Ultra-subtle pastel studio light reflection matching active marker color
            g1 = np.exp(-(((self.qx - 0.88) * 1.4) ** 2 + (self.qy - 0.14) ** 2) * 5.0) * 0.045
            g1_f = cv2.resize(g1, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
            acc_bgr = np.array([accent_rgb[2], accent_rgb[1], accent_rgb[0]], dtype=np.float32)
            out = np.clip(self.base_bgr.astype(np.float32) * (1.0 - g1_f) + acc_bgr * g1_f, 0, 255).astype(np.uint8)
            self._cache[accent_rgb] = out
        return self._cache[accent_rgb]

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int], cam_x: float = 0.0) -> np.ndarray:
        frame = self._get_base(accent_rgb).copy()
        # Ultra-faint whiteboard calibration dot grid drifting smoothly on board pans
        step = 48
        ox = int((-cam_x - t * 6.0)) % step
        oy = int((-t * 3.0)) % step
        frame[oy::step, ox::step] = (224, 228, 234)
        return frame


# ───────────────────────── SKETCH ARROWS, ROUNDED ACTIVE GLOW & MARKER PEN ─────────────────────────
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
    if strength <= 0.04:
        return
    x0, y0, x1, y1 = rect
    x0, y0 = max(6, x0), max(6, y0)
    x1, y1 = min(W - 6, x1), min(H - 6, y1)
    if x1 - x0 < 30 or y1 - y0 < 30:
        return

    b, g, r_c = glow_rgb[2], glow_rgb[1], glow_rgb[0]
    pulse = 0.78 + 0.22 * math.sin(t * 5.0)
    a = min(1.0, strength * pulse)
    rad = float(max(4, border_radius))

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

    full_poly = rounded_rect_polyline(float(x0), float(y0), float(x1), float(y1), rad, arc_steps=12)
    cv2.polylines(frame_bgr, [full_poly.astype(np.int32)], isClosed=True, color=(b, g, r_c), thickness=4, lineType=cv2.LINE_AA)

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


def draw_sketch_arrows(
    frame_bgr: np.ndarray,
    arrows: List[SketchArrow],
    first_active: Dict[int, float],
    local_t: float,
    offset_x: int = 0,
) -> None:
    """Draw progressive hand-sketched dry-erase whiteboard arrows right when their voice cue activates!"""
    for ar in arrows:
        t0 = first_active.get(ar.trigger_slot, 0.35)
        if local_t < t0:
            continue
        draw_u = ease_out_cubic(min(1.0, (local_t - t0) / 0.55))
        x0, y0 = ar.p0[0] + offset_x, ar.p0[1]
        x1, y1 = ar.p1[0] + offset_x, ar.p1[1]
        mx = (x0 + x1) * 0.5
        my = (y0 + y1) * 0.5 + ar.arc_height

        n_pts = 32
        pts = []
        for i in range(n_pts + 1):
            u = (i / n_pts) * draw_u
            bx = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1
            by = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1
            pts.append((int(round(bx)), int(round(by))))

        col_bgr = (ar.color_rgb[2], ar.color_rgb[1], ar.color_rgb[0])
        if len(pts) >= 2:
            cv2.polylines(frame_bgr, [np.asarray(pts, dtype=np.int32)], False, col_bgr, 4, cv2.LINE_AA)
        if draw_u >= 0.92 and len(pts) >= 3:
            cv2.arrowedLine(frame_bgr, pts[-3], pts[-1], col_bgr, 4, cv2.LINE_AA, tipLength=0.58)
        if ar.label and draw_u >= 0.50:
            lx = int(round((0.25 * x0 + 0.5 * mx + 0.25 * x1)))
            ly = int(round((0.25 * y0 + 0.5 * my + 0.25 * y1))) - 12
            (tw, th), _ = cv2.getTextSize(ar.label, cv2.FONT_HERSHEY_SIMPLEX, 0.58, 2)
            rx0, ry0 = max(6, lx - tw // 2 - 10), max(6, ly - th - 8)
            rx1, ry1 = min(W - 6, rx0 + tw + 20), min(H - 6, ry0 + th + 16)
            cv2.rectangle(frame_bgr, (rx0, ry0), (rx1, ry1), (255, 255, 255), -1)
            cv2.rectangle(frame_bgr, (rx0, ry0), (rx1, ry1), col_bgr, 2, cv2.LINE_AA)
            cv2.putText(frame_bgr, ar.label, (rx0 + 10, ry1 - 7), cv2.FONT_HERSHEY_SIMPLEX, 0.58, col_bgr, 2, cv2.LINE_AA)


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


def eval_voice_cue_state(focus_timeline: List[Dict], local_t: float) -> Tuple[int, int, float, Dict[int, float]]:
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


def compute_voice_focus_strength(slot: int, cur_slot: int, prev_slot: int, slot_elapsed: float) -> float:
    if slot < 0:
        return 0.0
    ramp = 0.28
    if slot == cur_slot:
        return ease_out_cubic(min(1.0, slot_elapsed / ramp))
    if slot == prev_slot and prev_slot != cur_slot and slot_elapsed < ramp:
        return 1.0 - ease_out_cubic(slot_elapsed / ramp)
    return 0.0


def draw_marker_pen_pointer(
    frame_bgr: np.ndarray,
    anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
    cur_slot: int,
    prev_slot: int,
    slot_elapsed: float,
    local_t: float,
    exit_progress: float,
) -> None:
    """Animated Dry-Erase Marker Pen locked 1:1 to voice cues, with natural hand-sketching micro-wiggle!"""
    if not anchors or cur_slot not in anchors or exit_progress > 0.15 or local_t < 0.20:
        return
    tx, ty, glow_rgb = anchors[cur_slot]
    if prev_slot >= 0 and prev_slot in anchors and prev_slot != cur_slot:
        sx, sy, _ = anchors[prev_slot]
        travel_dur = 0.44
    else:
        sx, sy = SAFE_X1 - 80, SAFE_Y1 - 60
        travel_dur = 0.46

    u = min(1.0, slot_elapsed / travel_dur)
    e = ease_in_out_cubic(u)
    arc = math.sin(e * math.pi) * (-36.0 if (cur_slot % 2 == 0) else 30.0)
    px = int(round(sx + (tx - sx) * e))
    py = int(round(sy + (ty - sy) * e + arc))

    write_t = slot_elapsed - travel_dur
    # Quick dry-erase marker circle/tap highlight ripple right as marker arrives!
    if 0.0 <= write_t <= 0.65:
        ru = write_t / 0.65
        rad = int(10 + 44 * ease_out_cubic(ru))
        alpha_r = max(0.0, 1.0 - ru)
        col_bgr = (glow_rgb[2], glow_rgb[1], glow_rgb[0])
        overlay = frame_bgr.copy()
        cv2.circle(overlay, (tx, ty), rad, col_bgr, 3, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.72 * alpha_r, frame_bgr, 1.0 - 0.72 * alpha_r, 0.0, dst=frame_bgr)
        # Subtle sketch-writing wiggle for first 0.55s after arriving!
        px += int(round(math.sin(write_t * 28.0) * 5.0 * (1.0 - ru)))
        py += int(round(math.cos(write_t * 22.0) * 3.0 * (1.0 - ru)))
    elif u >= 1.0:
        px += int(round(math.sin(local_t * 2.2) * 2.5))
        py += int(round(math.cos(local_t * 1.8) * 2.5))

    pen = get_marker_pen_bgra(glow_rgb)
    op = min(1.0, (local_t - 0.20) / 0.20) * (1.0 - exit_progress * 4.0)
    blit_bgra(frame_bgr, pen, px - 6, py - 6, opacity=max(0.0, op), scale=1.0)


def draw_wb_scene(
    frame_bgr: np.ndarray,
    scene: WhiteboardScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
    enter_pan_dx: int = 0,
) -> None:
    exit_dx = int(-exit_progress * 260.0 * scene.pan_dir) + enter_pan_dx
    exit_op = max(0.0, 1.0 - exit_progress * 1.15)
    if exit_op <= 0.01:
        return

    cur_slot, prev_slot, slot_elapsed, first_active = eval_voice_cue_state(focus_timeline, local_t)
    distinct_slots = {ly.focus_slot for ly in scene.layers if ly.focus_slot >= 0 and not ly.reveal_on_focus}
    n_slots = len(distinct_slots)

    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]] = {}
    active_queue: List[Tuple[MotionLayer, float, float]] = []
    overlay_queue: List[Tuple[MotionLayer, float, float]] = []

    for ly in scene.layers:
        eff_delay = first_active.get(ly.focus_slot, ly.delay) if (ly.reveal_on_focus and ly.focus_slot >= 0) else ly.delay
        if local_t < eff_delay:
            continue
        fs = compute_voice_focus_strength(ly.focus_slot, cur_slot, prev_slot, slot_elapsed)
        if ly.reveal_on_focus or ly.rotate_speed != 0.0 or ly.wobble_deg != 0.0:
            overlay_queue.append((ly, eff_delay, fs))
            continue
        if fs > 0.25 and exit_progress == 0.0:
            active_queue.append((ly, eff_delay, fs))
            continue
        _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    for ly, eff_delay, fs in active_queue:
        _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    if scene.arrows and exit_progress < 0.35:
        draw_sketch_arrows(frame_bgr, scene.arrows, first_active, local_t, offset_x=exit_dx)

    for ly, eff_delay, fs in overlay_queue:
        _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    draw_marker_pen_pointer(frame_bgr, pointer_anchors, cur_slot, prev_slot, slot_elapsed, local_t, exit_progress)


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

    if ly.anim == "sketch_reveal":
        e = ease_out_cubic(u)
        clip_w = max(8, int(round(ly.img_bgra.shape[1] * e))) if u < 0.99 else None
        op *= min(1.0, u * 3.5)
    elif ly.anim == "slide_up":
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
        if local_t - eff_delay < ly.dur + 0.65:
            draw_caret = (u < 0.98) or (int(global_t * 5.0) % 2 == 0)
    else:
        op *= ease_out_cubic(u)

    if ly.focus_slot >= 0 and not ly.reveal_on_focus and n_slots > 1 and u >= 0.85:
        sc_f *= (0.988 + 0.052 * f_str)
        op *= (0.84 + 0.16 * f_str)
    elif ly.focus_slot >= 0 and not ly.reveal_on_focus and n_slots == 1 and u >= 0.85:
        sc_f *= (1.0 + 0.030 * f_str)

    if ly.float_amp > 0.0 and u >= 0.85:
        settle = min(1.0, (u - 0.85) / 0.15)
        dy += int(round(math.sin(global_t * ly.float_speed + ly.float_phase) * ly.float_amp * settle))

    src_img = ly.img_bgra
    if ly.rotate_speed != 0.0:
        src_img = rotate_bgra(src_img, -(global_t * ly.rotate_speed))
    elif ly.wobble_deg != 0.0:
        src_img = rotate_bgra(src_img, math.sin(global_t * 2.5 + ly.float_phase) * ly.wobble_deg)

    rect = blit_bgra(frame_bgr, src_img, ly.x + dx + exit_dx, ly.y + dy, opacity=op, clip_right_px=clip_w, scale=sc_f)

    if ly.inner_logo is not None:
        lname, lsize, rcx, rcy, lmode = ly.inner_logo
        logo = load_logo_bgra(lname, lsize)
        if lmode == "spin":
            logo = rotate_bgra(logo, -(global_t * (54.0 + 36.0 * f_str)))
        else:
            logo = rotate_bgra(logo, math.sin(global_t * 2.6 + ly.float_phase) * (6.0 + 3.5 * f_str))
        rx0_l, ry0_l, _, _ = rect
        lcx = int(round(rx0_l + rcx * sc_f))
        lcy = int(round(ry0_l + rcy * sc_f))
        blit_bgra(frame_bgr, logo, lcx - lsize // 2, lcy - lsize // 2, opacity=op, scale=sc_f * (1.0 + 0.07 * f_str))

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
