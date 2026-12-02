"""
YouTube Topic 10 — 3D Mannequin Documentary Video Engine (100% Voice-Synced!)
Skill applied: https://vidraft-ai.com/skills/vidraft-3d-mannequin-documentary-video-engine
Features:
  - BRAND-NEW Velvet Plum / Architectural 3D Diorama Studio Background (#140E24 -> #23173B wall
    + 3D perspective vanishing-point studio floor + warm sunset-amber key beam & electric violet rim!)
  - True Volumetric 3D-Shaded Articulated Faceless Mannequin Cast (`Mannequin3D`):
      Glossy porcelain-ivory & matte obsidian-ceramic 3D mannequins with multi-layer directional
      key-light shading, specular highlights, colored studio rim-light, 3D spherical ball-joints,
      sculpted ovoid faceless heads, grounded contact shadows, holographic props, and 100%
      voice-synced pose switching locked to `focus_slot`!
  - 3D-Beveled Glassmorphic Diorama Cards (`draw_diorama_card`) with cached exact rounded-corner glow
  - Fast ~40fps cached rendering pipeline
  - Strict invisible Safe Area X=[160..1760], Y=[96..984] — NO top bar, NO bottom visualizer, NO burned subs!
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
SAFE_W = SAFE_X1 - SAFE_X0
SAFE_H = SAFE_Y1 - SAFE_Y0

ROOT_DIR = Path(__file__).resolve().parent.parent
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"
KHMER_FLEX_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
LOGOS_DIR = ROOT_DIR / "assets/logos"
TEXT_CACHE_DIR = OUT_DIR / "text_cache"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# Cinematic Velvet Plum / 3D Diorama Studio Palette (RGB)
STUDIO_TOP = (19, 13, 36)        # #130D24 deep velvet indigo
STUDIO_MID = (36, 23, 62)        # #24173E twilight studio plum
STUDIO_FLOOR = (22, 16, 40)      # #161028 perspective diorama floor
CARD_PLUM = (32, 23, 54)         # #201736 3D frosted diorama slab
CARD_INSET = (21, 15, 38)        # #150F26 recessed code/prompt tray
TEXT_IVORY = (250, 248, 255)     # #FAF8FF luminous studio ivory
TEXT_MUTED = (182, 170, 206)     # #B6AACE soft lavender caption

M3D_VIOLET = (168, 85, 247)      # #A855F7 electric AI violet
M3D_AMBER = (251, 146, 60)       # #FB923C warm sunset peach-amber
M3D_GOLD = (250, 204, 21)        # #FACC15 studio key gold
M3D_CORAL = (244, 63, 94)        # #F43F5E danger / glitch coral-red
M3D_MINT = (45, 212, 191)        # #2DD4BF 10x dev emerald-mint
M3D_SKY = (56, 189, 248)         # #38BDF8 holographic sky cyan

_LOGO_CACHE: Dict[Tuple[str, int], np.ndarray] = {}
_GLOW_MASK_CACHE: Dict[Tuple[int, int, int], np.ndarray] = {}


def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4 * u * u * u if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2


def ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1 = 1.40
    c3 = c1 + 1.0
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def load_font(size: int, mono: bool = False, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["/System/Library/Fonts/SFNSMono.ttf", "/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"]
        if mono
        else (
            ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Avenir Next.ttc"]
            if bold
            else ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/HelveticaNeue.ttc"]
        )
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
    font_size: int = 40,
    max_width: int = 1480,
    hex_color: str = "FAF8FF",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"m3d|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    return Image.open(out_png).convert("RGBA")


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    rgba = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    return cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)


def load_logo_bgra(name: str, size: int) -> np.ndarray:
    key = (name, size)
    if key not in _LOGO_CACHE:
        p = LOGOS_DIR / f"{name}.png"
        im = Image.open(p).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
        _LOGO_CACHE[key] = pil_to_bgra(im)
    return _LOGO_CACHE[key]


def rotate_bgra(src: np.ndarray, angle_deg: float) -> np.ndarray:
    if abs(angle_deg % 360.0) < 0.2:
        return src
    h, w = src.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def paste_emoji(im: Image.Image, emoji: str, x: int, y: int, size: int = 40) -> None:
    em = render_khmer_png(emoji, font_size=size, max_width=size * 3, hex_color="FAF8FF", align="center", shadow=0)
    im.alpha_composite(em, (int(x - em.width // 2), int(y - em.height // 2)))


# ───────────────────────── 3D-BEVELED GLASSMORPHIC DIORAMA CARDS ─────────────────────────
def draw_diorama_card(
    w: int,
    h: int,
    accent_col: Tuple[int, int, int] = M3D_VIOLET,
    fill: Tuple[int, int, int] = CARD_PLUM,
    radius: int = 22,
    shadow_offset: int = 10,
    header_bar_h: int = 0,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """3D-Beveled Studio Diorama Card with deep drop shadow, top specular glass bevel & crisp rim!"""
    im = Image.new("RGBA", (w + shadow_offset, h + shadow_offset), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Deep 3D sculptural elevation shadow
    d.rounded_rectangle(
        (shadow_offset, shadow_offset, w + shadow_offset - 1, h + shadow_offset - 1),
        radius=radius,
        fill=(6, 3, 14, 145),
    )
    # Subtle tinted 3D studio slab
    tint = (
        min(255, int(fill[0] * 0.88 + accent_col[0] * 0.12)),
        min(255, int(fill[1] * 0.88 + accent_col[1] * 0.12)),
        min(255, int(fill[2] * 0.88 + accent_col[2] * 0.12)),
        244,
    )
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=radius, fill=tint)
    if header_bar_h > 0:
        d.rounded_rectangle((2, 2, w - 3, header_bar_h + 14), radius=radius, fill=(accent_col[0], accent_col[1], accent_col[2], 62))
        d.rectangle((2, header_bar_h, w - 3, header_bar_h + 14), fill=tint)
        d.line((4, header_bar_h, w - 5, header_bar_h), fill=accent_col + (185,), width=2)
    # Crisp 3D rim border + glossy top specular bevel highlight line!
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=radius, outline=accent_col + (225,), width=3)
    d.line((radius, 5, w - radius, 5), fill=(255, 255, 255, 110), width=2)
    return im, d


def draw_3d_pill(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    accent_col: Tuple[int, int, int],
    font_size: int = 17,
    height: int = 34,
    solid: bool = True,
) -> int:
    f = load_font(font_size, bold=True)
    bb = d.textbbox((0, 0), text, font=f)
    tw = bb[2] - bb[0]
    pw = tw + 28
    if solid:
        lum = accent_col[0] * 0.3 + accent_col[1] * 0.6 + accent_col[2] * 0.1
        fg = (18, 12, 32, 255) if lum > 135 else (255, 255, 255, 255)
        d.rounded_rectangle((x, y, x + pw, y + height), radius=height // 2, fill=accent_col + (255,))
    else:
        fg = accent_col + (255,)
        d.rounded_rectangle((x, y, x + pw, y + height), radius=height // 2, fill=(24, 17, 44, 255), outline=accent_col + (230,), width=2)
    d.text((x + 14, y + (height - (bb[3] - bb[1])) // 2 - 2), text, font=f, fill=fg)
    return pw


# ───────────────────────── VELVET PLUM 3D PERSPECTIVE DIORAMA STUDIO BACKDROP ─────────────────────────
class MannequinStudioBackdrop:
    """Deep Velvet Plum-Indigo 3D Studio Stage with Perspective Tiled Diorama Floor (cached ~40fps!)."""

    FLOOR_Y = 868

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]

        wall_t = np.clip(yy / (self.FLOOR_Y / H), 0.0, 1.0)
        bg_rgb = np.zeros((H, W, 3), dtype=np.float32)
        for c in range(3):
            bg_rgb[:, :, c] = STUDIO_TOP[c] * (1.0 - wall_t) + STUDIO_MID[c] * wall_t

        # Warm Sunset-Amber volumetric key beam from upper-left + Electric Violet rim from right!
        key_beam = np.clip(1.0 - np.hypot((xx - 0.18) * 1.2, (yy - 0.18) * 1.25), 0.0, 1.0) ** 2.2
        rim_beam = np.clip(1.0 - np.hypot((xx - 0.86) * 1.25, (yy - 0.22) * 1.3), 0.0, 1.0) ** 2.2
        bg_rgb += key_beam[:, :, None] * np.array([56.0, 30.0, 22.0], dtype=np.float32)
        bg_rgb += rim_beam[:, :, None] * np.array([38.0, 18.0, 68.0], dtype=np.float32)

        # Grounded 3D Diorama Studio Floor below FLOOR_Y
        floor_mask = (np.arange(H) >= self.FLOOR_Y)
        floor_t = np.clip((np.arange(H)[floor_mask] - self.FLOOR_Y) / max(1, H - self.FLOOR_Y), 0.0, 1.0)[:, None]
        for c in range(3):
            bg_rgb[floor_mask, :, c] = (STUDIO_FLOOR[c] + 10) * (1.0 - floor_t) + max(4, STUDIO_FLOOR[c] - 8) * floor_t

        # Subtle studio bokeh dust motes & cinematic film grain
        rng = np.random.default_rng(1010)
        bg_rgb += rng.normal(0.0, 1.8, size=(H, W, 1)).astype(np.float32)

        # Edge dramatic vignette
        vig = np.clip(((xx - 0.5) * 1.85) ** 2 + ((yy - 0.48) * 1.75) ** 2, 0.0, 1.3)
        bg_rgb -= vig[:, :, None] * np.array([10.0, 7.0, 16.0], dtype=np.float32)

        base = np.clip(bg_rgb, 0, 255).astype(np.uint8)
        base_bgr = cv2.cvtColor(base, cv2.COLOR_RGB2BGR)

        # 3D Perspective Floor Grid Lines converging toward vanishing point (960, 560)!
        vp_x, vp_y = W // 2, 540
        grid_ov = base_bgr.copy()
        line_col = (118, 86, 152)  # soft twilight lavender in BGR
        # Horizontal perspective rows (spacing expands toward camera)
        for frac in (0.04, 0.14, 0.28, 0.48, 0.74, 1.0):
            gy = int(self.FLOOR_Y + frac * (H - self.FLOOR_Y))
            cv2.line(grid_ov, (0, gy), (W, gy), line_col, 1, cv2.LINE_AA)
        # Converging radial perspective depth lines
        for bx in range(-720, W + 721, 160):
            dx = bx - vp_x
            dy = H - vp_y
            t_hit = (self.FLOOR_Y - vp_y) / max(1.0, float(dy))
            hx = int(vp_x + dx * t_hit)
            cv2.line(grid_ov, (hx, self.FLOOR_Y), (bx, H), line_col, 1, cv2.LINE_AA)
        cv2.addWeighted(grid_ov, 0.30, base_bgr, 0.70, 0, base_bgr)

        # Soft floating studio bokeh circles on upper backdrop
        bokeh_ov = base_bgr.copy()
        for bx, by, br, bc in [
            (280, 240, 26, (90, 130, 220)),
            (1640, 210, 32, (220, 110, 180)),
            (1490, 360, 18, (180, 140, 240)),
            (410, 420, 16, (100, 160, 235)),
            (1180, 180, 20, (210, 120, 160)),
        ]:
            cv2.circle(bokeh_ov, (bx, by), br, bc, -1, cv2.LINE_AA)
        cv2.addWeighted(bokeh_ov, 0.08, base_bgr, 0.92, 0, base_bgr)

        # Luminous perspective horizon seam
        cv2.line(base_bgr, (0, self.FLOOR_Y), (W, self.FLOOR_Y), (156, 118, 204), 2, cv2.LINE_AA)

        self._base_bgr = base_bgr
        self._tint_cache: Dict[Tuple[int, int, int], np.ndarray] = {}

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        if accent_rgb not in self._tint_cache:
            f = self._base_bgr.copy()
            ov = f.copy()
            acc_bgr = (accent_rgb[2], accent_rgb[1], accent_rgb[0])
            cv2.circle(ov, (1620, 220), 400, acc_bgr, -1)
            cv2.circle(ov, (260, 820), 310, acc_bgr, -1)
            cv2.addWeighted(ov, 0.075, f, 0.925, 0, f)
            self._tint_cache[accent_rgb] = f
        return self._tint_cache[accent_rgb].copy()


# ───────────────────────── GLOSSY 3D ARTICULATED FACELESS MANNEQUIN ENGINE ─────────────────────────
@dataclass
class Mannequin3D:
    """
    Glossy 3D Sculpted Faceless Mannequin Actor (Vidraft 3D Documentary style!).
    Shaded volumetric limbs, metallic ball-joints, studio specular highlights, rim lighting,
    holographic props & 100% voice-synced pose switching locked to `focus_slot`!
    """
    x: int
    floor_y: int = 892
    scale: float = 1.0
    facing: int = 1
    material: str = "porcelain"  # "porcelain" (glossy ivory ceramic) or "obsidian" (matte dark AI/Senior)
    default_pose: str = "architect"
    slot_poses: Dict[int, str] = field(default_factory=dict)
    slot_targets: Dict[int, Tuple[int, int]] = field(default_factory=dict)
    slot_badges: Dict[int, Tuple[str, Tuple[int, int, int]]] = field(default_factory=dict)
    role_tag: str = ""
    rim_rgb: Tuple[int, int, int] = M3D_AMBER
    delay: float = 0.08


def _draw_3d_capsule(
    frame: np.ndarray,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    radius: float,
    shadow_bgr: Tuple[int, int, int],
    mid_bgr: Tuple[int, int, int],
    hi_bgr: Tuple[int, int, int],
    rim_bgr: Tuple[int, int, int],
) -> None:
    """Volumetric 3D shaded cylindrical mannequin limb with key-light specular & colored rim!"""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / ln, dx / ln
    # Ensure normal points generally toward upper-left key light (-0.7, -0.7)
    if nx * (-0.7) + ny * (-0.7) < 0:
        nx, ny = -nx, -ny

    w_base = max(4, int(round(radius * 2.0)))
    # 1. Rim-light contour edge on far/right side
    rx1, ry1 = int(round(x1 - nx * radius * 0.25)), int(round(y1 - ny * radius * 0.25))
    rx2, ry2 = int(round(x2 - nx * radius * 0.25)), int(round(y2 - ny * radius * 0.25))
    cv2.line(frame, (rx1, ry1), (rx2, ry2), rim_bgr, w_base + 2, cv2.LINE_AA)
    # 2. Shadow cylinder body
    cv2.line(frame, (int(round(x1)), int(round(y1))), (int(round(x2)), int(round(y2))), shadow_bgr, w_base, cv2.LINE_AA)
    # 3. Lit midtone cylinder shifted toward key light
    mx1, my1 = int(round(x1 + nx * radius * 0.14)), int(round(y1 + ny * radius * 0.14))
    mx2, my2 = int(round(x2 + nx * radius * 0.14)), int(round(y2 + ny * radius * 0.14))
    cv2.line(frame, (mx1, my1), (mx2, my2), mid_bgr, max(2, int(round(w_base * 0.72))), cv2.LINE_AA)
    # 4. Crisp glossy specular strip!
    hx1, hy1 = int(round(x1 + nx * radius * 0.36)), int(round(y1 + ny * radius * 0.36))
    hx2, hy2 = int(round(x2 + nx * radius * 0.36)), int(round(y2 + ny * radius * 0.36))
    cv2.line(frame, (hx1, hy1), (hx2, hy2), hi_bgr, max(1, int(round(w_base * 0.26))), cv2.LINE_AA)


def _draw_3d_joint(
    frame: np.ndarray,
    pt: Tuple[float, float],
    r: float,
    joint_dark: Tuple[int, int, int],
    joint_hi: Tuple[int, int, int],
) -> None:
    """3D metallic/ceramic articulated mannequin ball-joint sphere with specular glint."""
    cx, cy, ri = int(round(pt[0])), int(round(pt[1])), max(3, int(round(r)))
    cv2.circle(frame, (cx, cy), ri, joint_dark, -1, cv2.LINE_AA)
    cv2.circle(frame, (cx - max(1, ri // 3), cy - max(1, ri // 3)), max(1, ri // 3), joint_hi, -1, cv2.LINE_AA)


def _draw_3d_head(
    frame: np.ndarray,
    center: Tuple[float, float],
    rx: float,
    ry: float,
    tilt_deg: float,
    shadow_bgr: Tuple[int, int, int],
    mid_bgr: Tuple[int, int, int],
    hi_bgr: Tuple[int, int, int],
    rim_bgr: Tuple[int, int, int],
) -> None:
    """Glossy 3D faceless sculpted mannequin ovoid head with multi-layer studio lighting!"""
    cx, cy = int(round(center[0])), int(round(center[1]))
    rxi, ryi = max(8, int(round(rx))), max(10, int(round(ry)))
    # Colored studio rim glow on right edge
    cv2.ellipse(frame, (cx + 3, cy + 1), (rxi + 2, ryi + 2), tilt_deg, 0, 360, rim_bgr, -1, cv2.LINE_AA)
    # Shadow ceramic base
    cv2.ellipse(frame, (cx, cy), (rxi, ryi), tilt_deg, 0, 360, shadow_bgr, -1, cv2.LINE_AA)
    # Lit porcelain midtone dome
    cv2.ellipse(frame, (cx - int(rxi * 0.10), cy - int(ryi * 0.08)), (int(rxi * 0.86), int(ryi * 0.88)), tilt_deg, 0, 360, mid_bgr, -1, cv2.LINE_AA)
    # Soft glossy studio softbox reflection crescent on upper-left brow!
    cv2.ellipse(frame, (cx - int(rxi * 0.30), cy - int(ryi * 0.28)), (int(rxi * 0.38), int(ryi * 0.44)), tilt_deg - 15, 0, 360, hi_bgr, -1, cv2.LINE_AA)
    # Subtle sculptural vertical centerline groove (signature 3D artist mannequin detail!)
    cv2.ellipse(frame, (cx + int(rxi * 0.12), cy + int(ryi * 0.04)), (max(2, int(rxi * 0.14)), int(ryi * 0.76)), tilt_deg, -70, 70, shadow_bgr, 1, cv2.LINE_AA)


def _draw_3d_torso(
    frame: np.ndarray,
    shoulder_c: Tuple[float, float],
    hip_c: Tuple[float, float],
    sc: float,
    shadow_bgr: Tuple[int, int, int],
    mid_bgr: Tuple[int, int, int],
    hi_bgr: Tuple[int, int, int],
    rim_bgr: Tuple[int, int, int],
) -> None:
    """3D sculpted athletic tapered mannequin chest + waist block with studio shading."""
    sx, sy = shoulder_c
    hx, hy = hip_c
    sw = 25.0 * sc
    ww = 15.0 * sc

    pts_rim = np.array([
        [int(sx - sw + 3), int(sy)],
        [int(sx + sw + 4), int(sy)],
        [int(hx + ww + 4), int(hy)],
        [int(hx - ww + 3), int(hy)],
    ], dtype=np.int32)
    pts_sh = np.array([
        [int(sx - sw), int(sy)],
        [int(sx + sw), int(sy)],
        [int(hx + ww), int(hy)],
        [int(hx - ww), int(hy)],
    ], dtype=np.int32)
    pts_mid = np.array([
        [int(sx - sw * 0.92), int(sy + 2)],
        [int(sx + sw * 0.45), int(sy + 2)],
        [int(hx + ww * 0.40), int(hy - 2)],
        [int(hx - ww * 0.92), int(hy - 2)],
    ], dtype=np.int32)
    pts_hi = np.array([
        [int(sx - sw * 0.72), int(sy + 6)],
        [int(sx - sw * 0.18), int(sy + 6)],
        [int(hx - ww * 0.15), int(hy - 6)],
        [int(hx - ww * 0.68), int(hy - 6)],
    ], dtype=np.int32)

    cv2.fillPoly(frame, [pts_rim], rim_bgr, cv2.LINE_AA)
    cv2.fillPoly(frame, [pts_sh], shadow_bgr, cv2.LINE_AA)
    cv2.fillPoly(frame, [pts_mid], mid_bgr, cv2.LINE_AA)
    cv2.fillPoly(frame, [pts_hi], hi_bgr, cv2.LINE_AA)
    # Sculpted rounded shoulder cap & hip pelvis sphere
    cv2.ellipse(frame, (int(sx), int(sy + 3 * sc)), (int(sw), int(10 * sc)), 0, 0, 360, mid_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (int(hx), int(hy)), (int(ww * 1.15), int(11 * sc)), 0, 0, 360, shadow_bgr, -1, cv2.LINE_AA)


def draw_mannequin_3d(
    frame: np.ndarray,
    actor: Mannequin3D,
    active_slot: Optional[int],
    local_t: float,
    global_t: float,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0.02 or local_t < actor.delay:
        return

    u_in = min(1.0, (local_t - actor.delay) / 0.36)
    sc = actor.scale * (0.48 + 0.52 * ease_out_back(u_in))
    pose = actor.slot_poses.get(active_slot, actor.default_pose) if active_slot is not None else actor.default_pose
    target = actor.slot_targets.get(active_slot) if active_slot is not None else None
    badge_info = actor.slot_badges.get(active_slot) if active_slot is not None else None

    fdir = actor.facing
    if target is not None:
        if target[0] > actor.x + 20:
            fdir = 1
        elif target[0] < actor.x - 20:
            fdir = -1

    # Material Shading Palette (BGR!)
    rim_bgr = (actor.rim_rgb[2], actor.rim_rgb[1], actor.rim_rgb[0])
    if actor.material == "obsidian":
        sh_bgr, mid_bgr, hi_bgr = (54, 42, 68), (94, 78, 118), (156, 138, 186)
        j_dark, j_hi = (32, 24, 46), rim_bgr
    else:
        # Glossy Studio Porcelain-Ivory Mannequin!
        sh_bgr, mid_bgr, hi_bgr = (146, 132, 162), (222, 214, 236), (254, 252, 255)
        j_dark, j_hi = (78, 66, 98), (195, 185, 215)

    vio_bgr = (M3D_VIOLET[2], M3D_VIOLET[1], M3D_VIOLET[0])
    sky_bgr = (M3D_SKY[2], M3D_SKY[1], M3D_SKY[0])
    cor_bgr = (M3D_CORAL[2], M3D_CORAL[1], M3D_CORAL[0])
    gld_bgr = (M3D_GOLD[2], M3D_GOLD[1], M3D_GOLD[0])
    mnt_bgr = (M3D_MINT[2], M3D_MINT[1], M3D_MINT[0])

    breath = math.sin(global_t * 3.2 + actor.x * 0.01) * 3.0 * sc
    jump_y = -abs(math.sin(global_t * 5.8)) * 20.0 * sc if pose == "victory" else 0.0

    cx = float(actor.x)
    fy = float(actor.floor_y)

    # 1. Soft 3D studio contact shadow + colored rim reflection on perspective floor (ROI-fast!)
    rx_s, ry_s = max(12, int(58 * sc)), max(5, int(13 * sc))
    gx0, gy0 = max(0, int(cx) - rx_s - 2), max(0, int(fy + 4) - ry_s - 2)
    gx1, gy1 = min(W, int(cx) + rx_s + 3), min(H, int(fy + 4) + ry_s + 3)
    if gx1 > gx0 and gy1 > gy0:
        roi = frame[gy0:gy1, gx0:gx1]
        ov = roi.copy()
        cv2.ellipse(ov, (int(cx) - gx0, int(fy + 4) - gy0), (rx_s, ry_s), 0, 0, 360, (10, 6, 18), -1, cv2.LINE_AA)
        cv2.ellipse(ov, (int(cx) - gx0, int(fy + 4) - gy0), (int(rx_s * 0.65), int(ry_s * 0.55)), 0, 0, 360, rim_bgr, 2, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.55 * alpha, roi, 1.0 - 0.55 * alpha, 0, roi)

    # Core 3D skeletal hierarchy
    hip = (cx, fy - 102.0 * sc + jump_y + breath * 0.3)
    lean = 16.0 * fdir * sc if pose in ("blind_copy", "debug_detective") else (-6.0 * fdir * sc if pose == "interview_freeze" else 0.0)
    shoulder_c = (hip[0] + lean, hip[1] - 78.0 * sc + breath * 0.6)
    l_sh = (shoulder_c[0] - 24.0 * sc, shoulder_c[1] + 5.0 * sc)
    r_sh = (shoulder_c[0] + 24.0 * sc, shoulder_c[1] + 5.0 * sc)
    l_hip = (hip[0] - 13.0 * sc, hip[1] + 4.0 * sc)
    r_hip = (hip[0] + 13.0 * sc, hip[1] + 4.0 * sc)
    neck_top = (shoulder_c[0] + lean * 0.20, shoulder_c[1] - 14.0 * sc)
    head_c = (neck_top[0] + lean * 0.15, neck_top[1] - 34.0 * sc)

    # 2. 3D Sculpted Legs + Knee Ball-Joints
    if pose == "victory":
        lk, rk = (l_hip[0] - 18 * sc, l_hip[1] + 48 * sc), (r_hip[0] + 18 * sc, r_hip[1] + 48 * sc)
        lf, rf = (l_hip[0] - 26 * sc, l_hip[1] + 92 * sc), (r_hip[0] + 26 * sc, r_hip[1] + 92 * sc)
    else:
        lk, rk = (l_hip[0] - 8 * sc, l_hip[1] + 48 * sc), (r_hip[0] + 8 * sc, r_hip[1] + 48 * sc)
        lf, rf = (l_hip[0] - 14 * sc, fy), (r_hip[0] + 14 * sc, fy)

    _draw_3d_capsule(frame, l_hip, lk, 9.0 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_capsule(frame, lk, lf, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_capsule(frame, r_hip, rk, 9.0 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_capsule(frame, rk, rf, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_joint(frame, lk, 8.0 * sc, j_dark, j_hi)
    _draw_3d_joint(frame, rk, 8.0 * sc, j_dark, j_hi)
    # Sculpted 3D mannequin feet
    cv2.ellipse(frame, (int(lf[0] - 5 * sc), int(lf[1])), (int(13 * sc), int(6 * sc)), 0, 0, 360, sh_bgr, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (int(rf[0] + 5 * sc), int(rf[1])), (int(13 * sc), int(6 * sc)), 0, 0, 360, sh_bgr, -1, cv2.LINE_AA)

    # 3. 3D Sculpted Torso & Neck Cylinder
    _draw_3d_torso(frame, shoulder_c, hip, sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_capsule(frame, shoulder_c, neck_top, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)

    # 4. 3D Articulated Arms + Holographic Props!
    front_sh = r_sh if fdir > 0 else l_sh
    back_sh = l_sh if fdir > 0 else r_sh

    if pose == "interview_freeze":
        wob = math.sin(global_t * 12.0) * 4.0 * sc
        le, lh = (l_sh[0] - 32 * sc, l_sh[1] - 18 * sc + wob), (head_c[0] - 34 * sc, head_c[1] - 6 * sc)
        re, rh = (r_sh[0] + 32 * sc, r_sh[1] - 18 * sc - wob), (head_c[0] + 34 * sc, head_c[1] - 6 * sc)
        for s_p, e_p, h_p in ((l_sh, le, lh), (r_sh, re, rh)):
            _draw_3d_capsule(frame, s_p, e_p, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_capsule(frame, e_p, h_p, 6.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_joint(frame, s_p, 8.5 * sc, j_dark, j_hi)
            _draw_3d_joint(frame, e_p, 7.0 * sc, j_dark, j_hi)
    elif pose == "victory":
        wv = math.sin(global_t * 7.5) * 8.0 * sc
        le, lh = (l_sh[0] - 26 * sc, l_sh[1] - 32 * sc), (l_sh[0] - 44 * sc + wv, l_sh[1] - 78 * sc)
        re, rh = (r_sh[0] + 26 * sc, r_sh[1] - 32 * sc), (r_sh[0] + 44 * sc - wv, r_sh[1] - 78 * sc)
        for s_p, e_p, h_p in ((l_sh, le, lh), (r_sh, re, rh)):
            _draw_3d_capsule(frame, s_p, e_p, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_capsule(frame, e_p, h_p, 6.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_joint(frame, s_p, 8.5 * sc, j_dark, j_hi)
            _draw_3d_joint(frame, e_p, 7.0 * sc, j_dark, j_hi)
    elif pose == "blind_copy":
        # Glowing 3D holographic laptop floating in front with fast typing arms!
        lx, ly = shoulder_c[0] + 58 * fdir * sc, shoulder_c[1] + 34 * sc
        cv2.line(frame, (int(lx - 26 * fdir * sc), int(ly)), (int(lx + 24 * fdir * sc), int(ly)), j_dark, max(4, int(6 * sc)), cv2.LINE_AA)
        cv2.line(frame, (int(lx + 24 * fdir * sc), int(ly)), (int(lx + 38 * fdir * sc), int(ly - 38 * sc)), sky_bgr, max(4, int(6 * sc)), cv2.LINE_AA)
        # Animated holographic AI orb pulsing over laptop screen!
        orb_c = (int(lx + 28 * fdir * sc), int(ly - 54 * sc + math.sin(global_t * 6.0) * 5 * sc))
        cv2.circle(frame, orb_c, int(11 * sc), vio_bgr, -1, cv2.LINE_AA)
        cv2.circle(frame, orb_c, int(15 * sc), sky_bgr, 2, cv2.LINE_AA)
        t1, t2 = math.sin(global_t * 20.0) * 6.0 * sc, math.cos(global_t * 20.0) * 6.0 * sc
        for s_p, dy_t in ((back_sh, t1), (front_sh, t2)):
            ep = (s_p[0] + 22 * fdir * sc, s_p[1] + 26 * sc)
            hp = (lx - 4 * fdir * sc, ly - 8 * sc + dy_t)
            _draw_3d_capsule(frame, s_p, ep, 7.2 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_capsule(frame, ep, hp, 6.2 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_joint(frame, s_p, 8.2 * sc, j_dark, j_hi)
            _draw_3d_joint(frame, ep, 6.8 * sc, j_dark, j_hi)
    elif pose == "thinking":
        be, bh = (back_sh[0] - 14 * fdir * sc, back_sh[1] + 36 * sc), (hip[0] - 6 * fdir * sc, hip[1] - 4 * sc)
        fe, fh = (front_sh[0] + 24 * fdir * sc, front_sh[1] + 18 * sc), (head_c[0] + 10 * fdir * sc, head_c[1] + 24 * sc)
        for s_p, e_p, h_p in ((back_sh, be, bh), (front_sh, fe, fh)):
            _draw_3d_capsule(frame, s_p, e_p, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_capsule(frame, e_p, h_p, 6.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_joint(frame, s_p, 8.5 * sc, j_dark, j_hi)
            _draw_3d_joint(frame, e_p, 7.0 * sc, j_dark, j_hi)
    elif pose == "debug_detective":
        be, bh = (back_sh[0] - 12 * fdir * sc, back_sh[1] + 36 * sc), (hip[0] - 6 * fdir * sc, hip[1] - 2 * sc)
        fe = (front_sh[0] + 30 * fdir * sc, front_sh[1] + 8 * sc)
        fh = (front_sh[0] + 58 * fdir * sc, front_sh[1] - 14 * sc + math.sin(global_t * 4.0) * 5 * sc)
        for s_p, e_p, h_p in ((back_sh, be, bh), (front_sh, fe, fh)):
            _draw_3d_capsule(frame, s_p, e_p, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_capsule(frame, e_p, h_p, 6.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_joint(frame, s_p, 8.5 * sc, j_dark, j_hi)
            _draw_3d_joint(frame, e_p, 7.0 * sc, j_dark, j_hi)
        # Translucent glowing 3D holographic lens!
        lc = (int(fh[0] + 18 * fdir * sc), int(fh[1] - 18 * sc))
        cv2.line(frame, (int(fh[0]), int(fh[1])), lc, j_dark, max(3, int(5 * sc)), cv2.LINE_AA)
        cv2.circle(frame, lc, int(20 * sc), (64, 48, 92), -1, cv2.LINE_AA)
        cv2.circle(frame, lc, int(20 * sc), sky_bgr, max(3, int(4 * sc)), cv2.LINE_AA)
    elif pose == "waving":
        be, bh = (back_sh[0] - 14 * fdir * sc, back_sh[1] + 38 * sc), (back_sh[0] - 10 * fdir * sc, hip[1] + 14 * sc)
        wv = math.sin(global_t * 8.5) * 14.0 * sc
        fe, fh = (front_sh[0] + 28 * fdir * sc, front_sh[1] - 10 * sc), (front_sh[0] + (42 * fdir + wv * 0.6) * sc, front_sh[1] - 62 * sc)
        for s_p, e_p, h_p in ((back_sh, be, bh), (front_sh, fe, fh)):
            _draw_3d_capsule(frame, s_p, e_p, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_capsule(frame, e_p, h_p, 6.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_joint(frame, s_p, 8.5 * sc, j_dark, j_hi)
            _draw_3d_joint(frame, e_p, 7.0 * sc, j_dark, j_hi)
    else:
        # "architect" — confident 3D mannequin aiming a luminous holographic wand at active card!
        be, bh = (back_sh[0] - 14 * fdir * sc, back_sh[1] + 38 * sc), (hip[0] - 8 * fdir * sc, hip[1] - 2 * sc)
        ang = math.atan2(target[1] - front_sh[1], target[0] - front_sh[0]) if target is not None else (-0.35 if fdir > 0 else math.pi + 0.35)
        gest = math.sin(global_t * 3.8) * 0.05
        fe = (front_sh[0] + math.cos(ang + gest) * 38 * sc, front_sh[1] + math.sin(ang + gest) * 38 * sc)
        fh = (front_sh[0] + math.cos(ang + gest) * 74 * sc, front_sh[1] + math.sin(ang + gest) * 74 * sc)
        for s_p, e_p, h_p in ((back_sh, be, bh), (front_sh, fe, fh)):
            _draw_3d_capsule(frame, s_p, e_p, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_capsule(frame, e_p, h_p, 6.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
            _draw_3d_joint(frame, s_p, 8.5 * sc, j_dark, j_hi)
            _draw_3d_joint(frame, e_p, 7.0 * sc, j_dark, j_hi)
        # Floating holographic orb at tip of architect's pointing hand
        tip = (int(fh[0] + math.cos(ang + gest) * 16 * sc), int(fh[1] + math.sin(ang + gest) * 16 * sc))
        cv2.circle(frame, tip, max(4, int(6 * sc)), rim_bgr, -1, cv2.LINE_AA)
        cv2.circle(frame, tip, max(7, int(10 * sc)), hi_bgr, 1, cv2.LINE_AA)

    # 5. Glossy 3D Sculpted Faceless Ovoid Head!
    tilt = 8.0 * fdir if pose == "thinking" else (-6.0 * fdir if pose == "interview_freeze" else 0.0)
    _draw_3d_head(frame, head_c, 26.0 * sc, 33.0 * sc, tilt, sh_bgr, mid_bgr, hi_bgr, rim_bgr)

    # 6. Holographic Aura Effects above faceless 3D mannequin head!
    hx, hy = int(round(head_c[0])), int(round(head_c[1]))
    if pose == "interview_freeze":
        # Pulsing red error halo ring above head!
        rad_p = int((26 + 4 * math.sin(global_t * 10)) * sc)
        cv2.ellipse(frame, (hx, hy - int(46 * sc)), (rad_p, int(7 * sc)), 0, 0, 360, cor_bgr, 3, cv2.LINE_AA)
    elif pose == "victory":
        for k in range(5):
            ang = -math.pi * 0.85 + k * (math.pi * 0.70 / 4.0)
            r0, r1 = 38 * sc, (52 + 5 * math.sin(global_t * 10 + k)) * sc
            cv2.line(frame, (int(hx + math.cos(ang) * r0), int(hy + math.sin(ang) * r0)),
                     (int(hx + math.cos(ang) * r1), int(hy + math.sin(ang) * r1)), gld_bgr if k % 2 == 0 else mnt_bgr, 4, cv2.LINE_AA)

    # 7. Crisp Documentary Floor Role Nameplate
    if actor.role_tag:
        (rtw, _), _ = cv2.getTextSize(actor.role_tag, cv2.FONT_HERSHEY_SIMPLEX, 0.46, 2)
        cv2.putText(frame, actor.role_tag, (int(cx - rtw // 2), int(fy + 30)), cv2.FONT_HERSHEY_SIMPLEX, 0.46, rim_bgr, 1, cv2.LINE_AA)

    # 8. Optional Holographic Floating Status Tag above Mannequin
    if badge_info is not None:
        b_txt, b_col = badge_info
        b_bgr = (b_col[2], b_col[1], b_col[0])
        (tw, th), _ = cv2.getTextSize(b_txt, cv2.FONT_HERSHEY_SIMPLEX, 0.54 * sc, 2)
        bw, bh = tw + 24, th + 18
        bx = max(SAFE_X0 + 8, min(SAFE_X1 - bw - 8, int(hx - bw // 2)))
        by = int(hy - int(36 * sc) - bh - 26 * sc + math.sin(global_t * 4.0) * 3.0)
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (26, 17, 46), -1)
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), b_bgr, 2)
        cv2.putText(frame, b_txt, (bx + 12, by + bh - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.54 * sc, b_bgr, 2, cv2.LINE_AA)


# ───────────────────────── MOTION LAYERS, ARROWS & VOICE-SYNCED SCENE RENDERER ─────────────────────────
@dataclass
class MotionLayer:
    bgra: np.ndarray
    x: int
    y: int
    delay: float = 0.0
    dur: float = 0.40
    anim: str = "pop"
    float_amp: float = 0.0
    float_freq: float = 1.6
    float_phase: float = 0.0
    spin_dps: float = 0.0
    focus_slot: Optional[int] = None
    glow_rgb: Optional[Tuple[int, int, int]] = None
    border_radius: int = 22
    content_pad_br: int = 10


@dataclass
class HoloArrow:
    start: Tuple[int, int]
    end: Tuple[int, int]
    curve_offset: int = -26
    label: str = ""
    color: Tuple[int, int, int] = M3D_VIOLET
    trigger_slot: int = 1


@dataclass
class DioramaScene:
    accent_rgb: Tuple[int, int, int]
    layers: List[MotionLayer]
    actors: List[Mannequin3D] = field(default_factory=list)
    arrows: List[HoloArrow] = field(default_factory=list)


def make_floating_logo(name: str, cx: int, cy: int, size: int = 56, delay: float = 0.28, spin: bool = False, phase: float = 0.0) -> MotionLayer:
    bgra = load_logo_bgra(name, size)
    return MotionLayer(
        bgra=bgra, x=cx - size // 2, y=cy - size // 2, delay=delay, dur=0.38, anim="pop",
        float_amp=5.0, float_freq=1.8, float_phase=phase, spin_dps=26.0 if spin else 0.0,
    )


def make_diorama_header(
    badge_text: str,
    accent_col: Tuple[int, int, int],
    khmer_title: str,
    subtitle_en: str = "",
) -> List[MotionLayer]:
    layers: List[MotionLayer] = []
    pill_im = Image.new("RGBA", (860, 44), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pill_im)
    draw_3d_pill(dp, 2, 4, badge_text, accent_col, font_size=17, height=36, solid=False)
    layers.append(MotionLayer(pil_to_bgra(pill_im), SAFE_X0, SAFE_Y0, delay=0.02, dur=0.30, anim="slide_right"))

    km = render_khmer_png(khmer_title, font_size=44, max_width=SAFE_W - 20, hex_color="FAF8FF", align="left", font_name="Battambang-Bold")
    title_im = Image.new("RGBA", (km.width + 12, km.height + 16), (0, 0, 0, 0))
    title_im.alpha_composite(km, (0, 0))
    dt = ImageDraw.Draw(title_im)
    uy = int(km.height * 0.76)
    dt.line((2, uy, min(km.width, SAFE_W - 40), uy), fill=accent_col + (245,), width=4)
    layers.append(MotionLayer(pil_to_bgra(title_im), SAFE_X0, SAFE_Y0 + 48, delay=0.06, dur=0.34, anim="slide_up"))

    if subtitle_en:
        sub_im = Image.new("RGBA", (SAFE_W, 34), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sub_im)
        ds.text((2, 4), subtitle_en, font=load_font(20, bold=False), fill=TEXT_MUTED + (255,))
        layers.append(MotionLayer(pil_to_bgra(sub_im), SAFE_X0, SAFE_Y0 + 146, delay=0.10, dur=0.34, anim="fade"))
    return layers


def _composite_bgra(dst: np.ndarray, src: np.ndarray, x: int, y: int, alpha_mul: float = 1.0) -> None:
    if alpha_mul <= 0.01:
        return
    sh, sw = src.shape[:2]
    dh, dw = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dw, x + sw), min(dh, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0, sy0 = x0 - x, y0 - y
    roi_src = src[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    roi_dst = dst[y0:y1, x0:x1]
    a = (roi_src[:, :, 3:4].astype(np.float32) / 255.0) * alpha_mul
    out = roi_src[:, :, :3].astype(np.float32) * a + roi_dst.astype(np.float32) * (1.0 - a)
    dst[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)


def _draw_rounded_glow(
    frame: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int,
    glow_rgb: Tuple[int, int, int],
    strength: float,
    t: float,
) -> None:
    """Cached exact rounded-corner neon outer glow matching the card's exact corner radius (~40fps!)."""
    if strength <= 0.02 or w <= 8 or h <= 8:
        return
    pad = 24
    qw, qh = (w // 2) * 2, (h // 2) * 2
    r = max(4, min(radius, qw // 2 - 2, qh // 2 - 2))
    gkey = (qw, qh, r)
    base_glow = _GLOW_MASK_CACHE.get(gkey)
    if base_glow is None:
        gw, gh = qw + pad * 2, qh + pad * 2
        mask = Image.new("L", (gw, gh), 0)
        dm = ImageDraw.Draw(mask)
        dm.rounded_rectangle((pad, pad, pad + qw - 1, pad + qh - 1), radius=r, outline=255, width=6)
        mask_np = np.asarray(mask, dtype=np.float32) / 255.0
        blur1 = cv2.GaussianBlur(mask_np, (25, 25), 7.5)
        blur2 = cv2.GaussianBlur(mask_np, (9, 9), 2.8)
        base_glow = np.clip(blur1 * 0.85 + blur2 * 0.65, 0.0, 1.0)
        if len(_GLOW_MASK_CACHE) > 256:
            _GLOW_MASK_CACHE.clear()
        _GLOW_MASK_CACHE[gkey] = base_glow
    gh, gw = base_glow.shape[:2]
    pulse = strength * (0.86 + 0.14 * math.sin(t * 5.0)) * 0.85

    x0, y0 = x - pad, y - pad
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(W, x0 + gw), min(H, y0 + gh)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    sx0, sy0 = dx0 - x0, dy0 - y0
    ga = (base_glow[sy0 : sy0 + (dy1 - dy0), sx0 : sx0 + (dx1 - dx0)] * pulse)[:, :, None]
    col_bgr = np.array([glow_rgb[2], glow_rgb[1], glow_rgb[0]], dtype=np.float32)
    roi = frame[dy0:dy1, dx0:dx1].astype(np.float32)
    frame[dy0:dy1, dx0:dx1] = np.clip(roi + col_bgr * ga, 0, 255).astype(np.uint8)


def _draw_holo_arrow(frame: np.ndarray, arrow: HoloArrow, progress: float) -> None:
    if progress <= 0.01:
        return
    p0 = np.array(arrow.start, dtype=np.float32)
    p2 = np.array(arrow.end, dtype=np.float32)
    mid = (p0 + p2) * 0.5
    dv = p2 - p0
    norm = float(np.hypot(dv[0], dv[1]) + 1e-6)
    perp = np.array([-dv[1] / norm, dv[0] / norm], dtype=np.float32)
    p1 = mid + perp * float(arrow.curve_offset)

    steps = max(12, int(28 * progress))
    ts = np.linspace(0.0, min(1.0, progress), steps)
    pts = [((1 - u) ** 2) * p0 + 2 * (1 - u) * u * p1 + (u ** 2) * p2 for u in ts]
    ipts = np.array([[int(round(p[0])), int(round(p[1]))] for p in pts], dtype=np.int32)
    col_bgr = (arrow.color[2], arrow.color[1], arrow.color[0])
    if len(ipts) >= 2:
        cv2.polylines(frame, [ipts], False, col_bgr, 4, cv2.LINE_AA)
    if progress >= 0.85 and len(pts) >= 2:
        tip, prev = pts[-1], pts[-2]
        ang = math.atan2(tip[1] - prev[1], tip[0] - prev[0])
        h_len = 16.0
        a1 = (int(tip[0] - h_len * math.cos(ang - 0.50)), int(tip[1] - h_len * math.sin(ang - 0.50)))
        a2 = (int(tip[0] - h_len * math.cos(ang + 0.50)), int(tip[1] - h_len * math.sin(ang + 0.50)))
        cv2.line(frame, (int(tip[0]), int(tip[1])), a1, col_bgr, 4, cv2.LINE_AA)
        cv2.line(frame, (int(tip[0]), int(tip[1])), a2, col_bgr, 4, cv2.LINE_AA)
    if arrow.label and progress >= 0.55:
        lx, ly = int(p1[0]), int(p1[1]) - 10
        (tw, th), _ = cv2.getTextSize(arrow.label, cv2.FONT_HERSHEY_SIMPLEX, 0.50, 2)
        cv2.rectangle(frame, (lx - tw // 2 - 8, ly - th - 6), (lx + tw // 2 + 8, ly + 6), (26, 17, 46), -1)
        cv2.rectangle(frame, (lx - tw // 2 - 8, ly - th - 6), (lx + tw // 2 + 8, ly + 6), col_bgr, 2)
        cv2.putText(frame, arrow.label, (lx - tw // 2, ly), cv2.FONT_HERSHEY_SIMPLEX, 0.50, col_bgr, 2, cv2.LINE_AA)


def _resolve_active_slot(focus_timeline: List[Dict], local_t: float) -> Tuple[Optional[int], float]:
    if not focus_timeline:
        return None, 0.0
    for item in focus_timeline:
        ls, le = float(item["local_start"]), float(item["local_end"])
        if ls <= local_t <= le:
            return int(item["focus_slot"]), max(0.0, local_t - ls)
    last = focus_timeline[-1]
    return int(last["focus_slot"]), max(0.0, local_t - float(last["local_start"]))


def draw_diorama_scene(
    frame: np.ndarray,
    scene: DioramaScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
) -> None:
    scene_alpha = max(0.0, 1.0 - exit_progress * 1.35)
    if scene_alpha <= 0.01:
        return

    active_slot, slot_elapsed = _resolve_active_slot(focus_timeline, local_t)
    exit_dx = int(round(-exit_progress * 180.0))

    passive_q: List[MotionLayer] = []
    active_q: List[MotionLayer] = []
    for layer in scene.layers:
        if layer.focus_slot is not None and active_slot is not None and layer.focus_slot == active_slot:
            active_q.append(layer)
        else:
            passive_q.append(layer)

    def _draw_layer(layer: MotionLayer, is_active: bool) -> None:
        if local_t < layer.delay:
            return
        u = min(1.0, (local_t - layer.delay) / max(0.05, layer.dur))
        a = ease_out_cubic(u) * scene_alpha
        dx, dy, sc = exit_dx, 0, 1.0

        if layer.anim == "pop":
            sc = 0.74 + 0.26 * ease_out_back(u)
        elif layer.anim == "slide_up":
            dy = int(round((1.0 - ease_out_cubic(u)) * 32.0))
        elif layer.anim == "slide_left":
            dx += int(round((1.0 - ease_out_cubic(u)) * 48.0))
        elif layer.anim == "slide_right":
            dx -= int(round((1.0 - ease_out_cubic(u)) * 48.0))

        if layer.float_amp > 0.0:
            dy += int(round(math.sin(global_t * layer.float_freq + layer.float_phase) * layer.float_amp))

        glow_str = 0.0
        if layer.focus_slot is not None and active_slot is not None:
            if is_active:
                ramp = ease_out_cubic(min(1.0, slot_elapsed / 0.24))
                sc *= 1.0 + 0.030 * ramp + 0.005 * math.sin(global_t * 4.0) * ramp
                glow_str = ramp
            else:
                a *= 0.72

        src = layer.bgra
        if abs(layer.spin_dps) > 0.1:
            src = rotate_bgra(src, global_t * layer.spin_dps)

        sh, sw = src.shape[:2]
        if abs(sc - 1.0) > 0.004:
            nw, nh = max(2, int(round(sw * sc))), max(2, int(round(sh * sc)))
            src = cv2.resize(src, (nw, nh), interpolation=cv2.INTER_LINEAR)
            px = layer.x + dx - (nw - sw) // 2
            py = layer.y + dy - (nh - sh) // 2
        else:
            nw, nh = sw, sh
            px, py = layer.x + dx, layer.y + dy

        if glow_str > 0.02 and layer.glow_rgb is not None:
            pad_br = int(round(layer.content_pad_br * sc))
            _draw_rounded_glow(
                frame, px + 2, py + 2, max(10, nw - pad_br - 4), max(10, nh - pad_br - 4),
                int(round(layer.border_radius * sc)), layer.glow_rgb, glow_str * scene_alpha, global_t,
            )

        _composite_bgra(frame, src, px, py, a)

    for ly in passive_q:
        _draw_layer(ly, False)

    for arr in scene.arrows:
        if active_slot is not None and active_slot >= arr.trigger_slot:
            prog = 1.0 if active_slot > arr.trigger_slot else ease_out_cubic(min(1.0, slot_elapsed / 0.42))
            _draw_holo_arrow(frame, arr, prog)

    for ly in active_q:
        _draw_layer(ly, True)

    for actor in scene.actors:
        draw_mannequin_3d(frame, actor, active_slot, local_t, global_t, alpha=scene_alpha)
