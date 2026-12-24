"""
Personal YouTube Season 4 — Topic #31 (Doomsday Mindset):
Obsidian-Emerald War-Room Evidence Board Studio Engine (`vox-style-crime-video-engine`)
1920x1080 @ 30fps | Live Animated Background:
  - Deep obsidian-emerald vignette & tactical dot-grid
  - Subtle pinned red/emerald evidence strings gently breathing
  - Breathing emerald desk-lamp glow & drifting ambient dust motes
  - Native macOS CoreText Khmer typography (`Battambang-Bold`)
"""

from __future__ import annotations

import hashlib
import math
import shutil
import subprocess
import sys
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
ROOT_DIR = TOPIC_DIR.parents[3]
OUT_DIR = TOPIC_DIR / "output"
TEXT_CACHE_DIR = OUT_DIR / "yt_text_cache"
SCENES_DIR = TOPIC_DIR / "topic31_scenes"
KHMER_FLEX_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
from watermark import apply_watermark, prepare_watermark

# Obsidian-Emerald War-Room Palette (RGB)
OBS_TOP = (15, 24, 21)         # #0F1815 deep obsidian-emerald
OBS_BOT = (9, 15, 14)          # #090F0E dark tactical slate
CARD_ACTIVE = (22, 34, 30)     # #16221E active evidence card
CARD_IDLE = (16, 25, 22)       # #101916 subdued dark card
BORDER_DIM = (48, 72, 64)      # #304840 subtle emerald-slate border

INK_LIGHT = (240, 246, 242)    # #F0F6F2 crisp off-white
INK_MUTED = (158, 176, 168)    # #9EB0A8 muted tactical grey

EMERALD = (46, 204, 140)       # #2ECC8C shield emerald
CRIMSON = (224, 82, 82)        # #E05252 danger red
AMBER = (242, 184, 70)         # #F2B846 warning gold
COBALT = (88, 158, 232)        # #589EE8 architect blue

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
    shadow: int, font_name: str,
) -> Path:
    key = hashlib.sha1(
        f"s4yt31|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}".encode("utf-8")
    ).hexdigest()[:16]
    return TEXT_CACHE_DIR / f"km_{key}.png"


def render_khmer_png(
    text: str,
    font_size: int = 32,
    max_width: int = 900,
    hex_color: str = "F0F6F2",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    out_path = _text_cache_path(text, font_size, max_width, hex_color, align, shadow, font_name)
    if not out_path.exists():
        subprocess.check_call(
            [
                str(KHMER_FLEX_BIN), text, str(int(font_size)), str(int(max_width)),
                hex_color, str(out_path), align, str(int(shadow)), font_name, "0.0", "000000",
            ],
            stdout=subprocess.DEVNULL,
        )
    im = Image.open(out_path).convert("RGBA")
    bbox = im.getbbox()
    if bbox is not None:
        pad = 3
        im = im.crop((
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(im.width, bbox[2] + pad),
            min(im.height, bbox[3] + pad),
        ))
    return im


def render_khmer_bgra(
    text: str,
    font_size: int = 32,
    max_width: int = 900,
    hex_color: str = "F0F6F2",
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
    patch = src[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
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
    radius: int = 20,
    fill_rgb: Tuple[int, int, int] = CARD_ACTIVE,
    border_rgb: Tuple[int, int, int] = BORDER_DIM,
    border_w: int = 2,
    shadow_alpha: float = 0.28,
    glow_rgb: Optional[Tuple[int, int, int]] = None,
    glow_strength: float = 0.0,
) -> None:
    if shadow_alpha > 0.0:
        sy, sx = y + 8, x + 4
        m = _rounded_mask(w, h, radius)
        y0, y1 = max(0, sy), min(H, sy + h)
        x0, x1 = max(0, sx), min(W, sx + w)
        if x0 < x1 and y0 < y1:
            sub = m[y0 - sy : y1 - sy, x0 - sx : x1 - sx, None] * shadow_alpha
            roi = canvas[y0:y1, x0:x1].astype(np.float32)
            canvas[y0:y1, x0:x1] = np.clip(roi * (1.0 - sub), 0, 255).astype(np.uint8)

    if glow_rgb is not None and glow_strength > 0.01:
        pad = 12
        gx, gy, gw, gh = x - pad, y - pad, w + pad * 2, h + pad * 2
        gm = _rounded_mask(gw, gh, radius + pad)
        y0, y1 = max(0, gy), min(H, gy + gh)
        x0, x1 = max(0, gx), min(W, gx + gw)
        if x0 < x1 and y0 < y1:
            sub = gm[y0 - gy : y1 - gy, x0 - gx : x1 - gx, None] * (0.16 * glow_strength)
            roi = canvas[y0:y1, x0:x1].astype(np.float32)
            col = np.array(rgb_to_bgr(glow_rgb), dtype=np.float32)
            canvas[y0:y1, x0:x1] = np.clip(roi * (1.0 - sub) + col * sub, 0, 255).astype(np.uint8)

    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=(*fill_rgb, 245))
    if border_w > 0:
        d.rounded_rectangle(
            [border_w // 2, border_w // 2, w - 1 - border_w // 2, h - 1 - border_w // 2],
            radius=radius, outline=(*border_rgb, 255), width=border_w,
        )
    blend_bgra(canvas, pil_to_bgra(im), x, y)


def load_cover_image(filename: str, target_w: int, target_h: int) -> np.ndarray:
    k = f"{filename}|{target_w}x{target_h}"
    if k in _IMG_CACHE:
        return _IMG_CACHE[k]
    path = SCENES_DIR / filename
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Missing scene art: {path}")
    sh, sw = img.shape[:2]
    scale = max(target_w / float(sw), target_h / float(sh))
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1.0 else cv2.INTER_CUBIC)
    x0 = (nw - target_w) // 2
    y0 = (nh - target_h) // 2
    crop = resized[y0 : y0 + target_h, x0 : x0 + target_w].copy()
    _IMG_CACHE[k] = crop
    return crop


def draw_evidence_frame(
    canvas: np.ndarray,
    filename: str,
    x: int, y: int, w: int, h: int,
    border_rgb: Tuple[int, int, int] = EMERALD,
    caption_km: str = "",
) -> None:
    """Evidence-board pinned frame with subtle crimson/emerald push-pin."""
    draw_rounded_box(
        canvas, x, y, w, h, radius=22,
        fill_rgb=(18, 28, 24), border_rgb=border_rgb, border_w=4,
        shadow_alpha=0.35, glow_rgb=border_rgb, glow_strength=0.45,
    )
    pad = 12
    cap_h = 56 if caption_km else 12
    iw, ih = w - pad * 2, h - pad - cap_h
    art = load_cover_image(filename, iw, ih)
    mask = _rounded_mask(iw, ih, 14)[:, :, None]
    y0, y1 = max(0, y + pad), min(H, y + pad + ih)
    x0, x1 = max(0, x + pad), min(W, x + pad + iw)
    if x0 < x1 and y0 < y1:
        sub_m = mask[y0 - (y + pad) : y1 - (y + pad), x0 - (x + pad) : x1 - (x + pad)]
        sub_a = art[y0 - (y + pad) : y1 - (y + pad), x0 - (x + pad) : x1 - (x + pad)].astype(np.float32)
        roi = canvas[y0:y1, x0:x1].astype(np.float32)
        canvas[y0:y1, x0:x1] = np.clip(roi * (1.0 - sub_m) + sub_a * sub_m, 0, 255).astype(np.uint8)

    # Top push-pin accent
    cv2.circle(canvas, (x + w // 2, y + 2), 11, rgb_to_bgr(CRIMSON), -1, cv2.LINE_AA)
    cv2.circle(canvas, (x + w // 2, y + 2), 11, (255, 255, 255), 2, cv2.LINE_AA)

    if caption_km:
        cap = render_khmer_bgra(caption_km, font_size=20, max_width=w - 24, hex_color="F0F6F2", align="center")
        blend_bgra(canvas, cap, x + (w - cap.shape[1]) // 2, y + h - cap_h + (cap_h - cap.shape[0]) // 2)


class AnimatedWarRoomBackdrop:
    """Live animated Obsidian-Emerald Evidence Board (`vox-style-crime-video-engine`)."""

    def __init__(self) -> None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        t_y = (yy / H)[..., None]
        grad_rgb = np.array(OBS_TOP, dtype=np.float32) * (1.0 - t_y) + np.array(OBS_BOT, dtype=np.float32) * t_y
        self.base_bgr = cv2.cvtColor(np.clip(grad_rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

        self.dot_layer = np.zeros((H, W, 3), dtype=np.uint8)
        for dy in range(48, H, 64):
            for dx in range(48, W, 64):
                cv2.circle(self.dot_layer, (dx, dy), 2, (74, 118, 102), -1, cv2.LINE_AA)
        self.dot_mask = (self.dot_layer.sum(axis=2) > 0).astype(np.float32)[..., None] * 0.24

        rng = np.random.default_rng(4031)
        self.motes = [
            {
                "x0": float(rng.uniform(40, W - 40)),
                "y0": float(rng.uniform(40, H - 40)),
                "vx": float(rng.uniform(-6, 6)),
                "vy": float(rng.uniform(-10, -4)),
                "r": int(rng.integers(2, 5)),
                "col": rgb_to_bgr(EMERALD if i % 3 != 0 else AMBER),
                "phase": float(rng.uniform(0, 6.28)),
            }
            for i in range(22)
        ]

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        frame = self.base_bgr.copy()

        # Subtle breathing desk-lamp glow upper-right
        pulse = 1.0 + 0.08 * math.sin(t * 0.7)
        glow_ov = frame.copy()
        cv2.circle(glow_ov, (W - 180, 140), int(340 * pulse), rgb_to_bgr(accent_rgb), -1, cv2.LINE_AA)
        cv2.addWeighted(glow_ov, 0.075, frame, 0.925, 0, frame)

        # Evidence-board grid
        f32 = frame.astype(np.float32)
        frame = np.clip(f32 * (1.0 - self.dot_mask) + np.array([76, 122, 104], dtype=np.float32) * self.dot_mask, 0, 255).astype(np.uint8)

        # Faint diagonal tactical clue strings
        line_ov = frame.copy()
        cv2.line(line_ov, (0, 210), (340, 0), rgb_to_bgr(EMERALD), 1, cv2.LINE_AA)
        cv2.line(line_ov, (W - 380, H), (W, H - 260), rgb_to_bgr(CRIMSON), 1, cv2.LINE_AA)
        cv2.addWeighted(line_ov, 0.16, frame, 0.84, 0, frame)

        # Drifting dust motes
        for m in self.motes:
            px = int((m["x0"] + m["vx"] * t + math.sin(t * 0.5 + m["phase"]) * 12) % W)
            py = int((m["y0"] + m["vy"] * t) % H)
            cv2.circle(frame, (px, py), m["r"], m["col"], -1, cv2.LINE_AA)

        # Vertical accent spine left of header
        cv2.line(frame, (SAFE_X0 - 40, SAFE_Y0 + 36), (SAFE_X0 - 40, SAFE_Y0 + 114), rgb_to_bgr(accent_rgb), 7, cv2.LINE_AA)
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
class EvidencePanel:
    filename: str
    x: int
    y: int
    w: int
    h: int
    border_rgb: Tuple[int, int, int] = EMERALD
    caption_km: str = ""


@dataclass
class SurvivalClockWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class ThreeBucketVaultWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class DoomsdayChecklistWidget:
    x: int
    y: int
    w: int
    h: int


@dataclass
class WarRoomScene:
    key: str
    kicker: str
    headline_km: str
    subtitle_km: str
    accent_rgb: Tuple[int, int, int] = EMERALD
    cards: List[EditorialCard] = field(default_factory=list)
    evidence: Optional[EvidencePanel] = None
    clock_widget: Optional[SurvivalClockWidget] = None
    bucket_widget: Optional[ThreeBucketVaultWidget] = None
    check_widget: Optional[DoomsdayChecklistWidget] = None
    _header_bgra: Optional[np.ndarray] = field(default=None, init=False, repr=False)


def _is_ascii_latin(s: str) -> bool:
    return all(32 <= ord(ch) <= 126 or ch in ("•", "–", "—") for ch in s)


def _prepare_header(scene: WarRoomScene) -> np.ndarray:
    if scene._header_bgra is not None:
        return scene._header_bgra
    im = Image.new("RGBA", (W, 310), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y_cur = SAFE_Y0
    if scene.kicker:
        kf = load_font(20, bold=True)
        tw = int(d.textlength(scene.kicker, font=kf))
        d.rounded_rectangle([SAFE_X0, y_cur, SAFE_X0 + tw + 30, y_cur + 34], radius=17, fill=(*scene.accent_rgb, 240))
        d.text((SAFE_X0 + 15, y_cur + 5), scene.kicker, fill=(12, 20, 18, 255), font=kf)
        y_cur += 42
    h_im = render_khmer_png(scene.headline_km, font_size=44, max_width=1560, hex_color="F0F6F2", align="left")
    im.alpha_composite(h_im, (SAFE_X0, y_cur))
    y_cur += h_im.height + 4
    if scene.subtitle_km:
        s_im = render_khmer_png(scene.subtitle_km, font_size=24, max_width=1560, hex_color="9EB0A8", align="left")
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
            d.rounded_rectangle([pad, y_cur, pad + tw + 22, y_cur + 28], radius=12, fill=(*card.accent_rgb, 44))
            d.text((pad + 11, y_cur + 4), card.tag, fill=(*card.accent_rgb, 255), font=tf)
            row_h = 34
        else:
            tag_im = render_khmer_png(card.tag, font_size=17, max_width=int(card.w * 0.56), hex_color=accent_hex, align="left")
            ph = max(28, tag_im.height + 8)
            d.rounded_rectangle([pad, y_cur, pad + tag_im.width + 22, y_cur + ph], radius=ph // 2, fill=(*card.accent_rgb, 44))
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
        t_im = render_khmer_png(card.title_km, font_size=26, max_width=card.w - pad * 2, hex_color="F0F6F2", align="left")
        if y_cur + t_im.height <= card.h - bottom_reserve:
            im.alpha_composite(t_im, (pad, y_cur))
            y_cur += t_im.height + 10

    if card.body_km:
        b_im = render_khmer_png(card.body_km, font_size=20, max_width=card.w - pad * 2, hex_color="C6D4CE", align="left")
        if y_cur + b_im.height <= card.h - bottom_reserve:
            im.alpha_composite(b_im, (pad, y_cur))
            y_cur += b_im.height + 8

    for bl in card.bullets_km:
        bi = render_khmer_png(bl, font_size=19, max_width=card.w - pad * 2, hex_color="C6D4CE", align="left")
        if y_cur + bi.height <= card.h - bottom_reserve:
            im.alpha_composite(bi, (pad, y_cur))
            y_cur += bi.height + 6

    if card.bar_ratio is not None:
        bx0, bx1, by0 = pad, card.w - pad, card.h - 24
        d.rounded_rectangle([bx0, by0, bx1, by0 + 10], radius=5, fill=(42, 62, 54, 255))
        bw = max(14, int((bx1 - bx0) * max(0.0, min(1.0, card.bar_ratio))))
        d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + 10], radius=5, fill=(*card.accent_rgb, 255))

    card._cache_bgra = pil_to_bgra(im)
    return card._cache_bgra


def draw_survival_clock(canvas: np.ndarray, w: SurvivalClockWidget, active_slot: int) -> None:
    draw_rounded_box(canvas, w.x, w.y, w.w, w.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_DIM, border_w=3)
    hdr = render_khmer_bgra("នាឡិការស់រានពេលបាត់ប្រាក់ខែ", font_size=22, max_width=w.w - 40, hex_color="F0F6F2", align="center")
    blend_bgra(canvas, hdr, w.x + (w.w - hdr.shape[1]) // 2, w.y + 24)

    rows = [
        ("< ១ ខែ • តំបន់គ្រោះថ្នាក់", "DANGER", CRIMSON, 0.22, 0),
        ("៣ ខែ • មានពេលដកដង្ហើម", "BUFFER", AMBER, 0.56, 1),
        ("៦ ខែ+ • ខែលដែកពិតប្រាកដ", "SHIELD", EMERALD, 0.94, 2),
    ]
    ry = w.y + 98
    for label_km, badge, col, ratio, slot in rows:
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, w.x + 28, ry, w.w - 56, 126, radius=18,
            fill_rgb=(28, 42, 37) if is_act else CARD_IDLE,
            border_rgb=col if is_rev else BORDER_DIM, border_w=4 if is_act else 2,
            glow_rgb=col if is_act else None, glow_strength=0.6 if is_act else 0.0,
        )
        lb = render_khmer_bgra(label_km, font_size=21, max_width=w.w - 230, hex_color="F0F6F2" if is_rev else "6C8278", align="left")
        blend_bgra(canvas, lb, w.x + 50, ry + 22)

        bim = Image.new("RGBA", (150, 34), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bim)
        bf = load_font(18, bold=True)
        tw = int(bd.textlength(badge, font=bf))
        bd.text((146 - tw, 6), badge, fill=(*(col if is_rev else (96, 118, 110)), 255), font=bf)
        blend_bgra(canvas, pil_to_bgra(bim), w.x + w.w - 196, ry + 20)

        bx0, bx1, by0 = w.x + 50, w.x + w.w - 50, ry + 78
        cv2.rectangle(canvas, (bx0, by0), (bx1, by0 + 22), rgb_to_bgr((36, 52, 46)), -1)
        bw = max(14, int((bx1 - bx0) * ratio))
        cv2.rectangle(canvas, (bx0, by0), (bx0 + bw, by0 + 22), rgb_to_bgr(col if is_rev else BORDER_DIM), -1)
        ry += 150

    draw_rounded_box(canvas, w.x + 28, w.y + w.h - 90, w.w - 56, 62, radius=16, fill_rgb=(20, 48, 38), border_rgb=EMERALD, border_w=2)
    ft = render_khmer_bgra("គណនាលេខរបស់អ្នកយប់នេះ មុនព្យុះមកដល់!", font_size=19, max_width=w.w - 90, hex_color="A8F0CE", align="center")
    blend_bgra(canvas, ft, w.x + (w.w - ft.shape[1]) // 2, w.y + w.h - 90 + (62 - ft.shape[0]) // 2)


def draw_three_buckets(canvas: np.ndarray, bw_obj: ThreeBucketVaultWidget, active_slot: int) -> None:
    draw_rounded_box(canvas, bw_obj.x, bw_obj.y, bw_obj.w, bw_obj.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_DIM, border_w=3)
    hdr = render_khmer_bgra("ប្រព័ន្ធលុយ ៣ កញ្ចប់ពេលមានអាសន្ន", font_size=22, max_width=bw_obj.w - 40, hex_color="F0F6F2", align="center")
    blend_bgra(canvas, hdr, bw_obj.x + (bw_obj.w - hdr.shape[1]) // 2, bw_obj.y + 24)

    cols = [
        ("ជម្រក & អាហារ", "SHELTER", 0.85, EMERALD, 0),
        ("ចំណាយស្នូល", "CORE", 0.62, AMBER, 1),
        ("បង្កករបស់ហ៊ឺហា", "2× LIFE", 0.96, COBALT, 2),
    ]
    cw = 198
    gap = 28
    sx = bw_obj.x + (bw_obj.w - (cw * 3 + gap * 2)) // 2
    base_y = bw_obj.y + bw_obj.h - 108
    max_h = 340
    for i, (lbl, badge, h_frac, col, slot) in enumerate(cols):
        cx = sx + i * (cw + gap)
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        # Jar container
        draw_rounded_box(
            canvas, cx, base_y - max_h, cw, max_h, radius=20,
            fill_rgb=(18, 28, 24), border_rgb=col if is_rev else BORDER_DIM,
            border_w=4 if is_act else 2, glow_rgb=col if is_act else None, glow_strength=0.6 if is_act else 0.0,
        )
        fill_h = int((max_h - 24) * (h_frac if is_rev else 0.15))
        cv2.rectangle(canvas, (cx + 12, base_y - 12 - fill_h), (cx + cw - 12, base_y - 12), rgb_to_bgr(col if is_rev else BORDER_DIM), -1)

        lb = render_khmer_bgra(lbl, font_size=19, max_width=cw + 12, hex_color="F0F6F2" if is_rev else "768C82", align="center")
        blend_bgra(canvas, lb, cx + (cw - lb.shape[1]) // 2, base_y + 18)

        bim = Image.new("RGBA", (cw, 36), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bim)
        bf = load_font(20, bold=True)
        tw = int(bd.textlength(badge, font=bf))
        bd.text(((cw - tw) // 2, 4), badge, fill=(*(col if is_rev else (106, 126, 118)), 255), font=bf)
        blend_bgra(canvas, pil_to_bgra(bim), cx, base_y - max_h - 42)


def draw_doomsday_checklist(canvas: np.ndarray, ck: DoomsdayChecklistWidget, active_slot: int) -> None:
    draw_rounded_box(canvas, ck.x, ck.y, ck.w, ck.h, radius=24, fill_rgb=CARD_ACTIVE, border_rgb=BORDER_DIM, border_w=3)
    items = [
        ("១. ដឹងពីចំណាយអប្បបរមាប្រចាំខែ", "BURN", EMERALD, 0),
        ("២. កាត់ចំណាយហ៊ឺហាចេញ ១ មុខ", "CUT", CRIMSON, 0),
        ("៣. សន្សំបម្រុងដោយស្វ័យប្រវត្តិ", "AUTO", AMBER, 1),
        ("៤. រៀបចំ CV & Portfolio ទាន់សម័យ", "READY", COBALT, 2),
    ]
    ry = ck.y + 30
    for lbl, badge, col, slot in items:
        is_rev = active_slot >= slot
        is_act = active_slot == slot
        draw_rounded_box(
            canvas, ck.x + 26, ry, ck.w - 52, 122, radius=18,
            fill_rgb=(28, 42, 37) if is_act else CARD_IDLE,
            border_rgb=col if is_rev else BORDER_DIM, border_w=4 if is_act else 2,
            glow_rgb=col if is_act else None, glow_strength=0.55 if is_act else 0.0,
        )
        # Checkbox
        bx, by = ck.x + 48, ry + 39
        draw_rounded_box(canvas, bx, by, 44, 44, radius=10, fill_rgb=col if is_rev else (32, 48, 42), border_w=0, shadow_alpha=0.0)
        if is_rev:
            cv2.line(canvas, (bx + 11, by + 23), (bx + 19, by + 31), (12, 20, 18), 4, cv2.LINE_AA)
            cv2.line(canvas, (bx + 19, by + 31), (bx + 34, by + 14), (12, 20, 18), 4, cv2.LINE_AA)

        lim = render_khmer_bgra(lbl, font_size=21, max_width=ck.w - 260, hex_color="F0F6F2" if is_rev else "6C8278", align="left")
        blend_bgra(canvas, lim, ck.x + 110, ry + (122 - lim.shape[0]) // 2)

        pw, ph = 114, 46
        px, py = ck.x + ck.w - pw - 42, ry + (122 - ph) // 2
        draw_rounded_box(canvas, px, py, pw, ph, radius=12, fill_rgb=col if is_rev else BORDER_DIM, border_w=0, shadow_alpha=0.0)
        bim = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bim)
        bf = load_font(15, bold=True)
        tw = int(bd.textlength(badge, font=bf))
        bd.text(((pw - tw) // 2, 15), badge, fill=(12, 20, 18, 255) if is_rev else (180, 195, 190, 255), font=bf)
        blend_bgra(canvas, pil_to_bgra(bim), px, py)
        ry += 142


def draw_warroom_scene(
    frame: np.ndarray,
    scene: WarRoomScene,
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

    if scene.evidence is not None:
        p = scene.evidence
        float_y = int(math.sin(global_t * 1.3) * 4.0)
        draw_evidence_frame(frame, p.filename, p.x, p.y + float_y, p.w, p.h, p.border_rgb, p.caption_km)

    if scene.clock_widget is not None:
        draw_survival_clock(frame, scene.clock_widget, active_slot)
    if scene.bucket_widget is not None:
        draw_three_buckets(frame, scene.bucket_widget, active_slot)
    if scene.check_widget is not None:
        draw_doomsday_checklist(frame, scene.check_widget, active_slot)

    for c in scene.cards:
        is_rev = active_slot >= c.focus_slot
        is_act = active_slot == c.focus_slot
        dy = int((1.0 - ease_out_cubic(min(1.0, slot_elapsed / 0.35))) * 12) if is_act else 0
        draw_rounded_box(
            frame, c.x, c.y + dy, c.w, c.h, radius=20,
            fill_rgb=(26, 40, 35) if is_act else (CARD_ACTIVE if is_rev else CARD_IDLE),
            border_rgb=c.accent_rgb if is_act else BORDER_DIM,
            border_w=4 if is_act else 2,
            shadow_alpha=0.28 if is_act else 0.14,
            glow_rgb=c.accent_rgb if is_act else None,
            glow_strength=0.68 if is_act else 0.0,
        )
        content = _prepare_card_content(c)
        c_alpha = alpha_scene * (1.0 if is_act else (0.78 if is_rev else 0.32))
        blend_bgra(frame, content, c.x, c.y + dy, alpha_mul=c_alpha)
