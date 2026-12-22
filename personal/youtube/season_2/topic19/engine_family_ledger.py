"""
Personal YouTube Season 2 — Topic 19: Warm Hearth Amber & Sage Family Ledger Studio Engine (1920x1080 @ 30fps)
Distinct Season 2 Visual Identity:
  - Warm Hearth Cream & Parchment Amber Backdrop (#FBF5EC -> #EFE2CE)
  - Expressive Hand-Inked Cast (`FamilyStickman`):
      * 'DARA' (ដារ៉ា — Family Sage Shirt)
      * 'MOM'  (អ្នកម្តាយ — Warm Hearth Amber Blouse + gentle bun hair)
  - 3 Custom Live Animated Widgets:
      * `OxygenMaskAllocationWidget` (50% Survival Floor + 20% Emergency Shield + 15-20% Fixed Parent Support)
      * `SupportStabilityCurveWidget` (24-Month Curve: Uncapped Emotional Giving vs Sustainable Fixed Support)
      * `FamilyLedgerMatrixWidget` (3-Row Sustainable Filial Duty Swap Matrix)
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

# Warm Hearth Amber & Sage Family Ledger Studio Palette (RGB)
HEARTH_TOP = (251, 245, 236)       # #FBF5EC warm hearth cream
HEARTH_BOT = (239, 226, 206)       # #EFE2CE soft parchment amber
CARD_ACTIVE = (255, 253, 249)      # #FFFDF9 crisp warm ivory card
CARD_IDLE = (242, 232, 217)        # #F2E8D9 subdued parchment card
BORDER_HEARTH = (214, 198, 176)    # #D6C6B0 warm divider
INK_DARK = (44, 34, 27)            # #2C221B deep espresso ink
INK_MUTED = (112, 98, 86)          # #706256 warm taupe-brown

HEARTH_AMBER = (184, 111, 27)      # #B86F1B parent warmth / signature
FAMILY_SAGE = (58, 115, 87)        # #3A7357 sustainable / steady
TERRA_CLAY = (184, 74, 57)         # #B84A39 over-giving / debt trap
WARM_SLATE = (74, 85, 104)         # #4A5568 survival floor / structure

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
    hex_color: str = "2C221B",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"fam19|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    hex_color: str = "2C221B",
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
    border_rgb: Optional[Tuple[int, int, int]] = BORDER_HEARTH,
    border_w: int = 2,
    shadow_alpha: float = 0.08,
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
        d.rounded_rectangle([pad + 2, pad + 5, pad + w + 2, pad + h + 5], radius=radius, fill=(44, 34, 27, sa))

    d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, fill=(*fill_rgb, 255))
    if border_rgb is not None and border_w > 0:
        d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, outline=(*border_rgb, 255), width=border_w)

    blend_bgra(canvas, pil_to_bgra(im), x - pad, y - pad)


class FamilyLedgerBackdrop:
    """Warm Hearth Amber & Sage Family Ledger studio backdrop."""

    def __init__(self) -> None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ty = (yy / H)[..., None]
        base = np.array(HEARTH_TOP, dtype=np.float32) * (1.0 - ty) + np.array(HEARTH_BOT, dtype=np.float32) * ty

        dist = np.hypot((xx - W * 0.48) / 980.0, (yy - H * 0.30) / 640.0)
        pool = np.clip(1.0 - dist, 0.0, 1.0) ** 1.8
        base += pool[..., None] * np.array([12.0, 9.0, 4.0], dtype=np.float32)

        bgr = cv2.cvtColor(np.clip(base, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        dot_col = rgb_to_bgr((212, 196, 174))
        for gx in range(SAFE_X0, SAFE_X1 + 1, 80):
            for gy in range(SAFE_Y0, SAFE_Y1 + 1, 80):
                cv2.circle(bgr, (gx, gy), 2, dot_col, -1, cv2.LINE_AA)

        # Subtle ledger horizontal rule near foot line
        cv2.line(bgr, (SAFE_X0, 922), (SAFE_X1, 922), rgb_to_bgr((210, 194, 170)), 2, cv2.LINE_AA)
        self._base = bgr

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self._base.copy()
        bar_y0 = SAFE_Y0 + 36
        bar_y1 = SAFE_Y0 + 116
        cv2.line(frame, (SAFE_X0 - 42, bar_y0), (SAFE_X0 - 42, bar_y1), rgb_to_bgr(accent_rgb), 7, cv2.LINE_AA)
        return frame


@dataclass
class FamilyStickman:
    name: str
    x: int
    foot_y: int
    scale: float = 1.0
    role: str = "dara"  # 'dara' | 'mom'
    default_pose: str = "explain_calm"
    facing: int = 1
    pose_by_slot: Dict[int, str] = field(default_factory=dict)


def draw_family_stickman(
    canvas: np.ndarray,
    st: FamilyStickman,
    t: float,
    active_slot: int,
    speaking: bool = False,
) -> None:
    pose = st.pose_by_slot.get(active_slot, st.default_pose)
    s = st.scale
    bob = int(math.sin(t * 2.8 + st.x * 0.01) * (4.0 if speaking else 1.8))
    cx = st.x
    fy = st.foot_y + bob

    ink = rgb_to_bgr(INK_DARK)
    shirt_rgb = FAMILY_SAGE if st.role == "dara" else HEARTH_AMBER
    shirt = rgb_to_bgr(shirt_rgb)
    skin = rgb_to_bgr((249, 224, 194))
    hair_col = rgb_to_bgr((62, 54, 48) if st.role == "mom" else INK_DARK)

    # Soft ground shadow
    cv2.ellipse(canvas, (cx, st.foot_y + 4), (int(44 * s), int(10 * s)), 0, 0, 360, rgb_to_bgr((208, 194, 174)), -1, cv2.LINE_AA)

    hip_y = fy - int(102 * s)
    neck_y = fy - int(224 * s)
    head_r = int(42 * s)
    head_y = neck_y - head_r - int(4 * s)

    # Legs
    lw = max(3, int(7 * s))
    cv2.line(canvas, (cx - int(12 * s), hip_y), (cx - int(26 * s), fy), ink, lw, cv2.LINE_AA)
    cv2.line(canvas, (cx + int(12 * s), hip_y), (cx + int(26 * s), fy), ink, lw, cv2.LINE_AA)

    # Torso
    tw = int(28 * s)
    pts = np.array([
        [cx - tw, neck_y + int(6 * s)],
        [cx + tw, neck_y + int(6 * s)],
        [cx + int(24 * s), hip_y],
        [cx - int(24 * s), hip_y],
    ], dtype=np.int32)
    cv2.fillConvexPoly(canvas, pts, shirt, cv2.LINE_AA)
    cv2.polylines(canvas, [pts], True, ink, max(2, int(3.5 * s)), cv2.LINE_AA)

    # Collar accent
    cv2.fillConvexPoly(
        canvas,
        np.array([[cx - int(11 * s), neck_y + int(6 * s)], [cx + int(11 * s), neck_y + int(6 * s)], [cx, neck_y + int(26 * s)]], dtype=np.int32),
        rgb_to_bgr((255, 250, 240)),
        cv2.LINE_AA,
    )

    # Arms
    sh_y = neck_y + int(18 * s)
    sg = st.facing
    if pose == "confident_up":
        cv2.line(canvas, (cx - tw, sh_y), (cx - int(62 * s), sh_y - int(64 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (cx + tw, sh_y), (cx + int(62 * s), sh_y - int(64 * s)), ink, lw, cv2.LINE_AA)
        cv2.circle(canvas, (cx, head_y - head_r - int(18 * s)), int(13 * s), rgb_to_bgr(HEARTH_AMBER), -1, cv2.LINE_AA)
    elif pose == "point_left":
        cv2.line(canvas, (cx - tw, sh_y), (cx - int(74 * s), sh_y - int(18 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (cx + tw, sh_y), (cx + int(42 * s), sh_y + int(42 * s)), ink, lw, cv2.LINE_AA)
    elif pose == "point_right":
        cv2.line(canvas, (cx + tw, sh_y), (cx + int(74 * s), sh_y - int(18 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (cx - tw, sh_y), (cx - int(42 * s), sh_y + int(42 * s)), ink, lw, cv2.LINE_AA)
    elif pose == "think_chin":
        cv2.line(canvas, (cx - tw, sh_y), (cx - int(36 * s), sh_y + int(44 * s)), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (cx + tw, sh_y), (cx + int(22 * s), head_y + int(24 * s)), ink, lw, cv2.LINE_AA)
    else:  # explain_calm
        wave = int(math.sin(t * 4.5) * 8 * s) if speaking else 0
        cv2.line(canvas, (cx - tw, sh_y), (cx - int(48 * s), sh_y + int(34 * s) + wave), ink, lw, cv2.LINE_AA)
        cv2.line(canvas, (cx + tw, sh_y), (cx + int(56 * s * sg), sh_y + int(10 * s) - wave), ink, lw, cv2.LINE_AA)

    # Head
    cv2.circle(canvas, (cx, head_y), head_r, skin, -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, head_y), head_r, ink, max(2, int(4 * s)), cv2.LINE_AA)

    # Hair / Mom's gentle bun
    if st.role == "mom":
        cv2.circle(canvas, (cx - int(14 * s * sg), head_y - int(34 * s)), int(16 * s), hair_col, -1, cv2.LINE_AA)
        cv2.ellipse(canvas, (cx, head_y - int(22 * s)), (int(38 * s), int(22 * s)), 0, 180, 360, hair_col, -1, cv2.LINE_AA)
    else:
        cv2.ellipse(canvas, (cx, head_y - int(20 * s)), (int(40 * s), int(24 * s)), 0, 180, 360, hair_col, -1, cv2.LINE_AA)

    # Eyes
    eye_y = head_y - int(2 * s)
    cv2.circle(canvas, (cx - int(14 * s), eye_y), max(2, int(4.5 * s)), ink, -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx + int(14 * s), eye_y), max(2, int(4.5 * s)), ink, -1, cv2.LINE_AA)

    # Mouth (animated when speaking)
    my = head_y + int(18 * s)
    if speaking:
        mo = int((0.35 + 0.65 * abs(math.sin(t * 14.0))) * 9 * s)
        cv2.ellipse(canvas, (cx, my), (int(11 * s), max(3, mo)), 0, 0, 360, ink, -1, cv2.LINE_AA)
    else:
        cv2.ellipse(canvas, (cx, my - int(4 * s)), (int(13 * s), int(9 * s)), 0, 20, 160, ink, max(2, int(3.5 * s)), cv2.LINE_AA)

    # Name pill
    pill_im = render_khmer_bgra(st.name, font_size=18, max_width=220, hex_color="FFFDF9", align="center")
    pw = max(92, pill_im.shape[1] + 34)
    ph = 36
    px = cx - pw // 2
    py = st.foot_y + 16
    draw_rounded_box(canvas, px, py, pw, ph, radius=18, fill_rgb=shirt_rgb, border_w=0, shadow_alpha=0.10)
    blend_bgra(canvas, pill_im, cx - pill_im.shape[1] // 2, py + (ph - pill_im.shape[0]) // 2)


@dataclass
class EditorialCard:
    x: int
    y: int
    w: int
    h: int
    focus_slot: int
    accent_rgb: Tuple[int, int, int]
    tag: str = ""
    metric: str = ""
    title_km: str = ""
    body_km: str = ""
    bullets_km: List[str] = field(default_factory=list)
    bar_ratio: Optional[float] = None
    _cache_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


@dataclass
class OxygenMaskAllocationWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class SupportStabilityCurveWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class FamilyLedgerMatrixWidget:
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
    color_rgb: Tuple[int, int, int] = HEARTH_AMBER


@dataclass
class HearthScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = HEARTH_AMBER
    cards: List[EditorialCard] = field(default_factory=list)
    oxygen_widget: Optional[OxygenMaskAllocationWidget] = None
    curve_widget: Optional[SupportStabilityCurveWidget] = None
    matrix_widget: Optional[FamilyLedgerMatrixWidget] = None
    arrows: List[FlowArrow] = field(default_factory=list)
    stickmen: List[FamilyStickman] = field(default_factory=list)
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: HearthScene) -> np.ndarray:
    if scene._header_bgra is not None:
        return scene._header_bgra
    im = Image.new("RGBA", (W, 310), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y_cur = SAFE_Y0
    if scene.kicker:
        kf = load_font(20, bold=True)
        tw = int(d.textlength(scene.kicker, font=kf))
        d.rounded_rectangle([SAFE_X0, y_cur, SAFE_X0 + tw + 30, y_cur + 34], radius=17, fill=(*scene.accent_rgb, 245))
        d.text((SAFE_X0 + 15, y_cur + 5), scene.kicker, fill=(255, 253, 249, 255), font=kf)
        y_cur += 42
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="2C221B", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="706256", align="left")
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
        t_im = render_khmer_png(card.title_km, font_size=27, max_width=card.w - pad * 2, hex_color="2C221B", align="left")
        if y_cur + t_im.height <= card.h - bottom_reserve:
            im.alpha_composite(t_im, (pad, y_cur))
            y_cur += t_im.height + 8

    if card.body_km:
        b_im = render_khmer_png(card.body_km, font_size=21, max_width=card.w - pad * 2, hex_color="52463C", align="left")
        if y_cur + b_im.height <= card.h - bottom_reserve:
            im.alpha_composite(b_im, (pad, y_cur))
            y_cur += b_im.height + 8

    for b in card.bullets_km:
        bl_im = render_khmer_png(b, font_size=20, max_width=card.w - pad * 2, hex_color="3A3028", align="left")
        if y_cur + bl_im.height <= card.h - bottom_reserve:
            im.alpha_composite(bl_im, (pad, y_cur))
            y_cur += bl_im.height + 6

    if card.bar_ratio is not None:
        bw_max = card.w - pad * 2
        by = card.h - 24
        d.rounded_rectangle([pad, by, pad + bw_max, by + 10], radius=5, fill=(222, 210, 194, 255))
        fill_w = max(8, int(bw_max * max(0.0, min(1.0, card.bar_ratio))))
        d.rounded_rectangle([pad, by, pad + fill_w, by + 10], radius=5, fill=(*card.accent_rgb, 255))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_oxygen_mask(canvas: np.ndarray, w: OxygenMaskAllocationWidget, active_slot: int) -> None:
    """3-Layer Oxygen Mask Allocation Widget: Own Floor -> Emergency Shield -> Parent Support."""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_HEARTH, border_w=3)
    cx = w.x + w.w // 2
    hdr = render_khmer_bgra("ក្បួនម៉ាស់អុកស៊ីសែន (100% ប្រាក់ខែ)", font_size=22, max_width=w.w - 60, hex_color="2C221B", align="center")
    blend_bgra(canvas, hdr, cx - hdr.shape[1] // 2, w.y + 24)

    rows = [
        (0, WARM_SLATE, "១. ថ្លៃរស់នៅខ្លួនឯង (ផ្ទះ & ម្ហូប)", "50%", 0.90),
        (1, FAMILY_SAGE, "២. មូលនិធិបម្រុង & សន្សំ", "20%", 0.62),
        (2, HEARTH_AMBER, "៣. ផ្ញើជូនម៉ែប៉ាទៀងទាត់", "15–20%", 0.54),
    ]
    bx0, bw_max = w.x + 42, w.w - 84
    for idx, (slot, col, label, val, wf) in enumerate(rows):
        ry = w.y + 98 + idx * 136
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, bx0, ry, bw_max, 112, radius=18,
            fill_rgb=(255, 254, 251) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=col if is_rev else BORDER_HEARTH, border_w=4 if is_act else 2,
            shadow_alpha=0.11 if is_act else 0.04, glow_rgb=col if is_act else None, glow_strength=0.60 if is_act else 0.0,
        )
        lim = render_khmer_bgra(label, font_size=20, max_width=bw_max - 200, hex_color="2C221B" if is_rev else "8F8275", align="left")
        vim = render_khmer_bgra(val, font_size=24, max_width=175, hex_color=f"{col[0]:02X}{col[1]:02X}{col[2]:02X}" if is_rev else "8F8275", align="right")
        blend_bgra(canvas, lim, bx0 + 22, ry + 18)
        blend_bgra(canvas, vim, bx0 + bw_max - vim.shape[1] - 22, ry + 15)

        bar_y = ry + 68
        bar_w = bw_max - 44
        draw_rounded_box(canvas, bx0 + 22, bar_y, bar_w, 22, radius=11, fill_rgb=(228, 218, 202), border_w=0, shadow_alpha=0.0)
        fill_w = max(28, int(bar_w * wf))
        draw_rounded_box(canvas, bx0 + 22, bar_y, fill_w, 22, radius=11, fill_rgb=col if is_rev else BORDER_HEARTH, border_w=0, shadow_alpha=0.0)

    draw_rounded_box(canvas, bx0, w.y + 522, bw_max, 68, radius=16, fill_rgb=(232, 244, 236) if active_slot >= 2 else (250, 239, 220), border_rgb=FAMILY_SAGE if active_slot >= 2 else HEARTH_AMBER, border_w=2, shadow_alpha=0.05)
    ft = render_khmer_bgra("សល់ 10–15% សម្រាប់សប្បាយខ្លួនឯង & គ្មានអារម្មណ៍ខុស!", font_size=20, max_width=bw_max - 36, hex_color="25513B" if active_slot >= 2 else "8A5010", align="center")
    blend_bgra(canvas, ft, cx - ft.shape[1] // 2, w.y + 522 + (68 - ft.shape[0]) // 2)


def draw_stability_curve(canvas: np.ndarray, g: SupportStabilityCurveWidget, active_slot: int, slot_elapsed: float) -> None:
    """Animated 24-Month Stability Curve: Uncapped Giving vs Fixed Sustainable Support."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_HEARTH, border_w=3)
    px0, py0 = g.x + 74, g.y + 132
    px1, py1 = g.x + g.w - 50, g.y + g.h - 92
    ink = rgb_to_bgr(INK_DARK)
    grid = rgb_to_bgr((224, 212, 196))

    hdr = render_khmer_bgra("ស្ថិរភាព ២៤ ខែ៖ ផ្ញើលើសលទ្ធភាព vs ផ្ញើថេរ", font_size=21, max_width=g.w - 70, hex_color="2C221B", align="center")
    blend_bgra(canvas, hdr, g.x + (g.w - hdr.shape[1]) // 2, g.y + 24)

    draw_rounded_box(canvas, px0, g.y + 72, 278, 38, radius=14, fill_rgb=(250, 228, 224), border_rgb=TERRA_CLAY, border_w=2, shadow_alpha=0.03)
    la = render_khmer_bgra("ផ្ញើលើសលទ្ធភាព → ដួល", font_size=16, max_width=258, hex_color="8E3124", align="center")
    blend_bgra(canvas, la, px0 + (278 - la.shape[1]) // 2, g.y + 72 + (38 - la.shape[0]) // 2)

    if active_slot >= 1:
        rx0 = px0 + 296
        draw_rounded_box(canvas, rx0, g.y + 72, 294, 38, radius=14, fill_rgb=(232, 244, 236), border_rgb=FAMILY_SAGE, border_w=2, shadow_alpha=0.03)
        lb = render_khmer_bgra("ផ្ញើថេរ → រឹងមាំ & កើនឡើង", font_size=16, max_width=276, hex_color="25513B", align="center")
        blend_bgra(canvas, lb, rx0 + (294 - lb.shape[1]) // 2, g.y + 72 + (38 - lb.shape[0]) // 2)

    for frac in (0.25, 0.50, 0.75, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    for xf, lbl in [(0.08, "ខែទី 1"), (0.36, "ខែទី 6"), (0.64, "ខែទី 12"), (0.92, "ខែទី 24")]:
        lx = int(px0 + xf * (px1 - px0))
        cv2.line(canvas, (lx, py1 - 5), (lx, py1 + 6), ink, 2)
        lim = render_khmer_bgra(lbl, font_size=18, max_width=145, hex_color="706256", align="center")
        blend_bgra(canvas, lim, lx - lim.shape[1] // 2, py1 + 14)

    steps = 80
    u_a = ease_out_cubic(min(1.0, slot_elapsed / 0.85)) if active_slot == 0 else 1.0
    pts_a = []
    for i in range(steps + 1):
        s = i / steps
        if s > u_a:
            break
        val = max(0.10, min(0.84, 0.74 - 0.62 * (s ** 1.18)))
        pts_a.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
    if len(pts_a) >= 2:
        cv2.polylines(canvas, [np.array(pts_a, dtype=np.int32)], False, rgb_to_bgr(TERRA_CLAY), 6, cv2.LINE_AA)

    if active_slot >= 1:
        u_b = ease_out_cubic(min(1.0, slot_elapsed / 0.95)) if active_slot == 1 else 1.0
        pts_b = []
        for i in range(steps + 1):
            s = i / steps
            if s > u_b:
                break
            val = max(0.12, min(0.88, 0.44 + 0.38 * (s ** 0.92)))
            pts_b.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
        if len(pts_b) >= 2:
            cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, rgb_to_bgr(FAMILY_SAGE), 7, cv2.LINE_AA)
            if u_b > 0.90:
                cv2.circle(canvas, tuple(pts_b[-1]), 11, rgb_to_bgr(FAMILY_SAGE), -1, cv2.LINE_AA)


def draw_family_matrix(canvas: np.ndarray, m: FamilyLedgerMatrixWidget, active_slot: int) -> None:
    """3-Row Sustainable Filial Duty Swap Matrix."""
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_HEARTH, border_w=3)
    rows = [
        (0, HEARTH_AMBER, "ផ្ញើពេលគេទារ", "កំណត់ថ្ងៃ & ចំនួនថេរ", "FIXED DATE"),
        (1, WARM_SLATE, "លាក់ថ្លៃចំណាយ", "ប្រាប់ការពិតដោយទន់ភ្លន់", "BE HONEST"),
        (2, FAMILY_SAGE, "ឲ្យតែសាច់ប្រាក់", "មូលនិធិសុខភាពម៉ែប៉ា", "HEALTH FIRST"),
    ]
    for idx, (slot, col, left_km, right_km, badge) in enumerate(rows):
        ry = m.y + 42 + idx * 176
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, m.x + 28, ry, m.w - 56, 140, radius=20,
            fill_rgb=(255, 254, 251) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=col if is_rev else BORDER_HEARTH, border_w=4 if is_act else 2,
            shadow_alpha=0.10 if is_act else 0.04, glow_rgb=col if is_act else None, glow_strength=0.60 if is_act else 0.0,
        )
        lim = render_khmer_bgra(left_km, font_size=21, max_width=235, hex_color="B84A39" if is_rev else "8F8275", align="left")
        rim = render_khmer_bgra(right_km, font_size=20, max_width=245, hex_color="25513B" if is_rev else "8F8275", align="left")
        blend_bgra(canvas, lim, m.x + 48, ry + (140 - lim.shape[0]) // 2)

        ax0, ax1, ay = m.x + 266, m.x + 318, ry + 70
        cv2.line(canvas, (ax0, ay), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_HEARTH), 5, cv2.LINE_AA)
        cv2.line(canvas, (ax1 - 11, ay - 9), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_HEARTH), 5, cv2.LINE_AA)
        cv2.line(canvas, (ax1 - 11, ay + 9), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_HEARTH), 5, cv2.LINE_AA)

        blend_bgra(canvas, rim, m.x + 332, ry + (140 - rim.shape[0]) // 2)

        pw, ph = 158, 62
        px, py = m.x + m.w - pw - 48, ry + (140 - ph) // 2
        draw_rounded_box(canvas, px, py, pw, ph, radius=14, fill_rgb=col if is_rev else BORDER_HEARTH, border_w=0, shadow_alpha=0.08)
        bim = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bim)
        bf = load_font(16, bold=True)
        tw = int(bd.textlength(badge, font=bf))
        bd.text(((pw - tw) // 2, 22), badge, fill=(255, 253, 249, 255), font=bf)
        blend_bgra(canvas, pil_to_bgra(bim), px, py)


def draw_hearth_scene(
    frame: np.ndarray,
    scene: HearthScene,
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

    if scene.oxygen_widget is not None:
        draw_oxygen_mask(frame, scene.oxygen_widget, active_slot)
    if scene.curve_widget is not None:
        draw_stability_curve(frame, scene.curve_widget, active_slot, slot_elapsed)
    if scene.matrix_widget is not None:
        draw_family_matrix(frame, scene.matrix_widget, active_slot)

    for c in scene.cards:
        is_rev = active_slot >= c.focus_slot
        is_act = active_slot == c.focus_slot
        dy = int((1.0 - ease_out_cubic(min(1.0, slot_elapsed / 0.35))) * 14) if is_act else 0
        draw_rounded_box(
            frame, c.x, c.y + dy, c.w, c.h, radius=22,
            fill_rgb=(255, 254, 251) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=c.accent_rgb if is_act else BORDER_HEARTH,
            border_w=4 if is_act else 2,
            shadow_alpha=0.13 if is_act else 0.05,
            glow_rgb=c.accent_rgb if is_act else None,
            glow_strength=0.66 if is_act else 0.0,
        )
        content = _prepare_card_content(c)
        c_alpha = alpha_scene * (1.0 if is_act else (0.78 if is_rev else 0.34))
        blend_bgra(frame, content, c.x, c.y + dy, alpha_mul=c_alpha)

    for st in scene.stickmen:
        is_sp = (active_voice == st.role)
        draw_family_stickman(frame, st, global_t, active_slot, speaking=is_sp)
