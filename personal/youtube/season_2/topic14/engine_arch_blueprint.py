"""
Personal YouTube Season 2 — Topic 14: Architectural Cream & Forest-Green Blueprint Studio Engine (1920x1080 @ 30fps)
Distinct Season 2 Visual Identity:
  - Architectural Drafting Cream Backdrop (#F5F2EA -> #E6E0D2) with subtle drafting grid & corner crosshairs
  - Expressive Hand-Inked Cast (`ArchStickman`):
      * 'SETH' (សេដ្ឋ — Forest-Green Blazer)
      * 'RAVY' (រ៉ាវី — Blueprint-Teal Shirt)
  - 3 Custom Live Animated Widgets:
      * `RentVsBuyMathWidget` (Side-by-side 10-Year Cost Comparison: Buy $100K vs Rent $350/mo + Invest)
      * `TenYearEquityCurveWidget` (10-Year Net Worth Curve: Buying vs Rent + Invest)
      * `ReadinessMatrixWidget` (3-Row Readiness Swap Matrix)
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

# Architectural Cream & Forest-Green Blueprint Palette (RGB)
CREAM_TOP = (245, 242, 234)       # #F5F2EA drafting cream
CREAM_BOT = (230, 224, 210)       # #E6E0D2 warm limestone shade
CARD_ACTIVE = (253, 252, 248)     # #FDFCF8 crisp vellum card
CARD_IDLE = (238, 233, 222)       # #EEE9DE subdued drafting card
BORDER_ARCH = (198, 192, 178)     # #C6C0B2 subtle drafting rule
INK_DARK = (30, 36, 33)           # #1E2421 architectural charcoal ink
INK_MUTED = (98, 106, 100)        # #626A64 slate stone caption

FOREST_GREEN = (30, 77, 59)       # #1E4D3B buying / equity / wealth
BLUEPRINT_TEAL = (42, 111, 123)   # #2A6F7B renting / flexibility / liquid cash
BURNT_SIENNA = (184, 80, 56)      # #B85038 interest / hidden costs / trap
BRASS_GOLD = (184, 134, 40)       # #B88628 golden rule / 20/30/5 formula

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


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    return arr[:, :, [2, 1, 0, 3]].copy()


def render_khmer_png(
    text: str,
    font_size: int = 32,
    max_width: int = 900,
    hex_color: str = "1E2421",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"arch14|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
    ).hexdigest()[:16]
    out_path = TEXT_CACHE_DIR / f"km_{key}.png"
    if not out_path.exists():
        subprocess.check_call(
            [
                str(KHMER_FLEX_BIN), text, str(int(font_size)), str(int(max_width)), hex_color, str(out_path),
                align, str(int(shadow)), font_name, str(stroke_width), stroke_hex,
            ],
            stdout=subprocess.DEVNULL,
        )
    im = Image.open(out_path).convert("RGBA")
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
    font_size: int = 32,
    max_width: int = 900,
    hex_color: str = "1E2421",
    align: str = "left",
    shadow: int = 0,
) -> np.ndarray:
    ck = f"{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}"
    if ck not in _KHMER_BGRA_CACHE:
        _KHMER_BGRA_CACHE[ck] = pil_to_bgra(render_khmer_png(text, font_size, max_width, hex_color, align, shadow))
    return _KHMER_BGRA_CACHE[ck]


def blend_bgra(canvas: np.ndarray, overlay: np.ndarray, x: int, y: int, alpha_mul: float = 1.0) -> None:
    if alpha_mul <= 0.01:
        return
    h, w = overlay.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(canvas.shape[1], x + w), min(canvas.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    ov = overlay[y0 - y : y1 - y, x0 - x : x1 - x]
    a = (ov[:, :, 3:4].astype(np.float32) / 255.0) * float(alpha_mul)
    roi = canvas[y0:y1, x0:x1].astype(np.float32)
    blended = ov[:, :, :3].astype(np.float32) * a + roi * (1.0 - a)
    canvas[y0:y1, x0:x1] = np.clip(blended, 0, 255).astype(np.uint8)


def draw_rounded_box(
    canvas: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int = 20,
    fill_rgb: Tuple[int, int, int] = CARD_ACTIVE,
    border_rgb: Optional[Tuple[int, int, int]] = BORDER_ARCH,
    border_w: int = 2,
    shadow_alpha: float = 0.09,
    glow_rgb: Optional[Tuple[int, int, int]] = None,
    glow_strength: float = 0.0,
) -> None:
    pad = 20 if glow_rgb and glow_strength > 0.01 else 10
    rw, rh = w + pad * 2, h + pad * 2
    im = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if glow_rgb and glow_strength > 0.01:
        for gi, gw in enumerate((12, 7, 3)):
            ga = int(42 * glow_strength * (1.0 - gi * 0.25))
            d.rounded_rectangle(
                [pad - gw, pad - gw, pad + w + gw, pad + h + gw],
                radius=radius + gw,
                outline=(*glow_rgb, ga),
                width=4,
            )

    if shadow_alpha > 0.01:
        sa = int(255 * shadow_alpha)
        d.rounded_rectangle([pad + 2, pad + 5, pad + w + 2, pad + h + 5], radius=radius, fill=(30, 36, 33, sa))

    d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, fill=(*fill_rgb, 255))
    if border_rgb is not None and border_w > 0:
        d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, outline=(*border_rgb, 255), width=border_w)

    blend_bgra(canvas, pil_to_bgra(im), x - pad, y - pad)


class ArchBlueprintBackdrop:
    """Architectural Cream & Forest-Green drafting blueprint studio backdrop."""

    def __init__(self) -> None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ty = (yy / H)[..., None]
        base = np.array(CREAM_TOP, dtype=np.float32) * (1.0 - ty) + np.array(CREAM_BOT, dtype=np.float32) * ty

        dist = np.hypot((xx - W * 0.45) / 980.0, (yy - H * 0.30) / 700.0)
        pool = np.clip(1.0 - dist, 0.0, 1.0) ** 1.8
        base += pool[..., None] * np.array([9.0, 9.0, 7.0], dtype=np.float32)

        bgr = cv2.cvtColor(np.clip(base, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        grid_col = rgb_to_bgr((214, 209, 196))
        for gx in range(SAFE_X0, SAFE_X1 + 1, 80):
            cv2.line(bgr, (gx, SAFE_Y0), (gx, SAFE_Y1), grid_col, 1)
        for gy in range(SAFE_Y0, SAFE_Y1 + 1, 80):
            cv2.line(bgr, (SAFE_X0, gy), (SAFE_X1, gy), grid_col, 1)

        # Architectural corner registration ticks
        tc = rgb_to_bgr((140, 148, 138))
        for cx, cy, sx, sy in [(SAFE_X0 - 16, SAFE_Y0 - 16, 1, 1), (SAFE_X1 + 16, SAFE_Y0 - 16, -1, 1), (SAFE_X0 - 16, SAFE_Y1 + 16, 1, -1), (SAFE_X1 + 16, SAFE_Y1 + 16, -1, -1)]:
            cv2.line(bgr, (cx, cy), (cx + sx * 26, cy), tc, 2)
            cv2.line(bgr, (cx, cy), (cx, cy + sy * 26), tc, 2)

        cv2.line(bgr, (SAFE_X0, SAFE_Y1 - 24), (SAFE_X1, SAFE_Y1 - 24), rgb_to_bgr((178, 173, 158)), 2)
        self._base = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self._base.copy()
        pulse = 0.72 + 0.28 * math.sin(t * 2.0)
        bar_h = int(170 * pulse)
        cv2.rectangle(frame, (SAFE_X0 - 46, SAFE_Y0 + 18), (SAFE_X0 - 40, SAFE_Y0 + 18 + bar_h), rgb_to_bgr(accent_rgb), -1)
        return frame


@dataclass
class ArchStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "seth"  # "seth" (forest green) or "ravy" (blueprint teal)
    default_pose: str = "explain_calm"
    facing: int = 1
    pose_by_slot: Dict[int, str] = field(default_factory=dict)


def draw_arch_stickman(
    canvas: np.ndarray,
    st: ArchStickman,
    t: float,
    active_slot: int,
    speaking: bool = False,
) -> None:
    s = st.scale
    cx, fy = int(st.x), int(st.foot_y)
    fdir = 1 if st.facing >= 0 else -1
    pose = st.pose_by_slot.get(active_slot, st.default_pose)

    ink = rgb_to_bgr(INK_DARK)
    lw = max(4, int(round(7 * s)))
    outfit_rgb = FOREST_GREEN if st.role == "seth" else BLUEPRINT_TEAL

    cv2.ellipse(canvas, (cx, fy + int(4 * s)), (int(54 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((194, 188, 174)), -1, cv2.LINE_AA)

    bob = math.sin(t * (5.2 if speaking else 2.0)) * (3.2 if speaking else 1.7) * s
    hip = (cx, int(fy - 106 * s + bob * 0.4))
    shoulder = (cx + int(3 * fdir * s), int(fy - 208 * s + bob))
    head = (shoulder[0] + int(2 * fdir * s), int(shoulder[1] - 58 * s))
    hr = int(42 * s)

    cv2.line(canvas, hip, (cx - int(20 * s), int(fy - 50 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx - int(20 * s), int(fy - 50 * s)), (cx - int(28 * s), fy), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, hip, (cx + int(20 * s), int(fy - 50 * s)), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx + int(20 * s), int(fy - 50 * s)), (cx + int(28 * s), fy), ink, lw, cv2.LINE_AA)

    torso_top = shoulder[1] - int(4 * s)
    torso_bot = hip[1] + int(8 * s)
    pts_torso = np.array([
        [shoulder[0] - int(27 * s), torso_top],
        [shoulder[0] + int(27 * s), torso_top],
        [hip[0] + int(24 * s), torso_bot],
        [hip[0] - int(24 * s), torso_bot],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [pts_torso], rgb_to_bgr(outfit_rgb), cv2.LINE_AA)
    cv2.polylines(canvas, [pts_torso], True, ink, max(2, int(3 * s)), cv2.LINE_AA)
    v_pts = np.array([
        [shoulder[0] - int(10 * s), torso_top],
        [shoulder[0] + int(10 * s), torso_top],
        [shoulder[0], torso_top + int(28 * s)],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [v_pts], rgb_to_bgr(CARD_ACTIVE), cv2.LINE_AA)

    wave = math.sin(t * 5.2) * 10 * s
    if pose == "think_chin":
        cv2.line(canvas, (shoulder[0] - int(18 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(40 * s), shoulder[1] + int(56 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(18 * fdir * s), shoulder[1] + int(10 * s)), (head[0] + int(10 * fdir * s), head[1] + int(32 * s)), ink, lw, cv2.LINE_AA)
    elif pose == "point_left":
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(44 * s), shoulder[1] + int(58 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(80 * s), shoulder[1] - int(12 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(58 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(80 * s), shoulder[1] - int(12 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
    elif pose == "celebrate_keys":
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] - int(58 * s), shoulder[1] - int(50 * s - wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * s), shoulder[1] + int(8 * s)), (shoulder[0] + int(58 * s), shoulder[1] - int(50 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (head[0], head[1] - int(66 * s)), int(14 * s), rgb_to_bgr(BRASS_GOLD), -1, cv2.LINE_AA)
    else:
        cv2.line(canvas, (shoulder[0] - int(20 * s), shoulder[1] + int(10 * s)), (shoulder[0] - int(44 * s), shoulder[1] + int(54 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (shoulder[0] + int(20 * fdir * s), shoulder[1] + int(10 * s)), (shoulder[0] + int(62 * fdir * s), shoulder[1] - int(14 * s + wave * 0.3)), ink, lw, cv2.LINE_AA)

    skin_bgr = rgb_to_bgr((242, 204, 170))
    cv2.circle(canvas, head, hr, skin_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(canvas, (head[0], head[1] - int(16 * s)), (hr, int(hr * 0.72)), 0, 185, 355, ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, head, hr, ink, max(3, int(4 * s)), cv2.LINE_AA)

    ex_off = int(13 * s)
    ey = head[1] + int(2 * s)
    cv2.circle(canvas, (head[0] - ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, (head[0] + ex_off, ey), int(4 * s), ink, -1, cv2.LINE_AA)
    if speaking:
        open_h = int((5 + 4 * abs(math.sin(t * 13.0))) * s)
        cv2.ellipse(canvas, (head[0], head[1] + int(19 * s)), (int(10 * s), open_h), 0, 0, 360, ink, -1, cv2.LINE_AA)
    else:
        cv2.ellipse(canvas, (head[0], head[1] + int(17 * s)), (int(13 * s), int(8 * s)), 0, 10, 170, ink, 3, cv2.LINE_AA)

    lbl_fs = max(16, int(19 * s))
    lbl = render_khmer_bgra(st.name, font_size=lbl_fs, max_width=max(240, int(260 * s)), hex_color="FDFCF8", align="center")
    pill_w = max(int(116 * s), lbl.shape[1] + 28)
    pill_h = max(int(34 * s), lbl.shape[0] + 16)
    px = max(20, min(W - pill_w - 20, cx - pill_w // 2))
    py = fy + int(12 * s)
    draw_rounded_box(canvas, px, py, pill_w, pill_h, radius=pill_h // 2, fill_rgb=outfit_rgb, border_w=0, shadow_alpha=0.14)
    blend_bgra(canvas, lbl, px + (pill_w - lbl.shape[1]) // 2, py + (pill_h - lbl.shape[0]) // 2)


# ==================== SCENE DATA MODELS & LIVE WIDGETS ====================

@dataclass
class EditorialCard:
    x: int
    y: int
    w: int
    h: int
    focus_slot: int
    accent_rgb: Tuple[int, int, int] = FOREST_GREEN
    tag: str = ""
    metric: str = ""
    title_km: str = ""
    body_km: str = ""
    bullets_km: List[str] = field(default_factory=list)
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class RentVsBuyMathWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class TenYearEquityCurveWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class ReadinessMatrixWidget:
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
    color_rgb: Tuple[int, int, int] = BRASS_GOLD


@dataclass
class ArchScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = FOREST_GREEN
    cards: List[EditorialCard] = field(default_factory=list)
    math_widget: Optional[RentVsBuyMathWidget] = None
    curve_widget: Optional[TenYearEquityCurveWidget] = None
    matrix_widget: Optional[ReadinessMatrixWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[ArchStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: ArchScene) -> np.ndarray:
    if scene._header_bgra is not None:
        return scene._header_bgra
    im = Image.new("RGBA", (W, 310), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y_cur = SAFE_Y0
    if scene.kicker:
        kf = load_font(20, bold=True)
        tw = int(d.textlength(scene.kicker, font=kf))
        d.rounded_rectangle([SAFE_X0, y_cur, SAFE_X0 + tw + 30, y_cur + 34], radius=17, fill=(*scene.accent_rgb, 245))
        d.text((SAFE_X0 + 15, y_cur + 5), scene.kicker, fill=(253, 252, 248, 255), font=kf)
        y_cur += 42
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="1E2421", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="626A64", align="left")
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
            d.rounded_rectangle([pad, y_cur, pad + tw + 22, y_cur + 28], radius=12, fill=(*card.accent_rgb, 34))
            d.text((pad + 11, y_cur + 4), card.tag, fill=(*card.accent_rgb, 255), font=tf)
            row_h = 34
        else:
            tag_im = render_khmer_png(card.tag, font_size=17, max_width=int(card.w * 0.56), hex_color=accent_hex, align="left")
            ph = max(28, tag_im.height + 8)
            d.rounded_rectangle([pad, y_cur, pad + tag_im.width + 22, y_cur + ph], radius=ph // 2, fill=(*card.accent_rgb, 34))
            im.alpha_composite(tag_im, (pad + 11, y_cur + (ph - tag_im.height) // 2))
            row_h = ph + 6

        if card.metric:
            if _is_ascii_latin(card.metric):
                mf = load_font(27, bold=True)
                mw = int(d.textlength(card.metric, font=mf))
                d.text((card.w - pad - mw, y_cur - 2), card.metric, fill=(*card.accent_rgb, 255), font=mf)
            else:
                met_im = render_khmer_png(card.metric, font_size=23, max_width=int(card.w * 0.42), hex_color=accent_hex, align="right")
                im.alpha_composite(met_im, (card.w - pad - met_im.width, y_cur))
        y_cur += row_h + 6

    if card.title_km:
        t_im = render_khmer_png(card.title_km, font_size=27, max_width=card.w - pad * 2, hex_color="1E2421", align="left")
        if y_cur + t_im.height <= card.h - bottom_reserve:
            im.alpha_composite(t_im, (pad, y_cur))
            y_cur += t_im.height + 8

    if card.body_km:
        b_im = render_khmer_png(card.body_km, font_size=21, max_width=card.w - pad * 2, hex_color="4A524D", align="left")
        if y_cur + b_im.height <= card.h - bottom_reserve:
            im.alpha_composite(b_im, (pad, y_cur))
            y_cur += b_im.height + 8

    for b in card.bullets_km:
        bl_im = render_khmer_png(b, font_size=20, max_width=card.w - pad * 2, hex_color="2F3732", align="left")
        if y_cur + bl_im.height <= card.h - bottom_reserve:
            im.alpha_composite(bl_im, (pad, y_cur))
            y_cur += bl_im.height + 6

    if card.bar_ratio is not None:
        bw_max = card.w - pad * 2
        by = card.h - 24
        d.rounded_rectangle([pad, by, pad + bw_max, by + 10], radius=5, fill=(214, 209, 196, 255))
        fill_w = max(8, int(bw_max * max(0.0, min(1.0, card.bar_ratio))))
        d.rounded_rectangle([pad, by, pad + fill_w, by + 10], radius=5, fill=(*card.accent_rgb, 255))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_rent_vs_buy_math(canvas: np.ndarray, w: RentVsBuyMathWidget, active_slot: int) -> None:
    """Side-by-side 10-Year Real Cost Comparison Bars ($100K Borey vs $350/mo Rent + Invest)."""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_ARCH, border_w=3)
    cx = w.x + w.w // 2
    hdr = render_khmer_bgra("តារាងលេខពិត ១០ ឆ្នាំ៖ ទិញ $100K vs ជួល $350/ខែ", font_size=22, max_width=w.w - 60, hex_color="1E2421", align="center")
    blend_bgra(canvas, hdr, cx - hdr.shape[1] // 2, w.y + 24)

    rows = [
        (0, FOREST_GREEN, "កក់ 20% + បង់ ~$740/ខែ", "$100K", 0.72),
        (1, BURNT_SIENNA, "បូកការប្រាក់ + ជួសជុល + សេវា", "~$120K", 0.94),
        (2, BLUEPRINT_TEAL, "ជួល $350/ខែ + វិនិយោគ $400/ខែ", "$42K + ទ្រព្យ", 0.56),
    ]
    bx0, bw_max = w.x + 42, w.w - 84
    for idx, (slot, col, label, val, wf) in enumerate(rows):
        ry = w.y + 98 + idx * 136
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, bx0, ry, bw_max, 112, radius=18,
            fill_rgb=(255, 254, 251) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=col if is_rev else BORDER_ARCH, border_w=4 if is_act else 2,
            shadow_alpha=0.11 if is_act else 0.04, glow_rgb=col if is_act else None, glow_strength=0.60 if is_act else 0.0,
        )
        lim = render_khmer_bgra(label, font_size=20, max_width=bw_max - 230, hex_color="1E2421" if is_rev else "888F8A", align="left")
        vim = render_khmer_bgra(val, font_size=23, max_width=205, hex_color=f"{col[0]:02X}{col[1]:02X}{col[2]:02X}" if is_rev else "888F8A", align="right")
        blend_bgra(canvas, lim, bx0 + 22, ry + 20)
        blend_bgra(canvas, vim, bx0 + bw_max - vim.shape[1] - 22, ry + 18)

        # Horizontal progress bar
        bar_y = ry + 72
        bar_w = bw_max - 44
        draw_rounded_box(canvas, bx0 + 22, bar_y, bar_w, 18, radius=9, fill_rgb=(226, 222, 212), border_w=0, shadow_alpha=0.0)
        fill_w = max(24, int(bar_w * wf))
        draw_rounded_box(canvas, bx0 + 22, bar_y, fill_w, 18, radius=9, fill_rgb=col if is_rev else BORDER_ARCH, border_w=0, shadow_alpha=0.0)

    draw_rounded_box(canvas, bx0, w.y + 522, bw_max, 68, radius=16, fill_rgb=(230, 240, 235) if active_slot >= 2 else (246, 238, 222), border_rgb=FOREST_GREEN if active_slot >= 2 else BRASS_GOLD, border_w=2, shadow_alpha=0.05)
    ft = render_khmer_bgra("ជួលឈ្នះ លុះត្រាតែ «វិនិយោគលុយដែលសល់»!", font_size=21, max_width=bw_max - 40, hex_color="1E4D3B" if active_slot >= 2 else "8B6319", align="center")
    blend_bgra(canvas, ft, cx - ft.shape[1] // 2, w.y + 522 + (68 - ft.shape[0]) // 2)


def draw_ten_year_curve(canvas: np.ndarray, g: TenYearEquityCurveWidget, active_slot: int, slot_elapsed: float) -> None:
    """Animated 10-Year Net Worth Curve: Buying ($100K) vs Renting + Investing."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_ARCH, border_w=3)
    px0, py0 = g.x + 74, g.y + 132
    px1, py1 = g.x + g.w - 50, g.y + g.h - 92
    ink = rgb_to_bgr(INK_DARK)
    grid = rgb_to_bgr((218, 213, 200))

    hdr = render_khmer_bgra("ទ្រព្យសកម្ម ១០ ឆ្នាំ៖ ទិញផ្ទះ vs ជួល + វិនិយោគ", font_size=21, max_width=g.w - 70, hex_color="1E2421", align="center")
    blend_bgra(canvas, hdr, g.x + (g.w - hdr.shape[1]) // 2, g.y + 24)

    # Legend pills strictly above curve area
    draw_rounded_box(canvas, px0, g.y + 72, 276, 38, radius=14, fill_rgb=(228, 238, 232), border_rgb=FOREST_GREEN, border_w=2, shadow_alpha=0.03)
    la = render_khmer_bgra("ទិញផ្ទះ (Equity ផ្ទះ)", font_size=16, max_width=258, hex_color="1E4D3B", align="center")
    blend_bgra(canvas, la, px0 + (276 - la.shape[1]) // 2, g.y + 72 + (38 - la.shape[0]) // 2)

    if active_slot >= 1:
        rx0 = px0 + 294
        draw_rounded_box(canvas, rx0, g.y + 72, 294, 38, radius=14, fill_rgb=(226, 238, 240), border_rgb=BLUEPRINT_TEAL, border_w=2, shadow_alpha=0.03)
        lb = render_khmer_bgra("ជួល + វិនិយោគ (~$95K+)", font_size=16, max_width=276, hex_color="1F545E", align="center")
        blend_bgra(canvas, lb, rx0 + (294 - lb.shape[1]) // 2, g.y + 72 + (38 - lb.shape[0]) // 2)

    for frac in (0.25, 0.50, 0.75, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    for xf, lbl in [(0.08, "ឆ្នាំទី 1"), (0.36, "ឆ្នាំទី 3"), (0.64, "ឆ្នាំទី 5"), (0.92, "ឆ្នាំទី 10")]:
        lx = int(px0 + xf * (px1 - px0))
        cv2.line(canvas, (lx, py1 - 5), (lx, py1 + 6), ink, 2)
        lim = render_khmer_bgra(lbl, font_size=18, max_width=145, hex_color="626A64", align="center")
        blend_bgra(canvas, lim, lx - lim.shape[1] // 2, py1 + 14)

    steps = 80
    u_a = ease_out_cubic(min(1.0, slot_elapsed / 0.85)) if active_slot == 0 else 1.0
    pts_a = []
    for i in range(steps + 1):
        s = i / steps
        if s > u_a:
            break
        val = max(0.10, min(0.84, 0.16 + 0.66 * (s ** 1.55)))
        pts_a.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
    if len(pts_a) >= 2:
        cv2.polylines(canvas, [np.array(pts_a, dtype=np.int32)], False, rgb_to_bgr(FOREST_GREEN), 6, cv2.LINE_AA)

    if active_slot >= 1:
        u_b = ease_out_cubic(min(1.0, slot_elapsed / 0.95)) if active_slot == 1 else 1.0
        pts_b = []
        for i in range(steps + 1):
            s = i / steps
            if s > u_b:
                break
            val = max(0.10, min(0.84, 0.19 + 0.56 * (s ** 1.20)))
            pts_b.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
        if len(pts_b) >= 2:
            cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, rgb_to_bgr(BLUEPRINT_TEAL), 7, cv2.LINE_AA)
            if u_b > 0.90:
                cv2.circle(canvas, tuple(pts_b[-1]), 11, rgb_to_bgr(BLUEPRINT_TEAL), -1, cv2.LINE_AA)


def draw_readiness_matrix(canvas: np.ndarray, m: ReadinessMatrixWidget, active_slot: int) -> None:
    """3-Row Home-Buying Readiness Matrix with crisp single-line pills."""
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_ARCH, border_w=3)
    rows = [
        (0, BRASS_GOLD, "កក់អស់ពីខ្លួន", "កក់ 20% + បម្រុង 6 ខែ", "SAVE 20%"),
        (1, BLUEPRINT_TEAL, "ទិញតាមគេ", "រស់នៅ 5–7+ ឆ្នាំ", "STAY 5+ YRS"),
        (2, FOREST_GREEN, "បង់ហួសកម្លាំង", "បង់ <= 30% ចំណូល", "LOW DEBT"),
    ]
    for idx, (slot, col, left_km, right_km, badge) in enumerate(rows):
        ry = m.y + 42 + idx * 176
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, m.x + 28, ry, m.w - 56, 140, radius=20,
            fill_rgb=(255, 254, 251) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=col if is_rev else BORDER_ARCH, border_w=4 if is_act else 2,
            shadow_alpha=0.10 if is_act else 0.04, glow_rgb=col if is_act else None, glow_strength=0.60 if is_act else 0.0,
        )
        lim = render_khmer_bgra(left_km, font_size=21, max_width=230, hex_color="B85038" if is_rev else "888F8A", align="left")
        rim = render_khmer_bgra(right_km, font_size=21, max_width=245, hex_color="1E4D3B" if is_rev else "888F8A", align="left")
        blend_bgra(canvas, lim, m.x + 48, ry + (140 - lim.shape[0]) // 2)

        ax0, ax1, ay = m.x + 258, m.x + 310, ry + 70
        cv2.line(canvas, (ax0, ay), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_ARCH), 5, cv2.LINE_AA)
        cv2.line(canvas, (ax1 - 11, ay - 9), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_ARCH), 5, cv2.LINE_AA)
        cv2.line(canvas, (ax1 - 11, ay + 9), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_ARCH), 5, cv2.LINE_AA)

        blend_bgra(canvas, rim, m.x + 324, ry + (140 - rim.shape[0]) // 2)

        pw, ph = 158, 62
        px, py = m.x + m.w - pw - 48, ry + (140 - ph) // 2
        draw_rounded_box(canvas, px, py, pw, ph, radius=14, fill_rgb=col if is_rev else BORDER_ARCH, border_w=0, shadow_alpha=0.08)
        bim = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bim)
        bf = load_font(18, bold=True)
        tw = int(bd.textlength(badge, font=bf))
        bd.text(((pw - tw) // 2, 20), badge, fill=(253, 252, 248, 255), font=bf)
        blend_bgra(canvas, pil_to_bgra(bim), px, py)


def draw_arch_scene(
    frame: np.ndarray,
    scene: ArchScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    active_slot = 0
    slot_elapsed = local_t
    active_voice = ""
    for item in focus_timeline:
        if float(item["local_start"]) <= local_t:
            active_slot = int(item["focus_slot"])
            slot_elapsed = max(0.0, local_t - float(item["local_start"]))
            active_voice = str(item.get("voice", ""))

    alpha_scene = max(0.0, 1.0 - exit_progress)
    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, 0, alpha_mul=alpha_scene)

    for ar in scene.arrows:
        if active_slot >= ar.focus_slot:
            col = rgb_to_bgr(ar.color_rgb)
            cv2.line(frame, (ar.x0, ar.y0), (ar.x1, ar.y1), col, 5, cv2.LINE_AA)
            dx = ar.x1 - ar.x0
            sg = 1 if dx >= 0 else -1
            cv2.line(frame, (ar.x1 - 12 * sg, ar.y1 - 9), (ar.x1, ar.y1), col, 5, cv2.LINE_AA)
            cv2.line(frame, (ar.x1 - 12 * sg, ar.y1 + 9), (ar.x1, ar.y1), col, 5, cv2.LINE_AA)

    if scene.math_widget is not None:
        draw_rent_vs_buy_math(frame, scene.math_widget, active_slot)
    if scene.curve_widget is not None:
        draw_ten_year_curve(frame, scene.curve_widget, active_slot, slot_elapsed)
    if scene.matrix_widget is not None:
        draw_readiness_matrix(frame, scene.matrix_widget, active_slot)

    for c in scene.cards:
        is_rev = active_slot >= c.focus_slot
        is_act = active_slot == c.focus_slot
        dy = int((1.0 - ease_out_cubic(min(1.0, slot_elapsed / 0.35))) * 14) if is_act else 0
        draw_rounded_box(
            frame, c.x, c.y + dy, c.w, c.h, radius=22,
            fill_rgb=(255, 254, 251) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=c.accent_rgb if is_act else BORDER_ARCH,
            border_w=4 if is_act else 2,
            shadow_alpha=0.14 if is_act else 0.06,
            glow_rgb=c.accent_rgb if is_act else None,
            glow_strength=0.68 if is_act else 0.0,
        )
        content = _prepare_card_content(c)
        c_alpha = alpha_scene * (1.0 if is_act else (0.78 if is_rev else 0.34))
        blend_bgra(frame, content, c.x, c.y + dy, alpha_mul=c_alpha)

    for st in scene.stickmen:
        is_sp = (active_voice == st.role)
        draw_arch_stickman(frame, st, global_t, active_slot, speaking=is_sp)
