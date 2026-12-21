"""
Personal YouTube Season 1 — Topic 7: Soft Twilight-Lavender & Warm Ivory Mind-Studio Engine (1920x1080 @ 30fps)
Distinct Personal-Channel Visual Identity (differentiated from Topics 1–6):
  - Soft Twilight-Lavender Ivory Paper (#F7F4FC -> #E9E3F5) with gentle concentric zen-ripple arcs
    and Deep Plum-Ink (#241D30)
  - Expressive Hand-Inked Cast (`MindStickman`):
      * 'LINA'   (លីណា — Soft Rose-Plum Cardigan + Ponytail & Gold Hairpin)
      * 'PISETH' (ពិសិដ្ឋ — Calm Teal-Indigo Overshirt)
      * Poses: phone_down, sad_compare, mirror_check, explain_calm, point_left, point_right, water_garden, celebrate_peace
  - 3 Custom Live Animated Comparison & Self-Worth Widgets:
      * `HighlightVsBehindWidget` (1% Online Highlight Reel vs 99% Unseen Behind-the-Scenes)
      * `TimelineBloomWidget` (Different Timelines / Bamboo Roots vs Early Bloom Curves)
      * `ComparisonDetoxMatrixWidget` (3-Row Mute -> Learn -> Gratitude Swap Matrix)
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

# Soft Twilight-Lavender & Warm Ivory Mind-Studio Palette (RGB)
PAPER_TOP = (247, 244, 252)       # #F7F4FC soft lavender ivory
PAPER_BOT = (233, 227, 245)       # #E9E3F5 calm twilight mist
CARD_WHITE = (255, 255, 255)      # #FFFFFF crisp editorial card
CARD_TINT = (242, 238, 250)       # #F2EEFA muted lavender card
INK_DARK = (36, 29, 48)           # #241D30 deep plum charcoal ink
INK_MUTED = (104, 94, 122)        # #685E7A soft slate-violet caption

IRIS_PLUM = (109, 40, 217)        # #6D28D9 calm iris purple
SUNSET_AMBER = (217, 119, 6)      # #D97706 warm golden amber
CALM_TEAL = (13, 148, 136)        # #0D9488 peaceful teal growth
ROSE_ENVY = (219, 39, 119)        # #DB2777 comparison rose
SOFT_BLUE = (59, 130, 246)        # #3B82F6 screen blue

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
    hex_color: str = "241D30",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"cmp7|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    hex_color: str = "241D30",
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
    border_rgb: Tuple[int, int, int] = (212, 204, 228),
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
        d.rounded_rectangle([ox + 5, oy + 8, ox + w + 5, oy + h + 8], radius=radius, fill=(36, 29, 48, sa))

    d.rounded_rectangle(
        [ox, oy, ox + w, oy + h],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255) if border_w > 0 else None,
        width=border_w,
    )
    blend_bgra(canvas, pil_to_bgra(im), bx0, by0, 1.0)


class LavenderMindBackdrop:
    """Pre-rendered soft twilight-lavender ivory studio with delicate concentric ripple arcs."""

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        top = np.array(PAPER_TOP, dtype=np.float32)
        bot = np.array(PAPER_BOT, dtype=np.float32)
        rgb = np.broadcast_to(top * (1.0 - yy[..., None]) + bot * yy[..., None], (H, W, 3)).copy()

        g1 = np.clip(1.0 - np.hypot((xx - 0.30) * 1.1, (yy - 0.20) * 1.3), 0.0, 1.0) ** 2.2
        rgb[:, :, 0] += g1 * 5.0
        rgb[:, :, 1] += g1 * 4.0
        rgb[:, :, 2] += g1 * 7.0

        rng = np.random.default_rng(7072)
        grain = rng.normal(0.0, 1.8, (H, W, 1)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Delicate concentric zen-ripple arcs anchored top-right (distinct from Topics 1–6!)
        rip_bgr = rgb_to_bgr((218, 210, 236))
        for r in (90, 155, 220, 285):
            cv2.circle(bgr, (W - 60, 80), r, rip_bgr, 1, cv2.LINE_AA)

        # Soft floor baseline near bottom safe edge
        cv2.line(bgr, (140, 962), (W - 140, 962), rgb_to_bgr((202, 192, 220)), 2, cv2.LINE_AA)
        self.base_bgr = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        pulse = 0.5 + 0.5 * math.sin(t * 1.5)
        bar_h = int(152 + 20 * pulse)
        cv2.line(frame, (86, 108), (86, 108 + bar_h), rgb_to_bgr(accent_rgb), 5, cv2.LINE_AA)
        return frame


# ==================== EXPRESSIVE HAND-INKED CAST ====================

@dataclass
class MindStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "lina"           # "lina" (rose-plum cardigan + ponytail) or "piseth" (calm teal-indigo overshirt)
    default_pose: str = "explain_calm"
    poses_by_slot: Dict[int, str] = field(default_factory=dict)
    facing: int = 1              # 1 right, -1 left


def draw_mind_stickman(
    canvas: np.ndarray,
    st: MindStickman,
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

    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(52 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((206, 198, 222)), -1, cv2.LINE_AA)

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

    # Lina ponytail
    if st.role == "lina":
        pony_x = head[0] - int(36 * fdir * s)
        pony_pts = np.array([
            [head[0] - int(24 * fdir * s), head[1] - int(18 * s)],
            [pony_x - int(18 * fdir * s), head[1] + int(22 * s)],
            [pony_x - int(6 * fdir * s), head[1] + int(50 * s)],
            [head[0] - int(10 * fdir * s), head[1] + int(10 * s)],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pony_pts], ink, cv2.LINE_AA)

    # Torso outfit
    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + (int(14 * s) if st.role == "lina" else int(8 * s))
    if st.role == "lina":
        pts_torso = np.array([
            [shoulder[0] - int(23 * s), torso_top],
            [shoulder[0] + int(23 * s), torso_top],
            [hip[0] + int(30 * s), torso_bot],
            [hip[0] - int(30 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(ROSE_ENVY), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        v_pts = np.array([
            [shoulder[0] - int(10 * s), torso_top],
            [shoulder[0] + int(10 * s), torso_top],
            [shoulder[0], torso_top + int(34 * s)],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [v_pts], (255, 255, 255), cv2.LINE_AA)
    else:
        pts_torso = np.array([
            [shoulder[0] - int(26 * s), torso_top],
            [shoulder[0] + int(26 * s), torso_top],
            [hip[0] + int(23 * s), torso_bot],
            [hip[0] - int(23 * s), torso_bot],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(CALM_TEAL), cv2.LINE_AA)
        cv2.polylines(canvas, [pts_torso], True, ink, max(3, int(4 * s)), cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0], torso_top + int(2 * s)), (shoulder[0], torso_top + int(30 * s)), ink, 2, cv2.LINE_AA)

    wave = math.sin(t * 5.6) * 11 * s
    if pose == "phone_down":
        hand_p = (shoulder[0] + int(48 * fdir * s), shoulder[1] + int(14 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(56 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_p, ink, lw, cv2.LINE_AA)
        pw, ph = int(14 * s), int(26 * s)
        cv2.rectangle(canvas, (hand_p[0] - pw, hand_p[1] - ph), (hand_p[0] + pw, hand_p[1] + int(6 * s)), rgb_to_bgr(SOFT_BLUE), -1)
        cv2.rectangle(canvas, (hand_p[0] - pw, hand_p[1] - ph), (hand_p[0] + pw, hand_p[1] + int(6 * s)), ink, 2)
    elif pose == "sad_compare":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(42 * s), shoulder[1] + int(62 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(42 * s), shoulder[1] + int(62 * s)), ink, lw, cv2.LINE_AA)
    elif pose == "water_garden":
        hand_g = (shoulder[0] + int(58 * fdir * s), shoulder[1] + int(4 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(56 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_g, ink, lw, cv2.LINE_AA)
        # Small glowing sprout leaf badge
        cv2.circle(canvas, (hand_g[0], hand_g[1] - int(14 * s)), int(14 * s), rgb_to_bgr(CALM_TEAL), -1, cv2.LINE_AA)
        cv2.circle(canvas, (hand_g[0], hand_g[1] - int(14 * s)), int(14 * s), ink, 2, cv2.LINE_AA)
    elif pose == "mirror_check":
        hand_m = (shoulder[0] + int(56 * fdir * s), shoulder[1] - int(10 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(42 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_m, ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (hand_m[0], hand_m[1] - int(16 * s)), int(16 * s), rgb_to_bgr(IRIS_PLUM), -1, cv2.LINE_AA)
        cv2.circle(canvas, (hand_m[0], hand_m[1] - int(16 * s)), int(11 * s), (235, 240, 255), -1, cv2.LINE_AA)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(44 * s), shoulder[1] + int(60 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(82 * s), shoulder[1] - int(12 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(60 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(82 * s), shoulder[1] - int(12 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "celebrate_peace":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] - int(58 * s), shoulder[1] - int(52 * s - wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] + int(58 * s), shoulder[1] - int(52 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (head[0], head[1] - int(68 * s)), int(16 * s), rgb_to_bgr(SUNSET_AMBER), -1, cv2.LINE_AA)
        cv2.circle(canvas, (head[0], head[1] - int(68 * s)), int(16 * s), ink, 2, cv2.LINE_AA)
    else:  # explain_calm
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * fdir * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(60 * fdir * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)

    # Head
    skin_bgr = rgb_to_bgr((238, 196, 158))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(4, int(5 * s)), cv2.LINE_AA)

    if st.role == "lina":
        cv2.circle(canvas, (head[0] - int(35 * fdir * s), head[1] + int(9 * s)), max(3, int(4 * s)), rgb_to_bgr(SUNSET_AMBER), -1, cv2.LINE_AA)

    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
    if pose in ("sad_compare", "phone_down"):
        cv2.ellipse(canvas, (head[0], head[1] + int(24 * s)), (int(11 * s), int(6 * s)), 0, 195, 345, ink, 3, cv2.LINE_AA)
    elif speaking:
        open_h = int((5 + 4 * abs(math.sin(t * 13.0))) * s)
        cv2.ellipse(canvas, (head[0], head[1] + int(19 * s)), (int(10 * s), open_h), 0, 0, 360, ink, -1, cv2.LINE_AA)
    else:
        cv2.ellipse(canvas, (head[0], head[1] + int(17 * s)), (int(13 * s), int(8 * s)), 0, 10, 170, ink, 3, cv2.LINE_AA)

    lbl_fs = max(16, int(19 * s))
    lbl = render_khmer_bgra(st.name, font_size=lbl_fs, max_width=max(240, int(260 * s)), hex_color="FFFFFF", align="center")
    pill_w = max(int(116 * s), lbl.shape[1] + 28)
    pill_h = max(int(34 * s), lbl.shape[0] + 16)
    px = max(20, min(W - pill_w - 20, cx - pill_w // 2))
    py = fy + int(12 * s)
    badge_bg = ROSE_ENVY if st.role == "lina" else CALM_TEAL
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
    accent_rgb: Tuple[int, int, int] = IRIS_PLUM
    tag: str = ""
    title_km: str = ""
    body_km: str = ""
    metric: str = ""
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class HighlightVsBehindWidget:
    """Scene 3 visual: 1% Curated Highlight Reel vs 99% Unseen Behind-the-Scenes."""
    x: int
    y: int
    w: int
    h: int


@dataclass
class TimelineBloomWidget:
    """Scene 5 visual: Different Seasons, Different Bloom Times (Bamboo Roots vs Early Bloom)."""
    x: int
    y: int
    w: int
    h: int


@dataclass
class ComparisonDetoxMatrixWidget:
    """Scene 7 visual: 3-Row Swap Matrix from Comparison -> Peace & Gratitude."""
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
    color_rgb: Tuple[int, int, int] = IRIS_PLUM


@dataclass
class MindScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = IRIS_PLUM
    cards: List[EditorialCard] = field(default_factory=list)
    stage_widget: Optional[HighlightVsBehindWidget] = None
    bloom_widget: Optional[TimelineBloomWidget] = None
    detox_widget: Optional[ComparisonDetoxMatrixWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[MindStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: MindScene) -> np.ndarray:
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
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="241D30", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="685E7A", align="left")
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
        t_im = render_khmer_png(card.title_km, font_size=t_sz, max_width=card.w - pad * 2, hex_color="241D30", align="left")
        im.alpha_composite(t_im, (pad, y_cur))
        y_cur += t_im.height + 6

    if card.body_km:
        avail_h = card.h - bottom_reserve - y_cur
        b_im = render_khmer_png(card.body_km, font_size=22, max_width=card.w - pad * 2, hex_color="574D68", align="left")
        if b_im.height > avail_h:
            b_im = render_khmer_png(card.body_km, font_size=19, max_width=card.w - pad * 2, hex_color="574D68", align="left")
        if avail_h > 10:
            if b_im.height > avail_h:
                b_im = b_im.crop((0, 0, b_im.width, max(1, avail_h)))
            im.alpha_composite(b_im, (pad, y_cur))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_highlight_vs_bts(canvas: np.ndarray, w: HighlightVsBehindWidget, active_slot: int) -> None:
    """Split Stage Frame: 1% Curated Highlight Reel vs 99% Unseen Behind-the-Scenes."""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_WHITE, border_rgb=(212, 204, 228), border_w=3)
    cx = w.x + w.w // 2

    hdr = render_khmer_bgra("រូបភាពពិត៖ 1% លើឆាក (Highlight) vs 99% ក្រោយឆាក (Reality)", font_size=22, max_width=w.w - 60, hex_color="241D30", align="center")
    blend_bgra(canvas, hdr, cx - hdr.shape[1] // 2, w.y + 24)

    box_w, box_h = 344, 340
    lx, rx = w.x + 48, w.x + w.w - 48 - box_w
    by = w.y + 102

    # Left: 1% Highlight Reel
    is_left = active_slot == 0
    draw_rounded_box(
        canvas, lx, by, box_w, box_h, radius=22,
        fill_rgb=(254, 242, 248) if is_left else (246, 242, 250),
        border_rgb=ROSE_ENVY if active_slot >= 0 else (200, 190, 215), border_w=4 if is_left else 2,
        shadow_alpha=0.12 if is_left else 0.05, glow_rgb=ROSE_ENVY if is_left else None, glow_strength=0.8 if is_left else 0.0,
    )
    draw_rounded_box(canvas, lx + 28, by + 24, box_w - 56, 52, radius=14, fill_rgb=ROSE_ENVY, border_w=0, shadow_alpha=0.05)
    lp = render_khmer_bgra("1% ON STAGE", font_size=20, max_width=240, hex_color="FFFFFF", align="center")
    blend_bgra(canvas, lp, lx + (box_w - lp.shape[1]) // 2, by + 24 + (52 - lp.shape[0]) // 2)
    lt = render_khmer_bgra("• ស្នាមញញឹម & កន្លែងដើរលេង\n• ពានរង្វាន់ & ឡើងតំណែង\n• រូបថតកាត់តស្អាតឥតខ្ចោះ", font_size=20, max_width=300, hex_color="241D30", align="left")
    blend_bgra(canvas, lt, lx + 24, by + 114)

    # Right: 99% Behind the Scenes
    is_right = active_slot >= 1
    draw_rounded_box(
        canvas, rx, by, box_w, box_h, radius=22,
        fill_rgb=(240, 249, 248) if is_right else (246, 242, 250),
        border_rgb=CALM_TEAL if is_right else (200, 190, 215), border_w=4 if active_slot == 1 else 2,
        shadow_alpha=0.12 if active_slot == 1 else 0.05, glow_rgb=CALM_TEAL if active_slot == 1 else None, glow_strength=0.8 if active_slot == 1 else 0.0,
    )
    draw_rounded_box(canvas, rx + 28, by + 24, box_w - 56, 52, radius=14, fill_rgb=CALM_TEAL if is_right else (175, 168, 188), border_w=0, shadow_alpha=0.05)
    rp = render_khmer_bgra("99% REAL LIFE", font_size=20, max_width=240, hex_color="FFFFFF", align="center")
    blend_bgra(canvas, rp, rx + (box_w - rp.shape[1]) // 2, by + 24 + (52 - rp.shape[0]) // 2)
    rt = render_khmer_bgra("• យប់ហត់នឿយ & ការបរាជ័យ\n• សម្ពាធបំណុល & គ្រួសារ\n• ការខិតខំស្ងាត់ៗរាល់ថ្ងៃ", font_size=20, max_width=300, hex_color="241D30", align="left")
    blend_bgra(canvas, rt, rx + 24, by + 114)

    # Center "≠" indicator
    neq_im = render_khmer_bgra("≠", font_size=40, max_width=60, hex_color="6D28D9", align="center")
    blend_bgra(canvas, neq_im, cx - neq_im.shape[1] // 2, by + box_h // 2 - neq_im.shape[0] // 2)

    # Bottom conclusion banner
    is_sum = active_slot >= 2
    b_col = IRIS_PLUM if is_sum else SUNSET_AMBER
    draw_rounded_box(
        canvas, w.x + 48, w.y + 492, w.w - 96, 86, radius=18,
        fill_rgb=(243, 238, 255) if is_sum else (255, 248, 235),
        border_rgb=b_col, border_w=3, shadow_alpha=0.05,
    )
    bt = render_khmer_bgra("កុំយក 99% ជីវិតពិតយើង មកប្រៀបនឹង 1% កាត់តរបស់គេ!", font_size=22, max_width=w.w - 130, hex_color=f"{b_col[0]:02X}{b_col[1]:02X}{b_col[2]:02X}", align="center")
    blend_bgra(canvas, bt, cx - bt.shape[1] // 2, w.y + 492 + (86 - bt.shape[0]) // 2)


def draw_timeline_bloom(canvas: np.ndarray, g: TimelineBloomWidget, active_slot: int, slot_elapsed: float) -> None:
    """Animated Dual-Curve Bamboo vs Early-Bloom Timeline Chart."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_WHITE, border_rgb=(212, 204, 228), border_w=3)
    px0, py0 = g.x + 74, g.y + 112
    px1, py1 = g.x + g.w - 50, g.y + g.h - 102
    ink = rgb_to_bgr(INK_DARK)
    grid = rgb_to_bgr((228, 222, 240))

    hdr = render_khmer_bgra("ម្នាក់ៗមានរដូវកាលរីកផ្កាផ្សេងគ្នា — យឺតបន្តិច មិនមែនចាញ់ទេ!", font_size=21, max_width=g.w - 70, hex_color="241D30", align="center")
    blend_bgra(canvas, hdr, g.x + (g.w - hdr.shape[1]) // 2, g.y + 24)

    for frac in (0.25, 0.50, 0.75, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    for xf, lbl in [(0.08, "អាយុ ២២"), (0.36, "អាយុ ២៦"), (0.65, "អាយុ ៣០"), (0.93, "អាយុ ៣៥")]:
        lx = int(px0 + xf * (px1 - px0))
        cv2.line(canvas, (lx, py1 - 5), (lx, py1 + 6), ink, 2)
        lim = render_khmer_bgra(lbl, font_size=18, max_width=155, hex_color="685E7A", align="center")
        blend_bgra(canvas, lim, lx - lim.shape[1] // 2, py1 + 14)

    steps = 80
    # Curve A: Early bloomer (rises fast at 22-26 then plateaus calmly around 0.62)
    u_a = ease_out_cubic(min(1.0, slot_elapsed / 0.85)) if active_slot == 0 else 1.0
    pts_a = []
    for i in range(steps + 1):
        s = i / steps
        if s > u_a:
            break
        val = max(0.08, min(0.86, 0.14 + 0.50 * (1.0 - math.exp(-s * 4.5))))
        pts_a.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
    if len(pts_a) >= 2:
        cv2.polylines(canvas, [np.array(pts_a, dtype=np.int32)], False, rgb_to_bgr(SUNSET_AMBER), 6, cv2.LINE_AA)

    # Curve B: Bamboo growth (deep roots 22-28 -> shoots upward gracefully past 0.86!)
    if active_slot >= 1:
        u_b = ease_out_cubic(min(1.0, slot_elapsed / 0.95)) if active_slot == 1 else 1.0
        pts_b = []
        for i in range(steps + 1):
            s = i / steps
            if s > u_b:
                break
            val = max(0.08, min(0.86, 0.12 + 0.72 * (s ** 2.1)))
            pts_b.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
        if len(pts_b) >= 2:
            cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, rgb_to_bgr(CALM_TEAL), 7, cv2.LINE_AA)
            if u_b > 0.90:
                cv2.circle(canvas, tuple(pts_b[-1]), 10, rgb_to_bgr(CALM_TEAL), -1, cv2.LINE_AA)

    # Legend pills cleanly parked in upper-left open zone
    leg_x = px0 + 22
    draw_rounded_box(canvas, leg_x, py0 + 6, 310, 42, radius=12, fill_rgb=(255, 248, 235), border_rgb=SUNSET_AMBER, border_w=2, shadow_alpha=0.04)
    la = render_khmer_bgra("អ្នករីកលឿន៖ លូតតាំងពីអាយុ ២២", font_size=16, max_width=290, hex_color="B45309", align="center")
    blend_bgra(canvas, la, leg_x + (310 - la.shape[1]) // 2, py0 + 6 + (42 - la.shape[0]) // 2)

    draw_rounded_box(canvas, leg_x, py0 + 54, 310, 42, radius=12, fill_rgb=(236, 250, 248), border_rgb=CALM_TEAL, border_w=2, shadow_alpha=0.04)
    lb = render_khmer_bgra("ដើមឫស្សី៖ ចាក់ឫសជ្រៅ → រីកខ្លាំង!", font_size=16, max_width=290, hex_color="0D9488", align="center")
    blend_bgra(canvas, lb, leg_x + (310 - lb.shape[1]) // 2, py0 + 54 + (42 - lb.shape[0]) // 2)


def draw_detox_matrix(canvas: np.ndarray, m: ComparisonDetoxMatrixWidget, active_slot: int) -> None:
    """3-Row Comparison Detox Swap Matrix lighting up progressively."""
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=24, fill_rgb=CARD_WHITE, border_rgb=(212, 204, 228), border_w=3)
    rows = [
        (0, ROSE_ENVY, "មើល Feed ហើយតូចចិត្ត", "Mute / Unfollow រក្សាចិត្តស្ងប់", "CALM FEED"),
        (1, IRIS_PLUM, "ច្រណែនអ្នកដទៃ", "សួរថារៀនអ្វីបានពីគេ?", "LEARN FAST"),
        (2, CALM_TEAL, "ផ្ដោតលើអ្វីដែលខ្វះ", "កត់រឿងល្អ ៣ យ៉ាងរាល់យប់", "GRATITUDE"),
    ]
    rw, rh = m.w - 64, 148
    rx = m.x + 32
    for slot, col, old_txt, new_txt, badge_txt in rows:
        sy = m.y + 38 + slot * 192
        is_act = active_slot == slot
        is_rev = active_slot >= slot
        fill_c = (255, 255, 255) if is_act else ((246, 242, 252) if is_rev else (235, 230, 244))
        draw_rounded_box(
            canvas, rx, sy, rw, rh, radius=20, fill_rgb=fill_c,
            border_rgb=col if is_rev else (212, 204, 228), border_w=4 if is_act else 2,
            shadow_alpha=0.14 if is_act else 0.05, glow_rgb=col if is_act else None, glow_strength=0.85 if is_act else 0.0,
        )
        r_im = render_khmer_bgra(old_txt, font_size=21, max_width=235, hex_color="DB2777", align="left")
        b_im = render_khmer_bgra(new_txt, font_size=21, max_width=235, hex_color="0D9488" if is_rev else "685E7A", align="left")
        g_im = render_khmer_bgra(badge_txt, font_size=17, max_width=155, hex_color="FFFFFF", align="center")

        blend_bgra(canvas, r_im, rx + 20, sy + (rh - r_im.shape[0]) // 2)
        cv2.arrowedLine(canvas, (rx + 266, sy + rh // 2), (rx + 306, sy + rh // 2), rgb_to_bgr(col), 4, cv2.LINE_AA, tipLength=0.35)
        blend_bgra(canvas, b_im, rx + 318, sy + (rh - b_im.shape[0]) // 2)

        px_g = rx + rw - 178
        draw_rounded_box(canvas, px_g, sy + (rh - 52) // 2, 160, 52, radius=14, fill_rgb=col if is_rev else (174, 166, 188), border_w=0, shadow_alpha=0.06)
        blend_bgra(canvas, g_im, px_g + (160 - g_im.shape[1]) // 2, sy + (rh - g_im.shape[0]) // 2)


def draw_mind_scene(
    frame: np.ndarray,
    scene: MindScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    active_slot = 0
    active_voice = "lina"
    slot_elapsed = local_t
    for item in focus_timeline:
        if item["local_start"] <= local_t <= item["local_end"]:
            active_slot = int(item["focus_slot"])
            active_voice = str(item.get("voice", "lina"))
            slot_elapsed = max(0.0, local_t - float(item["local_start"]))
            break
    else:
        if focus_timeline:
            active_slot = int(focus_timeline[-1]["focus_slot"])
            active_voice = str(focus_timeline[-1].get("voice", "lina"))

    enter_u = ease_out_cubic(min(1.0, local_t / 0.42))
    alpha_scene = (1.0 - exit_progress) * enter_u
    slide_y = int((1.0 - enter_u) * 26 - exit_progress * 34)

    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, slide_y, alpha_scene)

    if scene.stage_widget is not None and exit_progress < 0.7:
        draw_highlight_vs_bts(frame, scene.stage_widget, active_slot)
    if scene.bloom_widget is not None and exit_progress < 0.7:
        draw_timeline_bloom(frame, scene.bloom_widget, active_slot, slot_elapsed)
    if scene.detox_widget is not None and exit_progress < 0.7:
        draw_detox_matrix(frame, scene.detox_widget, active_slot)

    for arr in scene.arrows:
        if active_slot >= arr.focus_slot:
            prog = ease_out_cubic(min(1.0, (slot_elapsed if active_slot == arr.focus_slot else 1.0) / 0.55))
            ex = int(arr.x0 + (arr.x1 - arr.x0) * prog)
            ey = int(arr.y0 + (arr.y1 - arr.y0) * prog)
            cv2.arrowedLine(frame, (arr.x0, arr.y0), (ex, ey), rgb_to_bgr(arr.color_rgb), 6, cv2.LINE_AA, tipLength=0.14)

    for card in scene.cards:
        is_active = (card.focus_slot == active_slot) or (card.focus_slot < 0)
        is_revealed = active_slot >= card.focus_slot
        card_alpha = alpha_scene * (1.0 if is_active else (0.72 if is_revealed else 0.34))
        if card_alpha <= 0.02:
            continue
        dy = slide_y + (0 if is_revealed else 10)
        border_col = card.accent_rgb if is_active else (212, 204, 228)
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
            cv2.rectangle(frame, (bx0, by0), (bx0 + bw_max, by0 + 10), rgb_to_bgr((224, 218, 236)), -1)
            fill_u = ease_out_cubic(min(1.0, slot_elapsed / 0.8)) if is_active else (1.0 if is_revealed else 0.15)
            cv2.rectangle(frame, (bx0, by0), (bx0 + int(bw_max * card.bar_ratio * fill_u), by0 + 10), rgb_to_bgr(card.accent_rgb), -1)

    for st in scene.stickmen:
        is_spk = st.role == active_voice
        draw_mind_stickman(frame, st, global_t, active_slot, speaking=is_spk)
