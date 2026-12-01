"""
YouTube Topic 9 — Modern Stickman Documentary Engine (100% Voice-Synced!)
Skill applied: https://vidraft-ai.com/skills/modern-stickman-documentary-engine
Features:
  - BRAND-NEW Deep Midnight Obsidian-Emerald Tech Documentary Studio (#09131A -> #11222C -> #060D12 stage floor)
    with subtle architectural blueprint grid, volumetric overhead studio spotlight & film grain (~35fps cached!)
  - Consistent Luminous Chalk-White Documentary Stickman Cast (`DocStickman`):
      Named recurring figures ('DARA • JUNIOR' & 'TECH LEAD') with crisp glowing white ink,
      colored hoodie/tie accents, optional Tech Lead glasses, animated laser-pointer / tablet / laptop props,
      floor reflection glow, and 100% voice-synced emotional pose switching locked to `focus_slot`!
  - Sleek Frosted Obsidian-Slate Dossier Cards (`draw_dossier_card`) with exact rounded-corner neon outer glow
  - Animated Documentary Score Bars & Progressive Glowing Data-Flow Arrows (`DocArrow`)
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

# Modern Midnight Obsidian-Emerald Documentary Palette (RGB)
BG_TOP = (9, 18, 26)             # #09121A deep obsidian-teal
BG_MID = (15, 31, 41)            # #0F1F29 documentary slate-emerald
BG_FLOOR = (7, 14, 20)           # #070E14 sleek studio glass floor
CARD_DARK = (18, 33, 44)         # #12212C frosted dossier panel
CARD_DEEP = (13, 24, 33)         # #0D1821 inner code/metric tray
TEXT_WHITE = (248, 250, 252)     # #F8FAFC luminous chalk white
TEXT_MUTED = (148, 175, 192)     # #94AFC0 soft documentary slate caption

DOC_CYAN = (6, 182, 212)         # #06B6D4 Flutter BLoC / primary tech cyan
DOC_BLUE = (59, 130, 246)        # #3B82F6 Riverpod electric blue
DOC_GOLD = (245, 158, 11)        # #F59E0B Zustand vivid gold-amber
DOC_EMERALD = (16, 185, 129)     # #10B981 Native ViewModel / PASS emerald
DOC_ROSE = (244, 63, 94)         # #F43F5E Alert / Mistake documentary crimson
DOC_VIOLET = (168, 85, 247)      # #A855F7 Deep architecture violet

_LOGO_CACHE: Dict[Tuple[str, int], np.ndarray] = {}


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
    hex_color: str = "F8FAFC",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"doc|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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
    em = render_khmer_png(emoji, font_size=size, max_width=size * 3, hex_color="F8FAFC", align="center", shadow=0)
    im.alpha_composite(em, (int(x - em.width // 2), int(y - em.height // 2)))


# ───────────────────────── SLEEK DARK DOCUMENTARY DOSSIER CARDS ─────────────────────────
def draw_dossier_card(
    w: int,
    h: int,
    accent_col: Tuple[int, int, int] = DOC_CYAN,
    fill: Tuple[int, int, int] = CARD_DARK,
    radius: int = 20,
    shadow_offset: int = 8,
    header_bar_h: int = 0,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Sleek Midnight Obsidian Documentary Dossier card with subtle tinted fill & razor accent rim."""
    im = Image.new("RGBA", (w + shadow_offset, h + shadow_offset), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Soft dark documentary elevation shadow
    d.rounded_rectangle(
        (shadow_offset, shadow_offset, w + shadow_offset - 1, h + shadow_offset - 1),
        radius=radius,
        fill=(2, 6, 10, 125),
    )
    # Subtle tinted obsidian glass body
    tint_fill = (
        min(255, int(fill[0] * 0.90 + accent_col[0] * 0.10)),
        min(255, int(fill[1] * 0.90 + accent_col[1] * 0.10)),
        min(255, int(fill[2] * 0.90 + accent_col[2] * 0.10)),
        244,
    )
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=radius, fill=tint_fill)
    if header_bar_h > 0:
        d.rounded_rectangle((2, 2, w - 3, header_bar_h + 14), radius=radius, fill=(accent_col[0], accent_col[1], accent_col[2], 55))
        d.rectangle((2, header_bar_h, w - 3, header_bar_h + 14), fill=tint_fill)
        d.line((4, header_bar_h, w - 5, header_bar_h), fill=accent_col + (180,), width=2)
    # Crisp luminous documentary border
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=radius, outline=accent_col + (225,), width=3)
    return im, d


def draw_doc_pill(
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
        fg = (10, 16, 22, 255) if (accent_col[0] * 0.3 + accent_col[1] * 0.6 + accent_col[2] * 0.1) > 135 else (255, 255, 255, 255)
        d.rounded_rectangle((x, y, x + pw, y + height), radius=height // 2, fill=accent_col + (255,))
    else:
        fg = accent_col + (255,)
        d.rounded_rectangle((x, y, x + pw, y + height), radius=height // 2, fill=accent_col + (34,), outline=accent_col + (220,), width=2)
    d.text((x + 14, y + (height - (bb[3] - bb[1])) // 2 - 2), text, font=f, fill=fg)
    return pw


def draw_score_bar(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    label: str,
    pct: int,
    col: Tuple[int, int, int],
) -> None:
    """Clean documentary metric progress bar inside scorecard panels."""
    f_l = load_font(17, bold=True)
    f_p = load_font(17, mono=True, bold=True)
    d.text((x, y), label, font=f_l, fill=TEXT_MUTED + (255,))
    p_str = f"{pct}%"
    bb = d.textbbox((0, 0), p_str, font=f_p)
    d.text((x + w - (bb[2] - bb[0]), y), p_str, font=f_p, fill=col + (255,))
    by = y + 25
    bh = 13
    d.rounded_rectangle((x, by, x + w, by + bh), radius=6, fill=(28, 46, 60, 255))
    fw = max(14, int(round(w * (pct / 100.0))))
    d.rounded_rectangle((x, by, x + fw, by + bh), radius=6, fill=col + (255,))


# ───────────────────────── MIDNIGHT OBSIDIAN-EMERALD DOCUMENTARY STUDIO BACKDROP ─────────────────────────
class DocumentaryBackdrop:
    """Sleek Midnight Obsidian-Emerald Tech Documentary Stage (pre-cached ~35fps!)."""

    FLOOR_Y = 892

    def __init__(self) -> None:
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]

        wall_t = np.clip(yy / (self.FLOOR_Y / H), 0.0, 1.0)
        bg_rgb = np.zeros((H, W, 3), dtype=np.float32)
        for c in range(3):
            bg_rgb[:, :, c] = BG_TOP[c] * (1.0 - wall_t) + BG_MID[c] * wall_t

        # Volumetric soft overhead documentary spotlight cone
        cone = np.clip(1.0 - np.hypot((xx - 0.50) * 1.45, (yy - 0.16) * 1.15), 0.0, 1.0) ** 2.2
        bg_rgb += cone[:, :, None] * np.array([14.0, 34.0, 44.0], dtype=np.float32)

        # Sleek dark reflective obsidian studio stage floor below FLOOR_Y
        floor_mask = (np.arange(H) >= self.FLOOR_Y)
        floor_t = np.clip((np.arange(H)[floor_mask] - self.FLOOR_Y) / max(1, H - self.FLOOR_Y), 0.0, 1.0)[:, None]
        for c in range(3):
            bg_rgb[floor_mask, :, c] = (BG_FLOOR[c] + 7) * (1.0 - floor_t) + max(2, BG_FLOOR[c] - 3) * floor_t

        # Subtle cinematic documentary film grain (seeded, deterministic)
        rng = np.random.default_rng(909)
        bg_rgb += rng.normal(0.0, 1.9, size=(H, W, 1)).astype(np.float32)

        # Edge cinematic vignette
        vig = np.clip(((xx - 0.5) * 1.9) ** 2 + ((yy - 0.48) * 1.8) ** 2, 0.0, 1.3)
        bg_rgb -= vig[:, :, None] * np.array([6.0, 10.0, 14.0], dtype=np.float32)

        base = np.clip(bg_rgb, 0, 255).astype(np.uint8)
        base_bgr = cv2.cvtColor(base, cv2.COLOR_RGB2BGR)

        # Ultra-subtle documentary blueprint gridlines on studio wall
        grid_ov = base_bgr.copy()
        for gx in range(80, W, 80):
            cv2.line(grid_ov, (gx, 0), (gx, self.FLOOR_Y), (42, 62, 70), 1)
        for gy in range(80, self.FLOOR_Y, 80):
            cv2.line(grid_ov, (0, gy), (W, gy), (42, 62, 70), 1)
        cv2.addWeighted(grid_ov, 0.22, base_bgr, 0.78, 0, base_bgr)

        # Glowing sleek studio floor horizon line
        cv2.line(base_bgr, (0, self.FLOOR_Y), (W, self.FLOOR_Y), (92, 138, 152), 2, cv2.LINE_AA)
        cv2.line(base_bgr, (0, self.FLOOR_Y + 2), (W, self.FLOOR_Y + 2), (24, 42, 52), 4, cv2.LINE_AA)

        self._base_bgr = base_bgr
        self._tint_cache: Dict[Tuple[int, int, int], np.ndarray] = {}

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        if accent_rgb not in self._tint_cache:
            f = self._base_bgr.copy()
            ov = f.copy()
            acc_bgr = (accent_rgb[2], accent_rgb[1], accent_rgb[0])
            cv2.circle(ov, (1660, 175), 420, acc_bgr, -1)
            cv2.circle(ov, (260, 860), 340, acc_bgr, -1)
            cv2.addWeighted(ov, 0.075, f, 0.925, 0, f)
            self._tint_cache[accent_rgb] = f
        return self._tint_cache[accent_rgb].copy()


# ───────────────────────── MODERN LUMINOUS DOCUMENTARY STICKMAN CAST ─────────────────────────
@dataclass
class DocStickman:
    """
    Modern Luminous Chalk-White Stickman Documentary character on the obsidian studio floor.
    Automatically switches emotional poses, laser-pointer aim & glowing badge per active `focus_slot`!
    """
    x: int
    floor_y: int = 892
    scale: float = 1.0
    facing: int = 1
    default_pose: str = "presenting"
    slot_poses: Dict[int, str] = field(default_factory=dict)
    slot_targets: Dict[int, Tuple[int, int]] = field(default_factory=dict)
    slot_badges: Dict[int, Tuple[str, Tuple[int, int, int]]] = field(default_factory=dict)
    role_tag: str = ""            # e.g. "DARA • JUNIOR" or "TECH LEAD"
    is_lead: bool = False         # True -> sleek glowing glasses & gold tie!
    accent_rgb: Tuple[int, int, int] = DOC_CYAN
    delay: float = 0.08


def _line_aa(img: np.ndarray, p1: Tuple[float, float], p2: Tuple[float, float], lw: int, bgr: Tuple[int, int, int]) -> None:
    cv2.line(img, (int(round(p1[0])), int(round(p1[1]))), (int(round(p2[0])), int(round(p2[1]))), bgr, lw, cv2.LINE_AA)


def draw_doc_stickman(
    frame: np.ndarray,
    actor: DocStickman,
    active_slot: Optional[int],
    local_t: float,
    global_t: float,
    talking: bool = True,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0.02 or local_t < actor.delay:
        return

    u_in = min(1.0, (local_t - actor.delay) / 0.34)
    sc = actor.scale * (0.45 + 0.55 * ease_out_back(u_in))
    pose = actor.slot_poses.get(active_slot, actor.default_pose) if active_slot is not None else actor.default_pose
    target = actor.slot_targets.get(active_slot) if active_slot is not None else None
    badge_info = actor.slot_badges.get(active_slot) if active_slot is not None else None

    fdir = actor.facing
    if target is not None:
        if target[0] > actor.x + 20:
            fdir = 1
        elif target[0] < actor.x - 20:
            fdir = -1

    chalk = (252, 250, 248)  # luminous white in BGR
    dark = (22, 18, 12)      # crisp dark slate for eyes/mouth inside luminous head
    acc = (actor.accent_rgb[2], actor.accent_rgb[1], actor.accent_rgb[0])
    cyn = (DOC_CYAN[2], DOC_CYAN[1], DOC_CYAN[0])
    gld = (DOC_GOLD[2], DOC_GOLD[1], DOC_GOLD[0])
    emr = (DOC_EMERALD[2], DOC_EMERALD[1], DOC_EMERALD[0])
    rse = (DOC_ROSE[2], DOC_ROSE[1], DOC_ROSE[0])

    breath = math.sin(global_t * 3.6 + actor.x * 0.01) * 3.0 * sc
    jump_y = 0.0
    if pose == "eureka":
        jump_y = -abs(math.sin(global_t * 6.0)) * 22.0 * sc
    elif pose == "overwhelmed":
        jump_y = -abs(math.sin(global_t * 10.5)) * 7.0 * sc

    cx = float(actor.x)
    fy = float(actor.floor_y)
    lw = max(4, int(round(6.5 * sc)))

    # 1. Soft glowing floor reflection ellipse under Stickman on obsidian studio glass (ROI-fast!)
    rx_g, ry_g = max(8, int(56 * sc)), max(4, int(11 * sc))
    gx0, gy0 = max(0, int(cx) - rx_g - 2), max(0, int(fy + 5) - ry_g - 2)
    gx1, gy1 = min(W, int(cx) + rx_g + 3), min(H, int(fy + 5) + ry_g + 3)
    if gx1 > gx0 and gy1 > gy0:
        roi_g = frame[gy0:gy1, gx0:gx1]
        ov_g = roi_g.copy()
        cv2.ellipse(ov_g, (int(cx) - gx0, int(fy + 5) - gy0), (rx_g, ry_g), 0, 0, 360, acc, -1, cv2.LINE_AA)
        cv2.addWeighted(ov_g, 0.24 * alpha, roi_g, 1.0 - 0.24 * alpha, 0, roi_g)

    hip = (cx, fy - 92.0 * sc + jump_y + breath * 0.35)
    lean = 14.0 * fdir * sc if pose in ("coding", "analyzing") else (-7.0 * fdir * sc if pose == "facepalm" else 0.0)
    shoulder = (hip[0] + lean, hip[1] - 78.0 * sc + breath * 0.65)
    head_r = 34.0 * sc
    head = (shoulder[0] + lean * 0.22, shoulder[1] - head_r - 12.0 * sc)

    # 2. Legs
    stance = 27.0 * sc
    if pose == "eureka":
        lk, rk = (hip[0] - 24 * sc, hip[1] + 44 * sc), (hip[0] + 24 * sc, hip[1] + 44 * sc)
        lf, rf = (hip[0] - 38 * sc, hip[1] + 82 * sc), (hip[0] + 38 * sc, hip[1] + 82 * sc)
    else:
        lk, rk = (hip[0] - 18 * sc, hip[1] + 47 * sc), (hip[0] + 18 * sc, hip[1] + 47 * sc)
        lf, rf = (hip[0] - stance, fy), (hip[0] + stance, fy)

    _line_aa(frame, hip, lk, lw, chalk)
    _line_aa(frame, lk, lf, lw, chalk)
    _line_aa(frame, hip, rk, lw, chalk)
    _line_aa(frame, rk, rf, lw, chalk)
    _line_aa(frame, lf, (lf[0] - 11 * sc, lf[1]), lw, chalk)
    _line_aa(frame, rf, (rf[0] + 11 * sc, rf[1]), lw, chalk)

    # 3. Torso + Glowing Documentary Tie / Collar Badge
    _line_aa(frame, hip, shoulder, lw + 1, chalk)
    if actor.is_lead:
        tm = (shoulder[0] + (hip[0] - shoulder[0]) * 0.42, shoulder[1] + (hip[1] - shoulder[1]) * 0.42)
        pts_tie = np.array([
            [int(shoulder[0]), int(shoulder[1] + 4 * sc)],
            [int(shoulder[0] + 8 * fdir * sc), int(tm[1])],
            [int(shoulder[0] + 4 * fdir * sc), int(tm[1] + 18 * sc)],
            [int(shoulder[0] - 4 * fdir * sc), int(tm[1])],
        ], dtype=np.int32)
        cv2.fillPoly(frame, [pts_tie], acc, cv2.LINE_AA)
    else:
        cv2.circle(frame, (int(shoulder[0]), int(shoulder[1] + 7 * sc)), int(7.5 * sc), acc, -1, cv2.LINE_AA)

    # 4. Arms & Modern Documentary Props!
    if pose == "overwhelmed":
        wob = math.sin(global_t * 15.0) * 5.0 * sc
        le, lh = (shoulder[0] - 46 * sc, shoulder[1] - 16 * sc + wob), (head[0] - head_r * 0.95, head[1] - 6 * sc)
        re, rh = (shoulder[0] + 46 * sc, shoulder[1] - 16 * sc - wob), (head[0] + head_r * 0.95, head[1] - 6 * sc)
        _line_aa(frame, shoulder, le, lw, chalk); _line_aa(frame, le, lh, lw, chalk)
        _line_aa(frame, shoulder, re, lw, chalk); _line_aa(frame, re, rh, lw, chalk)
    elif pose == "eureka":
        wv = math.sin(global_t * 8.5) * 9.0 * sc
        le, lh = (shoulder[0] - 34 * sc, shoulder[1] - 34 * sc), (shoulder[0] - 54 * sc + wv, shoulder[1] - 76 * sc)
        re, rh = (shoulder[0] + 34 * sc, shoulder[1] - 34 * sc), (shoulder[0] + 54 * sc - wv, shoulder[1] - 76 * sc)
        _line_aa(frame, shoulder, le, lw, chalk); _line_aa(frame, le, lh, lw, chalk)
        _line_aa(frame, shoulder, re, lw, chalk); _line_aa(frame, re, rh, lw, chalk)
    elif pose == "facepalm":
        be, bh = (shoulder[0] - 28 * fdir * sc, shoulder[1] + 28 * sc), (hip[0] - 12 * fdir * sc, hip[1] - 6 * sc)
        fe, fh = (shoulder[0] + 34 * fdir * sc, shoulder[1] - 6 * sc), (head[0] + 10 * fdir * sc, head[1] - 8 * sc)
        _line_aa(frame, shoulder, be, lw, chalk); _line_aa(frame, be, bh, lw, chalk)
        _line_aa(frame, shoulder, fe, lw, chalk); _line_aa(frame, fe, fh, lw, chalk)
    elif pose == "analyzing":
        # Holding a glowing documentary tablet/dossier!
        be, bh = (shoulder[0] - 22 * fdir * sc, shoulder[1] + 30 * sc), (hip[0] - 8 * fdir * sc, hip[1] - 4 * sc)
        fe, fh = (shoulder[0] + 34 * fdir * sc, shoulder[1] + 16 * sc), (shoulder[0] + 58 * fdir * sc, shoulder[1] - 2 * sc)
        _line_aa(frame, shoulder, be, lw, chalk); _line_aa(frame, be, bh, lw, chalk)
        _line_aa(frame, shoulder, fe, lw, chalk); _line_aa(frame, fe, fh, lw, chalk)
        tx, ty = int(fh[0] + 10 * fdir * sc), int(fh[1] - 8 * sc)
        cv2.rectangle(frame, (tx - int(16 * sc), ty - int(22 * sc)), (tx + int(16 * sc), ty + int(22 * sc)), (30, 50, 62), -1)
        cv2.rectangle(frame, (tx - int(16 * sc), ty - int(22 * sc)), (tx + int(16 * sc), ty + int(22 * sc)), acc, 3)
        cv2.line(frame, (tx - int(9 * sc), ty - int(8 * sc)), (tx + int(9 * sc), ty - int(8 * sc)), chalk, 2)
        cv2.line(frame, (tx - int(9 * sc), ty + int(2 * sc)), (tx + int(6 * sc), ty + int(2 * sc)), acc, 2)
    elif pose == "coding":
        desk_x, desk_y = shoulder[0] + 52 * fdir * sc, shoulder[1] + 34 * sc
        _line_aa(frame, (desk_x - 24 * fdir * sc, desk_y), (desk_x + 24 * fdir * sc, desk_y), lw, chalk)
        _line_aa(frame, (desk_x + 24 * fdir * sc, desk_y), (desk_x + 36 * fdir * sc, desk_y - 34 * sc), lw, cyn)
        t1, t2 = math.sin(global_t * 20.0) * 6.0 * sc, math.cos(global_t * 20.0) * 6.0 * sc
        e1 = (shoulder[0] + 18 * fdir * sc, shoulder[1] + 22 * sc)
        _line_aa(frame, shoulder, e1, lw, chalk); _line_aa(frame, e1, (desk_x - 6 * fdir * sc, desk_y - 5 * sc + t1), lw, chalk)
        _line_aa(frame, shoulder, (e1[0] + 8 * fdir * sc, e1[1] - 4 * sc), lw, chalk); _line_aa(frame, (e1[0] + 8 * fdir * sc, e1[1] - 4 * sc), (desk_x + 6 * fdir * sc, desk_y - 5 * sc + t2), lw, chalk)
    elif pose == "waving":
        be, bh = (shoulder[0] - 24 * fdir * sc, shoulder[1] + 30 * sc), (shoulder[0] - 16 * fdir * sc, hip[1] + 8 * sc)
        wv = math.sin(global_t * 9.5) * 16.0 * sc
        fe, fh = (shoulder[0] + 36 * fdir * sc, shoulder[1] - 14 * sc), (shoulder[0] + (50 * fdir + wv * 0.6) * sc, shoulder[1] - 64 * sc)
        _line_aa(frame, shoulder, be, lw, chalk); _line_aa(frame, be, bh, lw, chalk)
        _line_aa(frame, shoulder, fe, lw, chalk); _line_aa(frame, fe, fh, lw, chalk)
    else:
        # "presenting" — calm documentary host aiming sleek laser/pointer arm at active card!
        be, bh = (shoulder[0] - 24 * fdir * sc, shoulder[1] + 30 * sc), (hip[0] - 12 * fdir * sc, hip[1] - 4 * sc)
        if target is not None:
            ang = math.atan2(target[1] - shoulder[1], target[0] - shoulder[0])
        else:
            ang = -0.35 if fdir > 0 else math.pi + 0.35
        gest = math.sin(global_t * 4.2) * 0.06
        fe = (shoulder[0] + math.cos(ang + gest) * 40 * sc, shoulder[1] + math.sin(ang + gest) * 40 * sc)
        fh = (shoulder[0] + math.cos(ang + gest) * 80 * sc, shoulder[1] + math.sin(ang + gest) * 80 * sc)
        _line_aa(frame, shoulder, be, lw, chalk); _line_aa(frame, be, bh, lw, chalk)
        _line_aa(frame, shoulder, fe, lw, chalk); _line_aa(frame, fe, fh, lw, chalk)
        # Sleek glowing documentary pointer wand tip!
        tip = (fh[0] + math.cos(ang + gest) * 26 * sc, fh[1] + math.sin(ang + gest) * 26 * sc)
        _line_aa(frame, fh, tip, max(3, int(4 * sc)), acc)
        cv2.circle(frame, (int(tip[0]), int(tip[1])), max(4, int(5.5 * sc)), acc, -1, cv2.LINE_AA)

    # 5. Luminous Chalk-White Head + Expressive Face
    hx, hy, hr = int(round(head[0])), int(round(head[1])), int(round(head_r))
    cv2.circle(frame, (hx, hy), hr + 2, acc, 2, cv2.LINE_AA)
    cv2.circle(frame, (hx, hy), hr, chalk, -1, cv2.LINE_AA)

    ex_off = int(round(7 * fdir * sc))
    e1 = (hx + ex_off - int(10 * sc), hy - int(5 * sc))
    e2 = (hx + ex_off + int(10 * sc), hy - int(5 * sc))

    if pose == "overwhelmed":
        for ex, ey in (e1, e2):
            cv2.circle(frame, (ex, ey), int(6 * sc), dark, 2, cv2.LINE_AA)
            cv2.circle(frame, (ex, ey), int(2.5 * sc), dark, -1, cv2.LINE_AA)
        cv2.ellipse(frame, (hx + ex_off, hy + int(14 * sc)), (int(8 * sc), int(9 * sc)), 0, 0, 360, rse, -1, cv2.LINE_AA)
        cv2.ellipse(frame, (hx + ex_off, hy + int(14 * sc)), (int(8 * sc), int(9 * sc)), 0, 0, 360, dark, 2, cv2.LINE_AA)
    elif pose == "eureka":
        for ex, ey in (e1, e2):
            cv2.ellipse(frame, (ex, ey + int(2 * sc)), (int(6 * sc), int(5 * sc)), 0, 195, 345, dark, 3, cv2.LINE_AA)
        cv2.ellipse(frame, (hx + ex_off, hy + int(9 * sc)), (int(12 * sc), int(9 * sc)), 0, 10, 170, dark, 3, cv2.LINE_AA)
    elif pose == "facepalm":
        cv2.line(frame, (e1[0] - int(5 * sc), e1[1] - int(3 * sc)), (e1[0] + int(5 * sc), e1[1] + int(2 * sc)), dark, 3, cv2.LINE_AA)
        cv2.line(frame, (e2[0] - int(5 * sc), e2[1] + int(2 * sc)), (e2[0] + int(5 * sc), e2[1] - int(3 * sc)), dark, 3, cv2.LINE_AA)
        cv2.ellipse(frame, (hx + ex_off, hy + int(17 * sc)), (int(9 * sc), int(5 * sc)), 0, 200, 340, dark, 3, cv2.LINE_AA)
    else:
        blink = (global_t % 3.8) > 3.66
        for ex, ey in (e1, e2):
            if blink:
                cv2.line(frame, (ex - int(4 * sc), ey), (ex + int(4 * sc), ey), dark, 3, cv2.LINE_AA)
            else:
                cv2.circle(frame, (ex, ey), int(3.8 * sc), dark, -1, cv2.LINE_AA)
        if talking and int(global_t * 8.5) % 2 == 0 and pose in ("presenting", "analyzing", "waving"):
            cv2.ellipse(frame, (hx + ex_off, hy + int(13 * sc)), (int(7.5 * sc), int(5 * sc)), 0, 0, 360, dark, 3, cv2.LINE_AA)
        else:
            cv2.ellipse(frame, (hx + ex_off, hy + int(10 * sc)), (int(10 * sc), int(6 * sc)), 0, 15, 165, dark, 3, cv2.LINE_AA)

    if actor.is_lead:
        gw, gh = int(9 * sc), int(6 * sc)
        cv2.rectangle(frame, (e1[0] - gw, e1[1] - gh), (e1[0] + gw, e1[1] + gh), gld, 2)
        cv2.rectangle(frame, (e2[0] - gw, e2[1] - gh), (e2[0] + gw, e2[1] + gh), gld, 2)
        cv2.line(frame, (e1[0] + gw, e1[1]), (e2[0] - gw, e2[1]), gld, 2)

    # 6. Luminous Documentary Emotion Effects above head
    if pose == "overwhelmed":
        q_y = int(hy - hr - 12 * sc + math.sin(global_t * 7.0) * 4 * sc)
        cv2.putText(frame, "?!", (hx - int(16 * sc), q_y), cv2.FONT_HERSHEY_DUPLEX, 0.85 * sc, rse, 3, cv2.LINE_AA)
    elif pose == "eureka":
        for k in range(5):
            ang = -math.pi * 0.85 + k * (math.pi * 0.70 / 4.0)
            r0, r1 = hr + 12 * sc, hr + (26 + 5 * math.sin(global_t * 11 + k)) * sc
            cv2.line(frame, (int(hx + math.cos(ang) * r0), int(hy + math.sin(ang) * r0)),
                     (int(hx + math.cos(ang) * r1), int(hy + math.sin(ang) * r1)), emr if k % 2 == 0 else gld, 4, cv2.LINE_AA)

    # 7. Crisp Documentary Role Nameplate underneath feet on the obsidian floor!
    if actor.role_tag:
        (rtw, rth), _ = cv2.getTextSize(actor.role_tag, cv2.FONT_HERSHEY_SIMPLEX, 0.46, 2)
        rx = int(cx - rtw // 2)
        ry = int(fy + 28)
        cv2.putText(frame, actor.role_tag, (rx, ry), cv2.FONT_HERSHEY_SIMPLEX, 0.46, acc, 1, cv2.LINE_AA)

    # 8. Optional Luminous Documentary Telemetry Tag above Stickman
    if badge_info is not None:
        b_txt, b_col = badge_info
        b_bgr = (b_col[2], b_col[1], b_col[0])
        (tw, th), _ = cv2.getTextSize(b_txt, cv2.FONT_HERSHEY_SIMPLEX, 0.54 * sc, 2)
        bw, bh = tw + 24, th + 18
        bx = max(SAFE_X0 + 8, min(SAFE_X1 - bw - 8, int(hx - bw // 2)))
        by = int(hy - hr - bh - 34 * sc + math.sin(global_t * 4.0) * 3.0)
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (14, 26, 36), -1)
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
    border_radius: int = 20
    content_pad_br: int = 8


@dataclass
class DocArrow:
    start: Tuple[int, int]
    end: Tuple[int, int]
    curve_offset: int = -26
    label: str = ""
    color: Tuple[int, int, int] = DOC_CYAN
    trigger_slot: int = 1


@dataclass
class DocScene:
    accent_rgb: Tuple[int, int, int]
    layers: List[MotionLayer]
    actors: List[DocStickman] = field(default_factory=list)
    arrows: List[DocArrow] = field(default_factory=list)


def make_floating_logo(name: str, cx: int, cy: int, size: int = 56, delay: float = 0.28, spin: bool = False, phase: float = 0.0) -> MotionLayer:
    bgra = load_logo_bgra(name, size)
    return MotionLayer(
        bgra=bgra, x=cx - size // 2, y=cy - size // 2, delay=delay, dur=0.38, anim="pop",
        float_amp=5.0, float_freq=1.8, float_phase=phase, spin_dps=26.0 if spin else 0.0,
    )


def make_doc_header(
    badge_text: str,
    accent_col: Tuple[int, int, int],
    khmer_title: str,
    subtitle_en: str = "",
) -> List[MotionLayer]:
    layers: List[MotionLayer] = []
    pill_im = Image.new("RGBA", (820, 44), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pill_im)
    draw_doc_pill(dp, 2, 4, badge_text, accent_col, font_size=17, height=36, solid=False)
    layers.append(MotionLayer(pil_to_bgra(pill_im), SAFE_X0, SAFE_Y0, delay=0.02, dur=0.30, anim="slide_right"))

    km = render_khmer_png(khmer_title, font_size=44, max_width=SAFE_W - 20, hex_color="F8FAFC", align="left", font_name="Battambang-Bold")
    title_im = Image.new("RGBA", (km.width + 12, km.height + 16), (0, 0, 0, 0))
    title_im.alpha_composite(km, (0, 0))
    dt = ImageDraw.Draw(title_im)
    uy = int(km.height * 0.76)
    dt.line((2, uy, min(km.width, SAFE_W - 40), uy), fill=accent_col + (240,), width=4)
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


_GLOW_MASK_CACHE: Dict[Tuple[int, int, int], np.ndarray] = {}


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
    """Exact rounded-corner neon outer glow matching the card's exact corner radius (cached!)."""
    if strength <= 0.02 or w <= 8 or h <= 8:
        return
    pad = 24
    # Quantize w/h slightly to 2px buckets so cached blur masks hit ~99% of frames!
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


def _draw_doc_arrow(frame: np.ndarray, arrow: DocArrow, progress: float) -> None:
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
        cv2.rectangle(frame, (lx - tw // 2 - 8, ly - th - 6), (lx + tw // 2 + 8, ly + 6), (12, 22, 30), -1)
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


def draw_doc_scene(
    frame: np.ndarray,
    scene: DocScene,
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
            _draw_doc_arrow(frame, arr, prog)

    for ly in active_q:
        _draw_layer(ly, True)

    for actor in scene.actors:
        draw_doc_stickman(frame, actor, active_slot, local_t, global_t, talking=(exit_progress < 0.1), alpha=scene_alpha)
