"""
Personal YouTube Season 1 — Topic 3: Cool Twilight-Mint & Sage-Slate Focus Lab Engine (1920x1080 @ 30fps)
Distinct Personal-Channel Visual Identity (differentiated from Topic 1 Ledger & Topic 2 Blush Cafe):
  - Crisp Cool Mint-Fog & Sage-Slate Paper (#F2F6F5 -> #E0EAE7) with subtle vertical blueprint
    time-block hairlines and Midnight Indigo-Slate ink (#1A2433)
  - Expressive Hand-Inked Focus Cast (`FocusStickman`):
      * 'VICHEA' (Soft Lavender-Indigo Hoodie / Everyday Worker)
      * 'COACH'  (Deep Teal Cardigan + Round Glasses / Focus & Neuroscience Guide)
      * Poses: bed_scroll (glowing late-night phone), zombie_tired, focus_desk, phone_away,
               point_left, point_right, celebrate_morning
  - 3 Live Animated Focus & Sleep Widgets:
      * `ClockDriftWidget` (10:30 PM -> 12:00 AM -> 2:15 AM Time-Warp Clock + Recovery Arc)
      * `DopamineCurveWidget` (Cheap Dopamine Spike & Crash vs. Steady Deep Focus Curve)
      * `FrictionLadderWidget` (3-Step Progressive Phone-Barrier Ladder)
  - Strict Clean Viewport & Safe Area X=[160..1760], Y=[96..984] — NO top bar, NO bottom visualizer, NO burned subs!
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

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"
KHMER_FLEX_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
TEXT_CACHE_DIR = OUT_DIR / "text_cache"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# Cool Twilight-Mint & Sage-Slate Focus Lab Palette (RGB)
PAPER_TOP = (242, 246, 245)      # #F2F6F5 cool twilight-mint mist
PAPER_BOT = (224, 234, 231)      # #E0EAE7 calm sage-slate parchment
CARD_CREAM = (252, 254, 253)     # #FCFEFD crisp editorial card
CARD_TINT = (237, 243, 241)      # #EDF3F1 muted sage card
INK_DARK = (26, 36, 51)          # #1A2433 midnight indigo-slate ink
INK_MUTED = (82, 98, 114)        # #526272 slate caption

FOC_BLUE = (37, 99, 235)         # #2563EB electric screen blue
FOC_VIOLET = (124, 58, 237)      # #7C3AED dopamine violet
FOC_RED = (220, 38, 38)          # #DC2626 alert coral-red
FOC_EMERALD = (5, 150, 105)      # #059669 calm sage-emerald
FOC_AMBER = (217, 119, 6)        # #D97706 warm sunrise amber
FOC_TEAL = (13, 148, 136)        # #0D9488 deep focus teal
VICHEA_HOODIE = (129, 140, 248)  # Soft lavender-indigo hoodie
COACH_TEAL = (20, 184, 166)      # Deep teal cardigan accent

_KHMER_BGRA_CACHE: Dict[str, np.ndarray] = {}


def rgb_to_bgr(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
    return (int(c[2]), int(c[1]), int(c[0]))


def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4 * u * u * u if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Avenir Next.ttc"]
        if bold
        else ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/HelveticaNeue.ttc"]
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
    font_size: int = 38,
    max_width: int = 1480,
    hex_color: str = "1A2433",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"foc|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    im = Image.open(out_png).convert("RGBA")
    bbox = im.getbbox()
    if bbox is not None:
        pad_px = 3
        im = im.crop((
            max(0, bbox[0] - pad_px),
            max(0, bbox[1] - pad_px),
            min(im.width, bbox[2] + pad_px),
            min(im.height, bbox[3] + pad_px),
        ))
    return im


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    rgba = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    return cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)


def render_khmer_bgra(
    text: str,
    font_size: int = 38,
    max_width: int = 1480,
    hex_color: str = "1A2433",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> np.ndarray:
    key = f"{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}"
    cached = _KHMER_BGRA_CACHE.get(key)
    if cached is not None:
        return cached
    arr = pil_to_bgra(
        render_khmer_png(
            text=text, font_size=font_size, max_width=max_width, hex_color=hex_color,
            align=align, shadow=shadow, font_name=font_name, stroke_width=stroke_width, stroke_hex=stroke_hex,
        )
    )
    _KHMER_BGRA_CACHE[key] = arr
    return arr


def blend_bgra(canvas: np.ndarray, sprite: np.ndarray, x: int, y: int, opacity: float = 1.0) -> None:
    if opacity <= 0.01:
        return
    sh, sw = sprite.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + sw), min(H, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0, sy0 = x0 - x, y0 - y
    src = sprite[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    alpha = (src[:, :, 3:4].astype(np.float32) / 255.0) * float(opacity)
    dst = canvas[y0:y1, x0:x1].astype(np.float32)
    out = src[:, :, :3].astype(np.float32) * alpha + dst * (1.0 - alpha)
    canvas[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)


def draw_rounded_box(
    canvas: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int = 24,
    fill_rgb: Tuple[int, int, int] = CARD_CREAM,
    border_rgb: Tuple[int, int, int] = (194, 210, 205),
    border_w: int = 2,
    shadow_alpha: float = 0.11,
    glow_rgb: Optional[Tuple[int, int, int]] = None,
    glow_strength: float = 0.0,
) -> None:
    pad = 24
    bx0, by0 = max(0, x - pad), max(0, y - pad)
    bx1, by1 = min(W, x + w + pad), min(H, y + h + pad)
    if bx1 <= bx0 or by1 <= by0:
        return
    rw, rh = bx1 - bx0, by1 - by0
    ox, oy = x - bx0, y - by0

    im = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if glow_rgb is not None and glow_strength > 0.02:
        for step in (14, 9, 5):
            a = int(min(220, glow_strength * (52 if step == 14 else (92 if step == 9 else 142))))
            d.rounded_rectangle(
                [ox - step, oy - step, ox + w + step, oy + h + step],
                radius=radius + step // 2,
                outline=(*glow_rgb, a),
                width=4,
            )

    if shadow_alpha > 0.01:
        sa = int(255 * shadow_alpha)
        d.rounded_rectangle([ox + 5, oy + 8, ox + w + 5, oy + h + 8], radius=radius, fill=(22, 32, 46, sa))

    d.rounded_rectangle(
        [ox, oy, ox + w, oy + h],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255) if border_w > 0 else None,
        width=border_w,
    )
    blend_bgra(canvas, pil_to_bgra(im), bx0, by0, 1.0)


class FocusLabBackdrop:
    """Pre-rendered cool twilight-mint & sage-slate paper backdrop with subtle vertical time-block hairlines."""

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        top = np.array(PAPER_TOP, dtype=np.float32)
        bot = np.array(PAPER_BOT, dtype=np.float32)
        rgb = np.broadcast_to(top * (1.0 - yy[..., None]) + bot * yy[..., None], (H, W, 3)).copy()

        # Subtle cool studio lamp highlight at top-left + emerald mist on bottom-right
        g1 = np.clip(1.0 - np.hypot((xx - 0.25) * 1.2, (yy - 0.20) * 1.3), 0.0, 1.0) ** 2.2
        g2 = np.clip(1.0 - np.hypot((xx - 0.78) * 1.1, (yy - 0.78) * 1.3), 0.0, 1.0) ** 2.4
        rgb[:, :, 1] += g1 * 7.0 + g2 * 9.0
        rgb[:, :, 2] += g1 * 11.0 + g2 * 5.0

        rng = np.random.default_rng(3031)
        grain = rng.normal(0.0, 1.9, (H, W, 1)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Subtle vertical blueprint time-block hairlines (distinct from Topic 1 dot-grid & Topic 2 horizontal hairlines!)
        vline_bgr = rgb_to_bgr((212, 224, 220))
        for gx in range(160, W - 120, 120):
            cv2.line(bgr, (gx, 86), (gx, H - 80), vline_bgr, 1)

        # Clean bottom studio floor baseline near bottom safe edge
        cv2.line(bgr, (140, 962), (W - 140, 962), rgb_to_bgr((188, 206, 200)), 2, cv2.LINE_AA)
        self.base_bgr = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        pulse = 0.5 + 0.5 * math.sin(t * 1.6)
        bar_h = int(156 + 22 * pulse)
        cv2.line(frame, (86, 108), (86, 108 + bar_h), rgb_to_bgr(accent_rgb), 5, cv2.LINE_AA)
        return frame


# ==================== EXPRESSIVE HAND-INKED FOCUS CAST ====================

@dataclass
class FocusStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "vichea"         # "vichea" (lavender-indigo hoodie) or "coach" (teal cardigan + glasses)
    default_pose: str = "bed_scroll"
    poses_by_slot: Dict[int, str] = field(default_factory=dict)
    facing: int = 1              # 1 right, -1 left


def draw_focus_stickman(
    canvas: np.ndarray,
    st: FocusStickman,
    t: float,
    active_slot: int,
    speaking: bool = False,
) -> None:
    pose = st.poses_by_slot.get(active_slot, st.default_pose)
    s = st.scale
    cx, fy = st.x, st.foot_y
    fdir = st.facing
    ink = rgb_to_bgr(INK_DARK)
    lw = max(4, int(round(7 * s)))

    # Soft floor shadow oval
    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(52 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((190, 206, 200)), -1, cv2.LINE_AA)

    bob = math.sin(t * (5.4 if speaking else 2.1)) * (3.5 if speaking else 1.8) * s
    hip = (cx, int(fy - 106 * s + bob * 0.4))
    shoulder = (cx + int(3 * fdir * s), int(fy - 208 * s + bob))
    head = (shoulder[0] + int(2 * fdir * s), int(shoulder[1] - 58 * s))
    hr = int(42 * s)

    # Legs
    cv2.line(canvas, hip, (cx - int(20 * s), int(fy - 50 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx - int(20 * s), int(fy - 50 * s)), (cx - int(28 * s), fy), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, hip, (cx + int(20 * s), int(fy - 50 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx + int(20 * s), int(fy - 50 * s)), (cx + int(28 * s), fy), ink, lw, cv2.LINE_AA)

    # Outfit torso: Vichea lavender hoodie vs Coach teal cardigan over white tee
    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + int(8 * s)
    shirt_rgb = VICHEA_HOODIE if st.role == "vichea" else (218, 244, 238)
    pts_torso = np.array([
        [shoulder[0] - int(26 * s), torso_top],
        [shoulder[0] + int(26 * s), torso_top],
        [hip[0] + int(23 * s), torso_bot],
        [hip[0] - int(23 * s), torso_bot],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(shirt_rgb), cv2.LINE_AA)
    cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)

    if st.role == "vichea":
        # Hoodie drawstrings
        cv2.line(canvas, (shoulder[0] - int(7 * s), torso_top + int(4 * s)), (shoulder[0] - int(7 * s), torso_top + int(32 * s)), (248, 250, 252), 2, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(7 * s), torso_top + int(4 * s)), (shoulder[0] + int(7 * s), torso_top + int(32 * s)), (248, 250, 252), 2, cv2.LINE_AA)
    else:
        # Coach crisp teal open-cardigan lapels
        cv2.line(canvas, (shoulder[0] - int(8 * s), torso_top + int(2 * s)), (shoulder[0] - int(8 * s), torso_bot - int(4 * s)), rgb_to_bgr(FOC_TEAL), max(3, int(5 * s)), cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(8 * s), torso_top + int(2 * s)), (shoulder[0] + int(8 * s), torso_bot - int(4 * s)), rgb_to_bgr(FOC_TEAL), max(3, int(5 * s)), cv2.LINE_AA)

    # Arms & Props by Pose
    wave = math.sin(t * 6.0) * 12 * s
    if pose == "bed_scroll":
        # Holding bright glowing late-night smartphone close to face!
        ph_x = shoulder[0] + int(46 * fdir * s)
        ph_y = shoulder[1] + int(6 * s)
        cv2.line(canvas, (shoulder[0] - int(16 * fdir * s), shoulder[1] + int(12 * s)), (ph_x - int(6 * fdir * s), ph_y + int(22 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(12 * s)), (ph_x, ph_y + int(16 * s)), ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (ph_x, ph_y), int(34 * s), rgb_to_bgr((219, 234, 254)), -1, cv2.LINE_AA)
        pw, ph_h = int(17 * s), int(29 * s)
        cv2.rectangle(canvas, (ph_x - pw // 2, ph_y - ph_h // 2), (ph_x + pw // 2, ph_y + ph_h // 2), rgb_to_bgr(FOC_VIOLET), -1)
        cv2.rectangle(canvas, (ph_x - pw // 2, ph_y - ph_h // 2), (ph_x + pw // 2, ph_y + ph_h // 2), ink, 3)
    elif pose == "zombie_tired":
        # Arms dangling heavily + low-battery sleep badge above head!
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(14 * s)), (shoulder[0] - int(28 * s), shoulder[1] + int(80 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(14 * s)), (shoulder[0] + int(28 * s), shoulder[1] + int(80 * s)), ink, lw, cv2.LINE_AA)
        # Red low-battery icon above head
        bx, by = head[0], head[1] - int(68 * s)
        cv2.rectangle(canvas, (bx - int(20 * s), by - int(10 * s)), (bx + int(20 * s), by + int(10 * s)), rgb_to_bgr(FOC_RED), 3)
        cv2.rectangle(canvas, (bx + int(20 * s), by - int(4 * s)), (bx + int(24 * s), by + int(4 * s)), rgb_to_bgr(FOC_RED), -1)
        cv2.rectangle(canvas, (bx - int(16 * s), by - int(6 * s)), (bx - int(8 * s), by + int(6 * s)), rgb_to_bgr(FOC_RED), -1)
    elif pose == "focus_desk":
        # Open notebook/focus card + emerald lightbulb spark above head!
        bx_d, by_d = shoulder[0] + int(4 * s), shoulder[1] + int(56 * s)
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(12 * s)), (bx_d - int(22 * s), by_d), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(12 * s)), (bx_d + int(22 * s), by_d), ink, lw, cv2.LINE_AA)
        cv2.rectangle(canvas, (bx_d - int(28 * s), by_d - int(14 * s)), (bx_d + int(28 * s), by_d + int(14 * s)), (255, 255, 255), -1)
        cv2.rectangle(canvas, (bx_d - int(28 * s), by_d - int(14 * s)), (bx_d + int(28 * s), by_d + int(14 * s)), ink, 3)
        cv2.circle(canvas, (head[0], head[1] - int(66 * s)), int(14 * s), rgb_to_bgr(FOC_EMERALD), -1, cv2.LINE_AA)
    elif pose == "phone_away":
        # Pushing phone out to the side with an emerald check
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(54 * s), shoulder[1] + int(52 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(66 * s), shoulder[1] - int(12 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (shoulder[0] + int(72 * s), shoulder[1] - int(28 * s)), int(14 * s), rgb_to_bgr(FOC_EMERALD), -1, cv2.LINE_AA)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(44 * s), shoulder[1] + int(62 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(84 * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(62 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(84 * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    else:  # celebrate_morning
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] - int(60 * s), shoulder[1] - int(54 * s - wave * 0.35)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] + int(60 * s), shoulder[1] - int(54 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (head[0], head[1] - int(68 * s)), int(16 * s), rgb_to_bgr(FOC_AMBER), -1, cv2.LINE_AA)

    # Head (warm light-brown skin + dark hair cap)
    skin_bgr = rgb_to_bgr((234, 190, 152))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(4, int(5 * s)), cv2.LINE_AA)

    # Facial expressions
    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    if pose == "zombie_tired":
        # Sleepy heavy eyelids + dark tired circles!
        cv2.ellipse(canvas, (head[0] - ex_off, ey + int(5 * s)), (int(8 * s), int(4 * s)), 0, 0, 360, rgb_to_bgr((148, 163, 184)), -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0] + ex_off, ey + int(5 * s)), (int(8 * s), int(4 * s)), 0, 0, 360, rgb_to_bgr((148, 163, 184)), -1, cv2.LINE_AA)
        cv2.line(canvas, (head[0] - ex_off - int(6 * s), ey), (head[0] - ex_off + int(6 * s), ey), ink, 3, cv2.LINE_AA)
        cv2.line(canvas, (head[0] + ex_off - int(6 * s), ey), (head[0] + ex_off + int(6 * s), ey), ink, 3, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(24 * s)), (int(11 * s), int(6 * s)), 0, 190, 350, ink, 3, cv2.LINE_AA)
    elif pose == "bed_scroll":
        cv2.circle(canvas, (head[0] - ex_off + int(3 * fdir * s), ey + int(3 * s)), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off + int(3 * fdir * s), ey + int(3 * s)), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.line(canvas, (head[0] - int(9 * s), head[1] + int(20 * s)), (head[0] + int(9 * s), head[1] + int(20 * s)), ink, 3, cv2.LINE_AA)
    else:
        cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        if speaking:
            open_h = int((5 + 4 * abs(math.sin(t * 13.5))) * s)
            cv2.ellipse(canvas, (head[0], head[1] + int(19 * s)), (int(10 * s), open_h), 0, 0, 360, ink, -1, cv2.LINE_AA)
        else:
            cv2.ellipse(canvas, (head[0], head[1] + int(17 * s)), (int(13 * s), int(8 * s)), 0, 10, 170, ink, 3, cv2.LINE_AA)

    # Coach's signature round glasses!
    if st.role == "coach":
        gr = int(12 * s)
        cv2.circle(canvas, (head[0] - ex_off, ey), gr, ink, 3, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), gr, ink, 3, cv2.LINE_AA)
        cv2.line(canvas, (head[0] - ex_off + gr, ey), (head[0] + ex_off - gr, ey), ink, 3, cv2.LINE_AA)

    # Clean auto-sized nameplate pill under feet (zero clipping!)
    lbl_fs = max(16, int(19 * s))
    lbl = render_khmer_bgra(st.name, font_size=lbl_fs, max_width=max(240, int(260 * s)), hex_color="FFFFFF", align="center")
    pill_w = max(int(116 * s), lbl.shape[1] + 28)
    pill_h = max(int(34 * s), lbl.shape[0] + 16)
    px = max(20, min(W - pill_w - 20, cx - pill_w // 2))
    py = fy + int(12 * s)
    badge_bg = FOC_TEAL if st.role == "coach" else FOC_VIOLET
    draw_rounded_box(canvas, px, py, pill_w, pill_h, radius=pill_h // 2, fill_rgb=badge_bg, border_w=0, shadow_alpha=0.10)
    blend_bgra(canvas, lbl, px + (pill_w - lbl.shape[1]) // 2, py + (pill_h - lbl.shape[0]) // 2)


# ==================== SCENE DATA MODELS & LIVE WIDGETS ====================

@dataclass
class EditorialCard:
    x: int
    y: int
    w: int
    h: int
    focus_slot: int
    accent_rgb: Tuple[int, int, int] = FOC_TEAL
    tag: str = ""
    title_km: str = ""
    body_km: str = ""
    metric: str = ""
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class ClockDriftWidget:
    """Scene 3 visual: Animated bedside clock drifting 10:30 PM -> 12:00 AM -> 2:15 AM!"""
    x: int
    y: int
    w: int
    h: int


@dataclass
class DopamineCurveWidget:
    """Scene 4 visual: Cheap Dopamine Spike & Crash vs. Steady Deep Focus Curve!"""
    x: int
    y: int
    w: int
    h: int


@dataclass
class FrictionLadderWidget:
    """Scene 6 visual: 3-Step Progressive Phone Friction Barrier Ladder!"""
    x: int
    y: int
    w: int
    h: int


@dataclass
class FlowArrow:
    x0: int
    y0: int
    x1: int
    y1: int
    focus_slot: int
    color_rgb: Tuple[int, int, int] = FOC_TEAL


@dataclass
class FocusScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = FOC_TEAL
    cards: List[EditorialCard] = field(default_factory=list)
    clock_widget: Optional[ClockDriftWidget] = None
    dopamine_widget: Optional[DopamineCurveWidget] = None
    friction_widget: Optional[FrictionLadderWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[FocusStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—", "→") for ch in s)


def _prepare_header(scene: FocusScene) -> np.ndarray:
    if scene._header_bgra is not None:
        return scene._header_bgra
    im = Image.new("RGBA", (W, 310), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y_cur = SAFE_Y0
    if scene.kicker:
        kf = load_font(20, bold=True)
        tw = int(d.textlength(scene.kicker, font=kf))
        d.rounded_rectangle([SAFE_X0, y_cur, SAFE_X0 + tw + 30, y_cur + 34], radius=17, fill=(*scene.accent_rgb, 240))
        d.text((SAFE_X0 + 15, y_cur + 5), scene.kicker, fill=(255, 255, 255, 255), font=kf)
        y_cur += 42
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="1A2433", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="526272", align="left")
        if y_cur + s_im.height <= im.height:
            im.alpha_composite(s_im, (SAFE_X0, y_cur))
    scene._header_bgra = pil_to_bgra(im)
    return scene._header_bgra


def _prepare_card_content(card: EditorialCard) -> np.ndarray:
    if card._cache_bgra is not None:
        return card._cache_bgra
    im = Image.new("RGBA", (card.w, card.h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = 24
    bottom_reserve = 34 if card.bar_ratio is not None else 12
    accent_hex = f"{card.accent_rgb[0]:02X}{card.accent_rgb[1]:02X}{card.accent_rgb[2]:02X}"

    d.rounded_rectangle([pad, 10, card.w - pad, 16], radius=3, fill=(*card.accent_rgb, 240))
    y_cur = 24

    if card.tag:
        if _is_ascii_latin(card.tag):
            tf = load_font(18, bold=True)
            tw = int(d.textlength(card.tag, font=tf))
            d.rounded_rectangle([pad, y_cur, pad + tw + 22, y_cur + 28], radius=12, fill=(*card.accent_rgb, 36))
            d.text((pad + 11, y_cur + 4), card.tag, fill=(*card.accent_rgb, 255), font=tf)
            row_h = 34
        else:
            tag_im = render_khmer_png(card.tag, font_size=17, max_width=int(card.w * 0.64), hex_color=accent_hex, align="left")
            ph = max(28, tag_im.height + 8)
            d.rounded_rectangle([pad, y_cur, pad + tag_im.width + 22, y_cur + ph], radius=ph // 2, fill=(*card.accent_rgb, 36))
            im.alpha_composite(tag_im, (pad + 11, y_cur + (ph - tag_im.height) // 2))
            row_h = ph + 6

        if card.metric:
            if _is_ascii_latin(card.metric):
                mf = load_font(28, bold=True)
                mw = int(d.textlength(card.metric, font=mf))
                d.text((card.w - pad - mw, y_cur - 3), card.metric, fill=(*card.accent_rgb, 255), font=mf)
            else:
                met_im = render_khmer_png(card.metric, font_size=24, max_width=card.w // 2, hex_color=accent_hex, align="right")
                im.alpha_composite(met_im, (card.w - pad - met_im.width, y_cur + max(0, (row_h - 6 - met_im.height) // 2) - 2))
                row_h = max(row_h, met_im.height + 6)
        y_cur += row_h
    elif card.metric:
        if _is_ascii_latin(card.metric):
            mf = load_font(32, bold=True)
            d.text((pad, y_cur), card.metric, fill=(*card.accent_rgb, 255), font=mf)
            y_cur += 40
        else:
            met_im = render_khmer_png(card.metric, font_size=26, max_width=card.w - pad * 2, hex_color=accent_hex, align="left")
            im.alpha_composite(met_im, (pad, y_cur))
            y_cur += met_im.height + 8

    if card.title_km:
        t_sz = 28 if card.h >= 165 else 24
        t_im = render_khmer_png(card.title_km, font_size=t_sz, max_width=card.w - pad * 2, hex_color="1A2433", align="left")
        im.alpha_composite(t_im, (pad, y_cur))
        y_cur += t_im.height + 6

    if card.body_km:
        avail_h = card.h - bottom_reserve - y_cur
        b_im = render_khmer_png(card.body_km, font_size=22, max_width=card.w - pad * 2, hex_color="475569", align="left")
        if b_im.height > avail_h:
            b_im = render_khmer_png(card.body_km, font_size=19, max_width=card.w - pad * 2, hex_color="475569", align="left")
        if avail_h > 10:
            if b_im.height > avail_h:
                b_im = b_im.crop((0, 0, b_im.width, max(1, avail_h)))
            im.alpha_composite(b_im, (pad, y_cur))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_clock_drift_widget(canvas: np.ndarray, w: ClockDriftWidget, active_slot: int, slot_elapsed: float) -> None:
    """Animated Bedside Time-Warp Clock: 10:30 PM -> 12:00 AM -> 2:15 AM + 1,095 hrs/yr warning."""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(194, 210, 205), border_w=3)
    cx = w.x + w.w // 2
    cy = w.y + 245
    r = 165
    ink = rgb_to_bgr(INK_DARK)

    # Outer clock body
    cv2.circle(canvas, (cx, cy), r, rgb_to_bgr((248, 250, 252)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), r, ink, 5, cv2.LINE_AA)

    # Hour tick marks around clock dial
    for h in range(12):
        ang = math.radians(h * 30 - 90)
        p_in = (int(cx + (r - 18) * math.cos(ang)), int(cy + (r - 18) * math.sin(ang)))
        p_out = (int(cx + (r - 6) * math.cos(ang)), int(cy + (r - 6) * math.sin(ang)))
        cv2.line(canvas, p_in, p_out, rgb_to_bgr((148, 163, 184)), 3 if h % 3 == 0 else 2, cv2.LINE_AA)

    # Sweeping crimson Time-Warp Arc from 10:30 PM (-135 deg) clockwise toward 2:15 AM (-22.5 deg)
    u_prog = ease_out_cubic(min(1.0, slot_elapsed / 1.4))
    if active_slot == 0:
        end_deg = -135 + 45 * u_prog
    elif active_slot == 1:
        end_deg = -90 + 68 * u_prog
    else:
        end_deg = -22

    # OpenCV ellipse angles: 0 deg is 3 o'clock, -90 is 12 o'clock
    cv2.ellipse(canvas, (cx, cy), (r - 24, r - 24), 0, -135, int(end_deg), rgb_to_bgr(FOC_RED), 14, cv2.LINE_AA)
    if active_slot >= 2:
        # Clean emerald Sleep Recovery target slice on left side (-220 to -135)
        cv2.ellipse(canvas, (cx, cy), (r - 24, r - 24), 0, -210, -135, rgb_to_bgr(FOC_EMERALD), 12, cv2.LINE_AA)

    # Animated hour & minute hands
    h_rad = math.radians(end_deg)
    m_rad = math.radians(-90 + (end_deg + 135) * 8.0)
    cv2.line(canvas, (cx, cy), (int(cx + 88 * math.cos(h_rad)), int(cy + 88 * math.sin(h_rad))), ink, 7, cv2.LINE_AA)
    cv2.line(canvas, (cx, cy), (int(cx + 122 * math.cos(m_rad)), int(cy + 122 * math.sin(m_rad))), rgb_to_bgr(FOC_RED), 4, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 9, ink, -1, cv2.LINE_AA)

    # Time & label pill below clock dial
    time_txt = "10:30 PM — សុំតែ ៥ នាទី" if active_slot == 0 else ("12:00 AM → 2:15 AM (បាត់ដំណេក!)" if active_slot == 1 else "3 ម៉ោង/ថ្ងៃ = 1,095 ម៉ោង/ឆ្នាំ!")
    t_col = FOC_BLUE if active_slot == 0 else (FOC_RED if active_slot == 1 else FOC_EMERALD)
    draw_rounded_box(canvas, w.x + 60, w.y + 444, w.w - 120, 74, radius=18, fill_rgb=(241, 245, 249), border_rgb=t_col, border_w=3, shadow_alpha=0.05)
    t_im = render_khmer_bgra(time_txt, font_size=26, max_width=w.w - 150, hex_color=f"{t_col[0]:02X}{t_col[1]:02X}{t_col[2]:02X}", align="center")
    blend_bgra(canvas, t_im, cx - t_im.shape[1] // 2, w.y + 444 + (74 - t_im.shape[0]) // 2)

    sub_txt = "ទូរស័ព្ទបញ្ចេញ Blue Light បំផ្លាញអ័រម៉ូន Melatonin — ខួរក្បាលលែងងងុយគេង!"
    sub_im = render_khmer_bgra(sub_txt, font_size=21, max_width=w.w - 96, hex_color="526272", align="center")
    blend_bgra(canvas, sub_im, cx - sub_im.shape[1] // 2, w.y + 538)


def draw_dopamine_curve_widget(canvas: np.ndarray, g: DopamineCurveWidget, active_slot: int, local_t: float) -> None:
    """Animated Dopamine Waveform: Violet Spike & Crash below baseline vs Emerald Steady Deep Focus!"""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(194, 210, 205), border_w=3)
    px0, py0 = g.x + 96, g.y + 82
    px1, py1 = g.x + g.w - 44, g.y + g.h - 76
    ink = rgb_to_bgr(INK_DARK)
    grid = rgb_to_bgr((220, 230, 226))
    y_base = int(py1 - 0.35 * (py1 - py0))

    for frac in (0.0, 0.35, 0.70, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    # Highlight neutral baseline
    cv2.line(canvas, (px0, y_base), (px1, y_base), rgb_to_bgr((148, 163, 184)), 2, cv2.LINE_AA)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    # Top Legend pills
    leg_bad = render_khmer_bgra("● ដូប៉ាមីនថោក (អូសអេក្រង់)", font_size=20, max_width=320, hex_color="7C3AED", align="left")
    blend_bgra(canvas, leg_bad, px0 + 8, g.y + 20)
    if active_slot >= 2:
        leg_ok = render_khmer_bgra("● ផ្តោតអារម្មណ៍ជ្រៅ (Deep Focus)", font_size=20, max_width=340, hex_color="059669", align="left")
        blend_bgra(canvas, leg_ok, px0 + 340, g.y + 20)

    # Baseline Khmer label on Y-axis
    base_lbl = render_khmer_bgra("ធម្មតា", font_size=18, max_width=90, hex_color="526272", align="right")
    blend_bgra(canvas, base_lbl, px0 - base_lbl.shape[1] - 10, y_base - base_lbl.shape[0] // 2)

    # Violet Spike -> Crimson Crash below baseline!
    bad_pts = [(0.0, 0.35), (0.18, 0.94), (0.36, 0.88), (0.56, 0.14), (0.82, 0.08), (1.0, 0.10)]
    reveal = min(1.0, (local_t + 0.4) / 2.2) if active_slot == 0 else 1.0
    b_px = [(int(px0 + u * (px1 - px0)), int(py1 - v * (py1 - py0))) for u, v in bad_pts]
    n_seg = len(b_px) - 1
    draw_u = reveal * n_seg
    for i in range(n_seg):
        if draw_u <= i:
            break
        frac = min(1.0, draw_u - i)
        pa = b_px[i]
        pb = (int(pa[0] + (b_px[i + 1][0] - pa[0]) * frac), int(pa[1] + (b_px[i + 1][1] - pa[1]) * frac))
        col = FOC_RED if i >= 2 else FOC_VIOLET
        cv2.line(canvas, pa, pb, rgb_to_bgr(col), 7, cv2.LINE_AA)
        cv2.circle(canvas, pa, 8, rgb_to_bgr(col), -1, cv2.LINE_AA)

    if active_slot >= 1:
        c_pt = b_px[3]
        cv2.circle(canvas, c_pt, 16, rgb_to_bgr(FOC_RED), 4, cv2.LINE_AA)
        crash_im = render_khmer_bgra("ធ្លាក់ចុះ → ធុញការងារ/សៀវភៅ", font_size=19, max_width=320, hex_color="DC2626", align="left")
        blend_bgra(canvas, crash_im, c_pt[0] + 24, c_pt[1] - 48)

    if active_slot >= 2:
        good_pts = [(0.0, 0.35), (0.25, 0.44), (0.55, 0.56), (0.80, 0.66), (1.0, 0.74)]
        g_px = [(int(px0 + u * (px1 - px0)), int(py1 - v * (py1 - py0))) for u, v in good_pts]
        for i in range(len(g_px) - 1):
            cv2.line(canvas, g_px[i], g_px[i + 1], rgb_to_bgr(FOC_EMERALD), 6, cv2.LINE_AA)
            cv2.circle(canvas, g_px[i + 1], 7, rgb_to_bgr(FOC_EMERALD), -1, cv2.LINE_AA)
        ok_im = render_khmer_bgra("ថាមពលស្ថិរភាពពេញថ្ងៃ!", font_size=20, max_width=260, hex_color="059669", align="right")
        blend_bgra(canvas, ok_im, g_px[-1][0] - ok_im.shape[1] - 6, g_px[-1][1] - 46)

    for lbl, u in [("ចាប់ផ្តើម", 0.04), ("១០ នាទី", 0.36), ("៦០ នាទី", 0.68), ("បញ្ចប់", 0.94)]:
        im = render_khmer_bgra(lbl, font_size=20, max_width=140, hex_color="526272", align="center")
        blend_bgra(canvas, im, int(px0 + u * (px1 - px0) - im.shape[1] // 2), py1 + 14)


def draw_friction_ladder_widget(canvas: np.ndarray, f: FrictionLadderWidget, active_slot: int) -> None:
    """3-Step Progressive Phone-Friction Stack lighting up step by step!"""
    draw_rounded_box(canvas, f.x, f.y, f.w, f.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(194, 210, 205), border_w=3)
    steps = [
        (0, FOC_BLUE, "របាំងទី ១៖ បិទ Notification & លាក់អែប", "លុបសញ្ញាអូសចេញពីអេក្រង់មុខ", f.y + 42),
        (1, FOC_VIOLET, "របាំងទី ២៖ អេក្រង់សខ្មៅ (9:30 PM)", "កាត់ភាពទាក់ទាញភ្នែក 80% ពេលយប់", f.y + 234),
        (2, FOC_EMERALD, "របាំងទី ៣៖ សាកទូរស័ព្ទឆ្ងាយគ្រែ 3m", "ប្រើនាឡិការោទ៍ធម្មតាដាស់ពេលព្រឹក!", f.y + 426),
    ]
    bw, bh = f.w - 64, 152
    bx = f.x + 32
    for slot, col, title, sub, sy in steps:
        is_act = active_slot == slot
        is_rev = active_slot >= slot
        fill_c = col if is_act else (tuple(int(c * 0.25 + 255 * 0.75) for c in col) if is_rev else (238, 243, 241))
        draw_rounded_box(
            canvas, bx, sy, bw, bh, radius=20, fill_rgb=fill_c,
            border_rgb=col if is_rev else (194, 210, 205), border_w=4 if is_act else 2,
            shadow_alpha=0.14 if is_act else 0.05, glow_rgb=col if is_act else None, glow_strength=0.85 if is_act else 0.0,
        )
        t_hex = "FFFFFF" if is_act else "1A2433"
        s_hex = "F1F5F9" if is_act else "475569"
        t_im = render_khmer_bgra(title, font_size=24, max_width=bw - 36, hex_color=t_hex, align="center")
        s_im = render_khmer_bgra(sub, font_size=20, max_width=bw - 36, hex_color=s_hex, align="center")
        tot_h = t_im.shape[0] + 10 + s_im.shape[0]
        y0 = sy + (bh - tot_h) // 2
        blend_bgra(canvas, t_im, bx + (bw - t_im.shape[1]) // 2, y0)
        blend_bgra(canvas, s_im, bx + (bw - s_im.shape[1]) // 2, y0 + t_im.shape[0] + 10)
        if slot < 2:
            ax = f.x + f.w // 2
            cv2.arrowedLine(canvas, (ax, sy + bh + 6), (ax, sy + bh + 34), rgb_to_bgr(col if is_rev else (180, 195, 190)), 4, cv2.LINE_AA, tipLength=0.35)


def draw_focus_scene(
    frame: np.ndarray,
    scene: FocusScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    active_slot = 0
    active_voice = "vichea"
    slot_elapsed = local_t
    for item in focus_timeline:
        if item["local_start"] <= local_t <= item["local_end"]:
            active_slot = int(item["focus_slot"])
            active_voice = str(item.get("voice", "vichea"))
            slot_elapsed = max(0.0, local_t - float(item["local_start"]))
            break
    else:
        if focus_timeline:
            active_slot = int(focus_timeline[-1]["focus_slot"])
            active_voice = str(focus_timeline[-1].get("voice", "vichea"))

    enter_u = ease_out_cubic(min(1.0, local_t / 0.42))
    alpha_scene = (1.0 - exit_progress) * enter_u
    slide_y = int((1.0 - enter_u) * 26 - exit_progress * 34)

    # 1. Header
    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, slide_y, alpha_scene)

    # 2. Optional Live Focus & Sleep Widgets
    if scene.clock_widget is not None and exit_progress < 0.7:
        draw_clock_drift_widget(frame, scene.clock_widget, active_slot, slot_elapsed)
    if scene.dopamine_widget is not None and exit_progress < 0.7:
        draw_dopamine_curve_widget(frame, scene.dopamine_widget, active_slot, local_t)
    if scene.friction_widget is not None and exit_progress < 0.7:
        draw_friction_ladder_widget(frame, scene.friction_widget, active_slot)

    # 3. Animated Flow Arrows
    for arr in scene.arrows:
        if active_slot >= arr.focus_slot:
            prog = ease_out_cubic(min(1.0, (slot_elapsed if active_slot == arr.focus_slot else 1.0) / 0.55))
            ex = int(arr.x0 + (arr.x1 - arr.x0) * prog)
            ey = int(arr.y0 + (arr.y1 - arr.y0) * prog)
            cv2.arrowedLine(frame, (arr.x0, arr.y0), (ex, ey), rgb_to_bgr(arr.color_rgb), 6, cv2.LINE_AA, tipLength=0.14)

    # 4. Editorial Cards (100% voice-synced active highlight!)
    for card in scene.cards:
        is_active = (card.focus_slot == active_slot) or (card.focus_slot < 0)
        is_revealed = active_slot >= card.focus_slot
        card_alpha = alpha_scene * (1.0 if is_active else (0.72 if is_revealed else 0.34))
        if card_alpha <= 0.02:
            continue
        dy = slide_y + (0 if is_revealed else 10)
        border_col = card.accent_rgb if is_active else (194, 210, 205)
        draw_rounded_box(
            frame, card.x, card.y + dy, card.w, card.h, radius=22,
            fill_rgb=CARD_CREAM if is_active else CARD_TINT,
            border_rgb=border_col, border_w=4 if is_active else 2,
            shadow_alpha=0.14 if is_active else 0.06,
            glow_rgb=card.accent_rgb if is_active else None,
            glow_strength=0.85 if is_active else 0.0,
        )
        content = _prepare_card_content(card)
        blend_bgra(frame, content, card.x, card.y + dy, card_alpha)

        if card.bar_ratio is not None:
            bx0, by0 = card.x + 24, card.y + dy + card.h - 26
            bw = card.w - 48
            cv2.rectangle(frame, (bx0, by0), (bx0 + bw, by0 + 12), rgb_to_bgr((218, 228, 224)), -1)
            fill_u = ease_out_cubic(min(1.0, (slot_elapsed if is_active else (1.0 if is_revealed else 0.0)) / 0.85))
            fw = int(bw * card.bar_ratio * fill_u)
            if fw > 2:
                cv2.rectangle(frame, (bx0, by0), (bx0 + fw, by0 + 12), rgb_to_bgr(card.accent_rgb), -1)

    # 5. Expressive Hand-Inked Focus Cast
    if exit_progress < 0.75:
        for st in scene.stickmen:
            is_speaking = (st.role == active_voice) and (local_t > 0.15)
            draw_focus_stickman(frame, st, global_t, active_slot, speaking=is_speaking)
