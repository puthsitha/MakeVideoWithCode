"""
Personal YouTube Season 1 — Topic 6: Cool Alabaster-Silver & Architectural Slate-Mist Studio Engine (1920x1080 @ 30fps)
Distinct Personal-Channel Visual Identity (differentiated from Topics 1–5):
  - Architectural Alabaster-Silver Paper (#F4F6FA -> #E3E8F1) with crisp hairline blueprint
    cross-marks & Slate-Charcoal ink (#18202C)
  - Expressive Hand-Inked Cast (`WealthDualStickman`):
      * 'DARA'  (តារា — Flashy Magenta Jacket + Gold Watch / Status Spender)
      * 'SOKHA' (សុខា — Deep Vault Navy Minimalist Shirt / Quiet Wealth Builder)
      * Poses: flex_phone, debt_sweat, calm_sip, stealth_shield, point_left, point_right, explain_calm, celebrate_freedom
  - 3 Custom Live Animated Wealth Psychology Widgets:
      * `IcebergNetWorthWidget` (Above-Water Logos vs Below-Water -$15,000 Debt or +$60,000 Stealth Assets)
      * `TenYearWealthDivergenceWidget` (Same $1,000/mo Salary over 10 Years: Status Debt vs $60,000+ Assets)
      * `AssetVsLiabilitySwapWidget` (3-Row Swap Matrix from Looking Rich -> Being Rich)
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

# Cool Alabaster-Silver & Architectural Slate-Mist Palette (RGB)
PAPER_TOP = (244, 246, 250)       # #F4F6FA crisp alabaster silver
PAPER_BOT = (227, 232, 241)       # #E3E8F1 architectural slate mist
CARD_WHITE = (255, 255, 255)      # #FFFFFF crisp editorial card
CARD_TINT = (237, 241, 248)       # #EDF1F8 muted slate card
INK_SLATE = (24, 32, 44)          # #18202C deep slate ink
INK_MUTED = (90, 102, 120)        # #5A6678 architectural caption slate

VAULT_NAVY = (30, 58, 95)         # #1E3A5F quiet vault navy
CHAMPAGNE_GOLD = (184, 134, 11)   # #B8860B subtle wealth champagne gold
FLASHY_MAGENTA = (194, 24, 91)    # #C2185B flashy status magenta
REAL_EMERALD = (15, 118, 110)     # #0F766E deep emerald-teal assets
ALERT_CRIMSON = (220, 38, 38)     # #DC2626 hidden debt crimson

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
    hex_color: str = "18202C",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"wealth6|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    hex_color: str = "18202C",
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
    fill_rgb: Tuple[int, int, int] = CARD_WHITE,
    border_rgb: Tuple[int, int, int] = (203, 212, 226),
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
        d.rounded_rectangle([ox + 5, oy + 8, ox + w + 5, oy + h + 8], radius=radius, fill=(24, 32, 44, sa))

    d.rounded_rectangle(
        [ox, oy, ox + w, oy + h],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255) if border_w > 0 else None,
        width=border_w,
    )
    blend_bgra(canvas, pil_to_bgra(im), bx0, by0, 1.0)


class AlabasterVaultBackdrop:
    """Pre-rendered cool alabaster-silver & architectural slate-mist studio with faint vault crosshairs."""

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        top = np.array(PAPER_TOP, dtype=np.float32)
        bot = np.array(PAPER_BOT, dtype=np.float32)
        rgb = np.broadcast_to(top * (1.0 - yy[..., None]) + bot * yy[..., None], (H, W, 3)).copy()

        # Subtle cool daylight sheen upper-right
        g1 = np.clip(1.0 - np.hypot((xx - 0.65) * 1.1, (yy - 0.18) * 1.3), 0.0, 1.0) ** 2.2
        rgb[:, :, 0] += g1 * 4.0
        rgb[:, :, 1] += g1 * 5.0
        rgb[:, :, 2] += g1 * 8.0

        rng = np.random.default_rng(6062)
        grain = rng.normal(0.0, 1.8, (H, W, 1)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Subtle architectural `+` crosshairs spaced sparsely
        cross_bgr = rgb_to_bgr((208, 216, 228))
        for gx in range(200, W - 160, 140):
            for gy in range(140, H - 100, 140):
                cv2.line(bgr, (gx - 5, gy), (gx + 5, gy), cross_bgr, 1, cv2.LINE_AA)
                cv2.line(bgr, (gx, gy - 5), (gx, gy + 5), cross_bgr, 1, cv2.LINE_AA)

        # Architectural corner bracket accent top-right
        br_bgr = rgb_to_bgr((186, 198, 214))
        cv2.line(bgr, (W - 140, 108), (W - 86, 108), br_bgr, 3, cv2.LINE_AA)
        cv2.line(bgr, (W - 86, 108), (W - 86, 162), br_bgr, 3, cv2.LINE_AA)

        # Slate floor baseline near bottom safe edge
        cv2.line(bgr, (140, 962), (W - 140, 962), rgb_to_bgr((192, 202, 216)), 2, cv2.LINE_AA)
        self.base_bgr = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        pulse = 0.5 + 0.5 * math.sin(t * 1.5)
        bar_h = int(152 + 20 * pulse)
        cv2.line(frame, (86, 108), (86, 108 + bar_h), rgb_to_bgr(accent_rgb), 5, cv2.LINE_AA)
        return frame


# ==================== EXPRESSIVE HAND-INKED CAST ====================

@dataclass
class WealthDualStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "sokha"          # "dara" (flashy magenta jacket + gold watch) or "sokha" (vault navy minimalist shirt)
    default_pose: str = "explain_calm"
    poses_by_slot: Dict[int, str] = field(default_factory=dict)
    facing: int = 1              # 1 right, -1 left


def draw_wealth_dual_stickman(
    canvas: np.ndarray,
    st: WealthDualStickman,
    t: float,
    active_slot: int,
    speaking: bool = False,
) -> None:
    pose = st.poses_by_slot.get(active_slot, st.default_pose)
    s = st.scale
    cx, fy = st.x, st.foot_y
    fdir = st.facing
    ink = rgb_to_bgr(INK_SLATE)
    lw = max(4, int(round(7 * s)))

    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(52 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((196, 204, 218)), -1, cv2.LINE_AA)

    bob = math.sin(t * (5.2 if speaking else 2.0)) * (3.2 if speaking else 1.7) * s
    hip = (cx, int(fy - 106 * s + bob * 0.4))
    shoulder = (cx + int(3 * fdir * s), int(fy - 208 * s + bob))
    head = (shoulder[0] + int(2 * fdir * s), int(shoulder[1] - 58 * s))
    hr = int(42 * s)

    # Legs
    cv2.line(canvas, hip, (cx - int(20 * s), int(fy - 50 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx - int(20 * s), int(fy - 50 * s)), (cx - int(28 * s), fy), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, hip, (cx + int(20 * s), int(fy - 50 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx + int(20 * s), int(fy - 50 * s)), (cx + int(28 * s), fy), ink, lw, cv2.LINE_AA)

    # Torso outfit: Dara flashy magenta jacket + gold zipper/watch vs Sokha calm navy minimalist shirt
    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + int(8 * s)
    if st.role == "dara":
        pts_torso = np.array([
            [shoulder[0] - int(27 * s), torso_top],
            [shoulder[0] + int(27 * s), torso_top],
            [hip[0] + int(24 * s), torso_bot],
            [hip[0] - int(24 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(FLASHY_MAGENTA), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        # Flashy gold chain V
        cv2.line(canvas, (shoulder[0] - int(11 * s), torso_top + int(4 * s)), (shoulder[0], torso_top + int(28 * s)), rgb_to_bgr(CHAMPAGNE_GOLD), 3, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(11 * s), torso_top + int(4 * s)), (shoulder[0], torso_top + int(28 * s)), rgb_to_bgr(CHAMPAGNE_GOLD), 3, cv2.LINE_AA)
    else:
        pts_torso = np.array([
            [shoulder[0] - int(26 * s), torso_top],
            [shoulder[0] + int(26 * s), torso_top],
            [hip[0] + int(23 * s), torso_bot],
            [hip[0] - int(23 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(VAULT_NAVY), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0], torso_top + int(2 * s)), (shoulder[0], torso_top + int(26 * s)), (240, 244, 248), 2, cv2.LINE_AA)

    # Arms & Props by Pose
    wave = math.sin(t * 5.6) * 11 * s
    if pose == "flex_phone":
        hand_p = (shoulder[0] + int(52 * fdir * s), shoulder[1] - int(8 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_p, ink, lw, cv2.LINE_AA)
        # Flashy gold-trim smartphone
        pw, ph = int(15 * s), int(27 * s)
        cv2.rectangle(canvas, (hand_p[0] - pw, hand_p[1] - ph), (hand_p[0] + pw, hand_p[1] + int(8 * s)), rgb_to_bgr(CHAMPAGNE_GOLD), -1)
        cv2.rectangle(canvas, (hand_p[0] - pw + 3, hand_p[1] - ph + 4), (hand_p[0] + pw - 3, hand_p[1] + int(4 * s)), rgb_to_bgr(INK_SLATE), -1)
        # Gold wrist band
        cv2.circle(canvas, (hand_p[0] - int(10 * fdir * s), hand_p[1] + int(6 * s)), int(6 * s), rgb_to_bgr(CHAMPAGNE_GOLD), -1, cv2.LINE_AA)
    elif pose == "debt_sweat":
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(10 * s)), (head[0] - int(46 * s), head[1] + int(8 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(10 * s)), (head[0] + int(46 * s), head[1] + int(8 * s)), ink, lw, cv2.LINE_AA)
        # Red bill slip hovering near hand
        bx = head[0] + int(52 * fdir * s)
        cv2.rectangle(canvas, (bx - int(13 * s), shoulder[1] - int(18 * s)), (bx + int(13 * s), shoulder[1] + int(32 * s)), (255, 255, 255), -1)
        cv2.rectangle(canvas, (bx - int(13 * s), shoulder[1] - int(18 * s)), (bx + int(13 * s), shoulder[1] + int(32 * s)), rgb_to_bgr(ALERT_CRIMSON), 2)
    elif pose == "stealth_shield":
        hand_s = (shoulder[0] + int(62 * fdir * s), shoulder[1] - int(10 * s + wave * 0.25))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(42 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_s, ink, lw, cv2.LINE_AA)
        # Emerald vault shield badge
        cv2.circle(canvas, (hand_s[0], hand_s[1] - int(16 * s)), int(17 * s), rgb_to_bgr(REAL_EMERALD), -1, cv2.LINE_AA)
        cv2.circle(canvas, (hand_s[0], hand_s[1] - int(16 * s)), int(17 * s), ink, 2, cv2.LINE_AA)
    elif pose == "calm_sip":
        hand_c = (shoulder[0] + int(52 * fdir * s), shoulder[1] + int(8 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_c, ink, lw, cv2.LINE_AA)
        mw, mh = int(14 * s), int(18 * s)
        cv2.rectangle(canvas, (hand_c[0] - mw, hand_c[1] - mh), (hand_c[0] + mw, hand_c[1] + mh // 2), rgb_to_bgr(REAL_EMERALD), -1)
        cv2.rectangle(canvas, (hand_c[0] - mw, hand_c[1] - mh), (hand_c[0] + mw, hand_c[1] + mh // 2), ink, 2)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(44 * s), shoulder[1] + int(60 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(82 * s), shoulder[1] - int(12 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(60 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(82 * s), shoulder[1] - int(12 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "celebrate_freedom":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] - int(58 * s), shoulder[1] - int(52 * s - wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] + int(58 * s), shoulder[1] - int(52 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (head[0], head[1] - int(68 * s)), int(16 * s), rgb_to_bgr(CHAMPAGNE_GOLD), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0], head[1] - int(68 * s)), int(16 * s), ink, 2, cv2.LINE_AA)
    else:  # explain_calm
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * fdir * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(60 * fdir * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)

    # Head
    skin_bgr = rgb_to_bgr((236, 194, 156))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(4, int(5 * s)), cv2.LINE_AA)

    # Facial features
    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    if pose == "debt_sweat":
        cv2.circle(canvas, (head[0] - ex_off, ey), int(7 * s), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(7 * s), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] - ex_off, ey), int(3 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(3 * s), ink, -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(21 * s)), (int(11 * s), int(11 * s)), 0, 0, 360, rgb_to_bgr(ALERT_CRIMSON), -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(21 * s)), (int(11 * s), int(11 * s)), 0, 0, 360, ink, 2, cv2.LINE_AA)
    else:
        cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        if speaking:
            open_h = int((5 + 4 * abs(math.sin(t * 13.0))) * s)
            cv2.ellipse(canvas, (head[0], head[1] + int(19 * s)), (int(10 * s), open_h), 0, 0, 360, ink, -1, cv2.LINE_AA)
        else:
            cv2.ellipse(canvas, (head[0], head[1] + int(17 * s)), (int(13 * s), int(8 * s)), 0, 10, 170, ink, 3, cv2.LINE_AA)

    # Auto-sized Khmer nameplate pill
    lbl_fs = max(16, int(19 * s))
    lbl = render_khmer_bgra(st.name, font_size=lbl_fs, max_width=max(240, int(260 * s)), hex_color="FFFFFF", align="center")
    pill_w = max(int(116 * s), lbl.shape[1] + 28)
    pill_h = max(int(34 * s), lbl.shape[0] + 16)
    px = max(20, min(W - pill_w - 20, cx - pill_w // 2))
    py = fy + int(12 * s)
    badge_bg = FLASHY_MAGENTA if st.role == "dara" else REAL_EMERALD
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
    accent_rgb: Tuple[int, int, int] = VAULT_NAVY
    tag: str = ""
    title_km: str = ""
    body_km: str = ""
    metric: str = ""
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class IcebergNetWorthWidget:
    """Scene 3 visual: Waterline Iceberg comparing Above-Water Logos vs Below-Water Debt / Real Assets."""
    x: int
    y: int
    w: int
    h: int


@dataclass
class TenYearWealthDivergenceWidget:
    """Scene 5 visual: 10-Year Dual-Line Divergence on Identical $1,000/mo Salary."""
    x: int
    y: int
    w: int
    h: int


@dataclass
class AssetVsLiabilitySwapWidget:
    """Scene 7 visual: 3-Row Swap Matrix from Looking Rich -> Being Rich."""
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
    color_rgb: Tuple[int, int, int] = VAULT_NAVY


@dataclass
class WealthScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = VAULT_NAVY
    cards: List[EditorialCard] = field(default_factory=list)
    iceberg_widget: Optional[IcebergNetWorthWidget] = None
    divergence_widget: Optional[TenYearWealthDivergenceWidget] = None
    swap_widget: Optional[AssetVsLiabilitySwapWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[WealthDualStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: WealthScene) -> np.ndarray:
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
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="18202C", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="5A6678", align="left")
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
            tag_im = render_khmer_png(card.tag, font_size=17, max_width=int(card.w * 0.56), hex_color=accent_hex, align="left")
            ph = max(28, tag_im.height + 8)
            d.rounded_rectangle([pad, y_cur, pad + tag_im.width + 22, y_cur + ph], radius=ph // 2, fill=(*card.accent_rgb, 36))
            im.alpha_composite(tag_im, (pad + 11, y_cur + (ph - tag_im.height) // 2))
            row_h = ph + 6

        if card.metric:
            if _is_ascii_latin(card.metric):
                mf = load_font(27, bold=True)
                mw = int(d.textlength(card.metric, font=mf))
                d.text((card.w - pad - mw, y_cur - 2), card.metric, fill=(*card.accent_rgb, 255), font=mf)
            else:
                met_im = render_khmer_png(card.metric, font_size=23, max_width=int(card.w * 0.42), hex_color=accent_hex, align="right")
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
        t_im = render_khmer_png(card.title_km, font_size=t_sz, max_width=card.w - pad * 2, hex_color="18202C", align="left")
        im.alpha_composite(t_im, (pad, y_cur))
        y_cur += t_im.height + 6

    if card.body_km:
        avail_h = card.h - bottom_reserve - y_cur
        b_im = render_khmer_png(card.body_km, font_size=22, max_width=card.w - pad * 2, hex_color="4B586B", align="left")
        if b_im.height > avail_h:
            b_im = render_khmer_png(card.body_km, font_size=19, max_width=card.w - pad * 2, hex_color="4B586B", align="left")
        if avail_h > 10:
            if b_im.height > avail_h:
                b_im = b_im.crop((0, 0, b_im.width, max(1, avail_h)))
            im.alpha_composite(b_im, (pad, y_cur))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_iceberg_widget(canvas: np.ndarray, w: IcebergNetWorthWidget, active_slot: int, t: float) -> None:
    """Waterline Iceberg separating Above-Water Logos vs Below-Water Debt / Stealth Wealth Vault."""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_WHITE, border_rgb=(203, 212, 226), border_w=3)
    cx = w.x + w.w // 2
    ink = rgb_to_bgr(INK_SLATE)

    hdr = render_khmer_bgra("ភ្នំទឹកកកនៃទ្រព្យ៖ អ្វីដែលភ្នែកឃើញ (២០%) vs ការពិតក្រោមទឹក (៨០%)", font_size=21, max_width=w.w - 60, hex_color="18202C", align="center")
    blend_bgra(canvas, hdr, cx - hdr.shape[1] // 2, w.y + 22)

    # Underwater zone shaded rectangle
    water_y = w.y + 230
    bot_y = w.y + 576
    cv2.rectangle(canvas, (w.x + 28, water_y), (w.x + w.w - 28, bot_y), rgb_to_bgr((226, 238, 248)), -1)

    # Wavy animated waterline
    wave_pts = []
    for px in range(w.x + 28, w.x + w.w - 24, 14):
        wy = int(water_y + 4 * math.sin(t * 2.5 + px * 0.04))
        wave_pts.append([px, wy])
    cv2.polylines(canvas, [np.array(wave_pts, dtype=np.int32)], False, rgb_to_bgr(VAULT_NAVY), 4, cv2.LINE_AA)

    # Iceberg triangle tip (above water) + massive submerged polygon (below water)
    tip_pts = np.array([[cx, w.y + 84], [cx + 156, water_y], [cx - 156, water_y]], dtype=np.int32)
    cv2.fillPoly(canvas, [tip_pts], rgb_to_bgr((253, 240, 246)), cv2.LINE_AA)
    cv2.polylines(canvas, [tip_pts], True, rgb_to_bgr(FLASHY_MAGENTA), 3, cv2.LINE_AA)

    top_lbl = render_khmer_bgra("ទូរស័ព្ទថ្មី • ប្រ៊េន • ឡាន", font_size=18, max_width=250, hex_color="C2185B", align="center")
    blend_bgra(canvas, top_lbl, cx - top_lbl.shape[1] // 2, w.y + 184)

    # Left submerged box (Slot 1 highlights Hidden Debt); Right submerged box (Slot 2 highlights Real Assets!)
    box_w, box_h = 330, 260
    lx, rx = w.x + 56, w.x + w.w - 56 - box_w
    by = water_y + 42

    is_debt = active_slot == 1
    draw_rounded_box(
        canvas, lx, by, box_w, box_h, radius=20,
        fill_rgb=(255, 245, 245) if is_debt else (244, 248, 252),
        border_rgb=ALERT_CRIMSON if is_debt else (188, 200, 214), border_w=4 if is_debt else 2,
        shadow_alpha=0.10, glow_rgb=ALERT_CRIMSON if is_debt else None, glow_strength=0.8 if is_debt else 0.0,
    )
    l1 = render_khmer_bgra("សម្បកក្រៅ (-$15,000+)", font_size=21, max_width=300, hex_color="DC2626", align="center")
    l2 = render_khmer_bgra("• បំណុលបង់រំលស់ប្រចាំខែ\n• គ្មានប្រាក់បម្រុងបន្ទាន់\n• ស្ត្រេសស្ងាត់ៗរាល់ចុងខែ", font_size=18, max_width=294, hex_color="4B586B", align="left")
    blend_bgra(canvas, l1, lx + (box_w - l1.shape[1]) // 2, by + 26)
    blend_bgra(canvas, l2, lx + 20, by + 84)

    is_real = active_slot >= 2
    draw_rounded_box(
        canvas, rx, by, box_w, box_h, radius=20,
        fill_rgb=(236, 251, 248) if is_real else (244, 248, 252),
        border_rgb=REAL_EMERALD if is_real else (188, 200, 214), border_w=4 if is_real else 2,
        shadow_alpha=0.10, glow_rgb=REAL_EMERALD if is_real else None, glow_strength=0.85 if is_real else 0.0,
    )
    r1 = render_khmer_bgra("អ្នកមានពិត (+$60,000+)", font_size=21, max_width=300, hex_color="0F766E", align="center")
    r2 = render_khmer_bgra("• មូលនិធិបម្រុង ៦ ខែពេញ\n• ដីធ្លី ភាគហ៊ុន & ចំណូល\n• សន្តិភាពផ្លូវចិត្តរាល់ថ្ងៃ", font_size=18, max_width=294, hex_color="18202C", align="left")
    blend_bgra(canvas, r1, rx + (box_w - r1.shape[1]) // 2, by + 26)
    blend_bgra(canvas, r2, rx + 20, by + 84)

    cv2.rectangle(canvas, (w.x + 28, water_y), (w.x + w.w - 28, bot_y), ink, 2)


def draw_ten_year_divergence(canvas: np.ndarray, g: TenYearWealthDivergenceWidget, active_slot: int, slot_elapsed: float) -> None:
    """Animated 10-Year Dual-Line Divergence on Identical $1,000/mo Salary."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_WHITE, border_rgb=(203, 212, 226), border_w=3)
    px0, py0 = g.x + 76, g.y + 112
    px1, py1 = g.x + g.w - 54, g.y + g.h - 100
    ink = rgb_to_bgr(INK_SLATE)
    grid = rgb_to_bgr((222, 228, 238))

    hdr = render_khmer_bgra("ប្រាក់ខែ $1,000/ខែ ដូចគ្នា — លទ្ធផល ១០ ឆ្នាំក្រោយខុសគ្នាដាច់!", font_size=21, max_width=g.w - 70, hex_color="18202C", align="center")
    blend_bgra(canvas, hdr, g.x + (g.w - hdr.shape[1]) // 2, g.y + 24)

    for frac in (0.25, 0.50, 0.75, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    for xf, lbl in [(0.04, "ឆ្នាំ ០"), (0.35, "ឆ្នាំ ៣"), (0.67, "ឆ្នាំ ៦"), (0.95, "ឆ្នាំ ១០")]:
        lx = int(px0 + xf * (px1 - px0))
        cv2.line(canvas, (lx, py1 - 5), (lx, py1 + 6), ink, 2)
        lim = render_khmer_bgra(lbl, font_size=19, max_width=110, hex_color="5A6678", align="center")
        blend_bgra(canvas, lim, lx - lim.shape[1] // 2, py1 + 14)

    steps = 80
    # Curve A: Flashy spender stagnates / dips slightly into debt (clamped >= 0.08)
    if active_slot >= 1:
        u_a = ease_out_cubic(min(1.0, slot_elapsed / 0.85)) if active_slot == 1 else 1.0
        pts_a = []
        for i in range(steps + 1):
            s = i / steps
            if s > u_a:
                break
            val = max(0.08, min(0.88, 0.22 - 0.12 * s + 0.04 * math.sin(s * 12.0)))
            pts_a.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
        if len(pts_a) >= 2:
            cv2.polylines(canvas, [np.array(pts_a, dtype=np.int32)], False, rgb_to_bgr(FLASHY_MAGENTA), 6, cv2.LINE_AA)
            if u_a > 0.90:
                end_a = render_khmer_bgra("-$5K បំណុល", font_size=19, max_width=150, hex_color="C2185B", align="right")
                blend_bgra(canvas, end_a, pts_a[-1][0] - end_a.shape[1] - 6, pts_a[-1][1] - 32)

    # Curve B: Quietly Rich ($350/mo compounding to $60,000+ capped cleanly at val=0.86)
    if active_slot >= 2:
        u_b = ease_out_cubic(min(1.0, slot_elapsed / 0.95))
        pts_b = []
        for i in range(steps + 1):
            s = i / steps
            if s > u_b:
                break
            val = max(0.08, min(0.88, 0.22 + 0.64 * (s ** 1.35)))
            pts_b.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
        if len(pts_b) >= 2:
            cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, rgb_to_bgr(REAL_EMERALD), 7, cv2.LINE_AA)
            if u_b > 0.90:
                cv2.circle(canvas, tuple(pts_b[-1]), 10, rgb_to_bgr(REAL_EMERALD), -1, cv2.LINE_AA)
                end_b = render_khmer_bgra("+$60,000+!", font_size=22, max_width=160, hex_color="0F766E", align="right")
                blend_bgra(canvas, end_b, pts_b[-1][0] - end_b.shape[1] - 12, pts_b[-1][1] - 36)

    # Legend pills parked cleanly in upper-left space (s = 0.03..0.52 where both curves are < 0.45)
    leg_x = px0 + 22
    draw_rounded_box(canvas, leg_x, py0 + 6, 330, 42, radius=12, fill_rgb=(254, 242, 247), border_rgb=FLASHY_MAGENTA, border_w=2, shadow_alpha=0.04)
    leg_a = render_khmer_bgra("សម្បកក្រៅ៖ ចាយអួត & បង់រំលស់", font_size=16, max_width=310, hex_color="C2185B", align="center")
    blend_bgra(canvas, leg_a, leg_x + (330 - leg_a.shape[1]) // 2, py0 + 6 + (42 - leg_a.shape[0]) // 2)

    draw_rounded_box(canvas, leg_x, py0 + 54, 330, 42, radius=12, fill_rgb=(236, 251, 248), border_rgb=REAL_EMERALD, border_w=2, shadow_alpha=0.04)
    leg_b = render_khmer_bgra("អ្នកមានពិត៖ សន្សំ $350/ខែ → $60K+", font_size=16, max_width=310, hex_color="0F766E", align="center")
    blend_bgra(canvas, leg_b, leg_x + (330 - leg_b.shape[1]) // 2, py0 + 54 + (42 - leg_b.shape[0]) // 2)


def draw_asset_swap_matrix(canvas: np.ndarray, m: AssetVsLiabilitySwapWidget, active_slot: int) -> None:
    """3-Row Swap Matrix from Looking Rich -> Being Rich lighting up progressively."""
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=24, fill_rgb=CARD_WHITE, border_rgb=(203, 212, 226), border_w=3)
    rows = [
        (0, FLASHY_MAGENTA, "បង់រំលស់របស់ហ៊ឺហា", "ទិញតែពេលមានលុយសុទ្ធ", "NO DEBT"),
        (1, CHAMPAGNE_GOLD, "ចាយសល់ប៉ុន្មានទើបសន្សំ", "កាត់សន្សំទុកមុនចាយ", "AUTO SAVE"),
        (2, REAL_EMERALD, "ទិញសម្ភារៈធ្លាក់តម្លៃ", "សាងមូលនិធិ + ទ្រព្យចំណូល", "NET WORTH"),
    ]
    rw, rh = m.w - 64, 148
    rx = m.x + 32
    for slot, col, old_txt, new_txt, badge_txt in rows:
        sy = m.y + 38 + slot * 192
        is_act = active_slot == slot
        is_rev = active_slot >= slot
        fill_c = (255, 255, 255) if is_act else ((242, 246, 252) if is_rev else (232, 237, 245))
        draw_rounded_box(
            canvas, rx, sy, rw, rh, radius=20, fill_rgb=fill_c,
            border_rgb=col if is_rev else (203, 212, 226), border_w=4 if is_act else 2,
            shadow_alpha=0.14 if is_act else 0.05, glow_rgb=col if is_act else None, glow_strength=0.85 if is_act else 0.0,
        )
        r_im = render_khmer_bgra(old_txt, font_size=21, max_width=235, hex_color="DC2626", align="left")
        b_im = render_khmer_bgra(new_txt, font_size=21, max_width=235, hex_color="0F766E" if is_rev else "5A6678", align="left")
        g_im = render_khmer_bgra(badge_txt, font_size=17, max_width=155, hex_color="FFFFFF", align="center")

        blend_bgra(canvas, r_im, rx + 20, sy + (rh - r_im.shape[0]) // 2)
        cv2.arrowedLine(canvas, (rx + 266, sy + rh // 2), (rx + 306, sy + rh // 2), rgb_to_bgr(col), 4, cv2.LINE_AA, tipLength=0.35)
        blend_bgra(canvas, b_im, rx + 318, sy + (rh - b_im.shape[0]) // 2)

        px_g = rx + rw - 178
        draw_rounded_box(canvas, px_g, sy + (rh - 52) // 2, 160, 52, radius=14, fill_rgb=col if is_rev else (164, 174, 188), border_w=0, shadow_alpha=0.06)
        blend_bgra(canvas, g_im, px_g + (160 - g_im.shape[1]) // 2, sy + (rh - g_im.shape[0]) // 2)


def draw_wealth_scene(
    frame: np.ndarray,
    scene: WealthScene,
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
    slide_y = int((1.0 - enter_u) * 26 - exit_progress * 34)

    # 1. Header
    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, slide_y, alpha_scene)

    # 2. Optional Live Widgets
    if scene.iceberg_widget is not None and exit_progress < 0.7:
        draw_iceberg_widget(frame, scene.iceberg_widget, active_slot, global_t)
    if scene.divergence_widget is not None and exit_progress < 0.7:
        draw_ten_year_divergence(frame, scene.divergence_widget, active_slot, slot_elapsed)
    if scene.swap_widget is not None and exit_progress < 0.7:
        draw_asset_swap_matrix(frame, scene.swap_widget, active_slot)

    # 3. Animated Flow Arrows
    for arr in scene.arrows:
        if active_slot >= arr.focus_slot:
            prog = ease_out_cubic(min(1.0, (slot_elapsed if active_slot == arr.focus_slot else 1.0) / 0.55))
            ex = int(arr.x0 + (arr.x1 - arr.x0) * prog)
            ey = int(arr.y0 + (arr.y1 - arr.y0) * prog)
            cv2.arrowedLine(frame, (arr.x0, arr.y0), (ex, ey), rgb_to_bgr(arr.color_rgb), 6, cv2.LINE_AA, tipLength=0.14)

    # 4. Editorial Cards (100% voice-synced active highlight)
    for card in scene.cards:
        is_active = (card.focus_slot == active_slot) or (card.focus_slot < 0)
        is_revealed = active_slot >= card.focus_slot
        card_alpha = alpha_scene * (1.0 if is_active else (0.72 if is_revealed else 0.34))
        if card_alpha <= 0.02:
            continue
        dy = slide_y + (0 if is_revealed else 10)
        border_col = card.accent_rgb if is_active else (203, 212, 226)
        draw_rounded_box(
            frame, card.x, card.y + dy, card.w, card.h, radius=22,
            fill_rgb=CARD_WHITE if is_active else CARD_TINT,
            border_rgb=border_col, border_w=4 if is_active else 2,
            shadow_alpha=0.14 if is_active else 0.06,
            glow_rgb=card.accent_rgb if is_active else None,
            glow_strength=0.85 if is_active else 0.0,
        )
        content = _prepare_card_content(card)
        blend_bgra(frame, content, card.x, card.y + dy, card_alpha)

        if card.bar_ratio is not None:
            bx0, by0 = card.x + 24, card.y + dy + card.h - 24
            bw_max = card.w - 48
            cv2.rectangle(frame, (bx0, by0), (bx0 + bw_max, by0 + 10), rgb_to_bgr((214, 222, 234)), -1)
            fill_u = ease_out_cubic(min(1.0, slot_elapsed / 0.8)) if is_active else (1.0 if is_revealed else 0.15)
            cv2.rectangle(frame, (bx0, by0), (bx0 + int(bw_max * card.bar_ratio * fill_u), by0 + 10), rgb_to_bgr(card.accent_rgb), -1)

    # 5. Expressive Dual Hosts (`តារា` & `សុខា`)
    for st in scene.stickmen:
        is_spk = st.role == active_voice
        draw_wealth_dual_stickman(frame, st, global_t, active_slot, speaking=is_spk)
