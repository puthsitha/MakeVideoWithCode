"""
Personal YouTube Season 2 — Topic 11 (SEASON 2 PREMIERE): Midnight Cobalt & Coral Receipt Audit Lab (1920x1080 @ 30fps)
Distinct Season 2 Visual Identity (Dark Editorial Shift from Season 1!):
  - Deep Midnight Slate-Cobalt Backdrop (#0F172A -> #172554) with crisp receipt-grid lines & subtle cyan rim glow
  - Expressive Hand-Inked Cast (`AuditStickman`):
      * 'RITH' (រិទ្ធ — Coral-Red Hoodie)
      * 'NITA' (នីតា — Mint-Teal Blazer + Ponytail & Gold Hairpin)
      * Poses: swipe_card, shocked_bill, audit_clip, point_left, point_right, explain_calm, shield_cash, celebrate_free
  - 3 Custom Live Animated Widgets:
      * `CashflowBleedStackWidget` (5 "small" 0% installments stacking up to eat 45% = $450/mo of a $1,000 salary)
      * `CashVsBnplCurveWidget` (Animated 12-Month Remaining Cashflow Curve)
      * `ZeroTrapSwapMatrixWidget` (3-Row Safe BNPL Swap Matrix)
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

# Midnight Cobalt & Coral Receipt Audit Lab Palette (RGB)
COBALT_TOP = (15, 23, 42)         # #0F172A deep midnight slate
COBALT_BOT = (23, 37, 84)         # #172554 architectural cobalt
CARD_DARK = (30, 41, 59)          # #1E293B active dark card
CARD_IDLE = (22, 32, 50)          # #162032 quiet card
BORDER_DIM = (51, 65, 85)         # #334155 subtle steel divider
TEXT_WHITE = (248, 250, 252)      # #F8FAFC crisp white text
TEXT_MUTED = (148, 163, 184)      # #94A3B8 cool slate caption

CORAL_TRAP = (251, 113, 133)      # #FB7185 coral debt bleed
AMBER_FEE = (251, 191, 36)        # #FBBF24 admin/late fees
MINT_SAFE = (52, 211, 153)        # #34D399 cash rule / safety
SKY_INFO = (56, 189, 248)         # #38BDF8 audit highlight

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
    hex_color: str = "F8FAFC",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"aud11|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    hex_color: str = "F8FAFC",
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
    fill_rgb: Tuple[int, int, int] = CARD_DARK,
    border_rgb: Tuple[int, int, int] = BORDER_DIM,
    border_w: int = 2,
    shadow_alpha: float = 0.28,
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
            a = int(min(220, glow_strength * (48 if step == 14 else (88 if step == 9 else 138))))
            d.rounded_rectangle(
                [ox - step, oy - step, ox + w + step, oy + h + step],
                radius=radius + step // 2,
                outline=(*glow_rgb, a),
                width=4,
            )

    if shadow_alpha > 0.01:
        sa = int(255 * shadow_alpha)
        d.rounded_rectangle([ox + 5, oy + 8, ox + w + 5, oy + h + 8], radius=radius, fill=(4, 8, 20, sa))

    d.rounded_rectangle(
        [ox, oy, ox + w, oy + h],
        radius=radius,
        fill=(*fill_rgb, 248),
        outline=(*border_rgb, 255) if border_w > 0 else None,
        width=border_w,
    )
    blend_bgra(canvas, pil_to_bgra(im), bx0, by0, 1.0)


class CobaltAuditBackdrop:
    """Pre-rendered Midnight Cobalt Receipt Audit Lab with crisp subtle grid & Season 2 glow."""

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        top = np.array(COBALT_TOP, dtype=np.float32)
        bot = np.array(COBALT_BOT, dtype=np.float32)
        rgb = np.broadcast_to(top * (1.0 - yy[..., None]) + bot * yy[..., None], (H, W, 3)).copy()

        # Subtle radial audit spotlights
        g1 = np.clip(1.0 - np.hypot((xx - 0.16) * 1.2, (yy - 0.16) * 1.4), 0.0, 1.0) ** 2.0
        rgb[:, :, 0] += g1 * 14.0
        rgb[:, :, 2] += g1 * 28.0
        g2 = np.clip(1.0 - np.hypot((xx - 0.85) * 1.3, (yy - 0.85) * 1.4), 0.0, 1.0) ** 2.0
        rgb[:, :, 1] += g2 * 16.0
        rgb[:, :, 2] += g2 * 20.0

        rng = np.random.default_rng(11113)
        grain = rng.normal(0.0, 1.4, (H, W, 1)).astype(np.float32)
        rgb = np.clip(rgb + grain, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

        # Fine architectural audit grid (very low contrast)
        grid_bgr = rgb_to_bgr((30, 44, 78))
        for gx in range(160, W - 120, 80):
            cv2.line(bgr, (gx, 96), (gx, 962), grid_bgr, 1)
        for gy in range(160, 962, 80):
            cv2.line(bgr, (140, gy), (W - 140, gy), grid_bgr, 1)

        # Soft floor baseline near bottom safe edge
        cv2.line(bgr, (140, 962), (W - 140, 962), rgb_to_bgr((56, 74, 110)), 2, cv2.LINE_AA)
        self.base_bgr = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()
        pulse = 0.5 + 0.5 * math.sin(t * 1.8)
        bar_h = int(152 + 22 * pulse)
        cv2.line(frame, (86, 108), (86, 108 + bar_h), rgb_to_bgr(accent_rgb), 5, cv2.LINE_AA)
        return frame


# ==================== EXPRESSIVE HAND-INKED CAST ====================

@dataclass
class AuditStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "rith"           # "rith" (coral-red hoodie) or "nita" (mint-teal blazer + ponytail)
    default_pose: str = "explain_calm"
    poses_by_slot: Dict[int, str] = field(default_factory=dict)
    facing: int = 1


def draw_audit_stickman(
    canvas: np.ndarray,
    st: AuditStickman,
    t: float,
    active_slot: int,
    speaking: bool = False,
) -> None:
    pose = st.poses_by_slot.get(active_slot, st.default_pose)
    s = st.scale
    cx, fy = st.x, st.foot_y
    fdir = st.facing
    ink = rgb_to_bgr((226, 232, 240))     # Crisp light chalk-outline for dark Midnight Cobalt bg!
    dark_out = rgb_to_bgr((15, 23, 42))
    lw = max(4, int(round(7 * s)))

    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(54 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((10, 16, 30)), -1, cv2.LINE_AA)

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

    # Nita ponytail
    if st.role == "nita":
        pony_x = head[0] - int(36 * fdir * s)
        pony_pts = np.array([
            [head[0] - int(24 * fdir * s), head[1] - int(18 * s)],
            [pony_x - int(18 * fdir * s), head[1] + int(22 * s)],
            [pony_x - int(6 * fdir * s), head[1] + int(50 * s)],
            [head[0] - int(10 * fdir * s), head[1] + int(10 * s)],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pony_pts], rgb_to_bgr((30, 41, 59)), cv2.LINE_AA)
        cv2.polylines(canvas, [pony_pts], True, ink, 2, cv2.LINE_AA)

    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + (int(14 * s) if st.role == "nita" else int(8 * s))
    outfit_rgb = CORAL_TRAP if st.role == "rith" else MINT_SAFE
    pts_torso = np.array([
        [shoulder[0] - int(25 * s), torso_top],
        [shoulder[0] + int(25 * s), torso_top],
        [hip[0] + int(26 * s), torso_bot],
        [hip[0] - int(26 * s), torso_bot],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(outfit_rgb), cv2.LINE_AA)
    cv2.polylines(canvas, [pts_torso], True, ink, max(2, int(3 * s)), cv2.LINE_AA)
    v_pts = np.array([
        [shoulder[0] - int(10 * s), torso_top],
        [shoulder[0] + int(10 * s), torso_top],
        [shoulder[0], torso_top + int(30 * s)],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [v_pts], (255, 255, 255), cv2.LINE_AA)

    wave = math.sin(t * 5.6) * 11 * s
    if pose == "swipe_card":
        hand_c = (shoulder[0] + int(52 * fdir * s), shoulder[1] + int(8 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(56 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_c, ink, lw, cv2.LINE_AA)
        cv2.rectangle(canvas, (hand_c[0] - int(20 * s), hand_c[1] - int(12 * s)), (hand_c[0] + int(20 * s), hand_c[1] + int(12 * s)), rgb_to_bgr(AMBER_FEE), -1)
        cv2.rectangle(canvas, (hand_c[0] - int(20 * s), hand_c[1] - int(12 * s)), (hand_c[0] + int(20 * s), hand_c[1] + int(12 * s)), dark_out, 2)
    elif pose == "shocked_bill":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(46 * s), shoulder[1] - int(26 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(46 * s), shoulder[1] - int(26 * s)), ink, lw, cv2.LINE_AA)
    elif pose == "shield_cash":
        hand_s = (shoulder[0] + int(48 * fdir * s), shoulder[1] + int(6 * s))
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(56 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), hand_s, ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (hand_s[0], hand_s[1] - int(14 * s)), int(15 * s), rgb_to_bgr(MINT_SAFE), -1, cv2.LINE_AA)
        cv2.circle(canvas, (hand_s[0], hand_s[1] - int(14 * s)), int(15 * s), ink, 2, cv2.LINE_AA)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(44 * s), shoulder[1] + int(60 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(82 * s), shoulder[1] - int(12 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(60 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(82 * s), shoulder[1] - int(12 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)
    elif pose == "celebrate_free":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] - int(58 * s), shoulder[1] - int(52 * s - wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] + int(58 * s), shoulder[1] - int(52 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (head[0], head[1] - int(66 * s)), int(15 * s), rgb_to_bgr(AMBER_FEE), -1, cv2.LINE_AA)
    else:  # explain_calm / audit_clip
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * fdir * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(60 * fdir * s), shoulder[1] - int(14 * s + wave * 0.35)), ink, lw, cv2.LINE_AA)

    skin_bgr = rgb_to_bgr((238, 196, 158))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, dark_out, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(3, int(4 * s)), cv2.LINE_AA)

    if st.role == "nita":
        cv2.circle(canvas, (head[0] - int(35 * fdir * s), head[1] + int(9 * s)), max(3, int(4 * s)), rgb_to_bgr(AMBER_FEE), -1, cv2.LINE_AA)

    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), dark_out, -1, cv2.LINE_AA)
    cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), dark_out, -1, cv2.LINE_AA)
    if pose == "shocked_bill":
        cv2.circle(canvas, (head[0], head[1] + int(21 * s)), int(8 * s), dark_out, -1, cv2.LINE_AA)
    elif speaking:
        open_h = int((5 + 4 * abs(math.sin(t * 13.0))) * s)
        cv2.ellipse(canvas, (head[0], head[1] + int(19 * s)), (int(10 * s), open_h), 0, 0, 360, dark_out, -1, cv2.LINE_AA)
    else:
        cv2.ellipse(canvas, (head[0], head[1] + int(17 * s)), (int(13 * s), int(8 * s)), 0, 10, 170, dark_out, 3, cv2.LINE_AA)

    lbl_fs = max(16, int(19 * s))
    lbl = render_khmer_bgra(st.name, font_size=lbl_fs, max_width=max(240, int(260 * s)), hex_color="0F172A", align="center")
    pill_w = max(int(116 * s), lbl.shape[1] + 28)
    pill_h = max(int(34 * s), lbl.shape[0] + 16)
    px = max(20, min(W - pill_w - 20, cx - pill_w // 2))
    py = fy + int(12 * s)
    draw_rounded_box(canvas, px, py, pill_w, pill_h, radius=pill_h // 2, fill_rgb=outfit_rgb, border_w=0, shadow_alpha=0.18)
    blend_bgra(canvas, lbl, px + (pill_w - lbl.shape[1]) // 2, py + (pill_h - lbl.shape[0]) // 2)


# ==================== SCENE DATA MODELS & LIVE WIDGETS ====================

@dataclass
class EditorialCard:
    x: int
    y: int
    w: int
    h: int
    focus_slot: int
    accent_rgb: Tuple[int, int, int] = SKY_INFO
    tag: str = ""
    title_km: str = ""
    body_km: str = ""
    metric: str = ""
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class CashflowBleedStackWidget:
    """Scene 3 visual: 5 "small" 0% installments stacking to eat 45% ($450/mo) of a $1,000 salary."""
    x: int
    y: int
    w: int
    h: int


@dataclass
class CashVsBnplCurveWidget:
    """Scene 5 visual: 12-Month Remaining Cashflow Curve (Cash vs Stacked 0% Plans)."""
    x: int
    y: int
    w: int
    h: int


@dataclass
class ZeroTrapSwapMatrixWidget:
    """Scene 7 visual: 3-Row Swap Matrix."""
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
    color_rgb: Tuple[int, int, int] = SKY_INFO


@dataclass
class AuditScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = SKY_INFO
    cards: List[EditorialCard] = field(default_factory=list)
    bleed_widget: Optional[CashflowBleedStackWidget] = None
    curve_widget: Optional[CashVsBnplCurveWidget] = None
    swap_widget: Optional[ZeroTrapSwapMatrixWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[AuditStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: AuditScene) -> np.ndarray:
    if scene._header_bgra is not None:
        return scene._header_bgra
    im = Image.new("RGBA", (W, 310), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y_cur = SAFE_Y0
    if scene.kicker:
        kf = load_font(20, bold=True)
        tw = int(d.textlength(scene.kicker, font=kf))
        d.rounded_rectangle([SAFE_X0, y_cur, SAFE_X0 + tw + 30, y_cur + 34], radius=17, fill=(*scene.accent_rgb, 240))
        d.text((SAFE_X0 + 15, y_cur + 5), scene.kicker, fill=(15, 23, 42, 255), font=kf)
        y_cur += 42
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="F8FAFC", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="94A3B8", align="left")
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
            d.rounded_rectangle([pad, y_cur, pad + tw + 22, y_cur + 28], radius=12, fill=(*card.accent_rgb, 48))
            d.text((pad + 11, y_cur + 4), card.tag, fill=(*card.accent_rgb, 255), font=tf)
            row_h = 34
        else:
            tag_im = render_khmer_png(card.tag, font_size=17, max_width=int(card.w * 0.56), hex_color=accent_hex, align="left")
            ph = max(28, tag_im.height + 8)
            d.rounded_rectangle([pad, y_cur, pad + tag_im.width + 22, y_cur + ph], radius=ph // 2, fill=(*card.accent_rgb, 48))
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
        t_im = render_khmer_png(card.title_km, font_size=t_sz, max_width=card.w - pad * 2, hex_color="F8FAFC", align="left")
        im.alpha_composite(t_im, (pad, y_cur))
        y_cur += t_im.height + 6

    if card.body_km:
        avail_h = card.h - bottom_reserve - y_cur
        b_im = render_khmer_png(card.body_km, font_size=22, max_width=card.w - pad * 2, hex_color="CBD5E1", align="left")
        if b_im.height > avail_h:
            b_im = render_khmer_png(card.body_km, font_size=19, max_width=card.w - pad * 2, hex_color="CBD5E1", align="left")
        if avail_h > 10:
            if b_im.height > avail_h:
                b_im = b_im.crop((0, 0, b_im.width, max(1, avail_h)))
            im.alpha_composite(b_im, (pad, y_cur))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_cashflow_bleed(canvas: np.ndarray, w: CashflowBleedStackWidget, active_slot: int, slot_elapsed: float) -> None:
    """5 'small' 0% installments stacking up to eat 45% ($450/mo) of a $1,000 salary."""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_DARK, border_rgb=BORDER_DIM, border_w=3)
    cx = w.x + w.w // 2
    hdr = render_khmer_bgra("វិក្កយបត្រ 0% ទាំង ៥ មុខ (ប្រាក់ខែ $1,000/ខែ)", font_size=22, max_width=w.w - 60, hex_color="F8FAFC", align="center")
    blend_bgra(canvas, hdr, cx - hdr.shape[1] // 2, w.y + 24)

    items = [
        (0, "ម៉ូតូ (0% 18 ខែ)", "$150", 0.15, SKY_INFO),
        (0, "ទូរស័ព្ទសេរីថ្មី", "$90", 0.09, SKY_INFO),
        (0, "ម៉ាស៊ីនត្រជាក់", "$70", 0.07, SKY_INFO),
        (1, "Laptop ធ្វើការ", "$50", 0.05, AMBER_FEE),
        (1, "នាឡិកា & BNPL", "$90", 0.09, CORAL_TRAP),
    ]
    bx0, bw_max = w.x + 48, w.w - 96
    for idx, (slot, label, amt, _ratio, col) in enumerate(items):
        ry = w.y + 92 + idx * 72
        is_rev = active_slot >= slot
        fill_c = (38, 52, 78) if is_rev else (24, 34, 52)
        draw_rounded_box(canvas, bx0, ry, bw_max, 56, radius=14, fill_rgb=fill_c, border_rgb=col if is_rev else BORDER_DIM, border_w=2, shadow_alpha=0.10)
        lim = render_khmer_bgra(f"{idx + 1}. {label}", font_size=20, max_width=440, hex_color="F8FAFC" if is_rev else "64748B", align="left")
        aim = render_khmer_bgra(f"-{amt}/ខែ", font_size=22, max_width=160, hex_color=f"{col[0]:02X}{col[1]:02X}{col[2]:02X}" if is_rev else "64748B", align="right")
        blend_bgra(canvas, lim, bx0 + 22, ry + (56 - lim.shape[0]) // 2)
        blend_bgra(canvas, aim, bx0 + bw_max - aim.shape[1] - 22, ry + (56 - aim.shape[0]) // 2)

    # Stacked total bar showing 45% salary eaten
    bar_y = w.y + 472
    u_tot = ease_out_cubic(min(1.0, slot_elapsed / 0.85)) if active_slot == 2 else (1.0 if active_slot >= 2 else 0.68)
    cv2.rectangle(canvas, (bx0, bar_y), (bx0 + bw_max, bar_y + 38), rgb_to_bgr((15, 23, 42)), -1)
    cv2.rectangle(canvas, (bx0, bar_y), (bx0 + int(bw_max * 0.45 * u_tot), bar_y + 38), rgb_to_bgr(CORAL_TRAP), -1)
    cv2.rectangle(canvas, (bx0, bar_y), (bx0 + bw_max, bar_y + 38), rgb_to_bgr(BORDER_DIM), 2)

    is_sum = active_slot >= 2
    b_col = CORAL_TRAP if is_sum else AMBER_FEE
    draw_rounded_box(
        canvas, bx0, w.y + 528, bw_max, 66, radius=16,
        fill_rgb=(54, 24, 38) if is_sum else (48, 38, 22),
        border_rgb=b_col, border_w=3, shadow_alpha=0.10,
    )
    tot_im = render_khmer_bgra("សរុបបាត់អស់ -$450/ខែ = 45% នៃប្រាក់ខែ!", font_size=22, max_width=bw_max - 40, hex_color=f"{b_col[0]:02X}{b_col[1]:02X}{b_col[2]:02X}", align="center")
    blend_bgra(canvas, tot_im, cx - tot_im.shape[1] // 2, w.y + 528 + (66 - tot_im.shape[0]) // 2)


def draw_cash_vs_bnpl_curve(canvas: np.ndarray, g: CashVsBnplCurveWidget, active_slot: int, slot_elapsed: float) -> None:
    """Animated 12-Month Remaining Cashflow Curve (Cash vs Stacked 0% Plans)."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_DARK, border_rgb=BORDER_DIM, border_w=3)
    px0, py0 = g.x + 74, g.y + 112
    px1, py1 = g.x + g.w - 50, g.y + g.h - 102
    ink = rgb_to_bgr((203, 213, 225))
    grid = rgb_to_bgr((44, 58, 86))

    hdr = render_khmer_bgra("លុយសល់ប្រចាំខែ (12 ខែ)៖ បង់រំលស់តគ្នា vs ទិញលុយសុទ្ធ", font_size=21, max_width=g.w - 70, hex_color="F8FAFC", align="center")
    blend_bgra(canvas, hdr, g.x + (g.w - hdr.shape[1]) // 2, g.y + 24)

    for frac in (0.25, 0.50, 0.75, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    for xf, lbl in [(0.08, "ខែទី 1"), (0.36, "ខែទី 4"), (0.64, "ខែទី 8"), (0.92, "ខែទី 12")]:
        lx = int(px0 + xf * (px1 - px0))
        cv2.line(canvas, (lx, py1 - 5), (lx, py1 + 6), ink, 2)
        lim = render_khmer_bgra(lbl, font_size=18, max_width=145, hex_color="94A3B8", align="center")
        blend_bgra(canvas, lim, lx - lim.shape[1] // 2, py1 + 14)

    steps = 80
    # Curve A: Stacked 0% plans (drops step-by-step down to 0.14!)
    u_a = ease_out_cubic(min(1.0, slot_elapsed / 0.85)) if active_slot == 0 else 1.0
    pts_a = []
    for i in range(steps + 1):
        s = i / steps
        if s > u_a:
            break
        val = max(0.12, min(0.84, 0.72 - 0.58 * s - 0.03 * math.sin(s * 16.0)))
        pts_a.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
    if len(pts_a) >= 2:
        cv2.polylines(canvas, [np.array(pts_a, dtype=np.int32)], False, rgb_to_bgr(CORAL_TRAP), 6, cv2.LINE_AA)

    # Curve B: Save & pay cash once (dips early, then recovers strong at 0.80!)
    if active_slot >= 1:
        u_b = ease_out_cubic(min(1.0, slot_elapsed / 0.95)) if active_slot == 1 else 1.0
        pts_b = []
        for i in range(steps + 1):
            s = i / steps
            if s > u_b:
                break
            dip = 0.24 * math.exp(-((s - 0.14) / 0.09) ** 2)
            val = max(0.12, min(0.82, 0.72 - dip + 0.06 * s))
            pts_b.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
        if len(pts_b) >= 2:
            cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, rgb_to_bgr(MINT_SAFE), 7, cv2.LINE_AA)
            if u_b > 0.90:
                cv2.circle(canvas, tuple(pts_b[-1]), 10, rgb_to_bgr(MINT_SAFE), -1, cv2.LINE_AA)

    # Legend pills cleanly parked bottom-left / upper-right open area
    leg_x = px0 + 20
    draw_rounded_box(canvas, leg_x, py1 - 102, 326, 38, radius=12, fill_rgb=(50, 22, 36), border_rgb=CORAL_TRAP, border_w=2, shadow_alpha=0.10)
    la = render_khmer_bgra("បង់រំលស់តគ្នា៖ លុយសល់ធ្លាក់ដល់បាត!", font_size=15, max_width=306, hex_color="FDA4AF", align="center")
    blend_bgra(canvas, la, leg_x + (326 - la.shape[1]) // 2, py1 - 102 + (38 - la.shape[0]) // 2)

    draw_rounded_box(canvas, leg_x, py1 - 56, 326, 38, radius=12, fill_rgb=(16, 48, 42), border_rgb=MINT_SAFE, border_w=2, shadow_alpha=0.10)
    lb = render_khmer_bgra("ទិញលុយសុទ្ធ៖ ឈឺ 1 ដង → សល់ពេញ!", font_size=15, max_width=306, hex_color="6EE7B7", align="center")
    blend_bgra(canvas, lb, leg_x + (326 - lb.shape[1]) // 2, py1 - 56 + (38 - lb.shape[0]) // 2)


def draw_zero_trap_matrix(canvas: np.ndarray, m: ZeroTrapSwapMatrixWidget, active_slot: int) -> None:
    """3-Row Safe BNPL Swap Matrix."""
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=24, fill_rgb=CARD_DARK, border_rgb=BORDER_DIM, border_w=3)
    rows = [
        (0, CORAL_TRAP, "បង់រំលស់ 45% ប្រាក់ខែ", "កម្រិត ≤ 10% ប្រាក់ខែ", "10% CAP"),
        (1, AMBER_FEE, "ឃើញភ្លាម ចុចទិញភ្លាម", "រង់ចាំ 72 ម៉ោង (3 ថ្ងៃ)", "WAIT 72H"),
        (2, MINT_SAFE, "មើលតែលេខប្រចាំខែ", "បូកថ្លៃសរុប + ថ្លៃសេវា", "READ FEES"),
    ]
    rw, rh = m.w - 64, 148
    rx = m.x + 32
    for slot, col, old_txt, new_txt, badge_txt in rows:
        sy = m.y + 38 + slot * 192
        is_act = active_slot == slot
        is_rev = active_slot >= slot
        fill_c = (38, 52, 76) if is_act else ((28, 40, 60) if is_rev else (20, 29, 46))
        draw_rounded_box(
            canvas, rx, sy, rw, rh, radius=20, fill_rgb=fill_c,
            border_rgb=col if is_rev else BORDER_DIM, border_w=4 if is_act else 2,
            shadow_alpha=0.22 if is_act else 0.08, glow_rgb=col if is_act else None, glow_strength=0.85 if is_act else 0.0,
        )
        r_im = render_khmer_bgra(old_txt, font_size=21, max_width=235, hex_color="FDA4AF", align="left")
        b_im = render_khmer_bgra(new_txt, font_size=21, max_width=235, hex_color="6EE7B7" if is_rev else "94A3B8", align="left")
        g_im = render_khmer_bgra(badge_txt, font_size=16, max_width=155, hex_color="0F172A", align="center")

        blend_bgra(canvas, r_im, rx + 20, sy + (rh - r_im.shape[0]) // 2)
        cv2.arrowedLine(canvas, (rx + 266, sy + rh // 2), (rx + 306, sy + rh // 2), rgb_to_bgr(col), 4, cv2.LINE_AA, tipLength=0.35)
        blend_bgra(canvas, b_im, rx + 318, sy + (rh - b_im.shape[0]) // 2)

        px_g = rx + rw - 178
        draw_rounded_box(canvas, px_g, sy + (rh - 52) // 2, 160, 52, radius=14, fill_rgb=col if is_rev else (71, 85, 105), border_w=0, shadow_alpha=0.10)
        blend_bgra(canvas, g_im, px_g + (160 - g_im.shape[1]) // 2, sy + (rh - g_im.shape[0]) // 2)


def draw_audit_scene(
    frame: np.ndarray,
    scene: AuditScene,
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

    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, slide_y, alpha_scene)

    if scene.bleed_widget is not None and exit_progress < 0.7:
        draw_cashflow_bleed(frame, scene.bleed_widget, active_slot, slot_elapsed)
    if scene.curve_widget is not None and exit_progress < 0.7:
        draw_cash_vs_bnpl_curve(frame, scene.curve_widget, active_slot, slot_elapsed)
    if scene.swap_widget is not None and exit_progress < 0.7:
        draw_zero_trap_matrix(frame, scene.swap_widget, active_slot)

    for arr in scene.arrows:
        if active_slot >= arr.focus_slot:
            prog = ease_out_cubic(min(1.0, (slot_elapsed if active_slot == arr.focus_slot else 1.0) / 0.55))
            ex = int(arr.x0 + (arr.x1 - arr.x0) * prog)
            ey = int(arr.y0 + (arr.y1 - arr.y0) * prog)
            cv2.arrowedLine(frame, (arr.x0, arr.y0), (ex, ey), rgb_to_bgr(arr.color_rgb), 6, cv2.LINE_AA, tipLength=0.14)

    for card in scene.cards:
        is_active = (card.focus_slot == active_slot) or (card.focus_slot < 0)
        is_revealed = active_slot >= card.focus_slot
        card_alpha = alpha_scene * (1.0 if is_active else (0.72 if is_revealed else 0.36))
        if card_alpha <= 0.02:
            continue
        dy = slide_y + (0 if is_revealed else 10)
        border_col = card.accent_rgb if is_active else BORDER_DIM
        draw_rounded_box(
            frame, card.x, card.y + dy, card.w, card.h, radius=22,
            fill_rgb=CARD_DARK if is_active else CARD_IDLE,
            border_rgb=border_col, border_w=4 if is_active else 2,
            shadow_alpha=0.28 if is_active else 0.12,
            glow_rgb=card.accent_rgb if is_active else None,
            glow_strength=0.85 if is_active else 0.0,
        )
        content = _prepare_card_content(card)
        blend_bgra(frame, content, card.x, card.y + dy, card_alpha)

        if card.bar_ratio is not None:
            bx0, by0 = card.x + 24, card.y + dy + card.h - 24
            bw_max = card.w - 48
            cv2.rectangle(frame, (bx0, by0), (bx0 + bw_max, by0 + 10), rgb_to_bgr((15, 23, 42)), -1)
            fill_u = ease_out_cubic(min(1.0, slot_elapsed / 0.8)) if is_active else (1.0 if is_revealed else 0.15)
            cv2.rectangle(frame, (bx0, by0), (bx0 + int(bw_max * card.bar_ratio * fill_u), by0 + 10), rgb_to_bgr(card.accent_rgb), -1)

    for st in scene.stickmen:
        draw_audit_stickman(frame, st, global_t, active_slot, speaking=(st.role == active_voice))
