"""
35mm Archival Prestige Documentary Engine (1920x1080 @ 30fps)
Skill Inspiration: https://vidraft-ai.com/skills/documentary-archival-film-grade

Visual Identity (Unique to Season 2 Topic #20 — Season Finale):
- Golden-hour warm archival charcoal cinema backdrop (#171412 / #221C16) with orbiting
  amber, burnt-copper, and documentary-sage bokeh pools + outer 35mm film-sprocket borders
- Synchronized alternating Split-Stage Re-Motion Documentary Explainers across Chapters 01–06
  + 35mm Career Reel vignettes on Cold Open, Title Card, and Season 2 Finale Outro
- Corner-only amber/sage/copper targeting L-brackets (`outline=None`, NO double perimeter border)
- Animated bottom 35mm documentary strip (`y=1004..1056`, outside Safe Area)
- Top-Right Tech Time Watermark Logo outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- Voice-Synced Blur-Reveal (`LOCKED •••`) + Randomized Checklist Completion (Copper Strike / Sage ✓)
"""

from __future__ import annotations

import hashlib
import math
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parents[4]
KHMER_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
LOGOS_DIR = ROOT_DIR / "assets/logos"
WATERMARK_PATH = LOGOS_DIR / "tech/tech_time_transparent.png"

W, H = 1920, 1080
FPS = 30

SAFE_X0 = 160
SAFE_X1 = 1760
SAFE_W = SAFE_X1 - SAFE_X0  # 1600
SAFE_Y0 = 96
SAFE_Y1 = 984
SAFE_H = SAFE_Y1 - SAFE_Y0  # 888

# 35mm Archival Prestige Documentary Palette
FILM_PANEL = (28, 22, 18)
FILM_DONE = (20, 16, 13)
CREAM_WHITE = "#FAF5EB"
CREAM_SUB = "#D6CBB8"

AMBER_GOLD = (229, 169, 60)
AMBER_GOLD_HEX = "#E5A93C"
COPPER_RED = (224, 109, 59)
COPPER_RED_HEX = "#E06D3B"
SAGE_GREEN = (76, 195, 147)
SAGE_GREEN_HEX = "#4CC393"
STEEL_BLUE = (91, 164, 207)
STEEL_BLUE_HEX = "#5BA4CF"

_TEXT_RAM_CACHE: Dict[str, Image.Image] = {}
_LOGO_RAM_CACHE: Dict[Tuple[str, int], Image.Image] = {}
_GLOW_MASK_CACHE: Dict[Tuple[int, int, int, int], np.ndarray] = {}
_BG_LOW_NX: Optional[np.ndarray] = None
_BG_LOW_NY: Optional[np.ndarray] = None


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_out_back(x: float) -> float:
    x = max(0.0, min(1.0, x))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)


def render_khmer_png(
    text: str,
    font_size: int,
    max_width: int,
    hex_color: str,
    cache_dir: Path,
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
) -> Image.Image:
    if "ៀវ" in text and "battambang" in font_name.lower():
        font_name = "KhmerMN-Bold"
    key_raw = f"{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}"
    h = hashlib.sha1(key_raw.encode("utf-8")).hexdigest()[:16]
    if h in _TEXT_RAM_CACHE:
        return _TEXT_RAM_CACHE[h]
    cache_dir.mkdir(parents=True, exist_ok=True)
    png_p = cache_dir / f"km_{h}.png"
    if not png_p.exists():
        subprocess.check_call([
            str(KHMER_BIN),
            text,
            str(font_size),
            str(max_width),
            hex_color.lstrip("#"),
            str(png_p),
            align,
            str(shadow),
            font_name,
            "0.0",
            "000000",
        ])
    im = Image.open(png_p).convert("RGBA")
    alpha = np.array(im.getchannel("A"))
    rows = np.where(alpha.max(axis=1) > 8)[0]
    cols = np.where(alpha.max(axis=0) > 8)[0]
    if len(rows) > 0 and len(cols) > 0:
        im = im.crop((
            max(0, int(cols[0]) - 4),
            max(0, int(rows[0]) - 4),
            min(im.width, int(cols[-1]) + 6),
            min(im.height, int(rows[-1]) + 6),
        ))
    _TEXT_RAM_CACHE[h] = im
    return im


def load_logo(name: str, size: int) -> Optional[Image.Image]:
    key = (name, size)
    if key in _LOGO_RAM_CACHE:
        return _LOGO_RAM_CACHE[key]
    p = LOGOS_DIR / f"{name}.png"
    if not p.exists():
        return None
    im = Image.open(p).convert("RGBA")
    im.thumbnail((size, size), Image.Resampling.LANCZOS)
    _LOGO_RAM_CACHE[key] = im
    return im


def load_watermark(width: int = 136) -> np.ndarray:
    im = Image.open(WATERMARK_PATH).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    new_h = max(1, int(round(im.height * (width / float(im.width)))))
    im = im.resize((width, new_h), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.uint8)


def build_archival_bg() -> np.ndarray:
    """Static 35mm Archival Prestige charcoal-gold backdrop (used by thumbnail generator)."""
    return render_animated_archival_bg(2.0)


def render_animated_archival_bg(global_t: float) -> np.ndarray:
    """Render golden-hour 35mm charcoal cinema backdrop with drifting bokeh pools & sprocket rails."""
    global _BG_LOW_NX, _BG_LOW_NY
    bw, bh = W // 4, H // 4
    if _BG_LOW_NX is None or _BG_LOW_NY is None:
        yy_l, xx_l = np.mgrid[0:bh, 0:bw].astype(np.float32)
        _BG_LOW_NX = xx_l / float(bw)
        _BG_LOW_NY = yy_l / float(bh)
    nx, ny = _BG_LOW_NX, _BG_LOW_NY

    p1 = global_t * 0.30
    p2 = global_t * 0.24
    p3 = global_t * 0.36

    c1x = 0.24 + 0.16 * math.sin(p1)
    c1y = 0.28 + 0.14 * math.cos(p1 * 0.85)
    h1 = np.exp(-((nx - c1x) ** 2 / 0.26 + (ny - c1y) ** 2 / 0.28))

    c2x = 0.78 + 0.15 * math.cos(p2)
    c2y = 0.72 + 0.14 * math.sin(p2 * 0.90)
    h2 = np.exp(-((nx - c2x) ** 2 / 0.26 + (ny - c2y) ** 2 / 0.28))

    c3x = 0.50 + 0.22 * math.sin(p3 * 0.65)
    c3y = 0.50 + 0.20 * math.cos(p3)
    h3 = np.exp(-((nx - c3x) ** 2 / 0.32 + (ny - c3y) ** 2 / 0.28))

    m1 = 0.5 + 0.5 * math.sin(global_t * 0.28)
    m2 = 0.5 + 0.5 * math.cos(global_t * 0.22)

    # Warm archival charcoal + golden amber & copper glow pools
    r = 19.0 + h1 * (42.0 * (1.0 - m1) + 28.0 * m1) + h2 * (34.0 * m2 + 18.0) + h3 * 22.0
    g = 15.0 + h1 * (26.0 * (1.0 - m1) + 18.0 * m1) + h2 * (24.0 * m2 + 12.0) + h3 * 18.0
    b = 12.0 + h1 * (10.0 * (1.0 - m1) + 14.0 * m1) + h2 * (14.0 * (1.0 - m2) + 20.0 * m2) + h3 * 16.0

    low_rgb = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    out = cv2.resize(low_rgb, (W, H), interpolation=cv2.INTER_LINEAR)

    # Drifting 35mm film sprocket holes along outer left & right cinema edges (strictly outside Safe Area)
    scroll_y = int((global_t * 28.0) % 64)
    cv2.rectangle(out, (0, 0), (48, H), (14, 11, 9), -1)
    cv2.rectangle(out, (W - 48, 0), (W, H), (14, 11, 9), -1)
    for sy in range(-64 + scroll_y, H, 64):
        cv2.rectangle(out, (12, sy + 12), (34, sy + 42), (48, 38, 28), -1)
        cv2.rectangle(out, (W - 34, sy + 12), (W - 12, sy + 42), (48, 38, 28), -1)
    cv2.line(out, (48, 0), (48, H), (72, 56, 40), 2)
    cv2.line(out, (W - 49, 0), (W - 49, H), (72, 56, 40), 2)
    return out


def get_glow_mask(w: int, h: int, radius: int, blur_r: int = 24) -> np.ndarray:
    qw, qh = (w // 4) * 4, (h // 4) * 4
    key = (qw, qh, radius, blur_r)
    if key in _GLOW_MASK_CACHE:
        return _GLOW_MASK_CACHE[key]
    pad = blur_r * 2
    mw, mh = qw + pad * 2, qh + pad * 2
    m = Image.new("L", (mw, mh), 0)
    ImageDraw.Draw(m).rounded_rectangle([pad, pad, pad + qw, pad + qh], radius=radius, fill=255)
    arr = np.array(m, dtype=np.float32) / 255.0
    k = blur_r * 2 + 1
    blurred = cv2.GaussianBlur(arr, (k, k), blur_r * 0.65)
    _GLOW_MASK_CACHE[key] = blurred
    return blurred


def apply_film_glow_roi(
    canvas_rgb: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int,
    color_rgb: Tuple[int, int, int],
    strength: float,
    blur_r: int = 24,
) -> None:
    if strength <= 0.01:
        return
    mask = get_glow_mask(w, h, radius, blur_r)
    pad = blur_r * 2
    gx0, gy0 = x - pad, y - pad
    mh, mw = mask.shape
    cx0, cy0 = max(0, gx0), max(0, gy0)
    cx1, cy1 = min(W, gx0 + mw), min(H, gy0 + mh)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    mx0, my0 = cx0 - gx0, cy0 - gy0
    a = (mask[my0 : my0 + (cy1 - cy0), mx0 : mx0 + (cx1 - cx0)] * strength)[..., None]
    roi = canvas_rgb[cy0:cy1, cx0:cx1].astype(np.float32)
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    canvas_rgb[cy0:cy1, cx0:cx1] = np.clip(roi * (1.0 - a * 0.42) + col * (a * 0.78), 0, 255).astype(np.uint8)


def paste_rgba_np(dst_rgb: np.ndarray, src_rgba: np.ndarray, x: int, y: int, opacity: float = 1.0) -> None:
    if opacity <= 0.005:
        return
    sh, sw = src_rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + sw), min(H, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0, sy0 = x0 - x, y0 - y
    patch = src_rgba[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    alpha = (patch[..., 3:4].astype(np.float32) / 255.0) * opacity
    roi = dst_rgb[y0:y1, x0:x1].astype(np.float32)
    fg = patch[..., :3].astype(np.float32)
    dst_rgb[y0:y1, x0:x1] = np.clip(roi * (1.0 - alpha) + fg * alpha, 0, 255).astype(np.uint8)


def _detect_text_strike_lines(im: Image.Image, base_x: int, base_y: int) -> List[Tuple[int, int, int]]:
    alpha = np.array(im.getchannel("A"))
    row_has = alpha.max(axis=1) > 40
    runs: List[Tuple[int, int]] = []
    in_run, r0 = False, 0
    for r, has in enumerate(row_has):
        if has and not in_run:
            r0, in_run = r, True
        elif not has and in_run:
            runs.append((r0, r - 1))
            in_run = False
    if in_run:
        runs.append((r0, len(row_has) - 1))
    merged: List[Tuple[int, int]] = []
    for a, b in runs:
        if merged and (a - merged[-1][1]) < 10:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    lines: List[Tuple[int, int, int]] = []
    for a, b in merged:
        if (b - a) < 10:
            continue
        band = alpha[a : b + 1, :]
        cols = np.where(band.max(axis=0) > 40)[0]
        if len(cols) == 0:
            continue
        mid_r = a + int((b - a) * 0.52)
        lines.append((base_x + int(cols[0]), base_x + int(cols[-1]), base_y + mid_r))
    return lines


def draw_film_reel_vignette(
    frame: np.ndarray,
    hx: int,
    hy: int,
    bw: int,
    bh: int,
    global_t: float,
    visual: str,
    active_slot: int,
) -> None:
    """Draw left 35mm archival career-ladder vignette for Cold Open, Title, and Season 2 Finale Outro."""
    px0, py0 = hx + 20, hy + 22
    px1, py1 = hx + bw - 20, hy + bh - 122

    cv2.rectangle(frame, (px0, py0), (px1, py1), (16, 13, 10), -1)
    cv2.rectangle(frame, (px0, py0), (px1, py1), AMBER_GOLD, 2, cv2.LINE_AA)

    bars = [
        ("JR $400", 72, COPPER_RED),
        ("MID $1K", 142, STEEL_BLUE),
        ("SR $2K+", 228, AMBER_GOLD),
    ]
    base_y = py1 - 68
    bw_b = 58
    gap_b = ((px1 - px0 - 36) - len(bars) * bw_b) // 2
    for i, (lbl, bh_v, bcol) in enumerate(bars):
        bx = px0 + 18 + i * (bw_b + gap_b)
        pulse = 0.85 + 0.15 * math.sin(global_t * 2.8 + i)
        top = int(base_y - bh_v * (0.55 if (visual == "fl_cold_open" and active_slot == 0 and i == 2) else pulse))
        cv2.rectangle(frame, (bx, top), (bx + bw_b, base_y), bcol, -1)
        cv2.putText(frame, lbl, (bx - 4, base_y + 24), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (250, 245, 235), 1, cv2.LINE_AA)

    banner_col = COPPER_RED if (visual == "fl_cold_open" and active_slot == 0) else SAGE_GREEN
    banner_txt = "STUCK AT CRUD $400?" if (visual == "fl_cold_open" and active_slot == 0) else ("S2 COMPLETE • NEXT S3!" if visual == "fl_outro_s2_finale" else "2027 CAREER ROADMAP")
    cv2.rectangle(frame, (px0 + 12, py0 + 12), (px1 - 12, py0 + 52), banner_col, -1)
    cv2.putText(frame, banner_txt, (px0 + 20, py0 + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (255, 255, 255), 1, cv2.LINE_AA)


def _draw_archival_subscene(
    frame: np.ndarray,
    sx: int,
    sy: int,
    sw: int,
    sh: int,
    visual: str,
    slot: int,
    slot_t: float,
    slot_progress: float,
    global_t: float,
    cache_dir: Path,
) -> None:
    """Render synchronized 35mm Archival Documentary visual inside split-stage frame."""
    reveal = ease_out_cubic(slot_t / 0.30)
    accents = {
        ("fl_salary_tiers", 0): COPPER_RED,
        ("fl_salary_tiers", 1): STEEL_BLUE,
        ("fl_salary_tiers", 2): AMBER_GOLD,
        ("fl_hard_skills_stack", 0): SAGE_GREEN,
        ("fl_hard_skills_stack", 1): AMBER_GOLD,
        ("fl_hard_skills_stack", 2): STEEL_BLUE,
        ("fl_ownership_mindset", 0): COPPER_RED,
        ("fl_ownership_mindset", 1): STEEL_BLUE,
        ("fl_ownership_mindset", 2): SAGE_GREEN,
        ("fl_team_multiplier", 0): SAGE_GREEN,
        ("fl_team_multiplier", 1): STEEL_BLUE,
        ("fl_team_multiplier", 2): AMBER_GOLD,
        ("fl_ai_era_2027", 0): STEEL_BLUE,
        ("fl_ai_era_2027", 1): COPPER_RED,
        ("fl_ai_era_2027", 2): AMBER_GOLD,
        ("fl_career_leverage", 0): STEEL_BLUE,
        ("fl_career_leverage", 1): SAGE_GREEN,
        ("fl_career_leverage", 2): AMBER_GOLD,
    }
    acc = accents.get((visual, slot), AMBER_GOLD)
    apply_film_glow_roi(frame, sx + 8, sy + 8, sw - 16, sh - 16, 18, acc, strength=0.45 * reveal, blur_r=22)

    # Corner-only brackets on warm charcoal cinema stage (NO full perimeter outline!)
    shell = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shell)
    ds.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=12, fill=FILM_PANEL + (250,), outline=None)
    br = 34
    c_b = acc + (255,)
    ds.line([(4, br + 4), (4, 4), (br + 4, 4)], fill=c_b, width=5)
    ds.line([(sw - br - 5, 4), (sw - 5, 4), (sw - 5, br + 4)], fill=c_b, width=5)
    ds.line([(4, sh - br - 5), (4, sh - 5), (br + 4, sh - 5)], fill=c_b, width=5)
    ds.line([(sw - br - 5, sh - 5), (sw - 5, sh - 5), (sw - 5, sh - br - 5)], fill=c_b, width=5)
    paste_rgba_np(frame, np.array(shell, dtype=np.uint8), sx, sy, opacity=1.0)

    hx0, hy0, hx1, hy1 = sx + 22, sy + 20, sx + sw - 22, sy + 64
    cv2.rectangle(frame, (hx0, hy0), (hx1, hy1), (14, 11, 9), -1)
    cv2.rectangle(frame, (hx0, hy0), (hx1, hy1), acc, 2, cv2.LINE_AA)
    cv2.circle(frame, (hx0 + 20, (hy0 + hy1) // 2), 6, acc, -1, cv2.LINE_AA)

    titles = {
        ("fl_salary_tiers", 0): "CAMBODIA TIER 1: JUNIOR ($400-$700)",
        ("fl_salary_tiers", 1): "CAMBODIA TIER 2: MID ($800-$1,400)",
        ("fl_salary_tiers", 2): "CAMBODIA TIER 3: SENIOR ($1,800-$3,000+)",
        ("fl_hard_skills_stack", 0): "SKILL #1: OFFLINE-FIRST + REAL-TIME",
        ("fl_hard_skills_stack", 1): "SKILL #2: S2 PRODUCTION OPS STACK",
        ("fl_hard_skills_stack", 2): "SKILL #3: NATIVE SWIFT / KOTLIN DEPTH",
        ("fl_ownership_mindset", 0): "MINDSET: TICKET-TAKER VS SYSTEM OWNER",
        ("fl_ownership_mindset", 1): "ROOT-CAUSE TRACE: UI -> API -> DB",
        ("fl_ownership_mindset", 2): "BUSINESS IMPACT KPI DASHBOARD",
        ("fl_team_multiplier", 0): "CONSTRUCTIVE PR CODE REVIEW GUARD",
        ("fl_team_multiplier", 1): "1-PAGE RFC ARCHITECTURE BLUEPRINT",
        ("fl_team_multiplier", 2): "TEAM FORCE MULTIPLIER (1 -> 4X OUTPUT)",
        ("fl_ai_era_2027", 0): "AI VELOCITY: 3X FASTER BOILERPLATE",
        ("fl_ai_era_2027", 1): "AI DANGER: BLIND COPY VS VERIFIED [OK]",
        ("fl_ai_era_2027", 2): "2027 MOAT: SYSTEM DESIGN JUDGMENT",
        ("fl_career_leverage", 0): "ENGLISH COMMS -> SG / AU / GLOBAL REMOTE",
        ("fl_career_leverage", 1): "PUBLIC PROOF: STORE + GITHUB + LINKEDIN",
        ("fl_career_leverage", 2): "IMPACT NEGOTIATION SCRIPT ($2,000+)",
    }
    cv2.putText(frame, titles.get((visual, slot), "ARCHIVAL DOSSIER"), (hx0 + 38, hy0 + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (250, 245, 235), 1, cv2.LINE_AA)

    cx0, cy0 = sx + 22, sy + 82
    cw, ch = sw - 44, sh - 104
    cx1, cy1 = cx0 + cw, cy0 + ch
    cv2.rectangle(frame, (cx0, cy0), (cx1, cy1), (16, 13, 10), -1)
    cv2.rectangle(frame, (cx0, cy0), (cx1, cy1), (68, 56, 42), 2, cv2.LINE_AA)

    # ───────────────── SCENE 03: SALARY TIERS ─────────────────
    if visual == "fl_salary_tiers":
        tiers = [
            ("JUNIOR  $400 - $700", "UI Screens + CRUD + Needs Daily Guide", COPPER_RED, 160),
            ("MID  $800 - $1,400", "End-to-End Features + Debug + Store Deploy", STEEL_BLUE, 340),
            ("SENIOR  $1,800 - $3,000+", "Architecture + Reliability + Business ROI", AMBER_GOLD, cw - 60),
        ]
        for i, (t_hd, t_sb, tcol, tw_max) in enumerate(tiers):
            ry = cy0 + 24 + i * 136
            is_hi = (i == slot)
            fill_c = (44, 28, 22) if is_hi else (24, 20, 16)
            cv2.rectangle(frame, (cx0 + 20, ry), (cx1 - 20, ry + 114), fill_c, -1)
            cv2.rectangle(frame, (cx0 + 20, ry), (cx1 - 20, ry + 114), tcol if (i <= slot) else (62, 52, 42), 3 if is_hi else 2, cv2.LINE_AA)
            cv2.putText(frame, t_hd, (cx0 + 38, ry + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.62, tcol, 2, cv2.LINE_AA)
            cv2.putText(frame, t_sb, (cx0 + 38, ry + 72), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (214, 203, 184), 1, cv2.LINE_AA)
            bar_prog = min(1.0, slot_progress * 1.6) if is_hi else (1.0 if i < slot else 0.25)
            cv2.rectangle(frame, (cx0 + 38, ry + 86), (cx0 + 38 + int(tw_max * bar_prog), ry + 100), tcol, -1)
        cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (46, 36, 20), -1)
        cv2.putText(frame, "PAY SCALES WITH SCOPE OF OWNERSHIP!", (cx0 + 48, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.52, AMBER_GOLD, 2, cv2.LINE_AA)

    # ───────────────── SCENE 04: PRODUCTION HARD SKILLS ─────────────────
    elif visual == "fl_hard_skills_stack":
        if slot == 0:
            layers = [
                ("1. PRESENTATION", "Clean UI + 60FPS + State Management", STEEL_BLUE),
                ("2. REAL-TIME ENGINE", "WebSockets + Lerp + Optimistic Chat", SAGE_GREEN),
                ("3. OFFLINE-FIRST DATA", "SQLite/Hive Sync + Cursor Pagination", AMBER_GOLD),
            ]
            for i, (l1, l2, lcol) in enumerate(layers):
                ry = cy0 + 28 + i * 124
                cv2.rectangle(frame, (cx0 + 26, ry), (cx1 - 26, ry + 98), (28, 24, 20), -1)
                cv2.rectangle(frame, (cx0 + 26, ry), (cx1 - 26, ry + 98), lcol, 3, cv2.LINE_AA)
                cv2.putText(frame, l1, (cx0 + 46, ry + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.60, lcol, 2, cv2.LINE_AA)
                cv2.putText(frame, l2, (cx0 + 46, ry + 76), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (235, 226, 210), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (20, 56, 44), -1)
            cv2.putText(frame, "SENIOR APPS WORK OFFLINE & SCALE SMOOTHLY!", (cx0 + 40, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, SAGE_GREEN, 2, cv2.LINE_AA)

        elif slot == 1:
            ops = [
                ("CRASHLYTICS + SENTRY", "Fix 99.8% Crashes", COPPER_RED),
                ("APP SECURITY", "SSL Pinning & Vault", AMBER_GOLD),
                ("SHRINK APK 60%", "R8 + WebP + 2X Start", SAGE_GREEN),
                ("CI/CD FASTLANE", "Zero Manual Builds", STEEL_BLUE),
            ]
            gx, gy = 20, 20
            bw_o = (cw - 60) // 2
            bh_o = (ch - 130) // 2
            for i, (ot, os, ocol) in enumerate(ops):
                r_i, c_i = i // 2, i % 2
                bx = cx0 + 20 + c_i * (bw_o + gx)
                by = cy0 + 20 + r_i * (bh_o + gy)
                cv2.rectangle(frame, (bx, by), (bx + bw_o, by + bh_o), (28, 22, 18), -1)
                cv2.rectangle(frame, (bx, by), (bx + bw_o, by + bh_o), ocol, 3, cv2.LINE_AA)
                cv2.putText(frame, ot, (bx + 18, by + 62), cv2.FONT_HERSHEY_SIMPLEX, 0.52, ocol, 2, cv2.LINE_AA)
                cv2.putText(frame, os, (bx + 18, by + 106), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (226, 216, 200), 1, cv2.LINE_AA)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (48, 34, 18), -1)
            cv2.putText(frame, "SEASON 2 PRODUCTION OPS = SENIOR VALUE!", (cx0 + 44, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, AMBER_GOLD, 2, cv2.LINE_AA)

        else:
            # Native Bridge (Flutter/RN <-> Swift Xcode & Kotlin Gradle)
            cv2.rectangle(frame, (cx0 + 44, cy0 + 30), (cx1 - 44, cy0 + 136), (22, 42, 62), -1)
            cv2.rectangle(frame, (cx0 + 44, cy0 + 30), (cx1 - 44, cy0 + 136), STEEL_BLUE, 3)
            cv2.putText(frame, "CROSS-PLATFORM: FLUTTER / REACT NATIVE", (cx0 + 68, cy0 + 92), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (250, 245, 235), 2)
            cv2.line(frame, (cx0 + 180, cy0 + 136), (cx0 + 180, cy0 + 218), AMBER_GOLD, 4)
            cv2.line(frame, (cx1 - 180, cy0 + 136), (cx1 - 180, cy0 + 218), SAGE_GREEN, 4)
            cv2.putText(frame, "MethodChannel / JSI", (cx0 + cw // 2 - 110, cy0 + 188), cv2.FONT_HERSHEY_SIMPLEX, 0.50, AMBER_GOLD, 2)
            cv2.rectangle(frame, (cx0 + 30, cy0 + 218), (cx0 + cw // 2 - 14, cy1 - 92), (38, 26, 18), -1)
            cv2.rectangle(frame, (cx0 + 30, cy0 + 218), (cx0 + cw // 2 - 14, cy1 - 92), COPPER_RED, 3)
            cv2.putText(frame, "iOS SWIFT / XCODE", (cx0 + 52, cy0 + 286), cv2.FONT_HERSHEY_SIMPLEX, 0.54, COPPER_RED, 2)
            cv2.rectangle(frame, (cx0 + cw // 2 + 14, cy0 + 218), (cx1 - 30, cy1 - 92), (20, 40, 32), -1)
            cv2.rectangle(frame, (cx0 + cw // 2 + 14, cy0 + 218), (cx1 - 30, cy1 - 92), SAGE_GREEN, 3)
            cv2.putText(frame, "ANDROID KOTLIN", (cx0 + cw // 2 + 42, cy0 + 286), cv2.FONT_HERSHEY_SIMPLEX, 0.54, SAGE_GREEN, 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (22, 46, 62), -1)
            cv2.putText(frame, "NEVER BLOCKED WHEN NATIVE PLUGINS BREAK!", (cx0 + 44, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, STEEL_BLUE, 2)

    # ───────────────── SCENE 05: OWNERSHIP MINDSET ─────────────────
    elif visual == "fl_ownership_mindset":
        if slot == 0:
            mid_y = (cy0 + cy1) // 2
            cv2.rectangle(frame, (cx0 + 24, cy0 + 24), (cx1 - 24, mid_y - 16), (48, 22, 20), -1)
            cv2.rectangle(frame, (cx0 + 24, cy0 + 24), (cx1 - 24, mid_y - 16), COPPER_RED, 3)
            cv2.putText(frame, "JUNIOR TICKET-TAKER ($600 CEILING)", (cx0 + 44, cy0 + 78), cv2.FONT_HERSHEY_SIMPLEX, 0.58, COPPER_RED, 2)
            cv2.putText(frame, "'I finished Jira UI — API bug is backend job!'", (cx0 + 44, cy0 + 132), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (226, 216, 200), 1)
            cv2.rectangle(frame, (cx0 + 24, mid_y + 16), (cx1 - 24, cy1 - 24), (20, 46, 36), -1)
            cv2.rectangle(frame, (cx0 + 24, mid_y + 16), (cx1 - 24, cy1 - 24), SAGE_GREEN, 3)
            cv2.putText(frame, "SENIOR SYSTEM OWNER ($2,000+ LEVEL)", (cx0 + 44, mid_y + 74), cv2.FONT_HERSHEY_SIMPLEX, 0.58, SAGE_GREEN, 2)
            cv2.putText(frame, "'Own full user outcome until live in production!'", (cx0 + 44, mid_y + 128), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (250, 245, 235), 1)

        elif slot == 1:
            nodes = [("MOBILE UI", STEEL_BLUE), ("NETWORK PAYLOAD", AMBER_GOLD), ("BACKEND / DB LOG", SAGE_GREEN)]
            for i, (n_t, ncol) in enumerate(nodes):
                ry = cy0 + 24 + i * 124
                active_n = i <= int(slot_progress * 3.2)
                cv2.rectangle(frame, (cx0 + 48, ry), (cx1 - 48, ry + 90), (30, 26, 22), -1)
                cv2.rectangle(frame, (cx0 + 48, ry), (cx1 - 48, ry + 90), ncol if active_n else (68, 56, 44), 3, cv2.LINE_AA)
                cv2.putText(frame, f"TRACE {i + 1}: {n_t}", (cx0 + 72, ry + 54), cv2.FONT_HERSHEY_SIMPLEX, 0.62, ncol if active_n else (120, 110, 100), 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (52, 22, 20), -1)
            cv2.putText(frame, "BAN try {} catch (_) {}  ->  FIX ROOT CAUSE!", (cx0 + 44, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, COPPER_RED, 2)

        else:
            cv2.rectangle(frame, (cx0 + 28, cy0 + 28), (cx1 - 28, cy0 + 188), (20, 48, 38), -1)
            cv2.rectangle(frame, (cx0 + 28, cy0 + 28), (cx1 - 28, cy0 + 188), SAGE_GREEN, 3)
            cv2.putText(frame, "CRASH-FREE USERS", (cx0 + 54, cy0 + 82), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (214, 203, 184), 2)
            cv2.putText(frame, "99.8%  (+4.2%)", (cx0 + 54, cy0 + 148), cv2.FONT_HERSHEY_SIMPLEX, 0.92, SAGE_GREEN, 3)

            cv2.rectangle(frame, (cx0 + 28, cy0 + 216), (cx1 - 28, cy1 - 90), (46, 36, 20), -1)
            cv2.rectangle(frame, (cx0 + 28, cy0 + 216), (cx1 - 28, cy1 - 90), AMBER_GOLD, 3)
            cv2.putText(frame, "KHQR CHECKOUT SPEED", (cx0 + 54, cy0 + 272), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (214, 203, 184), 2)
            cv2.putText(frame, "2.1X FASTER  (+18% CONV)", (cx0 + 54, cy0 + 334), cv2.FONT_HERSHEY_SIMPLEX, 0.78, AMBER_GOLD, 3)

            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (20, 52, 40), -1)
            cv2.putText(frame, "ENGINEERS WHO DRIVE REVENUE GET PROMOTED!", (cx0 + 34, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.48, SAGE_GREEN, 2)

    # ───────────────── SCENE 06: TEAM MULTIPLIER ─────────────────
    elif visual == "fl_team_multiplier":
        if slot == 0:
            # PR Review diff catching memory leak before merge
            cv2.rectangle(frame, (cx0 + 24, cy0 + 24), (cx1 - 24, cy0 + 220), (36, 24, 20), -1)
            cv2.rectangle(frame, (cx0 + 24, cy0 + 24), (cx1 - 24, cy0 + 220), COPPER_RED, 2)
            cv2.putText(frame, "PR #412 DIFF: missing controller.dispose()", (cx0 + 42, cy0 + 78), cv2.FONT_HERSHEY_SIMPLEX, 0.50, COPPER_RED, 2)
            cv2.putText(frame, "- AnimationController left alive -> OOM Crash!", (cx0 + 42, cy0 + 132), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (254, 202, 202), 1)
            cv2.rectangle(frame, (cx0 + 24, cy0 + 240), (cx1 - 24, cy1 - 90), (20, 46, 36), -1)
            cv2.rectangle(frame, (cx0 + 24, cy0 + 240), (cx1 - 24, cy1 - 90), SAGE_GREEN, 2)
            cv2.putText(frame, "SENIOR COMMENT: 'Great UI! Add dispose() here", (cx0 + 42, cy0 + 294), cv2.FONT_HERSHEY_SIMPLEX, 0.48, SAGE_GREEN, 2)
            cv2.putText(frame, "to prevent 40MB RAM leak on back press.'", (cx0 + 42, cy0 + 338), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (226, 245, 236), 1)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (20, 52, 40), -1)
            cv2.putText(frame, "PR REVIEWS TEACH STANDARDS & STOP BUGS!", (cx0 + 48, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, SAGE_GREEN, 2)

        elif slot == 1:
            cv2.rectangle(frame, (cx0 + 36, cy0 + 24), (cx1 - 36, cy1 - 90), (24, 34, 48), -1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 24), (cx1 - 36, cy1 - 90), STEEL_BLUE, 3)
            cv2.putText(frame, "RFC-018: OFFLINE CHECKOUT ARCHITECTURE", (cx0 + 58, cy0 + 74), cv2.FONT_HERSHEY_SIMPLEX, 0.54, STEEL_BLUE, 2)
            for li, ltxt in enumerate(["1. Problem & Latency SLA (< 300ms)", "2. Data Diagram: Hive Queue + Sync API", "3. Trade-Offs vs GraphQL & Rollback Plan", "4. Approved by Mobile + Backend Team [OK]"]):
                cv2.putText(frame, ltxt, (cx0 + 62, cy0 + 138 + li * 54), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (236, 232, 224), 1)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (22, 46, 62), -1)
            cv2.putText(frame, "1 HOUR RFC DESIGN SAVES 2 WEEKS REWORK!", (cx0 + 44, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, STEEL_BLUE, 2)

        else:
            scx, scy = (cx0 + cx1) // 2, cy0 + 120
            cv2.circle(frame, (scx, scy), 46, AMBER_GOLD, -1, cv2.LINE_AA)
            cv2.putText(frame, "SENIOR", (scx - 36, scy + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (20, 16, 12), 2)
            j_xs = [cx0 + 84, cx0 + 208, cx1 - 208, cx1 - 84]
            for ji, jx in enumerate(j_xs):
                jy = cy1 - 175
                cv2.line(frame, (scx, scy + 46), (jx, jy - 34), SAGE_GREEN, 3, cv2.LINE_AA)
                cv2.circle(frame, (jx, jy), 34, (24, 52, 42), -1, cv2.LINE_AA)
                cv2.circle(frame, (jx, jy), 34, SAGE_GREEN, 2, cv2.LINE_AA)
                cv2.putText(frame, f"JR{ji + 1}", (jx - 18, jy + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (250, 245, 235), 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (48, 36, 18), -1)
            cv2.putText(frame, "UNBLOCK TEAM = 4X COMPANY OUTPUT!", (cx0 + 68, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.52, AMBER_GOLD, 2)

    # ───────────────── SCENE 07: AI ERA 2027 ─────────────────
    elif visual == "fl_ai_era_2027":
        if slot == 0:
            cv2.rectangle(frame, (cx0 + 28, cy0 + 36), (cx1 - 28, cy0 + 186), (22, 34, 48), -1)
            cv2.rectangle(frame, (cx0 + 28, cy0 + 36), (cx1 - 28, cy0 + 186), STEEL_BLUE, 2)
            cv2.putText(frame, "HUMAN MANUAL BOILERPLATE: 1X SPEED", (cx0 + 48, cy0 + 88), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (200, 195, 185), 1)
            cv2.rectangle(frame, (cx0 + 48, cy0 + 114), (cx0 + 210, cy0 + 150), (110, 120, 130), -1)

            cv2.rectangle(frame, (cx0 + 28, cy0 + 212), (cx1 - 28, cy1 - 92), (20, 48, 38), -1)
            cv2.rectangle(frame, (cx0 + 28, cy0 + 212), (cx1 - 28, cy1 - 92), SAGE_GREEN, 3)
            cv2.putText(frame, "AI COPILOT + TESTS: 3X VELOCITY!", (cx0 + 48, cy0 + 266), cv2.FONT_HERSHEY_SIMPLEX, 0.56, SAGE_GREEN, 2)
            bar_w = int((cw - 104) * min(1.0, max(0.45, slot_progress * 1.5)))
            cv2.rectangle(frame, (cx0 + 48, cy0 + 294), (cx0 + 48 + bar_w, cy0 + 340), SAGE_GREEN, -1)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (22, 46, 62), -1)
            cv2.putText(frame, "SAVE TIME ON REPETITIVE CODE -> DESIGN MORE!", (cx0 + 32, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.48, STEEL_BLUE, 2)

        elif slot == 1:
            mid_y = (cy0 + cy1) // 2
            cv2.rectangle(frame, (cx0 + 24, cy0 + 24), (cx1 - 24, mid_y - 16), (48, 22, 20), -1)
            cv2.rectangle(frame, (cx0 + 24, cy0 + 24), (cx1 - 24, mid_y - 16), COPPER_RED, 3)
            cv2.putText(frame, "BLIND AI COPY-PASTE -> PROD CRASH!", (cx0 + 44, cy0 + 82), cv2.FONT_HERSHEY_SIMPLEX, 0.56, COPPER_RED, 2)
            cv2.putText(frame, "Memory leak / Token exposed / Async race", (cx0 + 44, cy0 + 132), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (254, 202, 202), 1)
            cv2.rectangle(frame, (cx0 + 24, mid_y + 16), (cx1 - 24, cy1 - 24), (20, 48, 38), -1)
            cv2.rectangle(frame, (cx0 + 24, mid_y + 16), (cx1 - 24, cy1 - 24), SAGE_GREEN, 3)
            cv2.putText(frame, "AI GENERATED -> SENIOR AUDIT [OK]", (cx0 + 44, mid_y + 76), cv2.FONT_HERSHEY_SIMPLEX, 0.56, SAGE_GREEN, 2)
            cv2.putText(frame, "Verify security, lifecycle & unit tests first!", (cx0 + 44, mid_y + 128), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (226, 245, 236), 1)

        else:
            levels = [
                ("SYNTAX MEMORIZATION (COMMODITIZED)", (100, 92, 82), 460),
                ("DEBUGGING + EDGE CASES (VALUABLE)", STEEL_BLUE, 510),
                ("SYSTEM DESIGN JUDGMENT (2027 MOAT)", AMBER_GOLD, cw - 40),
            ]
            for i, (lt, lcol, lw) in enumerate(levels):
                ry = cy0 + 36 + (2 - i) * 124
                bx = cx0 + (cw - lw) // 2
                cv2.rectangle(frame, (bx, ry), (bx + lw, ry + 92), (30, 24, 20), -1)
                cv2.rectangle(frame, (bx, ry), (bx + lw, ry + 92), lcol, 3)
                cv2.putText(frame, lt, (bx + 24, ry + 56), cv2.FONT_HERSHEY_SIMPLEX, 0.50, lcol, 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (48, 36, 18), -1)
            cv2.putText(frame, "JUDGMENT CANNOT BE PROMPTED AWAY!", (cx0 + 68, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.52, AMBER_GOLD, 2)

    # ───────────────── SCENE 08: $2,000+ CAREER LEVERAGE ─────────────────
    elif visual == "fl_career_leverage":
        if slot == 0:
            cv2.rectangle(frame, (cx0 + 36, cy0 + 44), (cx1 - 36, cy0 + 186), (22, 42, 62), -1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 44), (cx1 - 36, cy0 + 186), STEEL_BLUE, 3)
            cv2.putText(frame, "KHMER DEV + CLEAR ENGLISH COMMS", (cx0 + 64, cy0 + 104), cv2.FONT_HERSHEY_SIMPLEX, 0.58, STEEL_BLUE, 2)
            cv2.putText(frame, "Async Docs + Clear PRs + Crisp Trade-Offs", (cx0 + 64, cy0 + 148), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (226, 232, 240), 1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 216), (cx1 - 36, cy1 - 92), (20, 48, 38), -1)
            cv2.rectangle(frame, (cx0 + 36, cy0 + 216), (cx1 - 36, cy1 - 92), SAGE_GREEN, 3)
            cv2.putText(frame, "CAMBODIA  --->  SG / AU / EU REMOTE", (cx0 + 68, cy0 + 278), cv2.FONT_HERSHEY_SIMPLEX, 0.58, SAGE_GREEN, 2)
            cv2.putText(frame, "COMPENSATION: $2,000 - $3,500+ / MO", (cx0 + 68, cy0 + 328), cv2.FONT_HERSHEY_SIMPLEX, 0.56, AMBER_GOLD, 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (22, 46, 62), -1)
            cv2.putText(frame, "ENGLISH UNLOCKS REGIONAL & GLOBAL TEAMS!", (cx0 + 36, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, STEEL_BLUE, 2)

        elif slot == 1:
            proofs = [
                ("1. PUBLISHED STORE APPS", "Real Downloads + 4.8 Rating", SAGE_GREEN),
                ("2. CLEAN GITHUB REPOS", "Architecture + CI/CD + Tests", STEEL_BLUE),
                ("3. LINKEDIN CASE STUDIES", "Metrics & Lessons Shared Publicly", AMBER_GOLD),
            ]
            for i, (pt, ps, pcol) in enumerate(proofs):
                ry = cy0 + 28 + i * 124
                cv2.rectangle(frame, (cx0 + 28, ry), (cx1 - 28, ry + 98), (28, 24, 20), -1)
                cv2.rectangle(frame, (cx0 + 28, ry), (cx1 - 28, ry + 98), pcol, 3)
                cv2.putText(frame, pt, (cx0 + 48, ry + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.56, pcol, 2)
                cv2.putText(frame, ps, (cx0 + 48, ry + 76), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (230, 224, 214), 1)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (20, 52, 40), -1)
            cv2.putText(frame, "PUBLIC PROOF MAKES OFFERS COME TO YOU!", (cx0 + 38, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.50, SAGE_GREEN, 2)

        else:
            cv2.rectangle(frame, (cx0 + 32, cy0 + 30), (cx1 - 32, cy0 + 166), (48, 22, 20), -1)
            cv2.rectangle(frame, (cx0 + 32, cy0 + 30), (cx1 - 32, cy0 + 166), COPPER_RED, 2)
            cv2.putText(frame, 'WEAK ASK: "Please give me a raise?"', (cx0 + 52, cy0 + 108), cv2.FONT_HERSHEY_SIMPLEX, 0.54, COPPER_RED, 2)
            cv2.rectangle(frame, (cx0 + 32, cy0 + 190), (cx1 - 32, cy1 - 90), (46, 36, 20), -1)
            cv2.rectangle(frame, (cx0 + 32, cy0 + 190), (cx1 - 32, cy1 - 90), AMBER_GOLD, 3)
            cv2.putText(frame, "IMPACT PITCH ($2,000+):", (cx0 + 52, cy0 + 244), cv2.FONT_HERSHEY_SIMPLEX, 0.56, AMBER_GOLD, 2)
            cv2.putText(frame, "Cut crashes 90% + Led 3 Store Launches!", (cx0 + 52, cy0 + 304), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (250, 245, 235), 2)
            cv2.rectangle(frame, (cx0 + 20, cy1 - 68), (cx1 - 20, cy1 - 18), (48, 36, 18), -1)
            cv2.putText(frame, "NEGOTIATE WITH PROVEN ROI NUMBERS!", (cx0 + 56, cy1 - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.52, AMBER_GOLD, 2)


class ArchivalCard:
    def __init__(
        self,
        slot_idx: int,
        x: int,
        y: int,
        w: int,
        h: int,
        item: Dict[str, Any],
        is_checklist: bool,
        completion_mode: str,
        cache_dir: Path,
        compact: bool = False,
    ) -> None:
        self.slot_idx = slot_idx
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.radius = 22
        self.accent_rgb: Tuple[int, int, int] = item.get("accent", AMBER_GOLD)
        self.accent_hex: str = item.get("accent_hex", AMBER_GOLD_HEX)
        self.is_checklist = is_checklist
        self.completion_mode = completion_mode
        self.checkbox_rect: Optional[Tuple[int, int, int, int]] = None
        self.strike_lines: List[Tuple[int, int, int]] = []

        pad = 14
        use_checkbox = is_checklist and (completion_mode == "checkbox")
        tag_str = str(item.get("tag", ""))
        wide_tag = len(tag_str) >= 4
        left_w = (96 if use_checkbox else (126 if wide_tag else 90)) if (use_checkbox or tag_str) else 26

        logo_name = item.get("logo")
        logo_im = load_logo(str(logo_name), 48) if logo_name else None
        right_w = 78 if logo_im is not None else 22

        text_x = pad + left_w + 10
        text_max_w = max(220, w - text_x - right_w - pad)
        avail_h = h - pad * 2 - (18 if compact else 28)

        kicker = str(item.get("kicker", ""))
        title = str(item.get("title", ""))
        body = str(item.get("body", ""))
        code = str(item.get("code", ""))
        stamp = str(item.get("stamp", ""))

        kicker_fs = 20 if compact else 22
        title_fs = (28 if w < 960 else 29) if compact else (34 if w > 820 else 30)
        body_fs = (21 if w < 960 else 22) if compact else 25

        kicker_max_w = max(160, text_max_w - (155 if stamp else 0))
        kicker_im = render_khmer_png(kicker, kicker_fs, kicker_max_w, self.accent_hex, cache_dir, "left", 0, "Battambang-Black") if kicker else None
        title_im = render_khmer_png(title, title_fs, text_max_w, CREAM_WHITE, cache_dir, "left", 0, "Battambang-Black")
        body_im = render_khmer_png(body, body_fs, text_max_w, CREAM_SUB, cache_dir, "left", 0, "Battambang-Bold") if body else None
        code_im = render_khmer_png(code, 20, max(200, text_max_w - 28), "#FDE68A", cache_dir, "left", 0, "Battambang-Bold") if code else None

        g1 = 6 if kicker_im else 0
        g2 = 8 if body_im else 0
        g3 = 10 if code_im else 0
        code_box_h = (code_im.height + 16) if code_im else 0
        total_th = (kicker_im.height if kicker_im else 0) + g1 + title_im.height + g2 + (body_im.height if body_im else 0) + g3 + code_box_h

        if total_th > avail_h:
            sc = max(0.72, avail_h / float(total_th))
            if kicker_im:
                kicker_im = kicker_im.resize((max(1, int(kicker_im.width * sc)), max(1, int(kicker_im.height * sc))), Image.Resampling.LANCZOS)
            title_im = title_im.resize((max(1, int(title_im.width * sc)), max(1, int(title_im.height * sc))), Image.Resampling.LANCZOS)
            if body_im:
                body_im = body_im.resize((max(1, int(body_im.width * sc)), max(1, int(body_im.height * sc))), Image.Resampling.LANCZOS)
            if code_im:
                code_im = code_im.resize((max(1, int(code_im.width * sc)), max(1, int(code_im.height * sc))), Image.Resampling.LANCZOS)
                code_box_h = code_im.height + 14
            total_th = (kicker_im.height if kicker_im else 0) + g1 + title_im.height + g2 + (body_im.height if body_im else 0) + g3 + code_box_h

        cy = pad + 14 + max(4, (avail_h - total_th) // 2)

        def render_variant(is_active: bool, is_done: bool) -> Image.Image:
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
            bg = FILM_DONE if is_done else FILM_PANEL
            bcol = self.accent_rgb if is_active else (SAGE_GREEN if (is_done and self.is_checklist) else (88, 72, 54))

            if is_active:
                # Corner-only archival brackets (NO full perimeter outline border)
                d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=bg + (248,), outline=None)
                br = 34
                c_b = self.accent_rgb + (255,)
                d.line([(x0 + 2, y0 + br), (x0 + 2, y0 + 2), (x0 + br, y0 + 2)], fill=c_b, width=5)
                d.line([(x1 - br, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + br)], fill=c_b, width=5)
                d.line([(x0 + 2, y1 - br), (x0 + 2, y1 - 2), (x0 + br, y1 - 2)], fill=c_b, width=5)
                d.line([(x1 - br, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y1 - br)], fill=c_b, width=5)
            else:
                d.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=bg + (248,), outline=bcol + (245,), width=2)

            mid_y = (y0 + y1) // 2
            if use_checkbox:
                bx0, by0 = x0 + 24, mid_y - 24
                bx1, by1 = bx0 + 48, by0 + 48
                self.checkbox_rect = (bx0, by0, bx1, by1)
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=bg + (255,), outline=bcol + (255,), width=4)
            elif tag_str:
                pw_t = 94 if wide_tag else 60
                ph_t = 48
                bx0, by0 = x0 + 18, mid_y - ph_t // 2
                bx1, by1 = bx0 + pw_t, by0 + ph_t
                pcol = self.accent_rgb if is_active else (SAGE_GREEN if (is_done and self.is_checklist) else (62, 50, 38))
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=pcol + (255,))
                t_fs = 18 if len(tag_str) >= 4 else (20 if len(tag_str) == 3 else 23)
                tag_im = render_khmer_png(tag_str, t_fs, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
                if tag_im.width > pw_t - 12:
                    sc_t = (pw_t - 12) / float(tag_im.width)
                    tag_im = tag_im.resize((max(1, int(tag_im.width * sc_t)), max(1, int(tag_im.height * sc_t))), Image.Resampling.LANCZOS)
                im.alpha_composite(tag_im, (bx0 + (pw_t - tag_im.width) // 2, by0 + (ph_t - tag_im.height) // 2))

            if logo_im is not None:
                im.alpha_composite(logo_im, (x1 - 24 - logo_im.width, mid_y - logo_im.height // 2))

            cur_y = cy
            if kicker_im is not None:
                im.alpha_composite(kicker_im, (text_x, cur_y))
                cur_y += kicker_im.height + g1

            title_y = cur_y
            im.alpha_composite(title_im, (text_x, title_y))
            cur_y += title_im.height + g2

            body_y = cur_y
            if body_im is not None:
                im.alpha_composite(body_im, (text_x, body_y))
                cur_y += body_im.height + g3

            if code_im is not None:
                cx_box0 = text_x
                cy_box0 = cur_y
                cx_box1 = min(x1 - 20, cx_box0 + code_im.width + 24)
                cy_box1 = cy_box0 + code_im.height + 12
                d.rounded_rectangle([cx_box0, cy_box0, cx_box1, cy_box1], radius=10, fill=(14, 11, 9, 255), outline=(140, 102, 42, 220), width=2)
                im.alpha_composite(code_im, (cx_box0 + 12, cy_box0 + 6))

            if is_done and is_checklist and completion_mode == "strikethrough":
                lines = _detect_text_strike_lines(title_im, text_x, title_y)
                if body_im is not None:
                    lines.extend(_detect_text_strike_lines(body_im, text_x, body_y))
                self.strike_lines = lines

            if stamp and is_active:
                st_im = render_khmer_png(stamp, 19, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
                sw_s = max(116, st_im.width + 26)
                sh_b = 34
                sx0, sy0 = x1 - sw_s - 20, y0 + 16
                d.rounded_rectangle([sx0, sy0, sx0 + sw_s, sy0 + sh_b], radius=8, fill=bg + (255,), outline=self.accent_rgb + (235,), width=2)
                im.alpha_composite(st_im, (sx0 + (sw_s - st_im.width) // 2, sy0 + (sh_b - st_im.height) // 2))

            return im

        active_im = render_variant(is_active=True, is_done=False)
        done_im = render_variant(is_active=False, is_done=True)
        self.sharp_active_rgba = np.array(active_im, dtype=np.uint8)
        self.sharp_done_rgba = np.array(done_im, dtype=np.uint8)

        # Upcoming frosted card + crisp amber "LOCKED •••" pill
        blurred = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d_b = ImageDraw.Draw(blurred)
        x0, y0, x1, y1 = pad, pad, w - pad - 1, h - pad - 1
        d_b.rounded_rectangle([x0, y0, x1, y1], radius=self.radius, fill=FILM_DONE + (248,), outline=(88, 72, 54, 235), width=2)
        inner = done_im.crop((pad + 12, pad + 12, w - pad - 12, h - pad - 12)).filter(ImageFilter.GaussianBlur(13.5))
        ia = inner.getchannel("A").point(lambda v: int(v * 0.40))
        inner.putalpha(ia)
        blurred.alpha_composite(inner, (pad + 12, pad + 12))

        d_top = ImageDraw.Draw(blurred)
        lock_im = render_khmer_png("LOCKED •••", 20, 400, "#FFFFFF", cache_dir, "center", 0, "Battambang-Black")
        pw, ph = max(138, lock_im.width + 32), 38
        px0 = x1 - pw - 22
        py0 = (y0 + y1 - ph) // 2
        d_top.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=(44, 32, 16, 240), outline=AMBER_GOLD + (230,), width=2)
        blurred.alpha_composite(lock_im, (px0 + (pw - lock_im.width) // 2, py0 + (ph - lock_im.height) // 2))
        self.blurred_rgba = np.array(blurred, dtype=np.uint8)


def draw_completion_overlay(frame_rgb: np.ndarray, card: ArchivalCard, progress: float) -> None:
    p = ease_out_cubic(progress)
    if p <= 0.01:
        return
    if card.completion_mode == "strikethrough":
        for lx0, lx1, ly in card.strike_lines:
            ax0 = card.x + lx0 - 4
            ax1 = ax0 + int(round(((card.x + lx1 + 4) - ax0) * p))
            ay = card.y + ly
            if ax1 > ax0:
                cv2.line(frame_rgb, (ax0, ay), (ax1, ay), COPPER_RED, 5, cv2.LINE_AA)
    elif card.checkbox_rect is not None:
        bx0, by0, bx1, by1 = card.checkbox_rect
        bw, bh = bx1 - bx0, by1 - by0
        sc = ease_out_back(p)
        box_im = Image.new("RGBA", (bw + 12, bh + 12), (0, 0, 0, 0))
        ImageDraw.Draw(box_im).rounded_rectangle([6, 6, bw - 7 + 12, bh - 7 + 12], radius=12, fill=SAGE_GREEN + (255,), outline=(255, 255, 255, 235), width=3)
        arr = np.array(box_im, dtype=np.uint8)
        if p > 0.2:
            cp = min(1.0, (p - 0.2) / 0.8)
            p1, p2, p3 = (15, 30), (26, 41), (45, 20)
            if cp <= 0.45:
                f = cp / 0.45
                m = (int(p1[0] + (p2[0] - p1[0]) * f), int(p1[1] + (p2[1] - p1[1]) * f))
                cv2.line(arr, p1, m, (255, 255, 255, 255), 5, cv2.LINE_AA)
            else:
                f = (cp - 0.45) / 0.55
                m = (int(p2[0] + (p3[0] - p2[0]) * f), int(p2[1] + (p3[1] - p2[1]) * f))
                cv2.line(arr, p1, p2, (255, 255, 255, 255), 5, cv2.LINE_AA)
                cv2.line(arr, p2, m, (255, 255, 255, 255), 5, cv2.LINE_AA)
        sw = max(1, int(round(arr.shape[1] * sc)))
        sh = max(1, int(round(arr.shape[0] * sc)))
        resized = np.array(Image.fromarray(arr).resize((sw, sh), Image.Resampling.LANCZOS), dtype=np.uint8)
        cx = card.x + (bx0 + bx1) // 2 - sw // 2
        cy = card.y + (by0 + by1) // 2 - sh // 2
        paste_rgba_np(frame_rgb, resized, cx, cy, opacity=1.0)


def draw_bottom_archival_strip(frame: np.ndarray, global_t: float) -> None:
    """Draw animated 35mm archival documentary rail + 5 icons along y=1004..1056."""
    ry = 1030
    x_start, x_end = 260, 1660

    cv2.line(frame, (x_start, ry), (x_end, ry), (68, 54, 40), 2, cv2.LINE_AA)
    span = x_end - x_start
    for idx, (speed, col) in enumerate([(0.22, AMBER_GOLD), (0.29, SAGE_GREEN)]):
        prog = ((global_t * speed + idx * 0.48) % 1.0)
        if idx == 1:
            prog = 1.0 - prog
        px = int(x_start + prog * span)
        dir_sign = -1 if idx == 0 else 1
        for k in range(5):
            tx = max(x_start, min(x_end, px + dir_sign * k * 14))
            fade = max(0.20, 1.0 - k * 0.19)
            c = (int(col[0] * fade), int(col[1] * fade), int(col[2] * fade))
            cv2.circle(frame, (tx, ry), max(2, 4 - k // 2), c, -1, cv2.LINE_AA)

    def backing(cx: int, w_box: int = 58, h_box: int = 44) -> None:
        cv2.rectangle(frame, (cx - w_box // 2, ry - h_box // 2), (cx + w_box // 2, ry + h_box // 2), (20, 16, 13), -1)

    # 1. Animated 35mm Film Reel (x=420)
    cx1 = 420
    backing(cx1, 56, 46)
    cv2.circle(frame, (cx1, ry), 14, AMBER_GOLD, 2, cv2.LINE_AA)
    for k in range(4):
        ang = global_t * 2.2 + k * (math.pi / 2)
        cv2.circle(frame, (int(cx1 + 7 * math.cos(ang)), int(ry + 7 * math.sin(ang))), 3, AMBER_GOLD, -1, cv2.LINE_AA)

    # 2. Animated Career Ladder Bars (x=640)
    cx2 = 640
    backing(cx2, 58, 46)
    cv2.rectangle(frame, (cx2 - 14, ry + 4), (cx2 - 6, ry + 14), COPPER_RED, -1)
    cv2.rectangle(frame, (cx2 - 4, ry - 4), (cx2 + 4, ry + 14), STEEL_BLUE, -1)
    cv2.rectangle(frame, (cx2 + 6, ry - 12), (cx2 + 14, ry + 14), AMBER_GOLD, -1)

    # 3. Center Animated 9-Bar Archival Warm Equalizer (x=960)
    cx3 = 960
    backing(cx3, 178, 44)
    n_bars = 9
    sp = 16
    x0_b = cx3 - ((n_bars - 1) * sp) // 2
    for bi in range(n_bars):
        wave = 0.5 + 0.5 * math.sin(global_t * 4.0 + bi * 0.72)
        bh_val = int(5 + wave * 12)
        bx = x0_b + bi * sp
        b_col = SAGE_GREEN if bi == 4 else (AMBER_GOLD if bi % 2 == 0 else COPPER_RED)
        cv2.line(frame, (bx, ry - bh_val), (bx, ry + bh_val), b_col, 5, cv2.LINE_AA)

    # 4. Animated Senior Ownership Shield (x=1280)
    cx4 = 1280
    backing(cx4, 58, 46)
    pts = np.array([[cx4 - 12, ry - 13], [cx4 + 12, ry - 13], [cx4 + 12, ry + 2], [cx4, ry + 16], [cx4 - 12, ry + 2]], dtype=np.int32)
    cv2.fillPoly(frame, [pts], SAGE_GREEN, cv2.LINE_AA)
    cv2.circle(frame, (cx4, ry - 1), 4, (255, 255, 255), -1, cv2.LINE_AA)

    # 5. Animated North Star Compass (x=1500)
    cx5 = 1500
    backing(cx5, 58, 46)
    cv2.circle(frame, (cx5, ry), 14, STEEL_BLUE, 2, cv2.LINE_AA)
    ang_c = global_t * 1.4
    cv2.line(frame, (int(cx5 - 9 * math.cos(ang_c)), int(ry - 9 * math.sin(ang_c))), (int(cx5 + 9 * math.cos(ang_c)), int(ry + 9 * math.sin(ang_c))), AMBER_GOLD, 3, cv2.LINE_AA)


class PrebuiltArchivalScene:
    def __init__(self, scene_spec: Dict[str, Any], cache_dir: Path) -> None:
        self.spec = scene_spec
        self.cache_dir = cache_dir
        self.visual = str(scene_spec["visual"])
        self.layout = str(scene_spec.get("layout", "rows"))
        self.stage_side = str(scene_spec.get("stage_side", "left"))
        self.is_checklist = bool(scene_spec.get("is_checklist", False))
        self.completion_mode = str(scene_spec.get("completion_mode", "checkbox"))
        self.has_film_box = bool(scene_spec.get("has_film_box", False))
        self.logos: List[str] = list(scene_spec.get("logos", []))

        badge_text = str(scene_spec.get("badge", "35MM ARCHIVAL"))
        badge_im = render_khmer_png(badge_text, 22, 760, "#FFFFFF", cache_dir, "left", 0, "Battambang-Black")
        self.badge_rgba = np.array(badge_im, dtype=np.uint8)
        self.badge_h = max(44, self.badge_rgba.shape[0] + 14)

        hdr_fs = int(scene_spec.get("header_fs", 44))
        hdr_im = render_khmer_png(str(scene_spec["header"]), hdr_fs, SAFE_W - 140, CREAM_WHITE, cache_dir, "left", 0, "Battambang-Black")
        self.header_rgba = np.array(hdr_im, dtype=np.uint8)

        self.badge_y = SAFE_Y0 + 8
        self.header_y = self.badge_y + self.badge_h + 12
        self.ul_y = self.header_y + self.header_rgba.shape[0] + 10

        sub_txt = str(scene_spec.get("subtitle", ""))
        self.sub_rgba: Optional[np.ndarray] = None
        if sub_txt:
            sub_im = render_khmer_png(sub_txt, 25, SAFE_W - 80, AMBER_GOLD_HEX, cache_dir, "left", 0, "Battambang-Bold")
            self.sub_rgba = np.array(sub_im, dtype=np.uint8)
            content_y0 = max(278, self.ul_y + 18 + self.sub_rgba.shape[0] + 20)
        else:
            content_y0 = max(254, self.ul_y + 24)
        content_y1 = SAFE_Y1 - 12

        items = list(scene_spec["items"])
        self.cards: List[ArchivalCard] = []
        self.film_box: Optional[Tuple[int, int, int, int]] = None
        self.split_stage_rect: Optional[Tuple[int, int, int, int]] = None

        if self.has_film_box:
            box_w = 290
            self.film_box = (SAFE_X0, content_y0, SAFE_X0 + box_w, content_y1)
            right_x0 = SAFE_X0 + box_w + 38
            right_w = SAFE_X1 - right_x0
            n = len(items)
            gap = 26
            ch = (content_y1 - content_y0 - gap * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap)
                self.cards.append(ArchivalCard(i, right_x0, cy, right_w, ch, it, self.is_checklist, self.completion_mode, cache_dir))
        elif self.layout == "split_stage":
            sw = 650
            gap_mid = 32
            cw = SAFE_W - sw - gap_mid
            sh = content_y1 - content_y0
            if self.stage_side == "right":
                cx_cards = SAFE_X0
                sx_stage = SAFE_X0 + cw + gap_mid
            else:
                sx_stage = SAFE_X0
                cx_cards = SAFE_X0 + sw + gap_mid
            self.split_stage_rect = (sx_stage, content_y0, sw, sh)
            n = len(items)
            gap_c = 18
            ch = (sh - gap_c * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap_c)
                self.cards.append(ArchivalCard(i, cx_cards, cy, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        elif self.layout == "grid_2x2":
            gx, gy = 40, 34
            cw = (SAFE_W - gx) // 2
            ch = (content_y1 - content_y0 - gy) // 2
            for i, it in enumerate(items[:4]):
                row, col = i // 2, i % 2
                cx = SAFE_X0 + col * (cw + gx)
                cy = content_y0 + row * (ch + gy)
                self.cards.append(ArchivalCard(i, cx, cy, cw, ch, it, self.is_checklist, self.completion_mode, cache_dir, compact=True))
        else:
            n = len(items)
            gap = 24
            ch = (content_y1 - content_y0 - gap * (n - 1)) // n
            for i, it in enumerate(items):
                cy = content_y0 + i * (ch + gap)
                self.cards.append(ArchivalCard(i, SAFE_X0, cy, SAFE_W, ch, it, self.is_checklist, self.completion_mode, cache_dir))

        self.box_label_rgba = np.array(
            render_khmer_png(str(scene_spec.get("box_label", "35MM ARCHIVAL")), 21, 400, AMBER_GOLD_HEX, cache_dir, "center", 0, "Battambang-Black"),
            dtype=np.uint8,
        )
        self.box_sub_rgba = np.array(
            render_khmer_png(str(scene_spec.get("box_sub", "2027 ROADMAP")), 18, 400, SAGE_GREEN_HEX, cache_dir, "center", 0, "Battambang-Black"),
            dtype=np.uint8,
        )

    def render_frame(
        self,
        base_bg: np.ndarray,
        watermark_rgba: np.ndarray,
        local_t: float,
        focus_timeline: List[Dict[str, Any]],
        global_t: float,
    ) -> np.ndarray:
        frame = render_animated_archival_bg(global_t)
        ent = ease_out_cubic(local_t / 0.30)
        dy_ent = int((1.0 - ent) * 14)

        pw, ph = self.badge_rgba.shape[1] + 38, self.badge_h
        pill_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(pill_im).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=12, fill=(44, 32, 16, 255), outline=AMBER_GOLD + (245,), width=2)
        paste_rgba_np(frame, np.array(pill_im, dtype=np.uint8), SAFE_X0, self.badge_y + dy_ent, opacity=ent)
        paste_rgba_np(frame, self.badge_rgba, SAFE_X0 + 19, self.badge_y + 7 + dy_ent, opacity=ent)

        if self.logos:
            lx = SAFE_X1 - 24
            for lname in reversed(self.logos[:4]):
                lim = load_logo(lname, 42)
                if lim is not None:
                    lx -= lim.width
                    paste_rgba_np(frame, np.array(lim, dtype=np.uint8), lx, self.badge_y + dy_ent, opacity=ent)
                    lx -= 14

        paste_rgba_np(frame, self.header_rgba, SAFE_X0, self.header_y + dy_ent, opacity=ent)
        ul_w = int(420 * ease_out_cubic(local_t / 0.45))
        if ul_w > 4:
            cv2.line(frame, (SAFE_X0 + 2, self.ul_y + dy_ent), (SAFE_X0 + ul_w, self.ul_y + dy_ent), AMBER_GOLD, 5, cv2.LINE_AA)
            cv2.line(frame, (SAFE_X0 + ul_w + 16, self.ul_y + dy_ent), (SAFE_X0 + ul_w + 74, self.ul_y + dy_ent), SAGE_GREEN, 5, cv2.LINE_AA)

        if self.sub_rgba is not None:
            paste_rgba_np(frame, self.sub_rgba, SAFE_X0, self.ul_y + 16 + dy_ent, opacity=ent)

        slot_windows: Dict[int, Tuple[float, float, float, str]] = {}
        active_slot = 0
        slot_t = 0.0
        slot_progress = 0.0
        if focus_timeline:
            active_slot = int(focus_timeline[0]["focus_slot"])
        for entry in focus_timeline:
            s_idx = int(entry["focus_slot"])
            ls, le = float(entry["local_start"]), float(entry["local_end"])
            se = float(entry.get("spoken_end", le))
            spk = str(entry.get("speaker", "senior"))
            if ls <= local_t < le:
                active_slot = s_idx
                slot_t = max(0.0, local_t - ls)
                slot_progress = max(0.0, min(1.0, slot_t / max(0.25, se - ls)))
            if s_idx not in slot_windows:
                slot_windows[s_idx] = (ls, le, se, spk)
            else:
                os_, oe_, ose_, _ = slot_windows[s_idx]
                slot_windows[s_idx] = (min(os_, ls), max(oe_, le), max(ose_, se), spk)
        if focus_timeline and local_t >= float(focus_timeline[-1]["local_end"]):
            last_e = focus_timeline[-1]
            active_slot = int(last_e["focus_slot"])
            slot_t = max(0.0, local_t - float(last_e["local_start"]))
            slot_progress = 1.0

        if self.film_box is not None:
            hx, hy, hx1, hy1 = self.film_box
            bw_c, bh_c = hx1 - hx, hy1 - hy
            h_im = Image.new("RGBA", (bw_c, bh_c), (0, 0, 0, 0))
            ImageDraw.Draw(h_im).rounded_rectangle([0, 0, bw_c - 1, bh_c - 1], radius=22, fill=FILM_PANEL + (248,), outline=AMBER_GOLD + (240,), width=3)
            paste_rgba_np(frame, np.array(h_im, dtype=np.uint8), hx, hy, opacity=ent)
            draw_film_reel_vignette(frame, hx, hy, bw_c, bh_c, global_t, self.visual, active_slot)
            paste_rgba_np(frame, self.box_label_rgba, hx + (bw_c - self.box_label_rgba.shape[1]) // 2, hy1 - 80, opacity=ent)
            paste_rgba_np(frame, self.box_sub_rgba, hx + (bw_c - self.box_sub_rgba.shape[1]) // 2, hy1 - 44, opacity=ent)
        elif self.split_stage_rect is not None:
            sx, sy, sw, sh = self.split_stage_rect
            _draw_archival_subscene(frame, sx, sy, sw, sh, self.visual, active_slot, slot_t, slot_progress, global_t, self.cache_dir)

        for card in self.cards:
            if card.slot_idx not in slot_windows:
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                continue
            start_t, end_t, spoken_end, _ = slot_windows[card.slot_idx]
            done_trigger_t = spoken_end if card.is_checklist else end_t

            if local_t < start_t:
                paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=0.97)
            elif local_t < done_trigger_t:
                unblur_p = ease_out_cubic((local_t - start_t) / 0.28)
                pulse = 0.78 + 0.22 * math.sin((local_t - start_t) * 5.0)
                apply_film_glow_roi(frame, card.x + 12, card.y + 12, card.w - 24, card.h - 24, card.radius, card.accent_rgb, strength=unblur_p * pulse * 0.68, blur_r=24)
                if unblur_p < 0.99:
                    paste_rgba_np(frame, card.blurred_rgba, card.x, card.y, opacity=1.0 - unblur_p)
                paste_rgba_np(frame, card.sharp_active_rgba, card.x, card.y, opacity=unblur_p)
            else:
                done_p = min(1.0, (local_t - done_trigger_t) / 0.36)
                paste_rgba_np(frame, card.sharp_done_rgba, card.x, card.y, opacity=1.0)
                if card.is_checklist:
                    draw_completion_overlay(frame, card, done_p)

        draw_bottom_archival_strip(frame, global_t)
        paste_rgba_np(frame, watermark_rgba, W - 26 - watermark_rgba.shape[1], 26, opacity=0.88)
        return frame
