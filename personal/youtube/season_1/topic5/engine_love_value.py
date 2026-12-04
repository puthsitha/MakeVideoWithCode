"""
Personal YouTube Season 1 — Topic 5: Honey-Linen & Botanical Sage-Gold Editorial Studio Engine (1920x1080 @ 30fps)
Distinct Personal-Channel Visual Identity (differentiated from Topics 1–4):
  - Sunlit Honey-Linen Paper (#FBF8F0 -> #EFE8D8) with delicate botanical corner leaf accents,
    soft linen dot grid texture & Charcoal Espresso ink (#27221E)
  - Expressive Hand-Inked Cast (`CoupleValueStickman`):
      * 'VANNAK' (វណ្ណៈ — Botanical Sage-Green Polo / Steady Caring Partner)
      * 'KANHA'  (កញ្ញា — Honey-Gold Dress + Top Hair Bun / Thoughtful Partner)
      * Poses: phone_envy, rain_umbrella, warm_explain, offer_tea, hold_hands,
               point_left, point_right, celebrate, heart_warm
  - 3 Custom Live Animated Relationship & Value Psychology Widgets:
      * `PriceVsValueScaleWidget` (Animated Balance Scale: $500 Price Tag vs True Daily Presence)
      * `HappinessDecayCurveWidget` (Hedonic Adaptation Decay Curve vs Compounding Emotional Safety)
      * `ZeroCostLoveMatrixWidget` (3-Row Cambodian Low-Cost / High-Heart Ritual Matrix)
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

# Sunlit Honey-Linen & Botanical Sage-Gold Palette (RGB)
PAPER_TOP = (251, 248, 240)       # #FBF8F0 sunlit honey-linen ivory
PAPER_BOT = (239, 232, 216)       # #EFE8D8 warm woven linen parchment
CARD_CREAM = (255, 253, 248)      # #FFFDF8 crisp editorial card
CARD_TINT = (246, 241, 230)       # #F6F1E6 muted warm linen card
INK_CHARCOAL = (39, 34, 30)       # #27221E deep charcoal espresso ink
INK_MUTED = (110, 101, 92)        # #6E655C warm taupe caption

GOLD_HONEY = (198, 124, 27)       # #C67C1B rich honey gold
BOTANICAL_SAGE = (43, 122, 91)    # #2B7A5B deep botanical sage green
WARM_BERRY = (190, 49, 89)        # #BE3159 warm berry rose
SLATE_NAVY = (51, 78, 104)        # #334E68 calm slate-navy
CORAL_BLUSH = (217, 93, 57)       # #D95D39 warm coral terracotta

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
    hex_color: str = "27221E",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"love5|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    hex_color: str = "27221E",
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
    border_rgb: Tuple[int, int, int] = (214, 204, 184),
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
        d.rounded_rectangle([ox + 5, oy + 8, ox + w + 5, oy + h + 8], radius=radius, fill=(39, 34, 30, sa))

    d.rounded_rectangle(
        [ox, oy, ox + w, oy + h],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255) if border_w > 0 else None,
        width=border_w,
    )
    blend_bgra(canvas, pil_to_bgra(im), bx0, by0, 1.0)


def _draw_heart(canvas: np.ndarray, cx: int, cy: int, size: int, fill_rgb: Tuple[int, int, int], outline_rgb: Optional[Tuple[int, int, int]] = None) -> None:
    r = max(4, size // 2)
    pts = []
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        hx = 16 * (math.sin(rad) ** 3)
        hy = -(13 * math.cos(rad) - 5 * math.cos(2 * rad) - 2 * math.cos(3 * rad) - math.cos(4 * rad))
        pts.append([int(cx + hx * r / 16.0), int(cy + hy * r / 16.0)])
    arr = np.array(pts, dtype=np.int32)
    cv2.fillPoly(canvas, [arr], rgb_to_bgr(fill_rgb), cv2.LINE_AA)
    if outline_rgb is not None:
        cv2.polylines(canvas, [arr], True, rgb_to_bgr(outline_rgb), 2, cv2.LINE_AA)


class HoneyLinenBackdrop:
    """Pre-rendered sunlit honey-linen & botanical sage editorial studio with gentle woven dot grain."""

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        top = np.array(PAPER_TOP, dtype=np.float32)
        bot = np.array(PAPER_BOT, dtype=np.float32)
        rgb = np.broadcast_to(top * (1.0 - yy[..., None]) + bot * yy[..., None], (H, W, 3)).copy()

        # Soft sunlit honey glow upper-left + botanical warmth lower-right
        g1 = np.clip(1.0 - np.hypot((xx - 0.35) * 1.1, (yy - 0.20) * 1.3), 0.0, 1.0) ** 2.2
        rgb[:, :, 0] += g1 * 7.0
        rgb[:, :, 1] += g1 * 5.0
        rgb[:, :, 2] += g1 * 1.0

        rng = np.random.default_rng(5052)
        grain = rng.normal(0.0, 1.9, (H, W, 1)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Subtle botanical linen dot grid outside busy center (soft and unobtrusive)
        dot_bgr = rgb_to_bgr((224, 214, 194))
        for gx in range(180, W - 160, 72):
            for gy in range(120, H - 100, 72):
                cv2.circle(bgr, (gx, gy), 1, dot_bgr, -1)

        # Delicate botanical leaf sprig in top-right safe-outer corner
        leaf_col = rgb_to_bgr((196, 212, 196))
        cv2.ellipse(bgr, (W - 108, 128), (44, 14), -28, 0, 360, leaf_col, 2, cv2.LINE_AA)
        cv2.ellipse(bgr, (W - 76, 166), (36, 12), 18, 0, 360, leaf_col, 2, cv2.LINE_AA)
        cv2.line(bgr, (W - 144, 114), (W - 54, 194), leaf_col, 2, cv2.LINE_AA)

        # Warm linen floor baseline near bottom safe edge
        cv2.line(bgr, (140, 962), (W - 140, 962), rgb_to_bgr((208, 196, 174)), 2, cv2.LINE_AA)
        self.base_bgr = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        pulse = 0.5 + 0.5 * math.sin(t * 1.5)
        bar_h = int(152 + 20 * pulse)
        cv2.line(frame, (86, 108), (86, 108 + bar_h), rgb_to_bgr(accent_rgb), 5, cv2.LINE_AA)
        return frame


# ==================== EXPRESSIVE HAND-INKED COUPLE CAST ====================

@dataclass
class CoupleValueStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "vannak"         # "vannak" (sage-green polo) or "kanha" (honey-gold dress + top hair bun)
    default_pose: str = "warm_explain"
    poses_by_slot: Dict[int, str] = field(default_factory=dict)
    facing: int = 1              # 1 right, -1 left


def draw_couple_value_stickman(
    canvas: np.ndarray,
    st: CoupleValueStickman,
    t: float,
    active_slot: int,
    speaking: bool = False,
) -> None:
    pose = st.poses_by_slot.get(active_slot, st.default_pose)
    s = st.scale
    cx, fy = st.x, st.foot_y
    fdir = st.facing
    ink = rgb_to_bgr(INK_CHARCOAL)
    lw = max(4, int(round(7 * s)))

    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(52 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((212, 200, 178)), -1, cv2.LINE_AA)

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

    # Kanha top hair bun behind head!
    if st.role == "kanha":
        bun_c = (head[0] - int(18 * fdir * s), head[1] - int(44 * s))
        cv2.circle(canvas, bun_c, int(19 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] - int(24 * fdir * s), head[1] - int(32 * s)), int(6 * s), rgb_to_bgr(GOLD_HONEY), -1, cv2.LINE_AA)

    # Torso outfit: Vannak sage-green polo vs Kanha honey-gold A-line dress
    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + (int(20 * s) if st.role == "kanha" else int(8 * s))
    if st.role == "kanha":
        pts_torso = np.array([
            [shoulder[0] - int(22 * s), torso_top],
            [shoulder[0] + int(22 * s), torso_top],
            [hip[0] + int(34 * s), torso_bot],
            [hip[0] - int(34 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(GOLD_HONEY), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        # Soft cream collar trim
        cv2.ellipse(canvas, (shoulder[0], torso_top + int(6 * s)), (int(14 * s), int(7 * s)), 0, 0, 180, rgb_to_bgr(CARD_CREAM), 3, cv2.LINE_AA)
    else:
        pts_torso = np.array([
            [shoulder[0] - int(26 * s), torso_top],
            [shoulder[0] + int(26 * s), torso_top],
            [hip[0] + int(23 * s), torso_bot],
            [hip[0] - int(23 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(BOTANICAL_SAGE), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0], torso_top + int(2 * s)), (shoulder[0], torso_top + int(32 * s)), ink, 2, cv2.LINE_AA)

    # Arms & Props by Pose
    wave = math.sin(t * 5.6) * 11 * s
    if pose == "phone_envy":
        hand_p = (shoulder[0] + int(50 * fdir * s), shoulder[1] + int(6 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(56 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_p, ink, lw, cv2.LINE_AA)
        # Glowing social-feed phone in hand
        pw, ph = int(15 * s), int(28 * s)
        cv2.rectangle(canvas, (hand_p[0] - pw, hand_p[1] - ph), (hand_p[0] + pw, hand_p[1] + int(8 * s)), rgb_to_bgr(SLATE_NAVY), -1)
        cv2.rectangle(canvas, (hand_p[0] - pw + 3, hand_p[1] - ph + 4), (hand_p[0] + pw - 3, hand_p[1] + int(4 * s)), rgb_to_bgr((214, 232, 250)), -1)
        cv2.rectangle(canvas, (hand_p[0] - pw, hand_p[1] - ph), (hand_p[0] + pw, hand_p[1] + int(8 * s)), ink, 2)
    elif pose == "rain_umbrella":
        # Holding sturdy sage umbrella high overhead!
        hand_u = (shoulder[0] + int(48 * fdir * s), shoulder[1] - int(18 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(42 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_u, ink, lw, cv2.LINE_AA)
        umb_top = (hand_u[0], head[1] - int(72 * s))
        cv2.line(canvas, hand_u, umb_top, ink, 3, cv2.LINE_AA)
        cv2.ellipse(canvas, umb_top, (int(66 * s), int(28 * s)), 0, 180, 360, rgb_to_bgr(BOTANICAL_SAGE), -1, cv2.LINE_AA)
        cv2.ellipse(canvas, umb_top, (int(66 * s), int(28 * s)), 0, 180, 360, ink, 3, cv2.LINE_AA)
    elif pose == "offer_tea":
        hand_t = (shoulder[0] + int(58 * fdir * s), shoulder[1] + int(6 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_t, ink, lw, cv2.LINE_AA)
        # Warm ceramic mug with steam wisps
        mw, mh = int(15 * s), int(16 * s)
        cv2.rectangle(canvas, (hand_t[0] - mw, hand_t[1] - mh), (hand_t[0] + mw, hand_t[1] + mh // 2), rgb_to_bgr(WARM_BERRY), -1)
        cv2.rectangle(canvas, (hand_t[0] - mw, hand_t[1] - mh), (hand_t[0] + mw, hand_t[1] + mh // 2), ink, 2)
        steam_off = int(math.sin(t * 4.5) * 4 * s)
        cv2.line(canvas, (hand_t[0] - 4, hand_t[1] - mh - 4), (hand_t[0] - 4 + steam_off, hand_t[1] - mh - 18), rgb_to_bgr((180, 170, 155)), 2, cv2.LINE_AA)
        cv2.line(canvas, (hand_t[0] + 6, hand_t[1] - mh - 4), (hand_t[0] + 6 - steam_off, hand_t[1] - mh - 18), rgb_to_bgr((180, 170, 155)), 2, cv2.LINE_AA)
    elif pose == "hold_hands":
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(56 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(52 * fdir * s), shoulder[1] + int(42 * s)), ink, lw, cv2.LINE_AA)
        _draw_heart(canvas, head[0], head[1] - int(66 * s), int(26 * s), WARM_BERRY, INK_CHARCOAL)
    elif pose == "heart_warm":
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(42 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(54 * fdir * s), shoulder[1] - int(10 * s + wave * 0.25)), ink, lw, cv2.LINE_AA)
        _draw_heart(canvas, head[0], head[1] - int(68 * s), int(28 * s), WARM_BERRY, INK_CHARCOAL)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(44 * s), shoulder[1] + int(60 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(82 * s), shoulder[1] - int(12 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(60 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(82 * s), shoulder[1] - int(12 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "celebrate":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] - int(58 * s), shoulder[1] - int(52 * s - wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] + int(58 * s), shoulder[1] - int(52 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
        _draw_heart(canvas, head[0], head[1] - int(70 * s), int(28 * s), WARM_BERRY, INK_CHARCOAL)
    else:  # warm_explain
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * fdir * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(60 * fdir * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)

    # Head
    skin_bgr = rgb_to_bgr((238, 196, 158))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(4, int(5 * s)), cv2.LINE_AA)

    if st.role == "kanha":
        cv2.circle(canvas, (head[0] - int(35 * fdir * s), head[1] + int(9 * s)), max(3, int(4 * s)), rgb_to_bgr(WARM_BERRY), -1, cv2.LINE_AA)

    # Facial features
    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
    if pose == "phone_envy":
        # Gentle downturned pensive mouth
        cv2.ellipse(canvas, (head[0], head[1] + int(24 * s)), (int(11 * s), int(6 * s)), 0, 195, 345, ink, 3, cv2.LINE_AA)
    elif speaking:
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
    badge_bg = GOLD_HONEY if st.role == "kanha" else BOTANICAL_SAGE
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
    accent_rgb: Tuple[int, int, int] = GOLD_HONEY
    tag: str = ""
    title_km: str = ""
    body_km: str = ""
    metric: str = ""
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class PriceVsValueScaleWidget:
    """Scene 4 visual: Animated Balance Scale ($500 Price Tag vs True Daily Care & Presence)."""
    x: int
    y: int
    w: int
    h: int


@dataclass
class HappinessDecayCurveWidget:
    """Scene 5 visual: Hedonic Adaptation Decay ($500 Luxury Spike) vs Compounding Emotional Safety."""
    x: int
    y: int
    w: int
    h: int


@dataclass
class ZeroCostLoveMatrixWidget:
    """Scene 7 visual: 3-Row Cambodian Low-Cost / High-Heart Ritual Matrix."""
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
    color_rgb: Tuple[int, int, int] = GOLD_HONEY


@dataclass
class LoveScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = BOTANICAL_SAGE
    cards: List[EditorialCard] = field(default_factory=list)
    scale_widget: Optional[PriceVsValueScaleWidget] = None
    curve_widget: Optional[HappinessDecayCurveWidget] = None
    matrix_widget: Optional[ZeroCostLoveMatrixWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[CoupleValueStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: LoveScene) -> np.ndarray:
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
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="27221E", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="6E655C", align="left")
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
        t_im = render_khmer_png(card.title_km, font_size=t_sz, max_width=card.w - pad * 2, hex_color="27221E", align="left")
        im.alpha_composite(t_im, (pad, y_cur))
        y_cur += t_im.height + 6

    if card.body_km:
        avail_h = card.h - bottom_reserve - y_cur
        b_im = render_khmer_png(card.body_km, font_size=22, max_width=card.w - pad * 2, hex_color="5A5048", align="left")
        if b_im.height > avail_h:
            b_im = render_khmer_png(card.body_km, font_size=19, max_width=card.w - pad * 2, hex_color="5A5048", align="left")
        if avail_h > 10:
            if b_im.height > avail_h:
                b_im = b_im.crop((0, 0, b_im.width, max(1, avail_h)))
            im.alpha_composite(b_im, (pad, y_cur))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_price_vs_value_scale(canvas: np.ndarray, sc: PriceVsValueScaleWidget, active_slot: int, slot_elapsed: float, t: float) -> None:
    """Animated Balance Scale comparing $500 Hype Price Tag vs Daily Heart & Presence."""
    draw_rounded_box(canvas, sc.x, sc.y, sc.w, sc.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(214, 204, 184), border_w=3)
    cx = sc.x + sc.w // 2
    ink = rgb_to_bgr(INK_CHARCOAL)

    hdr = render_khmer_bgra("ជញ្ជីងវាស់តម្លៃពិត៖ តម្លៃប្រាក់ vs ការយកចិត្តទុកដាក់", font_size=23, max_width=sc.w - 60, hex_color="27221E", align="center")
    blend_bgra(canvas, hdr, cx - hdr.shape[1] // 2, sc.y + 24)

    # Slot 0 tilts slightly left (hype); slot 1-2 tilts decisively right (true love presence outweighs!)
    u = ease_out_cubic(min(1.0, slot_elapsed / 0.85))
    if active_slot == 0:
        tilt_rad = math.radians(-10.0 * u)
    elif active_slot == 1:
        tilt_rad = math.radians(-10.0 + 26.0 * u)
    else:
        tilt_rad = math.radians(16.0 + 1.4 * math.sin(t * 2.2))

    pivot = (cx, sc.y + 190)
    base_y = sc.y + 448
    # Central pillar & golden stand
    cv2.line(canvas, (cx, pivot[1]), (cx, base_y), ink, 8, cv2.LINE_AA)
    cv2.rounded_rectangle if hasattr(cv2, "rounded_rectangle") else None
    cv2.rectangle(canvas, (cx - 110, base_y - 12), (cx + 110, base_y + 12), rgb_to_bgr(SLATE_NAVY), -1)
    cv2.rectangle(canvas, (cx - 110, base_y - 12), (cx + 110, base_y + 12), ink, 3)

    arm = 230
    lx = int(pivot[0] - arm * math.cos(tilt_rad))
    ly = int(pivot[1] - arm * math.sin(tilt_rad))
    rx = int(pivot[0] + arm * math.cos(tilt_rad))
    ry = int(pivot[1] + arm * math.sin(tilt_rad))

    # Beam & center fulcrum
    cv2.line(canvas, (lx, ly), (rx, ry), rgb_to_bgr(GOLD_HONEY), 9, cv2.LINE_AA)
    cv2.circle(canvas, pivot, 14, rgb_to_bgr(GOLD_HONEY), -1, cv2.LINE_AA)
    cv2.circle(canvas, pivot, 14, ink, 3, cv2.LINE_AA)

    # Left Pan ($500 gift box — lighter in real heart weight)
    l_pan_y = ly + 115
    cv2.line(canvas, (lx, ly), (lx - 72, l_pan_y), ink, 3, cv2.LINE_AA)
    cv2.line(canvas, (lx, ly), (lx + 72, l_pan_y), ink, 3, cv2.LINE_AA)
    draw_rounded_box(canvas, lx - 96, l_pan_y - 52, 192, 92, radius=18, fill_rgb=(254, 243, 246), border_rgb=WARM_BERRY, border_w=3, shadow_alpha=0.07)
    l_t1 = render_khmer_bgra("$500 កាដូថ្លៃ", font_size=22, max_width=174, hex_color="BE3159", align="center")
    l_t2 = render_khmer_bgra("តែរវល់គ្មានពេល", font_size=17, max_width=174, hex_color="6E655C", align="center")
    blend_bgra(canvas, l_t1, lx - l_t1.shape[1] // 2, l_pan_y - 42)
    blend_bgra(canvas, l_t2, lx - l_t2.shape[1] // 2, l_pan_y - 6)

    # Right Pan (Presence, raincoat in storm, listening — heavier & treasured!)
    r_pan_y = ry + 115
    cv2.line(canvas, (rx, ry), (rx - 72, r_pan_y), ink, 3, cv2.LINE_AA)
    cv2.line(canvas, (rx, ry), (rx + 72, r_pan_y), ink, 3, cv2.LINE_AA)
    is_win = active_slot >= 1
    draw_rounded_box(
        canvas, rx - 116, r_pan_y - 56, 232, 106, radius=18,
        fill_rgb=(236, 250, 244) if is_win else (246, 241, 230),
        border_rgb=BOTANICAL_SAGE if is_win else (190, 180, 165), border_w=4 if is_win else 2,
        shadow_alpha=0.10, glow_rgb=BOTANICAL_SAGE if active_slot == 2 else None, glow_strength=0.75 if active_slot == 2 else 0.0,
    )
    _draw_heart(canvas, rx, r_pan_y - 30, 24, WARM_BERRY if is_win else (180, 170, 160), INK_CHARCOAL if is_win else None)
    r_t1 = render_khmer_bgra("មករក & ស្ដាប់ចិត្ត", font_size=19, max_width=216, hex_color="2B7A5B" if is_win else "6E655C", align="center")
    blend_bgra(canvas, r_t1, rx - r_t1.shape[1] // 2, r_pan_y - 6)

    # Bottom conclusion pill inside widget
    banner_col = BOTANICAL_SAGE if active_slot >= 1 else GOLD_HONEY
    banner_txt = (
        "ទង្វើកក់ក្តៅប្រចាំថ្ងៃ មានទម្ងន់ធ្ងន់ជាងកាដូថ្លៃ ១០០ ដង!"
        if active_slot >= 1
        else "ប្រៀបធៀប៖ កាដូថ្លៃតែម្ដងម្កាល មិនអាចជំនួសពេលវេលាឡើយ"
    )
    draw_rounded_box(
        canvas, sc.x + 40, sc.y + 498, sc.w - 80, 86, radius=18,
        fill_rgb=(236, 250, 244) if active_slot >= 1 else (254, 247, 234),
        border_rgb=banner_col, border_w=3, shadow_alpha=0.05,
    )
    b_im = render_khmer_bgra(banner_txt, font_size=22, max_width=sc.w - 110, hex_color=f"{banner_col[0]:02X}{banner_col[1]:02X}{banner_col[2]:02X}", align="center")
    blend_bgra(canvas, b_im, cx - b_im.shape[1] // 2, sc.y + 498 + (86 - b_im.shape[0]) // 2)


def draw_happiness_decay_curve(canvas: np.ndarray, g: HappinessDecayCurveWidget, active_slot: int, slot_elapsed: float) -> None:
    """Animated 2-Curve Chart: Luxury Gift Hedonic Decay vs Compounding Emotional Safety."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(214, 204, 184), border_w=3)
    px0, py0 = g.x + 76, g.y + 112
    px1, py1 = g.x + g.w - 50, g.y + g.h - 102
    ink = rgb_to_bgr(INK_CHARCOAL)
    grid = rgb_to_bgr((226, 218, 202))

    hdr = render_khmer_bgra("ក្រាហ្វសុភមង្គលតាមពេលវេលា៖ វត្ថុថ្លៃ (ធ្លាក់ចុះ) vs ក្តីកក់ក្តៅ (កើនឡើង)", font_size=21, max_width=g.w - 70, hex_color="27221E", align="center")
    blend_bgra(canvas, hdr, g.x + (g.w - hdr.shape[1]) // 2, g.y + 24)

    for frac in (0.25, 0.50, 0.75, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    # X-axis labels
    x_labels = [(0.05, "ថ្ងៃទី ១"), (0.34, "២ សប្តាហ៍"), (0.65, "១ ខែ"), (0.94, "១ ឆ្នាំ+")]
    for xf, lbl in x_labels:
        lx = int(px0 + xf * (px1 - px0))
        cv2.line(canvas, (lx, py1 - 5), (lx, py1 + 6), ink, 2)
        lim = render_khmer_bgra(lbl, font_size=19, max_width=130, hex_color="6E655C", align="center")
        blend_bgra(canvas, lim, lx - lim.shape[1] // 2, py1 + 14)

    # Curve A: Hedonic Adaptation ($500 Luxury Spike then fade)
    u_a = ease_out_cubic(min(1.0, slot_elapsed / 0.8)) if active_slot == 0 else 1.0
    max_t_a = 0.25 * u_a if active_slot == 0 else (0.25 + 0.75 * ease_out_cubic(min(1.0, slot_elapsed / 0.9)) if active_slot == 1 else 1.0)
    pts_a = []
    steps = 80
    for i in range(steps + 1):
        s = i / steps
        if s > max_t_a:
            break
        # Spikes sharply to 0.88 near s=0.06, then decays quickly toward 0.18
        exp_arg = ((s - 0.06) * (5.2 if s >= 0.06 else 18.0)) ** 2
        val = 0.20 + 0.68 * math.exp(-exp_arg)
        if s > 0.10:
            val = max(0.18, 0.88 * math.exp(-(s - 0.08) * 3.4))
        val = max(0.05, min(0.92, val))
        pts_a.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
    if len(pts_a) >= 2:
        cv2.polylines(canvas, [np.array(pts_a, dtype=np.int32)], False, rgb_to_bgr(WARM_BERRY), 6, cv2.LINE_AA)

    # Curve B: Compounding Emotional Safety (grows slowly -> surpasses curve A dramatically!)
    if active_slot >= 2:
        u_b = ease_out_cubic(min(1.0, slot_elapsed / 1.0))
        pts_b = []
        for i in range(steps + 1):
            s = i / steps
            if s > u_b:
                break
            val = 0.24 + 0.62 * (s ** 0.92)
            pts_b.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
        if len(pts_b) >= 2:
            cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, rgb_to_bgr(BOTANICAL_SAGE), 7, cv2.LINE_AA)
            if u_b > 0.92:
                end_pt = tuple(pts_b[-1])
                cv2.circle(canvas, end_pt, 10, rgb_to_bgr(BOTANICAL_SAGE), -1, cv2.LINE_AA)

    # Legend pills centered in upper open space cleanly above both curves
    leg_x = px0 + 185
    draw_rounded_box(canvas, leg_x, py0 + 4, 340, 40, radius=12, fill_rgb=(254, 242, 245), border_rgb=WARM_BERRY, border_w=2, shadow_alpha=0.04)
    leg_a = render_khmer_bgra("កាដូថ្លៃ៖ រំភើប ២ សប្តាហ៍ → ធ្លាក់ចុះ", font_size=16, max_width=320, hex_color="BE3159", align="center")
    blend_bgra(canvas, leg_a, leg_x + (340 - leg_a.shape[1]) // 2, py0 + 4 + (40 - leg_a.shape[0]) // 2)

    if active_slot >= 2:
        draw_rounded_box(canvas, leg_x, py0 + 50, 340, 40, radius=12, fill_rgb=(236, 250, 244), border_rgb=BOTANICAL_SAGE, border_w=2, shadow_alpha=0.04)
        leg_b = render_khmer_bgra("ការយកចិត្តទុកដាក់៖ កើនឡើងរាល់ឆ្នាំ!", font_size=16, max_width=320, hex_color="2B7A5B", align="center")
        blend_bgra(canvas, leg_b, leg_x + (340 - leg_b.shape[1]) // 2, py0 + 50 + (40 - leg_b.shape[0]) // 2)


def draw_zero_cost_matrix(canvas: np.ndarray, m: ZeroCostLoveMatrixWidget, active_slot: int) -> None:
    """3-Row Cambodian Low-Cost / High-Heart Matrix lighting up progressively!"""
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(214, 204, 184), border_w=3)
    rows = [
        (0, GOLD_HONEY, "ដើរលេងមាត់ទន្លេ & អាហារផ្លូវ", "សន្ទនាសប្បាយចិត្ត ($3–$5)", "HIGH JOY"),
        (1, CORAL_BLUSH, "ឆុងតែក្តៅ & ម្ហូបផ្ទះពេលហត់", "កក់ក្តៅជាងហាងថ្លៃ ($2)", "WARM CARE"),
        (2, BOTANICAL_SAGE, "២០ នាទីរាល់យប់គ្មានទូរស័ព្ទ", "ស្ដាប់គ្នាដោយអស់ពីចិត្ត ($0)", "PRICELESS"),
    ]
    rw, rh = m.w - 64, 148
    rx = m.x + 32
    for slot, col, ritual_txt, benefit_txt, badge_txt in rows:
        sy = m.y + 38 + slot * 192
        is_act = active_slot == slot
        is_rev = active_slot >= slot
        fill_c = (255, 253, 248) if is_act else ((246, 241, 230) if is_rev else (236, 229, 214))
        draw_rounded_box(
            canvas, rx, sy, rw, rh, radius=20, fill_rgb=fill_c,
            border_rgb=col if is_rev else (214, 204, 184), border_w=4 if is_act else 2,
            shadow_alpha=0.14 if is_act else 0.05, glow_rgb=col if is_act else None, glow_strength=0.85 if is_act else 0.0,
        )
        r_im = render_khmer_bgra(ritual_txt, font_size=21, max_width=240, hex_color="27221E", align="left")
        b_im = render_khmer_bgra(benefit_txt, font_size=20, max_width=225, hex_color="2B7A5B" if is_rev else "6E655C", align="left")
        g_im = render_khmer_bgra(badge_txt, font_size=17, max_width=165, hex_color="FFFFFF", align="center")

        blend_bgra(canvas, r_im, rx + 20, sy + (rh - r_im.shape[0]) // 2)
        cv2.arrowedLine(canvas, (rx + 272, sy + rh // 2), (rx + 310, sy + rh // 2), rgb_to_bgr(col), 4, cv2.LINE_AA, tipLength=0.35)
        blend_bgra(canvas, b_im, rx + 322, sy + (rh - b_im.shape[0]) // 2)

        px_g = rx + rw - 178
        draw_rounded_box(canvas, px_g, sy + (rh - 52) // 2, 160, 52, radius=14, fill_rgb=col if is_rev else (182, 174, 162), border_w=0, shadow_alpha=0.06)
        blend_bgra(canvas, g_im, px_g + (160 - g_im.shape[1]) // 2, sy + (rh - g_im.shape[0]) // 2)


def draw_love_scene(
    frame: np.ndarray,
    scene: LoveScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    active_slot = 0
    active_voice = "vannak"
    slot_elapsed = local_t
    for item in focus_timeline:
        if item["local_start"] <= local_t <= item["local_end"]:
            active_slot = int(item["focus_slot"])
            active_voice = str(item.get("voice", "vannak"))
            slot_elapsed = max(0.0, local_t - float(item["local_start"]))
            break
    else:
        if focus_timeline:
            active_slot = int(focus_timeline[-1]["focus_slot"])
            active_voice = str(focus_timeline[-1].get("voice", "vannak"))

    enter_u = ease_out_cubic(min(1.0, local_t / 0.42))
    alpha_scene = (1.0 - exit_progress) * enter_u
    slide_y = int((1.0 - enter_u) * 26 - exit_progress * 34)

    # 1. Header
    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, slide_y, alpha_scene)

    # 2. Optional Live Widgets
    if scene.scale_widget is not None and exit_progress < 0.7:
        draw_price_vs_value_scale(frame, scene.scale_widget, active_slot, slot_elapsed, global_t)
    if scene.curve_widget is not None and exit_progress < 0.7:
        draw_happiness_decay_curve(frame, scene.curve_widget, active_slot, slot_elapsed)
    if scene.matrix_widget is not None and exit_progress < 0.7:
        draw_zero_cost_matrix(frame, scene.matrix_widget, active_slot)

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
        border_col = card.accent_rgb if is_active else (214, 204, 184)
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
            bx0, by0 = card.x + 24, card.y + dy + card.h - 24
            bw_max = card.w - 48
            cv2.rectangle(frame, (bx0, by0), (bx0 + bw_max, by0 + 10), rgb_to_bgr((226, 218, 202)), -1)
            fill_u = ease_out_cubic(min(1.0, slot_elapsed / 0.8)) if is_active else (1.0 if is_revealed else 0.15)
            cv2.rectangle(frame, (bx0, by0), (bx0 + int(bw_max * card.bar_ratio * fill_u), by0 + 10), rgb_to_bgr(card.accent_rgb), -1)

    # 5. Expressive Dual Hosts (`វណ្ណៈ` & `កញ្ញា`)
    for st in scene.stickmen:
        is_spk = st.role == active_voice
        draw_couple_value_stickman(frame, st, global_t, active_slot, speaking=is_spk)
