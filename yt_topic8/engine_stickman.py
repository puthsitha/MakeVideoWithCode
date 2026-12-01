"""
YouTube Topic 8 — Stickman Explainer Animation Engine (100% Voice-Synced!)
Skill applied: https://github.com/azeemgujjar/stickman-animation-video-generator-prompt
Features:
  - BRAND-NEW Warm Sunlit Kraft / Sketchbook Studio Background (#F6EFE0 -> #E5D4B3 floor stage)
    with notebook dot-grid, organic paper grain, studio floor horizon line & soft spotlight (~35fps cached!)
  - Consistent Articulated Animated Stickman Actor System (`StickmanActor`):
      Uniform charcoal ink strokes, expressive head/eyes/brows/mouth, articulated limbs,
      idle breathing, live talking mouth, props (laptop, magnifying glass, REJECT/PASS rubber stamp,
      reviewer glasses), floating emotion icons (sweat drops, ?, !, sparkles), and 100% voice-synced
      pose transitions & pointing locked to `focus_slot`!
  - Hand-Inked Kraft Sketch Cards (`draw_kraft_card`) with exact rounded-corner active glow + breathing zoom
  - Progressive Animated Ink Connector Arrows (`InkArrow`) synced to voice cues
  - Strict invisible Safe Area X=[160..1760], Y=[96..984] — NO top bar, NO bottom visualizer, NO burned subs!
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

# Warm Sunlit Kraft Sketchbook + Expressive Ink Palette (RGB)
PAPER_TOP = (248, 241, 226)       # #F8F1E2 sunlit cream parchment
PAPER_MID = (238, 226, 202)       # #EEE2CA warm kraft midtone
PAPER_FLOOR = (224, 206, 174)     # #E0CEAE grounded studio floor
INK_BLACK = (28, 25, 23)          # #1C1917 rich charcoal ink
INK_MUTED = (92, 83, 74)          # #5C534A warm sepia-gray caption
CARD_CREAM = (255, 253, 248)      # #FFFDF8 warm paper card face

INK_RED = (214, 40, 40)           # #D62828 bold stamp crimson
INK_RED_FILL = (254, 241, 240)
INK_GREEN = (15, 138, 75)         # #0F8A4B approved emerald
INK_GREEN_FILL = (238, 252, 244)
INK_BLUE = (29, 88, 204)          # #1D58CC cobalt blueprint ink
INK_BLUE_FILL = (240, 246, 255)
INK_AMBER = (217, 119, 6)         # #D97706 warm warning amber
INK_AMBER_FILL = (255, 249, 235)
INK_PURPLE = (114, 52, 209)       # #7234D1 studio violet ink
INK_PURPLE_FILL = (246, 242, 255)
INK_TEAL = (13, 138, 138)         # #0D8A8A deep teal ink
INK_TEAL_FILL = (236, 252, 251)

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
    hex_color: str = "1C1917",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"sm|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    em = render_khmer_png(emoji, font_size=size, max_width=size * 3, hex_color="1C1917", align="center", shadow=0)
    im.alpha_composite(em, (int(x - em.width // 2), int(y - em.height // 2)))


# ───────────────────────── HAND-INKED KRAFT SKETCH CARDS ─────────────────────────
def draw_kraft_card(
    w: int,
    h: int,
    ink_col: Tuple[int, int, int] = INK_BLACK,
    fill: Tuple[int, int, int] = CARD_CREAM,
    radius: int = 22,
    shadow_offset: int = 8,
    accent_bar_h: int = 0,
    accent_col: Optional[Tuple[int, int, int]] = None,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Crisp editorial-comic Kraft sketchbook card with solid offset ink drop shadow!"""
    im = Image.new("RGBA", (w + shadow_offset, h + shadow_offset), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Warm charcoal offset ink shadow (classic stickman comic notebook depth!)
    d.rounded_rectangle(
        (shadow_offset, shadow_offset, w + shadow_offset - 1, h + shadow_offset - 1),
        radius=radius,
        fill=(68, 54, 40, 56),
    )
    # Warm cream/tinted card body
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=radius, fill=fill + (255,))
    # Optional top color header bar
    if accent_bar_h > 0:
        ac = accent_col or ink_col
        d.rounded_rectangle((2, 2, w - 3, accent_bar_h + 14), radius=radius, fill=ac + (255,))
        d.rectangle((2, accent_bar_h, w - 3, accent_bar_h + 14), fill=fill + (255,))
        d.line((4, accent_bar_h, w - 5, accent_bar_h), fill=INK_BLACK + (255,), width=3)
    # Bold crisp hand-inked border
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=radius, outline=ink_col + (255,), width=4)
    return im, d


def draw_ink_pill(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg_col: Tuple[int, int, int],
    fg_col: Tuple[int, int, int] = (255, 255, 255),
    font_size: int = 18,
    height: int = 36,
) -> int:
    f = load_font(font_size, bold=True)
    bb = d.textbbox((0, 0), text, font=f)
    tw = bb[2] - bb[0]
    pw = tw + 30
    d.rounded_rectangle((x, y, x + pw, y + height), radius=height // 2, fill=bg_col + (255,), outline=INK_BLACK + (255,), width=2)
    d.text((x + 15, y + (height - (bb[3] - bb[1])) // 2 - 2), text, font=f, fill=fg_col + (255,))
    return pw


def draw_rubber_stamp(
    text: str,
    color: Tuple[int, int, int] = INK_RED,
    width: int = 270,
    height: int = 78,
    angle_deg: float = -12.0,
) -> Image.Image:
    """Create a tilted ink rubber stamp ('REJECTED!', 'APPROVED!', '2.1 BLOCKED') for stickman scenes."""
    im = Image.new("RGBA", (width + 20, height + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, width + 10, height + 10), radius=14, fill=color + (28,), outline=color + (245,), width=6)
    d.rounded_rectangle((18, 18, width + 2, height + 2), radius=9, outline=color + (210,), width=2)
    f = load_font(34, bold=True)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text((10 + (width - tw) // 2, 10 + (height - th) // 2 - 3), text, font=f, fill=color + (250,))
    return im.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)


# ───────────────────────── WARM SUNLIT KRAFT STUDIO BACKDROP (CACHED ~35FPS!) ─────────────────────────
class StickmanBackdrop:
    """Warm sunlit Kraft sketchbook studio stage with dot-grid, organic grain & grounded studio floor."""

    FLOOR_Y = 892

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]

        # Smooth warm parchment studio wall gradient above FLOOR_Y
        wall_t = np.clip(yy / (self.FLOOR_Y / H), 0.0, 1.0)
        bg_rgb = np.zeros((H, W, 3), dtype=np.float32)
        for c in range(3):
            bg_rgb[:, :, c] = PAPER_TOP[c] * (1.0 - wall_t) + PAPER_MID[c] * wall_t

        # Warm sunlit radial studio glow near top-center
        rad = np.sqrt(((xx - 0.50) * 1.15) ** 2 + ((yy - 0.28) * 1.35) ** 2)
        sun = np.clip(1.0 - rad, 0.0, 1.0) ** 2
        bg_rgb += sun[:, :, None] * np.array([10.0, 9.0, 7.0], dtype=np.float32)

        # Warm grounded Kraft studio floor below FLOOR_Y
        floor_mask = (np.arange(H) >= self.FLOOR_Y)
        floor_t = np.clip((np.arange(H)[floor_mask] - self.FLOOR_Y) / max(1, H - self.FLOOR_Y), 0.0, 1.0)[:, None]
        for c in range(3):
            bg_rgb[floor_mask, :, c] = PAPER_FLOOR[c] * (1.0 - 0.22 * floor_t) + (PAPER_FLOOR[c] - 22) * (0.22 * floor_t)

        # Subtle organic kraft paper fiber texture (seeded, deterministic)
        rng = np.random.default_rng(808)
        grain = rng.normal(0.0, 2.3, size=(H, W, 1)).astype(np.float32)
        bg_rgb += grain

        # Soft warm studio edge vignette
        vig = np.clip(((xx - 0.5) * 1.85) ** 2 + ((yy - 0.48) * 1.75) ** 2, 0.0, 1.2)
        bg_rgb -= vig[:, :, None] * np.array([18.0, 16.0, 13.0], dtype=np.float32)

        base = np.clip(bg_rgb, 0, 255).astype(np.uint8)
        base_bgr = cv2.cvtColor(base, cv2.COLOR_RGB2BGR)

        # Subtle engineering notebook dot-grid on studio wall (above FLOOR_Y)
        dot_col = (186, 198, 210)  # subtle warm sepia-tan dot in BGR
        for gy in range(44, self.FLOOR_Y - 12, 44):
            for gx in range(44, W, 44):
                cv2.circle(base_bgr, (gx, gy), 1, dot_col, -1)

        # Crisp hand-inked charcoal studio floor horizon line + soft shadow band
        cv2.rectangle(base_bgr, (0, self.FLOOR_Y), (W, self.FLOOR_Y + 6), (168, 184, 200), -1)
        cv2.line(base_bgr, (0, self.FLOOR_Y), (W, self.FLOOR_Y), (42, 46, 52), 3, cv2.LINE_AA)

        self._base_bgr = base_bgr
        self._tint_cache: Dict[Tuple[int, int, int], np.ndarray] = {}

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        if accent_rgb not in self._tint_cache:
            f = self._base_bgr.copy()
            # Subtle warm accent spotlight wash in upper-right corner
            overlay = f.copy()
            accent_bgr = (accent_rgb[2], accent_rgb[1], accent_rgb[0])
            cv2.circle(overlay, (1620, 190), 420, accent_bgr, -1)
            cv2.addWeighted(overlay, 0.055, f, 0.945, 0, f)
            self._tint_cache[accent_rgb] = f
        return self._tint_cache[accent_rgb].copy()


# ───────────────────────── EXPRESSIVE ARTICULATED STICKMAN ACTOR SYSTEM ─────────────────────────
@dataclass
class StickmanActor:
    """
    Consistent animated Stickman Explainer character grounded on the studio floor.
    Automatically switches emotional pose, pointing target & mini speech label per active `focus_slot`!
    """
    x: int
    floor_y: int = 892
    scale: float = 1.0
    facing: int = 1  # +1 facing right, -1 facing left
    default_pose: str = "pointing"
    slot_poses: Dict[int, str] = field(default_factory=dict)
    slot_targets: Dict[int, Tuple[int, int]] = field(default_factory=dict)
    slot_badges: Dict[int, Tuple[str, Tuple[int, int, int]]] = field(default_factory=dict)
    is_reviewer: bool = False  # True -> wears rectangular glasses & store lanyard badge!
    shirt_accent: Tuple[int, int, int] = INK_BLUE
    delay: float = 0.08


def _draw_capsule(img: np.ndarray, p1: Tuple[float, float], p2: Tuple[float, float], thickness: int, color_bgr: Tuple[int, int, int]) -> None:
    cv2.line(img, (int(round(p1[0])), int(round(p1[1]))), (int(round(p2[0])), int(round(p2[1]))), color_bgr, thickness, cv2.LINE_AA)


def draw_stickman(
    frame: np.ndarray,
    actor: StickmanActor,
    active_slot: Optional[int],
    local_t: float,
    global_t: float,
    talking: bool = True,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0.02 or local_t < actor.delay:
        return

    # Pop-in entrance squash & stretch
    u_in = min(1.0, (local_t - actor.delay) / 0.34)
    sc = actor.scale * (0.4 + 0.6 * ease_out_back(u_in))
    pose = actor.slot_poses.get(active_slot, actor.default_pose) if active_slot is not None else actor.default_pose
    target = actor.slot_targets.get(active_slot) if active_slot is not None else None
    badge_info = actor.slot_badges.get(active_slot) if active_slot is not None else None

    fdir = actor.facing
    if target is not None:
        if target[0] > actor.x + 20:
            fdir = 1
        elif target[0] < actor.x - 20:
            fdir = -1

    ink = (INK_BLACK[2], INK_BLACK[1], INK_BLACK[0])
    acc = (actor.shirt_accent[2], actor.shirt_accent[1], actor.shirt_accent[0])
    red = (INK_RED[2], INK_RED[1], INK_RED[0])
    grn = (INK_GREEN[2], INK_GREEN[1], INK_GREEN[0])
    blu = (INK_BLUE[2], INK_BLUE[1], INK_BLUE[0])
    amb = (INK_AMBER[2], INK_AMBER[1], INK_AMBER[0])

    # Alive studio bounce / breathing rhythm
    breath = math.sin(global_t * 3.8 + actor.x * 0.01) * 3.2 * sc
    jump_y = 0.0
    if pose == "celebrate":
        jump_y = -abs(math.sin(global_t * 6.5)) * 26.0 * sc
    elif pose == "shocked":
        jump_y = -abs(math.sin(global_t * 11.0)) * 9.0 * sc

    cx = float(actor.x)
    fy = float(actor.floor_y)
    lw = max(4, int(round(6.5 * sc)))

    # 1. Grounded floor shadow ellipse (shrinks slightly when jumping!)
    sh_rx = int(round((46.0 - abs(jump_y) * 0.45) * sc))
    sh_ry = int(round(10.0 * sc))
    shadow_ov = frame.copy()
    cv2.ellipse(shadow_ov, (int(cx), int(fy + 3)), (max(14, sh_rx), max(4, sh_ry)), 0, 0, 360, (142, 152, 165), -1, cv2.LINE_AA)
    cv2.addWeighted(shadow_ov, 0.45 * alpha, frame, 1.0 - 0.45 * alpha, 0, frame)

    # Core skeletal anchors
    hip = (cx, fy - 92.0 * sc + jump_y + breath * 0.35)
    lean = 0.0
    if pose == "typing":
        lean = 18.0 * fdir * sc
    elif pose == "facepalm":
        lean = -8.0 * fdir * sc
    elif pose == "detective":
        lean = 14.0 * fdir * sc
    elif pose == "reviewer_reject":
        lean = 14.0 * fdir * sc

    shoulder = (hip[0] + lean, hip[1] - 78.0 * sc + breath * 0.65)
    head_r = 34.0 * sc
    head = (shoulder[0] + lean * 0.25, shoulder[1] - head_r - 12.0 * sc)

    # 2. Articulated Legs (bent knees when jumping/shocked, planted studio stance otherwise)
    stance = 28.0 * sc
    if pose == "celebrate":
        l_knee = (hip[0] - 26 * sc, hip[1] + 44 * sc)
        r_knee = (hip[0] + 26 * sc, hip[1] + 44 * sc)
        l_foot = (hip[0] - 42 * sc, hip[1] + 82 * sc)
        r_foot = (hip[0] + 42 * sc, hip[1] + 82 * sc)
    elif pose == "shocked":
        l_knee = (hip[0] - 24 * sc, hip[1] + 46 * sc)
        r_knee = (hip[0] + 24 * sc, hip[1] + 46 * sc)
        l_foot = (hip[0] - 32 * sc, fy + jump_y * 0.2)
        r_foot = (hip[0] + 32 * sc, fy + jump_y * 0.2)
    else:
        l_knee = (hip[0] - 18 * sc, hip[1] + 47 * sc)
        r_knee = (hip[0] + 18 * sc, hip[1] + 47 * sc)
        l_foot = (hip[0] - stance, fy)
        r_foot = (hip[0] + stance, fy)

    _draw_capsule(frame, hip, l_knee, lw, ink)
    _draw_capsule(frame, l_knee, l_foot, lw, ink)
    _draw_capsule(frame, hip, r_knee, lw, ink)
    _draw_capsule(frame, r_knee, r_foot, lw, ink)
    # Little stylized cartoon shoe ticks
    _draw_capsule(frame, l_foot, (l_foot[0] - 11 * sc, l_foot[1]), lw, ink)
    _draw_capsule(frame, r_foot, (r_foot[0] + 11 * sc, r_foot[1]), lw, ink)

    # 3. Torso + subtle colored tie/scarf accent (makes our recurring hero recognizable!)
    _draw_capsule(frame, hip, shoulder, lw + 1, ink)
    tie_mid = (shoulder[0] + (hip[0] - shoulder[0]) * 0.42, shoulder[1] + (hip[1] - shoulder[1]) * 0.42)
    if actor.is_reviewer:
        # Reviewer necktie in crimson/cobalt
        pts_tie = np.array([
            [int(shoulder[0]), int(shoulder[1] + 4 * sc)],
            [int(shoulder[0] + 8 * fdir * sc), int(tie_mid[1])],
            [int(shoulder[0] + 4 * fdir * sc), int(tie_mid[1] + 18 * sc)],
            [int(shoulder[0] - 4 * fdir * sc), int(tie_mid[1])],
        ], dtype=np.int32)
        cv2.fillPoly(frame, [pts_tie], red, cv2.LINE_AA)
        cv2.polylines(frame, [pts_tie], True, ink, 2, cv2.LINE_AA)
    else:
        # Developer Stickman signature collar/hoodie tie accent
        cv2.circle(frame, (int(shoulder[0]), int(shoulder[1] + 6 * sc)), int(7 * sc), acc, -1, cv2.LINE_AA)
        cv2.circle(frame, (int(shoulder[0]), int(shoulder[1] + 6 * sc)), int(7 * sc), ink, 2, cv2.LINE_AA)

    # 4. Articulated Arms + Pose Props!
    if pose == "shocked":
        wob = math.sin(global_t * 16.0) * 5.0 * sc
        le = (shoulder[0] - 48 * sc, shoulder[1] - 18 * sc + wob)
        lh = (head[0] - head_r * 0.95, head[1] - 6 * sc)
        re = (shoulder[0] + 48 * sc, shoulder[1] - 18 * sc - wob)
        rh = (head[0] + head_r * 0.95, head[1] - 6 * sc)
        _draw_capsule(frame, shoulder, le, lw, ink)
        _draw_capsule(frame, le, lh, lw, ink)
        _draw_capsule(frame, shoulder, re, lw, ink)
        _draw_capsule(frame, re, rh, lw, ink)
    elif pose == "celebrate":
        wave = math.sin(global_t * 9.0) * 10.0 * sc
        le = (shoulder[0] - 34 * sc, shoulder[1] - 36 * sc)
        lh = (shoulder[0] - 58 * sc + wave, shoulder[1] - 78 * sc)
        re = (shoulder[0] + 34 * sc, shoulder[1] - 36 * sc)
        rh = (shoulder[0] + 58 * sc - wave, shoulder[1] - 78 * sc)
        _draw_capsule(frame, shoulder, le, lw, ink)
        _draw_capsule(frame, le, lh, lw, ink)
        _draw_capsule(frame, shoulder, re, lw, ink)
        _draw_capsule(frame, re, rh, lw, ink)
    elif pose == "facepalm":
        # Back arm on hip, front arm slapped on forehead!
        be = (shoulder[0] - 30 * fdir * sc, shoulder[1] + 28 * sc)
        bh = (hip[0] - 14 * fdir * sc, hip[1] - 8 * sc)
        fe = (shoulder[0] + 34 * fdir * sc, shoulder[1] - 6 * sc)
        fh = (head[0] + 10 * fdir * sc, head[1] - 8 * sc)
        _draw_capsule(frame, shoulder, be, lw, ink)
        _draw_capsule(frame, be, bh, lw, ink)
        _draw_capsule(frame, shoulder, fe, lw, ink)
        _draw_capsule(frame, fe, fh, lw, ink)
    elif pose == "thinking":
        be = (shoulder[0] - 28 * fdir * sc, shoulder[1] + 30 * sc)
        bh = (hip[0] - 10 * fdir * sc, hip[1] - 6 * sc)
        fe = (shoulder[0] + 32 * fdir * sc, shoulder[1] + 14 * sc)
        fh = (head[0] + 8 * fdir * sc, head[1] + head_r * 0.85)
        _draw_capsule(frame, shoulder, be, lw, ink)
        _draw_capsule(frame, be, bh, lw, ink)
        _draw_capsule(frame, shoulder, fe, lw, ink)
        _draw_capsule(frame, fe, fh, lw, ink)
    elif pose == "waving":
        be = (shoulder[0] - 26 * fdir * sc, shoulder[1] + 32 * sc)
        bh = (shoulder[0] - 18 * fdir * sc, hip[1] + 8 * sc)
        wv = math.sin(global_t * 10.0) * 18.0 * sc
        fe = (shoulder[0] + 38 * fdir * sc, shoulder[1] - 14 * sc)
        fh = (shoulder[0] + (52 * fdir + wv * 0.6) * sc, shoulder[1] - 66 * sc)
        _draw_capsule(frame, shoulder, be, lw, ink)
        _draw_capsule(frame, be, bh, lw, ink)
        _draw_capsule(frame, shoulder, fe, lw, ink)
        _draw_capsule(frame, fe, fh, lw, ink)
    elif pose == "typing":
        # Draw sketched mini desk + open laptop in front of stickman!
        desk_x = shoulder[0] + 54 * fdir * sc
        desk_y = shoulder[1] + 36 * sc
        # Laptop base & angled screen
        b0 = (desk_x - 24 * fdir * sc, desk_y)
        b1 = (desk_x + 24 * fdir * sc, desk_y)
        s1 = (desk_x + 36 * fdir * sc, desk_y - 34 * sc)
        _draw_capsule(frame, b0, b1, lw, ink)
        _draw_capsule(frame, b1, s1, lw, blu)
        # Fast typing arms
        t1 = math.sin(global_t * 22.0) * 7.0 * sc
        t2 = math.cos(global_t * 22.0) * 7.0 * sc
        e1 = (shoulder[0] + 18 * fdir * sc, shoulder[1] + 24 * sc)
        h1 = (desk_x - 8 * fdir * sc, desk_y - 6 * sc + t1)
        h2 = (desk_x + 6 * fdir * sc, desk_y - 6 * sc + t2)
        _draw_capsule(frame, shoulder, e1, lw, ink)
        _draw_capsule(frame, e1, h1, lw, ink)
        _draw_capsule(frame, shoulder, (e1[0] + 8 * fdir * sc, e1[1] - 4 * sc), lw, ink)
        _draw_capsule(frame, (e1[0] + 8 * fdir * sc, e1[1] - 4 * sc), h2, lw, ink)
    elif pose == "detective":
        be = (shoulder[0] - 24 * fdir * sc, shoulder[1] + 34 * sc)
        bh = (hip[0] - 12 * fdir * sc, hip[1] - 4 * sc)
        fe = (shoulder[0] + 36 * fdir * sc, shoulder[1] + 6 * sc)
        fh = (shoulder[0] + 66 * fdir * sc, shoulder[1] - 18 * sc + math.sin(global_t * 4.5) * 6 * sc)
        _draw_capsule(frame, shoulder, be, lw, ink)
        _draw_capsule(frame, be, bh, lw, ink)
        _draw_capsule(frame, shoulder, fe, lw, ink)
        _draw_capsule(frame, fe, fh, lw, ink)
        # Sketched Magnifying Glass!
        mg_c = (int(fh[0] + 18 * fdir * sc), int(fh[1] - 18 * sc))
        cv2.line(frame, (int(fh[0]), int(fh[1])), mg_c, ink, max(3, int(5 * sc)), cv2.LINE_AA)
        cv2.circle(frame, mg_c, int(20 * sc), (255, 250, 232), -1, cv2.LINE_AA)
        cv2.circle(frame, mg_c, int(20 * sc), blu, max(3, int(4 * sc)), cv2.LINE_AA)
    elif pose in ("reviewer_reject", "reviewer_approve"):
        # Store Reviewer slamming giant REJECT or PASS rubber stamp!
        slam = abs(math.sin(global_t * 5.2))
        arm_y = shoulder[1] - (36 * (1.0 - slam) - 10 * slam) * sc
        be = (shoulder[0] - 26 * fdir * sc, shoulder[1] + 30 * sc)
        bh = (hip[0] - 10 * fdir * sc, hip[1] - 6 * sc)
        fe = (shoulder[0] + 34 * fdir * sc, arm_y - 10 * sc)
        fh = (shoulder[0] + 68 * fdir * sc, arm_y)
        _draw_capsule(frame, shoulder, be, lw, ink)
        _draw_capsule(frame, be, bh, lw, ink)
        _draw_capsule(frame, shoulder, fe, lw, ink)
        _draw_capsule(frame, fe, fh, lw, ink)
        # Rubber stamp handle + stamp head!
        st_col = red if pose == "reviewer_reject" else grn
        sx, sy = int(fh[0]), int(fh[1])
        cv2.rectangle(frame, (sx - int(18 * sc), sy + int(10 * sc)), (sx + int(18 * sc), sy + int(24 * sc)), st_col, -1)
        cv2.rectangle(frame, (sx - int(18 * sc), sy + int(10 * sc)), (sx + int(18 * sc), sy + int(24 * sc)), ink, 2)
        cv2.line(frame, (sx, sy - int(10 * sc)), (sx, sy + int(10 * sc)), ink, max(4, int(6 * sc)), cv2.LINE_AA)
        cv2.circle(frame, (sx, sy - int(12 * sc)), int(8 * sc), st_col, -1, cv2.LINE_AA)
    else:
        # "pointing" — aims smoothly toward active target card!
        be = (shoulder[0] - 26 * fdir * sc, shoulder[1] + 30 * sc)
        bh = (hip[0] - 14 * fdir * sc, hip[1] - 4 * sc)
        if target is not None:
            dx = target[0] - shoulder[0]
            dy = target[1] - shoulder[1]
            ang = math.atan2(dy, dx)
        else:
            ang = -0.35 if fdir > 0 else math.pi + 0.35
        gest = math.sin(global_t * 5.0) * 0.08
        fe = (shoulder[0] + math.cos(ang + gest) * 42 * sc, shoulder[1] + math.sin(ang + gest) * 42 * sc)
        fh = (shoulder[0] + math.cos(ang + gest) * 84 * sc, shoulder[1] + math.sin(ang + gest) * 84 * sc)
        _draw_capsule(frame, shoulder, be, lw, ink)
        _draw_capsule(frame, be, bh, lw, ink)
        _draw_capsule(frame, shoulder, fe, lw, ink)
        _draw_capsule(frame, fe, fh, lw, ink)
        # Small pointing finger dot
        cv2.circle(frame, (int(fh[0]), int(fh[1])), max(3, int(4.5 * sc)), acc, -1, cv2.LINE_AA)

    # 5. Expressive Stickman Head (Crisp white fill + charcoal outline)
    hx, hy, hr = int(round(head[0])), int(round(head[1])), int(round(head_r))
    cv2.circle(frame, (hx, hy), hr, (252, 253, 255), -1, cv2.LINE_AA)
    cv2.circle(frame, (hx, hy), hr, ink, lw, cv2.LINE_AA)

    # Eyes & Eyebrows
    ex_off = int(round(7 * fdir * sc))
    e1 = (hx + ex_off - int(10 * sc), hy - int(5 * sc))
    e2 = (hx + ex_off + int(10 * sc), hy - int(5 * sc))

    if pose == "shocked":
        # Wide-open shocked O-eyes!
        for ex, ey in (e1, e2):
            cv2.circle(frame, (ex, ey), int(6.5 * sc), ink, 2, cv2.LINE_AA)
            cv2.circle(frame, (ex, ey), int(2.5 * sc), ink, -1, cv2.LINE_AA)
        # Raised panic brows
        cv2.line(frame, (e1[0] - int(6 * sc), e1[1] - int(12 * sc)), (e1[0] + int(5 * sc), e1[1] - int(15 * sc)), ink, 3, cv2.LINE_AA)
        cv2.line(frame, (e2[0] - int(5 * sc), e2[1] - int(15 * sc)), (e2[0] + int(6 * sc), e2[1] - int(12 * sc)), ink, 3, cv2.LINE_AA)
        # Shocked open O-mouth!
        cv2.ellipse(frame, (hx + ex_off, hy + int(14 * sc)), (int(8 * sc), int(10 * sc)), 0, 0, 360, red, -1, cv2.LINE_AA)
        cv2.ellipse(frame, (hx + ex_off, hy + int(14 * sc)), (int(8 * sc), int(10 * sc)), 0, 0, 360, ink, 3, cv2.LINE_AA)
    elif pose == "celebrate":
        # Happy curved ^ ^ eyes + big grin!
        for ex, ey in (e1, e2):
            cv2.ellipse(frame, (ex, ey + int(2 * sc)), (int(6 * sc), int(5 * sc)), 0, 195, 345, ink, 3, cv2.LINE_AA)
        cv2.ellipse(frame, (hx + ex_off, hy + int(9 * sc)), (int(13 * sc), int(10 * sc)), 0, 10, 170, ink, 3, cv2.LINE_AA)
    elif pose == "facepalm":
        # Squinting > < eyes + wavy sad mouth
        cv2.line(frame, (e1[0] - int(5 * sc), e1[1] - int(3 * sc)), (e1[0] + int(5 * sc), e1[1] + int(2 * sc)), ink, 3, cv2.LINE_AA)
        cv2.line(frame, (e2[0] - int(5 * sc), e2[1] + int(2 * sc)), (e2[0] + int(5 * sc), e2[1] - int(3 * sc)), ink, 3, cv2.LINE_AA)
        cv2.ellipse(frame, (hx + ex_off, hy + int(18 * sc)), (int(10 * sc), int(6 * sc)), 0, 200, 340, ink, 3, cv2.LINE_AA)
    elif pose == "reviewer_reject":
        # Serious reviewer eyes + slanted angry brows + frown
        for ex, ey in (e1, e2):
            cv2.circle(frame, (ex, ey), int(3.8 * sc), ink, -1, cv2.LINE_AA)
        cv2.line(frame, (e1[0] - int(6 * sc), e1[1] - int(11 * sc)), (e1[0] + int(6 * sc), e1[1] - int(7 * sc)), ink, 3, cv2.LINE_AA)
        cv2.line(frame, (e2[0] - int(6 * sc), e2[1] - int(7 * sc)), (e2[0] + int(6 * sc), e2[1] - int(11 * sc)), ink, 3, cv2.LINE_AA)
        cv2.ellipse(frame, (hx + ex_off, hy + int(18 * sc)), (int(10 * sc), int(6 * sc)), 0, 200, 340, ink, 3, cv2.LINE_AA)
    else:
        # Friendly expressive eyes (periodic natural blink!)
        blink = (global_t % 3.6) > 3.46
        for ex, ey in (e1, e2):
            if blink:
                cv2.line(frame, (ex - int(4 * sc), ey), (ex + int(4 * sc), ey), ink, 3, cv2.LINE_AA)
            else:
                cv2.circle(frame, (ex, ey), int(4.0 * sc), ink, -1, cv2.LINE_AA)
        # Animated talking mouth vs friendly smile!
        if talking and int(global_t * 9.0) % 2 == 0 and pose in ("pointing", "waving", "detective", "thinking"):
            cv2.ellipse(frame, (hx + ex_off, hy + int(13 * sc)), (int(8 * sc), int(5.5 * sc)), 0, 0, 360, ink, 3, cv2.LINE_AA)
        else:
            cv2.ellipse(frame, (hx + ex_off, hy + int(10 * sc)), (int(11 * sc), int(7 * sc)), 0, 15, 165, ink, 3, cv2.LINE_AA)

    # Reviewer rectangular glasses prop!
    if actor.is_reviewer:
        gw, gh = int(9 * sc), int(6 * sc)
        cv2.rectangle(frame, (e1[0] - gw, e1[1] - gh), (e1[0] + gw, e1[1] + gh), ink, 2)
        cv2.rectangle(frame, (e2[0] - gw, e2[1] - gh), (e2[0] + gw, e2[1] + gh), ink, 2)
        cv2.line(frame, (e1[0] + gw, e1[1]), (e2[0] - gw, e2[1]), ink, 2)

    # 6. Animated Emotion Particles above head (pure crisp vector ink — zero missing glyphs!)
    if pose == "shocked":
        # Flying blue sweat drops + red lightning bolts!
        drop_y = int(hy - hr - 10 * sc + math.sin(global_t * 10.0) * 6 * sc)
        cv2.circle(frame, (hx - int(36 * sc), drop_y), int(6 * sc), blu, -1, cv2.LINE_AA)
        cv2.circle(frame, (hx + int(38 * sc), drop_y + int(8 * sc)), int(5 * sc), blu, -1, cv2.LINE_AA)
        cv2.line(frame, (hx, hy - hr - int(28 * sc)), (hx, hy - hr - int(10 * sc)), red, 5, cv2.LINE_AA)
        cv2.circle(frame, (hx, hy - hr - int(3 * sc)), int(3.5 * sc), red, -1, cv2.LINE_AA)
    elif pose == "thinking":
        q_y = int(hy - hr - 14 * sc + math.sin(global_t * 5.0) * 5 * sc)
        cv2.putText(frame, "?", (hx + int(24 * fdir * sc), q_y), cv2.FONT_HERSHEY_DUPLEX, 1.0 * sc, amb, 3, cv2.LINE_AA)
    elif pose == "celebrate":
        # Joy burst rays around head!
        for k in range(5):
            ang = -math.pi * 0.85 + k * (math.pi * 0.70 / 4.0)
            r0 = hr + 12 * sc
            r1 = hr + (26 + 6 * math.sin(global_t * 12 + k)) * sc
            p0 = (int(hx + math.cos(ang) * r0), int(hy + math.sin(ang) * r0))
            p1 = (int(hx + math.cos(ang) * r1), int(hy + math.sin(ang) * r1))
            cv2.line(frame, p0, p1, grn if k % 2 == 0 else amb, 4, cv2.LINE_AA)

    # 7. Optional Crisp Mini Speech Pill above Stickman (ASCII-only crisp tag, e.g. "REJECTED!", "FIXED!")
    if badge_info is not None:
        b_txt, b_col = badge_info
        b_bgr = (b_col[2], b_col[1], b_col[0])
        (tw, th), _ = cv2.getTextSize(b_txt, cv2.FONT_HERSHEY_SIMPLEX, 0.56 * sc, 2)
        bw, bh = tw + 24, th + 18
        bx = int(hx - bw // 2)
        by = int(hy - hr - bh - 34 * sc + math.sin(global_t * 4.5) * 3.0)
        bx = max(SAFE_X0 + 8, min(SAFE_X1 - bw - 8, bx))
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (255, 253, 248), -1)
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), b_bgr, 3)
        cv2.putText(frame, b_txt, (bx + 12, by + bh - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.56 * sc, b_bgr, 2, cv2.LINE_AA)


# ───────────────────────── MOTION LAYERS, ARROWS & VOICE-SYNCED SCENE RENDERER ─────────────────────────
@dataclass
class MotionLayer:
    bgra: np.ndarray
    x: int
    y: int
    delay: float = 0.0
    dur: float = 0.42
    anim: str = "pop"  # "pop", "slide_up", "slide_left", "slide_right", "fade"
    float_amp: float = 0.0
    float_freq: float = 1.6
    float_phase: float = 0.0
    spin_dps: float = 0.0
    focus_slot: Optional[int] = None
    glow_rgb: Optional[Tuple[int, int, int]] = None
    border_radius: int = 22
    content_pad_br: int = 8  # shadow offset so exact rounded glow hugs the card edge!


@dataclass
class InkArrow:
    start: Tuple[int, int]
    end: Tuple[int, int]
    curve_offset: int = -30
    label: str = ""
    color: Tuple[int, int, int] = INK_BLUE
    trigger_slot: int = 1


@dataclass
class StickmanScene:
    accent_rgb: Tuple[int, int, int]
    layers: List[MotionLayer]
    actors: List[StickmanActor] = field(default_factory=list)
    arrows: List[InkArrow] = field(default_factory=list)


def make_floating_logo(name: str, cx: int, cy: int, size: int = 58, delay: float = 0.30, spin: bool = False, phase: float = 0.0) -> MotionLayer:
    bgra = load_logo_bgra(name, size)
    return MotionLayer(
        bgra=bgra, x=cx - size // 2, y=cy - size // 2, delay=delay, dur=0.38, anim="pop",
        float_amp=5.0, float_freq=1.8, float_phase=phase, spin_dps=26.0 if spin else 0.0,
    )


def make_stickman_header(
    badge_text: str,
    badge_col: Tuple[int, int, int],
    khmer_title: str,
    subtitle_en: str = "",
) -> List[MotionLayer]:
    """Crisp editorial sketchbook header strictly inside invisible Safe Area Y>=96."""
    layers: List[MotionLayer] = []

    # Top pill badge
    pill_im = Image.new("RGBA", (780, 46), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pill_im)
    draw_ink_pill(dp, 2, 4, badge_text, badge_col, (255, 255, 255), font_size=18, height=38)
    layers.append(MotionLayer(pil_to_bgra(pill_im), SAFE_X0, SAFE_Y0, delay=0.02, dur=0.32, anim="slide_right"))

    # Bold Battambang Khmer headline with hand-drawn ink underline
    km = render_khmer_png(khmer_title, font_size=44, max_width=SAFE_W - 20, hex_color="1C1917", align="left", font_name="Battambang-Bold")
    title_im = Image.new("RGBA", (km.width + 12, km.height + 16), (0, 0, 0, 0))
    title_im.alpha_composite(km, (0, 0))
    dt = ImageDraw.Draw(title_im)
    uy = int(km.height * 0.76)
    dt.line((2, uy, min(km.width, SAFE_W - 40), uy), fill=badge_col + (240,), width=5)
    layers.append(MotionLayer(pil_to_bgra(title_im), SAFE_X0, SAFE_Y0 + 50, delay=0.06, dur=0.36, anim="slide_up"))

    if subtitle_en:
        sub_im = Image.new("RGBA", (SAFE_W, 34), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sub_im)
        ds.text((2, 4), subtitle_en, font=load_font(20, bold=False), fill=INK_MUTED + (255,))
        layers.append(MotionLayer(pil_to_bgra(sub_im), SAFE_X0, SAFE_Y0 + 148, delay=0.10, dur=0.34, anim="fade"))

    return layers


def _composite_bgra(dst: np.ndarray, src: np.ndarray, x: int, y: int, alpha_mul: float = 1.0) -> None:
    if alpha_mul <= 0.01:
        return
    sh, sw = src.shape[:2]
    dh, dw = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dw, x + sw), min(dh, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0, sy0 = x0 - x, y0 - y
    roi_src = src[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    roi_dst = dst[y0:y1, x0:x1]
    a = (roi_src[:, :, 3:4].astype(np.float32) / 255.0) * alpha_mul
    out = roi_src[:, :, :3].astype(np.float32) * a + roi_dst.astype(np.float32) * (1.0 - a)
    dst[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)


def _draw_rounded_glow(
    frame: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int,
    glow_rgb: Tuple[int, int, int],
    strength: float,
    t: float,
) -> None:
    """Exact rounded-corner neon/ink outer glow matching the card's exact corner radius!"""
    if strength <= 0.02 or w <= 8 or h <= 8:
        return
    pad = 22
    gw, gh = w + pad * 2, h + pad * 2
    mask = Image.new("L", (gw, gh), 0)
    dm = ImageDraw.Draw(mask)
    r = max(4, min(radius, w // 2 - 2, h // 2 - 2))
    dm.rounded_rectangle((pad, pad, pad + w - 1, pad + h - 1), radius=r, outline=255, width=6)
    mask_np = np.asarray(mask, dtype=np.float32) / 255.0
    blur1 = cv2.GaussianBlur(mask_np, (21, 21), 6.5)
    blur2 = cv2.GaussianBlur(mask_np, (9, 9), 2.5)
    glow_a = np.clip((blur1 * 0.78 + blur2 * 0.62) * strength * (0.86 + 0.14 * math.sin(t * 5.2)), 0.0, 0.92)

    x0, y0 = x - pad, y - pad
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(W, x0 + gw), min(H, y0 + gh)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    sx0, sy0 = dx0 - x0, dy0 - y0
    ga = glow_a[sy0 : sy0 + (dy1 - dy0), sx0 : sx0 + (dx1 - dx0)][:, :, None]
    col_bgr = np.array([glow_rgb[2], glow_rgb[1], glow_rgb[0]], dtype=np.float32)
    roi = frame[dy0:dy1, dx0:dx1].astype(np.float32)
    frame[dy0:dy1, dx0:dx1] = np.clip(roi * (1.0 - ga) + col_bgr * ga, 0, 255).astype(np.uint8)


def _draw_ink_arrow(frame: np.ndarray, arrow: InkArrow, progress: float) -> None:
    if progress <= 0.01:
        return
    p0 = np.array(arrow.start, dtype=np.float32)
    p2 = np.array(arrow.end, dtype=np.float32)
    mid = (p0 + p2) * 0.5
    dv = p2 - p0
    norm = float(np.hypot(dv[0], dv[1]) + 1e-6)
    perp = np.array([-dv[1] / norm, dv[0] / norm], dtype=np.float32)
    p1 = mid + perp * float(arrow.curve_offset)

    steps = max(12, int(28 * progress))
    ts = np.linspace(0.0, min(1.0, progress), steps)
    pts = [((1 - u) ** 2) * p0 + 2 * (1 - u) * u * p1 + (u ** 2) * p2 for u in ts]
    ipts = np.array([[int(round(p[0])), int(round(p[1]))] for p in pts], dtype=np.int32)
    col_bgr = (arrow.color[2], arrow.color[1], arrow.color[0])
    if len(ipts) >= 2:
        cv2.polylines(frame, [ipts], False, col_bgr, 5, cv2.LINE_AA)
    if progress >= 0.85 and len(pts) >= 2:
        tip = pts[-1]
        prev = pts[-2]
        ang = math.atan2(tip[1] - prev[1], tip[0] - prev[0])
        h_len = 17.0
        a1 = (int(tip[0] - h_len * math.cos(ang - 0.52)), int(tip[1] - h_len * math.sin(ang - 0.52)))
        a2 = (int(tip[0] - h_len * math.cos(ang + 0.52)), int(tip[1] - h_len * math.sin(ang + 0.52)))
        cv2.line(frame, (int(tip[0]), int(tip[1])), a1, col_bgr, 5, cv2.LINE_AA)
        cv2.line(frame, (int(tip[0]), int(tip[1])), a2, col_bgr, 5, cv2.LINE_AA)
    if arrow.label and progress >= 0.55:
        lx, ly = int(p1[0]), int(p1[1]) - 10
        (tw, th), _ = cv2.getTextSize(arrow.label, cv2.FONT_HERSHEY_SIMPLEX, 0.52, 2)
        cv2.rectangle(frame, (lx - tw // 2 - 8, ly - th - 6), (lx + tw // 2 + 8, ly + 6), (255, 253, 248), -1)
        cv2.rectangle(frame, (lx - tw // 2 - 8, ly - th - 6), (lx + tw // 2 + 8, ly + 6), col_bgr, 2)
        cv2.putText(frame, arrow.label, (lx - tw // 2, ly), cv2.FONT_HERSHEY_SIMPLEX, 0.52, col_bgr, 2, cv2.LINE_AA)


def _resolve_active_slot(focus_timeline: List[Dict], local_t: float) -> Tuple[Optional[int], float]:
    if not focus_timeline:
        return None, 0.0
    for item in focus_timeline:
        ls = float(item["local_start"])
        le = float(item["local_end"])
        if ls <= local_t <= le:
            return int(item["focus_slot"]), max(0.0, local_t - ls)
    last = focus_timeline[-1]
    return int(last["focus_slot"]), max(0.0, local_t - float(last["local_start"]))


def draw_stickman_scene(
    frame: np.ndarray,
    scene: StickmanScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    scene_alpha = max(0.0, 1.0 - exit_progress * 1.35)
    if scene_alpha <= 0.01:
        return

    active_slot, slot_elapsed = _resolve_active_slot(focus_timeline, local_t)
    exit_dx = int(round(-exit_progress * 180.0))

    # Separate inactive layers and active focused layers so focused cards cleanly rise on top!
    passive_q: List[MotionLayer] = []
    active_q: List[MotionLayer] = []
    for layer in scene.layers:
        if layer.focus_slot is not None and active_slot is not None and layer.focus_slot == active_slot:
            active_q.append(layer)
        else:
            passive_q.append(layer)

    def _draw_layer(layer: MotionLayer, is_active: bool) -> None:
        if local_t < layer.delay:
            return
        u = min(1.0, (local_t - layer.delay) / max(0.05, layer.dur))
        a = ease_out_cubic(u) * scene_alpha
        dx = exit_dx
        dy = 0
        sc = 1.0

        if layer.anim == "pop":
            sc = 0.72 + 0.28 * ease_out_back(u)
        elif layer.anim == "slide_up":
            dy = int(round((1.0 - ease_out_cubic(u)) * 34.0))
        elif layer.anim == "slide_left":
            dx += int(round((1.0 - ease_out_cubic(u)) * 52.0))
        elif layer.anim == "slide_right":
            dx -= int(round((1.0 - ease_out_cubic(u)) * 52.0))

        if layer.float_amp > 0.0:
            dy += int(round(math.sin(global_t * layer.float_freq + layer.float_phase) * layer.float_amp))

        # Voice-synced active breathing zoom + dim slightly for non-focused sibling slots
        glow_str = 0.0
        if layer.focus_slot is not None and active_slot is not None:
            if is_active:
                ramp = ease_out_cubic(min(1.0, slot_elapsed / 0.24))
                sc *= 1.0 + 0.030 * ramp + 0.005 * math.sin(global_t * 4.2) * ramp
                glow_str = ramp
            else:
                a *= 0.80

        src = layer.bgra
        if abs(layer.spin_dps) > 0.1:
            src = rotate_bgra(src, global_t * layer.spin_dps)

        sh, sw = src.shape[:2]
        if abs(sc - 1.0) > 0.004:
            nw, nh = max(2, int(round(sw * sc))), max(2, int(round(sh * sc)))
            src = cv2.resize(src, (nw, nh), interpolation=cv2.INTER_LINEAR)
            px = layer.x + dx - (nw - sw) // 2
            py = layer.y + dy - (nh - sh) // 2
        else:
            nw, nh = sw, sh
            px = layer.x + dx
            py = layer.y + dy

        if glow_str > 0.02 and layer.glow_rgb is not None:
            pad_br = int(round(layer.content_pad_br * sc))
            _draw_rounded_glow(
                frame,
                px + 2,
                py + 2,
                max(10, nw - pad_br - 4),
                max(10, nh - pad_br - 4),
                int(round(layer.border_radius * sc)),
                layer.glow_rgb,
                glow_str * scene_alpha,
                global_t,
            )

        _composite_bgra(frame, src, px, py, a)

    for ly in passive_q:
        _draw_layer(ly, False)

    # Voice-synced progressive Ink Arrows (only draw once their trigger_slot is reached!)
    for arr in scene.arrows:
        if active_slot is not None and active_slot >= arr.trigger_slot:
            prog = 1.0 if active_slot > arr.trigger_slot else ease_out_cubic(min(1.0, slot_elapsed / 0.42))
            _draw_ink_arrow(frame, arr, prog)

    for ly in active_q:
        _draw_layer(ly, True)

    # Draw animated Stickman Actors in the foreground studio stage (100% synced to active_slot!)
    for actor in scene.actors:
        draw_stickman(frame, actor, active_slot, local_t, global_t, talking=(exit_progress < 0.1), alpha=scene_alpha)
