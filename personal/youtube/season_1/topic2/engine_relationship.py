"""
Personal YouTube Season 1 — Topic 2: Warm Dusk Rose-Cream Cafe Editorial Studio Engine (1920x1080 @ 30fps)
Distinct Visual Identity (differentiated from Topic 1 Finance Ledger):
  - Warm Blush-Cream & Dusk Cafe Parchment (#FAF4F1 -> #EEE1DA) with soft sunset lamp glow,
    delicate subtle warm grain & drifting minimal heart-sparkle accents
  - Expressive Hand-Inked Couple Cast (`CoupleStickman`):
      * 'DARA'  (Slate-Navy Casual Sweater / Male Partner)
      * 'BOPHA' (Warm Blush-Rose Cardigan + Long Hair & Hairpin / Female Partner)
      * Poses: phone_scroll (glowing cold blue smartphone!), lonely_sigh, explain_warm,
               put_phone_away, listen_warm, point_left, point_right, heart_together
  - Live Animated Relationship Widgets:
      * `DistanceMeterWidget` (Physical 0.5m vs Emotional 1,000 km -> Healing Heart Bridge!)
      * `PresencePyramidWidget` (3-Tier Animated Attention & Emotional Safety Pyramid)
      * `EditorialCard` (automatic CoreText Khmer rendering for ALL non-ASCII tags/metrics — zero tofu!)
      * `FlowArrow`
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

# Warm Dusk Rose-Cream & Twilight Cafe Palette (RGB)
PAPER_TOP = (250, 244, 240)      # #FAF4F0 warm blush-ivory
PAPER_BOT = (237, 224, 217)      # #EDE0D9 soft sunset cafe parchment
CARD_CREAM = (255, 252, 250)     # #FFFCFA crisp editorial card
CARD_TINT = (247, 238, 233)      # #F7EEE9 muted warm card
INK_DARK = (42, 28, 36)          # #2A1C24 deep espresso-plum ink
INK_MUTED = (114, 92, 102)       # #725C66 warm mauve slate caption

REL_ROSE = (225, 29, 72)         # #E11D48 deep heart rose
REL_CORAL = (234, 88, 12)        # #EA580C warm candlelight coral-amber
REL_AMBER = (217, 119, 6)        # #D97706 golden warmth
REL_SCREEN = (37, 99, 235)       # #2563EB cold smartphone screen blue
REL_TEAL = (13, 148, 136)        # #0D9488 healing sage-teal
REL_PLUM = (124, 58, 237)        # #7C3AED evening calm plum
DARA_NAVY = (96, 125, 162)       # Dara slate-navy sweater
BOPHA_BLUSH = (244, 152, 170)    # Bopha rose-blush cardigan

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
    hex_color: str = "2A1C24",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"rel|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    hex_color: str = "2A1C24",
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


def draw_heart(canvas: np.ndarray, cx: int, cy: int, size: int, color_rgb: Tuple[int, int, int], broken: bool = False) -> None:
    r = max(4, int(size * 0.55))
    c = rgb_to_bgr(color_rgb)
    cv2.circle(canvas, (cx - int(r * 0.62), cy - int(r * 0.25)), r, c, -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx + int(r * 0.62), cy - int(r * 0.25)), r, c, -1, cv2.LINE_AA)
    tri = np.array([
        [cx - int(r * 1.52), cy + int(r * 0.02)],
        [cx + int(r * 1.52), cy + int(r * 0.02)],
        [cx, cy + int(r * 1.75)],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [tri], c, cv2.LINE_AA)
    if broken:
        crack = np.array([
            [cx, cy - int(r * 0.5)],
            [cx - int(r * 0.28), cy + int(r * 0.25)],
            [cx + int(r * 0.24), cy + int(r * 0.72)],
            [cx - int(r * 0.12), cy + int(r * 1.45)],
        ], dtype=np.int32)
        cv2.polylines(canvas, [crack], False, (255, 252, 250), max(2, int(size * 0.14)), cv2.LINE_AA)


def draw_rounded_box(
    canvas: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int = 24,
    fill_rgb: Tuple[int, int, int] = CARD_CREAM,
    border_rgb: Tuple[int, int, int] = (218, 198, 190),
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
        d.rounded_rectangle([ox + 5, oy + 8, ox + w + 5, oy + h + 8], radius=radius, fill=(46, 26, 34, sa))

    d.rounded_rectangle(
        [ox, oy, ox + w, oy + h],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255) if border_w > 0 else None,
        width=border_w,
    )
    blend_bgra(canvas, pil_to_bgra(im), bx0, by0, 1.0)


class CafeBackdrop:
    """Pre-rendered warm blush-ivory sunset cafe backdrop with subtle bokeh warmth."""

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        top = np.array(PAPER_TOP, dtype=np.float32)
        bot = np.array(PAPER_BOT, dtype=np.float32)
        rgb = np.broadcast_to(top * (1.0 - yy[..., None]) + bot * yy[..., None], (H, W, 3)).copy()

        # Soft sunset cafe-lamp glow from upper-right & warm heart-glow from center-left
        g1 = np.clip(1.0 - np.hypot((xx - 0.78) * 1.2, (yy - 0.18) * 1.4), 0.0, 1.0) ** 2.2
        g2 = np.clip(1.0 - np.hypot((xx - 0.22) * 1.1, (yy - 0.72) * 1.3), 0.0, 1.0) ** 2.4
        rgb[:, :, 0] += g1 * 12.0 + g2 * 9.0
        rgb[:, :, 1] += g1 * 6.0 + g2 * 4.0
        rgb[:, :, 2] += g1 * 4.0 + g2 * 6.0

        rng = np.random.default_rng(2027)
        grain = rng.normal(0.0, 2.0, (H, W, 1)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Delicate subtle blush-rose notebook horizontal hairlines (distinct from Topic 1 dot-grid!)
        line_bgr = rgb_to_bgr((232, 218, 212))
        for gy in range(120, H - 60, 64):
            cv2.line(bgr, (120, gy), (W - 120, gy), line_bgr, 1)

        # Subtle cafe floor line near bottom safe edge
        cv2.line(bgr, (140, 962), (W - 140, 962), rgb_to_bgr((214, 194, 186)), 2, cv2.LINE_AA)
        self.base_bgr = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        pulse = 0.5 + 0.5 * math.sin(t * 1.5)
        bar_h = int(154 + 22 * pulse)
        cv2.line(frame, (86, 108), (86, 108 + bar_h), rgb_to_bgr(accent_rgb), 5, cv2.LINE_AA)
        return frame


# ==================== EXPRESSIVE HAND-INKED COUPLE CAST ====================

@dataclass
class CoupleStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "dara"           # "dara" (navy sweater) or "bopha" (rose cardigan + long hair + hairpin)
    default_pose: str = "explain_warm"
    poses_by_slot: Dict[int, str] = field(default_factory=dict)
    facing: int = 1              # 1 right, -1 left


def draw_couple_stickman(
    canvas: np.ndarray,
    st: CoupleStickman,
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
    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(52 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((214, 196, 188)), -1, cv2.LINE_AA)

    bob = math.sin(t * (5.2 if speaking else 2.0)) * (3.5 if speaking else 1.8) * s
    hip = (cx, int(fy - 106 * s + bob * 0.4))
    shoulder = (cx + int(3 * fdir * s), int(fy - 208 * s + bob))
    head = (shoulder[0] + int(2 * fdir * s), int(shoulder[1] - 58 * s))
    hr = int(42 * s)

    # Legs
    cv2.line(canvas, hip, (cx - int(20 * s), int(fy - 50 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx - int(20 * s), int(fy - 50 * s)), (cx - int(28 * s), fy), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, hip, (cx + int(20 * s), int(fy - 50 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx + int(20 * s), int(fy - 50 * s)), (cx + int(28 * s), fy), ink, lw, cv2.LINE_AA)

    # Bopha's long hair silhouette behind head/shoulders
    if st.role == "bopha":
        hair_pts = np.array([
            [head[0] - int(46 * s), head[1] - int(10 * s)],
            [head[0] + int(46 * s), head[1] - int(10 * s)],
            [head[0] + int(50 * s), shoulder[1] + int(42 * s)],
            [head[0] - int(50 * s), shoulder[1] + int(42 * s)],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [hair_pts], ink, cv2.LINE_AA)

    # Outfit torso (Dara slate-navy sweater vs Bopha blush-rose A-line cardigan)
    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + int(8 * s)
    if st.role == "bopha":
        pts_torso = np.array([
            [shoulder[0] - int(22 * s), torso_top],
            [shoulder[0] + int(22 * s), torso_top],
            [hip[0] + int(30 * s), torso_bot],
            [hip[0] - int(30 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(BOPHA_BLUSH), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        # Cute ivory collar V
        cv2.line(canvas, (shoulder[0] - int(10 * s), torso_top), (shoulder[0], torso_top + int(22 * s)), (255, 250, 248), max(2, int(3 * s)), cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(10 * s), torso_top), (shoulder[0], torso_top + int(22 * s)), (255, 250, 248), max(2, int(3 * s)), cv2.LINE_AA)
    else:
        pts_torso = np.array([
            [shoulder[0] - int(26 * s), torso_top],
            [shoulder[0] + int(26 * s), torso_top],
            [hip[0] + int(22 * s), torso_bot],
            [hip[0] - int(22 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(DARA_NAVY), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        cv2.ellipse(canvas, (shoulder[0], torso_top + int(4 * s)), (int(13 * s), int(8 * s)), 0, 0, 180, (248, 244, 240), max(2, int(3 * s)), cv2.LINE_AA)

    # Arms & Props by Pose
    wave = math.sin(t * 5.8) * 12 * s
    if pose == "phone_scroll":
        # Holding glowing cold-blue smartphone in front of face!
        ph_x = shoulder[0] + int(46 * fdir * s)
        ph_y = shoulder[1] + int(10 * s)
        cv2.line(canvas, (shoulder[0] - int(16 * fdir * s), shoulder[1] + int(12 * s)), (ph_x - int(6 * fdir * s), ph_y + int(22 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(12 * s)), (ph_x, ph_y + int(16 * s)), ink, lw, cv2.LINE_AA)
        # Subtle cold blue screen glow cone
        cv2.circle(canvas, (ph_x, ph_y), int(34 * s), rgb_to_bgr((191, 219, 254)), -1, cv2.LINE_AA)
        # Phone rectangle
        pw, ph_h = int(16 * s), int(28 * s)
        cv2.rectangle(canvas, (ph_x - pw // 2, ph_y - ph_h // 2), (ph_x + pw // 2, ph_y + ph_h // 2), rgb_to_bgr(REL_SCREEN), -1)
        cv2.rectangle(canvas, (ph_x - pw // 2, ph_y - ph_h // 2), (ph_x + pw // 2, ph_y + ph_h // 2), ink, 3)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(44 * s), shoulder[1] + int(62 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(84 * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(62 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(84 * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "heart_together":
        # Warm joyful open arms + floating rose heart above head!
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(58 * s), shoulder[1] - int(46 * s - wave * 0.35)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(58 * s), shoulder[1] - int(46 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
        hy = head[1] - int(66 * s + abs(math.sin(t * 3.0)) * 10 * s)
        draw_heart(canvas, head[0], hy, int(18 * s), REL_ROSE, broken=False)
    elif pose == "lonely_sigh":
        # Arms gently crossed/slumped + floating small cracked heart
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(14 * s)), (shoulder[0] - int(12 * s), shoulder[1] + int(68 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(14 * s)), (shoulder[0] + int(12 * s), shoulder[1] + int(68 * s)), ink, lw, cv2.LINE_AA)
        hy = head[1] - int(62 * s + math.sin(t * 2.4) * 5 * s)
        draw_heart(canvas, head[0] + int(32 * fdir * s), hy, int(15 * s), (190, 80, 102), broken=True)
    elif pose == "put_phone_away":
        # Setting phone face-down gently on side + warm open hand
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(54 * s), shoulder[1] + int(52 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(64 * s), shoulder[1] - int(12 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
        # Checkmark badge nearby
        cv2.circle(canvas, (shoulder[0] + int(72 * s), shoulder[1] - int(28 * s)), int(14 * s), rgb_to_bgr(REL_TEAL), -1, cv2.LINE_AA)
    else:  # explain_warm / listen_warm
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(46 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(62 * s), shoulder[1] - int(16 * s + wave * 0.4)), ink, lw, cv2.LINE_AA)

    # Head (warm natural skin + hair cap)
    skin_bgr = rgb_to_bgr((238, 196, 162))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(4, int(5 * s)), cv2.LINE_AA)

    # Bopha's rose hairpin accent
    if st.role == "bopha":
        cv2.circle(canvas, (head[0] + int(26 * s), head[1] - int(26 * s)), max(4, int(7 * s)), rgb_to_bgr(REL_ROSE), -1, cv2.LINE_AA)

    # Facial expressions
    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    if pose == "phone_scroll":
        # Eyes looking slightly down toward phone + blank flat mouth
        cv2.circle(canvas, (head[0] - ex_off + int(3 * fdir * s), ey + int(4 * s)), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off + int(3 * fdir * s), ey + int(4 * s)), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.line(canvas, (head[0] - int(9 * s), head[1] + int(20 * s)), (head[0] + int(9 * s), head[1] + int(20 * s)), ink, 3, cv2.LINE_AA)
    elif pose == "lonely_sigh":
        cv2.circle(canvas, (head[0] - ex_off, ey + int(2 * s)), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey + int(2 * s)), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (head[0], head[1] + int(24 * s)), (int(11 * s), int(6 * s)), 0, 190, 350, ink, 3, cv2.LINE_AA)
    else:
        # Warm gentle eyes & rosy cheeks
        cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
        if st.role == "bopha":
            cv2.circle(canvas, (head[0] - int(22 * s), ey + int(11 * s)), int(5 * s), rgb_to_bgr((248, 175, 185)), -1, cv2.LINE_AA)
            cv2.circle(canvas, (head[0] + int(22 * s), ey + int(11 * s)), int(5 * s), rgb_to_bgr((248, 175, 185)), -1, cv2.LINE_AA)
        if speaking:
            open_h = int((5 + 4 * abs(math.sin(t * 13.0))) * s)
            cv2.ellipse(canvas, (head[0], head[1] + int(19 * s)), (int(10 * s), open_h), 0, 0, 360, ink, -1, cv2.LINE_AA)
        else:
            cv2.ellipse(canvas, (head[0], head[1] + int(17 * s)), (int(13 * s), int(8 * s)), 0, 10, 170, ink, 3, cv2.LINE_AA)

    # Clean auto-sized nameplate pill under feet (zero clipping!)
    lbl_fs = max(16, int(19 * s))
    lbl = render_khmer_bgra(st.name, font_size=lbl_fs, max_width=max(240, int(260 * s)), hex_color="FFFFFF", align="center")
    pill_w = max(int(116 * s), lbl.shape[1] + 28)
    pill_h = max(int(34 * s), lbl.shape[0] + 16)
    px = max(20, min(W - pill_w - 20, cx - pill_w // 2))
    py = fy + int(12 * s)
    badge_bg = REL_ROSE if st.role == "bopha" else DARA_NAVY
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
    accent_rgb: Tuple[int, int, int] = REL_ROSE
    tag: str = ""
    title_km: str = ""
    body_km: str = ""
    metric: str = ""
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class DistanceMeterWidget:
    """Scene 3 visual: Physical 0.5m vs Emotional 1,000 km -> Healing Heart Bridge!"""
    x: int
    y: int
    w: int
    h: int


@dataclass
class PresencePyramidWidget:
    """Scene 6 visual: 3-Tier Animated Presence & Emotional Safety Pyramid!"""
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
    color_rgb: Tuple[int, int, int] = REL_ROSE


@dataclass
class RelationshipScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = REL_ROSE
    cards: List[EditorialCard] = field(default_factory=list)
    distance_widget: Optional[DistanceMeterWidget] = None
    pyramid_widget: Optional[PresencePyramidWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[CoupleStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: RelationshipScene) -> np.ndarray:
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
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="2A1C24", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="725C66", align="left")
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
        t_im = render_khmer_png(card.title_km, font_size=t_sz, max_width=card.w - pad * 2, hex_color="2A1C24", align="left")
        im.alpha_composite(t_im, (pad, y_cur))
        y_cur += t_im.height + 6

    if card.body_km:
        avail_h = card.h - bottom_reserve - y_cur
        b_im = render_khmer_png(card.body_km, font_size=22, max_width=card.w - pad * 2, hex_color="5C4752", align="left")
        if b_im.height > avail_h:
            b_im = render_khmer_png(card.body_km, font_size=19, max_width=card.w - pad * 2, hex_color="5C4752", align="left")
        if avail_h > 10:
            if b_im.height > avail_h:
                b_im = b_im.crop((0, 0, b_im.width, max(1, avail_h)))
            im.alpha_composite(b_im, (pad, y_cur))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_distance_widget(canvas: np.ndarray, w: DistanceMeterWidget, active_slot: int, slot_elapsed: float, t: float) -> None:
    """Animated Phubbing Gap Visual: Physical 0.5m vs Emotional 1,000 km -> Healing Heart Bridge!"""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(215, 192, 184), border_w=3)
    ink = rgb_to_bgr(INK_DARK)
    cx = w.x + w.w // 2

    # Top Section: Physical Distance (0.5m sitting side-by-side)
    t_phys = render_khmer_bgra("ចម្ងាយរាងកាយ៖ 0.5 ម៉ែត្រ (អង្គុយជាប់គ្នា)", font_size=25, max_width=w.w - 48, hex_color="2A1C24", align="center")
    blend_bgra(canvas, t_phys, cx - t_phys.shape[1] // 2, w.y + 26)
    y_phys = w.y + 116
    cv2.line(canvas, (cx - 95, y_phys), (cx + 95, y_phys), rgb_to_bgr((180, 165, 160)), 4, cv2.LINE_AA)
    cv2.circle(canvas, (cx - 105, y_phys), 22, rgb_to_bgr(DARA_NAVY), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx + 105, y_phys), 22, rgb_to_bgr(BOPHA_BLUSH), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx - 105, y_phys), 22, ink, 3, cv2.LINE_AA)
    cv2.circle(canvas, (cx + 105, y_phys), 22, ink, 3, cv2.LINE_AA)
    lbl_05 = render_khmer_bgra("0.5 m", font_size=22, max_width=140, hex_color="725C66", align="center")
    blend_bgra(canvas, lbl_05, cx - lbl_05.shape[1] // 2, y_phys - 38)

    # Divider line
    cv2.line(canvas, (w.x + 42, w.y + 178), (w.x + w.w - 42, w.y + 178), rgb_to_bgr((232, 218, 212)), 2)

    # Middle Section: Emotional Distance (Cold Phone Wall pulling hearts 1,000 km apart!)
    is_healed = active_slot >= 2
    prog = ease_out_cubic(min(1.0, slot_elapsed / 1.1))
    gap_half = int(285 - (170 * prog if is_healed else 0))

    emo_title = (
        "ស្ពានបេះដូងតភ្ជាប់វិញ៖ ដាក់ទូរស័ព្ទផ្កាប់មុខ!"
        if is_healed
        else "ចម្ងាយផ្លូវចិត្តពេលមើលទូរស័ព្ទ៖ 1,000 គីឡូម៉ែត្រ!"
    )
    emo_hex = "0D9488" if is_healed else "2563EB"
    t_emo = render_khmer_bgra(emo_title, font_size=25, max_width=w.w - 48, hex_color=emo_hex, align="center")
    blend_bgra(canvas, t_emo, cx - t_emo.shape[1] // 2, w.y + 206)

    y_emo = w.y + 340
    left_x, right_x = cx - gap_half, cx + gap_half

    if not is_healed:
        # Dashed cold-blue separation line + glowing smartphone wall in center
        for sx in range(left_x + 36, right_x - 36, 26):
            cv2.line(canvas, (sx, y_emo), (min(sx + 14, right_x - 36), y_emo), rgb_to_bgr(REL_SCREEN), 4, cv2.LINE_AA)
        # Glowing phone icon barrier right in the middle
        pulse_r = int(52 + 6 * math.sin(t * 4.5))
        cv2.circle(canvas, (cx, y_emo), pulse_r, rgb_to_bgr((219, 234, 254)), -1, cv2.LINE_AA)
        cv2.rectangle(canvas, (cx - 26, y_emo - 44), (cx + 26, y_emo + 44), rgb_to_bgr(REL_SCREEN), -1)
        cv2.rectangle(canvas, (cx - 26, y_emo - 44), (cx + 26, y_emo + 44), ink, 4)
        lbl_wall = render_khmer_bgra("ជញ្ជាំងអេក្រង់ (PHUBBING)", font_size=21, max_width=320, hex_color="2563EB", align="center")
        blend_bgra(canvas, lbl_wall, cx - lbl_wall.shape[1] // 2, y_emo + 64)
        draw_heart(canvas, left_x, y_emo, 28, DARA_NAVY, broken=(active_slot >= 1))
        draw_heart(canvas, right_x, y_emo, 28, REL_ROSE, broken=(active_slot >= 1))
    else:
        # Warm glowing emerald-rose bridge connecting both hearts!
        cv2.line(canvas, (left_x + 28, y_emo), (right_x - 28, y_emo), rgb_to_bgr(REL_TEAL), 8, cv2.LINE_AA)
        draw_heart(canvas, left_x, y_emo, 30, DARA_NAVY, broken=False)
        draw_heart(canvas, right_x, y_emo, 30, REL_ROSE, broken=False)
        draw_heart(canvas, cx, y_emo - int(4 * abs(math.sin(t * 3.5))), 26, REL_AMBER, broken=False)
        lbl_ok = render_khmer_bgra("ភ្នែកសម្លឹងភ្នែក → បេះដូងជិតគ្នាវិញ!", font_size=22, max_width=460, hex_color="0D9488", align="center")
        blend_bgra(canvas, lbl_ok, cx - lbl_ok.shape[1] // 2, y_emo + 62)

    # Bottom Insight Box inside widget
    box_bg = (236, 253, 245) if is_healed else (239, 246, 255)
    box_bd = REL_TEAL if is_healed else REL_SCREEN
    draw_rounded_box(canvas, w.x + 34, w.y + w.h - 118, w.w - 68, 86, radius=18, fill_rgb=box_bg, border_rgb=box_bd, border_w=2, shadow_alpha=0.05)
    b_txt = (
        "ដាក់ទូរស័ព្ទចុះតែ ១ វិនាទី = ប្រាប់ដៃគូថា «អ្នកសំខាន់បំផុត!»"
        if is_healed
        else "រាល់ការក្រឡេកមើលទូរស័ព្ទ = កាត់ផ្តាច់អារម្មណ៍កក់ក្តៅភ្លាមៗ!"
    )
    b_im = render_khmer_bgra(b_txt, font_size=22, max_width=w.w - 104, hex_color="2A1C24", align="center")
    blend_bgra(canvas, b_im, cx - b_im.shape[1] // 2, w.y + w.h - 118 + (86 - b_im.shape[0]) // 2)


def draw_presence_pyramid(canvas: np.ndarray, p: PresencePyramidWidget, active_slot: int, slot_elapsed: float) -> None:
    """3-Tier Animated Presence Pyramid (Base: Phone Down -> Mid: Listen -> Peak: Emotional Safety)."""
    draw_rounded_box(canvas, p.x, p.y, p.w, p.h, radius=24, fill_rgb=CARD_CREAM, border_rgb=(215, 192, 184), border_w=3)
    cx = p.x + p.w // 2
    ink = rgb_to_bgr(INK_DARK)

    # Tiers ordered bottom -> top: slot 0 = base, slot 1 = middle, slot 2 = apex!
    tiers = [
        (0, REL_SCREEN, "កម្រិត ១៖ វត្តមានស្អាត", "ដាក់ទូរស័ព្ទផ្កាប់មុខ", p.y + 420, 620, 148),
        (1, REL_AMBER, "កម្រិត ២៖ ស្តាប់ដើម្បីយល់", "មិនប្រញាប់កាត់សេចក្តី", p.y + 244, 470, 152),
        (2, REL_ROSE, "កម្រិត ៣៖ សុវត្ថិភាពចិត្ត", "សម្លឹងភ្នែក & កាន់ដៃគ្នា", p.y + 62, 330, 158),
    ]

    for slot, col, title, sub, ty, tw, th in tiers:
        is_act = active_slot == slot
        is_rev = active_slot >= slot
        fill_c = col if is_act else (tuple(int(c * 0.35 + 255 * 0.65) for c in col) if is_rev else (240, 232, 228))
        tx0 = cx - tw // 2
        draw_rounded_box(
            canvas, tx0, ty, tw, th, radius=22,
            fill_rgb=fill_c, border_rgb=col if is_rev else (205, 192, 186),
            border_w=4 if is_act else 2, shadow_alpha=0.14 if is_act else 0.05,
            glow_rgb=col if is_act else None, glow_strength=0.9 if is_act else 0.0,
        )
        t_hex = "FFFFFF" if is_act else "2A1C24"
        s_hex = "FFF5F7" if is_act else "5C4752"
        t_im = render_khmer_bgra(title, font_size=26 if tw > 400 else 23, max_width=tw - 24, hex_color=t_hex, align="center")
        s_im = render_khmer_bgra(sub, font_size=20, max_width=tw - 24, hex_color=s_hex, align="center")
        tot_h = t_im.shape[0] + 10 + s_im.shape[0]
        y0 = ty + (th - tot_h) // 2
        blend_bgra(canvas, t_im, cx - t_im.shape[1] // 2, y0)
        blend_bgra(canvas, s_im, cx - s_im.shape[1] // 2, y0 + t_im.shape[0] + 10)

    # Floating heart crown above apex on slot 2!
    if active_slot >= 2:
        draw_heart(canvas, cx, p.y + 34, 18, REL_ROSE, broken=False)


def draw_relationship_scene(
    frame: np.ndarray,
    scene: RelationshipScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    active_slot = 0
    active_voice = "bopha"
    slot_elapsed = local_t
    for item in focus_timeline:
        if item["local_start"] <= local_t <= item["local_end"]:
            active_slot = int(item["focus_slot"])
            active_voice = str(item.get("voice", "bopha"))
            slot_elapsed = max(0.0, local_t - float(item["local_start"]))
            break
    else:
        if focus_timeline:
            active_slot = int(focus_timeline[-1]["focus_slot"])
            active_voice = str(focus_timeline[-1].get("voice", "bopha"))

    enter_u = ease_out_cubic(min(1.0, local_t / 0.42))
    alpha_scene = (1.0 - exit_progress) * enter_u
    slide_y = int((1.0 - enter_u) * 26 - exit_progress * 34)

    # 1. Header
    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, slide_y, alpha_scene)

    # 2. Optional Live Widgets
    if scene.distance_widget is not None and exit_progress < 0.7:
        draw_distance_widget(frame, scene.distance_widget, active_slot, slot_elapsed, global_t)
    if scene.pyramid_widget is not None and exit_progress < 0.7:
        draw_presence_pyramid(frame, scene.pyramid_widget, active_slot, slot_elapsed)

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
        border_col = card.accent_rgb if is_active else (218, 198, 190)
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
            cv2.rectangle(frame, (bx0, by0), (bx0 + bw, by0 + 12), rgb_to_bgr((232, 218, 212)), -1)
            fill_u = ease_out_cubic(min(1.0, (slot_elapsed if is_active else (1.0 if is_revealed else 0.0)) / 0.85))
            fw = int(bw * card.bar_ratio * fill_u)
            if fw > 2:
                cv2.rectangle(frame, (bx0, by0), (bx0 + fw, by0 + 12), rgb_to_bgr(card.accent_rgb), -1)

    # 5. Expressive Hand-Inked Couple Cast
    if exit_progress < 0.75:
        for st in scene.stickmen:
            is_speaking = (st.role == active_voice) and (local_t > 0.15)
            draw_couple_stickman(frame, st, global_t, active_slot, speaking=is_speaking)
