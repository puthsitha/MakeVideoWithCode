"""
Personal YouTube Season 1 — Topic 1: Warm Editorial Finance Studio Engine (1920x1080 @ 30fps)
Distinct Personal-Channel Visual Identity:
  - Warm Ivory-Cream Editorial Paper & Ledger Studio (#F7F2E7 -> #EAE2D0) with subtle warm
    ledger dot-grid, soft desk-lamp radial glow, and crisp forest-ink editorial framing
  - Expressive Hand-Inked Finance Stickman Cast (`FinanceStickman`):
      * 'SOKHA'  (Pastel-Blue Shirt / Casual Worker)
      * 'MENTOR' (Forest-Emerald Tie & Round Glasses / Financial Coach)
      * Voice-synced emotional pose switching, gesturing, props (phone/QR, coffee, noodles, jars)
  - Crisp Editorial Paper Cards (`EditorialCard`) with soft drop shadows & voice-synced golden focus glow
  - Animated Live Widgets: Filling 3-Jar Meters (`JarWidget`), Salary Drain Line Graph (`DrainGraphWidget`),
    Budget Bar Charts (`BudgetBar`), and Progressive Flow Arrows (`FlowArrow`)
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

# Warm Editorial Finance Palette (RGB)
PAPER_TOP = (248, 244, 234)      # #F8F4EA warm ivory paper
PAPER_BOT = (234, 226, 208)      # #EAE2D0 subtle parchment ledger
CARD_CREAM = (255, 253, 248)     # #FFFDF8 crisp card surface
CARD_TINT = (245, 239, 226)      # #F5EFE2 soft warm tray
INK_DARK = (24, 40, 34)          # #182822 deep forest charcoal ink
INK_MUTED = (92, 110, 102)       # #5C6E66 editorial slate caption

FIN_EMERALD = (5, 150, 105)      # #059669 wealth / savings emerald
FIN_GOLD = (217, 119, 6)         # #D97706 antique payday gold
FIN_BLUE = (37, 99, 235)         # #2563EB needs / essentials blue
FIN_CRIMSON = (220, 38, 38)      # #DC2626 danger / leak crimson
FIN_PLUM = (124, 58, 237)        # #7C3AED habit / lifestyle accent
FIN_TEAL = (13, 148, 136)        # #0D9488 calm protection teal
FIN_SKY = (125, 185, 235)        # Sokha pastel-blue shirt accent


def rgb_to_bgr(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
    return (int(c[2]), int(c[1]), int(c[0]))


def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4 * u * u * u if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2


def ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1 = 1.35
    c3 = c1 + 1.0
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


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


_KHMER_BGRA_CACHE: Dict[str, np.ndarray] = {}


def render_khmer_png(
    text: str,
    font_size: int = 38,
    max_width: int = 1480,
    hex_color: str = "182822",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"fin|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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


def render_khmer_bgra(
    text: str,
    font_size: int = 38,
    max_width: int = 1480,
    hex_color: str = "182822",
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
            text=text,
            font_size=font_size,
            max_width=max_width,
            hex_color=hex_color,
            align=align,
            shadow=shadow,
            font_name=font_name,
            stroke_width=stroke_width,
            stroke_hex=stroke_hex,
        )
    )
    _KHMER_BGRA_CACHE[key] = arr
    return arr


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    rgba = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    return cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)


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
    radius: int = 22,
    fill_rgb: Tuple[int, int, int] = CARD_CREAM,
    border_rgb: Tuple[int, int, int] = (205, 196, 178),
    border_w: int = 2,
    shadow_alpha: float = 0.12,
    glow_rgb: Optional[Tuple[int, int, int]] = None,
    glow_strength: float = 0.0,
) -> None:
    """Fast editorial paper card with soft warm drop shadow and optional active-focus glow."""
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
            a = int(min(220, glow_strength * (55 if step == 14 else (95 if step == 9 else 145))))
            d.rounded_rectangle(
                [ox - step, oy - step, ox + w + step, oy + h + step],
                radius=radius + step // 2,
                outline=(*glow_rgb, a),
                width=4,
            )

    if shadow_alpha > 0.01:
        sa = int(255 * shadow_alpha)
        d.rounded_rectangle([ox + 5, oy + 8, ox + w + 5, oy + h + 8], radius=radius, fill=(28, 38, 32, sa))

    d.rounded_rectangle(
        [ox, oy, ox + w, oy + h],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255) if border_w > 0 else None,
        width=border_w,
    )
    blend_bgra(canvas, pil_to_bgra(im), bx0, by0, 1.0)


class FinanceBackdrop:
    """Pre-rendered warm ivory parchment & subtle ledger dot-grid backdrop (~40fps render speed)."""

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        top = np.array(PAPER_TOP, dtype=np.float32)
        bot = np.array(PAPER_BOT, dtype=np.float32)
        rgb = np.broadcast_to(top * (1.0 - yy[..., None]) + bot * yy[..., None], (H, W, 3)).copy()

        # Subtle warm radial studio desk glow from top-center
        dist = np.hypot((xx - 0.50) * 1.15, (yy - 0.32) * 1.35)
        glow = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
        rgb[:, :, 0] += glow * 9.0
        rgb[:, :, 1] += glow * 7.0
        rgb[:, :, 2] += glow * 3.0

        # Gentle archival paper grain
        rng = np.random.default_rng(2026)
        grain = rng.normal(0.0, 2.2, (H, W, 1)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Clean subtle editorial ledger dot-grid inside studio frame
        dot_bgr = rgb_to_bgr((196, 186, 168))
        for gy in range(72, H - 40, 48):
            for gx in range(72, W - 40, 48):
                cv2.circle(bgr, (gx, gy), 1, dot_bgr, -1)

        # Soft subtle floor baseline near bottom safe edge
        cv2.line(bgr, (140, 965), (W - 140, 965), rgb_to_bgr((212, 202, 182)), 2, cv2.LINE_AA)
        self.base_bgr = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        # Subtle breathing accent aura bar along far-left studio margin (outside safe text, subtle editorial bookmark)
        pulse = 0.5 + 0.5 * math.sin(t * 1.6)
        c = rgb_to_bgr(accent_rgb)
        bar_h = int(160 + 24 * pulse)
        y0 = 110
        cv2.line(frame, (86, y0), (86, y0 + bar_h), c, 5, cv2.LINE_AA)
        return frame


# ==================== EXPRESSIVE HAND-INKED FINANCE STICKMAN ====================

@dataclass
class FinanceStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "sokha"          # "sokha" (pastel-blue shirt) or "mentor" (emerald tie + glasses)
    default_pose: str = "wave"   # wave | flex | shocked | explain | point_right | point_left | celebrate | sad_noodles
    poses_by_slot: Dict[int, str] = field(default_factory=dict)
    facing: int = 1              # 1 right, -1 left


def draw_finance_stickman(
    canvas: np.ndarray,
    st: FinanceStickman,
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
    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(54 * s), int(11 * s)), 0, 0, 360, rgb_to_bgr((208, 198, 180)), -1, cv2.LINE_AA)

    bob = math.sin(t * (5.5 if speaking else 2.2)) * (4.0 if speaking else 2.0) * s
    hip = (cx, int(fy - 108 * s + bob * 0.4))
    shoulder = (cx + int(4 * fdir * s), int(fy - 212 * s + bob))
    head = (shoulder[0] + int(3 * fdir * s), int(shoulder[1] - 58 * s))
    hr = int(42 * s)

    # Legs
    cv2.line(canvas, hip, (cx - int(22 * s), int(fy - 52 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx - int(22 * s), int(fy - 52 * s)), (cx - int(30 * s), fy), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, hip, (cx + int(22 * s), int(fy - 52 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx + int(22 * s), int(fy - 52 * s)), (cx + int(30 * s), fy), ink, lw, cv2.LINE_AA)

    # Torso jacket/shirt block (gives rich DEMIC-meets-editorial charm!)
    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + int(6 * s)
    shirt_rgb = FIN_SKY if st.role == "sokha" else (235, 248, 242)
    pts_torso = np.array([
        [shoulder[0] - int(26 * s), torso_top],
        [shoulder[0] + int(26 * s), torso_top],
        [hip[0] + int(22 * s), torso_bot],
        [hip[0] - int(22 * s), torso_bot],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(shirt_rgb), cv2.LINE_AA)
    cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)

    # Mentor emerald tie OR Sokha collar line
    if st.role == "mentor":
        tie = np.array([
            [shoulder[0], torso_top + int(6 * s)],
            [shoulder[0] + int(9 * s), torso_top + int(56 * s)],
            [shoulder[0], torso_top + int(78 * s)],
            [shoulder[0] - int(9 * s), torso_top + int(56 * s)],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [tie], rgb_to_bgr(FIN_EMERALD), cv2.LINE_AA)
        cv2.polylines(canvas, [tie], True, ink, 2, cv2.LINE_AA)
    else:
        cv2.line(canvas, (shoulder[0], torso_top + int(4 * s)), (hip[0], torso_bot - int(6 * s)), ink, 2, cv2.LINE_AA)

    # Arms based on pose
    wave_ang = math.sin(t * 6.5) * 14 * s
    if pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(46 * s), shoulder[1] + int(68 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(88 * s), shoulder[1] - int(14 * s + wave_ang * 0.4)), ink, lw, cv2.LINE_AA)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(46 * s), shoulder[1] + int(68 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(88 * s), shoulder[1] - int(14 * s + wave_ang * 0.4)), ink, lw, cv2.LINE_AA)
    elif pose == "celebrate":
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(8 * s)), (shoulder[0] - int(62 * s), shoulder[1] - int(58 * s - wave_ang * 0.4)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(8 * s)), (shoulder[0] + int(62 * s), shoulder[1] - int(58 * s + wave_ang * 0.4)), ink, lw, cv2.LINE_AA)
    elif pose == "shocked":
        # Hands up near cheeks in shock!
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(10 * s)), (head[0] - int(46 * s), head[1] + int(10 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(10 * s)), (head[0] + int(46 * s), head[1] + int(10 * s)), ink, lw, cv2.LINE_AA)
    elif pose == "flex":
        # Holding green cash fan in right hand!
        hand_r = (shoulder[0] + int(76 * s), shoulder[1] - int(28 * s + wave_ang * 0.3))
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(58 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(10 * s)), hand_r, ink, lw, cv2.LINE_AA)
        for ang, dx, dy in ((-22, -16, -24), (0, 0, -32), (22, 16, -24)):
            bx = int(hand_r[0] + dx * s)
            by = int(hand_r[1] + dy * s)
            bw_c, bh_c = int(20 * s), int(12 * s)
            cv2.rectangle(canvas, (bx - bw_c, by - bh_c), (bx + bw_c, by + bh_c), rgb_to_bgr((16, 185, 129)), -1)
            cv2.rectangle(canvas, (bx - bw_c, by - bh_c), (bx + bw_c, by + bh_c), ink, 2)
            cv2.circle(canvas, (bx, by), max(3, int(5 * s)), rgb_to_bgr((209, 250, 229)), -1, cv2.LINE_AA)
    elif pose == "sad_noodles":
        # Slumped shoulders holding steaming instant noodle bowl with chopsticks!
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(14 * s)), (shoulder[0] - int(22 * s), shoulder[1] + int(68 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(14 * s)), (shoulder[0] + int(26 * s), shoulder[1] + int(68 * s)), ink, lw, cv2.LINE_AA)
        bx_n, by_n = shoulder[0] + int(2 * s), shoulder[1] + int(64 * s)
        # Golden wavy noodles mound on top of bowl
        for off_x in (-16, -6, 4, 14):
            cv2.ellipse(canvas, (bx_n + int(off_x * s), by_n - int(3 * s)), (int(8 * s), int(6 * s)), 0, 180, 360, rgb_to_bgr((245, 190, 66)), max(3, int(4 * s)), cv2.LINE_AA)
        # Chopsticks poking diagonally
        cv2.line(canvas, (bx_n + int(6 * s), by_n - int(4 * s)), (bx_n + int(34 * s), by_n - int(34 * s)), rgb_to_bgr((139, 90, 43)), max(2, int(3 * s)), cv2.LINE_AA)
        cv2.line(canvas, (bx_n + int(12 * s), by_n - int(2 * s)), (bx_n + int(42 * s), by_n - int(28 * s)), rgb_to_bgr((139, 90, 43)), max(2, int(3 * s)), cv2.LINE_AA)
        # Bowl body
        cv2.ellipse(canvas, (bx_n, by_n), (int(36 * s), int(20 * s)), 0, 0, 180, rgb_to_bgr((254, 243, 199)), -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (bx_n, by_n), (int(36 * s), int(20 * s)), 0, 0, 180, ink, 3, cv2.LINE_AA)
        cv2.line(canvas, (bx_n - int(36 * s), by_n), (bx_n + int(36 * s), by_n), ink, 3, cv2.LINE_AA)
    else:  # explain / wave
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(48 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(64 * s), shoulder[1] - int(20 * s + wave_ang * 0.45)), ink, lw, cv2.LINE_AA)

    # Head (warm light-brown skin fill + crisp ink outline + hair cap)
    skin_bgr = rgb_to_bgr((232, 186, 144))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(4, int(5 * s)), cv2.LINE_AA)

    # Facial features
    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    if pose == "shocked":
        cv2.circle(canvas, (head[0] - ex_off, ey), int(8 * s), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(8 * s), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] - ex_off, ey), int(3 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(3 * s), ink, -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(21 * s)), (int(11 * s), int(13 * s)), 0, 0, 360, rgb_to_bgr(FIN_CRIMSON), -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(21 * s)), (int(11 * s), int(13 * s)), 0, 0, 360, ink, 2, cv2.LINE_AA)
    elif pose == "sad_noodles":
        cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        # Cute blue comic tear drop
        cv2.circle(canvas, (head[0] + ex_off + int(6 * s), ey + int(12 * s)), int(5 * s), rgb_to_bgr((56, 189, 248)), -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(24 * s)), (int(11 * s), int(6 * s)), 0, 190, 350, ink, 3, cv2.LINE_AA)
    else:
        cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        if speaking:
            open_h = int((5 + 4 * abs(math.sin(t * 14.0))) * s)
            cv2.ellipse(canvas, (head[0], head[1] + int(19 * s)), (int(11 * s), open_h), 0, 0, 360, ink, -1, cv2.LINE_AA)
        else:
            cv2.ellipse(canvas, (head[0], head[1] + int(17 * s)), (int(13 * s), int(8 * s)), 0, 10, 170, ink, 3, cv2.LINE_AA)

    # Mentor's signature round glasses!
    if st.role == "mentor":
        gr = int(12 * s)
        cv2.circle(canvas, (head[0] - ex_off, ey), gr, ink, 3, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), gr, ink, 3, cv2.LINE_AA)
        cv2.line(canvas, (head[0] - ex_off + gr, ey), (head[0] + ex_off - gr, ey), ink, 3, cv2.LINE_AA)

    # Clean nameplate pill under feet (auto-sized to tight Khmer text bbox — never clips!)
    lbl_fs = max(16, int(19 * s))
    lbl = render_khmer_bgra(st.name, font_size=lbl_fs, max_width=max(240, int(260 * s)), hex_color="FFFFFF", align="center")
    pill_w = max(int(116 * s), lbl.shape[1] + 28)
    pill_h = max(int(34 * s), lbl.shape[0] + 16)
    px = max(20, min(W - pill_w - 20, cx - pill_w // 2))
    py = fy + int(12 * s)
    badge_bg = FIN_EMERALD if st.role == "mentor" else FIN_BLUE
    draw_rounded_box(canvas, px, py, pill_w, pill_h, radius=pill_h // 2, fill_rgb=badge_bg, border_w=0, shadow_alpha=0.10)
    blend_bgra(canvas, lbl, px + (pill_w - lbl.shape[1]) // 2, py + (pill_h - lbl.shape[0]) // 2)


# ==================== SCENE DATA MODELS ====================

@dataclass
class EditorialCard:
    x: int
    y: int
    w: int
    h: int
    focus_slot: int
    accent_rgb: Tuple[int, int, int] = FIN_EMERALD
    tag: str = ""
    title_km: str = ""
    body_km: str = ""
    metric: str = ""
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class JarWidget:
    x: int
    y: int
    w: int
    h: int
    focus_slot: int
    percent: float
    color_rgb: Tuple[int, int, int]
    label_km: str
    amount_str: str
    locked: bool = False


@dataclass
class DrainGraphWidget:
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
    color_rgb: Tuple[int, int, int] = FIN_GOLD


@dataclass
class FinanceScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = FIN_EMERALD
    cards: List[EditorialCard] = field(default_factory=list)
    jars: List[JarWidget] = field(default_factory=list)
    graph: Optional[DrainGraphWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[FinanceStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _prepare_header(scene: FinanceScene) -> np.ndarray:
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
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="182822", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 2
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="5C6E66", align="left")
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

    # Top accent stripe
    d.rounded_rectangle([pad, 10, card.w - pad, 16], radius=3, fill=(*card.accent_rgb, 240))
    y_cur = 24

    accent_hex = f"{card.accent_rgb[0]:02X}{card.accent_rgb[1]:02X}{card.accent_rgb[2]:02X}"

    def _is_ascii_latin(s: str) -> bool:
        return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)

    if card.tag:
        if _is_ascii_latin(card.tag):
            tf = load_font(18, bold=True)
            tw = int(d.textlength(card.tag, font=tf))
            d.rounded_rectangle([pad, y_cur, pad + tw + 22, y_cur + 28], radius=12, fill=(*card.accent_rgb, 36))
            d.text((pad + 11, y_cur + 4), card.tag, fill=(*card.accent_rgb, 255), font=tf)
            row_h = 34
        else:
            tag_im = render_khmer_png(card.tag, font_size=17, max_width=card.w // 2, hex_color=accent_hex, align="left")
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
        t_im = render_khmer_png(card.title_km, font_size=t_sz, max_width=card.w - pad * 2, hex_color="182822", align="left")
        im.alpha_composite(t_im, (pad, y_cur))
        y_cur += t_im.height + 4

    if card.body_km:
        avail_h = card.h - bottom_reserve - y_cur
        b_im = render_khmer_png(card.body_km, font_size=22, max_width=card.w - pad * 2, hex_color="4B5D55", align="left")
        if b_im.height > avail_h:
            b_im = render_khmer_png(card.body_km, font_size=19, max_width=card.w - pad * 2, hex_color="4B5D55", align="left")
        if avail_h > 10:
            if b_im.height > avail_h:
                b_im = b_im.crop((0, 0, b_im.width, max(1, avail_h)))
            im.alpha_composite(b_im, (pad, y_cur))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_jar_widget(canvas: np.ndarray, jar: JarWidget, active: bool, progress: float, t: float) -> None:
    glow = 0.9 if active else 0.0
    draw_rounded_box(
        canvas, jar.x, jar.y, jar.w, jar.h, radius=24,
        fill_rgb=CARD_CREAM, border_rgb=jar.color_rgb if active else (200, 192, 174),
        border_w=4 if active else 2, glow_rgb=jar.color_rgb, glow_strength=glow,
    )
    # Glass jar silhouette inside card
    jx, jy = jar.x + jar.w // 2 - 78, jar.y + 114
    jw, jh = 156, 206
    ink = rgb_to_bgr(INK_DARK)
    # Lid
    cv2.rectangle(canvas, (jx + 20, jy - 18), (jx + jw - 20, jy), rgb_to_bgr((210, 198, 178)), -1)
    cv2.rectangle(canvas, (jx + 20, jy - 18), (jx + jw - 20, jy), ink, 3)
    # Glass body
    cv2.rectangle(canvas, (jx, jy), (jx + jw, jy + jh), rgb_to_bgr((246, 249, 250)), -1)
    # Animated coin/liquid fill!
    fill_h = int((jh - 12) * jar.percent * ease_out_cubic(progress))
    if fill_h > 4:
        fy0 = jy + jh - 6 - fill_h
        cv2.rectangle(canvas, (jx + 6, fy0), (jx + jw - 6, jy + jh - 6), rgb_to_bgr(jar.color_rgb), -1)
        # Cute coin stripes inside fill
        for cy in range(jy + jh - 22, fy0 + 8, -22):
            cv2.line(canvas, (jx + 16, cy), (jx + jw - 16, cy), (255, 255, 255), 2, cv2.LINE_AA)
    cv2.rectangle(canvas, (jx, jy), (jx + jw, jy + jh), ink, 4)

    # Padlock badge neatly on jar body top-right corner so it never collides with title
    if jar.locked:
        lx, ly = jx + jw - 12, jy + 16
        cv2.circle(canvas, (lx, ly - 10), 11, rgb_to_bgr(FIN_GOLD), 4, cv2.LINE_AA)
        cv2.rectangle(canvas, (lx - 15, ly - 8), (lx + 15, ly + 16), rgb_to_bgr(FIN_GOLD), -1)
        cv2.rectangle(canvas, (lx - 15, ly - 8), (lx + 15, ly + 16), ink, 2)

    # Amount / Percentage header + Khmer label below jar
    p_bgra = render_khmer_bgra(
        jar.amount_str, font_size=32, max_width=jar.w - 24,
        hex_color=f"{jar.color_rgb[0]:02X}{jar.color_rgb[1]:02X}{jar.color_rgb[2]:02X}", align="center",
    )
    blend_bgra(canvas, p_bgra, jar.x + (jar.w - p_bgra.shape[1]) // 2, jar.y + 18)

    l_bgra = render_khmer_bgra(jar.label_km, font_size=23, max_width=jar.w - 28, hex_color="182822", align="center")
    blend_bgra(canvas, l_bgra, jar.x + (jar.w - l_bgra.shape[1]) // 2, jy + jh + 16)


def draw_drain_graph(canvas: np.ndarray, g: DrainGraphWidget, active_slot: int, local_t: float) -> None:
    """Animated Day 1 -> Day 28 Salary Drain Graph (Crimson drop vs Emerald 50/30/20 steady curve!)."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(195, 186, 168), border_w=3)
    px0, py0 = g.x + 102, g.y + 82
    px1, py1 = g.x + g.w - 44, g.y + g.h - 76
    ink = rgb_to_bgr(INK_DARK)
    grid = rgb_to_bgr((226, 218, 204))

    for frac, ylbl in ((0.0, "0%"), (0.25, "25%"), (0.50, "50%"), (0.75, "75%"), (1.0, "100%")):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
        cv2.putText(canvas, ylbl, (g.x + 26, yy + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.58, rgb_to_bgr(INK_MUTED), 2, cv2.LINE_AA)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    # Top legend pills inside graph
    leg_red = render_khmer_bgra("● ចាយតាមអារម្មណ៍", font_size=21, max_width=280, hex_color="DC2626", align="left")
    blend_bgra(canvas, leg_red, px0 + 8, g.y + 20)
    if active_slot >= 2:
        leg_grn = render_khmer_bgra("● ក្បួន ៥០/៣០/២០", font_size=21, max_width=280, hex_color="059669", align="left")
        blend_bgra(canvas, leg_grn, px0 + 280, g.y + 20)

    # Crimson drain curve (Day 1 = 100%, Day 5 = 48%, Day 12 = 12%, Day 25 = 1%)
    drain_pts = [(0.0, 0.96), (0.18, 0.48), (0.43, 0.12), (0.72, 0.04), (1.0, 0.01)]
    reveal = min(1.0, (local_t + 0.4) / 2.2) if active_slot == 0 else 1.0
    pts_px = [(int(px0 + u * (px1 - px0)), int(py1 - v * (py1 - py0))) for u, v in drain_pts]
    n_seg = len(pts_px) - 1
    draw_u = reveal * n_seg
    for i in range(n_seg):
        if draw_u <= i:
            break
        frac = min(1.0, draw_u - i)
        p_a = pts_px[i]
        p_b = (int(p_a[0] + (pts_px[i + 1][0] - p_a[0]) * frac), int(p_a[1] + (pts_px[i + 1][1] - p_a[1]) * frac))
        cv2.line(canvas, p_a, p_b, rgb_to_bgr(FIN_CRIMSON), 7, cv2.LINE_AA)
        cv2.circle(canvas, p_a, 8, rgb_to_bgr(FIN_CRIMSON), -1, cv2.LINE_AA)

    # Highlight Day 12 Danger Zone on slot >= 1
    if active_slot >= 1:
        d12 = pts_px[2]
        cv2.circle(canvas, d12, 18, rgb_to_bgr(FIN_CRIMSON), 4, cv2.LINE_AA)
        cv2.circle(canvas, d12, 9, rgb_to_bgr(FIN_CRIMSON), -1, cv2.LINE_AA)
        warn_im = render_khmer_bgra("ថ្ងៃទី ១២: <20%", font_size=21, max_width=210, hex_color="DC2626", align="left")
        blend_bgra(canvas, warn_im, d12[0] + 18, d12[1] - 42)

    # Show healthy Emerald 50/30/20 curve on slot >= 2!
    if active_slot >= 2:
        good_pts = [(0.0, 0.96), (0.20, 0.56), (0.50, 0.40), (0.80, 0.28), (1.0, 0.22)]
        g_px = [(int(px0 + u * (px1 - px0)), int(py1 - v * (py1 - py0))) for u, v in good_pts]
        for i in range(len(g_px) - 1):
            cv2.line(canvas, g_px[i], g_px[i + 1], rgb_to_bgr(FIN_EMERALD), 6, cv2.LINE_AA)
            cv2.circle(canvas, g_px[i + 1], 7, rgb_to_bgr(FIN_EMERALD), -1, cv2.LINE_AA)
        ok_im = render_khmer_bgra("សល់សន្សំ 20%+", font_size=21, max_width=210, hex_color="059669", align="right")
        blend_bgra(canvas, ok_im, g_px[-1][0] - ok_im.shape[1] - 10, g_px[-1][1] - 66)

    # Crisp X-axis Khmer day labels
    for lbl, u in [("ថ្ងៃទី ១", 0.02), ("ថ្ងៃទី ៥", 0.20), ("ថ្ងៃទី ១២", 0.45), ("ថ្ងៃទី ២៥", 0.92)]:
        im = render_khmer_bgra(lbl, font_size=21, max_width=130, hex_color="5C6E66", align="center")
        blend_bgra(canvas, im, int(px0 + u * (px1 - px0) - im.shape[1] // 2), py1 + 14)


def draw_finance_scene(
    frame: np.ndarray,
    scene: FinanceScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    active_slot = 0
    active_voice = "sokha"
    slot_elapsed = local_t
    for item in focus_timeline:
        if item["local_start"] <= local_t <= item["local_end"]:
            active_slot = int(item["focus_slot"])
            active_voice = str(item.get("voice", "sokha"))
            slot_elapsed = max(0.0, local_t - float(item["local_start"]))
            break
    else:
        if focus_timeline:
            active_slot = int(focus_timeline[-1]["focus_slot"])
            active_voice = str(focus_timeline[-1].get("voice", "sokha"))

    enter_u = ease_out_cubic(min(1.0, local_t / 0.42))
    alpha_scene = (1.0 - exit_progress) * enter_u
    slide_y = int((1.0 - enter_u) * 28 - exit_progress * 36)

    # 1. Header
    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, slide_y, alpha_scene)

    # 2. Optional Salary Drain Graph
    if scene.graph is not None and exit_progress < 0.7:
        draw_drain_graph(frame, scene.graph, active_slot, local_t)

    # 3. Animated Flow Arrows
    for arr in scene.arrows:
        if active_slot >= arr.focus_slot:
            prog = ease_out_cubic(min(1.0, (slot_elapsed if active_slot == arr.focus_slot else 1.0) / 0.55))
            ex = int(arr.x0 + (arr.x1 - arr.x0) * prog)
            ey = int(arr.y0 + (arr.y1 - arr.y0) * prog)
            cv2.arrowedLine(frame, (arr.x0, arr.y0), (ex, ey), rgb_to_bgr(arr.color_rgb), 6, cv2.LINE_AA, tipLength=0.14)

    # 4. Editorial Cards (100% voice-synced active highlight!)
    for idx, card in enumerate(scene.cards):
        is_active = (card.focus_slot == active_slot) or (card.focus_slot < 0)
        is_revealed = active_slot >= card.focus_slot
        card_alpha = alpha_scene * (1.0 if is_active else (0.72 if is_revealed else 0.34))
        if card_alpha <= 0.02:
            continue
        dy = slide_y + (0 if is_revealed else 10)
        border_col = card.accent_rgb if is_active else (205, 196, 178)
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

        # Animated progress bar inside card if bar_ratio is set
        if card.bar_ratio is not None:
            bx0, by0 = card.x + 26, card.y + dy + card.h - 26
            bw = card.w - 52
            cv2.rectangle(frame, (bx0, by0), (bx0 + bw, by0 + 12), rgb_to_bgr((226, 218, 204)), -1)
            fill_u = ease_out_cubic(min(1.0, (slot_elapsed if is_active else (1.0 if is_revealed else 0.0)) / 0.85))
            fw = int(bw * card.bar_ratio * fill_u)
            if fw > 2:
                cv2.rectangle(frame, (bx0, by0), (bx0 + fw, by0 + 12), rgb_to_bgr(card.accent_rgb), -1)

    # 5. Animated Filling 3-Jar Meters
    for jar in scene.jars:
        is_active = jar.focus_slot == active_slot
        is_revealed = active_slot >= jar.focus_slot
        prog = min(1.0, slot_elapsed / 1.1) if is_active else (1.0 if is_revealed else 0.08)
        draw_jar_widget(frame, jar, is_active, prog, global_t)

    # 6. Hand-Inked Finance Stickmen (mouth animates when their voice is speaking!)
    if exit_progress < 0.75:
        for st in scene.stickmen:
            is_speaking = (st.role == active_voice) and (local_t > 0.15)
            draw_finance_stickman(frame, st, global_t, active_slot, speaking=is_speaking)
