"""
Personal YouTube Season 1 — Topic 4: Warm Terracotta-Sand & Espresso Craft-Paper Engine (1920x1080 @ 30fps)
Distinct Personal-Channel Visual Identity (differentiated from Topic 1 Ledger, Topic 2 Blush Cafe, Topic 3 Mint Lab):
  - Warm Terracotta-Sand & Espresso Craft Parchment (#F9F3E9 -> #EBDFCD) with subtle diagonal
    craft-ledger hairlines and Espresso-Umber ink (#2B2118)
  - Expressive Hand-Inked Cast (`LeakStickman`):
      * 'RITH'      (Mustard-Ochre Polo / Everyday Spender)
      * 'SREYNEANG' (Sage-Olive Blazer + Long Ponytail & Gold Earring / Smart Money Strategist)
      * Poses: holding_coffee, shocked_receipt, plug_leak, explain_smart, point_left, point_right, celebrate_vault
  - 3 Custom Live Animated Micro-Leak Widgets:
      * `LeakyBucketWidget` (Dripping salary bucket -> emerald plugged seals & rising savings water level!)
      * `CompoundLeakChartWidget` (4-Bar Compound Leak Explosion: 1 Day $6 -> 1 Mo $180 -> 1 Yr $2,160 -> 5 Yr $10,800)
      * `SwapMatrixWidget` (3-Row Before -> After Smart Swaps Matrix lighting up progressively)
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

# Warm Terracotta-Sand & Espresso Craft Palette (RGB)
PAPER_TOP = (249, 243, 233)      # #F9F3E9 warm craft ivory-sand
PAPER_BOT = (235, 223, 205)      # #EBDFCD rich parchment tan
CARD_CREAM = (255, 252, 246)     # #FFFCF6 crisp craft card
CARD_TINT = (246, 238, 224)      # #F6EEE0 muted craft card
INK_DARK = (43, 33, 24)          # #2B2118 deep espresso-umber ink
INK_MUTED = (108, 90, 74)        # #6C5A4A warm mocha caption

LEAK_RUST = (194, 65, 12)        # #C2410C terracotta rust
LEAK_ESPRESSO = (120, 53, 15)    # #78350F coffee espresso brown
LEAK_CRIMSON = (220, 38, 38)     # #DC2626 alert drip red
LEAK_EMERALD = (4, 120, 87)      # #047857 sealed vault emerald
LEAK_SKY = (2, 132, 199)         # #0284C7 bucket water sky-blue
LEAK_GOLD = (217, 119, 6)        # #D97706 honey gold
RITH_MUSTARD = (234, 179, 8)     # Rith mustard-ochre polo
SREY_SAGE = (101, 146, 118)      # Sreyneang sage-olive blazer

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
    hex_color: str = "2B2118",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"leak|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    hex_color: str = "2B2118",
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
    border_rgb: Tuple[int, int, int] = (212, 196, 174),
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
        d.rounded_rectangle([ox + 5, oy + 8, ox + w + 5, oy + h + 8], radius=radius, fill=(43, 33, 24, sa))

    d.rounded_rectangle(
        [ox, oy, ox + w, oy + h],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255) if border_w > 0 else None,
        width=border_w,
    )
    blend_bgra(canvas, pil_to_bgra(im), bx0, by0, 1.0)


class CraftCafeBackdrop:
    """Pre-rendered warm terracotta-sand craft-paper studio with subtle coffee-ledger border accents."""

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        top = np.array(PAPER_TOP, dtype=np.float32)
        bot = np.array(PAPER_BOT, dtype=np.float32)
        rgb = np.broadcast_to(top * (1.0 - yy[..., None]) + bot * yy[..., None], (H, W, 3)).copy()

        # Subtle warm sunlit highlight upper-center + terracotta warmth lower-right
        g1 = np.clip(1.0 - np.hypot((xx - 0.55) * 1.2, (yy - 0.22) * 1.3), 0.0, 1.0) ** 2.2
        rgb[:, :, 0] += g1 * 8.0
        rgb[:, :, 1] += g1 * 6.0
        rgb[:, :, 2] += g1 * 2.0

        rng = np.random.default_rng(4041)
        grain = rng.normal(0.0, 2.1, (H, W, 1)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Subtle wide-spaced diagonal craft-paper hairline pattern (distinct from all earlier episodes!)
        diag_bgr = rgb_to_bgr((226, 212, 194))
        for offset in range(-H, W, 180):
            cv2.line(bgr, (offset, 80), (offset + H // 2, H - 60), diag_bgr, 1, cv2.LINE_AA)

        # Warm floor baseline near bottom safe edge
        cv2.line(bgr, (140, 962), (W - 140, 962), rgb_to_bgr((208, 190, 168)), 2, cv2.LINE_AA)
        self.base_bgr = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        pulse = 0.5 + 0.5 * math.sin(t * 1.6)
        bar_h = int(156 + 22 * pulse)
        cv2.line(frame, (86, 108), (86, 108 + bar_h), rgb_to_bgr(accent_rgb), 5, cv2.LINE_AA)
        return frame


# ==================== EXPRESSIVE HAND-INKED CAST ====================

@dataclass
class LeakStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "rith"           # "rith" (mustard polo) or "sreyneang" (sage-olive blazer + ponytail + earring)
    default_pose: str = "holding_coffee"
    poses_by_slot: Dict[int, str] = field(default_factory=dict)
    facing: int = 1              # 1 right, -1 left


def draw_leak_stickman(
    canvas: np.ndarray,
    st: LeakStickman,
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

    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(52 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((212, 196, 174)), -1, cv2.LINE_AA)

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

    # Sreyneang ponytail behind head!
    if st.role == "sreyneang":
        pony_x = head[0] - int(36 * fdir * s)
        pony_pts = np.array([
            [head[0] - int(24 * fdir * s), head[1] - int(18 * s)],
            [pony_x - int(18 * fdir * s), head[1] + int(22 * s)],
            [pony_x - int(6 * fdir * s), head[1] + int(52 * s)],
            [head[0] - int(10 * fdir * s), head[1] + int(10 * s)],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pony_pts], ink, cv2.LINE_AA)

    # Torso outfit: Rith mustard-ochre polo vs Sreyneang sage-olive blazer
    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + int(8 * s)
    if st.role == "sreyneang":
        pts_torso = np.array([
            [shoulder[0] - int(24 * s), torso_top],
            [shoulder[0] + int(24 * s), torso_top],
            [hip[0] + int(28 * s), torso_bot],
            [hip[0] - int(28 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(SREY_SAGE), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        # Cream inner blouse V
        v_pts = np.array([
            [shoulder[0] - int(11 * s), torso_top],
            [shoulder[0] + int(11 * s), torso_top],
            [shoulder[0], torso_top + int(40 * s)],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [v_pts], rgb_to_bgr(CARD_CREAM), cv2.LINE_AA)
    else:
        pts_torso = np.array([
            [shoulder[0] - int(26 * s), torso_top],
            [shoulder[0] + int(26 * s), torso_top],
            [hip[0] + int(23 * s), torso_bot],
            [hip[0] - int(23 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(RITH_MUSTARD), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0], torso_top + int(2 * s)), (shoulder[0], torso_top + int(32 * s)), ink, 2, cv2.LINE_AA)

    # Arms & Props by Pose
    wave = math.sin(t * 6.0) * 12 * s
    if pose == "holding_coffee":
        hand_c = (shoulder[0] + int(56 * fdir * s), shoulder[1] + int(10 * s))
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(58 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * fdir * s), shoulder[1] + int(10 * s)), hand_c, ink, lw, cv2.LINE_AA)
        # Iced coffee cup with straw!
        cw, ch = int(16 * s), int(26 * s)
        cv2.rectangle(canvas, (hand_c[0] - cw, hand_c[1] - ch), (hand_c[0] + cw, hand_c[1] + int(8 * s)), rgb_to_bgr((214, 158, 108)), -1)
        cv2.rectangle(canvas, (hand_c[0] - cw, hand_c[1] - ch), (hand_c[0] + cw, hand_c[1] + int(8 * s)), ink, 3)
        cv2.line(canvas, (hand_c[0], hand_c[1] - ch), (hand_c[0] + int(8 * s), hand_c[1] - ch - int(18 * s)), rgb_to_bgr(LEAK_EMERALD), 3, cv2.LINE_AA)
    elif pose == "shocked_receipt":
        # Both hands up holding shock + red minus badge overhead
        cv2.line(canvas, (shoulder[0] - int(22 * s), shoulder[1] + int(10 * s)), (head[0] - int(46 * s), head[1] + int(10 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(22 * s), shoulder[1] + int(10 * s)), (head[0] + int(46 * s), head[1] + int(10 * s)), ink, lw, cv2.LINE_AA)
        # Long fluttering receipt slip
        rx = head[0] + int(52 * fdir * s)
        cv2.rectangle(canvas, (rx - int(14 * s), shoulder[1] - int(20 * s)), (rx + int(14 * s), shoulder[1] + int(42 * s)), (255, 255, 255), -1)
        cv2.rectangle(canvas, (rx - int(14 * s), shoulder[1] - int(20 * s)), (rx + int(14 * s), shoulder[1] + int(42 * s)), rgb_to_bgr(LEAK_CRIMSON), 2)
    elif pose == "plug_leak":
        # Heroic emerald shield/check raised on side
        hand_s = (shoulder[0] + int(68 * s), shoulder[1] - int(16 * s + wave * 0.3))
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(46 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), hand_s, ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (hand_s[0], hand_s[1] - int(14 * s)), int(16 * s), rgb_to_bgr(LEAK_EMERALD), -1, cv2.LINE_AA)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(44 * s), shoulder[1] + int(62 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(84 * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(62 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(84 * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "celebrate_vault":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] - int(60 * s), shoulder[1] - int(54 * s - wave * 0.35)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] + int(60 * s), shoulder[1] - int(54 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
        # Golden coin gleam overhead
        cv2.circle(canvas, (head[0], head[1] - int(68 * s)), int(17 * s), rgb_to_bgr(LEAK_GOLD), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0], head[1] - int(68 * s)), int(17 * s), ink, 2, cv2.LINE_AA)
    else:  # explain_smart
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(46 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(62 * s), shoulder[1] - int(16 * s + wave * 0.4)), ink, lw, cv2.LINE_AA)

    # Head
    skin_bgr = rgb_to_bgr((236, 192, 154))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(4, int(5 * s)), cv2.LINE_AA)

    if st.role == "sreyneang":
        # Small gold stud earring
        cv2.circle(canvas, (head[0] - int(36 * fdir * s), head[1] + int(10 * s)), max(3, int(5 * s)), rgb_to_bgr(LEAK_GOLD), -1, cv2.LINE_AA)

    # Facial features
    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    if pose == "shocked_receipt":
        cv2.circle(canvas, (head[0] - ex_off, ey), int(8 * s), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(8 * s), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] - ex_off, ey), int(3 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(3 * s), ink, -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(21 * s)), (int(11 * s), int(12 * s)), 0, 0, 360, rgb_to_bgr(LEAK_CRIMSON), -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(21 * s)), (int(11 * s), int(12 * s)), 0, 0, 360, ink, 2, cv2.LINE_AA)
    else:
        cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        if speaking:
            open_h = int((5 + 4 * abs(math.sin(t * 13.5))) * s)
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
    badge_bg = LEAK_EMERALD if st.role == "sreyneang" else LEAK_RUST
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
    accent_rgb: Tuple[int, int, int] = LEAK_RUST
    tag: str = ""
    title_km: str = ""
    body_km: str = ""
    metric: str = ""
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class LeakyBucketWidget:
    """Scene 3 visual: Animated Salary Bucket leaking crimson micro-drops -> plugged & filling!"""
    x: int
    y: int
    w: int
    h: int


@dataclass
class CompoundLeakChartWidget:
    """Scene 5 visual: 4-Bar Rising Compound Leak Chart ($6 -> $180 -> $2,160 -> $10,800)!"""
    x: int
    y: int
    w: int
    h: int


@dataclass
class SwapMatrixWidget:
    """Scene 6 visual: 3-Row Before -> After Smart Swaps saving $150+/month!"""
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
    color_rgb: Tuple[int, int, int] = LEAK_RUST


@dataclass
class LeakScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = LEAK_RUST
    cards: List[EditorialCard] = field(default_factory=list)
    bucket_widget: Optional[LeakyBucketWidget] = None
    chart_widget: Optional[CompoundLeakChartWidget] = None
    swap_widget: Optional[SwapMatrixWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[LeakStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: LeakScene) -> np.ndarray:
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
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="2B2118", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="6C5A4A", align="left")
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
        t_im = render_khmer_png(card.title_km, font_size=t_sz, max_width=card.w - pad * 2, hex_color="2B2118", align="left")
        im.alpha_composite(t_im, (pad, y_cur))
        y_cur += t_im.height + 6

    if card.body_km:
        avail_h = card.h - bottom_reserve - y_cur
        b_im = render_khmer_png(card.body_km, font_size=22, max_width=card.w - pad * 2, hex_color="5C4B3B", align="left")
        if b_im.height > avail_h:
            b_im = render_khmer_png(card.body_km, font_size=19, max_width=card.w - pad * 2, hex_color="5C4B3B", align="left")
        if avail_h > 10:
            if b_im.height > avail_h:
                b_im = b_im.crop((0, 0, b_im.width, max(1, avail_h)))
            im.alpha_composite(b_im, (pad, y_cur))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_leaky_bucket_widget(canvas: np.ndarray, w: LeakyBucketWidget, active_slot: int, slot_elapsed: float, t: float) -> None:
    """Animated Salary Bucket: Dripping crimson leaks on slots 0-1, emerald plugged & rising on slot 2!"""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(212, 196, 174), border_w=3)
    cx = w.x + w.w // 2
    ink = rgb_to_bgr(INK_DARK)
    is_plugged = active_slot >= 2

    # Top label: Salary inflow stream
    t_in = render_khmer_bgra("ប្រាក់ខែចូលរាល់ខែ ($500 – $1,000+)", font_size=24, max_width=w.w - 60, hex_color="2B2118", align="center")
    blend_bgra(canvas, t_in, cx - t_in.shape[1] // 2, w.y + 24)
    cv2.arrowedLine(canvas, (cx, w.y + 72), (cx, w.y + 132), rgb_to_bgr(LEAK_GOLD), 7, cv2.LINE_AA, tipLength=0.35)

    # Bucket body trapezoid
    bx0, bx1 = cx - 175, cx + 175
    by0, by1 = w.y + 146, w.y + 422
    bot_inset = 36
    b_pts = np.array([[bx0, by0], [bx1, by0], [bx1 - bot_inset, by1], [bx0 + bot_inset, by1]], dtype=np.int32)
    cv2.fillPoly(canvas, [b_pts], rgb_to_bgr((246, 241, 232)), cv2.LINE_AA)

    # Animated money/water level inside bucket
    u_fill = ease_out_cubic(min(1.0, slot_elapsed / 1.1))
    level_frac = (0.34 - 0.10 * active_slot) if not is_plugged else (0.35 + 0.52 * u_fill)
    fill_y = int(by1 - (by1 - by0 - 16) * level_frac)
    w_frac = (by1 - fill_y) / max(1, by1 - by0)
    cur_inset = int(bot_inset * (1.0 - w_frac))
    f_pts = np.array([
        [bx0 + cur_inset + 4, fill_y],
        [bx1 - cur_inset - 4, fill_y],
        [bx1 - bot_inset - 4, by1 - 4],
        [bx0 + bot_inset + 4, by1 - 4],
    ], dtype=np.int32)
    water_col = LEAK_EMERALD if is_plugged else LEAK_SKY
    cv2.fillPoly(canvas, [f_pts], rgb_to_bgr(water_col), cv2.LINE_AA)
    cv2.polylines(canvas, [b_pts], True, ink, 5, cv2.LINE_AA)

    # 3 Leak Holes along bottom-left, bottom-center, bottom-right
    holes = [(cx - 102, by1 - 14), (cx, by1 - 4), (cx + 102, by1 - 14)]
    drop_phase = (t * 2.2) % 1.0
    for idx, (hx, hy) in enumerate(holes):
        if not is_plugged:
            # Red leak hole + animated falling droplet!
            cv2.circle(canvas, (hx, hy), 9, rgb_to_bgr(LEAK_CRIMSON), -1, cv2.LINE_AA)
            dy = int(hy + 14 + ((drop_phase + idx * 0.33) % 1.0) * 56)
            cv2.circle(canvas, (hx, dy), 7, rgb_to_bgr(LEAK_CRIMSON), -1, cv2.LINE_AA)
        else:
            # Sealed emerald patch!
            cv2.circle(canvas, (hx, hy), 13, rgb_to_bgr(LEAK_EMERALD), -1, cv2.LINE_AA)
            cv2.circle(canvas, (hx, hy), 13, (255, 255, 255), 2, cv2.LINE_AA)

    # Bottom status banner inside widget
    st_col = LEAK_EMERALD if is_plugged else LEAK_CRIMSON
    st_txt = (
        "បិទរន្ធទាំង ៣ រួចរាល់ → លុយសល់កើនឡើងស្វ័យប្រវត្តិ!"
        if is_plugged
        else "ប្រហោងតូចៗកំពុងស្រក់លុយចេញ ($180+/ខែ) ដោយមិនដឹងខ្លួន!"
    )
    draw_rounded_box(canvas, w.x + 40, w.y + 498, w.w - 80, 86, radius=18, fill_rgb=(236, 253, 245) if is_plugged else (254, 242, 242), border_rgb=st_col, border_w=3, shadow_alpha=0.05)
    s_im = render_khmer_bgra(st_txt, font_size=23, max_width=w.w - 110, hex_color=f"{st_col[0]:02X}{st_col[1]:02X}{st_col[2]:02X}", align="center")
    blend_bgra(canvas, s_im, cx - s_im.shape[1] // 2, w.y + 498 + (86 - s_im.shape[0]) // 2)


def draw_compound_leak_chart(canvas: np.ndarray, g: CompoundLeakChartWidget, active_slot: int, slot_elapsed: float) -> None:
    """Animated 4-Bar Rising Compound Leak Chart: 1 Day $6 -> 1 Mo $180 -> 1 Yr $2,160 -> 5 Yrs $10,800."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(212, 196, 174), border_w=3)
    px0, py0 = g.x + 68, g.y + 102
    px1, py1 = g.x + g.w - 50, g.y + g.h - 92
    ink = rgb_to_bgr(INK_DARK)
    grid = rgb_to_bgr((228, 216, 198))

    for frac in (0.25, 0.50, 0.75, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    t_hdr = render_khmer_bgra("តម្លៃពិតនៃលុយលេចធ្លាយ $6 / ថ្ងៃ ($3 កាហ្វេ + $3 នំ/ដឹកជញ្ជូន)", font_size=22, max_width=g.w - 80, hex_color="78350F", align="center")
    blend_bgra(canvas, t_hdr, g.x + (g.w - t_hdr.shape[1]) // 2, g.y + 24)

    bars = [
        (0, LEAK_GOLD, "១ ថ្ងៃ", "$6", 0.10),
        (0, LEAK_RUST, "១ ខែ", "$180", 0.24),
        (1, LEAK_CRIMSON, "១ ឆ្នាំ", "$2,160", 0.56),
        (2, LEAK_ESPRESSO, "៥ ឆ្នាំ", "$10,800!", 0.92),
    ]
    bw = 114
    spacing = (px1 - px0 - 4 * bw) // 5
    for idx, (req_slot, col, lbl_km, amt, h_frac) in enumerate(bars):
        bx = px0 + spacing + idx * (bw + spacing)
        revealed = active_slot >= req_slot
        u = ease_out_cubic(min(1.0, slot_elapsed / 0.85)) if active_slot == req_slot else (1.0 if revealed else 0.08)
        bh = max(14, int((py1 - py0) * h_frac * u))
        by = py1 - bh

        bar_col = col if revealed else (222, 212, 198)
        cv2.rectangle(canvas, (bx, by), (bx + bw, py1), rgb_to_bgr(bar_col), -1)
        cv2.rectangle(canvas, (bx, by), (bx + bw, py1), ink, 3)

        if revealed:
            amt_im = render_khmer_bgra(amt, font_size=26, max_width=bw + 40, hex_color=f"{col[0]:02X}{col[1]:02X}{col[2]:02X}", align="center")
            blend_bgra(canvas, amt_im, bx + (bw - amt_im.shape[1]) // 2, by - amt_im.shape[0] - 10)

        lbl_im = render_khmer_bgra(lbl_km, font_size=22, max_width=bw + 24, hex_color="2B2118", align="center")
        blend_bgra(canvas, lbl_im, bx + (bw - lbl_im.shape[1]) // 2, py1 + 16)


def draw_swap_matrix_widget(canvas: np.ndarray, m: SwapMatrixWidget, active_slot: int) -> None:
    """3-Row Before -> After Smart Swaps Matrix lighting up progressively!"""
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(212, 196, 174), border_w=3)
    rows = [
        (0, LEAK_RUST, "កាហ្វេប្រ៊េនរាល់ថ្ងៃ ($3.50)", "ឆុងផ្ទះ + ប្រ៊េនចុងសប្តាហ៍", "+$70 / ខែ"),
        (1, LEAK_GOLD, "កម្ម៉ង់ដឹកម្នាក់ឯងរាល់ថ្ងៃ", "កម្ម៉ង់រួមគ្នា ឬដើរទិញជិត", "+$30 / ខែ"),
        (2, LEAK_EMERALD, "ទិញ Flash Sale តាមចិត្ត", "ច្បាប់រង់ចាំ 48 ម៉ោងមុនទិញ", "+$50 / ខែ"),
    ]
    rw, rh = m.w - 64, 148
    rx = m.x + 32
    for slot, col, before_txt, after_txt, gain_txt in rows:
        sy = m.y + 38 + slot * 192
        is_act = active_slot == slot
        is_rev = active_slot >= slot
        fill_c = (255, 252, 246) if is_act else ((246, 240, 228) if is_rev else (238, 230, 218))
        draw_rounded_box(
            canvas, rx, sy, rw, rh, radius=20, fill_rgb=fill_c,
            border_rgb=col if is_rev else (212, 196, 174), border_w=4 if is_act else 2,
            shadow_alpha=0.14 if is_act else 0.05, glow_rgb=col if is_act else None, glow_strength=0.85 if is_act else 0.0,
        )
        # Left Before badge, center arrow, right After + gain pill
        b_im = render_khmer_bgra(before_txt, font_size=21, max_width=230, hex_color="DC2626", align="left")
        a_im = render_khmer_bgra(after_txt, font_size=22, max_width=250, hex_color="047857", align="left")
        g_im = render_khmer_bgra(gain_txt, font_size=24, max_width=160, hex_color="FFFFFF", align="center")

        blend_bgra(canvas, b_im, rx + 22, sy + (rh - b_im.shape[0]) // 2)
        cv2.arrowedLine(canvas, (rx + 266, sy + rh // 2), (rx + 308, sy + rh // 2), rgb_to_bgr(col), 4, cv2.LINE_AA, tipLength=0.35)
        blend_bgra(canvas, a_im, rx + 322, sy + (rh - a_im.shape[0]) // 2)

        # Green savings pill on far right
        px_g = rx + rw - 172
        draw_rounded_box(canvas, px_g, sy + (rh - 52) // 2, 150, 52, radius=14, fill_rgb=LEAK_EMERALD if is_rev else (180, 172, 160), border_w=0, shadow_alpha=0.06)
        blend_bgra(canvas, g_im, px_g + (150 - g_im.shape[1]) // 2, sy + (rh - g_im.shape[0]) // 2)


def draw_leak_scene(
    frame: np.ndarray,
    scene: LeakScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    active_slot = 0
    active_voice = "rith"
    slot_elapsed = local_t
    for item in focus_timeline:
        if item["local_start"] <= local_t <= item["local_end"]:
            active_slot = int(item["focus_slot"])
            active_voice = str(item.get("voice", "rith"))
            slot_elapsed = max(0.0, local_t - float(item["local_start"]))
            break
    else:
        if focus_timeline:
            active_slot = int(focus_timeline[-1]["focus_slot"])
            active_voice = str(focus_timeline[-1].get("voice", "rith"))

    enter_u = ease_out_cubic(min(1.0, local_t / 0.42))
    alpha_scene = (1.0 - exit_progress) * enter_u
    slide_y = int((1.0 - enter_u) * 26 - exit_progress * 34)

    # 1. Header
    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, slide_y, alpha_scene)

    # 2. Optional Live Micro-Leak Widgets
    if scene.bucket_widget is not None and exit_progress < 0.7:
        draw_leaky_bucket_widget(frame, scene.bucket_widget, active_slot, slot_elapsed, global_t)
    if scene.chart_widget is not None and exit_progress < 0.7:
        draw_compound_leak_chart(frame, scene.chart_widget, active_slot, slot_elapsed)
    if scene.swap_widget is not None and exit_progress < 0.7:
        draw_swap_matrix_widget(frame, scene.swap_widget, active_slot)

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
        border_col = card.accent_rgb if is_active else (212, 196, 174)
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
            cv2.rectangle(frame, (bx0, by0), (bx0 + bw, by0 + 12), rgb_to_bgr((228, 216, 198)), -1)
            fill_u = ease_out_cubic(min(1.0, (slot_elapsed if is_active else (1.0 if is_revealed else 0.0)) / 0.85))
            fw = int(bw * card.bar_ratio * fill_u)
            if fw > 2:
                cv2.rectangle(frame, (bx0, by0), (bx0 + fw, by0 + 12), rgb_to_bgr(card.accent_rgb), -1)

    # 5. Expressive Hand-Inked Cast
    if exit_progress < 0.75:
        for st in scene.stickmen:
            is_speaking = (st.role == active_voice) and (local_t > 0.15)
            draw_leak_stickman(frame, st, global_t, active_slot, speaking=is_speaking)
