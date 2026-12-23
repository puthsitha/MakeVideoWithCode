"""
Personal YouTube Season 3 — Topic 22 (Bubu & Dudu Edition):
Blush Peach & Cocoa Cozy Cafe Studio Engine (1920x1080 @ 30fps)
WITH LIVE ANIMATED BACKGROUND:
  - Breathing ambient cafe light pool
  - Drifting soft pastel bokeh orbs
  - Floating subtle hearts & 4-point sparkles
  - Gentle polaroid breathing motion
Cross-platform: uses pre-baked macOS CoreText Khmer PNGs from output/text_cache/*.png!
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

TOPIC_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOPIC_DIR.parents[3] if len(TOPIC_DIR.parents) >= 4 else TOPIC_DIR
OUT_DIR = TOPIC_DIR / "output"
TEXT_CACHE_DIR = OUT_DIR / "text_cache"
KHMER_FLEX_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# Blush Peach & Cocoa Cozy Cafe Palette (RGB)
BLUSH_TOP = (253, 243, 239)        # #FDF3EF blush cream
BLUSH_BOT = (243, 221, 212)        # #F3DDD4 warm peach latte
CARD_ACTIVE = (255, 253, 252)      # #FFFDFC crisp ivory-milk card
CARD_IDLE = (246, 234, 228)        # #F6EAE4 subdued peach card
BORDER_PEACH = (222, 198, 188)     # #DEC6BC warm divider
INK_DARK = (47, 33, 29)            # #2F211D deep espresso ink
INK_MUTED = (118, 96, 88)          # #766058 cocoa muted

DUSTY_ROSE = (201, 91, 107)        # #C95B6B hurt / silent hint
COCOA_BROWN = (92, 64, 56)         # #5C4038 grounded warmth
SAGE_MINT = (72, 130, 110)         # #48826E healthy direct love
HONEY_AMBER = (200, 138, 40)       # #C88A28 cozy cafe highlight

_KHMER_BGRA_CACHE: Dict[str, np.ndarray] = {}
_IMG_CACHE: Dict[str, np.ndarray] = {}


def rgb_to_bgr(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
    return (int(c[2]), int(c[1]), int(c[0]))


def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4 * u * u * u if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/SFNS.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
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


def _text_cache_path(
    text: str, font_size: int, max_width: int, hex_color: str, align: str,
    shadow: int, font_name: str, stroke_width: float, stroke_hex: str,
) -> Path:
    key = hashlib.sha1(
        f"bubu22|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
    ).hexdigest()[:16]
    return TEXT_CACHE_DIR / f"km_{key}.png"


def render_khmer_png(
    text: str,
    font_size: int = 32,
    max_width: int = 900,
    hex_color: str = "2F211D",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    out_path = _text_cache_path(text, font_size, max_width, hex_color, align, shadow, font_name, stroke_width, stroke_hex)
    if not out_path.exists():
        if KHMER_FLEX_BIN.exists():
            subprocess.check_call(
                [
                    str(KHMER_FLEX_BIN), text, str(int(font_size)), str(int(max_width)), hex_color, str(out_path),
                    align, str(int(shadow)), font_name, str(stroke_width), stroke_hex,
                ],
                stdout=subprocess.DEVNULL,
            )
        else:
            im_fb = Image.new("RGBA", (max_width, font_size * 2), (0, 0, 0, 0))
            d_fb = ImageDraw.Draw(im_fb)
            col = tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4)) + (255,)
            d_fb.text((4, 4), text, fill=col, font=load_font(font_size, bold=True))
            im_fb.save(out_path)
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
    hex_color: str = "2F211D",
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
    border_rgb: Optional[Tuple[int, int, int]] = BORDER_PEACH,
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
            ga = int(44 * glow_strength * (1.0 - gi * 0.25))
            d.rounded_rectangle(
                [pad - gw, pad - gw, pad + w + gw, pad + h + gw],
                radius=radius + gw,
                outline=(*glow_rgb, ga),
                width=4,
            )

    if shadow_alpha > 0.01:
        sa = int(255 * shadow_alpha)
        d.rounded_rectangle([pad + 2, pad + 5, pad + w + 2, pad + h + 5], radius=radius, fill=(47, 33, 29, sa))

    d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, fill=(*fill_rgb, 255))
    if border_rgb is not None and border_w > 0:
        d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, outline=(*border_rgb, 255), width=border_w)

    blend_bgra(canvas, pil_to_bgra(im), x - pad, y - pad)


def resolve_scene_image(filename: str) -> Optional[Path]:
    candidates = [
        TOPIC_DIR / "scene_art" / filename,
        ROOT_DIR / "personal/reels/season_3/topic22/topic22_scenes" / filename,
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def draw_polaroid_image(
    canvas: np.ndarray,
    filename: str,
    x: int,
    y: int,
    w: int,
    h: int,
    border_rgb: Tuple[int, int, int] = DUSTY_ROSE,
    caption_km: str = "",
) -> None:
    draw_rounded_box(
        canvas, x, y, w, h, radius=24,
        fill_rgb=CARD_ACTIVE, border_rgb=border_rgb, border_w=4, shadow_alpha=0.14,
    )
    pad = 14
    cap_h = 46 if caption_km else 0
    iw, ih = w - pad * 2, h - pad * 2 - cap_h
    ck = f"{filename}|{iw}x{ih}"
    if ck not in _IMG_CACHE:
        p = resolve_scene_image(filename)
        if p is None:
            return
        im = Image.open(p).convert("RGB")
        src_ratio = im.width / max(1, im.height)
        dst_ratio = iw / max(1, ih)
        if src_ratio > dst_ratio:
            new_w = int(im.height * dst_ratio)
            left = (im.width - new_w) // 2
            im = im.crop((left, 0, left + new_w, im.height))
        else:
            new_h = int(im.width / dst_ratio)
            top = int((im.height - new_h) * 0.45)
            im = im.crop((0, top, im.width, top + new_h))
        im = im.resize((iw, ih), Image.Resampling.LANCZOS)

        mask = Image.new("L", (iw, ih), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, iw, ih], radius=16, fill=255)
        rgba = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
        rgba.paste(im, (0, 0), mask)
        _IMG_CACHE[ck] = pil_to_bgra(rgba)

    blend_bgra(canvas, _IMG_CACHE[ck], x + pad, y + pad)

    if caption_km:
        cap = render_khmer_bgra(caption_km, font_size=19, max_width=w - 30, hex_color="5C4038", align="center")
        blend_bgra(canvas, cap, x + (w - cap.shape[1]) // 2, y + h - cap_h + (cap_h - cap.shape[0]) // 2 - 4)


def _draw_heart(overlay: np.ndarray, cx: int, cy: int, size: int, color_bgr: Tuple[int, int, int]) -> None:
    r = max(3, int(size * 0.34))
    cv2.circle(overlay, (cx - r + 1, cy - r // 2), r, color_bgr, -1, cv2.LINE_AA)
    cv2.circle(overlay, (cx + r - 1, cy - r // 2), r, color_bgr, -1, cv2.LINE_AA)
    pts = np.array([
        [cx - int(size * 0.66), cy - r // 4],
        [cx + int(size * 0.66), cy - r // 4],
        [cx, cy + int(size * 0.72)],
    ], dtype=np.int32)
    cv2.fillConvexPoly(overlay, pts, color_bgr, cv2.LINE_AA)


def _draw_sparkle(overlay: np.ndarray, cx: int, cy: int, size: int, color_bgr: Tuple[int, int, int]) -> None:
    arm = max(4, size)
    thin = max(2, size // 4)
    cv2.line(overlay, (cx - arm, cy), (cx + arm, cy), color_bgr, thin, cv2.LINE_AA)
    cv2.line(overlay, (cx, cy - arm), (cx, cy + arm), color_bgr, thin, cv2.LINE_AA)
    cv2.circle(overlay, (cx, cy), max(2, thin), color_bgr, -1, cv2.LINE_AA)


class AnimatedBlushCafeBackdrop:
    """Blush Peach & Cocoa Cozy Cafe studio with LIVE animated bokeh, hearts & sparkles."""

    def __init__(self) -> None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ty = (yy / H)[..., None]
        base = np.array(BLUSH_TOP, dtype=np.float32) * (1.0 - ty) + np.array(BLUSH_BOT, dtype=np.float32) * ty
        bgr = cv2.cvtColor(np.clip(base, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        self._base = bgr

        rng = np.random.default_rng(2202)
        # Soft bokeh orbs (slow upward drift)
        self._bokeh = []
        for _ in range(18):
            self._bokeh.append({
                "x0": float(rng.uniform(40, W - 40)),
                "y0": float(rng.uniform(0, H)),
                "r": int(rng.integers(26, 78)),
                "vy": float(rng.uniform(10.0, 24.0)),
                "amp": float(rng.uniform(14.0, 32.0)),
                "phase": float(rng.uniform(0, 2 * math.pi)),
                "color": rgb_to_bgr((255, 246, 240) if rng.random() > 0.35 else (246, 210, 206)),
                "alpha": float(rng.uniform(0.18, 0.34)),
            })

        # Floating cute hearts & sparkles
        self._particles = []
        for i in range(16):
            self._particles.append({
                "kind": "heart" if i % 2 == 0 else "sparkle",
                "x0": float(rng.uniform(48, W - 48)),
                "y0": float(rng.uniform(0, H)),
                "size": int(rng.integers(10, 19)),
                "vy": float(rng.uniform(18.0, 38.0)),
                "amp": float(rng.uniform(12.0, 28.0)),
                "phase": float(rng.uniform(0, 2 * math.pi)),
                "color": rgb_to_bgr(DUSTY_ROSE if i % 3 == 0 else (HONEY_AMBER if i % 3 == 1 else SAGE_MINT)),
                "alpha": float(rng.uniform(0.16, 0.28)),
            })

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self._base.copy()

        # Soft drifting ambient bokeh layer
        bokeh_ov = frame.copy()
        for b in self._bokeh:
            by = int((b["y0"] - t * b["vy"]) % (H + b["r"] * 2)) - b["r"]
            bx = int(b["x0"] + math.sin(t * 0.55 + b["phase"]) * b["amp"])
            cv2.circle(bokeh_ov, (bx, by), b["r"], b["color"], -1, cv2.LINE_AA)
        cv2.addWeighted(bokeh_ov, 0.26, frame, 0.74, 0.0, frame)

        # Gentle floating hearts & sparkles layer
        part_ov = frame.copy()
        for p in self._particles:
            py = int((p["y0"] - t * p["vy"]) % (H + 60)) - 30
            px = int(p["x0"] + math.sin(t * 0.9 + p["phase"]) * p["amp"])
            pulse = 0.85 + 0.22 * math.sin(t * 2.2 + p["phase"])
            sz = max(6, int(p["size"] * pulse))
            if p["kind"] == "heart":
                _draw_heart(part_ov, px, py, sz, p["color"])
            else:
                _draw_sparkle(part_ov, px, py, sz, p["color"])
        cv2.addWeighted(part_ov, 0.22, frame, 0.78, 0.0, frame)

        # Subtle dot-grid overlay for editorial precision
        dot_col = rgb_to_bgr((218, 198, 190))
        for gx in range(SAFE_X0, SAFE_X1 + 1, 80):
            for gy in range(SAFE_Y0, SAFE_Y1 + 1, 80):
                cv2.circle(frame, (gx, gy), 2, dot_col, -1, cv2.LINE_AA)

        # Breathing accent bar next to header
        bar_y0 = SAFE_Y0 + 36
        bar_y1 = SAFE_Y0 + 116
        cv2.line(frame, (SAFE_X0 - 42, bar_y0), (SAFE_X0 - 42, bar_y1), rgb_to_bgr(accent_rgb), 7, cv2.LINE_AA)
        return frame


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
class PolaroidPanel:
    filename: str
    x: int
    y: int
    w: int
    h: int
    border_rgb: Tuple[int, int, int] = DUSTY_ROSE
    caption_km: str = ""


@dataclass
class MindReadLoopWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class DistanceVsClosenessCurveWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class DirectSpeakMatrixWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class CafeScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = DUSTY_ROSE
    cards: List[EditorialCard] = field(default_factory=list)
    polaroid: Optional[PolaroidPanel] = None
    loop_widget: Optional[MindReadLoopWidget] = None
    curve_widget: Optional[DistanceVsClosenessCurveWidget] = None
    matrix_widget: Optional[DirectSpeakMatrixWidget] = None
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: CafeScene) -> np.ndarray:
    if scene._header_bgra is not None:
        return scene._header_bgra
    im = Image.new("RGBA", (W, 310), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y_cur = SAFE_Y0
    if scene.kicker:
        kf = load_font(20, bold=True)
        tw = int(d.textlength(scene.kicker, font=kf))
        d.rounded_rectangle([SAFE_X0, y_cur, SAFE_X0 + tw + 30, y_cur + 34], radius=17, fill=(*scene.accent_rgb, 245))
        d.text((SAFE_X0 + 15, y_cur + 5), scene.kicker, fill=(255, 253, 252, 255), font=kf)
        y_cur += 42
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="2F211D", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="766058", align="left")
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
        t_im = render_khmer_png(card.title_km, font_size=27, max_width=card.w - pad * 2, hex_color="2F211D", align="left")
        if y_cur + t_im.height <= card.h - bottom_reserve:
            im.alpha_composite(t_im, (pad, y_cur))
            y_cur += t_im.height + 8

    if card.body_km:
        b_im = render_khmer_png(card.body_km, font_size=21, max_width=card.w - pad * 2, hex_color="5A4741", align="left")
        if y_cur + b_im.height <= card.h - bottom_reserve:
            im.alpha_composite(b_im, (pad, y_cur))
            y_cur += b_im.height + 8

    for b in card.bullets_km:
        bl_im = render_khmer_png(b, font_size=20, max_width=card.w - pad * 2, hex_color="3B2C27", align="left")
        if y_cur + bl_im.height <= card.h - bottom_reserve:
            im.alpha_composite(bl_im, (pad, y_cur))
            y_cur += bl_im.height + 6

    if card.bar_ratio is not None:
        bw_max = card.w - pad * 2
        by = card.h - 24
        d.rounded_rectangle([pad, by, pad + bw_max, by + 10], radius=5, fill=(230, 212, 204, 255))
        fill_w = max(8, int(bw_max * max(0.0, min(1.0, card.bar_ratio))))
        d.rounded_rectangle([pad, by, pad + fill_w, by + 10], radius=5, fill=(*card.accent_rgb, 255))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_mind_read_loop(canvas: np.ndarray, w: MindReadLoopWidget, active_slot: int) -> None:
    """3-Stage Mind-Reading Trap Loop Widget."""
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_PEACH, border_w=3)
    cx = w.x + w.w // 2
    hdr = render_khmer_bgra("វដ្តទាយចិត្តខុស → ហត់ចិត្តទាំង ២ នាក់!", font_size=22, max_width=w.w - 60, hex_color="2F211D", align="center")
    blend_bgra(canvas, hdr, cx - hdr.shape[1] // 2, w.y + 24)

    rows = [
        (0, HONEY_AMBER, "១. ឌូឌូនិយាយ «អត់អីទេ»", "HINT", 0.56),
        (1, DUSTY_ROSE, "២. ប៊ូប៊ូទាយខុស → កាន់តែធុញ", "GUESS", 0.78),
        (2, COCOA_BROWN, "៣. កើតជញ្ជាំងមើលមិនឃើញ!", "WALL", 0.94),
    ]
    bx0, bw_max = w.x + 38, w.w - 76
    for idx, (slot, col, label, val, wf) in enumerate(rows):
        ry = w.y + 98 + idx * 136
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, bx0, ry, bw_max, 112, radius=18,
            fill_rgb=(255, 254, 253) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=col if is_rev else BORDER_PEACH, border_w=4 if is_act else 2,
            shadow_alpha=0.11 if is_act else 0.04, glow_rgb=col if is_act else None, glow_strength=0.60 if is_act else 0.0,
        )
        lim = render_khmer_bgra(label, font_size=19, max_width=bw_max - 195, hex_color="2F211D" if is_rev else "9B8982", align="left")
        vim = render_khmer_bgra(val, font_size=22, max_width=165, hex_color=f"{col[0]:02X}{col[1]:02X}{col[2]:02X}" if is_rev else "9B8982", align="right")
        blend_bgra(canvas, lim, bx0 + 20, ry + 18)
        blend_bgra(canvas, vim, bx0 + bw_max - vim.shape[1] - 20, ry + 16)

        bar_y = ry + 68
        bar_w = bw_max - 40
        draw_rounded_box(canvas, bx0 + 20, bar_y, bar_w, 22, radius=11, fill_rgb=(234, 218, 212), border_w=0, shadow_alpha=0.0)
        fill_w = max(28, int(bar_w * wf))
        draw_rounded_box(canvas, bx0 + 20, bar_y, fill_w, 22, radius=11, fill_rgb=col if is_rev else BORDER_PEACH, border_w=0, shadow_alpha=0.0)

    draw_rounded_box(canvas, bx0, w.y + 522, bw_max, 68, radius=16, fill_rgb=(230, 244, 238) if active_slot >= 2 else (252, 232, 234), border_rgb=SAGE_MINT if active_slot >= 2 else DUSTY_ROSE, border_w=2, shadow_alpha=0.05)
    ft = render_khmer_bgra("គ្មានអ្នកណាអានចិត្តគេបានទេ — ប្រាប់ត្រង់ៗល្អជាង!", font_size=19, max_width=bw_max - 36, hex_color="2F5E4E" if active_slot >= 2 else "943846", align="center")
    blend_bgra(canvas, ft, cx - ft.shape[1] // 2, w.y + 522 + (68 - ft.shape[0]) // 2)


def draw_closeness_curve(canvas: np.ndarray, g: DistanceVsClosenessCurveWidget, active_slot: int, slot_elapsed: float) -> None:
    """Closeness Over 10 Arguments: Silent Hints vs Direct Soft Requests."""
    draw_rounded_box(canvas, g.x, g.y, g.w, g.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_PEACH, border_w=3)
    px0, py0 = g.x + 70, g.y + 132
    px1, py1 = g.x + g.w - 46, g.y + g.h - 92
    ink = rgb_to_bgr(INK_DARK)
    grid = rgb_to_bgr((230, 212, 204))

    hdr = render_khmer_bgra("ភាពជិតស្និទ្ធ៖ ទាយចិត្ត vs និយាយត្រង់ដោយទន់ភ្លន់", font_size=20, max_width=g.w - 60, hex_color="2F211D", align="center")
    blend_bgra(canvas, hdr, g.x + (g.w - hdr.shape[1]) // 2, g.y + 24)

    draw_rounded_box(canvas, px0, g.y + 72, 260, 38, radius=14, fill_rgb=(252, 232, 236), border_rgb=DUSTY_ROSE, border_w=2, shadow_alpha=0.03)
    la = render_khmer_bgra("ទាយចិត្ត → ឆ្ងាយគ្នា", font_size=15, max_width=244, hex_color="943846", align="center")
    blend_bgra(canvas, la, px0 + (260 - la.shape[1]) // 2, g.y + 72 + (38 - la.shape[0]) // 2)

    if active_slot >= 1:
        rx0 = px0 + 276
        draw_rounded_box(canvas, rx0, g.y + 72, 268, 38, radius=14, fill_rgb=(230, 244, 238), border_rgb=SAGE_MINT, border_w=2, shadow_alpha=0.03)
        lb = render_khmer_bgra("និយាយត្រង់ → កាន់តែជិត!", font_size=15, max_width=252, hex_color="2F5E4E", align="center")
        blend_bgra(canvas, lb, rx0 + (268 - lb.shape[1]) // 2, g.y + 72 + (38 - lb.shape[0]) // 2)

    for frac in (0.25, 0.50, 0.75, 1.0):
        yy = int(py1 - frac * (py1 - py0))
        cv2.line(canvas, (px0, yy), (px1, yy), grid, 2)
    cv2.line(canvas, (px0, py0), (px0, py1), ink, 3)
    cv2.line(canvas, (px0, py1), (px1, py1), ink, 3)

    for xf, lbl in [(0.06, "លើកទី 1"), (0.35, "លើកទី 3"), (0.65, "លើកទី 6"), (0.93, "លើកទី 10")]:
        lx = int(px0 + xf * (px1 - px0))
        cv2.line(canvas, (lx, py1 - 5), (lx, py1 + 6), ink, 2)
        lim = render_khmer_bgra(lbl, font_size=17, max_width=130, hex_color="766058", align="center")
        blend_bgra(canvas, lim, lx - lim.shape[1] // 2, py1 + 14)

    steps = 80
    u_a = ease_out_cubic(min(1.0, slot_elapsed / 0.85)) if active_slot == 0 else 1.0
    pts_a = []
    for i in range(steps + 1):
        s = i / steps
        if s > u_a:
            break
        val = max(0.10, min(0.86, 0.72 - 0.60 * (s ** 1.15)))
        pts_a.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
    if len(pts_a) >= 2:
        cv2.polylines(canvas, [np.array(pts_a, dtype=np.int32)], False, rgb_to_bgr(DUSTY_ROSE), 6, cv2.LINE_AA)

    if active_slot >= 1:
        u_b = ease_out_cubic(min(1.0, slot_elapsed / 0.95)) if active_slot == 1 else 1.0
        pts_b = []
        for i in range(steps + 1):
            s = i / steps
            if s > u_b:
                break
            val = max(0.20, min(0.90, 0.56 + 0.32 * (s ** 0.90)))
            pts_b.append([int(px0 + s * (px1 - px0)), int(py1 - val * (py1 - py0))])
        if len(pts_b) >= 2:
            cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, rgb_to_bgr(SAGE_MINT), 7, cv2.LINE_AA)
            if u_b > 0.90:
                cv2.circle(canvas, tuple(pts_b[-1]), 11, rgb_to_bgr(HONEY_AMBER), -1, cv2.LINE_AA)


def draw_direct_matrix(canvas: np.ndarray, m: DirectSpeakMatrixWidget, active_slot: int) -> None:
    """3-Row Direct & Kind Communication Swap Matrix."""
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_PEACH, border_w=3)
    rows = [
        (0, DUSTY_ROSE, "«អូនអត់អីទេ...»", "«អូនហត់ សុំឱបបន្តិច!»", "ASK HUG"),
        (1, HONEY_AMBER, "ស្ងៀម & ធ្វើមុខក្រញ៉ូវ", "«រវល់ ឆ្លើយសារមួយម៉ាត់»", "TEXT ME"),
        (2, SAGE_MINT, "រំពឹងគេអានចិត្ត", "ប្រាប់ត្រង់ដោយកក់ក្តៅ", "CLEAR LOVE"),
    ]
    for idx, (slot, col, left_km, right_km, badge) in enumerate(rows):
        ry = m.y + 42 + idx * 176
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, m.x + 26, ry, m.w - 52, 140, radius=20,
            fill_rgb=(255, 254, 253) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=col if is_rev else BORDER_PEACH, border_w=4 if is_act else 2,
            shadow_alpha=0.10 if is_act else 0.04, glow_rgb=col if is_act else None, glow_strength=0.60 if is_act else 0.0,
        )
        lim = render_khmer_bgra(left_km, font_size=19, max_width=215, hex_color="C95B6B" if is_rev else "9B8982", align="left")
        rim = render_khmer_bgra(right_km, font_size=19, max_width=225, hex_color="2F5E4E" if is_rev else "9B8982", align="left")
        blend_bgra(canvas, lim, m.x + 44, ry + (140 - lim.shape[0]) // 2)

        ax0, ax1, ay = m.x + 260, m.x + 306, ry + 70
        cv2.line(canvas, (ax0, ay), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_PEACH), 5, cv2.LINE_AA)
        cv2.line(canvas, (ax1 - 10, ay - 8), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_PEACH), 5, cv2.LINE_AA)
        cv2.line(canvas, (ax1 - 10, ay + 8), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_PEACH), 5, cv2.LINE_AA)

        blend_bgra(canvas, rim, m.x + 318, ry + (140 - rim.shape[0]) // 2)

        pw, ph = 148, 58
        px, py = m.x + m.w - pw - 42, ry + (140 - ph) // 2
        draw_rounded_box(canvas, px, py, pw, ph, radius=14, fill_rgb=col if is_rev else BORDER_PEACH, border_w=0, shadow_alpha=0.08)
        bim = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bim)
        bf = load_font(16, bold=True)
        tw = int(bd.textlength(badge, font=bf))
        bd.text(((pw - tw) // 2, 20), badge, fill=(255, 253, 252, 255), font=bf)
        blend_bgra(canvas, pil_to_bgra(bim), px, py)


def draw_cafe_scene(
    frame: np.ndarray,
    scene: CafeScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    active_slot = 0
    slot_elapsed = local_t
    for item in focus_timeline:
        if float(item["local_start"]) <= local_t:
            active_slot = int(item["focus_slot"])
            slot_elapsed = max(0.0, local_t - float(item["local_start"]))

    alpha_scene = max(0.0, 1.0 - exit_progress)
    hdr = _prepare_header(scene)
    blend_bgra(frame, hdr, 0, 0, alpha_mul=alpha_scene)

    if scene.polaroid is not None:
        p = scene.polaroid
        float_y = int(math.sin(global_t * 1.45) * 5.0)
        draw_polaroid_image(frame, p.filename, p.x, p.y + float_y, p.w, p.h, p.border_rgb, p.caption_km)

    if scene.loop_widget is not None:
        draw_mind_read_loop(frame, scene.loop_widget, active_slot)
    if scene.curve_widget is not None:
        draw_closeness_curve(frame, scene.curve_widget, active_slot, slot_elapsed)
    if scene.matrix_widget is not None:
        draw_direct_matrix(frame, scene.matrix_widget, active_slot)

    for c in scene.cards:
        is_rev = active_slot >= c.focus_slot
        is_act = active_slot == c.focus_slot
        dy = int((1.0 - ease_out_cubic(min(1.0, slot_elapsed / 0.35))) * 14) if is_act else 0
        draw_rounded_box(
            frame, c.x, c.y + dy, c.w, c.h, radius=22,
            fill_rgb=(255, 254, 253) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=c.accent_rgb if is_act else BORDER_PEACH,
            border_w=4 if is_act else 2,
            shadow_alpha=0.13 if is_act else 0.05,
            glow_rgb=c.accent_rgb if is_act else None,
            glow_strength=0.66 if is_act else 0.0,
        )
        content = _prepare_card_content(c)
        c_alpha = alpha_scene * (1.0 if is_act else (0.78 if is_rev else 0.34))
        blend_bgra(frame, content, c.x, c.y + dy, alpha_mul=c_alpha)
