"""
Personal YouTube Season 3 — Topic 30 (Season 3 Finale — Bubu & Dudu Edition):
Golden Sunset Cream & Berry-Rose Finale Studio Engine (1920x1080 @ 30fps)
WITH LIVE ANIMATED BACKGROUND:
  - Warm golden sunset glow radiating from upper-right horizon
  - Drifting golden-cream & berry-rose bokeh orbs
  - Floating soft hearts & rising 4-point celebration sparkles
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

# Golden Sunset Cream & Berry-Rose Finale Palette (RGB)
SUNSET_TOP = (254, 245, 232)       # #FEF5E8 warm golden cream
BERRY_BOT = (242, 224, 228)        # #F2E0E4 soft berry-rose mist
CARD_ACTIVE = (255, 253, 249)      # #FFFDF9 crisp finale ivory
CARD_IDLE = (244, 236, 234)        # #F4ECEA soft warm cream
BORDER_FINALE = (218, 196, 196)    # #DAC4C4 subtle rose-gold border
INK_DARK = (46, 30, 38)            # #2E1E26 deep berry-espresso ink
INK_MUTED = (116, 92, 100)         # #745C64 muted warm mauve

SUNSET_GOLD = (212, 146, 48)       # #D49230 golden sunset accent
BERRY_ROSE = (186, 82, 108)        # #BA526C romantic berry-rose
SAGE_PEACE = (64, 134, 102)        # #408666 calm growth sage
PLUM_INK = (108, 78, 122)          # #6C4E7A warm editorial plum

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
        f"bubu30|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
    ).hexdigest()[:16]
    return TEXT_CACHE_DIR / f"km_{key}.png"


def render_khmer_png(
    text: str,
    font_size: int = 32,
    max_width: int = 900,
    hex_color: str = "2E1E26",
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
            raise FileNotFoundError(f"Missing pre-rendered Khmer PNG: {out_path}")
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
    hex_color: str = "2E1E26",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
) -> np.ndarray:
    k = f"{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}"
    if k not in _KHMER_BGRA_CACHE:
        _KHMER_BGRA_CACHE[k] = pil_to_bgra(render_khmer_png(text, font_size, max_width, hex_color, align, shadow, font_name))
    return _KHMER_BGRA_CACHE[k]


def blend_bgra(dst: np.ndarray, src: np.ndarray, x: int, y: int, alpha_mul: float = 1.0) -> None:
    if alpha_mul <= 0.004:
        return
    h, w = src.shape[:2]
    dh, dw = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dw, x + w), min(dh, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    sx0, sy0 = x0 - x, y0 - y
    sx1, sy1 = sx0 + (x1 - x0), sy0 + (y1 - y0)
    patch = src[sy0:sy1, sx0:sx1]
    a = (patch[:, :, 3:4].astype(np.float32) / 255.0) * float(alpha_mul)
    roi = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = np.clip(roi * (1.0 - a) + patch[:, :, :3].astype(np.float32) * a, 0, 255).astype(np.uint8)


def _rounded_mask(w: int, h: int, r: int) -> np.ndarray:
    r = max(1, min(r, w // 2, h // 2))
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return np.array(im, dtype=np.float32) / 255.0


def draw_rounded_box(
    canvas: np.ndarray,
    x: int, y: int, w: int, h: int,
    radius: int = 22,
    fill_rgb: Tuple[int, int, int] = CARD_ACTIVE,
    border_rgb: Tuple[int, int, int] = BORDER_FINALE,
    border_w: int = 2,
    shadow_alpha: float = 0.08,
    glow_rgb: Optional[Tuple[int, int, int]] = None,
    glow_strength: float = 0.0,
) -> None:
    if shadow_alpha > 0.0:
        sy = y + 9
        sx = x + 3
        m = _rounded_mask(w, h, radius)
        y0, y1 = max(0, sy), min(H, sy + h)
        x0, x1 = max(0, sx), min(W, sx + w)
        if x0 < x1 and y0 < y1:
            sub = m[y0 - sy : y1 - sy, x0 - sx : x1 - sx, None] * shadow_alpha
            roi = canvas[y0:y1, x0:x1].astype(np.float32)
            canvas[y0:y1, x0:x1] = np.clip(roi * (1.0 - sub) + np.array([76, 52, 62], dtype=np.float32) * sub, 0, 255).astype(np.uint8)

    if glow_rgb is not None and glow_strength > 0.01:
        pad = 12
        gx, gy = x - pad, y - pad
        gw, gh = w + pad * 2, h + pad * 2
        gm = _rounded_mask(gw, gh, radius + pad)
        y0, y1 = max(0, gy), min(H, gy + gh)
        x0, x1 = max(0, gx), min(W, gx + gw)
        if x0 < x1 and y0 < y1:
            sub = gm[y0 - gy : y1 - gy, x0 - gx : x1 - gx, None] * (0.13 * glow_strength)
            roi = canvas[y0:y1, x0:x1].astype(np.float32)
            col = np.array(rgb_to_bgr(glow_rgb), dtype=np.float32)
            canvas[y0:y1, x0:x1] = np.clip(roi * (1.0 - sub) + col * sub, 0, 255).astype(np.uint8)

    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=(*fill_rgb, 255))
    if border_w > 0:
        d.rounded_rectangle(
            [border_w // 2, border_w // 2, w - 1 - border_w // 2, h - 1 - border_w // 2],
            radius=radius, outline=(*border_rgb, 255), width=border_w,
        )
    blend_bgra(canvas, pil_to_bgra(im), x, y)


def _find_scene_image(filename: str) -> Path:
    candidates = [
        TOPIC_DIR / "scene_assets" / filename,
        ROOT_DIR / "personal/reels/season_3/topic30/topic30_scenes" / filename,
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"Missing Bubu & Dudu scene art: {filename}")


def load_cover_image(filename: str, target_w: int, target_h: int) -> np.ndarray:
    k = f"{filename}|{target_w}x{target_h}"
    if k in _IMG_CACHE:
        return _IMG_CACHE[k]
    path = _find_scene_image(filename)
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError(f"Failed to read image: {path}")
    sh, sw = img.shape[:2]
    scale = max(target_w / float(sw), target_h / float(sh))
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1.0 else cv2.INTER_CUBIC)
    x0 = (nw - target_w) // 2
    y0 = (nh - target_h) // 2
    crop = resized[y0 : y0 + target_h, x0 : x0 + target_w].copy()
    _IMG_CACHE[k] = crop
    return crop


def draw_polaroid_image(
    canvas: np.ndarray,
    filename: str,
    x: int, y: int, w: int, h: int,
    border_rgb: Tuple[int, int, int] = BERRY_ROSE,
    caption_km: str = "",
) -> None:
    draw_rounded_box(
        canvas, x, y, w, h, radius=26,
        fill_rgb=(255, 253, 249), border_rgb=border_rgb, border_w=4,
        shadow_alpha=0.14, glow_rgb=border_rgb, glow_strength=0.32,
    )
    pad = 14
    cap_h = 60 if caption_km else 14
    iw, ih = w - pad * 2, h - pad - cap_h
    art = load_cover_image(filename, iw, ih)
    mask = _rounded_mask(iw, ih, 18)[:, :, None]
    y0, y1 = max(0, y + pad), min(H, y + pad + ih)
    x0, x1 = max(0, x + pad), min(W, x + pad + iw)
    if x0 < x1 and y0 < y1:
        sub_m = mask[y0 - (y + pad) : y1 - (y + pad), x0 - (x + pad) : x1 - (x + pad)]
        sub_a = art[y0 - (y + pad) : y1 - (y + pad), x0 - (x + pad) : x1 - (x + pad)].astype(np.float32)
        roi = canvas[y0:y1, x0:x1].astype(np.float32)
        canvas[y0:y1, x0:x1] = np.clip(roi * (1.0 - sub_m) + sub_a * sub_m, 0, 255).astype(np.uint8)
    if caption_km:
        cap = render_khmer_bgra(caption_km, font_size=21, max_width=w - 28, hex_color="2E1E26", align="center")
        blend_bgra(canvas, cap, x + (w - cap.shape[1]) // 2, y + h - cap_h + (cap_h - cap.shape[0]) // 2)


def _draw_soft_heart(frame: np.ndarray, cx: int, cy: int, size: float, color_bgr: Tuple[int, int, int], alpha: float) -> None:
    if alpha <= 0.01 or size < 4:
        return
    r = max(2, int(round(size * 0.42)))
    pts = np.array([
        [cx - int(size * 0.72), cy + int(size * 0.12)],
        [cx, cy + int(size * 0.88)],
        [cx + int(size * 0.72), cy + int(size * 0.12)],
    ], dtype=np.int32)
    ov = frame.copy()
    cv2.circle(ov, (cx - int(size * 0.36), cy - int(size * 0.12)), r, color_bgr, -1, cv2.LINE_AA)
    cv2.circle(ov, (cx + int(size * 0.36), cy - int(size * 0.12)), r, color_bgr, -1, cv2.LINE_AA)
    cv2.fillConvexPoly(ov, pts, color_bgr, cv2.LINE_AA)
    cv2.addWeighted(ov, alpha, frame, 1.0 - alpha, 0, frame)


class AnimatedSunsetBackdrop:
    """Live animated Golden Sunset Cream & Berry-Rose Finale backdrop."""

    def __init__(self) -> None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        t_y = (yy / H)[..., None]
        grad_rgb = np.array(SUNSET_TOP, dtype=np.float32) * (1.0 - t_y) + np.array(BERRY_BOT, dtype=np.float32) * t_y
        self.base_bgr = cv2.cvtColor(np.clip(grad_rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

        self.dot_layer = np.zeros((H, W, 3), dtype=np.uint8)
        for dy in range(48, H, 56):
            for dx in range(48, W, 56):
                cv2.circle(self.dot_layer, (dx, dy), 2, (206, 188, 190), -1, cv2.LINE_AA)
        self.dot_mask = (self.dot_layer.sum(axis=2) > 0).astype(np.float32)[..., None] * 0.25

        rng = np.random.default_rng(3030)
        self.orbs = []
        for i in range(10):
            col = [SUNSET_GOLD, BERRY_ROSE, SAGE_PEACE, PLUM_INK][i % 4]
            self.orbs.append({
                "x0": float(rng.uniform(80, W - 80)),
                "y0": float(rng.uniform(80, H - 80)),
                "r": float(rng.uniform(34, 88)),
                "vx": float(rng.uniform(-9, 9)),
                "vy": float(rng.uniform(-12, -5)),
                "phase": float(rng.uniform(0, 6.28)),
                "bgr": rgb_to_bgr(col),
                "alpha": float(rng.uniform(0.05, 0.10)),
            })

        self.hearts = []
        for i in range(6):
            self.hearts.append({
                "x0": float(rng.uniform(110, W - 110)),
                "y0": float(rng.uniform(120, H - 60)),
                "size": float(rng.uniform(10, 17)),
                "vy": float(rng.uniform(14, 24)),
                "phase": float(rng.uniform(0, 6.28)),
                "bgr": rgb_to_bgr(BERRY_ROSE if i % 2 == 0 else SUNSET_GOLD),
            })

        self.sparkles = []
        for i in range(16):
            self.sparkles.append({
                "x": float(rng.uniform(90, W - 90)),
                "y": float(rng.uniform(70, H - 70)),
                "size": float(rng.uniform(6, 12)),
                "speed": float(rng.uniform(0.9, 1.9)),
                "phase": float(rng.uniform(0, 6.28)),
                "bgr": rgb_to_bgr(SUNSET_GOLD if i % 2 == 0 else BERRY_ROSE),
            })

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()

        # Breathing sunset halo in upper-right corner
        pulse = 1.0 + 0.08 * math.sin(t * 0.72)
        glow_ov = frame.copy()
        cv2.circle(glow_ov, (W - 140, 120), int(275 * pulse), rgb_to_bgr(SUNSET_GOLD), -1, cv2.LINE_AA)
        cv2.circle(glow_ov, (150, H - 100), int(220 * (2.0 - pulse)), rgb_to_bgr(BERRY_ROSE), -1, cv2.LINE_AA)
        cv2.addWeighted(glow_ov, 0.095, frame, 0.905, 0, frame)

        # Gentle drifting dot-grid
        dx_shift = int(math.sin(t * 0.30) * 10)
        dy_shift = int(math.cos(t * 0.24) * 8)
        m_dot = np.roll(np.roll(self.dot_mask, dy_shift, axis=0), dx_shift, axis=1)
        f32 = frame.astype(np.float32)
        frame = np.clip(f32 * (1.0 - m_dot) + np.array([196, 174, 176], dtype=np.float32) * m_dot, 0, 255).astype(np.uint8)

        # Drifting bokeh orbs
        orb_ov = frame.copy()
        for o in self.orbs:
            px = int((o["x0"] + o["vx"] * t + math.sin(t * 0.5 + o["phase"]) * 24) % (W + 180)) - 90
            py = int((o["y0"] + o["vy"] * t) % (H + 180)) - 90
            cv2.circle(orb_ov, (px, py), int(o["r"]), o["bgr"], -1, cv2.LINE_AA)
        cv2.addWeighted(orb_ov, 0.075, frame, 0.925, 0, frame)

        # Floating soft celebration hearts
        for h in self.hearts:
            hx = int(h["x0"] + math.sin(t * 0.8 + h["phase"]) * 18)
            hy = int((h["y0"] - h["vy"] * t) % (H + 60)) - 30
            a = 0.09 + 0.05 * math.sin(t * 1.1 + h["phase"])
            _draw_soft_heart(frame, hx, hy, h["size"], h["bgr"], a)

        # Twinkling 4-point celebration sparkles
        for sp in self.sparkles:
            tw = 0.5 + 0.5 * math.sin(t * sp["speed"] + sp["phase"])
            if tw < 0.25:
                continue
            r = int(round(sp["size"] * tw))
            cx, cy = int(sp["x"]), int(sp["y"] + math.sin(t * 0.6 + sp["phase"]) * 6)
            cv2.line(frame, (cx - r, cy), (cx + r, cy), sp["bgr"], 2, cv2.LINE_AA)
            cv2.line(frame, (cx, cy - r), (cx, cy + r), sp["bgr"], 2, cv2.LINE_AA)

        # Subtle vertical editorial spine left of header
        cv2.line(frame, (SAFE_X0 - 42, SAFE_Y0 + 36), (SAFE_X0 - 42, SAFE_Y0 + 116), rgb_to_bgr(accent_rgb), 7, cv2.LINE_AA)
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
    border_rgb: Tuple[int, int, int] = BERRY_ROSE
    caption_km: str = ""


@dataclass
class StormToCalmBalanceWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class TogetherGrowthTimelineWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class Season3RecapMatrixWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class FinaleScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = BERRY_ROSE
    cards: List[EditorialCard] = field(default_factory=list)
    polaroid: Optional[PolaroidPanel] = None
    balance_widget: Optional[StormToCalmBalanceWidget] = None
    timeline_widget: Optional[TogetherGrowthTimelineWidget] = None
    recap_widget: Optional[Season3RecapMatrixWidget] = None
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: FinaleScene) -> np.ndarray:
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
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1580, hex_color="2E1E26", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1580, hex_color="745C64", align="left")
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
    else:
        row_h = 8

    if card.metric:
        mf = load_font(22, bold=True)
        mw = int(d.textlength(card.metric, font=mf))
        d.text((card.w - pad - mw, y_cur + 2), card.metric, fill=(*card.accent_rgb, 255), font=mf)
    y_cur += row_h + 6

    if card.title_km:
        t_im = render_khmer_png(card.title_km, font_size=26, max_width=card.w - pad * 2, hex_color="2E1E26", align="left")
        if y_cur + t_im.height <= card.h - bottom_reserve:
            im.alpha_composite(t_im, (pad, y_cur))
            y_cur += t_im.height + 10

    if card.body_km:
        b_im = render_khmer_png(card.body_km, font_size=20, max_width=card.w - pad * 2, hex_color="5C464E", align="left")
        if y_cur + b_im.height <= card.h - bottom_reserve:
            im.alpha_composite(b_im, (pad, y_cur))
            y_cur += b_im.height + 8

    for bl in card.bullets_km:
        bi = render_khmer_png(bl, font_size=19, max_width=card.w - pad * 2, hex_color="5C464E", align="left")
        if y_cur + bi.height <= card.h - bottom_reserve:
            im.alpha_composite(bi, (pad, y_cur))
            y_cur += bi.height + 6

    if card.bar_ratio is not None:
        bx0, bx1 = pad, card.w - pad
        by0 = card.h - 24
        d.rounded_rectangle([bx0, by0, bx1, by0 + 10], radius=5, fill=(224, 206, 206, 255))
        bw = max(14, int((bx1 - bx0) * max(0.0, min(1.0, card.bar_ratio))))
        d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + 10], radius=5, fill=(*card.accent_rgb, 255))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_storm_balance(canvas: np.ndarray, w: StormToCalmBalanceWidget, active_slot: int) -> None:
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=26, fill_rgb=(255, 253, 249), border_rgb=BORDER_FINALE, border_w=3, shadow_alpha=0.10)
    hdr = render_khmer_bgra("ពីព្យុះភ្លៀង → ក្តីសុខស្ងប់", font_size=22, max_width=w.w - 40, hex_color="2E1E26", align="center")
    blend_bgra(canvas, hdr, w.x + (w.w - hdr.shape[1]) // 2, w.y + 22)

    rows = [
        ("ថ្ងៃលំបាក & ងរគ្នាតូចតាច", "PATIENCE", BERRY_ROSE, 0.72, 0),
        ("បើកឆ័ត្រឱ្យគ្នាពេលមានព្យុះ", "UMBRELLA", PLUM_INK, 0.85, 1),
        ("ទម្លាប់ល្អរាល់ថ្ងៃ & មិនលែងដៃ", "PEACE", SAGE_PEACE, 0.96, 2),
    ]
    ry = w.y + 92
    for label_km, badge, col, ratio, slot in rows:
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, w.x + 28, ry, w.w - 56, 126, radius=20,
            fill_rgb=(255, 253, 249) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=col if is_rev else BORDER_FINALE, border_w=4 if is_act else 2,
            shadow_alpha=0.09 if is_act else 0.04, glow_rgb=col if is_act else None, glow_strength=0.55 if is_act else 0.0,
        )
        lb = render_khmer_bgra(label_km, font_size=20, max_width=w.w - 230, hex_color="2E1E26" if is_rev else "8E767E", align="left")
        blend_bgra(canvas, lb, w.x + 50, ry + 22)

        bf_im = Image.new("RGBA", (150, 34), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bf_im)
        bf = load_font(17, bold=True)
        tw = int(bd.textlength(badge, font=bf))
        bd.text((146 - tw, 6), badge, fill=(*(col if is_rev else (142, 118, 126)), 255), font=bf)
        blend_bgra(canvas, pil_to_bgra(bf_im), w.x + w.w - 196, ry + 20)

        bx0, bx1, by0 = w.x + 50, w.x + w.w - 50, ry + 78
        cv2.rectangle(canvas, (bx0, by0), (bx1, by0 + 22), rgb_to_bgr((232, 218, 218)), -1)
        bw = max(14, int((bx1 - bx0) * ratio))
        cv2.rectangle(canvas, (bx0, by0), (bx0 + bw, by0 + 22), rgb_to_bgr(col if is_rev else BORDER_FINALE), -1)
        ry += 150

    draw_rounded_box(canvas, w.x + 28, w.y + w.h - 90, w.w - 56, 62, radius=16, fill_rgb=(252, 240, 224), border_rgb=SUNSET_GOLD, border_w=2, shadow_alpha=0.05)
    ft = render_khmer_bgra("បើកឆ័ត្រឱ្យគ្នា មានតម្លៃធំជាងការឈ្នះសម្តី!", font_size=19, max_width=w.w - 90, hex_color="8C5814", align="center")
    blend_bgra(canvas, ft, w.x + (w.w - ft.shape[1]) // 2, w.y + w.h - 90 + (62 - ft.shape[0]) // 2)


def draw_together_timeline(canvas: np.ndarray, cw: TogetherGrowthTimelineWidget, active_slot: int, slot_elapsed: float) -> None:
    draw_rounded_box(canvas, cw.x, cw.y, cw.w, cw.h, radius=26, fill_rgb=(255, 253, 249), border_rgb=BORDER_FINALE, border_w=3, shadow_alpha=0.10)
    hdr = render_khmer_bgra("ដំណើររីកចម្រើនជាមួយគ្នា៖ Y1 → Y5", font_size=22, max_width=cw.w - 40, hex_color="2E1E26", align="center")
    blend_bgra(canvas, hdr, cw.x + (cw.w - hdr.shape[1]) // 2, cw.y + 20)

    draw_rounded_box(canvas, cw.x + 68, cw.y + 72, 246, 40, radius=20, fill_rgb=(252, 236, 238), border_rgb=BERRY_ROSE, border_w=2, shadow_alpha=0.0)
    l1 = render_khmer_bgra("ចាប់ផ្តើមពីតូច • មិនលែងដៃ", font_size=15, max_width=230, hex_color="BA526C", align="center")
    blend_bgra(canvas, l1, cw.x + 68 + (246 - l1.shape[1]) // 2, cw.y + 72 + (40 - l1.shape[0]) // 2)

    draw_rounded_box(canvas, cw.x + 332, cw.y + 72, 290, 40, radius=20, fill_rgb=(232, 244, 236), border_rgb=SAGE_PEACE, border_w=2, shadow_alpha=0.0)
    l2 = render_khmer_bgra("រីកចម្រើន & ស្ងប់សុខជាមួយគ្នា!", font_size=15, max_width=270, hex_color="2E6C4E", align="center")
    blend_bgra(canvas, l2, cw.x + 332 + (290 - l2.shape[1]) // 2, cw.y + 72 + (40 - l2.shape[0]) // 2)

    gx0, gx1 = cw.x + 70, cw.x + cw.w - 46
    gy0, gy1 = cw.y + 132, cw.y + cw.h - 86
    for i in range(5):
        gy = gy0 + int((gy1 - gy0) * (i / 4.0))
        cv2.line(canvas, (gx0, gy), (gx1, gy), rgb_to_bgr((234, 220, 220)), 2, cv2.LINE_AA)
    cv2.line(canvas, (gx0, gy0), (gx0, gy1), rgb_to_bgr(INK_DARK), 4, cv2.LINE_AA)
    cv2.line(canvas, (gx0, gy1), (gx1, gy1), rgb_to_bgr(INK_DARK), 4, cv2.LINE_AA)

    xs = np.linspace(gx0, gx1, 44)
    u = np.linspace(0.0, 1.0, 44)
    # Warm rising shared-growth curve
    growth_ys = gy1 - (gy1 - gy0) * (0.14 + 0.78 * (u ** 1.38))
    # Gentle steady baseline
    base_ys = gy1 - (gy1 - gy0) * (0.14 + 0.24 * u)

    rev_g = min(1.0, ease_out_cubic(slot_elapsed / 0.90) if active_slot >= 1 else 0.45)
    n_g = max(2, int(len(xs) * rev_g))
    pts_b = np.stack([xs[:n_g], base_ys[:n_g]], axis=1).astype(np.int32)
    pts_g = np.stack([xs[:n_g], growth_ys[:n_g]], axis=1).astype(np.int32)
    cv2.polylines(canvas, [pts_b], False, rgb_to_bgr(BERRY_ROSE), 6, cv2.LINE_AA)
    cv2.polylines(canvas, [pts_g], False, rgb_to_bgr(SAGE_PEACE), 8, cv2.LINE_AA)
    cv2.circle(canvas, tuple(pts_g[-1]), 11, rgb_to_bgr(SUNSET_GOLD), -1, cv2.LINE_AA)

    labels = [("Y1", 0.06), ("Y2", 0.34), ("Y3", 0.64), ("Y5", 0.92)]
    lbl_im = Image.new("RGBA", (cw.w, 42), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lbl_im)
    lf = load_font(18, bold=True)
    for txt, frac in labels:
        lx = int(gx0 + (gx1 - gx0) * frac) - cw.x
        ld.text((lx - 10, 6), txt, fill=(*INK_DARK, 255), font=lf)
        cv2.line(canvas, (int(gx0 + (gx1 - gx0) * frac), gy1 - 5), (int(gx0 + (gx1 - gx0) * frac), gy1 + 5), rgb_to_bgr(INK_DARK), 3, cv2.LINE_AA)
    blend_bgra(canvas, pil_to_bgra(lbl_im), cw.x, gy1 + 8)


def draw_recap_matrix(canvas: np.ndarray, m: Season3RecapMatrixWidget, active_slot: int) -> None:
    draw_rounded_box(canvas, m.x, m.y, m.w, m.h, radius=26, fill_rgb=(255, 253, 249), border_rgb=BORDER_FINALE, border_w=3, shadow_alpha=0.10)
    rows = [
        ("Finance • ហិរញ្ញវត្ថុ", "សន្សំ • ៣ កញ្ចប់ • ទ្រព្យ", SAGE_PEACE, "PILLAR 1", 0),
        ("Career • ការងារ", "រៀនលឿន • លើស ១០%", SUNSET_GOLD, "PILLAR 2", 1),
        ("Couple • ស្នេហា", "និយាយត្រង់ • ស្តាប់យល់", BERRY_ROSE, "PILLAR 3", 2),
        ("Mindset • ចិត្តស្ងប់", "៣០ នាទីព្រឹក • ឈប់គិតច្រើន", PLUM_INK, "PILLAR 4", 2),
    ]
    ry = m.y + 30
    for left_km, right_km, col, badge, slot in rows:
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, m.x + 26, ry, m.w - 52, 122, radius=18,
            fill_rgb=(255, 253, 249) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=col if is_rev else BORDER_FINALE, border_w=4 if is_act else 2,
            shadow_alpha=0.09 if is_act else 0.04, glow_rgb=col if is_act else None, glow_strength=0.50 if is_act else 0.0,
        )
        lim = render_khmer_bgra(left_km, font_size=18, max_width=220, hex_color="2E1E26" if is_rev else "8E767E", align="left")
        rim = render_khmer_bgra(right_km, font_size=18, max_width=240, hex_color="5C464E" if is_rev else "8E767E", align="left")
        blend_bgra(canvas, lim, m.x + 44, ry + (122 - lim.shape[0]) // 2)

        ax0, ax1, ay = m.x + 262, m.x + 298, ry + 61
        cv2.line(canvas, (ax0, ay), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_FINALE), 4, cv2.LINE_AA)
        cv2.line(canvas, (ax1 - 9, ay - 7), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_FINALE), 4, cv2.LINE_AA)
        cv2.line(canvas, (ax1 - 9, ay + 7), (ax1, ay), rgb_to_bgr(col if is_rev else BORDER_FINALE), 4, cv2.LINE_AA)

        blend_bgra(canvas, rim, m.x + 310, ry + (122 - rim.shape[0]) // 2)

        pw, ph = 132, 50
        px, py = m.x + m.w - pw - 40, ry + (122 - ph) // 2
        draw_rounded_box(canvas, px, py, pw, ph, radius=13, fill_rgb=col if is_rev else BORDER_FINALE, border_w=0, shadow_alpha=0.06)
        bim = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bim)
        bf = load_font(14, bold=True)
        tw = int(bd.textlength(badge, font=bf))
        bd.text(((pw - tw) // 2, 17), badge, fill=(255, 253, 249, 255), font=bf)
        blend_bgra(canvas, pil_to_bgra(bim), px, py)
        ry += 142


def draw_finale_scene(
    frame: np.ndarray,
    scene: FinaleScene,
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
        float_y = int(math.sin(global_t * 1.4) * 5.0)
        draw_polaroid_image(frame, p.filename, p.x, p.y + float_y, p.w, p.h, p.border_rgb, p.caption_km)

    if scene.balance_widget is not None:
        draw_storm_balance(frame, scene.balance_widget, active_slot)
    if scene.timeline_widget is not None:
        draw_together_timeline(frame, scene.timeline_widget, active_slot, slot_elapsed)
    if scene.recap_widget is not None:
        draw_recap_matrix(frame, scene.recap_widget, active_slot)

    for c in scene.cards:
        is_rev = active_slot >= c.focus_slot
        is_act = active_slot == c.focus_slot
        dy = int((1.0 - ease_out_cubic(min(1.0, slot_elapsed / 0.35))) * 14) if is_act else 0
        draw_rounded_box(
            frame, c.x, c.y + dy, c.w, c.h, radius=22,
            fill_rgb=(255, 253, 249) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=c.accent_rgb if is_act else BORDER_FINALE,
            border_w=4 if is_act else 2,
            shadow_alpha=0.13 if is_act else 0.05,
            glow_rgb=c.accent_rgb if is_act else None,
            glow_strength=0.66 if is_act else 0.0,
        )
        content = _prepare_card_content(c)
        c_alpha = alpha_scene * (1.0 if is_act else (0.78 if is_rev else 0.34))
        blend_bgra(frame, content, c.x, c.y + dy, alpha_mul=c_alpha)
